import os
import sys
import json
import glob
import math

try:
    import matplotlib.pyplot as plt
except ImportError:
    print("[*] Installing matplotlib for publication plots...")
    os.system("pip install matplotlib")
    import matplotlib.pyplot as plt

REPORT_DIR = os.path.expanduser("~/micro-ir-llvm-loop-director/reports")
SUMMARY_FILE = os.path.join(REPORT_DIR, "summary.json")

data = []

# Prefer reading individual benchmark reports
json_files = glob.glob(f"{REPORT_DIR}/*.json")
bench_files = [f for f in json_files if not f.endswith("summary.json")]

if bench_files:
    for f in bench_files:
        try:
            with open(f, "r") as j:
                data.append(json.load(j))
        except Exception:
            pass
elif os.path.exists(SUMMARY_FILE):
    with open(SUMMARY_FILE, "r") as j:
        summary = json.load(j)
        data = summary.get("results", [])

if not data:
    print(f"[!] Error: No benchmark JSON files found in {REPORT_DIR}")
    sys.exit(1)

# Sort benchmarks alphabetically
data.sort(key=lambda x: x["benchmark"])

benchmarks = [d["benchmark"] for d in data]
speedups = [d["execution_metrics"]["speedup"] for d in data]
base_times = [d["execution_metrics"].get("baseline_time_sec", 0.0) for d in data]
laya_times = [d["execution_metrics"].get("laya_time_sec", 0.0) for d in data]
noise = [d["execution_metrics"].get("measurement_noise_std_pct", 0.0) for d in data]
bloat = [d["execution_metrics"].get("binary_size_bloat_pct", 0.0) for d in data]
unrolls = [", ".join([f"{k}x:{v}" for k, v in d.get("unroll_summary", {}).items()]) or "None" for d in data]

# Compute Geometric Mean
geomean = math.exp(sum(math.log(max(s, 1e-4)) for s in speedups) / len(speedups))

# 1. Generate Publication Speedup Bar Chart
plt.figure(figsize=(9, 4.5), dpi=300)
colors = ['#2ca02c' if s >= 1.0 else '#d62728' for s in speedups]

bars = plt.bar(benchmarks, speedups, color=colors, edgecolor='black', width=0.55, alpha=0.9)
plt.axhline(y=1.0, color='black', linestyle='--', linewidth=1.2, label='Clang -O3 Baseline (1.0x)')

# Annotate bars with exact speedup numbers
for bar, s in zip(bars, speedups):
    yval = bar.get_height()
    offset = 0.02 if s >= 1.0 else -0.05
    plt.text(bar.get_x() + bar.get_width()/2.0, yval + offset, f"{s:.3f}x", ha='center', va='bottom', fontsize=9, fontweight='bold')

plt.ylabel('Speedup over Clang -O3', fontsize=11, fontweight='bold')
plt.title(f'Evaluation of Fine-Tuned MicroIRLoopDirector-Guided Loop Unrolling (GeoMean: {geomean:.3f}x)', fontsize=12, fontweight='bold')
plt.xticks(rotation=30, ha='right', fontsize=10)
plt.ylim(min(0.7, min(speedups) - 0.1), max(1.3, max(speedups) + 0.1))
plt.grid(axis='y', linestyle=':', alpha=0.6)
plt.legend(loc='upper left', framealpha=0.9)
plt.tight_layout()

chart_path = os.path.join(REPORT_DIR, "speedup_chart.png")
plt.savefig(chart_path)
print(f"[+] Publication speedup chart saved to:\n    {chart_path}")

# 2. Generate Camera-Ready LaTeX Table (Booktabs format)
latex_table = "\\begin{table}[t]\n\\centering\n\\small\n"
latex_table += "\\caption{Empirical Performance Comparison: Stock Clang -O3 vs. Fine-Tuned MicroIRLoopDirector Guided Unrolling across PolyBench}\n"
latex_table += "\\label{tab:laya_results}\n"
latex_table += "\\begin{tabular}{lccccc}\n\\toprule\n"
latex_table += "\\textbf{Benchmark} & \\textbf{Base (s)} & \\textbf{MicroIRLoopDirector (s)} & \\textbf{Speedup} & \\textbf{Noise} & \\textbf{Unroll Decision} \\\\\n\\midrule\n"

for b, bt, lt, s, n, u in zip(benchmarks, base_times, laya_times, speedups, noise, unrolls):
    speedup_str = f"\\textbf{{{s:.3f}$\\times$}}" if s >= 1.0 else f"{s:.3f}$\\times$"
    latex_table += f"{b:<12} & {bt:.4f} & {lt:.4f} & {speedup_str} & $\\pm${n:.2f}\\% & {u} \\\\\n"

latex_table += "\\midrule\n"
latex_table += f"\\textbf{{Geometric Mean}} & â€” & â€” & \\textbf{{{geomean:.3f}$\\times$}} & â€” & â€” \\\\\n"
latex_table += "\\bottomrule\n\\end{tabular}\n\\end{table}\n"

tex_path = os.path.join(REPORT_DIR, "results_table.tex")
with open(tex_path, "w") as f:
    f.write(latex_table)

print(f"[+] Camera-ready LaTeX table saved to:\n    {tex_path}")
