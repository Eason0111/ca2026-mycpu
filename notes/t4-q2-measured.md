# T4 Q2, measured: one hazard, three variants

- My sequence: ALU-load (address), `add a1, t1, t1; lw s0, 0(a1)`
- My program: `t4hazard`, [`software/programs/t4hazard/main.S`](https://github.com/Eason0111/ca2026-mycpu/blob/66d63064df5f82d378c4a1b93437c16e49f00fcc/software/programs/t4hazard/main.S)
- Prediction: [`notes/t4-q2.md`](https://github.com/Eason0111/ca2026-mycpu/blob/1b2aabd808185c85eb4659b4c85e0cc6850b98c3/notes/t4-q2.md) (commit [`1b2aabd`](https://github.com/Eason0111/ca2026-mycpu/commit/1b2aabd808185c85eb4659b4c85e0cc6850b98c3), 2026-12-06 16:07)

## Commands

```
cd ~/ca2026-mycpu/4-pipeline
for v in Stall Forward EarlyBranch; do echo "== $v"; make sim VARIANT=$v ELF=../build/sw/mycpu/rv32im_zicsr/t4hazard.elf SIM_ARGS="+retire-log=$HOME/hw3-logs/t4-q2-$v.retire" 2>&1 | grep -E "Vsim|t4hazard|cycles="; done | tee ~/hw3-logs/t4-q2-measure.log
for v in Stall Forward EarlyBranch; do echo "== $v"; sed -n '3000,3012p' ~/hw3-logs/t4-q2-$v.retire; done
```

## Results

```
== Stall
/home/eason/ca2026-mycpu/build/t4-stall/Vsim +elf=../build/sw/mycpu/rv32im_zicsr/t4hazard.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=1b2aabd80818 nonce=2b201c3ebe99' +retire-log=/home/eason/hw3-logs/t4-q2-Stall.retire
t4hazard: done
cycles=10368 instret=6171
== Forward
/home/eason/ca2026-mycpu/build/t4-forward/Vsim +elf=../build/sw/mycpu/rv32im_zicsr/t4hazard.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=1b2aabd80818 nonce=0b44d9ea5e18' +retire-log=/home/eason/hw3-logs/t4-q2-Forward.retire
t4hazard: done
cycles=8297 instret=6171
== EarlyBranch
/home/eason/ca2026-mycpu/build/t4-earlybranch/Vsim +elf=../build/sw/mycpu/rv32im_zicsr/t4hazard.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=1b2aabd80818 nonce=047745906492' +retire-log=/home/eason/hw3-logs/t4-q2-EarlyBranch.retire
t4hazard: done
cycles=7262 instret=6171
```

Records 3000 to 3012 of the retire log, `Stall`:

```
pc=80000068 inst=fffe8e93 next=8000006c rd=29 val=00000276 mem=- csr=- trap=- halt=0 mip=-
pc=8000006c inst=00000013 next=80000070 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
pc=80000070 inst=00000013 next=80000074 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
pc=80000074 inst=fe0e96e3 next=80000060 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
idle 2
pc=80000060 inst=006305b3 next=80000064 rd=11 val=80001cc0 mem=- csr=- trap=- halt=0 mip=-
idle 2
pc=80000064 inst=0005a403 next=80000068 rd=8 val=00000009 mem=r:80001cc0:4:00000009 csr=- trap=- halt=0 mip=-
pc=80000068 inst=fffe8e93 next=8000006c rd=29 val=00000275 mem=- csr=- trap=- halt=0 mip=-
pc=8000006c inst=00000013 next=80000070 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
pc=80000070 inst=00000013 next=80000074 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
pc=80000074 inst=fe0e96e3 next=80000060 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
idle 2
```

`Forward`:

```
pc=8000006c inst=00000013 next=80000070 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
pc=80000070 inst=00000013 next=80000074 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
pc=80000074 inst=fe0e96e3 next=80000060 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
idle 2
pc=80000060 inst=006305b3 next=80000064 rd=11 val=80001cc0 mem=- csr=- trap=- halt=0 mip=-
pc=80000064 inst=0005a403 next=80000068 rd=8 val=00000009 mem=r:80001cc0:4:00000009 csr=- trap=- halt=0 mip=-
pc=80000068 inst=fffe8e93 next=8000006c rd=29 val=0000023f mem=- csr=- trap=- halt=0 mip=-
pc=8000006c inst=00000013 next=80000070 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
pc=80000070 inst=00000013 next=80000074 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
pc=80000074 inst=fe0e96e3 next=80000060 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
idle 2
pc=80000060 inst=006305b3 next=80000064 rd=11 val=80001cc0 mem=- csr=- trap=- halt=0 mip=-
pc=80000064 inst=0005a403 next=80000068 rd=8 val=00000009 mem=r:80001cc0:4:00000009 csr=- trap=- halt=0 mip=-
```

`EarlyBranch`:

```
pc=80000068 inst=fffe8e93 next=8000006c rd=29 val=00000240 mem=- csr=- trap=- halt=0 mip=-
pc=8000006c inst=00000013 next=80000070 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
pc=80000070 inst=00000013 next=80000074 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
pc=80000074 inst=fe0e96e3 next=80000060 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
idle 1
pc=80000060 inst=006305b3 next=80000064 rd=11 val=80001cc0 mem=- csr=- trap=- halt=0 mip=-
pc=80000064 inst=0005a403 next=80000068 rd=8 val=00000009 mem=r:80001cc0:4:00000009 csr=- trap=- halt=0 mip=-
pc=80000068 inst=fffe8e93 next=8000006c rd=29 val=0000023f mem=- csr=- trap=- halt=0 mip=-
pc=8000006c inst=00000013 next=80000070 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
pc=80000070 inst=00000013 next=80000074 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
pc=80000074 inst=fe0e96e3 next=80000060 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
idle 1
pc=80000060 inst=006305b3 next=80000064 rd=11 val=80001cc0 mem=- csr=- trap=- halt=0 mip=-
```

## Comparison with the prediction

- **My sequence:** ALU-load (address): `add a1, t1, t1; lw s0, 0(a1)`
- **My program:** `t4hazard` (`t4hazard user T4` in `MANIFEST`); its loop ([`software/programs/t4hazard/main.S`](https://github.com/Eason0111/ca2026-mycpu/blob/5fbca0fc0c087377cdd3582ffe819697a2afbb35/software/programs/t4hazard/main.S)):

[`software/programs/t4hazard/main.S#L15-L21`](https://github.com/Eason0111/ca2026-mycpu/blob/5fbca0fc0c087377cdd3582ffe819697a2afbb35/software/programs/t4hazard/main.S#L15-L21)

```asm
loop:
    add     a1, t1, t1          # ALU producer
    lw      s0, 0(a1)           # load address consumer
    addi    t4, t4, -1
    nop                         # 2 nops separate addi -> bnez (no extra RAW hazard)
    nop
    bnez    t4, loop
```

- **Prediction:** [`notes/t4-q2.md`](https://github.com/Eason0111/ca2026-mycpu/blob/1b2aabd808185c85eb4659b4c85e0cc6850b98c3/notes/t4-q2.md) (commit [`1b2aabd`](https://github.com/Eason0111/ca2026-mycpu/commit/1b2aabd808185c85eb4659b4c85e0cc6850b98c3), 2026-12-06 16:07)
- **Measurement:** [`notes/t4-q2-measured.md`](https://github.com/Eason0111/ca2026-mycpu/blob/5fbca0fc0c087377cdd3582ffe819697a2afbb35/notes/t4-q2-measured.md) (commit [`5fbca0f`](https://github.com/Eason0111/ca2026-mycpu/commit/5fbca0fc0c087377cdd3582ffe819697a2afbb35), 2026-12-08 19:38)
- **Commands:**

```
make -C ../software t4hazard ARCH=rv32im_zicsr
for v in Stall Forward EarlyBranch; do make sim VARIANT=$v ELF=../build/sw/mycpu/rv32im_zicsr/t4hazard.elf SIM_ARGS="+retire-log=$HOME/hw3-logs/t4-q2-$v.retire"; done
sed -n '3000,3012p' ~/hw3-logs/t4-q2-<variant>.retire
```

| Variant | Stall cycles per iteration, predicted | measured (`idle` before the `lw`) | Flush cycles per iteration, predicted | measured (`idle` after the `bnez`) | Whole run `cycles` | `instret` |
|---|---:|---:|---:|---:|---:|---:|
| `Stall` | 2 | 2 | 2 | 2 | 10368 | 6171 |
| `Forward` | 0 | 0 | 2 | 2 | 8297 | 6171 |
| `EarlyBranch` | 0 | 0 | 1 | 1 | 7262 | 6171 |

- **Which rows of the hazard tables give these numbers:** In the README's producer/consumer tables, `add a1, t1, t1` is an **ALU** producer (row 1 of the producer table: value ready at the end of EX, written back in WB) and `lw s0, 0(a1)` is a **load/store address** consumer (row 1 of the consumer table: operand needed in EX). At distance 1, `Stall` (no EX/MEM forwarding) waits 2 cycles until `add` reaches WB, while `Forward` and `EarlyBranch` forward EX-to-EX with 0 stalls. For `bnez`, EX resolution (`Stall`, `Forward`) costs 2 flush bubbles and ID resolution (`EarlyBranch`) costs 1.
- **The whole run** (`cycles − instret` = 4197, 2126 and 1091 for 1000 iterations): Inside the 1,000-iteration loop (`999` taken branches, `1` untaken), stalls plus flushes account for `1000 × 2 + 999 × 2 = 3998` (`Stall`), `999 × 2 = 1998` (`Forward`), and `999 × 1 = 999` (`EarlyBranch`) cycles. Notice the differences between whole runs (`10368 − 8297 = 2071`, `8297 − 7262 = 1035`) are `2000 + 71` and `999 + 36`: the remaining `199`, `128`, and `92` non-retiring cycles outside the loop come from `_start` (`.bss` zeroing), `main`'s setup/return, and `puts("t4hazard: done")`.
- **Each difference from my prediction explained:** None—the per-iteration stall counts (`2, 0, 0`) and flush counts (`2, 2, 1`) matched my prediction on all three variants.
- **The waveform of the stall:**

![t4-q2](https://hackmd.io/_uploads/SJkvhuSxXl.png)

Around timestamp `5784` on `Stall`, `io_obs_pipe_decode_pc` holds `0x80000064` (`lw s0, 0(a1)`) for two stall cycles with `cpu.hazard.io_stall = 1` and `io_obs_pipe_decode_stall = 1` while `0x80000060` (`add a1, t1, t1`) steps through `execute_pc` and `memory_pc`. During those two cycles `io_obs_pipe_execute_valid` drops to `0` (two bubbles injected into EX); once `0x80000060` reaches `writeback_pc`, `io_stall` clears and `0x80000064` advances to `execute_pc`.
