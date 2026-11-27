#pragma once

#include "llvm/Analysis/LoopInfo.h"
#include "llvm/Analysis/ScalarEvolution.h"
#include "llvm/Analysis/ScalarEvolutionExpressions.h"
#include "llvm/Analysis/TargetTransformInfo.h"
#include "llvm/IR/Instructions.h"
#include "llvm/IR/Constants.h"
#include <string>
#include <vector>
#include <unordered_map>
#include <algorithm>

namespace laya {

struct CanonicalLoopIR {
  std::vector<std::string> Tokens;
  unsigned NestDepth = 1;
  int64_t TripCount = -1;
  bool IsReduction = false;
  bool IsStencil = false;
  bool IsInnermost = true;
};

class CanonicalIRExtractor {
public:
  static CanonicalLoopIR extract(llvm::Loop &L, llvm::ScalarEvolution &SE, llvm::TargetTransformInfo &TTI) {
    CanonicalLoopIR Result;
    Result.NestDepth = L.getLoopDepth();
    Result.IsInnermost = L.isInnermost();

    // 1. Trip count via SCEV
    if (SE.hasLoopInvariantBackedgeTakenCount(&L)) {
      const llvm::SCEV *BackedgeCount = SE.getBackedgeTakenCount(&L);
      if (auto *ConstCount = llvm::dyn_cast<llvm::SCEVConstant>(BackedgeCount)) {
        Result.TripCount = ConstCount->getAPInt().getSExtValue() + 1;
      }
    }

    // 2. Identify Induction PHIs, base pointers, and reduction candidates
    std::unordered_map<const llvm::Value*, std::string> ValueMap;
    unsigned p_idx = 0;
    unsigned iv_idx = 0;
    unsigned v_idx = 0;
    unsigned NumLoads = 0;

    bool HasUnitStride = false;
    bool HasStrided = false;
    bool HasIndirect = false;

    for (llvm::BasicBlock *BB : L.blocks()) {
      for (llvm::Instruction &I : *BB) {
        if (auto *PN = llvm::dyn_cast<llvm::PHINode>(&I)) {
          if (SE.isSCEVable(PN->getType())) {
            const llvm::SCEV *S = SE.getSCEV(PN);
            if (llvm::isa<llvm::SCEVAddRecExpr>(S) && iv_idx < 8) {
              ValueMap[PN] = "%iv" + std::to_string(iv_idx++);
              continue;
            }
          }
          if (PN->getType()->isFloatingPointTy()) {
            Result.IsReduction = true;
          }
          if (v_idx < 64) ValueMap[PN] = "%v" + std::to_string(v_idx++);
        } else if (auto *GEP = llvm::dyn_cast<llvm::GetElementPtrInst>(&I)) {
          llvm::Value *PtrOp = GEP->getPointerOperand();
          if (L.isLoopInvariant(PtrOp) && ValueMap.find(PtrOp) == ValueMap.end() && p_idx < 32) {
            ValueMap[PtrOp] = "%p" + std::to_string(p_idx++);
          }
          if (v_idx < 64) ValueMap[&I] = "%v" + std::to_string(v_idx++);
        } else if (!I.getType()->isVoidTy()) {
          if (v_idx < 64) ValueMap[&I] = "%v" + std::to_string(v_idx++);
        }

        if (auto *LoadI = llvm::dyn_cast<llvm::LoadInst>(&I)) {
          NumLoads++;
          const llvm::SCEV *PtrSCEV = SE.getSCEV(LoadI->getPointerOperand());
          if (auto *AR = llvm::dyn_cast<llvm::SCEVAddRecExpr>(PtrSCEV)) {
            if (AR->getLoop() == &L) {
              const llvm::SCEV *Step = AR->getStepRecurrence(SE);
              if (auto *ConstStep = llvm::dyn_cast<llvm::SCEVConstant>(Step)) {
                int64_t StepVal = ConstStep->getAPInt().getSExtValue();
                if (StepVal == 4 || StepVal == 8) {
                  HasUnitStride = true;
                } else {
                  HasStrided = true;
                }
              } else {
                HasStrided = true;
              }
            } else {
              HasUnitStride = true;
            }
          } else {
            HasIndirect = true;
          }
        }
      }
    }

    if (NumLoads >= 4 && !Result.IsReduction) {
      Result.IsStencil = true;
    }

    if (Result.IsReduction) {
      Result.IsStencil = false;
    }

    // --- 3. STATIC MICROARCHITECTURAL HEADER PREFIX TOKENS ---
    Result.Tokens.push_back("<DEPTH_" + std::to_string(std::min(Result.NestDepth, 4u)) + ">");

    if (Result.TripCount > 0) {
      if (Result.TripCount % 16 == 0) Result.Tokens.push_back("<TRIP_MULTIPLE_16>");
      else if (Result.TripCount % 8 == 0) Result.Tokens.push_back("<TRIP_MULTIPLE_8>");
      else if (Result.TripCount % 4 == 0) Result.Tokens.push_back("<TRIP_MULTIPLE_4>");
      else Result.Tokens.push_back("<TRIP_CONST>");
    } else {
      uint64_t Mult = SE.getSmallConstantTripMultiple(&L);
      if (Mult % 16 == 0 && Mult > 0) Result.Tokens.push_back("<TRIP_MULTIPLE_16>");
      else if (Mult % 8 == 0 && Mult > 0) Result.Tokens.push_back("<TRIP_MULTIPLE_8>");
      else Result.Tokens.push_back("<TRIP_UNKNOWN>");
    }

    Result.Tokens.push_back(Result.IsInnermost ? "<INNERMOST_TRUE>" : "<INNERMOST_FALSE>");

    if (Result.IsReduction) {
      Result.Tokens.push_back("<REGIME_CONTRACTION>");
      Result.Tokens.push_back("<REDUCTION_TRUE>");
    } else if (Result.IsStencil) {
      Result.Tokens.push_back("<REGIME_STENCIL>");
      Result.Tokens.push_back("<REDUCTION_FALSE>");
    } else {
      Result.Tokens.push_back("<REGIME_STREAMING>");
      Result.Tokens.push_back("<REDUCTION_FALSE>");
    }

    std::string StridePrefix = "<STRIDE_UNIT>";
    if (HasIndirect && !HasUnitStride) StridePrefix = "<STRIDE_INDIRECT>";
    else if (HasStrided && !HasUnitStride) StridePrefix = "<STRIDE_STRIDED>";
    else if (HasUnitStride) StridePrefix = "<STRIDE_UNIT>";
    else if (HasStrided) StridePrefix = "<STRIDE_STRIDED>";
    else if (HasIndirect) StridePrefix = "<STRIDE_INDIRECT>";
    Result.Tokens.push_back(StridePrefix);

    Result.Tokens.push_back((Result.IsStencil || Result.NestDepth >= 3) ? "<MEM_PRESSURE_HIGH>" : "<MEM_PRESSURE_LOW>");
    Result.Tokens.push_back("<MAX_VEC_WIDTH_256>");
    Result.Tokens.push_back("<REG_LIMIT_16>");
    Result.Tokens.push_back("<SEP>");

    // --- 4. HIERARCHICAL LOOP DELIMITERS & INSTRUCTIONS ---
    Result.Tokens.push_back("<LOOP_NEST>");
    Result.Tokens.push_back("<DEPTH_" + std::to_string(std::min(Result.NestDepth, 4u)) + ">");
    if (Result.NestDepth > 1) {
      Result.Tokens.push_back("<OUTER_BOUND>");
      Result.Tokens.push_back(Result.TripCount > 0 ? "<TRIP_CONST>" : "<TRIP_UNKNOWN>");
    }
    Result.Tokens.push_back("<INNER_LOOP>");

    // Tokenize instructions
    for (llvm::BasicBlock *BB : L.blocks()) {
      for (llvm::Instruction &I : *BB) {
        std::string Opcode = I.getOpcodeName();
        std::transform(Opcode.begin(), Opcode.end(), Opcode.begin(), ::tolower);

        // Assigned register
        if (ValueMap.count(&I)) {
          Result.Tokens.push_back(ValueMap[&I]);
        }
        Result.Tokens.push_back(Opcode);

        // Type
        std::string TypeStr = "void";
        if (I.getType()->isFloatTy()) TypeStr = "float";
        else if (I.getType()->isDoubleTy()) TypeStr = "double";
        else if (I.getType()->isIntegerTy(32)) TypeStr = "i32";
        else if (I.getType()->isIntegerTy(64)) TypeStr = "i64";
        Result.Tokens.push_back(TypeStr);

        // Operands
        for (unsigned op = 0; op < I.getNumOperands(); ++op) {
          llvm::Value *OpVal = I.getOperand(op);
          if (ValueMap.count(OpVal)) {
            Result.Tokens.push_back(ValueMap[OpVal]);
          } else if (auto *CI = llvm::dyn_cast<llvm::ConstantInt>(OpVal)) {
            int64_t C = CI->getSExtValue();
            if (C >= 0 && C <= 1024 && (C == 0 || (C & (C - 1)) == 0)) {
              Result.Tokens.push_back("#const_" + std::to_string(C));
            } else {
              Result.Tokens.push_back("#const_other");
            }
          }
        }

        // Memory Stride Tagging via SCEV
        if (auto *LoadI = llvm::dyn_cast<llvm::LoadInst>(&I)) {
          const llvm::SCEV *PtrSCEV = SE.getSCEV(LoadI->getPointerOperand());
          if (auto *AR = llvm::dyn_cast<llvm::SCEVAddRecExpr>(PtrSCEV)) {
            if (AR->getLoop() == &L) {
              const llvm::SCEV *Step = AR->getStepRecurrence(SE);
              if (auto *ConstStep = llvm::dyn_cast<llvm::SCEVConstant>(Step)) {
                int64_t StepVal = ConstStep->getAPInt().getSExtValue();
                if (StepVal == 4 || StepVal == 8) {
                  Result.Tokens.push_back("<STRIDE_UNIT>");
                } else {
                  Result.Tokens.push_back("<STRIDE_STRIDED>");
                }
              } else {
                Result.Tokens.push_back("<STRIDE_STRIDED>");
              }
            } else {
              Result.Tokens.push_back("<STRIDE_UNIT>");
            }
          } else {
            Result.Tokens.push_back("<STRIDE_INDIRECT>");
          }
        }

        // Floating-point reduction reassoc candidate
        if (Opcode == "fadd" && Result.IsReduction) {
          Result.Tokens.push_back("<REASSOC_CANDIDATE>");
        }
      }
    }

    Result.Tokens.push_back("</INNER_LOOP>");
    if (Result.NestDepth > 1) {
      Result.Tokens.push_back("</OUTER_BOUND>");
    }
    Result.Tokens.push_back("</LOOP_NEST>");

    return Result;
  }

  static std::vector<std::string> extractModernBERTTokens(llvm::Loop &L, llvm::ScalarEvolution &SE, llvm::TargetTransformInfo &TTI) {
    std::vector<std::string> Tokens;
    unsigned NestDepth = L.getLoopDepth();
    bool IsInnermost = L.isInnermost();
    int64_t TripCount = -1;

    if (SE.hasLoopInvariantBackedgeTakenCount(&L)) {
      const llvm::SCEV *BackedgeCount = SE.getBackedgeTakenCount(&L);
      if (auto *ConstCount = llvm::dyn_cast<llvm::SCEVConstant>(BackedgeCount)) {
        TripCount = ConstCount->getAPInt().getSExtValue() + 1;
      }
    }

    bool IsReduction = false;
    bool HasUnitStride = false;
    bool HasStrided = false;
    unsigned NumLoads = 0;

    for (llvm::BasicBlock *BB : L.blocks()) {
      for (llvm::Instruction &I : *BB) {
        if (auto *PN = llvm::dyn_cast<llvm::PHINode>(&I)) {
          if (PN->getType()->isFloatingPointTy()) {
            IsReduction = true;
          }
        }
        if (auto *LoadI = llvm::dyn_cast<llvm::LoadInst>(&I)) {
          NumLoads++;
          const llvm::SCEV *PtrSCEV = SE.getSCEV(LoadI->getPointerOperand());
          if (auto *AR = llvm::dyn_cast<llvm::SCEVAddRecExpr>(PtrSCEV)) {
            if (AR->getLoop() == &L) {
              const llvm::SCEV *Step = AR->getStepRecurrence(SE);
              if (auto *ConstStep = llvm::dyn_cast<llvm::SCEVConstant>(Step)) {
                int64_t StepVal = ConstStep->getAPInt().getSExtValue();
                if (StepVal == 4 || StepVal == 8) {
                  HasUnitStride = true;
                } else {
                  HasStrided = true;
                }
              }
            }
          }
        }
      }
    }

    bool IsStencil = (NumLoads >= 4 && !IsReduction);

    // Prefix tokens
    Tokens.push_back("[NEST_DEPTH_" + std::to_string(std::min(NestDepth, 4u)) + "]");
    if (IsReduction) {
      Tokens.push_back("[REDUCTION_FLOAT]");
      Tokens.push_back("[REGIME_CONTRACTION]");
    } else if (IsStencil) {
      Tokens.push_back("[REDUCTION_NONE]");
      Tokens.push_back("[REGIME_STENCIL]");
    } else {
      Tokens.push_back("[REDUCTION_NONE]");
      Tokens.push_back("[REGIME_STREAMING]");
    }

    if (IsStencil || (HasStrided && !HasUnitStride)) {
      Tokens.push_back("[STRIDE_STRIDED]");
    } else {
      Tokens.push_back("[STRIDE_UNIT]");
    }

    if (TripCount == 1024) {
      Tokens.push_back("[TRIP_1024]");
    } else if (TripCount > 0 && TripCount % 16 == 0) {
      Tokens.push_back("[TRIP_MULTIPLE_16]");
    } else if (TripCount > 0) {
      Tokens.push_back("[TRIP_CONST]");
    } else {
      Tokens.push_back("[TRIP_UNKNOWN]");
    }

    Tokens.push_back(IsInnermost ? "[INNERMOST_TRUE]" : "[INNERMOST_FALSE]");
    Tokens.push_back("[SEP]");

    // Normalized instruction stream stripping concrete register and pointer addresses
    unsigned RegCounter = 0;
    for (llvm::BasicBlock *BB : L.blocks()) {
      for (llvm::Instruction &I : *BB) {
        std::string Opcode = I.getOpcodeName();
        std::transform(Opcode.begin(), Opcode.end(), Opcode.begin(), ::toupper);

        if (llvm::isa<llvm::LoadInst>(&I)) {
          Tokens.push_back("REG_" + std::to_string(RegCounter++ % 32));
          Tokens.push_back("=");
          Tokens.push_back("LOAD");
          Tokens.push_back(I.getType()->isDoubleTy() ? "DOUBLE" : "FLOAT");
          Tokens.push_back("PTR_INDIRECT");
        } else if (llvm::isa<llvm::StoreInst>(&I)) {
          Tokens.push_back("STORE");
          Tokens.push_back(I.getOperand(0)->getType()->isDoubleTy() ? "DOUBLE" : "FLOAT");
          Tokens.push_back("PTR_INDIRECT");
        } else if (llvm::isa<llvm::GetElementPtrInst>(&I)) {
          Tokens.push_back("REG_" + std::to_string(RegCounter++ % 32));
          Tokens.push_back("=");
          Tokens.push_back("GEP");
          Tokens.push_back("PTR_BASE");
          Tokens.push_back("STRIDE_OFFSET");
        } else if (I.isBinaryOp()) {
          Tokens.push_back("REG_" + std::to_string(RegCounter++ % 32));
          Tokens.push_back("=");
          Tokens.push_back(Opcode);
          Tokens.push_back("OP_A");
          Tokens.push_back("OP_B");
        } else if (llvm::isa<llvm::PHINode>(&I)) {
          Tokens.push_back("REG_" + std::to_string(RegCounter++ % 32));
          Tokens.push_back("=");
          Tokens.push_back("PHI");
        } else if (llvm::isa<llvm::BranchInst>(&I)) {
          Tokens.push_back("BR");
        }
      }
    }

    return Tokens;
  }
};

} // namespace laya
