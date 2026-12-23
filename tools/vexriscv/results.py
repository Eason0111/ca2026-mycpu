#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Term project, Section 1.4: results/vexriscv/<MODE>.csv from VexRiscv's benchmark rows.

    results.py --csv build/bench/vexriscv.csv --console build/bench/console/VexRiscv \
        --out results/vexriscv

The input is the output of `make -C tools/vexriscv bench-all` at I_WAIT=0 D_WAIT=0: the columns
of scripts/bench-run.sh without the hpm columns (BENCH_HPM=0). Each <MODE>.csv gets the first 13
columns (task to exit) and one row per benchmark (dhrystone, duremark and coremark), with task
VexRiscv and variant <MODE>, and two columns from the console log of the same run
(<console>/<MODE>/<benchmark>.log, scripts/bench-run.sh): hpm_instret, the instructions retired
between the benchmark markers, and mispredictions, counted there as docs/vexriscv-config.md
states (the harness's "mispredict region=1 ..." line). It fails unless every such row is there
exactly once, exits 0, and (for coremark) has at least 10,000,000 cycles (Section 1.2). The QR
encoder rows are left out.
"""

import argparse
import csv
import os
import re
import sys

COLUMNS = ["task", "variant", "arch", "benchmark", "cycles", "instret", "cpi", "score",
           "score_unit", "run_cycles", "run_instret", "run_cpi", "exit"]
MODES = ("STATIC", "DYNAMIC", "DYNAMIC_TARGET")
REGION = ["hpm_instret", "mispredictions"]
BENCHMARKS = ("dhrystone", "duremark", "coremark")
COREMARK_MIN_CYCLES = 10_000_000


def region(path):
    """(instret, mispredicts) of the one measured region of the run that `path` logs."""
    with open(path, encoding="utf-8", errors="replace") as f:
        found = re.findall(r"^mispredict region=(\d+) cycles=\d+ instret=(\d+) mispredicts=(\d+)$",
                           f.read(), re.M)
    if len(found) != 1:
        raise ValueError(f"{path}: {len(found)} 'mispredict region=' lines, not 1")
    return list(found[0][1:])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--csv", required=True, help="build/bench/vexriscv.csv")
    ap.add_argument("--console", required=True, help="build/bench/console/VexRiscv")
    ap.add_argument("--out", required=True, help="results/vexriscv")
    a = ap.parse_args()
    with open(a.csv, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows or list(rows[0].keys())[:len(COLUMNS)] != COLUMNS:
        raise SystemExit(f"results: {a.csv}: the header does not start with {','.join(COLUMNS)}")
    os.makedirs(a.out, exist_ok=True)
    errors = []
    for mode in MODES:
        out = []
        for bench in BENCHMARKS:
            match = [r for r in rows
                     if r["task"] == "VexRiscv" and r["variant"] == mode and r["benchmark"] == bench]
            if len(match) != 1:
                errors.append(f"{mode} {bench}: {len(match)} rows, not 1")
                continue
            r = match[0]
            if r["exit"] != "0":
                errors.append(f"{mode} {bench}: exit {r['exit']}")
            if bench == "coremark" and int(r["cycles"]) < COREMARK_MIN_CYCLES:
                errors.append(f"{mode} coremark: {r['cycles']} cycles, below {COREMARK_MIN_CYCLES}")
            try:
                counts = region(os.path.join(a.console, mode, f"{bench}.log"))
            except (OSError, ValueError) as e:
                errors.append(f"{mode} {bench}: {e}")
                continue
            out.append([r[c] for c in COLUMNS] + counts)
        path = os.path.join(a.out, f"{mode}.csv")
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(COLUMNS + REGION)
            w.writerows(out)
        print(f"results: wrote {path} ({len(out)} rows)")
    if errors:
        for e in errors:
            print(f"results: FAIL {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
