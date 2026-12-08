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
