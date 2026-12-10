# T3 Q3, measured: counters around your own code

- My program: `t3count`, [`software/programs/t3count/main.c`](https://github.com/Eason0111/ca2026-mycpu/blob/66d63064df5f82d378c4a1b93437c16e49f00fcc/software/programs/t3count/main.c)
- Prediction: [`notes/t3-q3.md`](https://github.com/Eason0111/ca2026-mycpu/blob/1d3b24c10ab88a5a26475c4ca20ae515377d2ade/notes/t3-q3.md) (commit [`1d3b24c`](https://github.com/Eason0111/ca2026-mycpu/commit/1d3b24c10ab88a5a26475c4ca20ae515377d2ade), 2026-12-06 16:24)

## Commands

The shell history no longer has the `make` commands; the simulator's command line of each run, as its log printed it:

```
/home/eason/ca2026-mycpu/build/t3/Vsim +elf=../build/sw/mycpu/rv32im_zicsr/t3count.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=1d3b24c10ab8 nonce=493b31036ad7'
/home/eason/ca2026-mycpu/build/t3/Vsim +elf=../build/sw/mycpu/rv32im_zicsr/t3count.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=1d3b24c10ab8+ nonce=d8321118f1c5'
```

## Results

```
  VERILATE /home/eason/ca2026-mycpu/build/t3/Vsim
/home/eason/ca2026-mycpu/build/t3/Vsim +elf=../build/sw/mycpu/rv32im_zicsr/t3count.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=1d3b24c10ab8 nonce=493b31036ad7'
t3count: 00005851
perf: mcycle 810
perf: minstret 130
perf: event 1 (divider busy) 680
perf: event 2 (taken branch or jump) 22
perf: event 3 (trap taken) 0
perf: event 4 (load-use stall) 0
perf: event 5 (flush bubble) 0
perf: event 6 (I-side wait) 0
perf: event 7 (D-side wait) 0
perf: event 8 (other) 0
partition: mcycle - minstret equals the sum of events 1, 4, 5, 6, 7, 8
traps in the loop: 0
taken branches counted: yes
cycles=13419 instret=11243
```

With the final `csrw mcountinhibit` moved one instruction later (an experiment; this change is not committed):

```diff
diff --git a/software/programs/t3count/main.c b/software/programs/t3count/main.c
index 0ad369c..14290e8 100644
--- a/software/programs/t3count/main.c
+++ b/software/programs/t3count/main.c
@@ -70,8 +70,13 @@ int main(void)

     uint32_t result = work();

-    CSRW(mcountinhibit, INHIBIT_ALL);
-    c[0] = CSRR(mcycle);
+    uint32_t cyc;
+    __asm__ volatile(ZICSR_ON
+                     "csrr %0, mcycle\n\tcsrw mcountinhibit, %1" ZICSR_OFF
+                     : "=&r"(cyc)
+                     : "r"(INHIBIT_ALL)
+                     : "memory");
+    c[0] = cyc;
     c[1] = CSRR(minstret);
     c[2] = CSRR(mhpmcounter3);
     c[3] = CSRR(mhpmcounter4);
```

```
/home/eason/ca2026-mycpu/build/t3/Vsim +elf=../build/sw/mycpu/rv32im_zicsr/t3count.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=1d3b24c10ab8+ nonce=d8321118f1c5'
t3count: 00005851
perf: mcycle 809
perf: minstret 131
perf: event 1 (divider busy) 680
perf: event 2 (taken branch or jump) 22
perf: event 3 (trap taken) 0
perf: event 4 (load-use stall) 0
perf: event 5 (flush bubble) 0
perf: event 6 (I-side wait) 0
perf: event 7 (D-side wait) 0
perf: event 8 (other) 0
partition: mcycle - minstret differs from the sum of events 1, 4, 5, 6, 7, 8
traps in the loop: 0
taken branches counted: yes
cycles=13526 instret=11350
make: *** [../sim/task.mk:184: sim] Error 1
```

## Comparison with the prediction

- **My program:** `t3count`, measured as `perf` does ([`software/programs/t3count/main.c`](https://github.com/Eason0111/ca2026-mycpu/blob/5fbca0fc0c087377cdd3582ffe819697a2afbb35/software/programs/t3count/main.c)). My function:

[`software/programs/t3count/main.c#L31-L45`](https://github.com/Eason0111/ca2026-mycpu/blob/5fbca0fc0c087377cdd3582ffe819697a2afbb35/software/programs/t3count/main.c#L31-L45)

```c
static __attribute__((noinline)) uint32_t work(void)
{
    uint32_t acc = 0;
    uint32_t x = base;

    for (uint32_t i = 1; i <= 20; i++) {
        uint32_t q = x / i;
        if (q & 1u)
            acc += q;
        else
            acc ^= q;
    }
    return acc;
}

```

- **Prediction:** [`notes/t3-q3.md`](https://github.com/Eason0111/ca2026-mycpu/blob/1d3b24c10ab88a5a26475c4ca20ae515377d2ade/notes/t3-q3.md) (commit [`1d3b24c`](https://github.com/Eason0111/ca2026-mycpu/commit/1d3b24c10ab88a5a26475c4ca20ae515377d2ade), 2026-12-06 16:24)
- **Measurement:** [`notes/t3-q3-measured.md`](https://github.com/Eason0111/ca2026-mycpu/blob/5fbca0fc0c087377cdd3582ffe819697a2afbb35/notes/t3-q3-measured.md) (commit [`5fbca0f`](https://github.com/Eason0111/ca2026-mycpu/commit/5fbca0fc0c087377cdd3582ffe819697a2afbb35), 2026-12-08 19:38)
- **Commands:**

```
make -C ../software t3count ARCH=rv32im_zicsr
make sim ELF=../build/sw/mycpu/rv32im_zicsr/t3count.elf
```

| Counter | Predicted | Measured | Final `csrw mcountinhibit` one instruction later |
|---|---:|---:|---:|
| `mcycle` | (not required; `minstret + 680`) | 810 | 809 |
| `minstret` | (not required) | 130 | 131 |
| event 1 (divider busy) | 680 (`20 × 34`) | 680 | 680 |
| event 2 (taken branch or jump) | 22 (from the `.dis`) | 22 | 22 |
| event 3 (trap taken) | 0 | 0 | 0 |
| event 4 (load-use stall) | 0 | 0 | 0 |
| event 5 (flush bubble) | 0 | 0 | 0 |
| event 6 (I-side wait) | 0 | 0 | 0 |
| event 7 (D-side wait) | 0 | 0 | 0 |
| event 8 (other) | 0 | 0 | 0 |

- **The partition identity** (`mcycle − minstret = e1 + e4 + e5 + e6 + e7 + e8`), with my numbers: `810 − 130 = 680`, and `680 + 0 + 0 + 0 + 0 + 0 = 680`, so the identity holds exactly.
- **Event 2 from the disassembly:** Between releasing and freezing `mcountinhibit`, control executes `jal work` (`1`), an unconditional `j 0x80000058` into the loop body (`1`), `bnez` on `q & 1` for the 7 odd quotients `i ∈ {3, 9, 11, 12, 13, 16, 18}` (`7`), `bne` at the bottom of the even path for the 12 non-final even iterations (`12`; on `i = 20`, `q = 500` is even and `bne` falls through), `beq` on the odd exit path (`0`, since `i = 20` is even), and `ret` (`1`): `1 + 1 + 7 + 12 + 0 + 1 = 22`.
- **Each difference from my prediction explained:** None—event 2 measured `22`, matching my count from `t3count.dis` exactly.
- **Moving the final `csrw mcountinhibit` one instruction later:** the change I ran (an experiment only; the committed program is unchanged):

```diff
diff --git a/software/programs/t3count/main.c b/software/programs/t3count/main.c
index 0ad369c..14290e8 100644
--- a/software/programs/t3count/main.c
+++ b/software/programs/t3count/main.c
@@ -70,8 +70,13 @@ int main(void)

     uint32_t result = work();

-    CSRW(mcountinhibit, INHIBIT_ALL);
-    c[0] = CSRR(mcycle);
+    uint32_t cyc;
+    __asm__ volatile(ZICSR_ON
+                     "csrr %0, mcycle\n\tcsrw mcountinhibit, %1" ZICSR_OFF
+                     : "=&r"(cyc)
+                     : "r"(INHIBIT_ALL)
+                     : "memory");
+    c[0] = cyc;
     c[1] = CSRR(minstret);
     c[2] = CSRR(mhpmcounter3);
     c[3] = CSRR(mhpmcounter4);
```

Placing `csrr %0, mcycle` immediately before `csrw mcountinhibit, %1` makes two counters diverge while all eight HPM events stay the same:
- `mcycle` reads `809` instead of `810` (`-1`), because `csrr mcycle` executes one cycle earlier—in the slot that `csrw mcountinhibit` previously occupied—and reads the `mcycle` register *before* its end-of-cycle increment on that cycle.
- `minstret` reads `131` instead of `130` (`+1`), because `csrr mcycle` retires while `mcountinhibit.IR` is still `0`, and `minstret` is only frozen one instruction later by `csrw mcountinhibit`.
- Events 1–8 all stay unchanged (`csrr mcycle` retires in 1 cycle with no stall, trap, or branch/jump). Because `c[0]` and `c[1]` no longer cover the exact same window of cycles, `809 − 131 = 678 ≠ 680` and the partition check fails.
