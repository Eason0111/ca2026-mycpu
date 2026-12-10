# T1 Q3, measured: counting loops

- Parameters: `LOOPS=700` and `LOOPS=1400`
- Prediction: [`notes/t1-q3.md`](https://github.com/Eason0111/ca2026-mycpu/blob/35d19c1968afa97fc3ac4a0280955553ef682090/notes/t1-q3.md) (commit [`35d19c1`](https://github.com/Eason0111/ca2026-mycpu/commit/35d19c1968afa97fc3ac4a0280955553ef682090), 2026-12-05 15:03)

## Commands

The shell history no longer has the `make` commands; the simulator's command line of each run, as its log printed it:

```
/home/eason/ca2026-mycpu/build/t1/Vsim +elf=../build/loops700/sw/mycpu/rv32i/dhrystone.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=84d8751c432b nonce=290e7848bc3b' +retire-log=/home/eason/hw3-logs/t1-q3-700.retire
/home/eason/ca2026-mycpu/build/t1/Vsim +elf=../build/loops1400/sw/mycpu/rv32i/dhrystone.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=84d8751c432b nonce=b413068e512b'
```

## Results

| | `LOOPS=700` | `LOOPS=1400` |
|---|---:|---:|
| `perf: cycles` | 342383 | 684683 |
| `perf: instret` | 342382 | 684682 |
| `perf: cycles/loop` | 489 | 489 |
| harness `cycles` | 374667 | 717335 |
| harness `instret` | 374667 | 717335 |

The SimCtrl reads (`0x10001xxx`) in the retire log of `LOOPS=700`, with their line numbers:

```
11048: pc=80000044 inst=00052503 next=80000048 rd=10 val=00000000 mem=r:1000100c:4:00000000 csr=- trap=- halt=0 mip=-
11053: pc=80000044 inst=00052503 next=80000048 rd=10 val=00002b2b mem=r:10001008:4:00002b2b csr=- trap=- halt=0 mip=-
11058: pc=80000044 inst=00052503 next=80000048 rd=10 val=00000000 mem=r:1000100c:4:00000000 csr=- trap=- halt=0 mip=-
11088: pc=80000044 inst=00052503 next=80000048 rd=10 val=00000000 mem=r:10001014:4:00000000 csr=- trap=- halt=0 mip=-
11093: pc=80000044 inst=00052503 next=80000048 rd=10 val=00002b53 mem=r:10001010:4:00002b53 csr=- trap=- halt=0 mip=-
11098: pc=80000044 inst=00052503 next=80000048 rd=10 val=00000000 mem=r:10001014:4:00000000 csr=- trap=- halt=0 mip=-
353431: pc=80000044 inst=00052503 next=80000048 rd=10 val=00000000 mem=r:1000100c:4:00000000 csr=- trap=- halt=0 mip=-
353436: pc=80000044 inst=00052503 next=80000048 rd=10 val=0005649a mem=r:10001008:4:0005649a csr=- trap=- halt=0 mip=-
353441: pc=80000044 inst=00052503 next=80000048 rd=10 val=00000000 mem=r:1000100c:4:00000000 csr=- trap=- halt=0 mip=-
353470: pc=80000044 inst=00052503 next=80000048 rd=10 val=00000000 mem=r:10001014:4:00000000 csr=- trap=- halt=0 mip=-
```

## Comparison with the prediction

- **My parameter:** `LOOPS=700` and `LOOPS=1400`
- **Prediction:** [`notes/t1-q3.md`](https://github.com/Eason0111/ca2026-mycpu/blob/35d19c1968afa97fc3ac4a0280955553ef682090/notes/t1-q3.md) (commit [`35d19c1`](https://github.com/Eason0111/ca2026-mycpu/commit/35d19c1968afa97fc3ac4a0280955553ef682090), 2026-12-05 15:03)
- **Measurement:** [`notes/t1-q3-measured.md`](https://github.com/Eason0111/ca2026-mycpu/blob/5fbca0fc0c087377cdd3582ffe819697a2afbb35/notes/t1-q3-measured.md) (commit [`5fbca0f`](https://github.com/Eason0111/ca2026-mycpu/commit/5fbca0fc0c087377cdd3582ffe819697a2afbb35), 2026-12-08 19:38)
- **Commands:**

```
make -C ../software dhrystone LOOPS=700 BUILD=../build/loops700
make -C ../software dhrystone LOOPS=1400 BUILD=../build/loops1400
make sim ELF=../build/loops700/sw/mycpu/rv32i/dhrystone.elf
make sim ELF=../build/loops1400/sw/mycpu/rv32i/dhrystone.elf
```

| | `LOOPS=700` | `LOOPS=1400` |
|---|---:|---:|
| `perf: cycles` | 342383 | 684683 |
| `perf: instret` | 342382 | 684682 |
| `perf: cycles/loop` | 489 | 489 |
| harness `cycles` | 374667 | 717335 |

From the two measured runs alone:
- $\text{cycles per loop} = (684683 - 342383) / (1400 - 700) = 342300 / 700 = 489$
- $\text{cycles outside the loop (in window)} = 342383 - 700 \times 489 = 83$

| From the two runs | Predicted | Measured |
|---|---:|---:|
| cycles per loop | 489 | 489 |
| cycles of the measured region outside the loop | 83 | 83 |
| `perf: cycles` − `perf: instret` | 1 | 1 |

- **Each difference explained:** Inside the measured window (`perf: cycles` and `perf: instret`), every number matched my prediction to the exact cycle (`342383 / 342382` and `684683 / 684682`). Only the whole-run harness `cycles` came out slightly higher than my rough `374499 / 716799` estimates (`374667` and `717335`, i.e., `+168` and `+536` cycles), because the post-measurement `printf` calls divide and format different numbers (including an extra decimal digit in `1400`), and RV32I software division depends on operand values.
- **Compared with the `perf: cycles/loop` line:** Dhrystone prints integer division `perf_cycles / LOOPS` (`342383 / 700 = 489` and `684683 / 1400 = 489`), which agrees with `489` because the 83-cycle window overhead satisfies `83 < 700` and truncates away.
- **Why `perf: cycles` and `perf: instret` differ by a constant:** the SimCtrl reads (`0x10001xxx`) in my retire log of `LOOPS=700`:

```
11048: pc=80000044 inst=00052503 next=80000048 rd=10 val=00000000 mem=r:1000100c:4:00000000 csr=- trap=- halt=0 mip=-
11053: pc=80000044 inst=00052503 next=80000048 rd=10 val=00002b2b mem=r:10001008:4:00002b2b csr=- trap=- halt=0 mip=-
11058: pc=80000044 inst=00052503 next=80000048 rd=10 val=00000000 mem=r:1000100c:4:00000000 csr=- trap=- halt=0 mip=-
11088: pc=80000044 inst=00052503 next=80000048 rd=10 val=00000000 mem=r:10001014:4:00000000 csr=- trap=- halt=0 mip=-
11093: pc=80000044 inst=00052503 next=80000048 rd=10 val=00002b53 mem=r:10001010:4:00002b53 csr=- trap=- halt=0 mip=-
11098: pc=80000044 inst=00052503 next=80000048 rd=10 val=00000000 mem=r:10001014:4:00000000 csr=- trap=- halt=0 mip=-
353431: pc=80000044 inst=00052503 next=80000048 rd=10 val=00000000 mem=r:1000100c:4:00000000 csr=- trap=- halt=0 mip=-
353436: pc=80000044 inst=00052503 next=80000048 rd=10 val=0005649a mem=r:10001008:4:0005649a csr=- trap=- halt=0 mip=-
353441: pc=80000044 inst=00052503 next=80000048 rd=10 val=00000000 mem=r:1000100c:4:00000000 csr=- trap=- halt=0 mip=-
353470: pc=80000044 inst=00052503 next=80000048 rd=10 val=00000000 mem=r:10001014:4:00000000 csr=- trap=- halt=0 mip=-
353475: pc=80000044 inst=00052503 next=80000048 rd=10 val=000564c1 mem=r:10001010:4:000564c1 csr=- trap=- halt=0 mip=-
353480: pc=80000044 inst=00052503 next=80000048 rd=10 val=00000000 mem=r:10001014:4:00000000 csr=- trap=- halt=0 mip=-
```

Each 64-bit counter read performs three `lw` accesses (`HI`, `LO`, `HI`) to guard against rollover: `0x1000100c` / `0x10001008` are SimCtrl `CYCLE_HI` / `CYCLE_LO`, and `0x10001014` / `0x10001010` are `INSTRET_HI` / `INSTRET_LO`. At `bench_mark_start`, `CYCLE_LO` is read at record `11053` (value `0x2b2b = 11051`) and `INSTRET_LO` at record `11093` (value `0x2b53 = 11091`), **40** records later (`39` records strictly between them). At `bench_mark_stop`, `CYCLE_LO` is read at record `353436` (value `0x5649a = 353434`, giving `353434 - 11051 = 342383`) and `INSTRET_LO` at record `353475` (`INSTRET_HI` starts at `353470`, `353470 - 353431 = 39` records after `CYCLE_HI`), **39** records later (`38` records strictly between them). Because `INSTRET` starts 40 instructions after `CYCLE` but stops only 39 instructions after `CYCLE`, the `INSTRET` window is always `40 - 39 = 1` instruction shorter (`342382`), independent of `LOOPS`.
