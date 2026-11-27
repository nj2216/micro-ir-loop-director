#include "llvm/Analysis/LoopInfo.h"
#include "llvm/Analysis/ScalarEvolution.h"
#include "llvm/Analysis/ScalarEvolutionExpressions.h"
#include "llvm/Analysis/TargetTransformInfo.h"
#include "llvm/Analysis/LoopAnalysisManager.h"
#include "llvm/TargetParser/Triple.h"
#include "llvm/IR/Dominators.h"
#include "llvm/IR/PassManager.h"
#include "llvm/IR/Metadata.h"
#include "llvm/IR/Instructions.h"
#include "llvm/Passes/PassPlugin.h"
#include "llvm/Passes/PassBuilder.h"
#include "llvm/Support/raw_ostream.h"
#include "llvm/Support/CommandLine.h"

#include <optional>
#include <map>
#include <iomanip>
#include <cstdlib>
#include "MicroIRLoopDirectorDirectorClient.h"

using namespace llvm;

static cl::opt<int> DirectorTargetLoop(
    "director-target-loop",
    cl::desc("1-indexed loop ID to target for forced profiling"),
    cl::init(0));

static cl::opt<int> DirectorForceStrategy(
    "director-force-strategy",
    cl::desc("Forced strategy ID (0-5) for target loop"),
    cl::init(-1));

static cl::opt<bool> DirectorDumpManifests(
    "director-dump-manifests",
    cl::desc("Dump real loop manifests to stderr during compilation"),
    cl::init(false));

namespace {

class MicroIRLoopDirectorDirectorPass : public PassInfoMixin<MicroIRLoopDirectorDirectorPass> {
  MicroIRLoopDirectorDirectorClient Oracle;

public:
  MicroIRLoopDirectorDirectorPass() : Oracle("/tmp/laya_director.sock") {}

  PreservedAnalyses run(Loop &L, LoopAnalysisManager &LAM,
                        LoopStandardAnalysisResults &AR,
                        LPMUpdater &) {
    if (!L.isInnermost() || !L.isLoopSimplifyForm())
      return PreservedAnalyses::all();

    Function *F = L.getHeader()->getParent();
    if (!F) return PreservedAnalyses::all();

    // Skip non-timed benchmarking boilerplate (init/print)
    StringRef FuncName = F->getName();
    if (FuncName.contains("print_array") || FuncName.contains("init_array")) {
      return PreservedAnalyses::all();
    }

    // --- STAGE 1: STATIC MICROARCHITECTURAL TRIAGE GATE (< 10 us in C++) ---
    const char *TriageTargetLoop = std::getenv("DIRECTOR_TARGET_LOOP");
    if (!TriageTargetLoop) TriageTargetLoop = std::getenv("DIRECTOR_FORCE_LOOP");
    bool IsManualTarget = (TriageTargetLoop != nullptr) || (DirectorTargetLoop.getValue() > 0);

    if (!IsManualTarget) {
      // GATE 1: Filter out tiny trip counts that cannot fill a vector register
      uint64_t ConstTrip = AR.SE.getSmallConstantTripCount(&L);
      if (ConstTrip > 0 && ConstTrip < 8) {
        return PreservedAnalyses::all();
      }

      // GATE 2: Filter out non-vectorizable loops lacking arithmetic density AND memory writes
      unsigned TriageFlop = 0;
      unsigned TriageInt = 0;
      unsigned TriageStore = 0;
      for (BasicBlock *BB : L.blocks()) {
        for (Instruction &I : *BB) {
          if (I.isBinaryOp()) {
            if (I.getType()->isFloatingPointTy()) TriageFlop++;
            else TriageInt++;
          }
          if (isa<StoreInst>(&I)) TriageStore++;
        }
      }
      if (TriageFlop == 0 && TriageInt < 4 && TriageStore == 0) {
        return PreservedAnalyses::all();
      }
    }

    DirectorFactSheet Fact{};
    Fact.FunctionName = FuncName.str();
    Fact.NestDepth = L.getLoopDepth();
    Fact.IsInnermost = L.isInnermost();
    Fact.TripCount = -1;
    Fact.TripMultiple = 0;
    Fact.FlopCount = 0;
    Fact.IntOpCount = 0;
    Fact.MemoryLoads = 0;
    Fact.MemoryStores = 0;
    Fact.MemoryBytes = 0;
    Fact.HeaderPhiCount = 0;
    Fact.HasNeighborOffsets = false;
    Fact.IsReduction = false;
    Fact.IsDynamicTrip = true;
    Fact.IsDoublePrecision = false;

    // Trip Count & Multiple Analysis
    if (AR.SE.hasLoopInvariantBackedgeTakenCount(&L)) {
      const SCEV *Backedge = AR.SE.getBackedgeTakenCount(&L);
      if (auto *C = dyn_cast<SCEVConstant>(Backedge)) {
        Fact.TripCount = C->getValue()->getSExtValue() + 1;
        Fact.IsDynamicTrip = false;
      }
    }
    Fact.TripMultiple = AR.SE.getSmallConstantTripMultiple(&L);

    // Header PHIs
    for (PHINode &Phi : L.getHeader()->phis()) {
      (void)Phi;
      Fact.HeaderPhiCount++;
    }

    // Inspect Algorithmic Pattern
    unsigned FMulCount = 0;
    unsigned FAddCount = 0;
    unsigned FMACount = 0;
    unsigned TotalInsts = 0;

    // True Stencil Detection: Track constant offsets per base pointer
    std::map<Value *, SmallVector<int64_t, 4>> BaseOffsets;

    for (BasicBlock *BB : L.blocks()) {
      for (Instruction &I : *BB) {
        TotalInsts++;
        if (auto *BO = dyn_cast<BinaryOperator>(&I)) {
          if (BO->getOpcode() == Instruction::FAdd || BO->getOpcode() == Instruction::FSub) {
            FAddCount++;
            if (BO->getType()->isDoubleTy()) Fact.IsDoublePrecision = true;
          } else if (BO->getOpcode() == Instruction::FMul) {
            FMulCount++;
            if (BO->getType()->isDoubleTy()) Fact.IsDoublePrecision = true;
          } else if (BO->getType()->isIntegerTy()) {
            Fact.IntOpCount++;
          }
        } else if (auto *CI = dyn_cast<CallInst>(&I)) {
          if (Function *Callee = CI->getCalledFunction()) {
            if (Callee->getName().contains("fma") || Callee->getName().contains("fmuladd")) {
              FMACount++;
              if (CI->getType()->isDoubleTy()) Fact.IsDoublePrecision = true;
            }
          }
        }

        if (auto *LI = dyn_cast<LoadInst>(&I)) {
          Fact.MemoryLoads++;
          Fact.MemoryBytes += LI->getType()->getPrimitiveSizeInBits() / 8;
          if (LI->getType()->isDoubleTy()) Fact.IsDoublePrecision = true;

          // Check if this load is a spatial stencil neighbor
          Value *Ptr = LI->getPointerOperand();
          if (auto *GEP = dyn_cast<GetElementPtrInst>(Ptr)) {
            Value *Base = GEP->getPointerOperand();
            if (GEP->getNumIndices() > 0) {
              Value *LastIdx = GEP->indices().end()[-1].get();
              if (auto *BO = dyn_cast<BinaryOperator>(LastIdx)) {
                if (BO->getOpcode() == Instruction::Add || BO->getOpcode() == Instruction::Sub) {
                  if (auto *C = dyn_cast<ConstantInt>(BO->getOperand(1))) {
                    int64_t Offset = C->getSExtValue();
                    if (BO->getOpcode() == Instruction::Sub) Offset = -Offset;
                    BaseOffsets[Base].push_back(Offset);
                  }
                }
              } else {
                BaseOffsets[Base].push_back(0);
              }
            }
          }
        } else if (auto *SI = dyn_cast<StoreInst>(&I)) {
          Fact.MemoryStores++;
          Fact.MemoryBytes += SI->getValueOperand()->getType()->getPrimitiveSizeInBits() / 8;
          if (SI->getValueOperand()->getType()->isDoubleTy()) Fact.IsDoublePrecision = true;
        }
      }
    }

    // A spatial stencil requires multiple loads from the SAME base pointer with non-zero offsets
    for (auto &Entry : BaseOffsets) {
      if (Entry.second.size() >= 2) {
        bool hasNonZero = false;
        for (int64_t off : Entry.second) {
          if (off != 0) hasNonZero = true;
        }
        if (hasNonZero) {
          Fact.HasNeighborOffsets = true;
          break;
        }
      }
    }

    // Reduction Detection: Loop-carried accumulator PHI node cycle
    for (PHINode &Phi : L.getHeader()->phis()) {
      if (Phi.getType()->isFloatingPointTy()) {
        for (User *U : Phi.users()) {
          if (auto *BO = dyn_cast<BinaryOperator>(U)) {
            if (BO->getOpcode() == Instruction::FAdd || BO->getOpcode() == Instruction::FMul) {
              for (unsigned idx = 0; idx < Phi.getNumIncomingValues(); ++idx) {
                if (Phi.getIncomingValue(idx) == BO) {
                  Fact.IsReduction = true;
                  break;
                }
              }
            }
          }
        }
      }
    }

    Fact.FlopCount = FAddCount + FMulCount + (2 * FMACount);
    Fact.InstructionCount = TotalInsts;
    Fact.OperationalIntensity = (Fact.MemoryBytes > 0) ? (float)Fact.FlopCount / (float)Fact.MemoryBytes : 0.0f;

    // Augmented: Check memory-carried accumulation (e.g. C[i][j] += ...)
    // A stencil neighbor pattern can NEVER be a simple compute-bound accumulator reduction
    if (!Fact.IsReduction && !Fact.HasNeighborOffsets &&
        Fact.MemoryStores >= 1 && Fact.MemoryLoads >= 2 && Fact.FlopCount >= 2) {
      Fact.IsReduction = true;
    }

    // Filter out empty or dead initialization loops with 0 FLOPs and 0 loads
    if (Fact.FlopCount == 0 && Fact.MemoryLoads == 0) {
      return PreservedAnalyses::all();
    }

    std::string RooflineCat = "Streaming Math";
    if (Fact.HasNeighborOffsets) {
      RooflineCat = "Memory-Bandwidth Stencil";
    } else if (Fact.IsReduction) {
      RooflineCat = "Compute-Bound Accumulation";
    }

    std::string ResidencyCat = "DRAM Bound";
    if (Fact.TripCount > 0) {
      int64_t Footprint = Fact.TripCount * Fact.MemoryBytes;
      if (Footprint <= 48 * 1024 || Fact.TripCount <= 128) {
        ResidencyCat = "L1 Cache Resident";
      } else if (Footprint <= 1280 * 1024 || Fact.TripCount <= 1024) {
        ResidencyCat = "L2/L3 Cache Resident";
      } else {
        ResidencyCat = "DRAM Bound";
      }
    } else {
      ResidencyCat = "Dynamic Bound";
    }

    // Access Stride via ScalarEvolution (SCEV)
    bool HasNonUnitStride = false;
    bool HasUnitStride = false;

    for (BasicBlock *BB : L.blocks()) {
      for (Instruction &I : *BB) {
        Value *Ptr = nullptr;
        unsigned ElemBytes = 8;
        if (auto *LI = dyn_cast<LoadInst>(&I)) {
          Ptr = LI->getPointerOperand();
          unsigned Sz = LI->getType()->getPrimitiveSizeInBits() / 8;
          if (Sz > 0) ElemBytes = Sz;
        } else if (auto *SI = dyn_cast<StoreInst>(&I)) {
          Ptr = SI->getPointerOperand();
          unsigned Sz = SI->getValueOperand()->getType()->getPrimitiveSizeInBits() / 8;
          if (Sz > 0) ElemBytes = Sz;
        }

        if (Ptr && AR.SE.isSCEVable(Ptr->getType())) {
          const SCEV *S = AR.SE.getSCEV(Ptr);
          if (auto *AR_Expr = dyn_cast<SCEVAddRecExpr>(S)) {
            if (AR_Expr->getLoop() == &L) {
              const SCEV *Step = AR_Expr->getStepRecurrence(AR.SE);
              if (auto *ConstStep = dyn_cast<SCEVConstant>(Step)) {
                int64_t StrideBytes = ConstStep->getValue()->getSExtValue();
                if (std::abs(StrideBytes) == (int64_t)ElemBytes || std::abs(StrideBytes) == 8) {
                  HasUnitStride = true;
                } else {
                  HasNonUnitStride = true;
                }
              } else {
                // Dynamic or variable stride
                HasNonUnitStride = true;
              }
            }
          }
        }
      }
    }

    std::string StrideStr = "Unit-Stride Contiguous";
    if (HasNonUnitStride && !HasUnitStride) {
      StrideStr = "Non-Unit Strided";
    } else if (HasNonUnitStride && HasUnitStride) {
      StrideStr = "Mixed Strided/Gather";
    }
    Fact.AccessStride = StrideStr;

    std::string DepthStr = std::to_string(Fact.NestDepth) + (Fact.IsInnermost ? " (Innermost)" : " (Outer)");

    // Query dynamic hardware capabilities via TargetTransformInfo (TTI)
    const TargetTransformInfo &TTI = AR.TTI;
    unsigned VecBitWidth = TTI.getRegisterBitWidth(TargetTransformInfo::RGK_FixedWidthVector).getFixedValue();
    bool HasScalableVec = TTI.supportsScalableVectors();
    unsigned NumVecRegs = TTI.getNumberOfRegisters(TargetTransformInfo::RGK_FixedWidthVector);

    std::string ArchName = "unknown";
    if (Module *M = F->getParent()) {
      llvm::Triple TargetTriple(M->getTargetTriple());
      ArchName = TargetTriple.getArchName().str();
      if (ArchName.empty()) {
        ArchName = "x86_64";
      }
    }

    Fact.VectorBitWidth = VecBitWidth;
    Fact.NumberOfVectorRegisters = NumVecRegs;
    Fact.SupportsScalableVectors = HasScalableVec;
    Fact.TargetArch = ArchName;

    std::ostringstream HwOS;
    if (HasScalableVec) {
      HwOS << "Hardware: VecBits: Dynamic (VLEN scalable) | VecRegs: " << NumVecRegs
           << " | Arch: " << ArchName;
    } else {
      HwOS << "Hardware: VecBits: " << VecBitWidth
           << " | VecRegs: " << NumVecRegs
           << " | Arch: " << ArchName;
    }
    std::string HWInfo = HwOS.str();

    std::string RegimeTag;
    if (Fact.HasNeighborOffsets) {
      RegimeTag = "Bandwidth-Constrained-Stencil";
    } else if (Fact.IsReduction || RooflineCat == "Compute-Bound Accumulation") {
      RegimeTag = "Compute-Tiled-Contraction";
    } else if (Fact.IsDynamicTrip || Fact.AccessStride == "Mixed Strided/Gather" || Fact.AccessStride == "Non-Unit Strided") {
      RegimeTag = "Irregular-Control-Flow";
    } else if (Fact.FlopCount == 0) {
      RegimeTag = "Stream-Initialization";
    } else {
      RegimeTag = "Compute-Tiled-Contraction";
    }

    // Real, non-mocked microarchitectural manifest (with dynamic hardware tokens)
    std::ostringstream Manifest;
    Manifest << "Loop Microarchitecture Manifest: "
             << "Regime: " << RegimeTag << " | "
             << "Function: " << Fact.FunctionName << " | "
             << "Depth: " << DepthStr << " | "
             << "Instructions: " << Fact.InstructionCount << " | "
             << "Trip Count: " << Fact.TripCount << " (Multiple: " << Fact.TripMultiple << ", " << ResidencyCat << ") | "
             << "Access: " << StrideStr << " | "
             << "Operations: " << Fact.FlopCount << " FLOPs, "
             << Fact.IntOpCount << " Integer Ops, "
             << Fact.MemoryLoads << " Loads (" << Fact.MemoryBytes << " bytes), "
             << Fact.MemoryStores << " Stores | "
             << "Dataflow: Reduction: " << (Fact.IsReduction ? "True" : "False") << ", "
             << "Stencil Neighbor Access: " << (Fact.HasNeighborOffsets ? "True" : "False") << ", "
             << "Header PHIs: " << Fact.HeaderPhiCount << " | "
             << "Intensity: " << std::fixed << std::setprecision(4) << Fact.OperationalIntensity << " FLOP/Byte (" << RooflineCat << ") | "
             << "Precision: " << (Fact.IsDoublePrecision ? "64-bit double" : "32-bit float") << " | "
             << HWInfo << ".";
    Fact.ManifestText = Manifest.str();

    static int GlobalLoopId = 0;
    int MyLoopId = ++GlobalLoopId;

    const char *EnvTargetLoop = std::getenv("DIRECTOR_TARGET_LOOP");
    if (!EnvTargetLoop) EnvTargetLoop = std::getenv("DIRECTOR_FORCE_LOOP");
    const char *EnvForceStrategy = std::getenv("DIRECTOR_FORCE_STRATEGY");
    const char *EnvDumpManifests = std::getenv("DIRECTOR_DUMP_MANIFESTS");

    const char *EnvDirVF = std::getenv("DIR_VF");
    const char *EnvDirIF = std::getenv("DIR_IF");
    const char *EnvDirUF = std::getenv("DIR_UF");
    const char *EnvDirTF = std::getenv("DIR_TF");

    int TargetLoop = EnvTargetLoop ? std::atoi(EnvTargetLoop) : DirectorTargetLoop.getValue();
    int ForceStrat = EnvForceStrategy ? std::atoi(EnvForceStrategy) : DirectorForceStrategy.getValue();
    bool DumpManifest = (EnvDumpManifests != nullptr) || DirectorDumpManifests.getValue();
    unsigned LineNum = 0;
    if (DebugLoc DLoc = L.getStartLoc()) {
      LineNum = DLoc.getLine();
    }

    if (DumpManifest) {
      errs() << "[DIRECTOR_LOOP_MANIFEST] ID: " << MyLoopId << " | Line: " << LineNum << " | " << Fact.ManifestText << "\n";
      const char *EnvDumpOnly = std::getenv("DIRECTOR_DUMP_ONLY");
      if (EnvDumpOnly && std::string(EnvDumpOnly) == "1") {
        return PreservedAnalyses::all();
      }
    }

    OptimizationDirective Dir;
    if (TargetLoop > 0) {
      if (MyLoopId == TargetLoop) {
        if (EnvDirVF || EnvDirIF || EnvDirUF || EnvDirTF) {
          Dir.ShouldApply = true;
          Dir.VectorWidth = EnvDirVF ? std::atoi(EnvDirVF) : 1;
          Dir.InterleaveCount = EnvDirIF ? std::atoi(EnvDirIF) : 1;
          Dir.UnrollCount = EnvDirUF ? std::atoi(EnvDirUF) : 1;
          Dir.TailFolded = EnvDirTF ? (std::atoi(EnvDirTF) != 0) : false;
          Dir.TailFoldApplied = Dir.TailFolded;
          Dir.IsSafeguard = (Dir.VectorWidth <= 1 && Dir.InterleaveCount <= 1 && Dir.UnrollCount <= 1 && !Dir.TailFolded);
        } else if (ForceStrat >= 0 && ForceStrat <= 5) {
          Dir.ShouldApply = true;
          Dir.IsSafeguard = (ForceStrat == 0 || ForceStrat == 4);
          Dir.TailFolded = (ForceStrat == 5);
          Dir.TailFoldApplied = (ForceStrat == 5);
          if (ForceStrat == 0) {
            Dir.VectorWidth = 1; Dir.InterleaveCount = 1; Dir.UnrollCount = 1;
          } else if (ForceStrat == 1) {
            Dir.VectorWidth = 4; Dir.InterleaveCount = 1; Dir.UnrollCount = 1;
          } else if (ForceStrat == 2) {
            Dir.VectorWidth = 4; Dir.InterleaveCount = 2; Dir.UnrollCount = 2;
          } else if (ForceStrat == 3) {
            Dir.VectorWidth = 4; Dir.InterleaveCount = 4; Dir.UnrollCount = 1;
          } else if (ForceStrat == 4) {
            Dir.VectorWidth = 1; Dir.InterleaveCount = 1; Dir.UnrollCount = 4;
          } else if (ForceStrat == 5) {
            Dir.VectorWidth = 4; Dir.InterleaveCount = 1; Dir.UnrollCount = 1;
          }
        } else {
          return PreservedAnalyses::all();
        }
      } else {
        return PreservedAnalyses::all();
      }
    } else {
      Dir = Oracle.query(Fact);
    }

    // --- STEP 1 & 4: MICROARCHITECTURAL GUARDRAILS & REGISTER PRESSURE CLAMP ---
    // Inspect loop body instruction count and live ranges
    unsigned LoopInstCount = 0;
    for (BasicBlock *BB : L.blocks()) {
      LoopInstCount += BB->size();
    }

    // Query TargetTransformInfo for hardware vector register limits
    unsigned MaxVectorRegs = AR.TTI.getNumberOfRegisters(TargetTransformInfo::RGK_FixedWidthVector);
    if (MaxVectorRegs == 0) MaxVectorRegs = 16; // AVX2 default

    // Check for indirect subscript access, non-inbounds GEP, or non-unit strides
    bool HasIndirectOrStridedMemory = false;
    for (BasicBlock *BB : L.blocks()) {
      for (Instruction &I : *BB) {
        if (auto *GEP = dyn_cast<GetElementPtrInst>(&I)) {
          if (!GEP->isInBounds()) HasIndirectOrStridedMemory = true;
        }
      }
    }
    if (HasNonUnitStride) {
      HasIndirectOrStridedMemory = true;
    }

    // Guardrail A: If loop has indirect access or non-unit stride, wide unroll degrades cache and memory throughput
    if (HasIndirectOrStridedMemory && Dir.UnrollCount > 2) {
      Dir.UnrollCount = 2;
    }

    // Guardrail B: Complex multi-block control flow inside loop causes branch overhead and register spills
    if (L.getNumBlocks() > 2 && Dir.UnrollCount > 2) {
      Dir.UnrollCount = 2;
    }

    // Guardrail C: Decouple vector register pressure from scalar outer loops
    if (Dir.VectorWidth > 1) {
      // True vector pressure: vector accumulators * interleaving
      unsigned EstimatedVecRegs = (Fact.FlopCount / 2) * Dir.InterleaveCount;
      if (EstimatedVecRegs > MaxVectorRegs && Dir.UnrollCount > 2) {
        Dir.UnrollCount = 2; // Clamp to avoid spilling ymm0-ymm15
      }
    } else {
      // For scalar loops (VF=1), x86-64 has 16 general-purpose registers (RAX, RBX, R8-R15).
      // Allow outer loops in 2mm/3mm to unroll to UF=4 if basic block is compact!
      if (L.getLoopDepth() < 3 && LoopInstCount < 30) {
        // Keep predicted UF (even if UF=4) without clamping
      }
    }

    // --- STEP 2: CLEAN, UNIFIED DIRECTIVE INJECTION - NO SILENT BAILOUTS ---
    // Every decision predicted by the network or verified by compiler guardrails is explicitly realized in LLVM IR
    LLVMContext &Ctx = L.getHeader()->getContext();
    SmallVector<Metadata *, 8> Args;
    TempMDTuple TempNode = MDNode::getTemporary(Ctx, std::nullopt);
    Args.push_back(TempNode.get());

    // 1. Vectorization Width: Explicit metadata on ALL loops
    if (Dir.VectorWidth > 1) {
      Metadata *VecWidthMD[] = {
          MDString::get(Ctx, "llvm.loop.vectorize.width"),
          ConstantAsMetadata::get(ConstantInt::get(Type::getInt32Ty(Ctx), Dir.VectorWidth))
      };
      Args.push_back(MDNode::get(Ctx, VecWidthMD));

      Metadata *VecEnableMD[] = {
          MDString::get(Ctx, "llvm.loop.vectorize.enable"),
          ConstantAsMetadata::get(ConstantInt::getBool(Ctx, true))
      };
      Args.push_back(MDNode::get(Ctx, VecEnableMD));
    } else {
      // Explicitly enforce scalar width without suppressing downstream unrolling
      Metadata *VecWidthMD[] = {
          MDString::get(Ctx, "llvm.loop.vectorize.width"),
          ConstantAsMetadata::get(ConstantInt::get(Type::getInt32Ty(Ctx), 1))
      };
      Args.push_back(MDNode::get(Ctx, VecWidthMD));
    }

    // 2. Interleave Count
    if (Dir.InterleaveCount > 1) {
      Metadata *InterleaveMD[] = {
          MDString::get(Ctx, "llvm.loop.interleave.count"),
          ConstantAsMetadata::get(ConstantInt::get(Type::getInt32Ty(Ctx), Dir.InterleaveCount))
      };
      Args.push_back(MDNode::get(Ctx, InterleaveMD));
    }

    // 3. Unroll Factor
    if (Dir.UnrollCount > 1) {
      Metadata *UnrollMD[] = {
          MDString::get(Ctx, "llvm.loop.unroll.count"),
          ConstantAsMetadata::get(ConstantInt::get(Type::getInt32Ty(Ctx), Dir.UnrollCount))
      };
      Args.push_back(MDNode::get(Ctx, UnrollMD));

      Metadata *UnrollEnableMD[] = {
          MDString::get(Ctx, "llvm.loop.unroll.enable"),
          ConstantAsMetadata::get(ConstantInt::getBool(Ctx, true))
      };
      Args.push_back(MDNode::get(Ctx, UnrollEnableMD));
    }

    // 4. Force Predication / Masked Tail Folding
    if (Dir.TailFoldApplied) {
      Metadata *PredicateMD[] = {
          MDString::get(Ctx, "llvm.loop.vectorize.predicate.enable"),
          ConstantAsMetadata::get(ConstantInt::getBool(Ctx, true))
      };
      Args.push_back(MDNode::get(Ctx, PredicateMD));
    }

    MDNode *LoopID = MDNode::get(Ctx, Args);
    LoopID->replaceOperandWith(0, LoopID);
    L.setLoopID(LoopID);

    return PreservedAnalyses::none();
  }
};

} // namespace

extern "C" LLVM_ATTRIBUTE_WEAK ::llvm::PassPluginLibraryInfo
llvmGetPassPluginInfo() {
  return {
    LLVM_PLUGIN_API_VERSION,
    "MicroIRLoopDirectorDirectorUnroll",
    LLVM_VERSION_STRING,
    [](PassBuilder &PB) {
      PB.registerVectorizerStartEPCallback(
          [](FunctionPassManager &FPM, OptimizationLevel) {
            LoopPassManager LPM;
            LPM.addPass(MicroIRLoopDirectorDirectorPass());
            FPM.addPass(createFunctionToLoopPassAdaptor(std::move(LPM)));
          });
    }
  };
}
