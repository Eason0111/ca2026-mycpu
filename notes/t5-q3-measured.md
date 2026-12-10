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

## Comparison with the prediction

- **My device register:** `PUTC` (SimCtrl)
- **My program:** `t5store`: 64 stores to `PUTC`, then 64 stores to a word in RAM ([`software/programs/t5store/main.c`](https://github.com/Eason0111/ca2026-mycpu/blob/5fbca0fc0c087377cdd3582ffe819697a2afbb35/software/programs/t5store/main.c)):

[`software/programs/t5store/main.c#L25-L29`](https://github.com/Eason0111/ca2026-mycpu/blob/5fbca0fc0c087377cdd3582ffe819697a2afbb35/software/programs/t5store/main.c#L25-L29)

```c
    uint32_t i0 = CSRR(minstret);
    for (int k = 0; k < N; k++) {
        mmio_write32(SIMCTRL_BASE + SIMCTRL_PUTC, '.');
    }
    uint32_t c1 = CSRR(mcycle);
```

[`software/programs/t5store/main.c#L33-L37`](https://github.com/Eason0111/ca2026-mycpu/blob/5fbca0fc0c087377cdd3582ffe819697a2afbb35/software/programs/t5store/main.c#L33-L37)

```c
    uint32_t i2 = CSRR(minstret);
    for (int k = 0; k < N; k++) {
        ram_sink = (uint32_t) k;
    }
    uint32_t c3 = CSRR(mcycle);
```

- **Prediction:** [`notes/t5-q3.md`](https://github.com/Eason0111/ca2026-mycpu/blob/e64832d0815802d6f35f861d4cf16da584cff0a8/notes/t5-q3.md) (commit [`e64832d`](https://github.com/Eason0111/ca2026-mycpu/commit/e64832d0815802d6f35f861d4cf16da584cff0a8), 2026-12-06 15:52)
- **Measurement:** [`notes/t5-q3-measured.md`](https://github.com/Eason0111/ca2026-mycpu/blob/5fbca0fc0c087377cdd3582ffe819697a2afbb35/notes/t5-q3-measured.md) (commit [`5fbca0f`](https://github.com/Eason0111/ca2026-mycpu/commit/5fbca0fc0c087377cdd3582ffe819697a2afbb35), 2026-12-08 19:38)
- **Commands:**

```
make -C ../software t5store ARCH=rv32im_zicsr
make sim ELF=../build/sw/mycpu/rv32im_zicsr/t5store.elf SIM_ARGS="+retire-log=$HOME/hw3-logs/t5-q3.retire"
```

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

| | Cycles per store, predicted | Cycles per store, measured |
|---|---:|---:|
| store to `PUTC` | 3 cycles in MEM (2 D-side waits; 8 cycles/iter) | 3 cycles in MEM (2 D-side waits; 8 cycles/iter) |
| store to RAM | 2 cycles in MEM (1 D-side wait; 7 cycles/iter) | 2 cycles in MEM (1 D-side wait; 7 cycles/iter) |

- **The difference, from the `MemPortSlave` and the crossbar:** Fetch uses its own dedicated RAM port, while data stores go from `d_master` (`Axi4LiteMaster`, 1 transaction outstanding) through `Axi4LiteXbar`, which decodes `0x80001db8` combinationally to `Axi4LiteRam` and `0x10001004` to SimCtrl's `MemPortSlave`. `Axi4LiteRam` is a native AXI4-Lite slave that writes on the `AW`+`W` transfer cycle and drives `BVALID` **1** cycle later (2 cycles total in MEM). `MemPortSlave` bridges AXI4-Lite to a `MemPort` device: it accepts `AW`+`W` into buffers, pulses the `MemPort` request to SimCtrl on the next cycle, and registers the response onto `BVALID` on the cycle after that—**2** cycles from `AW`+`W` to `BVALID` (3 cycles total in MEM), making every `PUTC` store 1 cycle slower than a RAM store.
- **Each difference from my prediction explained:** My per-store (`3` vs `2` cycles in MEM, `+1` cycle/store) and per-iteration (`8` vs `7` cycles/iter, verified in `t5-q3.fst` where `PUTC` stores fire at `t = 4129, 4145, 4161...`, i.e., every `16 / 2 = 8` cycles) predictions were exact. The measured window totals (`521` vs `455`, difference `66` cycles) exceed `64 × 8 − 3 = 509` and `64 × 7 − 3 = 445` only by the non-loop setup/counter instructions inside the `mcycle` window (`198 − 192 = 6` extra instructions adding `12` cycles in Loop A, and `196 − 192 = 4` extra instructions adding `10` cycles in Loop B: `66 = 64 × 1 + 2`).
- **Which `VALID` and `READY` are high in each cycle of one device store**
![t5-q3](https://hackmd.io/_uploads/rkku6drgQe.png)

| Cycle (`FST t`) | `AWVALID` | `AWREADY` | `WVALID` | `WREADY` | `BVALID` | What happens |
|---:|:-:|:-:|:-:|:-:|:-:|---|
| `2064` (`4129`) | `1` | `1` | `1` | `1` | `0` | `d_master` sends `AW` (`0x10001004`) and `W` (`'.'`); `MemPortSlave` accepts both |
| `2065` (`4131`) | `0` | `0` | `0` | `0` | `0` | `MemPortSlave` issues the `MemPort` write to SimCtrl `PUTC` and latches completion |
| `2066` (`4133`) | `0` | `0` | `0` | `0` | `1` | `B` transfers (`BREADY = 1`), `d_master` answers the core, and `sw` leaves MEM |
