#include "llvm/Analysis/LoopInfo.h"
#include "llvm/Analysis/ScalarEvolution.h"
#include "llvm/Analysis/TargetTransformInfo.h"
#include "llvm/Analysis/LoopAnalysisManager.h"
#include "llvm/IR/Dominators.h"
#include "llvm/IR/PassManager.h"
#include "llvm/IR/Metadata.h"
#include "llvm/Passes/PassPlugin.h"
#include "llvm/Passes/PassBuilder.h"
#include "llvm/Transforms/Utils/UnrollLoop.h"
#include "llvm/Support/raw_ostream.h"

#include "MicroIRLoopDirectorProvableClient.h"

using namespace llvm;

namespace {

class MicroIRLoopDirectorProvablePass : public PassInfoMixin<MicroIRLoopDirectorProvablePass> {
  MicroIRLoopDirectorProvableClient Oracle;

public:
  MicroIRLoopDirectorProvablePass() : Oracle("/tmp/laya_provable.sock") {}

  PreservedAnalyses run(Loop &L, LoopAnalysisManager &LAM,
                        LoopStandardAnalysisResults &AR,
                        LPMUpdater &) {
    if (!L.isInnermost() || !L.isLoopSimplifyForm())
      return PreservedAnalyses::all();

    // Prevent double unrolling recursion
    MDNode *LoopID = L.getLoopID();
    if (LoopID) {
      for (const auto &Op : LoopID->operands()) {
        if (auto *MD = dyn_cast<MDNode>(Op)) {
          if (auto *S = dyn_cast<MDString>(MD->getOperand(0))) {
            if (S->getString() == "llvm.loop.unroll.disable")
              return PreservedAnalyses::all();
          }
        }
      }
    }

    ProvableLoopFactSheet Fact{};
    Fact.NestDepth = L.getLoopDepth();
    Fact.IsStraightLineBody = (L.getNumBlocks() == 1);
    Fact.TripCount = -1;
    Fact.TripMultiple = 0;
    Fact.HeaderPhiCount = 0;
    Fact.FlopCount = 0;
    Fact.MemoryBytes = 0;
    Fact.OperationalIntensity = 0.0f;
    Fact.HasLoopCarriedDependency = false;
    Fact.NativeUnrollThreshold = 300; // Sane default
    Fact.NativeDefaultCount = 1;
    Fact.HardwareLatencyCost = 0;
    Fact.VectorWidthBits = 0;
    Fact.IsVectorized = false;
    Fact.MemoryLoads = 0;
    Fact.MemoryStores = 0;

    // Header PHIs
    for (PHINode &Phi : L.getHeader()->phis()) {
      (void)Phi;
      Fact.HeaderPhiCount++;
    }

    unsigned ComputeOps = 0;
    for (BasicBlock *BB : L.blocks()) {
      for (Instruction &I : *BB) {
        InstructionCost Cost = AR.TTI.getInstructionCost(&I, TargetTransformInfo::TCK_SizeAndLatency);
        if (Cost.isValid() && Cost.getValue().has_value()) {
          Fact.HardwareLatencyCost += *Cost.getValue();
        }

        if (I.isBinaryOp() || isa<CallInst>(&I)) {
          ComputeOps++;
        }

        if (I.isBinaryOp() && I.getType()->isFloatingPointTy()) {
          Fact.FlopCount++;
        } else if (auto *CI = dyn_cast<CallInst>(&I)) {
          if (Function *F = CI->getCalledFunction()) {
            if (F->getName().contains("fma") || F->getName().contains("fmuladd")) {
              Fact.FlopCount += 2;
            }
          }
        }

        if (auto *LI = dyn_cast<LoadInst>(&I)) {
          Fact.MemoryLoads++;
          Fact.MemoryBytes += LI->getType()->getPrimitiveSizeInBits() / 8;
        } else if (auto *SI = dyn_cast<StoreInst>(&I)) {
          Fact.MemoryStores++;
          Fact.MemoryBytes += SI->getValueOperand()->getType()->getPrimitiveSizeInBits() / 8;
        }

        if (I.getType()->isVectorTy()) {
          Fact.IsVectorized = true;
          Fact.VectorWidthBits = std::max(Fact.VectorWidthBits,
              (unsigned)I.getType()->getPrimitiveSizeInBits().getFixedValue());
        }

        if (auto *GEP = dyn_cast<GetElementPtrInst>(&I)) {
          for (auto &Idx : GEP->indices()) {
            if (auto *BO = dyn_cast<BinaryOperator>(Idx.get())) {
              if (BO->getOpcode() == Instruction::Sub || BO->getOpcode() == Instruction::Add) {
                Fact.HasLoopCarriedDependency = true;
              }
            }
          }
        }
      }
    }

    Fact.OperationalIntensity = (Fact.MemoryBytes > 0) ? 
        ((float)Fact.FlopCount / (float)Fact.MemoryBytes) : 2.0f;

    // SCEV Analysis
    if (AR.SE.hasLoopInvariantBackedgeTakenCount(&L)) {
      const SCEV *Backedge = AR.SE.getBackedgeTakenCount(&L);
      if (auto *C = dyn_cast<SCEVConstant>(Backedge)) {
        Fact.TripCount = C->getValue()->getSExtValue() + 1;
      }
      Fact.TripMultiple = AR.SE.getSmallConstantTripMultiple(&L);
    }

    // Zero-initialize UP struct to prevent garbage 3-billion-cycle values!
    TargetTransformInfo::UnrollingPreferences UP = {};
    UP.Threshold = 300;
    UP.Count = 1;
    AR.TTI.getUnrollingPreferences(&L, AR.SE, UP, nullptr);
    
    // Clamp to realistic bounds (0 - 1000)
    Fact.NativeUnrollThreshold = (UP.Threshold > 0 && UP.Threshold < 2000) ? UP.Threshold : 300;
    Fact.NativeDefaultCount = (UP.Count > 0 && UP.Count <= 16) ? UP.Count : 1;

    if (ComputeOps == 0 || Fact.HardwareLatencyCost < 4)
      return PreservedAnalyses::all();

    MicroIRLoopDirectorDecision Decision = Oracle.query(Fact, 0.50);

    if (!Decision.ShouldApply || Decision.UnrollFactor <= 1) {
      return PreservedAnalyses::all();
    }

    UnrollLoopOptions ULO;
    ULO.Count = Decision.UnrollFactor;
    ULO.Force = true;
    ULO.Runtime = (Fact.TripCount == -1);
    ULO.AllowExpensiveTripCount = false;
    ULO.UnrollRemainder = true;
    ULO.ForgetAllSCEV = false;

    LoopUnrollResult Result = UnrollLoop(
        &L, ULO, &AR.LI, &AR.SE, &AR.DT, &AR.AC, &AR.TTI,
        nullptr, true);

    if (Result != LoopUnrollResult::Unmodified) {
      PreservedAnalyses PA;
      PA.preserve<DominatorTreeAnalysis>();
      PA.preserve<LoopAnalysis>();
      PA.preserve<ScalarEvolutionAnalysis>();
      return PA;
    }

    return PreservedAnalyses::all();
  }
};

} // namespace

extern "C" LLVM_ATTRIBUTE_WEAK ::llvm::PassPluginLibraryInfo
llvmGetPassPluginInfo() {
  return {
    LLVM_PLUGIN_API_VERSION,
    "MicroIRLoopDirectorProvableUnroll",
    LLVM_VERSION_STRING,
    [](PassBuilder &PB) {
      PB.registerScalarOptimizerLateEPCallback(
          [](FunctionPassManager &FPM, OptimizationLevel) {
            LoopPassManager LPM;
            LPM.addPass(MicroIRLoopDirectorProvablePass());
            FPM.addPass(createFunctionToLoopPassAdaptor(std::move(LPM)));
          });
    }
  };
}
