#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Term project, Section 1: the measured instruction sequences of MyCPU and VexRiscv are the same.

    term-objdump.py --objdump OBJDUMP --sw BUILD/sw --arch ARCH --out results/objdump

For each benchmark it disassembles the mycpu and the vexriscv build (BUILD/sw/<platform>/<arch>/
<benchmark>.elf, `objdump -d`), takes the instructions from the call of the start marker to the
call of the stop marker in the function that makes both calls, removes the addresses and the
encodings (a branch or jump target keeps its symbol, `<Proc1>` or `<main+0x40>`), and writes
<out>/<platform>-<benchmark>.txt. It fails unless the two files of every benchmark are identical.

The markers are the functions that bracket each benchmark's timed region: bench_mark_start and
bench_mark_stop for Dhrystone and DureMark, and CoreMark's start_time and stop_time (which call
them). The code the region calls lies outside it; that every byte of it is the same in both builds
is `make -C software check-identical-vexriscv`.
"""

import argparse
import os
import re
import subprocess
import sys

MARKERS = {
    "dhrystone": ("bench_mark_start", "bench_mark_stop"),
    "duremark": ("bench_mark_start", "bench_mark_stop"),
    "coremark": ("start_time", "stop_time"),
}
PLATFORMS = ("mycpu", "vexriscv")

FUNC = re.compile(r"^[0-9a-f]+ <([^>]+)>:$")
INSN = re.compile(r"^\s*[0-9a-f]+:\s+[0-9a-f]+\s+(\S.*)$")
TARGET = re.compile(r"\b[0-9a-f]+ (<[^>]+>)")


def functions(dis):
    """{name: [instruction text without address and encoding]} in program order."""
    out, cur = {}, None
    for line in dis.splitlines():
        m = FUNC.match(line)
        if m:
            cur = out.setdefault(m.group(1), [])
            continue
        m = INSN.match(line)
        if m and cur is not None:
            text = " ".join(m.group(1).split("#")[0].split())
            cur.append(TARGET.sub(r"\1", text))
    return out


def region(elf, objdump, start, stop):
    dis = subprocess.run([objdump, "-d", "--no-show-raw-insn", elf], check=True, capture_output=True,
                         text=True).stdout
    # --no-show-raw-insn drops the encoding column; put a placeholder back for INSN
    dis = re.sub(r"^(\s*[0-9a-f]+:)\s+", r"\1 00 ", dis, flags=re.M)
    found = []
    for name, insns in functions(dis).items():
        calls = [(i, t.split()[-1]) for i, t in enumerate(insns)
                 if t.split()[0] in ("jal", "call") and t.endswith((f"<{start}>", f"<{stop}>"))]
        # every call of the start marker up to the next call of the stop marker (CoreMark's main has
        # two such regions: the timed run, and the calibration run that a fixed ITERATIONS skips)
        for k, (i, t) in enumerate(calls):
            if t == f"<{start}>" and k + 1 < len(calls) and calls[k + 1][1] == f"<{stop}>":
                found.append((name, insns[i:calls[k + 1][0] + 1]))
    if not found:
        raise SystemExit(f"term-objdump: {elf}: no call of {start} followed by a call of {stop}")
    out = []
    for n, (name, insns) in enumerate(found, 1):
        out.append(f"# {os.path.basename(elf)}: region {n} of {len(found)}, <{name}>, from the call of "
                   f"{start} to the call of {stop}")
        out += insns
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--objdump", required=True)
    ap.add_argument("--sw", required=True, help="BUILD/sw")
    ap.add_argument("--arch", default="rv32im_zicsr")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    bad = 0
    for bench, (start, stop) in MARKERS.items():
        texts = {}
        for plat in PLATFORMS:
            elf = os.path.join(a.sw, plat, a.arch, bench + ".elf")
            if not os.path.isfile(elf):
                raise SystemExit(f"term-objdump: missing {elf} (make -C software all PLATFORM={plat} "
                                 f"ARCH={a.arch})")
            lines = region(elf, a.objdump, start, stop)
            texts[plat] = lines
            with open(os.path.join(a.out, f"{plat}-{bench}.txt"), "w", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
        same = texts["mycpu"] == texts["vexriscv"]
        count = sum(not t.startswith("#") for t in texts["mycpu"])
        print(f"{'PASS' if same else 'FAIL'} {bench}: {count} instructions between the markers")
        bad += not same
    if bad:
        print("term-objdump: FAIL (diff the files under " + a.out + ")", file=sys.stderr)
        return 1
    print("term-objdump: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
