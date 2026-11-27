#include "llvm/Analysis/LoopInfo.h"
#include "llvm/Analysis/ScalarEvolution.h"
#include "llvm/Analysis/TargetTransformInfo.h"
#include "llvm/Analysis/LoopAnalysisManager.h"
#include "llvm/IR/PassManager.h"
#include "llvm/IR/Metadata.h"
#include "llvm/IR/Instructions.h"
#include "llvm/Passes/PassPlugin.h"
#include "llvm/Passes/PassBuilder.h"
#include "llvm/Support/raw_ostream.h"
#include "llvm/Support/ErrorHandling.h"

#include <cstdlib>
#include <memory>
#include "../include/CanonicalIRExtractor.h"
#include "../include/NeuralCostModelClient.h"

using namespace llvm;

namespace {

static MDNode *createOrMergeLoopID(Loop &L, ArrayRef<Metadata *> NewMetadata) {
  LLVMContext &Ctx = L.getHeader()->getContext();
  SmallVector<Metadata *, 8> Args;
  TempMDTuple TempNode = MDNode::getTemporary(Ctx, std::nullopt);
  Args.push_back(TempNode.get());

  MDNode *ExistingLoopID = L.getLoopID();
  if (ExistingLoopID) {
    for (unsigned i = 1, e = ExistingLoopID->getNumOperands(); i < e; ++i) {
      Metadata *Op = ExistingLoopID->getOperand(i);
      if (MDNode *MD = dyn_cast<MDNode>(Op)) {
        if (MD->getNumOperands() > 0) {
          if (MDString *S = dyn_cast<MDString>(MD->getOperand(0))) {
            bool Overridden = false;
            for (Metadata *NewMD : NewMetadata) {
              if (MDNode *NewNode = dyn_cast<MDNode>(NewMD)) {
                if (NewNode->getNumOperands() > 0) {
                  if (MDString *NewS = dyn_cast<MDString>(NewNode->getOperand(0))) {
                    if (S->getString() == NewS->getString()) {
                      Overridden = true;
                      break;
                    }
                  }
                }
              }
            }
            if (Overridden) continue;
          }
        }
      }
      Args.push_back(Op);
    }
  }

  for (Metadata *MD : NewMetadata) {
    Args.push_back(MD);
  }

  MDNode *LoopID = MDNode::get(Ctx, Args);
  LoopID->replaceOperandWith(0, LoopID);
  L.setLoopID(LoopID);
  return LoopID;
}

class MicroIRLoopDirectorIRDirectorPass : public PassInfoMixin<MicroIRLoopDirectorIRDirectorPass> {
  std::unique_ptr<laya::NeuralCostModelClient> Client;
  bool Initialized = false;

  void ensureClient() {
    if (Initialized) return;
    Client = std::make_unique<laya::NeuralCostModelClient>();

    const char *Home = std::getenv("HOME");
    std::string BaseDir = Home ? (std::string(Home) + "/micro-ir-llvm-loop-director/canonical-micro-ir-loop-director") : ".";
    std::string ModelPath = BaseDir + "/models/micro_ir_transformer.onnx";
    std::string VocabPath = BaseDir + "/models/vocab.json";

    const char *EnvModel = std::getenv("MICRO_IR_LOOP_DIRECTOR_IR_MODEL");
    if (EnvModel) ModelPath = EnvModel;
    const char *EnvVocab = std::getenv("MICRO_IR_LOOP_DIRECTOR_IR_VOCAB");
    if (EnvVocab) VocabPath = EnvVocab;

    if (!Client->init(ModelPath, VocabPath)) {
      report_fatal_error(Twine("[MICRO_IR_LOOP_DIRECTOR_IR_DIRECTOR] FATAL: Failed to initialize ONNX Runtime or load model/vocab at: ") + ModelPath);
    }
    Initialized = true;
  }

public:
  MicroIRLoopDirectorIRDirectorPass() = default;

  PreservedAnalyses run(Loop &L, LoopAnalysisManager &LAM,
                        LoopStandardAnalysisResults &AR,
                        LPMUpdater &) {
    // --- STEP 0: ENSURE LOOP ID ASSIGNED BEFORE ANY GATES OR FORM CHECKS ---
    if (!L.getLoopID()) {
      LLVMContext &Ctx = L.getHeader()->getContext();
      TempMDTuple TempNode = MDNode::getTemporary(Ctx, std::nullopt);
      Metadata *Args[] = { TempNode.get() };
      MDNode *LoopID = MDNode::get(Ctx, Args);
      LoopID->replaceOperandWith(0, LoopID);
      L.setLoopID(LoopID);
    }

    if (!L.isLoopSimplifyForm())
      return PreservedAnalyses::all();

    Function *F = L.getHeader()->getParent();
    if (!F) return PreservedAnalyses::all();

    StringRef FuncName = F->getName();
    if (FuncName.contains("print_array") || FuncName.contains("init_array") || FuncName.contains("polybench")) {
      return PreservedAnalyses::all();
    }

    // --- CASE A: MULTI-LEVEL NEST SCHEDULING (IMMEDIATE PARENT CONTRACTION LOOPS) ---
    if (!L.isInnermost()) {
      if (L.getLoopDepth() >= 1 && L.getSubLoops().size() == 1) {
        Loop *SubL = L.getSubLoops().front();
        if (SubL->isInnermost()) {
          bool HasChildReduction = false;
          for (BasicBlock *BB : SubL->blocks()) {
            for (Instruction &I : *BB) {
              if (auto *PN = dyn_cast<PHINode>(&I)) {
                if (PN->getType()->isFloatingPointTy()) {
                  HasChildReduction = true;
                  break;
                }
              }
            }
            if (HasChildReduction) break;
          }

          if (HasChildReduction) {
            LLVMContext &Ctx = L.getHeader()->getContext();
            SmallVector<Metadata *, 4> Args;

            Metadata *UnrMD[] = {
              MDString::get(Ctx, "llvm.loop.unroll.count"),
              ConstantAsMetadata::get(ConstantInt::get(Type::getInt32Ty(Ctx), 2))
            };
            Args.push_back(MDNode::get(Ctx, UnrMD));

            Metadata *EnableMD[] = {
              MDString::get(Ctx, "llvm.loop.unroll.enable"),
              ConstantAsMetadata::get(ConstantInt::getBool(Ctx, true))
            };
            Args.push_back(MDNode::get(Ctx, EnableMD));

            createOrMergeLoopID(L, Args);

            const char *Verbose = std::getenv("MICRO_IR_LOOP_DIRECTOR_IR_VERBOSE");
            if (Verbose && std::atoi(Verbose) != 0) {
              errs() << "[MICRO_IR_LOOP_DIRECTOR_IR_DIRECTOR] Immediate outer contraction loop in '" << FuncName
                     << "' (Depth " << L.getLoopDepth() << ") unrolled by 2 (Register Tiling)\n";
            }
            return PreservedAnalyses::none();
          }
        }
      }
      return PreservedAnalyses::all();
    }

    // --- 1. ZERO-COST STATIC MICROARCHITECTURAL TRIAGE FILTER (< 5 us) ---
    uint64_t ConstTrip = AR.SE.getSmallConstantTripCount(&L);
    if (ConstTrip > 0 && ConstTrip < 8) {
      return PreservedAnalyses::all();
    }

    unsigned BinOps = 0;
    for (BasicBlock *BB : L.blocks()) {
      for (Instruction &I : *BB) {
        if (I.isBinaryOp()) BinOps++;
      }
    }
    if (BinOps == 0) {
      return PreservedAnalyses::all();
    }

    // --- 2. CANONICAL SSA DATAFLOW EXTRACTION ---
    laya::CanonicalLoopIR LoopIR = laya::CanonicalIRExtractor::extract(L, AR.SE, AR.TTI);

    const char *DumpTokens = std::getenv("MICRO_IR_LOOP_DIRECTOR_DUMP_TOKENS");
    if (DumpTokens && std::atoi(DumpTokens) != 0) {
      errs() << "[MICRO_IR_LOOP_DIRECTOR_LOOP_TOKEN_DUMP] Function: " << FuncName << " Depth: " << LoopIR.NestDepth
             << " Reduction: " << (LoopIR.IsReduction ? "1" : "0")
             << " Stencil: " << (LoopIR.IsStencil ? "1" : "0") << "\n  Tokens: ";
      for (const auto &t : LoopIR.Tokens) errs() << t << " ";
      errs() << "\n";
    }

    // --- 3. IN-PROCESS NEURAL RELATIVE COST EVALUATION (< 2.5 ms) ---
    ensureClient();
    laya::OptimizationDirective Dir = Client->scoreLoop(LoopIR);

    const char *Verbose = std::getenv("MICRO_IR_LOOP_DIRECTOR_IR_VERBOSE");
    if (Verbose && std::atoi(Verbose) != 0) {
      errs() << "[MICRO_IR_LOOP_DIRECTOR_IR_DIRECTOR] Loop in '" << FuncName << "' -> VF=" << Dir.VectorWidth
             << " IF=" << Dir.InterleaveCount << " UF=" << Dir.UnrollCount
             << " Reassoc=" << (Dir.AuthorizeReassoc ? 1 : 0)
             << " PredictedLogSpd=" << Dir.PredictedLogSpeedup
             << " Apply=" << (Dir.ShouldApply ? 1 : 0)
             << " (" << Dir.LatencyMs << " ms)\n";
    }

    // If neural cost model predicts no meaningful gain (< 1.02x), safeguard compiler defaults
    if (!Dir.ShouldApply) {
      return PreservedAnalyses::all();
    }

    // --- 4. ATTACH OPTIMIZATION DIRECTIVES VIA METADATA (MERGED) ---
    LLVMContext &Ctx = L.getHeader()->getContext();
    SmallVector<Metadata *, 6> Args;

    if (Dir.VectorWidth > 1) {
      Metadata *VecMD[] = {
        MDString::get(Ctx, "llvm.loop.vectorize.width"),
        ConstantAsMetadata::get(ConstantInt::get(Type::getInt32Ty(Ctx), Dir.VectorWidth))
      };
      Args.push_back(MDNode::get(Ctx, VecMD));
    }

    if (Dir.InterleaveCount > 1) {
      Metadata *IntMD[] = {
        MDString::get(Ctx, "llvm.loop.interleave.count"),
        ConstantAsMetadata::get(ConstantInt::get(Type::getInt32Ty(Ctx), Dir.InterleaveCount))
      };
      Args.push_back(MDNode::get(Ctx, IntMD));
    }

    if (Dir.UnrollCount > 1) {
      Metadata *UnrMD[] = {
        MDString::get(Ctx, "llvm.loop.unroll.count"),
        ConstantAsMetadata::get(ConstantInt::get(Type::getInt32Ty(Ctx), Dir.UnrollCount))
      };
      Args.push_back(MDNode::get(Ctx, UnrMD));

      Metadata *UnrEnMD[] = {
        MDString::get(Ctx, "llvm.loop.unroll.enable"),
        ConstantAsMetadata::get(ConstantInt::getBool(Ctx, true))
      };
      Args.push_back(MDNode::get(Ctx, UnrEnMD));
    }

    if (Dir.AuthorizeReassoc) {
      Metadata *EnableMD[] = {
        MDString::get(Ctx, "llvm.loop.vectorize.enable"),
        ConstantAsMetadata::get(ConstantInt::getBool(Ctx, true))
      };
      Args.push_back(MDNode::get(Ctx, EnableMD));
    }

    createOrMergeLoopID(L, Args);

    return PreservedAnalyses::none();
  }
};

} // namespace

extern "C" LLVM_ATTRIBUTE_WEAK ::llvm::PassPluginLibraryInfo
llvmGetPassPluginInfo() {
  return {
    LLVM_PLUGIN_API_VERSION,
    "MicroIRLoopDirectorIRDirector",
    LLVM_VERSION_STRING,
    [](PassBuilder &PB) {
      PB.registerVectorizerStartEPCallback(
          [](FunctionPassManager &FPM, OptimizationLevel) {
            LoopPassManager LPM;
            LPM.addPass(MicroIRLoopDirectorIRDirectorPass());
            FPM.addPass(createFunctionToLoopPassAdaptor(std::move(LPM)));
          });
    }
  };
}
