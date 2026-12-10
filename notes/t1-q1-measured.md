# T1 Q1, measured: the UART as console

- Parameters: `UART_DIVIDER=8` (mine) and `UART_DIVIDER=1` (my second divider)
- Predictions: [`notes/t1-q1.md`](https://github.com/Eason0111/ca2026-mycpu/blob/35d19c1968afa97fc3ac4a0280955553ef682090/notes/t1-q1.md) (commit [`35d19c1`](https://github.com/Eason0111/ca2026-mycpu/commit/35d19c1968afa97fc3ac4a0280955553ef682090), 2026-12-05 15:03) and [`notes/t1-q1-second.md`](https://github.com/Eason0111/ca2026-mycpu/blob/66d63064df5f82d378c4a1b93437c16e49f00fcc/notes/t1-q1-second.md) (commit [`66d6306`](https://github.com/Eason0111/ca2026-mycpu/commit/66d63064df5f82d378c4a1b93437c16e49f00fcc), 2026-12-06 17:00)

## Commands

The shell history no longer has the `make` commands; the simulator's command line of each run, as its log printed it:

```
/home/eason/ca2026-mycpu/build/t1/Vsim +elf=../build/uart/sw/mycpu/rv32i/strings.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=84d8751c432b nonce=dd7e1e1c5588 pred=T1.Q1@35d19c1968'
/home/eason/ca2026-mycpu/build/t1/Vsim +elf=../build/uart/sw/mycpu/rv32i/strings.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=66d63064df5f nonce=a3e5ac75ac56 pred=T1.Q1@35d19c1968'
```

## Results

| `strings` | `UART_DIVIDER=8` | `UART_DIVIDER=1` |
|---|---:|---:|
| `cycles` | 41658 | 36408 |
| `instret` | 41658 | 36408 |

`UART_DIVIDER=8`:

```
  PREDICT T1.Q1: notes/t1-q1.md at 35d19c1968, pushed
/home/eason/ca2026-mycpu/build/t1/Vsim +elf=../build/uart/sw/mycpu/rv32i/strings.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=84d8751c432b nonce=dd7e1e1c5588 pred=T1.Q1@35d19c1968'
strings: .rodata is loaded
0: alpha (5 bytes)
1: bravo (5 bytes)
2: charlie (7 bytes)
3: delta (5 bytes)
4: echo (4 bytes)
snprintf: alpha-echo
checksum=0x8d1ff097
   42|42   |00042|beef|BEEF|z|%|-1234567890123|18446744073709551615
cycles=41658 instret=41658
```

`UART_DIVIDER=1`:

```
  PREDICT T1.Q1: notes/t1-q1.md at 35d19c1968, pushed
/home/eason/ca2026-mycpu/build/t1/Vsim +elf=../build/uart/sw/mycpu/rv32i/strings.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=66d63064df5f nonce=a3e5ac75ac56 pred=T1.Q1@35d19c1968'
strings: .rodata is loaded
0: alpha (5 bytes)
1: bravo (5 bytes)
2: charlie (7 bytes)
3: delta (5 bytes)
4: echo (4 bytes)
snprintf: alpha-echo
checksum=0x8d1ff097
   42|42   |00042|beef|BEEF|z|%|-1234567890123|18446744073709551615
cycles=36408 instret=36408
```

## Comparison with the prediction

- **My parameter:** `UART_DIVIDER=8`; my second divider: `UART_DIVIDER=1`
- **Prediction:** [`notes/t1-q1.md`](https://github.com/Eason0111/ca2026-mycpu/blob/35d19c1968afa97fc3ac4a0280955553ef682090/notes/t1-q1.md) (commit [`35d19c1`](https://github.com/Eason0111/ca2026-mycpu/commit/35d19c1968afa97fc3ac4a0280955553ef682090), 2026-12-05 15:03); second divider: [`notes/t1-q1-second.md`](https://github.com/Eason0111/ca2026-mycpu/blob/66d63064df5f82d378c4a1b93437c16e49f00fcc/notes/t1-q1-second.md) (commit [`66d6306`](https://github.com/Eason0111/ca2026-mycpu/commit/66d63064df5f82d378c4a1b93437c16e49f00fcc), 2026-12-06 17:00)
- **Measurement:** [`notes/t1-q1-measured.md`](https://github.com/Eason0111/ca2026-mycpu/blob/5fbca0fc0c087377cdd3582ffe819697a2afbb35/notes/t1-q1-measured.md) (commit [`5fbca0f`](https://github.com/Eason0111/ca2026-mycpu/commit/5fbca0fc0c087377cdd3582ffe819697a2afbb35), 2026-12-08 19:38)
- **Commands:**

```
make verilator UART_DIVIDER=8
make -C ../software strings CONSOLE_UART=1 BUILD=../build/uart
make sim UART_DIVIDER=8 ELF=../build/uart/sw/mycpu/rv32i/strings.elf
make verilator UART_DIVIDER=1
make sim UART_DIVIDER=1 ELF=../build/uart/sw/mycpu/rv32i/strings.elf
```

| `strings` | SimCtrl console | divider 8, predicted | divider 8, measured | divider 1, predicted | divider 1, measured |
|---|---:|---:|---:|---:|---:|
| `cycles` | 33624 | > SimCtrl (`cycles == instret`, ≥ first putc + 17840) | 41658 | ~36900 (36600–37200) | 36408 |
| `instret` | 33624 | equal to `cycles` | 41658 | ~36900 (equal to `cycles`) | 36408 |
| core waited for the UART? | no | no (`cycles == instret`; software polls) | no | no | no |

- **Each difference explained:** By the README's definition (`cycles == instret`), the core **never** waited (stalled) for the UART at either divider: `cycles` equals `instret` on both runs (`41658` at divider 8 and `36408` at divider 1), meaning every memory/MMIO access completed in a single cycle without holding `memory.io.done` low. (In `notes/t1-q1.md` I loosely wrote "Yes, the core waits... Waiting does not stall the pipeline... so `cycles == instret` still holds", referring to software polling; in hardware stall terms the answer is **no**.) The `41658 − 33624 = 8034` growth at divider 8 is entirely **8,034 extra retired instructions**, not stall cycles. At `UART_DIVIDER=1` (10 cycles/byte), the TX FIFO never fills and the run retires `36408` instructions (`492` below my `~36900` prediction because one non-waiting `uart_putc` adds `12` instructions per byte rather than `~14`: `33624 + 232 × 12 = 36408` exact), leaving `41658 − 36408 = 5250` extra polling-loop instructions retired while the FIFO was full at divider 8. Notice `41658` also exceeds my lower bound because slow 64-bit software divisions in `%lld`/`%llu` formatting let the UART drain completely mid-run instead of overlapping with all 232 bytes.
- **Where the extra instructions come from (`software/runtime/uart.c`):** On SimCtrl, `platform_putchar` just stores a byte to `SIMCTRL_PUTC`. With `CONSOLE_UART=1`, every one of the 232 bytes calls `uart_putc`, which calls `uart_status()` (`mmio_read32(UART_BASE + UART_STATUS)`, `overrun |= ...`, return) inside `while (!(uart_status() & UART_STATUS_TX_READY));` before writing `UART_TXDATA`. Because `uart_putc` only writes `TXDATA` after seeing `TX_READY = 1`, the `TXDATA` store never hits a full FIFO and never stalls the core; instead, one non-waiting call retires 12 extra instructions per byte (`2784` instructions total), and whenever the 8-entry FIFO + transmitter (9 bytes) is full at divider 8, spinning on `uart_status()` retires another `5250` instructions.
- **A program that writes `TXDATA` without reading `STATUS` first:** `instret` would drop back down near the SimCtrl build (~33.6k, since no `uart_status` polling instructions run), while at divider 8 `cycles` would stay high and `cycles > instret` would happen—here the core *would* genuinely wait (stall in hardware) for the UART whenever `Uart` holds `req.ready`/`resp.valid` low on a full TX FIFO. Whether every character is still printed once without loss is decided by **Exercise 1.7** (`DataBus` forwarding the UART's `req.ready` and `resp.valid` instead of completing immediately), **Exercise 1.6** (`MemoryAccess` holding `done` low until the UART answers and issuing the write cleanly), and **Exercise 1.1** (`InstructionFetch` keeping `PC` unchanged while `commit` is low).
