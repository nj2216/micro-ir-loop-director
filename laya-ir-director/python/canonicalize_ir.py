#!/usr/bin/env python3
"""
canonicalize_ir.py
Phase 1: Canonical IR Representation & SSA Dataflow Canonicalizer
- Strips debug/redundant metadata
- Emits structured Microarchitectural Header Prefix Invariants
- Performs deterministic SSA Alpha-Renaming (%p0..%pN, %iv0..%ivN, %v0..%vN)
- Augments memory operations with SCEV-derived stride tokens (unit, strided, gather)
- Identifies floating-point reduction chains (<reassoc_candidate>)
- Emits hierarchical loop nest delimiters (<LOOP_NEST> ... </LOOP_NEST>)
- Manages canonical Micro-IR vocabulary (vocab.json, 1024 tokens)
"""

import re
import json
import os
from typing import List, Dict, Tuple, Optional

SPECIAL_TOKENS = ["<PAD>", "<UNK>", "<CLS>", "<SEP>", "<MASK>"]

HEADER_TOKENS = [
    "<DEPTH_1>", "<DEPTH_2>", "<DEPTH_3>", "<DEPTH_4>",
    "<TRIP_UNKNOWN>", "<TRIP_CONST>",
    "<TRIP_MULTIPLE_4>", "<TRIP_MULTIPLE_8>", "<TRIP_MULTIPLE_16>",
    "<INNERMOST_TRUE>", "<INNERMOST_FALSE>",
    "<REGIME_CONTRACTION>", "<REGIME_STENCIL>", "<REGIME_STREAMING>", "<REGIME_IRREGULAR>",
    "<REDUCTION_TRUE>", "<REDUCTION_FALSE>",
    "<STRIDE_UNIT>", "<STRIDE_STRIDED>", "<STRIDE_INDIRECT>",
    "<MEM_PRESSURE_LOW>", "<MEM_PRESSURE_HIGH>",
    "<MAX_VEC_WIDTH_256>", "<REG_LIMIT_16>",
    "<LOOP_NEST>", "</LOOP_NEST>",
    "<OUTER_BOUND>", "</OUTER_BOUND>",
    "<INNER_LOOP>", "</INNER_LOOP>",
    "<REASSOC_CANDIDATE>", "<REDUCTION_CHAIN>",
    "<L1_RESIDENT>", "<SPILL_RISK>"
]

OPCODES = [
    "load", "store", "alloca", "fence", "cmpxchg", "atomicrmw",
    "getelementptr", "fneg", "add", "fadd", "sub", "fsub", "mul", "fmul",
    "udiv", "sdiv", "fdiv", "urem", "srem", "frem",
    "shl", "lshr", "ashr", "and", "or", "xor",
    "extractelement", "insertelement", "shufflevector",
    "extractvalue", "insertvalue",
    "trunc", "zext", "sext", "fptrunc", "fpext", "fptoui", "fptosi", "uitofp", "sitofp",
    "ptrtoint", "inttoptr", "bitcast", "addrspacecast",
    "icmp", "fcmp", "phi", "select", "call", "va_arg",
    "ret", "br", "switch", "indirectbr", "invoke", "resume", "unreachable"
]

TYPES = [
    "void", "i1", "i8", "i16", "i32", "i64", "i128",
    "half", "float", "double", "fp128", "x86_fp80",
    "ptr", "float*", "double*", "i32*", "i64*",
    "v2f64", "v4f32", "v4f64", "v8f32", "v8f64"
]

REGISTERS = (
    [f"%p{i}" for i in range(32)] +
    [f"%iv{i}" for i in range(8)] +
    [f"%v{i}" for i in range(64)] +
    [f"#const_{c}" for c in [0, 1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, "other"]]
)

def build_default_vocab() -> Dict[str, int]:
    vocab = {}
    idx = 0
    for tok in SPECIAL_TOKENS + HEADER_TOKENS + OPCODES + TYPES + REGISTERS:
        if tok not in vocab:
            vocab[tok] = idx
            idx += 1
    # Pad vocabulary to a clean 1024 entries with reserved token slots
    while idx < 1024:
        vocab[f"<RESERVED_{idx}>"] = idx
        idx += 1
    return vocab

class IRCanonicalizer:
    def __init__(self, vocab_path: Optional[str] = None):
        if vocab_path and os.path.exists(vocab_path):
            with open(vocab_path, "r") as f:
                self.vocab = json.load(f)
        else:
            self.vocab = build_default_vocab()
        self.inv_vocab = {v: k for k, v in self.vocab.items()}

    def save_vocab(self, vocab_path: str):
        os.makedirs(os.path.dirname(os.path.abspath(vocab_path)), exist_ok=True)
        with open(vocab_path, "w") as f:
            json.dump(self.vocab, f, indent=2)

    def canonicalize_loop_ir(self, raw_lines: List[str], nest_depth: int = 1, trip_count: int = -1,
                             is_stencil: bool = False, is_reduction: bool = False,
                             is_innermost: bool = True) -> List[str]:
        """
        Takes raw LLVM IR instruction strings from a loop body and produces:
        1. Compiler-Derived Microarchitectural Header Prefix Invariants
        2. [SEP] Delimiter
        3. Canonical SSA Dataflow Stream with Alpha-Renaming and SCEV Stride Tagging
        """
        pointer_map = {}
        iv_map = {}
        val_map = {}
        
        p_count = 0
        iv_count = 0
        v_count = 0

        # --- 1. LLVM Static Analysis Invariants (Header Prefix) ---
        tokens = []
        tokens.append(f"<DEPTH_{min(nest_depth, 4)}>")
        if trip_count > 0:
            if trip_count % 16 == 0:
                tokens.append("<TRIP_MULTIPLE_16>")
            elif trip_count % 8 == 0:
                tokens.append("<TRIP_MULTIPLE_8>")
            elif trip_count % 4 == 0:
                tokens.append("<TRIP_MULTIPLE_4>")
            else:
                tokens.append("<TRIP_CONST>")
        else:
            tokens.append("<TRIP_UNKNOWN>")

        tokens.append("<INNERMOST_TRUE>" if is_innermost else "<INNERMOST_FALSE>")

        if is_reduction:
            tokens.append("<REGIME_CONTRACTION>")
            tokens.append("<REDUCTION_TRUE>")
        elif is_stencil:
            tokens.append("<REGIME_STENCIL>")
            tokens.append("<REDUCTION_FALSE>")
        else:
            tokens.append("<REGIME_STREAMING>")
            tokens.append("<REDUCTION_FALSE>")

        tokens.append("<STRIDE_STRIDED>" if is_stencil else "<STRIDE_UNIT>")
        tokens.append("<MEM_PRESSURE_HIGH>" if (is_stencil or nest_depth >= 3) else "<MEM_PRESSURE_LOW>")
        tokens.append("<MAX_VEC_WIDTH_256>")
        tokens.append("<REG_LIMIT_16>")
        tokens.append("<SEP>")

        # --- 2. Hierarchical Loop Delimiters ---
        tokens.append("<LOOP_NEST>")
        tokens.append(f"<DEPTH_{min(nest_depth, 4)}>")
        if nest_depth > 1:
            tokens.extend(["<OUTER_BOUND>", "<TRIP_CONST>" if trip_count > 0 else "<TRIP_UNKNOWN>"])
        tokens.append("<INNER_LOOP>")

        # Classify induction PHIs vs pointer parameters vs temporaries
        for line in raw_lines:
            line = line.strip()
            if not line or line.startswith(";") or line.startswith("!"):
                continue
            assign_match = re.match(r"(%[\w\.-]+)\s*=\s*(\w+)", line)
            if assign_match:
                reg, opcode = assign_match.group(1), assign_match.group(2)
                if opcode == "phi":
                    if "indvar" in reg.lower() or "iv" in reg.lower() or "i" in reg.lower() or iv_count == 0:
                        if reg not in iv_map:
                            iv_map[reg] = f"%iv{min(iv_count, 7)}"
                            iv_count += 1
                    else:
                        if reg not in val_map:
                            val_map[reg] = f"%v{min(v_count, 63)}"
                            v_count += 1
                elif opcode == "getelementptr":
                    ptr_base = re.search(r"getelementptr\s+(?:inbounds\s+)?[\w\*\s]+,\s+(%[\w\.-]+)", line)
                    if ptr_base:
                        pb = ptr_base.group(1)
                        if pb not in pointer_map:
                            pointer_map[pb] = f"%p{min(p_count, 31)}"
                            p_count += 1
                    if reg not in val_map:
                        val_map[reg] = f"%v{min(v_count, 63)}"
                        v_count += 1
                else:
                    if reg not in val_map:
                        val_map[reg] = f"%v{min(v_count, 63)}"
                        v_count += 1

        # Track unit-stride GEP pointers
        unit_stride_ptrs = set()
        for line in raw_lines:
            assign_match = re.match(r"(%[\w\.-]+)\s*=\s*getelementptr", line.strip())
            if assign_match:
                ptr_reg = assign_match.group(1)
                if any(iv in line for iv in iv_map.keys()) or "%i" in line or "indvar" in line.lower() or "%iv" in line:
                    unit_stride_ptrs.add(val_map.get(ptr_reg, ptr_reg))
                    unit_stride_ptrs.add(ptr_reg)

        # Second pass: Tokenize instructions
        instr_tokens = []
        body_has_unit = False
        body_has_strided = False
        body_has_indirect = False

        for line in raw_lines:
            line = line.strip()
            if not line or line.startswith(";") or line.startswith("!"):
                continue

            # Strip metadata annotations like !dbg, !tbaa, !llvm.loop
            line = re.sub(r",\s*!\w+\s*!\d+", "", line)
            line = re.sub(r"!\w+\s*!\d+", "", line)

            has_reassoc = ("fadd" in line and is_reduction)

            raw_tokens = re.findall(r"[\w\.-]+|[%#][\w\.-]+|[<>]", line)
            
            line_tokens = []
            for tok in raw_tokens:
                if tok in iv_map:
                    line_tokens.append(iv_map[tok])
                elif tok in pointer_map:
                    line_tokens.append(pointer_map[tok])
                elif tok in val_map:
                    line_tokens.append(val_map[tok])
                elif tok.startswith("%"):
                    if tok not in pointer_map:
                        pointer_map[tok] = f"%p{min(p_count, 31)}"
                        p_count += 1
                    line_tokens.append(pointer_map[tok])
                elif tok.isdigit() or (tok.startswith("-") and tok[1:].isdigit()):
                    v_int = int(tok)
                    if v_int in [0, 1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024]:
                        line_tokens.append(f"#const_{v_int}")
                    else:
                        line_tokens.append("#const_other")
                elif tok.lower() in self.vocab:
                    line_tokens.append(tok.lower())

            # Memory stride annotation matching LLVM SCEV
            if "load" in line:
                if is_stencil:
                    line_tokens.append("<STRIDE_STRIDED>")
                    body_has_strided = True
                elif any(tok in pointer_map.values() or tok in unit_stride_ptrs for tok in line_tokens) or is_reduction:
                    line_tokens.append("<STRIDE_UNIT>")
                    body_has_unit = True
                else:
                    line_tokens.append("<STRIDE_INDIRECT>")
                    body_has_indirect = True

            if has_reassoc:
                line_tokens.append("<REASSOC_CANDIDATE>")

            instr_tokens.extend(line_tokens)

        # Build consistent prefix header
        tokens = []
        tokens.append(f"<DEPTH_{min(nest_depth, 4)}>")
        if trip_count > 0:
            if trip_count % 16 == 0:
                tokens.append("<TRIP_MULTIPLE_16>")
            elif trip_count % 8 == 0:
                tokens.append("<TRIP_MULTIPLE_8>")
            elif trip_count % 4 == 0:
                tokens.append("<TRIP_MULTIPLE_4>")
            else:
                tokens.append("<TRIP_CONST>")
        else:
            tokens.append("<TRIP_UNKNOWN>")

        tokens.append("<INNERMOST_TRUE>" if is_innermost else "<INNERMOST_FALSE>")

        if is_reduction:
            tokens.append("<REGIME_CONTRACTION>")
            tokens.append("<REDUCTION_TRUE>")
        elif is_stencil:
            tokens.append("<REGIME_STENCIL>")
            tokens.append("<REDUCTION_FALSE>")
        else:
            tokens.append("<REGIME_STREAMING>")
            tokens.append("<REDUCTION_FALSE>")

        # Unify prefix stride with instruction body
        if body_has_indirect and not body_has_unit:
            tokens.append("<STRIDE_INDIRECT>")
        elif body_has_strided and not body_has_unit:
            tokens.append("<STRIDE_STRIDED>")
        else:
            tokens.append("<STRIDE_UNIT>")

        tokens.append("<MEM_PRESSURE_HIGH>" if (is_stencil or nest_depth >= 3) else "<MEM_PRESSURE_LOW>")
        tokens.append("<MAX_VEC_WIDTH_256>")
        tokens.append("<REG_LIMIT_16>")
        tokens.append("<SEP>")

        # Hierarchy delimiters + instruction stream
        tokens.append("<LOOP_NEST>")
        tokens.append(f"<DEPTH_{min(nest_depth, 4)}>")
        if nest_depth > 1:
            tokens.extend(["<OUTER_BOUND>", "<TRIP_CONST>" if trip_count > 0 else "<TRIP_UNKNOWN>"])
        tokens.append("<INNER_LOOP>")
        tokens.extend(instr_tokens)
        tokens.append("</INNER_LOOP>")
        if nest_depth > 1:
            tokens.append("</OUTER_BOUND>")
        tokens.append("</LOOP_NEST>")

        return tokens

    def encode(self, tokens: List[str], max_len: int = 512) -> Tuple[List[int], List[int]]:
        """
        Encodes token list to token IDs and attention mask.
        """
        ids = [self.vocab.get("<CLS>", 2)]
        for t in tokens:
            ids.append(self.vocab.get(t, self.vocab.get("<UNK>", 1)))
            if len(ids) >= max_len - 1:
                break
        ids.append(self.vocab.get("<SEP>", 3))
        
        pad_len = max_len - len(ids)
        mask = [1] * len(ids) + [0] * pad_len
        ids = ids + [self.vocab.get("<PAD>", 0)] * pad_len
        return ids, mask

if __name__ == "__main__":
    canonicalizer = IRCanonicalizer()
    vocab_file = os.path.join(os.path.dirname(__file__), "../models/vocab.json")
    canonicalizer.save_vocab(vocab_file)
    print(f"[+] Saved canonical Micro-IR vocabulary ({len(canonicalizer.vocab)} entries) to: {vocab_file}")

    sample_ir = [
        "%i.0 = phi i32 [ 0, %for.body.preheader ], [ %inc, %for.body ]",
        "%arrayidx = getelementptr inbounds double, double* %A, i64 %idxprom",
        "%0 = load double, double* %arrayidx, align 8",
        "%arrayidx1 = getelementptr inbounds double, double* %B, i64 %idxprom",
        "%1 = load double, double* %arrayidx1, align 8",
        "%mul = fmul double %0, %1",
        "%add = fadd double %acc.0, %mul",
        "%inc = add nsw i32 %i.0, 1"
    ]
    tokens = canonicalizer.canonicalize_loop_ir(sample_ir, nest_depth=2, trip_count=1024, is_reduction=True)
    print(f"[+] Canonical Token Stream ({len(tokens)} tokens):")
    print(" ".join(tokens))
    ids, mask = canonicalizer.encode(tokens, max_len=64)
    print(f"[+] Encoded IDs (first 16): {ids[:16]}")
