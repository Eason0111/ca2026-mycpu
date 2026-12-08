# T3 Q2, measured: the tick divisor

- Parameter: `TICK_DIVISOR=59`
- Prediction: [`notes/t3-q2.md`](https://github.com/Eason0111/ca2026-mycpu/blob/0dc3b1975a82de972cb5c34032f48f2996c4ceea/notes/t3-q2.md) (commit [`0dc3b19`](https://github.com/Eason0111/ca2026-mycpu/commit/0dc3b1975a82de972cb5c34032f48f2996c4ceea), 2026-12-05 15:36)

## Commands

```
cd ~/ca2026-mycpu/3-csr-trap
for p in irqtrap perf; do make sim ELF=../build/sw/mycpu/rv32im_zicsr/$p.elf > ~/hw3-logs/t3-q2-$p-default.log 2>&1; done
make verilator TICK_DIVISOR=59 2>&1 | tail -1
for p in irqtrap perf; do make sim TICK_DIVISOR=59 ELF=../build/sw/mycpu/rv32im_zicsr/$p.elf > ~/hw3-logs/t3-q2-$p-59.log 2>&1; done
make cosim-programs TICK_DIVISOR=59 > ~/hw3-logs/t3-q2-cosim.log 2>&1; echo "exit=$?" >> ~/hw3-logs/t3-q2-cosim.log
```

## Results

`irqtrap`, default `TICK_DIVISOR`:

```
1: /home/eason/ca2026-mycpu/build/t3/Vsim +elf=../build/sw/mycpu/rv32im_zicsr/irqtrap.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=66d63064df5f nonce=8fcef7979ebf'
3: ticks: 6
4: wfi: 2 more ticks, woken at least twice
6: perf: 6 of 8 ticks landed in the checksum
7: cycles=35528 instret=31550
```

`irqtrap`, `TICK_DIVISOR=59`:

```
2: /home/eason/ca2026-mycpu/build/t3-tick59/Vsim +elf=../build/sw/mycpu/rv32im_zicsr/irqtrap.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=66d63064df5f nonce=bc306de45986 pred=T3.Q2@0dc3b1975a'
4: ticks: 6
5: wfi: 2 more ticks, woken at least twice
7: perf: 0 of 8 ticks landed in the checksum
8: cycles=711926 instret=534032
```

`perf`, default `TICK_DIVISOR`:

```
1: /home/eason/ca2026-mycpu/build/t3/Vsim +elf=../build/sw/mycpu/rv32im_zicsr/perf.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=66d63064df5f nonce=119ec6867021'
3: perf: mcycle 3552
4: perf: minstret 1410
5: perf: event 1 (divider busy) 2142
6: perf: event 2 (taken branch or jump) 128
7: perf: event 3 (trap taken) 0
8: perf: event 4 (load-use stall) 0
9: perf: event 5 (flush bubble) 0
10: perf: event 6 (I-side wait) 0
11: perf: event 7 (D-side wait) 0
12: perf: event 8 (other) 0
16: cycles=17028 instret=12846
```

`perf`, `TICK_DIVISOR=59`:

```
2: /home/eason/ca2026-mycpu/build/t3-tick59/Vsim +elf=../build/sw/mycpu/rv32im_zicsr/perf.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=66d63064df5f nonce=ff1e6765884b pred=T3.Q2@0dc3b1975a'
4: perf: mcycle 3552
5: perf: minstret 1410
6: perf: event 1 (divider busy) 2142
7: perf: event 2 (taken branch or jump) 128
8: perf: event 3 (trap taken) 0
9: perf: event 4 (load-use stall) 0
10: perf: event 5 (flush bubble) 0
11: perf: event 6 (I-side wait) 0
12: perf: event 7 (D-side wait) 0
13: perf: event 8 (other) 0
17: cycles=17028 instret=12846
```

`make cosim-programs TICK_DIVISOR=59`:

```
[info] PASS quiz-enc: 4432346 records in 4436086 cycles (3740 without a record) agree with the golden model, exit 0
  RUN      fibonacci (+retire-log)
  RUN      jit (+retire-log)
[info] PASS fibonacci: 2552643 records in 2552643 cycles (0 without a record) agree with the golden model, exit 0
[info] PASS jit: 795 records in 795 cycles (0 without a record) agree with the golden model, exit 42
exit=0
```
