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

## Comparison with the prediction

- **My parameter:** `TICK_DIVISOR=59`
- **Prediction:** [`notes/t3-q2.md`](https://github.com/Eason0111/ca2026-mycpu/blob/0dc3b1975a82de972cb5c34032f48f2996c4ceea/notes/t3-q2.md) (commit [`0dc3b19`](https://github.com/Eason0111/ca2026-mycpu/commit/0dc3b1975a82de972cb5c34032f48f2996c4ceea), 2026-12-05 15:36)
- **Measurement:** [`notes/t3-q2-measured.md`](https://github.com/Eason0111/ca2026-mycpu/blob/5fbca0fc0c087377cdd3582ffe819697a2afbb35/notes/t3-q2-measured.md) (commit [`5fbca0f`](https://github.com/Eason0111/ca2026-mycpu/commit/5fbca0fc0c087377cdd3582ffe819697a2afbb35), 2026-12-08 19:38)
- **Commands:**

```
for p in irqtrap perf; do make sim ELF=../build/sw/mycpu/rv32im_zicsr/$p.elf > ~/hw3-logs/t3-q2-$p-default.log 2>&1; done
make verilator TICK_DIVISOR=59
for p in irqtrap perf; do make sim TICK_DIVISOR=59 ELF=../build/sw/mycpu/rv32im_zicsr/$p.elf > ~/hw3-logs/t3-q2-$p-59.log 2>&1; done
make cosim-programs TICK_DIVISOR=59 > ~/hw3-logs/t3-q2-cosim.log 2>&1; echo "exit=$?" >> ~/hw3-logs/t3-q2-cosim.log
```

| Output line | `TICK_DIVISOR=1` | `TICK_DIVISOR=59`, predicted | `TICK_DIVISOR=59`, measured |
|---|---|---|---|
| `irqtrap` `cycles` | 35528 | ~709k–732k (`740528 − K`) | 711926 |
| `irqtrap` `instret` | 31550 | `31550 + (531000 − K)` (~531k–554k) | 534032 |
| `irqtrap` `ticks:` | 6 | 6 | 6 |
| `irqtrap` `wfi:` | 2 more ticks, woken at least twice | 2 more ticks, woken at least twice | 2 more ticks, woken at least twice |
| `irqtrap` `perf:` ticks in the checksum | 6 of 8 | 0 of 8 | 0 of 8 |
| `perf` program: `mcycle`, `minstret` | 3552, 1410 | 3552, 1410 (unchanged) | 3552, 1410 |
| `perf` program: events 1 and 2 (others 0) | 2142, 128 | 2142, 128 (unchanged) | 2142, 128 |
| `perf` `cycles`, `instret` | 17028, 12846 | 17028, 12846 (unchanged) | 17028, 12846 |
| `make cosim-programs TICK_DIVISOR=59` | | passes (`exit=0`) | `exit=0` |

The four runs:

```
2: /home/eason/ca2026-mycpu/build/t3-tick59/Vsim +elf=../build/sw/mycpu/rv32im_zicsr/irqtrap.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=66d63064df5f nonce=bc306de45986 pred=T3.Q2@0dc3b1975a'
4: ticks: 6
5: wfi: 2 more ticks, woken at least twice
7: perf: 0 of 8 ticks landed in the checksum
8: cycles=711926 instret=534032
```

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

- **Which lines change, which do not, and why:** Every functional output of `irqtrap` (`checksum`, `ticks: 6`, `wfi: 2 more ticks...`) and every single number of `perf` stay identical, because `perf` never enables timer interrupts or reads CLINT, and `irqtrap` is written to wait until all 6 + 2 ticks arrive regardless of timer speed. Only `irqtrap`'s timing lines change: `perf: ticks landed in the checksum` drops from `6 of 8` to `0 of 8` (at `TICK_DIVISOR=59`, the first tick arrives at `1500 × 59 = 88,500` cycles, long after `checksum(3000)` has finished in ~28.6k cycles), and `cycles` and `instret` jump to `711926` and `534032`.
- **The change of `irqtrap`'s cycle count, from the number of ticks and the wait of its two WFIs:** At `D = 59`, one `PERIOD = 1500` interval costs `1500 × 59 = 88,500` cycles instead of `1,500`. Phase 1 waits for 6 ticks (`6 × 88,500 = 531,000` cycles, plus 5 handler delays between `trap` and `mtime()`), and Phase 2 sleeps in two `wfi`s for `2 × 88,500 = 177,000` cycles (`174,000` more WFI sleep cycles than `D = 1`). Indeed, non-retiring cycles grow from `35528 − 31550 = 3978` to `711926 − 534032 = 177894`, an increase of `173,916` cycles (matching `174,000` within 84 cycles of `mtime` tick-phase alignment and handler instructions). Adding the remaining fixed startup/print cycles gives `711,926`.
- **Why `instret` grows too:** After `checksum(3000)` finishes, `irqtrap` waits for the 6th tick in a busy-wait loop `while (ticks < TICKS);`. Unlike `wfi`, that spin loop retires load/compare/branch instructions every cycle while waiting (`~531,000 − 28,600 ≈ 502,482` extra retired instructions, taking `instret` from `31,550` to `534,032`).
- **Why `make cosim-programs TICK_DIVISOR=59` still agrees with the golden model:** Co-simulation feeds the golden model from the DUT's retire/trap stream at instruction boundaries (checking that an interrupt trap occurs only when legal and updates CSRs/PC identically), and `irqtrap`'s architectural behavior is valid under any interrupt delivery schedule.
- **Each difference from my prediction explained:** My formula `cycles ≈ 740528 − K` and `instret ≈ 31550 + (531000 − K)` matches `711926` and `534032` with `K ≈ 28,550` cycles for `checksum(3000)`, right inside my predicted `709k–732k` range. `cycles − instret` was `177,894` vs my predicted `177,978` (off by 84 cycles, well within the `±120`-cycle `mtime` prescaler quantization I noted in step 6 of my derivation).
