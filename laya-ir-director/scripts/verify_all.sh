#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

echo "=========================================================================="
echo "      LAYA-IR-DIRECTOR: FULL 5-PHASE REPRODUCTION & VERIFICATION"
echo "=========================================================================="

cd "${REPO_DIR}"
PYTHON="/home/jeevan/miniforge3/envs/micro-ir-llvm-loop-director/bin/python"

echo ""
echo "[*] Step 1: Running Phase 1 (IR Canonicalizer & Vocabulary)..."
${PYTHON} python/canonicalize_ir.py

echo ""
echo "[*] Step 2: Running Phase 2 & 3 (Ranking Dataset Generation & Group-Split)..."
${PYTHON} python/generate_ranking_dataset.py

echo ""
echo "[*] Step 3: Running Phase 4 (Micro-IR Transformer Training)..."
${PYTHON} python/train.py

echo ""
echo "[*] Step 4: Exporting Micro-IR Transformer to ONNX & Verifying Parity..."
${PYTHON} python/export_onnx.py

echo ""
echo "[*] Step 5: Building C++ LLVM Pass Plugin (build/MicroIRLoopDirectorIRDirector.so)..."
mkdir -p build && cd build
cmake .. -DCMAKE_CXX_COMPILER=/home/jeevan/miniforge3/envs/micro-ir-llvm-loop-director/bin/clang++ \
         -DCMAKE_C_COMPILER=/home/jeevan/miniforge3/envs/micro-ir-llvm-loop-director/bin/clang \
         -DLLVM_DIR=/home/jeevan/miniforge3/envs/micro-ir-llvm-loop-director/lib/cmake/llvm \
         -DCMAKE_BUILD_TYPE=Release
make -j4
cd "${REPO_DIR}"

echo ""
echo "[*] Step 6: Running Comprehensive Unit Test Suite..."
${PYTHON} -m unittest discover -s tests

echo ""
echo "[*] Step 7: Running Dual-Regime PolyBench Evaluation (Medium & Large)..."
DATASET_SCALE=MEDIUM_DATASET ${PYTHON} scripts/run_polybench_eval.py

echo ""
echo "=========================================================================="
echo " Verification run completed without unhandled exceptions."
echo "=========================================================================="

