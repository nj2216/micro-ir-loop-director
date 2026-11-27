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

#include "MicroIRLoopDirectorClient.h"

using namespace llvm;

namespace {

class MicroIRLoopDirectorLoopUnrollPass : public PassInfoMixin<MicroIRLoopDirectorLoopUnrollPass> {
  MicroIRLoopDirectorClient Oracle;

public:
  MicroIRLoopDirectorLoopUnrollPass() : Oracle("/tmp/laya_oracle.sock") {}

  PreservedAnalyses run(Loop &L, LoopAnalysisManager &LAM,
                        LoopStandardAnalysisResults &AR,
                        LPMUpdater &) {
    // 1. Precision Filter: Only innermost canonical loops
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

    // 2. Extract Microarchitectural Ground Truth
    CompleteLoopFactSheet Fact{};
    Fact.NestDepth = L.getLoopDepth();
    Fact.IsStraightLineBody = (L.getNumBlocks() == 1);
    Fact.TripCount = -1;
    Fact.TripMultiple = 0;
    Fact.HardwareLatencyCost = 0;
    Fact.VectorWidthBits = 0;
    Fact.IsVectorized = false;
    Fact.MemoryLoads = 0;
    Fact.MemoryStores = 0;
    Fact.HasNeighborOffsets = false;

    // SCEV Analysis
    if (AR.SE.hasLoopInvariantBackedgeTakenCount(&L)) {
      const SCEV *Backedge = AR.SE.getBackedgeTakenCount(&L);
      if (auto *C = dyn_cast<SCEVConstant>(Backedge)) {
        Fact.TripCount = C->getValue()->getSExtValue() + 1;
      }
      Fact.TripMultiple = AR.SE.getSmallConstantTripMultiple(&L);
    }

    unsigned ComputeOps = 0;

    // TTI Cost Model & Instruction Inspection
    for (BasicBlock *BB : L.blocks()) {
      for (Instruction &I : *BB) {
        InstructionCost Cost = AR.TTI.getInstructionCost(&I, TargetTransformInfo::TCK_SizeAndLatency);
        if (Cost.isValid() && Cost.getValue().has_value()) {
          Fact.HardwareLatencyCost += *Cost.getValue();
        }

        if (I.isBinaryOp() || isa<CallInst>(&I)) {
          ComputeOps++;
        }

        if (I.getType()->isVectorTy()) {
          Fact.IsVectorized = true;
          Fact.VectorWidthBits = std::max(Fact.VectorWidthBits,
              (unsigned)I.getType()->getPrimitiveSizeInBits().getFixedValue());
        }

        if (I.mayReadFromMemory()) Fact.MemoryLoads++;
        if (I.mayWriteToMemory()) Fact.MemoryStores++;

        if (auto *GEP = dyn_cast<GetElementPtrInst>(&I)) {
          for (auto &Idx : GEP->indices()) {
            if (auto *BO = dyn_cast<BinaryOperator>(Idx.get())) {
              if (BO->getOpcode() == Instruction::Sub || BO->getOpcode() == Instruction::Add) {
                Fact.HasNeighborOffsets = true;
              }
            }
          }
        }
      }
    }

    // Filter out trivial empty loops
    if (ComputeOps == 0 || Fact.HardwareLatencyCost < 4)
      return PreservedAnalyses::all();

    // 3. Query Neural Oracle
    MicroIRLoopDirectorDecision Decision = Oracle.query(Fact, 0.50);

    if (!Decision.ShouldApply || Decision.UnrollFactor <= 1) {
      return PreservedAnalyses::all();
    }

    // 4. Apply Unroll Transformation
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
    "MicroIRLoopDirectorLoopUnroll",
    LLVM_VERSION_STRING,
    [](PassBuilder &PB) {
      PB.registerScalarOptimizerLateEPCallback(
          [](FunctionPassManager &FPM, OptimizationLevel) {
            LoopPassManager LPM;
            LPM.addPass(MicroIRLoopDirectorLoopUnrollPass());
            FPM.addPass(createFunctionToLoopPassAdaptor(std::move(LPM)));
          });
    }
  };
}
