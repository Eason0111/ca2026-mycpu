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
