#!/usr/bin/env python3
"""
scripts/generate_paper_tables.py
Generates publication-ready LaTeX tables (ACM / IEEE format) from empirical benchmark results.
Produces:
- paper_outputs/table_main_speedup.tex (Table 1: Main kernel speedups, delta IR, binary deltas)
- paper_outputs/table_risk_coverage.tex (Table 2: Selective prediction risk-coverage trade-off)
"""

import os
import sys
import json
import argparse
import numpy as np

def generate_main_speedup_table(data, output_path):
    table_rows = data.get("main_speedup_table", [])
    if not table_rows:
        print("[!] No main_speedup_table rows found in input JSON.")
        return

    speedups = [r["speedup"] for r in table_rows]
    geomean = float(np.exp(np.mean([np.log(max(s, 1e-4)) for s in speedups]))) if speedups else 1.0
    applied_count = sum(1 for r in table_rows if r["action"] == "APPLIED")
    coverage_pct = (applied_count / len(table_rows) * 100.0) if table_rows else 0.0

    lines = []
    lines.append(r"\begin{table*}[t]")
    lines.append(r"\centering")
    lines.append(r"\small")
    lines.append(r"\caption{End-to-End Performance Evaluation of MicroIRLoopDirector-RLCD versus Clang -O3 baseline.}")
    lines.append(r"\label{tab:main_speedup}")
    lines.append(r"\begin{tabular}{llrrrrrcc}")
    lines.append(r"\toprule")
    lines.append(r"\textbf{Benchmark} & \textbf{Category} & \textbf{-O3 Time (s)} & \textbf{RLCD Time (s)} & \textbf{Speedup} & \textbf{$\Delta$ IR} & \textbf{$\Delta$ Bin (\%)} & \textbf{Action} \\")
    lines.append(r"\midrule")

    for r in table_rows:
        bm = r["benchmark"]
        cat = r["category"]
        t_o3 = f"{r['time_o3_sec']:.5f}"
        t_rlcd = f"{r['time_rlcd_sec']:.5f}"
        sp = f"\\textbf{{{r['speedup']:.3f}$\\times$}}"
        delta_ir = f"{r['delta_ir']:+d}"
        delta_bin = f"{r['delta_bin_pct']:+.1f}\\%"
        action = r["action"]
        lines.append(f"{bm} & {cat} & {t_o3} & {t_rlcd} & {sp} & {delta_ir} & {delta_bin} & {action} \\\\")

    lines.append(r"\midrule")
    lines.append(f"\\textbf{{Geometric Mean}} & & & & \\textbf{{{geomean:.3f}$\\times$}} & & & \\textbf{{Coverage: {coverage_pct:.1f}\\%}} \\\\")
    lines.append(r"\bottomrule")
    lines.append(r"\end{tabular}")
    lines.append(r"\end{table*}")

    content = "\n".join(lines) + "\n"
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"[+] Written main speedup LaTeX table to: {output_path}")

def generate_risk_coverage_table(data, output_path):
    gate_summaries = data.get("gate_summaries", {})
    if not gate_summaries:
        print("[!] No gate_summaries found in input JSON.")
        return

    # Sort gates ascending
    sorted_gates = sorted(gate_summaries.keys(), key=lambda g: float(g))

    lines = []
    lines.append(r"\begin{table}[t]")
    lines.append(r"\centering")
    lines.append(r"\small")
    lines.append(r"\caption{Selective Prediction Risk-Coverage Trade-off across Calibrated Confidence Gates $\tau$.}")
    lines.append(r"\label{tab:risk_coverage}")
    lines.append(r"\begin{tabular}{ccccc}")
    lines.append(r"\toprule")
    lines.append(r"\textbf{Gate $\tau$} & \textbf{Coverage (\%)} & \textbf{Geomean Speedup} & \textbf{Regressions} & \textbf{Max Speedup} \\")
    lines.append(r"\midrule")

    for g_key in sorted_gates:
        entry = gate_summaries[g_key]
        gate_val = f"{float(g_key):.2f}"
        cov = f"{entry['coverage_pct']:.1f}\\%"
        geo = f"{entry['geomean_speedup']:.3f}$\\times$"
        reg = f"{entry['regressions']}"
        max_sp = f"{entry['max_speedup']:.3f}$\\times$"
        lines.append(f"{gate_val} & {cov} & {geo} & {reg} & {max_sp} \\\\")

    lines.append(r"\bottomrule")
    lines.append(r"\end{tabular}")
    lines.append(r"\end{table}")

    content = "\n".join(lines) + "\n"
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"[+] Written risk-coverage LaTeX table to: {output_path}")

def main():
    parser = argparse.ArgumentParser(description="Generate publication LaTeX tables from benchmark results")
    parser.add_argument("--input", default="data/paper_results.json", help="Path to paper_results.json")
    parser.add_argument("--output-dir", default="paper_outputs", help="Output directory for generated .tex files")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"[!] Error: Input file {args.input} does not exist.")
        sys.exit(1)

    with open(args.input, "r", encoding="utf-8") as f:
        data = json.load(f)

    os.makedirs(args.output_dir, exist_ok=True)
    table1_path = os.path.join(args.output_dir, "table_main_speedup.tex")
    table2_path = os.path.join(args.output_dir, "table_risk_coverage.tex")

    generate_main_speedup_table(data, table1_path)
    generate_risk_coverage_table(data, table2_path)
    print(f"[+] All paper LaTeX tables successfully generated in {args.output_dir}/")

if __name__ == "__main__":
    main()

