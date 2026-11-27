import laya

print("[*] Loading MicroIRLoopDirector Typed-Decisions Model (1,024 Token Window)...")
agent = laya.load("convaiinnovations/laya", subfolder="typed-decisions")

# 3 Canonical In-Context Demonstrations (~250 tokens total)
few_shot_examples = [
    {
        "pattern": "Spatial Stencil Diffusion (e.g., Jacobi)",
        "ir_syntax": "%1 = load double, ptr %left; %2 = load double, ptr %right; %3 = fadd double %1, %2; store double %3",
        "optimal_action": "safeguard_registers",
        "reason": "Overlapping neighbor loads cause immediate register spills if unrolled."
    },
    {
        "pattern": "Dense Linear Algebra Matrix Multiplication (e.g., GEMM, 3MM)",
        "ir_syntax": "%1 = fmul <2 x double> %a, %b; %2 = fadd <2 x double> %acc, %1; store <2 x double> %2",
        "optimal_action": "maximize_throughput",
        "reason": "Independent vector FMA chains require 4x unrolling to saturate CPU execution pipelines."
    },
    {
        "pattern": "Vector Array Scaling / Stream",
        "ir_syntax": "%1 = load <2 x double>; %2 = fmul <2 x double> %1, %scalar; store <2 x double> %2",
        "optimal_action": "balanced_pipelining",
        "reason": "Memory streaming bound requires moderate 2x pipelining without code bloat."
    }
]

questions = {
    "compiler_action": {
        "type": "choice",
        "instructions": "Match the target loop to the most similar few-shot example and select the optimal compiler unroll action.",
        "criteria": {
            "maximize_throughput": "Unroll by 4. Matches the dense GEMM matrix multiplication example with independent vector FMA chains.",
            "balanced_pipelining": "Unroll by 2. Matches the array streaming example with balanced compute.",
            "safeguard_registers": "Keep loop rolled to factor 1. Matches the spatial stencil example with neighbor loads."
        }
    }
}

# Target Loop A: Real GEMM IR
state_gemm = {
    "demonstrations": few_shot_examples,
    "target_loop": {
        "llvm_ir": "%11 = fmul <2 x double> %9, %10\n%12 = fadd <2 x double> %8, %11\nstore <2 x double> %12, ptr %13",
        "trip_count": 1000
    }
}

# Target Loop B: Real Jacobi Stencil IR
state_jacobi = {
    "demonstrations": few_shot_examples,
    "target_loop": {
        "llvm_ir": "%1 = load double, ptr %prev_left\n%2 = load double, ptr %curr\n%3 = load double, ptr %next_right\n%4 = fadd double %1, %2\nstore double %4, ptr %dest",
        "trip_count": 500
    }
}

res_gemm = agent.predict(state_gemm, questions)
res_jacobi = agent.predict(state_jacobi, questions)

print("\n--- FEW-SHOT IN-CONTEXT RESULTS ---")
print("GEMM Decision   :", res_gemm["answers"]["compiler_action"]["choice"], 
      "\nProbabilities   :", res_gemm["answers"]["compiler_action"]["probabilities"])
print("\nJacobi Decision :", res_jacobi["answers"]["compiler_action"]["choice"], 
      "\nProbabilities   :", res_jacobi["answers"]["compiler_action"]["probabilities"])
