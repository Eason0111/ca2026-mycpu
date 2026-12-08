# T1 Q2, measured: a smaller RAM

- Parameter: `RAM_BYTES=524288`
- Prediction: [`notes/t1-q2.md`](https://github.com/Eason0111/ca2026-mycpu/blob/35d19c1968afa97fc3ac4a0280955553ef682090/notes/t1-q2.md) (commit [`35d19c1`](https://github.com/Eason0111/ca2026-mycpu/commit/35d19c1968afa97fc3ac4a0280955553ef682090), 2026-12-05 15:03)

## Commands

The shell history no longer has the `make` commands; the simulator's command line of each run, as its log printed it:

```
/home/eason/ca2026-mycpu/build/t1/Vsim +elf=../build/sw/mycpu/rv32i/quicksort.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=84d8751c432b nonce=ef3ff55c315e pred=T1.Q2@35d19c1968' +retire-log=/home/eason/hw3-logs/t1-q2.retire
/home/eason/ca2026-mycpu/build/t1/Vsim +elf=../build/ram512k/sw/mycpu/rv32i/quicksort.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=84d8751c432b+ nonce=62a7f576d9cb pred=T1.Q2@35d19c1968'
```

## Results

The run:

```
  PREDICT T1.Q2: notes/t1-q2.md at 35d19c1968, pushed
/home/eason/ca2026-mycpu/build/t1/Vsim +elf=../build/sw/mycpu/rv32i/quicksort.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=84d8751c432b nonce=ef3ff55c315e pred=T1.Q2@35d19c1968' +retire-log=/home/eason/hw3-logs/t1-q2.retire
sim: halted: cause=5 (bad-address) pc=0x80000194 cycles=820 instret=819
make: *** [../sim/task.mk:184: sim] Error 69
```

The last records of its retire log:

```
pc=80000190 inst=fe010113 next=80000194 rd=2 val=803fffe0 mem=- csr=- trap=- halt=0 mip=-
pc=80000194 inst=00912a23 next=80000194 rd=0 val=00000000 mem=- csr=- trap=- halt=5 mip=-
idle 1
end cycles=820 instret=819 halt=5
```

The change to `software/runtime/link.ld` that makes the program run on this RAM:

```diff
diff --git a/software/runtime/link.ld b/software/runtime/link.ld
index dd605d9..cda1639 100644
--- a/software/runtime/link.ld
+++ b/software/runtime/link.ld
@@ -1,6 +1,6 @@
 /* SPDX-License-Identifier: MIT */
 /* One linker script for every task (mycpu.common.MemMap): RAM at 0x80000000,
- * 4 MiB. Layout: .text (with _start first and the platform slot last),
+ * 512 KiB. Layout: .text (with _start first and the platform slot last),
  * .rodata, .data, .sdata, .bss, heap from _end upward, stack downward from
  * __stack_top (64 KiB reserved).
  */
@@ -10,7 +10,7 @@ ENTRY(_start)

 MEMORY
 {
-    RAM (rwx) : ORIGIN = 0x80000000, LENGTH = 4M
+    RAM (rwx) : ORIGIN = 0x80000000, LENGTH = 512K
 }

 /* The platform back end (platform_*.o, built with -ffunction-sections) goes
@@ -90,4 +90,4 @@ SECTIONS
         *(.note .note.*)
         *(.eh_frame .eh_frame.*)
     }
-}
+}
\ No newline at end of file
```

The run with that change:

```
  PREDICT T1.Q2: notes/t1-q2.md at 35d19c1968, pushed
  TOPGEN   singleCycle/runMain mycpu.singlecycle.Emit /home/eason/ca2026-mycpu/build/t1/gen uartDivider=16 ramBytes=524288
  PREDICT T1.Q2: notes/t1-q2.md at 35d19c1968, pushed
  VERILATE /home/eason/ca2026-mycpu/build/t1/Vsim
  CXXWARN  main.cpp elf.cpp obs.cpp uart.cpp vga.cpp phone.cpp
  PREDICT T1.Q2: notes/t1-q2.md at 35d19c1968, pushed
/home/eason/ca2026-mycpu/build/t1/Vsim +elf=../build/ram512k/sw/mycpu/rv32i/quicksort.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=84d8751c432b+ nonce=62a7f576d9cb pred=T1.Q2@35d19c1968'
n=200 min=-8376441 max=8366059
sorted=1 checksum=0xbbb77bac
cycles=31237 instret=31237
```
