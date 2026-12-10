# T5 Q2, measured: wait states

- Parameters: `RAM_WAIT=4`, `BENCHMARK=qrcode-table-M`, `VARIANT=Stall`
- Prediction: [`notes/t5-q2.md`](https://github.com/Eason0111/ca2026-mycpu/blob/46d9895e1da2dda6af2935a71d32a6a4214b42de/notes/t5-q2.md) (commit [`46d9895`](https://github.com/Eason0111/ca2026-mycpu/commit/46d9895e1da2dda6af2935a71d32a6a4214b42de), 2026-12-05 21:13)

## Commands

```
cd ~/ca2026-mycpu/5-soc
make bench-one RAM_WAIT=4 VARIANT=Stall BENCH_OUT=../build/q2.csv > ~/hw3-logs/t5-q2-bench.log 2>&1
```

## Results

The `qrcode-table-M` row of `build/q2.csv`:

```
1: task,variant,arch,benchmark,cycles,instret,cpi,score,score_unit,run_cycles,run_instret,run_cpi,exit,hpm_cycles,hpm_instret,hpm1,hpm2,hpm3,hpm4,hpm5,hpm6,hpm7,hpm8
5: T5,Stall+w4,rv32im_zicsr,qrcode-table-M,3769225,637716,5.911,-,-,19126109,3217273,5.945,0,3769275,637732,92548,83770,0,100256,167540,2102804,668395,0
```

## Comparison with the prediction

- **My parameters:** `RAM_WAIT=4`, `BENCHMARK=qrcode-table-M`, `VARIANT=Stall`
- **Prediction:** [`notes/t5-q2.md`](https://github.com/Eason0111/ca2026-mycpu/blob/46d9895e1da2dda6af2935a71d32a6a4214b42de/notes/t5-q2.md) (commit [`46d9895`](https://github.com/Eason0111/ca2026-mycpu/commit/46d9895e1da2dda6af2935a71d32a6a4214b42de), 2026-12-05 21:13)
- **Measurement:** [`notes/t5-q2-measured.md`](https://github.com/Eason0111/ca2026-mycpu/blob/5fbca0fc0c087377cdd3582ffe819697a2afbb35/notes/t5-q2-measured.md) (commit [`5fbca0f`](https://github.com/Eason0111/ca2026-mycpu/commit/5fbca0fc0c087377cdd3582ffe819697a2afbb35), 2026-12-08 19:38)
- **Commands:**

```
make bench-one RAM_WAIT=4 VARIANT=Stall BENCH_OUT=../build/q2.csv > ~/hw3-logs/t5-q2-bench.log 2>&1
make sim RAM_WAIT=4 VARIANT=Stall ELF=../build/sw/mycpu/rv32im_zicsr/t4hazard.elf SIM_ARGS="+trace=t5-q2.fst +trace-start=5476"
```

| `qrcode-table-M`, `Stall` | `RAM_WAIT=0` (my `t5.csv`) | `RAM_WAIT=4` predicted | `RAM_WAIT=4` measured |
|---|---:|---:|---:|
| `hpm_instret` | 637732 | 637732 | 637732 |
| CPI | 2.361 | 5.702 | 5.911 |
| hpm1 (divider busy) | 92548 | ~84000 | 92548 |
| hpm2 (taken branch or jump) | 83770 | 83770 | 83770 |
| hpm4 (load-use stall) | 390250 | ~0 | 100256 |
| hpm5 (flush bubble) | 167540 | ~0 | 167540 |
| hpm6 (I-side wait) | 83770 | ~2513600 | 2102804 |
| hpm7 (D-side wait) | 133679 | ~401037 | 668395 |
| hpm8 (other) | 34 | 34 | 0 |
| `hpm_cycles` | 1505553 | ~3636430 | 3769275 |

The row of `build/q2.csv`:

```
1: task,variant,arch,benchmark,cycles,instret,cpi,score,score_unit,run_cycles,run_instret,run_cpi,exit,hpm_cycles,hpm_instret,hpm1,hpm2,hpm3,hpm4,hpm5,hpm6,hpm7,hpm8
5: T5,Stall+w4,rv32im_zicsr,qrcode-table-M,3769225,637716,5.911,-,-,19126109,3217273,5.945,0,3769275,637732,92548,83770,0,100256,167540,2102804,668395,0
```

- **The CPI from the number of fetches and loads:** With `RAM_WAIT = 4`, each RAM read takes `1 + 4 = 5` cycles (`AR` to `R`), and because `Axi4LiteMaster` has at most 1 transaction outstanding, `fetchDepth = 4` cannot pipeline fetches: the instruction port delivers at most 1 word per 5 cycles. Counting `F = instret + hpm2 = 637732 + 83770 = 721502` fetches (each taken branch/jump drops 1 in-flight fetch), my fetch-bound estimate was `5 × 721502 = 3607510` cycles (+ `~28920` unhidden divider cycles = `3636430`, `CPI ≈ 5.702`). The measured total `3769275` (`CPI = 5.911`) is only `3.6%` (`+132,845` cycles) higher, coming from periods when `Fetch`'s 4-entry buffer fills up during a 34-cycle division or back-to-back 5-cycle data accesses and briefly stops the fetch port.
- **Each difference explained, event by event:**
  - `hpm7 = 668395 = 5 × 133679` exact (vs my predicted `3 × 133679 = 401037`): at `RAM_WAIT = 0` each RAM load/store waited **1** cycle (`133,679` accesses, not `66,840` at 2 cycles as I had assumed before Q1 was measured), so adding 4 wait states makes every RAM access wait `1 + 4 = 5` cycles in MEM.
  - `hpm1` (`92548`) and `hpm5` (`167540 = 2 × 83770`): both stayed unchanged instead of dropping. In `CPU.scala`, pipeline bubbles carry the cause assigned where they were created (`divider busy` when EX holds a division, `flush bubble` for the 2 flushed slots on an EX redirect), so those bubbles still retire as `hpm1` and `hpm5` unless MEM itself is stalling on `dmem`.
  - `hpm4` (`390250 -> 100256`, vs predicted `~0`): slow 5-cycle fetches separate most producer/consumer pairs (`-289,994` cycles), *except* right after a 5-cycle MEM wait or 34-cycle division when `Fetch` has queued 2–4 instructions in its buffer and issues them back-to-back into ID on `Stall`, recreating `100,256` RAW stalls.
  - `hpm8` (`34 -> 0`): because consecutive fetches arrive 5 cycles apart, EX and MEM have already drained before a serializing CSR instruction reaches ID, eliminating `serial_wait`/`behind_serial` bubbles in favor of `!head.valid` I-side waits.
  - `hpm6` (`2102804`, vs `~2513600`): absorbs the remaining I-side fetch-empty cycles (`3769275 − 637732 − 92548 − 100256 − 167540 − 668395 = 2102804` exact).
- **One fetch and one load in a waveform:**

![t5-q2](https://hackmd.io/_uploads/HykyT_Hx7l.png)

From `t5-q2.fst` (`t4hazard.elf`, `RAM_WAIT = 4`, `Stall`, FST `t = 2 × cycle + 1`; master `RREADY` is tied to `1`), here are one complete instruction fetch (`0x8000006c` in cycles `5476..5481`) and one complete data load (`0x80001cc0` in cycles `5509..5514`; the previous iteration's load of `0x80001cc0` also completes its `RVALID = 1` at cycle `5479` / `t = 10959`):

| Cycle (`FST t`) | Fetch port (`i_master`): `ARVALID` `ARREADY` | `RVALID` | Data port (`d_master`, cycles `5509..5514`): `ARVALID` `ARREADY` | `RVALID` |
|---:|:-:|:-:|:-:|:-:|
| `5476` (`10953`) / `5509` (`11019`) | `1` `1` (`0x8000006c` accepted) | `1` (prev word) | `1` `1` (`0x80001cc0` accepted) | `0` |
| `5477` (`10955`) / `5510` (`11021`) | `0` `0` (wait 1 of 4) | `0` | `0` `0` (wait 1 of 4) | `0` |
| `5478` (`10957`) / `5511` (`11023`) | `0` `0` (wait 2 of 4) | `0` | `0` `0` (wait 2 of 4) | `0` |
| `5479` (`10959`) / `5512` (`11025`) | `0` `0` (wait 3 of 4) | `0` | `0` `0` (wait 3 of 4) | `0` |
| `5480` (`10961`) / `5513` (`11027`) | `0` `0` (wait 4 of 4) | `0` | `0` `0` (wait 4 of 4) | `0` |
| `5481` (`10963`) / `5514` (`11029`) | `1` `1` (`0x80000070` accepted) | `1` (`0x00000013`) | `0` `1` (slave idle again) | `1` (`0x00000009`) |
