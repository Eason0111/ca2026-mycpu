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
