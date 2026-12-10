# T4 Q3, measured: serialization

- My counter: `minstret`
- My program: `t4csrr`, [`software/programs/t4csrr/main.c`](https://github.com/Eason0111/ca2026-mycpu/blob/66d63064df5f82d378c4a1b93437c16e49f00fcc/software/programs/t4csrr/main.c)
- Prediction: [`notes/t4-q3.md`](https://github.com/Eason0111/ca2026-mycpu/blob/ef42d20af733e40e417e881fc36a09872829def4/notes/t4-q3.md) (commit [`ef42d20`](https://github.com/Eason0111/ca2026-mycpu/commit/ef42d20af733e40e417e881fc36a09872829def4), 2026-12-06 15:39)

## Commands

```
make -C ~/ca2026-mycpu/software t4csrr ARCH=rv32im_zicsr   # 產生 .elf 和 .dis
```

## Results

```
== Stall
  VERILATE /home/eason/ca2026-mycpu/build/t4-stall/Vsim
/home/eason/ca2026-mycpu/build/t4-stall/Vsim +elf=../build/sw/mycpu/rv32im_zicsr/t4csrr.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=ef42d20af733 nonce=0e1bbf09de61'
perf: cycles 9010
perf: instret 4004
perf: sum 2027000
t4csrr: done
cycles=13345 instret=5836
== Forward
  VERILATE /home/eason/ca2026-mycpu/build/t4-forward/Vsim
/home/eason/ca2026-mycpu/build/t4-forward/Vsim +elf=../build/sw/mycpu/rv32im_zicsr/t4csrr.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=ef42d20af733 nonce=b7e087805c78'
perf: cycles 8010
perf: instret 4004
perf: sum 2027000
t4csrr: done
cycles=11789 instret=5836
== EarlyBranch
  VERILATE /home/eason/ca2026-mycpu/build/t4-earlybranch/Vsim
/home/eason/ca2026-mycpu/build/t4-earlybranch/Vsim +elf=../build/sw/mycpu/rv32im_zicsr/t4csrr.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=ef42d20af733 nonce=86d801bb401c'
perf: cycles 8010
perf: instret 4004
perf: sum 2027000
t4csrr: done
cycles=11535 instret=5836
```

## Comparison with the prediction

- **My counter:** `minstret`
- **My program:** `t4csrr`, 1000 iterations of a loop that reads `minstret` with `csrr` ([`software/programs/t4csrr/main.c`](https://github.com/Eason0111/ca2026-mycpu/blob/5fbca0fc0c087377cdd3582ffe819697a2afbb35/software/programs/t4csrr/main.c)):

[`software/programs/t4csrr/main.c#L22-L28`](https://github.com/Eason0111/ca2026-mycpu/blob/5fbca0fc0c087377cdd3582ffe819697a2afbb35/software/programs/t4csrr/main.c#L22-L28)

```c
{
    uint32_t sum = 0;
    uint32_t c0 = CSRR(mcycle);
    uint32_t i0 = CSRR(minstret);

    for (int k = 0; k < N; k++) {
        sum += CSRR(minstret);
```

- **Prediction:** [`notes/t4-q3.md`](https://github.com/Eason0111/ca2026-mycpu/blob/ef42d20af733e40e417e881fc36a09872829def4/notes/t4-q3.md) (commit [`ef42d20`](https://github.com/Eason0111/ca2026-mycpu/commit/ef42d20af733e40e417e881fc36a09872829def4), 2026-12-06 15:39)
- **Measurement:** [`notes/t4-q3-measured.md`](https://github.com/Eason0111/ca2026-mycpu/blob/5fbca0fc0c087377cdd3582ffe819697a2afbb35/notes/t4-q3-measured.md) (commit [`5fbca0f`](https://github.com/Eason0111/ca2026-mycpu/commit/5fbca0fc0c087377cdd3582ffe819697a2afbb35), 2026-12-08 19:38)
- **Commands:**

```
make -C ../software t4csrr ARCH=rv32im_zicsr
for v in Stall Forward EarlyBranch; do make sim VARIANT=$v ELF=../build/sw/mycpu/rv32im_zicsr/t4csrr.elf; done
```

```
== Stall
  VERILATE /home/eason/ca2026-mycpu/build/t4-stall/Vsim
/home/eason/ca2026-mycpu/build/t4-stall/Vsim +elf=../build/sw/mycpu/rv32im_zicsr/t4csrr.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=ef42d20af733 nonce=0e1bbf09de61'
perf: cycles 9010
perf: instret 4004
perf: sum 2027000
t4csrr: done
cycles=13345 instret=5836
== Forward
  VERILATE /home/eason/ca2026-mycpu/build/t4-forward/Vsim
/home/eason/ca2026-mycpu/build/t4-forward/Vsim +elf=../build/sw/mycpu/rv32im_zicsr/t4csrr.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=ef42d20af733 nonce=b7e087805c78'
perf: cycles 8010
perf: instret 4004
perf: sum 2027000
t4csrr: done
cycles=11789 instret=5836
== EarlyBranch
  VERILATE /home/eason/ca2026-mycpu/build/t4-earlybranch/Vsim
/home/eason/ca2026-mycpu/build/t4-earlybranch/Vsim +elf=../build/sw/mycpu/rv32im_zicsr/t4csrr.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=ef42d20af733 nonce=86d801bb401c'
perf: cycles 8010
perf: instret 4004
perf: sum 2027000
t4csrr: done
cycles=11535 instret=5836
```

| Variant | CPI of the loop, predicted | CPI of the loop, measured | "other" cycles per `csrr`, measured |
|---|---:|---:|---:|
| `Stall` | 2.25 | 2.250 (`9010 / 4004`) | 2 |
| `Forward` | 2.00 | 2.000 (`8010 / 4004`) | 2 |
| `EarlyBranch` | 2.00 | 2.000 (`8010 / 4004`) | 3 |

- **The "other" cycles that each `csrr` costs, and why:** Every CSR instruction serializes in ID (`serial_wait` while EX or MEM is occupied, then `behind_serial` holding younger instructions in ID while `csrr` passes through EX and MEM). Those bubbles are not memory waits, divider waits, data hazards, or flushes, so the classifier charges them to `hpm8` ("other"). On `Stall` and `Forward`, the 2 flush bubbles after the EX-resolved `bnez` have already emptied EX and MEM when `csrr` reaches ID, so `csrr` only blocks younger instructions for **2** cycles (`EX` and `MEM`). On `EarlyBranch`, the ID-resolved `bnez` only flushed 1 bubble and is still in MEM when `csrr` enters ID, so `csrr` waits **1** `serial_wait` cycle for MEM to drain plus **2** `behind_serial` cycles (`3` "other" cycles total, trading 1 saved flush bubble for 1 extra drain cycle).
- **What a younger instruction that reads the `csrr`'s result waits for, and why that is not a load-use stall:** Younger instructions (`addi` and `add s0, s0, a4`) are held in ID by `behind_serial` until `csrr` has left MEM and committed to WB (`id_bubble` explicitly prioritizes serialization over `hazard.io.stall`). By the time `addi` and `add` leave ID, `a4` is already written (or in WB), so there is no unresolved data/load-use hazard (`hpm4` is not charged for `csrr -> add`).
- **Each difference from my prediction explained:** None—the compiled loop (`csrr, addi, add, bnez`, 4 instructions × 1000 + 4 boundary counter instructions = `4004` instructions) ran in `9010`, `8010`, and `8010` cycles (`CPI = 2.250, 2.000, 2.000`), matching my predicted `9, 8, 8` cycles/iteration (`2.25, 2.00, 2.00`) on all three variants.
