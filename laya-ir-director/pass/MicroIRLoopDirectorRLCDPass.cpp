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
#include "../include/RLCDClient.h"

using namespace llvm;

namespace {

static void applyLoopMetadata(Loop &L, ArrayRef<Metadata *> NewMetadata) {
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
}

class MicroIRLoopDirectorRLCDPass : public PassInfoMixin<MicroIRLoopDirectorRLCDPass> {
  std::unique_ptr<laya::RLCDEngineClient> RLCDEngine;
  bool Initialized = false;

  void ensureEngine() {
    if (Initialized) return;
    RLCDEngine = std::make_unique<laya::RLCDEngineClient>();

    const char *Home = std::getenv("HOME");
    std::string BaseDir = Home ? (std::string(Home) + "/micro-ir-llvm-loop-director/canonical-micro-ir-loop-director") : ".";
    std::string ModelPath = BaseDir + "/models/modernbert_rlcd.onnx";
    std::string VocabPath = BaseDir + "/models/modernbert_vocab.json";

    const char *EnvModel = std::getenv("MICRO_IR_LOOP_DIRECTOR_RLCD_MODEL");
    if (EnvModel) ModelPath = EnvModel;
    const char *EnvVocab = std::getenv("MICRO_IR_LOOP_DIRECTOR_RLCD_VOCAB");
    if (EnvVocab) VocabPath = EnvVocab;

    if (!RLCDEngine->init(ModelPath, VocabPath)) {
      errs() << "[MICRO_IR_LOOP_DIRECTOR_RLCD] Warning: ONNX model or vocab not loaded at " << ModelPath
             << ". Fallback to default Clang -O3.\n";
    }
    Initialized = true;
  }

public:
  MicroIRLoopDirectorRLCDPass() = default;

  PreservedAnalyses run(Loop &L, LoopAnalysisManager &LAM,
                        LoopStandardAnalysisResults &AR,
                        LPMUpdater &) {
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

    // --- CASE 1: MULTI-LEVEL NEST (OUTER REGISTER TILING) ---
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
            // Unroll outer loop by 2 to enable vector register reuse across iterations
            LLVMContext &Ctx = L.getHeader()->getContext();
            SmallVector<Metadata *, 4> Args;

            Metadata *UnrollMD[] = {
              MDString::get(Ctx, "llvm.loop.unroll.count"),
              ConstantAsMetadata::get(ConstantInt::get(Type::getInt32Ty(Ctx), 2))
            };
            Args.push_back(MDNode::get(Ctx, UnrollMD));

            Metadata *EnableMD[] = {
              MDString::get(Ctx, "llvm.loop.unroll.enable"),
              ConstantAsMetadata::get(ConstantInt::getBool(Ctx, true))
            };
            Args.push_back(MDNode::get(Ctx, EnableMD));

            applyLoopMetadata(L, Args);

            const char *Verbose = std::getenv("MICRO_IR_LOOP_DIRECTOR_RLCD_VERBOSE");
            if (Verbose && std::atoi(Verbose) != 0) {
              errs() << "[MICRO_IR_LOOP_DIRECTOR_RLCD] Immediate outer contraction loop in '" << FuncName
                     << "' (Depth " << L.getLoopDepth() << ") unrolled by 2 (Register Tiling)\n";
            }
            return PreservedAnalyses::none();
          }
        }
      }
      return PreservedAnalyses::all();
    }

    // Filter trivial loops
    uint64_t ConstTrip = AR.SE.getSmallConstantTripCount(&L);
    if (ConstTrip > 0 && ConstTrip < 8) {
      return PreservedAnalyses::all();
    }

    // Extract ModernBERT canonical token sequence
    std::vector<std::string> LoopFeatures = laya::CanonicalIRExtractor::extractModernBERTTokens(L, AR.SE, AR.TTI);

    ensureEngine();
    laya::RLCDDirective Dir = RLCDEngine->predict(LoopFeatures);

    // --- THE CALIBRATED ABSTENTION GATE ---
    // If the model's calibrated confidence is below 80%, ABSTAIN!
    // Trusting Clang -O3 prevents regressions.
    const double CONFIDENCE_GATE = RLCDEngine->getConfidenceGate();

    const char *Verbose = std::getenv("MICRO_IR_LOOP_DIRECTOR_RLCD_VERBOSE");
    if (Verbose && std::atoi(Verbose) != 0) {
      errs() << "[MICRO_IR_LOOP_DIRECTOR_RLCD] Loop in '" << FuncName << "' -> VF=" << Dir.VectorWidth
             << " IF=" << Dir.InterleaveCount << " UF=" << Dir.UnrollCount
             << " Conf=" << Dir.Confidence << " (Gate=" << CONFIDENCE_GATE << ")"
             << (Dir.Confidence < CONFIDENCE_GATE ? " [ABSTAIN]" : " [APPLY]")
             << " Latency=" << Dir.LatencyMs << " ms\n";
    }

    if (Dir.Confidence < CONFIDENCE_GATE) {
      // Return all preserved analyses: Clang's default cost model takes over
      return PreservedAnalyses::all();
    }

    // Otherwise, apply verified Super-O3 directives
    LLVMContext &Ctx = L.getHeader()->getContext();
    SmallVector<Metadata *, 8> MetadataArgs;

    Metadata *VecEnableMD[] = {
      MDString::get(Ctx, "llvm.loop.vectorize.enable"),
      ConstantAsMetadata::get(ConstantInt::getBool(Ctx, true))
    };
    MetadataArgs.push_back(MDNode::get(Ctx, VecEnableMD));

    Metadata *UnrollEnableMD[] = {
      MDString::get(Ctx, "llvm.loop.unroll.enable"),
      ConstantAsMetadata::get(ConstantInt::getBool(Ctx, true))
    };
    MetadataArgs.push_back(MDNode::get(Ctx, UnrollEnableMD));

    if (Dir.VectorWidth > 1) {
      Metadata *VecMD[] = {
        MDString::get(Ctx, "llvm.loop.vectorize.width"),
        ConstantAsMetadata::get(ConstantInt::get(Type::getInt32Ty(Ctx), Dir.VectorWidth))
      };
      MetadataArgs.push_back(MDNode::get(Ctx, VecMD));
    }

    if (Dir.UnrollCount > 1) {
      Metadata *UnrollMD[] = {
        MDString::get(Ctx, "llvm.loop.unroll.count"),
        ConstantAsMetadata::get(ConstantInt::get(Type::getInt32Ty(Ctx), Dir.UnrollCount))
      };
      MetadataArgs.push_back(MDNode::get(Ctx, UnrollMD));
    }

    if (Dir.InterleaveCount > 1) {
      Metadata *IntMD[] = {
        MDString::get(Ctx, "llvm.loop.interleave.count"),
        ConstantAsMetadata::get(ConstantInt::get(Type::getInt32Ty(Ctx), Dir.InterleaveCount))
      };
      MetadataArgs.push_back(MDNode::get(Ctx, IntMD));
    }

    if (Dir.TailFold) {
      Metadata *FoldMD[] = {
        MDString::get(Ctx, "llvm.loop.vectorize.enable"),
        ConstantAsMetadata::get(ConstantInt::getBool(Ctx, true))
      };
      MetadataArgs.push_back(MDNode::get(Ctx, FoldMD));
    }

    // Attach metadata to loop header
    applyLoopMetadata(L, MetadataArgs);
    return PreservedAnalyses::none();
  }
};

} // namespace

extern "C" LLVM_ATTRIBUTE_WEAK ::llvm::PassPluginLibraryInfo
llvmGetPassPluginInfo() {
  return {
    LLVM_PLUGIN_API_VERSION,
    "MicroIRLoopDirectorRLCDPass",
    LLVM_VERSION_STRING,
    [](PassBuilder &PB) {
      PB.registerPipelineParsingCallback(
          [](StringRef Name, LoopPassManager &LPM, ArrayRef<PassBuilder::PipelineElement>) {
            if (Name == "laya-rlcd") {
              LPM.addPass(MicroIRLoopDirectorRLCDPass());
              return true;
            }
            return false;
          });
      PB.registerVectorizerStartEPCallback(
          [](FunctionPassManager &FPM, OptimizationLevel) {
            LoopPassManager LPM;
            LPM.addPass(MicroIRLoopDirectorRLCDPass());
            FPM.addPass(createFunctionToLoopPassAdaptor(std::move(LPM)));
          });
    }
  };
}
