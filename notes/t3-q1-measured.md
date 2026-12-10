# T3 Q1, measured: where does the timer land?

- My program: `t3timer` (`irqtrap` with `PERIOD = 997` and a `divu` in the loop of `checksum`), [`software/programs/t3timer/main.c`](https://github.com/Eason0111/ca2026-mycpu/blob/66d63064df5f82d378c4a1b93437c16e49f00fcc/software/programs/t3timer/main.c)
- Prediction: [`notes/t3-q1.md`](https://github.com/Eason0111/ca2026-mycpu/blob/84d8751c432b8c700f21bfe897a65f31fc385989/notes/t3-q1.md) (commit [`84d8751`](https://github.com/Eason0111/ca2026-mycpu/commit/84d8751c432b8c700f21bfe897a65f31fc385989), 2026-12-06 16:49)

## Commands

```
cd ~/ca2026-mycpu/3-csr-trap
make sim ELF=../build/sw/mycpu/rv32im_zicsr/t3timer.elf SIM_ARGS="+retire-log=$HOME/hw3-logs/t3-q1.retire" 2>&1 | grep -E "Vsim|checksum|ticks|wfi|mie|^perf|cycles=" | tee ~/hw3-logs/t3-q1-measure.log
awk '/^idle/{c+=$2} /^pc=/{c++} {printf "%d\t%s\n", c, $0}' ~/hw3-logs/t3-q1.retire > ~/hw3-logs/t3-q1.cyc
grep -n -B3 -A1 "trap=[0-9a-f]" ~/hw3-logs/t3-q1.cyc | head -60
```

## Results

The output and the records around each trap (the first column is the cycle of the record):

```
/home/eason/ca2026-mycpu/build/t3/Vsim +elf=../build/sw/mycpu/rv32im_zicsr/t3timer.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=84d8751c432b nonce=0d35c1c29648' +retire-log=/home/eason/hw3-logs/t3-q1.retire
checksum: 4a728c41
ticks: 6
wfi: 2 more ticks, woken at least twice
mie: 00000000, mip.MTIP: 1, bad causes: 0
perf: 6 of 8 ticks landed in the checksum
cycles=142651 instret=37550
```

## Comparison with the prediction

- **My program:** `t3timer`, a copy of `irqtrap` with `PERIOD = 997` and a `divu` in the loop of `checksum` ([`software/programs/t3timer/main.c`](https://github.com/Eason0111/ca2026-mycpu/blob/5fbca0fc0c087377cdd3582ffe819697a2afbb35/software/programs/t3timer/main.c)):

[`software/programs/t3timer/main.c#L95-L102`](https://github.com/Eason0111/ca2026-mycpu/blob/5fbca0fc0c087377cdd3582ffe819697a2afbb35/software/programs/t3timer/main.c#L95-L102)

```c
    uint32_t x = 12345, sum = 0;

    for (int i = 0; i < n; i++) {
        x = x * 1103515245u + 12345u;
        sum = (sum << 5 | sum >> 27) ^ (x >> 9) ^ (x / (uint32_t) (i + 1));
    }
    return sum;
}
```

- **Prediction:** [`notes/t3-q1.md`](https://github.com/Eason0111/ca2026-mycpu/blob/84d8751c432b8c700f21bfe897a65f31fc385989/notes/t3-q1.md) (commit [`84d8751`](https://github.com/Eason0111/ca2026-mycpu/commit/84d8751c432b8c700f21bfe897a65f31fc385989), 2026-12-06 16:49)
- **Measurement:** [`notes/t3-q1-measured.md`](https://github.com/Eason0111/ca2026-mycpu/blob/5fbca0fc0c087377cdd3582ffe819697a2afbb35/notes/t3-q1-measured.md) (commit [`5fbca0f`](https://github.com/Eason0111/ca2026-mycpu/commit/5fbca0fc0c087377cdd3582ffe819697a2afbb35), 2026-12-08 19:38)
- **Commands:**

```
make -C ../software t3timer ARCH=rv32im_zicsr
make sim ELF=../build/sw/mycpu/rv32im_zicsr/t3timer.elf SIM_ARGS="+retire-log=$HOME/hw3-logs/t3-q1.retire"
awk '/^idle/{c+=$2} /^pc=/{c++} {printf "%d\t%s\n", c, $0}' ~/hw3-logs/t3-q1.retire > ~/hw3-logs/t3-q1.cyc
grep -n -B3 -A1 "trap=[0-9a-f]" ~/hw3-logs/t3-q1.cyc
```

The run:

```
/home/eason/ca2026-mycpu/build/t3/Vsim +elf=../build/sw/mycpu/rv32im_zicsr/t3timer.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=84d8751c432b nonce=0d35c1c29648' +retire-log=/home/eason/hw3-logs/t3-q1.retire
checksum: 4a728c41
ticks: 6
wfi: 2 more ticks, woken at least twice
mie: 00000000, mip.MTIP: 1, bad causes: 0
perf: 6 of 8 ticks landed in the checksum
cycles=142651 instret=37550
```

| Interrupt | `mtime` reached `mtimecmp` (cycle) | Record of the interrupt (cycle) | `idle` before it | The instruction it preceded |
|---|---:|---:|---:|---|
| 1st | 1052 | 1052 | 20 | `divu` at `0x80000244` |
| 2nd | 2088 | 2088 | 22 | `divu` at `0x80000244` |
| 3rd | 3124 | 3124 | 22 | `divu` at `0x80000244` |

All six interrupts during `checksum` land on the same `divu` (records at 1052, 2088, 3124, 4160, 5196, 6232: 1036 cycles apart). Because `Clint` drives `mtip := mtime >= mtimecmp` combinationally from the `mtime` register (`TICK_DIVISOR = 1`) and `MIE`/`MTIE` are already high during `checksum`, `take_interrupt` fires in the exact cycle `mtime` reaches `mtimecmp` (`55 + 997 = 1052` after `mtime()` was read at cycle 55; then `timer_trap` reads `mtime()` 39 cycles after each trap entry and adds `997`, spacing every next interrupt by `39 + 997 = 1036` cycles).

| | Predicted | Measured |
|---|---:|---:|
| cycles of the interrupted division that were lost | ~4–5 hits × ~17 avg ≈ ~75 (1–34 each) | 6 hits: 20 + 5 × 22 = 130 |
| cycles the division took after the `mret` | 34 stall cycles (+ 1 retire) | 34 `idle` cycles (+ 1 retire) |

`cycles - instret` of the whole run: 142651 − 37550 = **105101**. Counting `idle` and `trap=` records across `t3-q1.retire` (`{34: 3030, 20: 1, 22: 5, 981: 1, 962: 1}` and 8 traps):

| Event | Count | Cycles each | Cycles |
|---|---:|---:|---:|
| divisions that ran to the end | 3030 | 34 | 103020 |
| interrupted divisions (cycles lost) | 6 | 20 (×1), 22 (×5) | 130 |
| WFI waits | 2 | 981, 962 | 1943 |
| traps (the cycles each trap and `mret` cost) | 8 | 1 (`mret` retires, so 0) | 8 |
| other | 0 | 0 | 0 |
| **total** | | | **105101** |

- **Each difference from my prediction explained:** My total `cycles - instret` prediction (`~105,050`, range `105,000–105,150`) was off by only **54 cycles** from `105,101`. The 3,030 completed divisions are the 3,000 `checksum` divisions (`102,000`) plus 30 `printf` divisions (`1,020`, vs my `~1,070` estimate), WFI waited `1,943` cycles (vs `~1,900`), and traps cost `8` cycles (exact). The interesting difference is that **all 6** phase-1 interrupts hit `divu` (losing `130` cycles vs `~75`): once the 1st interrupt killed `divu` and `mret` restarted it from cycle 0, `timer_trap` had set the next interrupt `997` cycles after reading `mtime()` (plus ~25 handler-tail cycles after that read ≈ `1012 = 22 × 45 + 22` cycles of `checksum` work), phase-locking the 2nd through 6th interrupts onto cycle 22 of `divu` every 22 iterations.
