import laya

print("[*] Loading MicroIRLoopDirector model...")
agent = laya.load("convaiinnovations/laya")

# A tight GEMM inner loop
state = {
    "loop_nest_depth": 2,
    "instruction_count": 16,
    "loads": 0,
    "stores": 1,
    "fp_ops": 1
}

questions = {
    "unroll_factor": {
        "type": "choice",
        "instructions": "Select optimal loop unroll factor.",
        "criteria": {
            "1": "Large loop body over 40 instructions or stencil with high memory loads.",
            "2": "Moderate size loop body with 20 to 40 instructions.",
            "4": "Compute-bound inner loop under 20 instructions with floating point operations.",
            "8": "Small compute loop with high constant trip count.",
            "16": "Tiny loop under 5 instructions."
        }
    }
}

res = agent.predict(state, questions)
ans = res["answers"]["unroll_factor"]

print("\n--- LAYA PREDICTION ---")
print(f"Chosen Factor    : {ans['choice']}x")
print(f"Probabilities    : {ans['probabilities']}")
print(f"Answer Confidence: {ans.get('answer_confidence', ans.get('confidence')):.4f}")
