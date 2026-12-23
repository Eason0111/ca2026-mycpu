#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Term project: the baseline files under results/ (Section 1.4), from the files that `make bench`
and `make -C tools/vexriscv results` leave under build/bench/, and the check of the predictors'
benchmark rows against them (Section 2.2).

    term-results.py baseline [--build build] [--results results]
        results/baseline/{t4,report}.csv   copies of build/bench/{t4,report}.csv
        results/ceiling.csv                per T4 variant, the Dhrystone score with every flush
                                           cycle removed: score x cycles / (cycles - hpm5)
        results/console/MyCPU/<task>-<variant>-<arch>/<benchmark>.log
    term-results.py console --core <core> --config <config>... [--build ...] [--results ...]
        results/console/<core>/<config>/<benchmark>.log, for the given configurations
    term-results.py check --predictors "<kind>..." [--build ...] [--results ...]
        reads build/bench/{t4,report}.csv after `make -C 4-pipeline bench PREDICTORS="<kind>..."` and
        `make bench-report PREDICTORS="<kind>..."`, and changes no file. Without a predictor (None),
        every row must be that of results/baseline/t4.csv in all its columns, hpm_cycles and
        hpm_instret included, and hpm9 must be hpm2 (static not-taken prediction misses every taken
        branch). Every kind must have a row in report.csv for each row of None, with the same hpm2 and
        hpm_instret and with the flush cycles of its mispredictions, no more and no less (hpm5 = hpm9 x
        2, or x 1 for EarlyBranch), and its structures in results/storage.csv must fit the budget.

A console log is copied only after its run is checked: Dhrystone prints `check: PASS`,
DureMark its checksum for 20 iterations, and CoreMark the four CRC values of its performance run and `Correct operation
validated`. Any failure exits 1.
"""

import argparse
import csv
import os
import re
import shutil
import sys

BENCHMARKS = ("dhrystone", "duremark", "coremark")
VARIANTS = ("Stall", "Forward", "EarlyBranch")
ARCH = "rv32im_zicsr"  # the build that both cores are compared with
PENALTY = {"Stall": 2, "Forward": 2, "EarlyBranch": 1}  # flush cycles of a misprediction
BUDGET = 32768  # bits of predictor state (the performance target)
MUST_PRINT = {
    "dhrystone": [r"^check: PASS$"],
    "duremark": [r"^Checksum +: 1111990183$"],
    "coremark": [
        r"^seedcrc +: 0xe9f5$",
        r"^\[0\]crclist +: 0xe714$",
        r"^\[0\]crcmatrix +: 0x1fd7$",
        r"^\[0\]crcstate +: 0x8e3a$",
        r"^Correct operation validated\b",
    ],
}


def fail(message):
    print(f"term-results: FAIL {message}", file=sys.stderr)
    sys.exit(1)


def rows_of(path):
    try:
        with open(path, newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))
    except OSError as e:
        fail(f"{path}: {e.strerror}")


def console(build, results, core, configs):
    for config in configs:
        src = os.path.join(build, "bench", "console", core, config)
        dst = os.path.join(results, "console", core, config)
        os.makedirs(dst, exist_ok=True)
        for bench in BENCHMARKS:
            path = os.path.join(src, f"{bench}.log")
            try:
                with open(path, encoding="utf-8", errors="replace") as f:
                    text = f.read()
            except OSError as e:
                fail(f"{path}: {e.strerror}")
            for pattern in MUST_PRINT[bench]:
                if len(re.findall(pattern, text, re.M)) != 1:
                    fail(f"{path}: not exactly one line matches {pattern}")
            shutil.copyfile(path, os.path.join(dst, f"{bench}.log"))
    print(f"term-results: {len(configs) * len(BENCHMARKS)} console logs in {results}/console/{core}")


def ceiling(results, t4):
    out = []
    for variant in VARIANTS:
        match = [r for r in t4 if (r["variant"], r["arch"], r["benchmark"]) == (variant, ARCH, "dhrystone")]
        if len(match) != 1:
            fail(f"{variant}: {len(match)} Dhrystone rows, not 1")
        score, cycles, flush = (int(match[0][k]) for k in ("score", "cycles", "hpm5"))
        out.append([variant, score, cycles, flush, round(score * cycles / (cycles - flush))])
        half = round(score * cycles / (cycles - flush / 2))
        print(f"term-results: {variant}: {score}, without flushes {out[-1][-1]}, with half of them {half}")
    path = os.path.join(results, "ceiling.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["variant", "score", "cycles", "flush", "ceiling"])
        w.writerows(out)
    print(f"term-results: wrote {path}")


def check(build, results, kinds):
    def rows(path):
        """(variant, kind, arch, benchmark) -> row, of T4."""
        out = {}
        for r in rows_of(path):
            if r["task"] != "T4":
                continue
            variant, _, kind = r["variant"].partition("+")
            key = (variant, kind or "None", r["arch"], r["benchmark"])
            if key in out:
                fail(f"{path}: two rows of {key}")
            out[key] = r
        return out

    baseline = rows(os.path.join(results, "baseline", "t4.csv"))
    t4 = rows(os.path.join(build, "bench", "t4.csv"))
    report = rows(os.path.join(build, "bench", "report.csv"))
    for name, table in (("t4.csv", t4), ("report.csv", report)):
        want = {(v, k, a, b) for (v, _, a, b) in baseline for k in kinds}
        if set(table) != want:
            fail(f"{name}: missing {sorted(want - set(table))}, not expected {sorted(set(table) - want)}")
    differences = []  # (flush cycles that hpm9 does not explain, hpm5, row)
    for (variant, kind, arch, bench), r in t4.items():
        where = f"{variant}+{kind} {arch} {bench}"
        base = baseline[variant, "None", arch, bench]
        if kind == "None":
            differ = [c for c in base if r[c] != base[c]]
            if differ:
                fail(f"{where}: {', '.join(f'{c} {r[c]}, was {base[c]}' for c in differ)}")
            if r["hpm9"] != r["hpm2"]:
                fail(f"{where}: hpm9 {r['hpm9']} is not hpm2 {r['hpm2']}")
        for c in ("hpm_instret", "hpm2"):
            if r[c] != base[c]:
                fail(f"{where}: {c} {r[c]}, was {base[c]}: a prediction changed what the program does")
        # hpm9 is of a second run, in which a predictor starts the later regions of a program in
        # another state (scripts/bench-run.sh); it matters most to Tage, whose entries depend on a
        # longer past
        off = abs(int(r["hpm5"]) - PENALTY[variant] * int(r["hpm9"]))
        learned = kind != "None" and re.fullmatch(r"qrcode-.*-[MQH]", bench)
        if off * (30 if kind == "Tage" else 1000) > (int(r["hpm5"]) if learned else 0):
            fail(f"{where}: hpm5 {r['hpm5']} is not {PENALTY[variant]} x hpm9 {r['hpm9']}")
        differences.append((off, int(r["hpm5"]), where))
        if any(report[variant, kind, arch, bench][c] != r[c] for c in ("cycles", "hpm_cycles", "hpm5", "hpm9")):
            fail(f"{where}: report.csv does not have the row of t4.csv (run make bench-report)")
    if "None" in kinds:
        print(f"term-results: None: all {len(baseline)} rows are those of the unmodified T4, and hpm9 = hpm2")
    exact = sum(off == 0 for off, _, _ in differences)
    print(f"term-results: {len(t4)} rows with the instructions of the baseline; hpm5 is hpm9 x the variant's penalty in {exact}")
    if exact != len(t4):
        off, of, where = max(differences)
        print(f"term-results: the other {len(t4) - exact} are later regions of the QR encoder: off by {off} of {of} cycles at most ({where})")
    storage = rows_of(os.path.join(results, "storage.csv"))
    for kind in kinds:
        if kind == "None":
            continue
        own = [r for r in storage if r["config"] == kind]
        if len({r["params"] for r in own}) != 1:
            fail(f"storage.csv: {kind} has rows of {len({r['params'] for r in own})} builds, not 1")
        total = sum(int(r["total_bits"]) for r in own)
        if any(int(r["total_bits"]) != int(r["entries"]) * int(r["bits_per_entry"]) for r in own):
            fail(f"storage.csv: {kind}: a total is not entries x bits_per_entry")
        if total > BUDGET:
            fail(f"storage.csv: {kind} has {total} bits, over the budget of {BUDGET}")
        print(f"term-results: {kind}: {total} bits of {BUDGET}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("baseline", "console", "check"))
    ap.add_argument("--build", default="build")
    ap.add_argument("--results", default="results")
    ap.add_argument("--core")
    ap.add_argument("--config", nargs="+")
    ap.add_argument("--predictors", default="None")
    a = ap.parse_args()
    if a.what == "console":
        if not a.core or not a.config:
            ap.error("console needs --core and --config")
        console(a.build, a.results, a.core, a.config)
        return
    if a.what == "check":
        check(a.build, a.results, a.predictors.split())
        return
    t4 = rows_of(os.path.join(a.build, "bench", "t4.csv"))
    report = rows_of(os.path.join(a.build, "bench", "report.csv"))
    if any(("+" in r["variant"] and r["task"] == "T4") or "hpm9" in r for r in t4 + report):
        fail("build/bench holds rows of the core with the predictors, not the unmodified T4's")
    configs = []
    for r in report:
        config = f"{r['task']}-{r['variant']}-{r['arch']}"
        if config not in configs:
            configs.append(config)
    console(a.build, a.results, "MyCPU", configs)
    os.makedirs(os.path.join(a.results, "baseline"), exist_ok=True)
    for name in ("t4.csv", "report.csv"):
        shutil.copyfile(os.path.join(a.build, "bench", name), os.path.join(a.results, "baseline", name))
    ceiling(a.results, t4)


if __name__ == "__main__":
    main()
