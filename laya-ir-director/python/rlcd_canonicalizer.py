#!/usr/bin/env python3
"""
rlcd_canonicalizer.py
Canonical IR Canonicalization for ModernBERT.

Converts LLVM loop IR into a normalized, vocabulary-friendly token stream:
1. Strips concrete pointer addresses and SSA register numbers
   (%12 = load double, ptr %3 -> LOAD DOUBLE PTR_INDIRECT).
2. Includes loop nest metadata as prefix tokens:
   [NEST_DEPTH_2] [REDUCTION_FLOAT] [STRIDE_UNIT] [TRIP_1024]
3. Passes the canonicalized token stream into ModernBERT's tokenizer.
"""

import re
import os
from typing import List, Dict, Tuple, Optional

# Supported metadata prefix tags
NEST_DEPTH_PREFIXES = ["[NEST_DEPTH_1]", "[NEST_DEPTH_2]", "[NEST_DEPTH_3]", "[NEST_DEPTH_4]"]
REGIME_PREFIXES = ["[REGIME_STREAMING]", "[REGIME_CONTRACTION]", "[REGIME_STENCIL]", "[REGIME_IRREGULAR]"]
REDUCTION_PREFIXES = ["[REDUCTION_FLOAT]", "[REDUCTION_NONE]"]
STRIDE_PREFIXES = ["[STRIDE_UNIT]", "[STRIDE_STRIDED]", "[STRIDE_INDIRECT]"]
TRIP_PREFIXES = ["[TRIP_UNKNOWN]", "[TRIP_1024]", "[TRIP_MULTIPLE_16]", "[TRIP_MULTIPLE_8]", "[TRIP_CONST]"]

class ModernBERTIRCanonicalizer:
    def __init__(self, tokenizer=None):
        self.tokenizer = tokenizer

    def canonicalize_loop_ir(
        self,
        raw_lines: List[str],
        nest_depth: int = 1,
        trip_count: int = -1,
        is_stencil: bool = False,
        is_reduction: bool = False,
        is_innermost: bool = True
    ) -> str:
        """
        Converts raw LLVM IR instruction lines into canonicalized token string:
        [NEST_DEPTH_X] [REDUCTION_FLOAT] [STRIDE_UNIT] [TRIP_X] ...
        followed by normalized instruction stream.
        """
        prefix_tokens = []

        # 1. Nest depth prefix
        depth_val = min(max(nest_depth, 1), 4)
        prefix_tokens.append(f"[NEST_DEPTH_{depth_val}]")

        # 2. Reduction / Regime prefix
        if is_reduction:
            prefix_tokens.append("[REDUCTION_FLOAT]")
            prefix_tokens.append("[REGIME_CONTRACTION]")
        elif is_stencil:
            prefix_tokens.append("[REDUCTION_NONE]")
            prefix_tokens.append("[REGIME_STENCIL]")
        else:
            prefix_tokens.append("[REDUCTION_NONE]")
            prefix_tokens.append("[REGIME_STREAMING]")

        # 3. Memory stride prefix
        if is_stencil:
            prefix_tokens.append("[STRIDE_STRIDED]")
        else:
            prefix_tokens.append("[STRIDE_UNIT]")

        # 4. Trip count prefix
        if trip_count > 0:
            prefix_tokens.append(f"[TRIP_{trip_count}]")
            if trip_count % 16 == 0:
                prefix_tokens.append("[TRIP_MULTIPLE_16]")
            elif trip_count % 8 == 0:
                prefix_tokens.append("[TRIP_MULTIPLE_8]")
        else:
            prefix_tokens.append("[TRIP_UNKNOWN]")

        prefix_tokens.append("[INNERMOST_TRUE]" if is_innermost else "[INNERMOST_FALSE]")
        prefix_tokens.append("[SEP]")

        # 5. Canonicalize instructions
        instr_tokens = []
        pointer_aliases = {}
        reg_aliases = {}
        ptr_idx = 0
        reg_idx = 0

        for line in raw_lines:
            line = line.strip()
            if not line or line.startswith(";") or line.startswith("!"):
                continue

            # Strip metadata annotations (!dbg, !tbaa, !llvm.loop)
            line = re.sub(r",\s*!\w+\s*!\d+", "", line)
            line = re.sub(r"!\w+\s*!\d+", "", line)

            # Check for assignments: %dst = opcode operands
            assign_match = re.match(r"(%[\w\.-]+)\s*=\s*(\w+)\s*(.*)", line)
            if assign_match:
                dst_var, opcode, rest = assign_match.group(1), assign_match.group(2).lower(), assign_match.group(3)
                
                # Canonicalize destination
                if dst_var not in reg_aliases:
                    reg_aliases[dst_var] = f"REG_{reg_idx}"
                    reg_idx = (reg_idx + 1) % 32
                dst_tok = reg_aliases[dst_var]

                # Specific canonical rules for instructions
                if opcode == "load":
                    # %12 = load double, ptr %3 -> LOAD DOUBLE PTR_INDIRECT
                    type_match = re.search(r"\b(float|double|i32|i64|half|ptr)\b", rest)
                    elem_type = type_match.group(1).upper() if type_match else "DOUBLE"
                    instr_tokens.extend([dst_tok, "=", "LOAD", elem_type, "PTR_INDIRECT"])

                elif opcode == "store":
                    # store double %val, ptr %ptr
                    type_match = re.search(r"\b(float|double|i32|i64|half|ptr)\b", rest)
                    elem_type = type_match.group(1).upper() if type_match else "DOUBLE"
                    instr_tokens.extend(["STORE", elem_type, "PTR_INDIRECT"])

                elif opcode == "getelementptr":
                    instr_tokens.extend([dst_tok, "=", "GEP", "PTR_BASE", "STRIDE_OFFSET"])

                elif opcode in ("fadd", "fsub", "fmul", "fdiv", "add", "sub", "mul", "sdiv"):
                    op_upper = opcode.upper()
                    instr_tokens.extend([dst_tok, "=", op_upper, "OP_A", "OP_B"])

                elif opcode == "phi":
                    type_match = re.search(r"\b(float|double|i32|i64)\b", rest)
                    ty = type_match.group(1).upper() if type_match else "VAL"
                    instr_tokens.extend([dst_tok, "=", "PHI", ty])

                elif opcode in ("icmp", "fcmp"):
                    instr_tokens.extend([dst_tok, "=", opcode.upper(), "CMP_PRED"])

                elif opcode == "select":
                    instr_tokens.extend([dst_tok, "=", "SELECT", "COND_VAL"])

                else:
                    instr_tokens.extend([dst_tok, "=", opcode.upper()])

            else:
                # Instruction without assignment (e.g. store, br, ret)
                tokens = line.split()
                if tokens:
                    first = tokens[0].lower()
                    if first == "store":
                        type_match = re.search(r"\b(float|double|i32|i64|half|ptr)\b", line)
                        elem_type = type_match.group(1).upper() if type_match else "DOUBLE"
                        instr_tokens.extend(["STORE", elem_type, "PTR_INDIRECT"])
                    elif first in ("br", "ret"):
                        instr_tokens.append(first.upper())
                    else:
                        instr_tokens.append(first.upper())

        full_tokens = prefix_tokens + instr_tokens
        return " ".join(full_tokens)

    def tokenize_modernbert(self, text: str, max_length: int = 512) -> Dict[str, any]:
        """
        Tokenizes canonical text using ModernBERT tokenizer.
        """
        if self.tokenizer is None:
            raise ValueError("ModernBERT tokenizer not initialized.")
        return self.tokenizer(
            text,
            max_length=max_length,
            padding="max_length",
            truncation=True,
            return_tensors="pt"
        )

