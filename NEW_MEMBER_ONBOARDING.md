# Welcome to the Micro-IR LLVM Loop Director: New-Member Onboarding

**Repository root:** `d:\Projects\micro-ir-llvm-loop-director`  
**Current host snapshot:** Windows with Python available, but LLVM/Clang, CMake, Ninja, Git, WSL2, and taskset are not currently usable from the Windows shell.

## 1. What This Project Is

The Micro-IR LLVM Loop Director is a compiler research project that uses machine learning to predict loop-optimization directives during LLVM compilation. The system can attach directives for vector width, interleaving, unrolling, reassociation, and tail handling.

The two main nested repositories are:

- [`micro-ir-loop-director/`](micro-ir-loop-director/): the first factorized/ModernBERT-style loop director.
- [`canonical-micro-ir-loop-director/`](canonical-micro-ir-loop-director/): the canonical-IR, Micro-IR Transformer, ModernBERT, and RLCD line.

The workspace root is not a Git repository. Always run Git commands inside one of the two nested repositories.

## 2. Recommended Environment

Use Ubuntu 22.04 or 24.04 on WSL2, a Linux VM, or a native Linux workstation.

The project is currently easier to use on Linux because the pass CMake files and scripts contain Linux-specific paths and use ELF shared libraries.

### Required Tools

- LLVM/Clang 17 or 18
- LLVM development headers
- CMake 3.20+
- Ninja or Make
- Python 3.10 or 3.11
- Git
- CPU affinity tools such as `taskset`
- ONNX Runtime shared libraries from `third_party/`

### Python Packages

Install the following in a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install \
  torch numpy scipy onnx onnxruntime transformers \
  lightgbm scikit-learn matplotlib tqdm
```

The exact package versions should be pinned before reproducible publication runs. The repository does not currently include a complete `requirements.txt` or environment lock file.

## 3. Linux / WSL2 Setup

From an Ubuntu shell:

```bash
sudo apt update
sudo apt install -y \
  build-essential cmake ninja-build git curl \
  python3 python3-pip python3-venv \
  clang llvm-dev libomp-dev
```

If LLVM 17 or 18 is not the default:

```bash
clang-17 --version
llvm-config-17 --version
clang++-17 --version
```

Use the matching LLVM 17/18 build on the CMake command line.

### Enter the Workspace

If the repository was cloned in the Windows workspace and WSL2 is enabled:

```bash
cd /mnt/d/Projects/micro-ir-llvm-loop-director
```

For a normal Linux clone:

```bash
git clone <REPOSITORY_URL> micro-ir-llvm-loop-director
cd micro-ir-llvm-loop-director
```

## 4. Read These Files First

1. [Workspace summary](PROJECT_SUMMARY.md)
2. [Research timeline](PROJECT_TIMELINE.md)
3. [IR Director final state](canonical-micro-ir-loop-director/PROJECT_FINAL_STATE.md)
4. [IR Director README](canonical-micro-ir-loop-director/README.md)
5. [Scientific audit](AUDIT.md)
6. [Publication draft](canonical-micro-ir-loop-director/RESEARCH_PUBLICATION_DRAFT.md)

The audit is important: do not treat every historical metric in a README or report as verified.

## 5. Verify the Environment

Run:

```bash
clang --version
llvm-config --version
cmake --version
ninja --version
python3 --version
python3 -c "import torch, onnx, onnxruntime, transformers, numpy, scipy; print('Python dependencies OK')"
```

Expected:

- Clang and LLVM versions match.
- CMake can find LLVM.
- ONNX Runtime imports successfully.
- Python dependencies import successfully.

## 6. Run the Smallest Tests

Start with tests that do not require rebuilding or benchmarking hardware:

```bash
cd canonical-micro-ir-loop-director
python3 -m unittest discover -s tests -p 'test_splits_leakage.py' -v
python3 -m unittest discover -s tests -p 'test_canonicalizer.py' -v
python3 -m unittest discover -s tests -p 'test_model_ranking.py' -v
python3 -m unittest discover -s tests -p 'test_onnx_inference.py' -v
python3 -m unittest discover -s tests -p 'test_rlcd.py' -v
```

Do not interpret these tests as hardware-performance verification. They validate structure, split membership, model shape, and basic inference.

## 7. Build the Pass

For `canonical-micro-ir-loop-director`:

```bash
cd /mnt/d/Projects/micro-ir-llvm-loop-director/canonical-micro-ir-loop-director

mkdir -p build
cd build

cmake .. \
  -DCMAKE_CXX_COMPILER=clang++ \
  -DCMAKE_C_COMPILER=clang \
  -DLLVM_DIR=$(llvm-config --cmakedir) \
  -DCMAKE_BUILD_TYPE=Release

cmake --build . -j"$(nproc)"
cd ..
```

Expected pass plugins:

- `build/MicroIRLoopDirectorIRDirector.so`
- `build/MicroIRLoopDirectorRLCD.so`

For `micro-ir-loop-director`:

```bash
cd ../micro-ir-loop-director
mkdir -p build
cd build

cmake .. \
  -DCMAKE_CXX_COMPILER=clang++ \
  -DCMAKE_C_COMPILER=clang \
  -DCMAKE_BUILD_TYPE=Release

cmake --build . -j"$(nproc)"
```

## 8. Important Path and Configuration Caveats

- `CMakeLists.txt` files contain hard-coded GCC and Miniforge paths.
- `canonical-micro-ir-loop-director/pass/MicroIRLoopDirectorIRDirectorPass.cpp` defaults to `$HOME/micro-ir-llvm-loop-director/canonical-micro-ir-loop-director`.
- Several scripts contain `/home/jeevan/...` or `~/polybench`.
- `verify_all.sh` references a fixed Python environment.
- The `.gitignore` rules and generated artifacts should be checked before commits.

Before a clean setup, parameterize or replace these paths with environment variables and repository-relative paths.

## 9. Suggested First-Week Tasks

### Day 1

- Clone or enter the workspace.
- Install Linux toolchain and Python environment.
- Read the summary and final-state documents.
- Run split-leakage tests.

### Day 2

- Build `MicroIRLoopDirectorIRDirector.so`.
- Build `MicroIRLoopDirectorRLCD.so`.
- Run canonicalizer and ONNX tests.

### Day 3

- Trace one loop through `MicroIRLoopDirectorIRDirectorPass.cpp`.
- Inspect canonical IR extraction and metadata merging.
- Enable verbose output on a small C program.

### Day 4

- Inspect the frozen train/validation/test manifests.
- Identify synthetic versus hardware-measured data.
- Review the forensic audit.

### Day 5

- Set up one reproducible benchmark baseline.
- Record compiler, CPU, frequency, trial count, and raw timings.
- Do not publish speedups until the provenance checks pass.

## 10. Recommended Development Workflow

1. Edit source in the appropriate nested repository.
2. Use repository-relative paths.
3. Run the smallest test covering the change.
4. Check model/dataset diffs before adding generated artifacts.
5. Keep benchmark reports reproducible from raw trial files.
6. Commit source and scripts separately from large generated model or binary artifacts.
7. Never cite a historical table until it has been independently reproduced.

## 11. Where to Ask for Help

When reporting an issue, include:

- OS and CPU model
- LLVM/Clang version
- CMake and Python versions
- exact command
- full compiler stderr
- pass environment variables
- loop function and kernel name
- whether the pass was trained or benchmarked from this checkout

## 12. Email Ready-to-Send Draft

**Subject:** Welcome to the Micro-IR LLVM Loop Director â€” project overview, setup, and first-week plan

Hi \<Name\>,

Welcome to the Micro-IR LLVM Loop Director project. The project studies ML-guided LLVM loop optimization. Our goal is to predict which loop transformations are likely to help on a target CPU and, importantly, abstain when the model is uncertain so that native `-O3` behavior remains the safe fallback.

The repository has two nested projects:

- `micro-ir-loop-director`: the first factorized loop-director implementation.
- `canonical-micro-ir-loop-director`: the canonical-IR, Micro-IR Transformer, ModernBERT, and RLCD implementation.

We recommend starting with `canonical-micro-ir-loop-director/PROJECT_FINAL_STATE.md`, followed by `PROJECT_SUMMARY.md` and `PROJECT_TIMELINE.md`. Please also read `AUDIT.md`, which records the scientific-provenance issues found in earlier reports and explains which historical numbers should not be treated as verified results.

The supported setup is Linux or WSL2 with LLVM/Clang 17 or 18, CMake, Ninja, Python 3.10/3.11, PyTorch, ONNX, ONNX Runtime, Transformers, and NumPy/SciPy. The repository currently contains Linux/WSL-oriented paths and no complete dependency lock file, so please treat `NEW_MEMBER_ONBOARDING.md` as the setup checklist and update it as we parameterize the paths.

For the first week:

1. Set up the toolchain and Python environment.
2. Run the split-leakage and canonicalization tests.
3. Build `MicroIRLoopDirectorIRDirector.so` and `MicroIRLoopDirectorRLCD.so`.
4. Trace one loop through canonicalization, inference, and metadata merging.
5. Inspect the data-splitting and distillation workflow.
6. Run one reproducible benchmark baseline with complete hardware and trial metadata.

Please do not cite any historical speedup from README/report files until it has been reproduced against a frozen split and raw paired timing logs.

I attached a repository-map visual and an end-to-end pipeline visual to help orient you.

Best,
\<Name\>

