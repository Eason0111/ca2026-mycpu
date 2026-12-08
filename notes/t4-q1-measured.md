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
