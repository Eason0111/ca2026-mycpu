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
