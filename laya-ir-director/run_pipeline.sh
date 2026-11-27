#!/usr/bin/env bash
set -e

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_ROOT"

echo "================================================================="
echo "   LAYA-RLCD: ModernBERT Compiler Loop Optimization Pipeline     "
echo "================================================================="

# 1. Build C++ LLVM Pass Plugin
echo "[1/5] Building C++ LLVM Pass Plugins with CMake..."
cmake -B build -S . -DCMAKE_BUILD_TYPE=Release
cmake --build build -j"$(nproc)"

# 2. Check ModernBERT Base Weights
echo "[2/5] Checking ModernBERT Base Assets..."
if [ ! -f "models/modernbert_base/model.safetensors" ]; then
    echo "[-] Downloading ModernBERT-base model weights..."
    mkdir -p models/modernbert_base
    curl -L -o models/modernbert_base/model.safetensors \
        https://huggingface.co/answerdotai/ModernBERT-base/resolve/main/model.safetensors
fi

# 3. Export Tokenizer Vocabulary
if [ ! -f "models/modernbert_vocab.json" ]; then
    echo "[-] Exporting ModernBERT vocabulary map..."
    python3 -c "
import json
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained('models/modernbert_base', local_files_only=True)
with open('models/modernbert_vocab.json', 'w') as f:
    json.dump(tok.get_vocab(), f)
"
fi

# 4. Train RLCD Model (Phase 1 Distillation + Phase 2 Calibration)
echo "[3/5] Running RLCD Model Training & Calibration..."
python3 python/rlcd_train.py \
    --epochs 5 \
    --lr 2e-5 \
    --confidence-margin 0.05 \
    --regression-penalty 2.5

# 5. Export to ONNX
echo "[4/5] Exporting Trained Model to Optimized ONNX Graph..."
python3 python/rlcd_export_onnx.py \
    --input models/modernbert_rlcd_checkpoint.pt \
    --output models/modernbert_rlcd.onnx

# 6. Execute Full Test Suite
echo "[5/5] Executing RLCD Verification Test Suite..."
python3 -m unittest discover tests -v

echo "================================================================="
echo "   Pipeline Completed Successfully! Ready for Compilation.       "
echo "================================================================="

