# T4 Q1, measured: wait states

- Parameters: `VARIANT=EarlyBranch`, `I_WAIT=1`, `D_WAIT=4`
- Prediction: [`notes/t4-q1.md`](https://github.com/Eason0111/ca2026-mycpu/blob/559d9fbd38c583faa7ebc42db6382334175c559c/notes/t4-q1.md) (commit [`559d9fb`](https://github.com/Eason0111/ca2026-mycpu/commit/559d9fbd38c583faa7ebc42db6382334175c559c), 2026-12-05 20:50)

## Commands

```
cd ~/ca2026-mycpu/4-pipeline
make bench-one I_WAIT=1 D_WAIT=4 VARIANT=EarlyBranch BENCH_OUT=../build/q1.csv > ~/hw3-logs/t4-q1-bench.log 2>&1
```

## Results

The Dhrystone row of `build/q1.csv`:

```
1: task,variant,arch,benchmark,cycles,instret,cpi,score,score_unit,run_cycles,run_instret,run_cpi,exit,hpm_cycles,hpm_instret,hpm1,hpm2,hpm3,hpm4,hpm5,hpm6,hpm7,hpm8
2: T4,EarlyBranch+i1+d4,rv32im_zicsr,dhrystone,710051,243020,2.922,400,DMIPS/MHz*1000,791416,273347,2.895,0,710099,243041,0,43509,0,35000,23009,23009,386012,28
```

## Comparison with the prediction

- **My parameters:** `VARIANT=EarlyBranch`, `I_WAIT=1`, `D_WAIT=4`
- **Prediction:** [`notes/t4-q1.md`](https://github.com/Eason0111/ca2026-mycpu/blob/559d9fbd38c583faa7ebc42db6382334175c559c/notes/t4-q1.md) (commit [`559d9fb`](https://github.com/Eason0111/ca2026-mycpu/commit/559d9fbd38c583faa7ebc42db6382334175c559c), 2026-12-05 20:50)
- **Measurement:** [`notes/t4-q1-measured.md`](https://github.com/Eason0111/ca2026-mycpu/blob/5fbca0fc0c087377cdd3582ffe819697a2afbb35/notes/t4-q1-measured.md) (commit [`5fbca0f`](https://github.com/Eason0111/ca2026-mycpu/commit/5fbca0fc0c087377cdd3582ffe819697a2afbb35), 2026-12-08 19:38)
- **Command:**

```
make bench-one I_WAIT=1 D_WAIT=4 VARIANT=EarlyBranch BENCH_OUT=../build/q1.csv > ~/hw3-logs/t4-q1-bench.log 2>&1
```

The Dhrystone row of `build/q1.csv`:

```
1: task,variant,arch,benchmark,cycles,instret,cpi,score,score_unit,run_cycles,run_instret,run_cpi,exit,hpm_cycles,hpm_instret,hpm1,hpm2,hpm3,hpm4,hpm5,hpm6,hpm7,hpm8
2: T4,EarlyBranch+i1+d4,rv32im_zicsr,dhrystone,710051,243020,2.922,400,DMIPS/MHz*1000,791416,273347,2.895,0,710099,243041,0,43509,0,35000,23009,23009,386012,28
```

| Dhrystone | Baseline (my `t4.csv`, no wait states) | Predicted | Measured |
|---|---:|---:|---:|
| `hpm_cycles` | 321582 | 751103 | 710099 |
| `instret` | 243020 | 243020 | 243020 |
| CPI | 1.323 | 3.091 | 2.922 |
| hpm1 (divider busy) | 0 | unchanged | 0 |
| hpm2 (taken branch or jump) | 43509 | 43509 | 43509 |
| hpm4 (load-use stall) | 35000 | unchanged | 35000 |
| hpm5 (flush bubble) | 43509 | unchanged | 23009 |
| hpm6 (I-side wait) | 0 | 43509 | 23009 |
| hpm7 (D-side wait) | 0 | 386012 | 386012 |
| hpm8 (other) | 32 | unchanged | 28 |

- **CPI change against the README's table** (EarlyBranch Dhrystone, CPI 1.323): CPI rises from `1.323` to `2.922` (`+1.599`, `710051 / 243020`), `0.169` lower than my no-overlap prediction of `3.091` because `41,004` non-retiring cycles (`751103 − 710099`) were hidden behind the 4-cycle data memory waits.
- **Each difference explained, event by event:** (Note `hpm_instret = 243041` in both CSVs, so `710099 − 243041 = 467058 = 0 + 35000 + 23009 + 23009 + 386012 + 28` exactly.)
  - `hpm7` (`386012`): matches `4 × (58000 + 38503)` to the exact cycle, because `accessAtAccept = false` and `depth = 1` make every load and store wait 4 cycles in MEM, and D-side wait has the highest priority in the partition.
  - `hpm1` (`0`), `hpm2` (`43509`), and `hpm4` (`35000`): all match exactly. Cycles where a load's consumer also waits in ID while the load sits in MEM are charged to `hpm7`, so `hpm4` stays at `35000`.
  - `hpm5` (`43509 -> 23009`, `-20500`) and `hpm6` (`predicted 43509 -> 23009`, `-20500`): in `500` Dhrystone iterations, `41` taken branches/jumps per iteration (`500 × 41 = 20,500`) resolve in ID while an older load or store is waiting 4 cycles in MEM (`D_WAIT = 4`). While MEM holds the pipeline stalled, `Fetch` redirects immediately, pays its 1-cycle `I_WAIT`, and buffers the target instruction *during* those 4 D-side wait cycles. By partition priority (`D-side > I-side > divider > load-use > flush > other`), those cycles are already counted in `hpm7`, hiding both the 1-cycle I-side wait (`-20500` in `hpm6`) and the 1-cycle flush bubble (`-20500` in `hpm5`).
  - `hpm8` (`32 -> 28`, `-4`): 4 serialization cycles around the counter boundary overlapped with memory waits and were promoted to `hpm7`/`hpm6` by priority (`20500 + 20500 + 4 = 41004`, explaining the entire `751103 -> 710099` gap and the `3.091 -> 2.922` CPI difference).
- **Is `fetchDepth` (4) enough for `I_WAIT=1` on straight-line code? The depth a given `I_WAIT` needs, and the check against `hpm6`:** Yes. If each fetch answer arrives `w` cycles after its request, sustaining 1 instruction/cycle requires `t, t+1, ..., t+w` to be outstanding simultaneously, so `fetchDepth >= w + 1`. For `I_WAIT = 1`, `w + 1 = 2 <= 4`, so straight-line code never stalls on `Fetch` (`fetchDepth = 4` suffices up to `I_WAIT = 3`). Measured `hpm6 = 23009 <= hpm2 = 43509` confirms this: `hpm6` is at most 1 cycle per redirect (zero straight-line waits), whereas an insufficient `fetchDepth` would add I-side waits on straight-line instructions and push `hpm6` toward `instret` (`243020`).
