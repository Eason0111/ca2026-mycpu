# T5 Q3, measured: a device access

- My device register: `PUTC`
- My program: `t5store`, [`software/programs/t5store/main.c`](https://github.com/Eason0111/ca2026-mycpu/blob/66d63064df5f82d378c4a1b93437c16e49f00fcc/software/programs/t5store/main.c)
- Prediction: [`notes/t5-q3.md`](https://github.com/Eason0111/ca2026-mycpu/blob/e64832d0815802d6f35f861d4cf16da584cff0a8/notes/t5-q3.md) (commit [`e64832d`](https://github.com/Eason0111/ca2026-mycpu/commit/e64832d0815802d6f35f861d4cf16da584cff0a8), 2026-12-06 15:52)

## Commands

The shell history no longer has the `make` commands; the simulator's command line of each run, as its log printed it:

```
/home/eason/ca2026-mycpu/build/t5-forward/Vsim +elf=../build/sw/mycpu/rv32im_zicsr/t5store.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=e64832d08158 nonce=02345f0ddabe'
```

## Results

```
  VERILATE /home/eason/ca2026-mycpu/build/t5-forward/Vsim
/home/eason/ca2026-mycpu/build/t5-forward/Vsim +elf=../build/sw/mycpu/rv32im_zicsr/t5store.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=e64832d08158 nonce=02345f0ddabe'
t5store: done
perf: putc cycles 521
perf: putc instret 198
perf: ram cycles 455
perf: ram instret 196
cycles=7346 instret=2994
```
