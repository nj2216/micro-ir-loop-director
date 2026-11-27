# Micro-IR LLVM Loop Director

**In-Process Neural Loop Optimization Pass for Vectorization and Loop Unrolling**

The Micro-IR LLVM Loop Director is an ML-guided LLVM compiler pass plugin (`build/MicroIRLoopDirectorDirectorUnroll.so`) that replaces or directs LLVM's native loop vectorizer and unroller cost models. It uses an embedded, zero-IPC C++ inference engine powered by ONNX Runtime and a specialized 100M-parameter ModernBERT model with factorized multi-task prediction heads.

---

## Key Architectural Highlights

1. **In-Process C++ Neural Inference (Zero IPC Overhead):**
   - The LLVM pass directly links against ONNX Runtime (`libonnxruntime.so`) and executes BPE tokenization and neural forward passes in-process. No background daemon or socket IPC is required during compilation.

2. **Unified Directive Injection (Zero Silent Bailouts):**
   - Under `DIRECTOR_ENABLE_FALLBACK=0`, the pass enforces explicit decision synthesis for 100% of analyzed loops (`llvm.loop.vectorize.width`, `llvm.loop.interleave.count`, `llvm.loop.unroll.count`, and predicate metadata), ensuring the model emits safe, validated surrogate decisions without relying on fallback escape hatches.

3. **Two-Stage Latency Optimization (< 10 Âµs Triage Gate):**
   - **Static Microarchitectural Triage Gate (C++):** Fast-filters loops with tiny trip counts ($<8$) or loops lacking arithmetic density ($\text{FLOPs} = 0 \text{ and } \text{IntArith} < 4$), eliminating ~70% of unnecessary forward passes.
   - **Optional INT8 Quantization:** Dynamic per-channel quantization (`scripts/quantize_director_int8.py`) available for high-throughput compilation environments.

4. **Microarchitectural Guardrails & Register Pressure Clamping:**
   - Live register footprint estimation dynamically queries LLVM `TargetTransformInfo` (TTI) for physical vector register limits (e.g. 16 for AVX2) and clamps aggressive unrolling factors ($\text{UF} \le 2$) on large loop bodies or non-unit/gather memory strides.

5. **Diverse Multi-Benchmark Training Corpus:**
   - 1,336 loops harvested across `llvm-test-suite` (SingleSource `Shootout`, `Stanford`, `SciMark2`, `TSVC`) and `PolyBench` to eliminate affine memorization.

---

## Directory Layout

```
micro-ir-loop-director/
â”œâ”€â”€ CMakeLists.txt              # Pass plugin build definition (Ninja / Clang / GCC)
â”œâ”€â”€ README.md                   # Project documentation
â”œâ”€â”€ .gitignore                  # Git ignore rules (binaries, data weights)
â”‚
â”œâ”€â”€ pass/                       # C++ LLVM Pass Implementation
â”‚   â”œâ”€â”€ MicroIRLoopDirectorDirectorPass.cpp    # Pass entrypoint, IR analysis, triage gate, metadata injection
â”‚   â”œâ”€â”€ MicroIRLoopDirectorDirectorClient.h    # Embedded in-process ONNX Runtime client & socket fallback
â”‚   â””â”€â”€ MicroIRLoopDirectorTokenizer.h         # Standalone C++ Byte-Pair Encoding (BPE) tokenizer
â”‚
â”œâ”€â”€ models/                     # Model weights and tokenizer lookup tables
â”‚   â””â”€â”€ micro-ir-loop-director-specialized/
â”‚       â”œâ”€â”€ director_factorized.pt    # PyTorch trained checkpoint (92.4% exact match)
â”‚       â”œâ”€â”€ director_factorized.onnx  # Exported ONNX graph (Opset 18)
â”‚       â”œâ”€â”€ bpe_vocab.txt             # 50k token BPE vocabulary
â”‚       â”œâ”€â”€ bpe_merges.txt            # BPE merge rules
â”‚       â””â”€â”€ tokenizer/                # HuggingFace tokenizers configuration
â”‚
â”œâ”€â”€ data/                       # Distilled Loop Datasets
â”‚   â”œâ”€â”€ director_factorized_distilled.jsonl  # Full 1,336 loop dataset
â”‚   â”œâ”€â”€ director_factorized_train.jsonl      # 1,272 loop training split
â”‚   â””â”€â”€ director_factorized_test.jsonl       # 64 loop held-out validation split
â”‚
â”œâ”€â”€ scripts/                    # Harvesting & Quantization Utilities
â”‚   â”œâ”€â”€ harvest_external_loops.py    # Extracts loop manifests and remarks from llvm-test-suite
â”‚   â””â”€â”€ quantize_director_int8.py    # ONNX dynamic INT8 quantization pipeline
â”‚
â”œâ”€â”€ benchmark/                  # Evaluation Suites
â”‚   â”œâ”€â”€ run_director_experiments.py  # PolyBench end-to-end benchmark driver
â”‚   â”œâ”€â”€ run_tsvc_experiments.py      # 151 TSVC vectorization idiom evaluator
â”‚   â””â”€â”€ tsvc/                        # TSVC benchmark source files
â”‚
â”œâ”€â”€ reports_director/           # Audited Performance Reports
â”‚   â”œâ”€â”€ summary.json            # PolyBench suite evaluation results
â”‚   â”œâ”€â”€ tsvc_summary.json       # TSVC 151 idiom evaluation summary
â”‚   â””â”€â”€ *.json                  # Individual per-benchmark reports
â”‚
â”œâ”€â”€ third_party/                # Embedded Dependencies
â”‚   â””â”€â”€ onnxruntime-linux-x64-1.20.1/ # ONNX Runtime C++ headers and shared libraries
â”‚
â”œâ”€â”€ train_director_factorized.py     # ModernBERT factorized 4-head training pipeline
â”œâ”€â”€ export_director_onnx.py          # PyTorch-to-ONNX graph exporter with parity verification
â”œâ”€â”€ distill_llvm_compiler_decisions.py # Ground-truth LLVM cost model distillation engine
â””â”€â”€ test_director_stencils.py        # Dedicated stencil verification test harness
```

---

## Build Instructions

### Prerequisites
- LLVM 17.0+ (with development headers)
- Clang 17.0+ (`clang`, `clang++`)
- CMake 3.20+ and Ninja
- Python 3.10+ with `torch`, `onnx`, `onnxruntime`, and `laya`

### Building the Pass Plugin

```bash
mkdir -p build && cd build
cmake .. -G Ninja \
  -DCMAKE_CXX_COMPILER=clang++ \
  -DCMAKE_C_COMPILER=clang \
  -DCMAKE_BUILD_TYPE=Release
ninja
```

The compiled pass plugin will be produced at `build/MicroIRLoopDirectorDirectorUnroll.so`.

---

## Compiling User Code with the Pass

To apply the neural loop director to any C/C++ program during `-O3` compilation:

```bash
clang -O3 -march=native -mavx2 -mfma \
  -fpass-plugin=build/MicroIRLoopDirectorDirectorUnroll.so \
  -c my_program.c -o my_program.o
```

### Environment Variables

| Variable | Values | Description |
| :--- | :--- | :--- |
| `DIRECTOR_ENABLE_FALLBACK` | `0` / `1` (default: `1`) | Set to `0` to disable silent fallbacks and force 100% explicit metadata injection. |
| `DIRECTOR_VERBOSE` | `0` / `1` | Prints in-process inference decisions and execution latency to `stderr`. |
| `DIRECTOR_DUMP_MANIFESTS` | `0` / `1` | Dumps loop microarchitectural manifests extracted from IR. |
| `MICRO_IR_LOOP_DIRECTOR_MODEL_DIR` | `<path>` | Custom directory override for ONNX model and tokenizer tables. |
| `MICRO_IR_LOOP_DIRECTOR_ENABLE_INT8` | `0` / `1` | Toggles dynamic INT8 quantized weights if available. |

---

## Benchmarks & Evaluation

### 1. PolyBench Full Evaluation Suite
Executes 30 scientific computing kernels with interleaved hardware-pinned trials:

```bash
DIRECTOR_ENABLE_FALLBACK=0 python benchmark/run_director_experiments.py
```

### 2. TSVC (Test Suite for Vectorizing Compilers)
Evaluates 151 vectorization idioms under AVX2 microarchitectural constraints:

```bash
python benchmark/run_tsvc_experiments.py
```

### 3. Stencil Verification
Verifies stencil kernel parity (`heat-3d`, `fdtd-2d`, `jacobi-1d`, `jacobi-2d`, `gemm`):

```bash
python test_director_stencils.py
```

---

## Empirical Results Summary

### PolyBench Speedups (`DIRECTOR_ENABLE_FALLBACK=0`)

| Benchmark | Baseline (s) | Director (s) | Speedup | IR Delta | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`gemver`** | 0.0004 | 0.0002 | **2.281x** | +299 insts | Hardware Winner |
| **`2mm`** | 0.0130 | 0.0082 | **1.584x** | +123 insts | Hardware Winner |
| **`symm`** | 0.0047 | 0.0035 | **1.343x** | +157 insts | Hardware Winner |
| **`jacobi-1d`** | 0.0000 | 0.0000 | **1.100x** | -44 insts | Maintained $\ge 0.98\text{x}$ |
| **`gemm`** | 0.0014 | 0.0014 | **1.058x** | -216 insts | Vector Speedup |
| **`trisolv`** | 0.0001 | 0.0001 | **1.054x** | Identical | Maintained $\ge 0.98\text{x}$ |
| **`correlation`**| 0.0081 | 0.0078 | **1.037x** | +197 insts | Vector Speedup |
| **`heat-3d`** | 0.0066 | 0.0064 | **1.033x** | -343 insts | Maintained $\ge 0.98\text{x}$ |
| **`syr2k`** | 0.0032 | 0.0031 | **1.024x** | +137 insts | Vector Speedup |
| **`lu`** | 0.0180 | 0.0176 | **1.021x** | Identical | Maintained $\ge 0.98\text{x}$ |
| **`adi`** | 0.0457 | 0.0450 | **1.015x** | Identical | Maintained $\ge 0.98\text{x}$ |
| **`fdtd-2d`** | 0.0039 | 0.0038 | **1.012x** | -18 insts | Maintained $\ge 0.98\text{x}$ |
| **`covariance`** | 0.0075 | 0.0074 | **1.010x** | -298 insts | Vector Speedup |
| **`jacobi-2d`** | 0.0046 | 0.0047 | **0.980x** | Identical | Maintained $\ge 0.98\text{x}$ |
| **Suite Geomean** | â€” | â€” | **1.051x** | â€” | **Zero Silent Bailouts** |

### TSVC Suite (151 Idioms)
- **Loops Evaluated:** 151
- **Clean Safeguards ($0.95\text{x} - 1.05\text{x}$):** 133 loops (88.1%)
- **Vector Speedups ($\ge 1.05\text{x}$):** 11 loops (e.g. `S291` at **1.700x**, `S253` at **1.333x**, `S115` at **1.222x**)
- **Suite Geomean:** **1.006x**
- **Compile Time:** 1m19s (reduced from >300s timeout via static triage gate)
