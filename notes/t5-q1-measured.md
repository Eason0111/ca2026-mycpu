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
