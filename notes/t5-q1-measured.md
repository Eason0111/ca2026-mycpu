# T5 Q1, measured: the price of the bus

- Parameters: `BENCHMARK=qrcode-table-Q`, `VARIANT=Stall`; the other variant: `Forward`
- Prediction: [`notes/t5-q1.md`](https://github.com/Eason0111/ca2026-mycpu/blob/3be8e5f1a357ebf631e562ebee16c55e668a302e/notes/t5-q1.md) (commit [`3be8e5f`](https://github.com/Eason0111/ca2026-mycpu/commit/3be8e5f1a357ebf631e562ebee16c55e668a302e), 2026-12-05 20:58)

## Commands

```
cd ~/ca2026-mycpu/5-soc
for v in Stall Forward; do make bench-one VARIANT=$v BENCH_OUT=../build/t5q1-$v.csv > ~/hw3-logs/t5-q1-$v.log 2>&1; done
```

## Results

`build/t5q1-Stall.csv`:

```
1: task,variant,arch,benchmark,cycles,instret,cpi,score,score_unit,run_cycles,run_instret,run_cpi,exit,hpm_cycles,hpm_instret,hpm1,hpm2,hpm3,hpm4,hpm5,hpm6,hpm7,hpm8
6: T5,Stall,rv32im_zicsr,qrcode-table-Q,1966182,825486,2.382,-,-,7683531,3217229,2.388,0,1966206,825502,133824,108706,0,508756,217412,108706,171972,34
```

`build/t5q1-Forward.csv`:

```
1: task,variant,arch,benchmark,cycles,instret,cpi,score,score_unit,run_cycles,run_instret,run_cpi,exit,hpm_cycles,hpm_instret,hpm1,hpm2,hpm3,hpm4,hpm5,hpm6,hpm7,hpm8
6: T5,Forward,rv32im_zicsr,qrcode-table-Q,1513644,825486,1.834,-,-,5920339,3217141,1.840,0,1513668,825502,133824,108706,0,56218,217412,108706,171972,34
```

## Comparison with the prediction

- **My parameters:** `BENCHMARK=qrcode-table-Q`, `VARIANT=Stall`; the other variant: `Forward`
- **Prediction:** [`notes/t5-q1.md`](https://github.com/Eason0111/ca2026-mycpu/blob/3be8e5f1a357ebf631e562ebee16c55e668a302e/notes/t5-q1.md) (commit [`3be8e5f`](https://github.com/Eason0111/ca2026-mycpu/commit/3be8e5f1a357ebf631e562ebee16c55e668a302e), 2026-12-05 20:58)
- **Measurement:** [`notes/t5-q1-measured.md`](https://github.com/Eason0111/ca2026-mycpu/blob/5fbca0fc0c087377cdd3582ffe819697a2afbb35/notes/t5-q1-measured.md) (commit [`5fbca0f`](https://github.com/Eason0111/ca2026-mycpu/commit/5fbca0fc0c087377cdd3582ffe819697a2afbb35), 2026-12-08 19:38)
- **Commands:**

```
for v in Stall Forward; do make bench-one VARIANT=$v BENCH_OUT=../build/t5q1-$v.csv > ~/hw3-logs/t5-q1-$v.log 2>&1; done
grep qrcode-table-Q ../build/t5q1-Stall.csv ../build/t5q1-Forward.csv
```

- **Note on the order of my runs:** I ran `make bench` (which created `build/bench/t5.csv`) on `2026-12-05 14:23 +0800` when verifying T5, before committing and pushing `notes/t5-q1.md` at `2026-12-05 20:58 +0800` (`3be8e5f`). When writing `notes/t5-q1.md`, I derived my prediction from `build/bench/t4.csv` and T4's retire-log load/store counts without checking the `qrcode-table-Q` row of `t5.csv` (which is also why my prediction estimated 2 wait cycles per bus access/redirect instead of the actual 1).

| `qrcode-table-Q` | T4 `Stall` | T5 `Stall` predicted | T5 `Stall` measured | T4 `Forward` | T5 `Forward` predicted | T5 `Forward` measured |
|---|---:|---:|---:|---:|---:|---:|
| `hpm_instret` | 825502 | 825502 | 825502 | 825502 | 825502 | 825502 |
| hpm1 (divider busy) | 133824 | 133824 (≤) | 133824 | 133824 | 133824 (≤) | 133824 |
| hpm2 (taken branch or jump) | 108706 | 108706 | 108706 | 108706 | 108706 | 108706 |
| hpm4 (load-use stall) | 514196 | 514196 (≤) | 508756 | 56218 | 56218 (≤) | 56218 |
| hpm5 (flush bubble) | 217412 | 217412 (≤) | 217412 | 217412 | 217412 (≤) | 217412 |
| hpm6 (I-side wait) | 0 | 217412 | 108706 | 0 | 217412 | 108706 |
| hpm7 (D-side wait) | 0 | 343944 | 171972 | 0 | 343944 | 171972 |
| hpm8 (other) | 34 | 34 | 34 | 34 | 34 | 34 |
| `hpm_cycles` | 1690968 | 2252324 | 1966206 | 1232990 | 1794346 | 1513668 |

(≤: my prediction said these can only go down.)

- **Each difference explained, on `Stall`:**
  - `hpm6 = 108706 = 1 × hpm2` (half my predicted `217412`) and `hpm7 = 171972 = 1 × (127552 + 44420)` (half my predicted `343944`): in my derivation I double-counted an input latch in `Axi4LiteMaster`. As `Axi4LiteMaster.scala` (`start_read` / `start_write`) and the README's `bus-waves.png` show, when the master is idle it drives `ARVALID` (or `AWVALID`+`WVALID`) *in the same cycle* `t` that it accepts the core's request, and `Axi4LiteRam` answers from a register in `t + 1`. Compared with T4's same-cycle (`t`) RAM port, each RAM load/store and each redirect adds **1** wait cycle, not 2.
  - `hpm4` dropped by `514196 − 508756 = 5440` cycles (matching the `≤` direction I predicted): on `Stall`, when a load/store waits 1 extra cycle in MEM (`hpm7`), the whole pipeline pauses while any older value already reaching WB becomes readable, and cycles where MEM waits are classified as D-side wait (`hpm7`, highest priority) rather than a data-hazard bubble (`hpm4`).
  - `hpm1` (`133824`), `hpm2` (`108706`), `hpm5` (`217412`), and `hpm8` (`34`) stayed unchanged, giving `1690968 + 108706 + 171972 − 5440 = 1966206` exact.
- **Each difference explained, on `Forward`:**
  - `hpm6 = 108706 = 1 × hpm2` and `hpm7 = 171972 = 1 × 171972` for the exact same 1-cycle-per-transaction reason.
  - Unlike `Stall`, `hpm4` stayed completely unchanged (`56218`): on `Forward`, `hpm4` only counts true load-use hazards (a consumer in ID waiting for a load in EX, or in MEM while waiting—and the README notes that extra MEM-wait cycles go to `hpm7` without removing the 1-cycle EX load-use bubble already injected behind the load). Thus `hpm1`, `hpm4`, `hpm5`, and `hpm8` are all identical to T4, and `hpm_cycles = 1232990 + 108706 + 171972 = 1513668` to the exact cycle.
