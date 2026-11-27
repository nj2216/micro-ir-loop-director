import laya

print("[*] Loading ModernBERT Tokenizer...")
agent = laya.load("convaiinnovations/laya", subfolder="typed-decisions")
tok = agent.tok

raw_ir = "%19 = getelementptr inbounds [1100 x double], ptr %3, i64 %7, i64 %11, !tbaa !5"
clean_c = "C[i][j] += A[i][k] * B[k][j];"

tokens_ir = tok.encode(raw_ir)
tokens_c = tok.encode(clean_c)

print("\n--- TOKENIZER COMPARISON ---")
print(f"Raw IR Length      : {len(tokens_ir)} tokens (Fragmented, noisy)")
print(f"Clean C Code Length: {len(tokens_c)} tokens (High-density, semantic)")

print(f"\nRaw IR Tokens (first 10)  : {[tok.id_to_token(i) if hasattr(tok, 'id_to_token') else i for i in tokens_ir[:10]]}")
print(f"Clean C Tokens (all)      : {[tok.id_to_token(i) if hasattr(tok, 'id_to_token') else i for i in tokens_c]}")
