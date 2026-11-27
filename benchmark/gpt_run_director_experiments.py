import os
import subprocess
import math
import json
import time
import socket
from collections import Counter
from datetime import datetime


# ============================================================
# Configuration
# ============================================================

POLYBENCH_DIR = os.path.expanduser("~/polybench")

PLUGIN_PATH = os.path.abspath(
    "./build/MicroIRLoopDirectorDirectorUnroll.so"
)

REPORT_DIR = os.path.abspath(
    "./reports_director"
)

AUDIT_LOG = "/tmp/laya_director_audit.log"
SOCK_PATH = "/tmp/laya_director.sock"

DAEMON_TIMEOUT = 60
NUM_TRIALS = 3
CPU_CORE = 1

BENCHMARKS = [
    "gemm",
    "2mm",
    "3mm",
    "atax",
    "bicg",
    "jacobi-1d",
    "jacobi-2d",
]

os.makedirs(REPORT_DIR, exist_ok=True)


# ============================================================
# Utility
# ============================================================

def run_cmd(cmd):
    p = subprocess.run(
        cmd,
        shell=True,
        capture_output=True,
        text=True,
    )

    return p.stdout, p.stderr, p.returncode


# ============================================================
# Director daemon check
# ============================================================

def wait_for_daemon(timeout=DAEMON_TIMEOUT):

    print("[*] Waiting for MicroIRLoopDirector Director Daemon...", flush=True)

    start = time.time()
    last_status = 0

    while time.time() - start < timeout:

        elapsed = int(time.time() - start)

        # Socket doesn't exist
        if not os.path.exists(SOCK_PATH):

            if elapsed - last_status >= 5:
                print(
                    f"    [.] Socket not created yet "
                    f"({elapsed}s)",
                    flush=True,
                )
                last_status = elapsed

            time.sleep(0.5)
            continue

        # Socket exists -- actually test it
        try:

            s = socket.socket(
                socket.AF_UNIX,
                socket.SOCK_STREAM,
            )

            s.settimeout(2.0)

            s.connect(SOCK_PATH)

            s.close()

            print(
                "[+] MicroIRLoopDirector Director daemon is READY!",
                flush=True,
            )

            return True

        except ConnectionRefusedError:

            if elapsed - last_status >= 5:
                print(
                    f"    [.] Socket exists but daemon "
                    f"is not accepting connections "
                    f"({elapsed}s)",
                    flush=True,
                )
                last_status = elapsed

        except FileNotFoundError:

            # Socket disappeared between exists()
            # and connect(). Try again.
            pass

        except OSError as e:

            if elapsed - last_status >= 5:
                print(
                    f"    [.] Socket error: {e} "
                    f"({elapsed}s)",
                    flush=True,
                )
                last_status = elapsed

        time.sleep(0.5)

    print()
    print(
        f"[!] Timeout after {timeout}s waiting "
        f"for MicroIRLoopDirector Director daemon."
    )

    print(
        f"[!] Expected socket: {SOCK_PATH}"
    )

    if os.path.exists(SOCK_PATH):
        print(
            "[!] Socket file exists, but it is "
            "not accepting connections."
        )

    return False


# ============================================================
# Find PolyBench source
# ============================================================

def find_benchmark_file(name):

    for root, _, files in os.walk(POLYBENCH_DIR):

        if f"{name}.c" in files:

            return (
                os.path.join(root, f"{name}.c"),
                root,
            )

    return None, None


# ============================================================
# CPU warm-up
# ============================================================

def warm_cpu_frequency():

    cmd = (
        "taskset -c "
        f"{CPU_CORE} "
        "python3 -c "
        "'import time; "
        "t=time.time()+0.15; "
        "[x*x for x in range(100000) "
        "if time.time()<t]'"
    )

    run_cmd(cmd)


# ============================================================
# Runtime measurement
# ============================================================

def run_interleaved_trials(
    bin_base,
    bin_laya,
    num_trials=NUM_TRIALS,
):

    cmd_base = (
        f"taskset -c {CPU_CORE} "
        f"{bin_base}"
    )

    cmd_laya = (
        f"taskset -c {CPU_CORE} "
        f"{bin_laya}"
    )

    print(
        "      [*] Warming CPU...",
        flush=True,
    )

    warm_cpu_frequency()

    # Warm-up both binaries
    run_cmd(cmd_base)
    run_cmd(cmd_laya)

    base_times = []
    laya_times = []

    print(
        f"      [*] Running {num_trials} trials...",
        flush=True,
    )

    for trial in range(1, num_trials + 1):

        out_base, err_base, rc_base = run_cmd(
            cmd_base
        )

        out_laya, err_laya, rc_laya = run_cmd(
            cmd_laya
        )

        if rc_base != 0:

            print(
                f"      [!] Baseline trial "
                f"{trial} failed"
            )

            if err_base.strip():
                print(
                    f"          {err_base.strip()}"
                )

            continue

        if rc_laya != 0:

            print(
                f"      [!] MicroIRLoopDirector trial "
                f"{trial} failed"
            )

            if err_laya.strip():
                print(
                    f"          {err_laya.strip()}"
                )

            continue

        try:

            base_time = float(
                out_base.strip()
            )

            laya_time = float(
                out_laya.strip()
            )

        except ValueError:

            print(
                f"      [!] Invalid timing "
                f"output on trial {trial}"
            )

            continue

        base_times.append(base_time)
        laya_times.append(laya_time)

        trial_speedup = (
            base_time / laya_time
            if laya_time > 0
            else 0
        )

        print(
            f"          Trial {trial}: "
            f"Base={base_time:.6f}s | "
            f"MicroIRLoopDirector={laya_time:.6f}s | "
            f"{trial_speedup:.3f}x"
        )

    if not base_times or not laya_times:

        return -1.0, -1.0, 0.0

    base_times.sort()
    laya_times.sort()

    median_base = base_times[
        len(base_times) // 2
    ]

    median_laya = laya_times[
        len(laya_times) // 2
    ]

    mean_base = (
        sum(base_times)
        / len(base_times)
    )

    variance = (
        sum(
            (x - mean_base) ** 2
            for x in base_times
        )
        / len(base_times)
    )

    std_pct = (
        math.sqrt(variance)
        / mean_base
        * 100
        if mean_base > 0
        else 0
    )

    return (
        median_base,
        median_laya,
        std_pct,
    )


# ============================================================
# IR instruction counting
# ============================================================

def count_ir_instructions(ll_file):

    if not os.path.exists(ll_file):
        return 0

    count = 0

    with open(ll_file, "r") as f:

        for line in f:

            line = line.strip()

            if not line:
                continue

            if line.startswith(";"):
                continue

            if line.startswith("!"):
                continue

            if line.endswith(":"):
                continue

            if line.startswith(
                "source_filename"
            ):
                continue

            if line.startswith("target "):
                continue

            count += 1

    return count


# ============================================================
# Audit log
# ============================================================

def read_audit_log():

    interactions = []

    if not os.path.exists(AUDIT_LOG):
        return interactions

    with open(AUDIT_LOG, "r") as f:

        for index, line in enumerate(f):

            if not line.strip():
                continue

            try:

                record = json.loads(line)

            except json.JSONDecodeError:

                print(
                    f"      [!] Invalid JSON "
                    f"at audit line {index + 1}"
                )

                continue

            interactions.append(
                {
                    "loop_query_id": index + 1,

                    "ir_snippet":
                        record.get(
                            "ir_snippet",
                            "",
                        ),

                    "output_decision":
                        {
                            "predicted_factor":
                                record.get(
                                    "decision",
                                    1,
                                ),

                            "confidence":
                                record.get(
                                    "confidence",
                                    0.0,
                                ),

                            "spill_risk":
                                record.get(
                                    "spill_risk",
                                    0.0,
                                ),

                            "applied":
                                record.get(
                                    "applied",
                                    False,
                                ),

                            "strategy":
                                record.get(
                                    "strategy",
                                    "unknown",
                                ),
                        },
                }
            )

    return interactions


# ============================================================
# Main benchmark
# ============================================================

def compile_and_test():

    print("=" * 90)
    print(
        "                 LAYA DIRECTOR POLYBENCH BENCHMARK"
    )
    print("=" * 90)

    print(
        f"[*] PolyBench directory : "
        f"{POLYBENCH_DIR}"
    )

    print(
        f"[*] Plugin              : "
        f"{PLUGIN_PATH}"
    )

    print(
        f"[*] Audit log           : "
        f"{AUDIT_LOG}"
    )

    print(
        f"[*] Report directory    : "
        f"{REPORT_DIR}"
    )

    print()

    # --------------------------------------------------------
    # Check plugin
    # --------------------------------------------------------

    if not os.path.exists(PLUGIN_PATH):

        print(
            f"[!] Plugin not found:\n"
            f"    {PLUGIN_PATH}"
        )

        return

    # --------------------------------------------------------
    # Wait for daemon
    # --------------------------------------------------------

    if not wait_for_daemon():

        print()
        print(
            "[!] Benchmark aborted because "
            "the Director daemon is not ready."
        )

        return

    print()

    # --------------------------------------------------------
    # Header
    # --------------------------------------------------------

    header = (
        f"{'Benchmark':<12} | "
        f"{'Base (s)':<9} | "
        f"{'MicroIRLoopDirector (s)':<9} | "
        f"{'Speedup':<9} | "
        f"{'Noise':<8} | "
        f"{'Strategies Applied'}"
    )

    print(header)
    print("-" * len(header))

    speedups = []
    reports = []

    # ========================================================
    # Benchmarks
    # ========================================================

    for index, name in enumerate(
        BENCHMARKS,
        start=1,
    ):

        print()
        print(
            f"[{index}/{len(BENCHMARKS)}] "
            f"Processing {name}"
        )

        print("-" * 60)

        # ----------------------------------------------------
        # Locate source
        # ----------------------------------------------------

        c_file, full_dir = (
            find_benchmark_file(name)
        )

        if not c_file:

            print(
                f"[!] Could not find "
                f"{name}.c"
            )

            continue

        print(
            f"    Source: {c_file}"
        )

        # ----------------------------------------------------
        # Paths
        # ----------------------------------------------------

        base_bin = (
            f"/tmp/{name}_base_dir"
        )

        laya_bin = (
            f"/tmp/{name}_laya_dir"
        )

        base_ll = (
            f"/tmp/{name}_base_dir.ll"
        )

        laya_ll = (
            f"/tmp/{name}_laya_dir.ll"
        )

        report_file = (
            f"{REPORT_DIR}/{name}.json"
        )

        # ----------------------------------------------------
        # Compiler flags
        # ----------------------------------------------------

        inc_flags = (
            f"-I {POLYBENCH_DIR}/utilities "
            f"-I {full_dir} "
            f"-DPOLYBENCH_TIME "
            f"-DLARGE_DATASET"
        )

        link_flags = (
            f"{inc_flags} "
            f"{POLYBENCH_DIR}/utilities/"
            f"polybench.c -lm"
        )

        # ----------------------------------------------------
        # Clear previous audit
        # ----------------------------------------------------

        if os.path.exists(AUDIT_LOG):
            os.remove(AUDIT_LOG)

        # ====================================================
        # 1. Baseline compilation
        # ====================================================

        print(
            "    [1/5] Compiling baseline..."
        )

        _, stderr, rc = run_cmd(
            f"clang -O3 "
            f"{link_flags} "
            f"{c_file} "
            f"-o {base_bin}"
        )

        if rc != 0:

            print(
                "[!] Baseline compilation failed"
            )

            print(stderr)

            continue

        print(
            "          [+] Baseline compiled"
        )

        # ====================================================
        # 2. MicroIRLoopDirector compilation
        # ====================================================

        print(
            "    [2/5] Compiling with "
            "MicroIRLoopDirector Director..."
        )

        _, stderr, rc = run_cmd(
            f"clang -O3 "
            f"-fpass-plugin={PLUGIN_PATH} "
            f"{link_flags} "
            f"{c_file} "
            f"-o {laya_bin}"
        )

        if rc != 0:

            print(
                "[!] MicroIRLoopDirector compilation failed"
            )

            print(stderr)

            continue

        print(
            "          [+] MicroIRLoopDirector binary compiled"
        )

        # ====================================================
        # 3. Read Director decisions
        # ====================================================

        print(
            "    [3/5] Reading Director "
            "decisions..."
        )

        interactions = read_audit_log()

        print(
            f"          Queries received : "
            f"{len(interactions)}"
        )

        applied_factors = [
            q[
                "output_decision"
            ][
                "predicted_factor"
            ]

            for q in interactions

            if q[
                "output_decision"
            ][
                "applied"
            ]
        ]

        applied_counts = Counter(
            applied_factors
        )

        strategies = [
            q[
                "output_decision"
            ].get(
                "strategy",
                "unknown",
            )

            for q in interactions

            if q[
                "output_decision"
            ][
                "applied"
            ]
        ]

        unique_strategies = list(
            dict.fromkeys(strategies)
        )

        strategy_summary = (
            ", ".join(
                unique_strategies
            )
            if unique_strategies
            else "None"
        )

        if applied_counts:

            unroll_summary = ", ".join(
                f"{factor}x:{count}"

                for factor, count
                in sorted(
                    applied_counts.items()
                )
            )

        else:

            unroll_summary = "None"

        print(
            f"          Strategies        : "
            f"{strategy_summary}"
        )

        print(
            f"          Unroll factors   : "
            f"{unroll_summary}"
        )

        # Individual decisions

        for q in interactions:

            d = q[
                "output_decision"
            ]

            status = (
                "APPLIED"
                if d["applied"]
                else "SKIPPED"
            )

            print(
                f"          Query "
                f"#{q['loop_query_id']:<3} "
                f"| Factor={d['predicted_factor']}x "
                f"| Confidence={d['confidence']:.3f} "
                f"| SpillRisk={d['spill_risk']:.3f} "
                f"| {status}"
            )

        # ====================================================
        # 4. IR analysis
        # ====================================================

        print(
            "    [4/5] Generating LLVM IR..."
        )

        _, stderr1, rc1 = run_cmd(
            f"clang -O3 "
            f"{inc_flags} "
            f"-S -emit-llvm "
            f"{c_file} "
            f"-o {base_ll}"
        )

        _, stderr2, rc2 = run_cmd(
            f"clang -O3 "
            f"-fpass-plugin={PLUGIN_PATH} "
            f"{inc_flags} "
            f"-S -emit-llvm "
            f"{c_file} "
            f"-o {laya_ll}"
        )

        if rc1 != 0 or rc2 != 0:

            print(
                "[!] LLVM IR generation failed"
            )

            continue

        base_ir = count_ir_instructions(
            base_ll
        )

        laya_ir = count_ir_instructions(
            laya_ll
        )

        ir_delta = laya_ir - base_ir

        print(
            f"          Baseline IR     : "
            f"{base_ir} instructions"
        )

        print(
            f"          MicroIRLoopDirector IR         : "
            f"{laya_ir} instructions"
        )

        print(
            f"          IR delta        : "
            f"{ir_delta:+d}"
        )

        # ----------------------------------------------------
        # Binary size
        # ----------------------------------------------------

        base_size = os.path.getsize(
            base_bin
        )

        laya_size = os.path.getsize(
            laya_bin
        )

        size_delta_pct = (
            (
                laya_size - base_size
            )
            / base_size
            * 100
        )

        print(
            f"          Binary size     : "
            f"{base_size / 1024:.1f} KB -> "
            f"{laya_size / 1024:.1f} KB "
            f"({size_delta_pct:+.2f}%)"
        )

        # ====================================================
        # 5. Runtime
        # ====================================================

        print(
            "    [5/5] Measuring runtime..."
        )

        (
            base_time,
            laya_time,
            noise,
        ) = run_interleaved_trials(
            base_bin,
            laya_bin,
            NUM_TRIALS,
        )

        if base_time <= 0 or laya_time <= 0:

            print(
                "[!] Runtime measurement failed"
            )

            continue

        speedup = (
            base_time
            / laya_time
        )

        speedups.append(speedup)

        # ----------------------------------------------------
        # Result
        # ----------------------------------------------------

        print()

        print(
            f"    >>> {name}: "
            f"{speedup:.3f}x speedup"
        )

        print()

        print(
            f"{name:<12} | "
            f"{base_time:<9.4f} | "
            f"{laya_time:<9.4f} | "
            f"{speedup:<9.3f}x | "
            f"Â±{noise:<7.2f}% | "
            f"{strategy_summary}"
        )

        # ====================================================
        # JSON report
        # ====================================================

        report = {
            "benchmark": name,

            "timestamp":
                datetime.now().isoformat(),

            "execution_metrics": {
                "dataset_scale":
                    "LARGE_DATASET",

                "baseline_time_sec":
                    base_time,

                "laya_time_sec":
                    laya_time,

                "speedup":
                    round(
                        speedup,
                        4,
                    ),

                "measurement_noise_std_pct":
                    round(
                        noise,
                        2,
                    ),

                "baseline_ir_instructions":
                    base_ir,

                "laya_ir_instructions":
                    laya_ir,

                "ir_instruction_delta":
                    ir_delta,

                "baseline_binary_bytes":
                    base_size,

                "laya_binary_bytes":
                    laya_size,

                "binary_size_delta_pct":
                    round(
                        size_delta_pct,
                        2,
                    ),
            },

            "total_loops_queried":
                len(interactions),

            "unroll_summary":
                dict(applied_counts),

            "strategies_applied":
                unique_strategies,

            "laya_interactions":
                interactions,
        }

        with open(
            report_file,
            "w",
        ) as f:

            json.dump(
                report,
                f,
                indent=2,
            )

        reports.append(report)

        print(
            f"    [+] Report: "
            f"{report_file}"
        )

    # ========================================================
    # Final summary
    # ========================================================

    print()
    print("=" * 90)
    print(
        "                         FINAL SUMMARY"
    )
    print("=" * 90)

    if not speedups:

        print(
            "[!] No successful benchmarks."
        )

        return

    geomean = math.exp(
        sum(
            math.log(x)
            for x in speedups
        )
        / len(speedups)
    )

    print(
        f"Benchmarks completed : "
        f"{len(speedups)}/{len(BENCHMARKS)}"
    )

    print(
        f"Geometric Mean Speedup: "
        f"{geomean:.3f}x"
    )

    print()

    print(
        f"{'Benchmark':<12} | "
        f"{'Speedup':<10} | "
        f"{'Strategy'}"
    )

    print("-" * 60)

    for report in reports:

        metric = report[
            "execution_metrics"
        ]

        strategies = report.get(
            "strategies_applied",
            [],
        )

        strategy = (
            ", ".join(strategies)
            if strategies
            else "None"
        )

        print(
            f"{report['benchmark']:<12} | "
            f"{metric['speedup']:<10.3f}x | "
            f"{strategy}"
        )

    print("=" * 90)


if __name__ == "__main__":
    try:
        compile_and_test()

    except KeyboardInterrupt:

        print()
        print(
            "[!] Benchmark interrupted by user."
        )