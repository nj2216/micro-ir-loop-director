import laya

print("[*] Loading MicroIRLoopDirector Typed-Decisions Model...")
agent = laya.load("convaiinnovations/laya", subfolder="typed-decisions")

# Pure, clean states without conflicting few-shot label pollution
state_gemm = {
    "kernel": "matrix multiplication",
    "math": "vectorized multiply accumulate fma",
    "memory": "contiguous stream",
    "registers": "abundant headroom"
}

state_jacobi = {
    "kernel": "spatial stencil diffusion",
    "math": "neighbor averaging",
    "memory": "overlapping neighbor loads with high offset divergence",
    "registers": "exhausted register pressure"
}

# Distinct, non-overlapping criteria
questions = {
    "decision": {
        "type": "choice",
        "instructions": "Select the unroll strategy for this loop on x86-64.",
        "criteria": {
            "unroll_4x": "Apply to compute-bound linear algebra matrix multiplication with abundant vector registers and FMA math.",
            "unroll_2x": "Apply to balanced loops with moderate compute.",
            "safeguard_1x": "Apply to spatial stencils with overlapping neighbor loads and exhausted register pressure."
        }
    }
}

res_gemm = agent.predict(state_gemm, questions)
res_jacobi = agent.predict(state_jacobi, questions)

print("\n--- CLEAN ENCODER RESULTS ---")
print("GEMM Decision   :", res_gemm["answers"]["decision"]["choice"], 
      "\nProbabilities   :", res_gemm["answers"]["decision"]["probabilities"])
print("\nJacobi Decision :", res_jacobi["answers"]["decision"]["choice"], 
      "\nProbabilities   :", res_jacobi["answers"]["decision"]["probabilities"])
