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
