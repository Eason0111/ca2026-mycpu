#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Term project, Section 1: read the VexRiscv waveform of tools/vexriscv/evidence.S as evidence.

    vexriscv-wave.py --vcd <run.vcd> --elf <evidence.elf> --objdump <objdump> --mode STATIC
                     [--i-wait W] [--d-wait W] --md <out.md> [--png <out.png>]

The VCD comes from the harness (tools/vexriscv/sim_main.cpp, +trace=): cycle c at time 2c, with the
inputs applied and the clock low, which is what the rising edge samples; this script reads every
signal at those times. It writes a Markdown report (the events of each cycle, the bus latencies,
the predictions and the redirects, each with the instruction it concerns) and, if matplotlib is
installed, a picture of the waveform.

For STATIC it also checks what docs/vexriscv-config.md says: the instruction bus and the data bus
answer 1 + W cycles after the command; the decode stage predicts the backward branch each of the three
times it is decoded (the third time wrongly) and the jal, and nothing else; the branch unit corrects the rest (the loop exit, the forward taken branch,
the ret) while the branch is in the memory stage; the divider keeps the memory stage busy for its
iterations. Exit status 1 if a check fails, 2 if a signal it needs is not in the VCD (it then lists
the names that come close, so the patterns below can be corrected).
"""

import argparse
import os
import re
import subprocess
import sys

# key -> name patterns tried in order against the full dotted name of every VCD variable
SIGNALS = {
    "icmd": [r"\.iBus_cmd_valid$"],
    "ipc": [r"\.iBus_cmd_payload_pc$"],
    "irsp": [r"\.iBus_rsp_valid$"],
    "dcmd": [r"\.dBus_cmd_valid$"],
    "dwr": [r"\.dBus_cmd_payload_wr$"],
    "daddr": [r"\.dBus_cmd_payload_address$"],
    "drsp": [r"\.dBus_rsp_ready$"],
    "pred": [r"\.IBusSimplePlugin_predictionJumpInterface_valid$", r"predictionJumpInterface_valid$"],
    "predpc": [r"\.IBusSimplePlugin_predictionJumpInterface_payload$", r"predictionJumpInterface_payload$"],
    "br": [r"\.BranchPlugin_jumpInterface_valid$"],
    "brpc": [r"\.BranchPlugin_jumpInterface_payload$"],
    "pc_d": [r"\.decode_PC$", r"IBusSimplePlugin_injector_decodeInput_payload_pc$"],
    "pc_e": [r"\.decode_to_execute_PC$", r"\.execute_PC$"],
    "pc_m": [r"\.execute_to_memory_PC$", r"\.memory_PC$"],
    "divcnt": [r"div_counter_value$"],
    "mstuck": [r"\.memory_arbitration_isStuck$"],
    # each stage's valid bit: a stage's PC is an instruction only while the stage is valid
    "v_d": [r"\.decode_arbitration_isValid$"],
    "v_e": [r"\.execute_arbitration_isValid$"],
    "v_m": [r"\.memory_arbitration_isValid$"],
    "v_w": [r"\.writeBack_arbitration_isValid$"],
}
OPTIONAL = {"pc_d", "pc_e", "pc_m", "divcnt", "mstuck", "pred", "predpc"}
# the stages, with the keys of their PC and of their valid bit
STAGES = (("decode", "pc_d", "v_d"), ("execute", "pc_e", "v_e"), ("memory", "pc_m", "v_m"))


def parse_vcd(path, wanted):
    """{key: [(time, value or None)]} for the variables that the patterns of `wanted` pick."""
    ids, names, scope = {}, [], []
    with open(path, encoding="ascii", errors="replace") as f:
        for line in f:
            tok = line.split()
            if not tok:
                continue
            if tok[0] == "$scope":
                scope.append(tok[2])
            elif tok[0] == "$upscope":
                scope.pop()
            elif tok[0] == "$var":
                full = ".".join(scope + [tok[4]])
                names.append(full)
                ids.setdefault(tok[3], []).append(full)
            elif tok[0] == "$enddefinitions":
                break
        pick, missing = {}, []
        for key, pats in wanted.items():
            hit = None
            for pat in pats:
                cands = sorted((n for n in names if re.search(pat, n)), key=len)
                if cands:
                    hit = cands[0]
                    break
            if hit:
                pick[key] = hit
            elif key not in OPTIONAL:
                missing.append(key)
        if missing:
            for key in missing:
                word = re.sub(r"[^A-Za-z]", "", wanted[key][-1].split("_")[-1]) or key
                near = [n for n in names if word.lower() in n.lower()][:15]
                print(f"vexriscv-wave: no variable for {key} ({wanted[key]}); close: {near}", file=sys.stderr)
            sys.exit(2)
        by_id = {}
        for key, full in pick.items():
            for vid, fulls in ids.items():
                if full in fulls:
                    by_id.setdefault(vid, []).append(key)
        series = {key: [] for key in pick}
        t = 0
        for line in f:
            line = line.strip()
            if not line or line[0] == "$":
                continue
            if line[0] == "#":
                t = int(line[1:])
                continue
            if line[0] in "bB":
                val, vid = line[1:].split()
            elif line[0] in "rR":
                continue
            else:
                val, vid = line[0], line[1:]
            if vid not in by_id:
                continue
            v = None if re.search(r"[xXzZ]", val) else int(val, 2)
            for key in by_id[vid]:
                series[key].append((t, v))
    return pick, series


def sampler(series, times):
    """{key: [value at each time]} (the last change at or before it)."""
    out = {}
    for key, changes in series.items():
        vals, i, cur = [], 0, None
        for t in times:
            while i < len(changes) and changes[i][0] <= t:
                cur = changes[i][1]
                i += 1
            vals.append(cur)
        out[key] = vals
    return out


def disassembly(objdump, elf):
    """{address: "label+off: instruction"}"""
    text = subprocess.run([objdump, "-d", "--no-show-raw-insn", elf], check=True, capture_output=True,
                          text=True).stdout
    insn, label, base = {}, "?", 0
    for line in text.splitlines():
        m = re.match(r"^([0-9a-f]+) <([^>]+)>:$", line)
        if m:
            base, label = int(m.group(1), 16), m.group(2)
            continue
        m = re.match(r"^\s*([0-9a-f]+):\s+(.*)$", line)
        if m:
            a = int(m.group(1), 16)
            off = a - base
            where = label if off == 0 else f"{label}+{off}"
            insn[a] = f"{where}: " + " ".join(m.group(2).split("#")[0].split())
    return insn


def hx(v):
    return "x" if v is None else f"0x{v:08x}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--vcd", required=True)
    ap.add_argument("--elf", required=True)
    ap.add_argument("--objdump", required=True)
    ap.add_argument("--mode", required=True)
    ap.add_argument("--i-wait", type=int, default=0)
    ap.add_argument("--d-wait", type=int, default=0)
    ap.add_argument("--md", required=True)
    ap.add_argument("--png")
    a = ap.parse_args()

    pick, series = parse_vcd(a.vcd, SIGNALS)
    last = max(t for s in series.values() for t, _ in s)
    cycles = list(range(0, last // 2 + 1))
    v = sampler(series, [2 * c for c in cycles])
    insn = disassembly(a.objdump, a.elf)
    sym = lambda addr: insn.get(addr, "?") if addr is not None else "x"  # noqa: E731

    rows, checks = [], []
    iq, dq, ilat, dlat = [], [], [], []
    preds, brs, br_valid, div_busy = [], [], [], 0
    for i, c in enumerate(cycles):
        ev = []
        if v["icmd"][i]:
            iq.append(c)
            ev.append(f"iBus cmd {hx(v['ipc'][i])}")
        if v["irsp"][i]:
            if iq:
                ilat.append(c - iq.pop(0))
            ev.append("iBus rsp")
        if v["dcmd"][i]:
            kind = "write" if v["dwr"][i] else "read"
            if not v["dwr"][i]:
                dq.append(c)
            ev.append(f"dBus {kind} {hx(v['daddr'][i])}")
        if v["drsp"][i]:
            if dq:
                dlat.append(c - dq.pop(0))
            ev.append("dBus rsp")
        if "pred" in v and v["pred"][i]:
            tgt = v["predpc"][i] if "predpc" in v else None
            preds.append((c, tgt, v["pc_d"][i] if "pc_d" in v else None))
            ev.append(f"**decode prediction -> {hx(tgt)}**")
        if v["br"][i]:
            br_valid.append(bool(v["v_m"][i]))
            brs.append((c, v["brpc"][i], v["pc_m"][i] if "pc_m" in v else None,
                        v["pc_e"][i] if "pc_e" in v else None))
            ev.append(f"**branch unit redirect -> {hx(v['brpc'][i])}**")
        if "divcnt" in v and v["divcnt"][i]:
            div_busy += 1
            ev.append(f"div counter {v['divcnt'][i]}")
        # a PC in parentheses belongs to a stage that is not valid in this cycle
        stage = " / ".join((hx(v[k][i]) if v[vk][i] else f"({hx(v[k][i])})") if k in v else "-"
                           for _, k, vk in STAGES)
        valid = "".join(("1" if v[k][i] else "0") for k in ("v_d", "v_e", "v_m", "v_w"))
        rows.append(f"| {c} | {valid} | {stage} | {'; '.join(ev)} |")

    want = 1
    md = [f"# VexRiscv `{a.mode}` waveform evidence (`I_WAIT={a.i_wait} D_WAIT={a.d_wait}`)", "",
          f"Trace: `{os.path.basename(a.vcd)}`, program `tools/vexriscv/evidence.S`, {len(cycles)} cycles.", "",
          "Signals read: " + ", ".join(f"`{k}` = `{n}`" for k, n in sorted(pick.items())), "", "## Summary", ""]
    md.append(f"- Instruction bus: {len(ilat)} answers, cmd-to-answer latency "
              f"{sorted(set(ilat))} cycles (expected {want + a.i_wait}).")
    md.append(f"- Data bus reads: {len(dlat)} answers, latency {sorted(set(dlat))} cycles "
              f"(expected {want + a.d_wait}).")
    md.append(f"- Decode-stage predictions: {len(preds)}")
    for c, tgt, dpc in preds:
        md.append(f"  - cycle {c}: to {hx(tgt)} `{sym(tgt)}`" +
                  (f", instruction in decode {hx(dpc)} `{sym(dpc)}`" if dpc is not None else ""))
    md.append(f"- Branch-unit redirects: {len(brs)}")
    for c, tgt, mpc, epc in brs:
        md.append(f"  - cycle {c}: to {hx(tgt)} `{sym(tgt)}`" +
                  (f"; memory stage holds {hx(mpc)} `{sym(mpc)}`" if mpc is not None else "") +
                  (f"; execute stage holds {hx(epc)} `{sym(epc)}`" if epc is not None else ""))
    md.append(f"- Cycles with the divider counting: {div_busy}")

    if a.mode == "STATIC":
        base = min(insn)
        lab = {t.split(":")[0]: addr for addr, t in insn.items()}
        loop, leaf, ahead = lab.get("loop"), lab.get("leaf"), lab.get("ahead")
        bnez_loop = loop + 4 if loop is not None else None
        checks.append(("instruction bus answers 1 + I_WAIT cycles after the command",
                       bool(ilat) and set(ilat) == {1 + a.i_wait}))
        checks.append(("data bus answers a read 1 + D_WAIT cycles after the command",
                       bool(dlat) and set(dlat) == {1 + a.d_wait}))
        if "pred" in v:
            checks.append(("decode predicts the backward bnez taken all three times and the jal, nothing else",
                           sorted(t for _, t, _ in preds) == sorted([loop, loop, loop, leaf])))
        checks.append(("the branch unit corrects the loop exit, the forward taken bnez and the ret",
                       sorted(t for _, t, _, _ in brs) == sorted([bnez_loop + 4, ahead, ahead + 4])))
        if "pc_m" in v:
            src = {bnez_loop + 4: bnez_loop, ahead: ahead - 12, ahead + 4: leaf}
            checks.append(("each redirect comes while its branch is in the memory stage, and the stage is valid",
                           all(m == src.get(t) for _, t, m, _ in brs) and all(mv for mv in br_valid)))
        checks.append(("the divider counts for its 32 iterations or more", div_busy >= 32))
        del base
        md += ["", "## Checks of docs/vexriscv-config.md", ""]
        md += [f"- {'PASS' if ok else 'FAIL'}: {what}" for what, ok in checks]

    md += ["", "## Cycles", "",
           "`valid` is `arbitration_isValid` of decode, execute, memory and write-back (1 = valid). A PC in",
           "parentheses belongs to a stage that is not valid in that cycle: it is not an instruction.", "",
           "| cycle | valid D E M W | PC in decode / execute / memory | events |", "|---|---|---|---|"] + rows
    with open(a.md, "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print(f"vexriscv-wave: wrote {a.md}")

    if a.png:
        try:
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
        except ImportError:
            print("vexriscv-wave: matplotlib is not installed: no picture (pip install matplotlib)",
                  file=sys.stderr)
        else:
            lanes = [("iBus cmd", "icmd", "ipc"), ("iBus rsp", "irsp", None),
                     ("decode prediction", "pred", "predpc"), ("branch redirect", "br", "brpc"),
                     ("decode valid", "v_d", "pc_d"), ("execute valid", "v_e", "pc_e"),
                     ("memory valid", "v_m", "pc_m"), ("write-back valid", "v_w", None),
                     ("div counter", None, "divcnt"),
                     ("dBus cmd", "dcmd", "daddr"), ("dBus rsp", "drsp", None)]
            lanes = [ln for ln in lanes if (ln[1] is None or ln[1] in v) and (ln[2] is None or ln[2] in v)]
            fig, ax = plt.subplots(figsize=(max(10, len(cycles) * 0.22), 0.55 * len(lanes) + 1))
            for row, (name, bit, val) in enumerate(reversed(lanes)):
                y = row * 1.5
                ax.text(-1, y + 0.4, name, ha="right", va="center", fontsize=8)
                for i, c in enumerate(cycles):
                    on = bool(v[bit][i]) if bit else True
                    if bit:
                        ax.plot([c, c + 1], [y + (0.8 if on else 0)] * 2, color="tab:blue", lw=1)
                        if i and bool(v[bit][i - 1]) != on:
                            ax.plot([c, c], [y, y + 0.8], color="tab:blue", lw=1)
                    if val and on and v[val][i] is not None and (bit or i == 0 or v[val][i] != v[val][i - 1]):
                        label = f"{v[val][i]:x}"[-4:] if val != "divcnt" else str(v[val][i])
                        if val == "divcnt" and v[val][i] == 0:
                            continue
                        ax.text(c + 0.5, y + 0.4, label, ha="center", va="center", fontsize=5, rotation=90)
            for c in cycles:
                ax.axvline(c, color="0.9", lw=0.5, zorder=0)
            ax.set_xlim(-12, len(cycles))
            ax.set_xticks(range(0, len(cycles), 5))
            ax.set_ylim(-0.5, len(lanes) * 1.5)
            ax.set_yticks([])
            ax.set_xlabel("cycle (values: low 16 bits, hex; a stage's PC is shown only while it is valid)")
            ax.set_title(f"VexRiscv {a.mode}, I_WAIT={a.i_wait} D_WAIT={a.d_wait}: tools/vexriscv/evidence.S")
            fig.tight_layout()
            fig.savefig(a.png, dpi=150)
            print(f"vexriscv-wave: wrote {a.png}")

    return 0 if all(ok for _, ok in checks) else 1


if __name__ == "__main__":
    sys.exit(main())
