import laya
import numpy as np

print("[*] Loading MicroIRLoopDirector...")
agent = laya.load("convaiinnovations/laya", subfolder="typed-decisions")

# 1. State: High-contrast technical facts
state_gemm = {
    "kernel": "dense matrix multiplication",
    "compute_intensity": "pure compute bound FMA vector pipelines",
    "register_pressure": "abundant vector register headroom"
}

state_jacobi = {
    "kernel": "spatial stencil diffusion",
    "compute_intensity": "memory bandwidth bound with spatial neighbor loads",
    "register_pressure": "exhausted register file hazard"
}

# 2. Polarized, non-overlapping criteria
questions = {
    "decision": {
        "type": "choice",
        "instructions": "Select the compiler action for an x86-64 target.",
        "criteria": {
            "unroll_4x": "MAXIMIZE_THROUGHPUT: Compute-dense linear algebra matrix multiplication with abundant vector registers and FMA pipelines.",
            "safeguard_1x": "SAFEGUARD_REGISTERS: Spatial stencil with destructive neighbor loads, high cache hazard, and exhausted register pressure."
        }
    }
}

# Helper: Temperature Scaling function
def sharpen_probabilities(probs_dict, temperature=0.25):
    labels = list(probs_dict.keys())
    # Reconstruct raw logits: log(p)
    raw_logits = np.array([np.log(max(probs_dict[k], 1e-7)) for k in labels])
    # Apply Temperature Scaling: z / T
    scaled_logits = raw_logits / temperature
    # Re-normalize with Softmax
    exp_logits = np.exp(scaled_logits - np.max(scaled_logits))
    new_probs = exp_logits / np.sum(exp_logits)
    return {k: round(float(v), 4) for k, v in zip(labels, new_probs)}

res_gemm = agent.predict(state_gemm, questions)
res_jacobi = agent.predict(state_jacobi, questions)

raw_gemm = res_gemm["answers"]["decision"]["probabilities"]
raw_jacobi = res_jacobi["answers"]["decision"]["probabilities"]

sharp_gemm = sharpen_probabilities(raw_gemm, temperature=0.25)
sharp_jacobi = sharpen_probabilities(raw_jacobi, temperature=0.25)

print("\n--- BEFORE (Raw Uncalibrated Probabilities) ---")
print("GEMM Raw   :", raw_gemm)
print("Jacobi Raw :", raw_jacobi)

print("\n--- AFTER (Calibrated Temperature T=0.25) ---")
print("GEMM Skewed   :", sharp_gemm, "--> Top Choice Confidence:", max(sharp_gemm.values()))
print("Jacobi Skewed :", sharp_jacobi, "--> Top Choice Confidence:", max(sharp_jacobi.values()))
