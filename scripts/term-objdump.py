#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Term project, Section 1.3 steps 7 to 9: the two builds run the same instructions.

    term-objdump.py [--objdump OBJDUMP] [--nm NM] --sw BUILD/sw [--arch ARCH] --out results/objdump

For each benchmark (dhrystone, duremark and coremark) and each platform (mycpu and vexriscv) it
runs `OBJDUMP -d --no-show-raw-insn` on BUILD/sw/<platform>/<arch>/<benchmark>.elf, keeps the
instructions of .text whose address is below __platform_start (from `NM`), the startup code
included, removes the address column, and writes <out>/<platform>-<benchmark>.txt. It fails
unless the two files of every benchmark are identical, that is, unless
`diff <out>/mycpu-<benchmark>.txt <out>/vexriscv-<benchmark>.txt` prints nothing.

Only the platform slot (the 1024 bytes from __platform_start, software/runtime/link.ld) differs
between the two builds; `make -C software check-identical-vexriscv` checks the bytes and the
symbol addresses. One thing in objdump's text depends on the slot even so: objdump names an
address after the nearest symbol below it, and the first bytes of .rodata, which hold no symbol of
their own, are named after the last symbol of the slot (`# 8000234c <__platform_end+0x110>`), whose
place depends on the size of the back end. Such a name, of a slot symbol other than the five entry
points, is removed and the address it names is kept (`# 8000234c`). Nothing else is changed.
"""

import argparse
import os
import re
import subprocess
import sys

BENCHMARKS = ("dhrystone", "duremark", "coremark")
PLATFORMS = ("mycpu", "vexriscv")

SLOT = 1024  # bytes, as in software/runtime/link.ld
ENTRIES = {"__platform_start", "platform_putchar", "platform_exit", "bench_mark_start",
           "bench_mark_stop", "platform_init"}
SECTION = re.compile(r"^Disassembly of section (\S+):$")
INSN = re.compile(r"^\s*([0-9a-f]+):\t(.*)$")


def platform_slot(nm, elf):
    """The address of __platform_start (from `nm`) and the names of the slot's other symbols."""
    out = subprocess.run([nm, elf], check=True, capture_output=True, text=True).stdout
    syms = [(int(f[0], 16), f[2]) for f in (line.split() for line in out.splitlines()) if len(f) == 3]
    starts = [a for a, n in syms if n == "__platform_start"]
    if not starts:
        raise SystemExit(f"term-objdump: {elf}: no __platform_start symbol")
    start = starts[0]
    return start, {n for a, n in syms if start <= a < start + SLOT and n not in ENTRIES}


def instructions(objdump, elf, limit, slot_names):
    """The .text instructions below `limit`, in address order, without the address column and
    without the names of `slot_names` (module docstring)."""
    name = re.compile(r" <(" + "|".join(map(re.escape, sorted(slot_names))) + r")(\+0x[0-9a-f]+)?>") \
        if slot_names else None
    out = subprocess.run([objdump, "-d", "--no-show-raw-insn", elf], check=True,
                         capture_output=True, text=True).stdout
    section, keep = None, []
    for line in out.splitlines():
        m = SECTION.match(line)
        if m:
            section = m.group(1)
            continue
        m = INSN.match(line)
        if m and section == ".text" and int(m.group(1), 16) < limit:
            text = m.group(2).rstrip()
            keep.append(name.sub("", text) if name else text)
    if not keep:
        raise SystemExit(f"term-objdump: {elf}: no .text instruction below __platform_start")
    return keep


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--objdump", default="riscv-none-elf-objdump")
    ap.add_argument("--nm", default="riscv-none-elf-nm")
    ap.add_argument("--sw", required=True, help="BUILD/sw")
    ap.add_argument("--arch", default="rv32im_zicsr")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    bad = 0
    for bench in BENCHMARKS:
        texts, starts = {}, {}
        for plat in PLATFORMS:
            elf = os.path.join(a.sw, plat, a.arch, bench + ".elf")
            if not os.path.isfile(elf):
                raise SystemExit(f"term-objdump: missing {elf} (make -C software all PLATFORM={plat} "
                                 f"ARCH={a.arch})")
            starts[plat], slot_names = platform_slot(a.nm, elf)
            texts[plat] = instructions(a.objdump, elf, starts[plat], slot_names)
            with open(os.path.join(a.out, f"{plat}-{bench}.txt"), "w", encoding="utf-8") as f:
                f.write("\n".join(texts[plat]) + "\n")
        same = texts["mycpu"] == texts["vexriscv"] and starts["mycpu"] == starts["vexriscv"]
        print(f"{'PASS' if same else 'FAIL'} {bench}: {len(texts['mycpu'])} instructions below "
              f"__platform_start = 0x{starts['mycpu']:08x}")
        bad += not same
    if bad:
        print("term-objdump: FAIL (diff the files under " + a.out + ")", file=sys.stderr)
        return 1
    print("term-objdump: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
