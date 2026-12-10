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

## Comparison with the prediction

- **My parameter:** `RAM_BYTES=524288` (512 KiB)
- **Prediction:** [`notes/t1-q2.md`](https://github.com/Eason0111/ca2026-mycpu/blob/35d19c1968afa97fc3ac4a0280955553ef682090/notes/t1-q2.md) (commit [`35d19c1`](https://github.com/Eason0111/ca2026-mycpu/commit/35d19c1968afa97fc3ac4a0280955553ef682090), 2026-12-05 15:03)
- **Measurement:** [`notes/t1-q2-measured.md`](https://github.com/Eason0111/ca2026-mycpu/blob/5fbca0fc0c087377cdd3582ffe819697a2afbb35/notes/t1-q2-measured.md) (commit [`5fbca0f`](https://github.com/Eason0111/ca2026-mycpu/commit/5fbca0fc0c087377cdd3582ffe819697a2afbb35), 2026-12-08 19:38)
- **Commands:**

```
make verilator RAM_BYTES=524288
make sim RAM_BYTES=524288 ELF=../build/sw/mycpu/rv32i/quicksort.elf SIM_ARGS="+retire-log=$HOME/hw3-logs/t1-q2.retire"
```

The run:

```
  PREDICT T1.Q2: notes/t1-q2.md at 35d19c1968, pushed
/home/eason/ca2026-mycpu/build/t1/Vsim +elf=../build/sw/mycpu/rv32i/quicksort.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=84d8751c432b nonce=ef3ff55c315e pred=T1.Q2@35d19c1968' +retire-log=/home/eason/hw3-logs/t1-q2.retire
sim: halted: cause=5 (bad-address) pc=0x80000194 cycles=820 instret=819
make: *** [../sim/task.mk:184: sim] Error 69
```

The last records of its `+retire-log`:

```
pc=80000190 inst=fe010113 next=80000194 rd=2 val=803fffe0 mem=- csr=- trap=- halt=0 mip=-
pc=80000194 inst=00912a23 next=80000194 rd=0 val=00000000 mem=- csr=- trap=- halt=5 mip=-
idle 1
end cycles=820 instret=819 halt=5
```

| | Predicted | Measured |
|---|---|---|
| runs, faults or hangs | faults, then halts | faults, then halts |
| the last record | `sw ra, N-4(sp)` | `sw s1, 20(sp)` (`inst=00912a23` at `pc=0x80000194`) |
| its address | `0x803ffffc` | `0x803ffff4` |
| exit code | `64 + c` (`71` if `mcause` numbering) | `69` (`64 + 5`, `HaltCause.BadAddress = 5`) |
| last line printed | halt message before `EXIT` | `sim: halted: cause=5 (bad-address) pc=0x80000194 cycles=820 instret=819` |

- **Each difference explained:** Two details differed from my prediction. First, `platform_init` is a leaf function that does not touch the stack, and in `main`'s prologue (`addi sp, sp, -32`, setting `sp = 0x803fffe0`) GCC emitted `sw s1, 20(sp)` before `sw ra, 28(sp)`, so the very first stack store hit `0x803fffe0 + 20 = 0x803ffff4` rather than `0x803ffffc`. Second, `riscv.HaltCause` numbers `BadAddress` as `5` (its enum index, not RISC-V `mcause` `7`), giving exit code `64 + 5 = 69`.
- **Where the address comes from (`software/runtime/link.ld`):** `link.ld` defines `RAM` with `ORIGIN = 0x80000000, LENGTH = 4M` and sets `__stack_top = ORIGIN(RAM) + LENGTH(RAM) = 0x80400000`. `crt0.S` loads `la sp, __stack_top`, so `main` allocates its 32-byte frame at the top of the 4 MiB region (`0x803fffe0..0x803fffff`), well above the 512 KiB hardware RAM (`0x80000000..0x8007ffff`).
- **The path through `DataBus` and `CPU` to this exit code:** `0x803ffff4` misses every address window in `DataBus`, so `.otherwise` drives `resp.valid = 1` and `resp.bits.error = 1`. `MemoryAccess` asserts `io.fault = 1`. In `CPU.haltCause` (Exercise 1.9), `stage_cause(3)` becomes `HaltCause.BadAddress` (`5`), making `halts = 1` and `commit = 0` (no state changes, `instret` stays `819` at `cycles = 820`) and setting `halted := true`. `sim/main.cpp` sees the core halted with cause `c = 5` before `SIMCTRL_EXIT` and returns `64 + 5 = 69`.
- **The smallest change outside the RTL, and the run that shows it works:**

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

Changing `LENGTH = 4M` to `LENGTH = 512K` in `software/runtime/link.ld` moves `__stack_top` down to `0x80080000`, keeping the stack inside the 512 KiB RAM while `.text`, `.rodata`, `.data`, and `.bss` already fit near `0x80000000` below `__heap_end`. Rebuilding `quicksort` into `../build/ram512k` runs to completion (`sorted=1`, exit 0, `cycles=31237 instret=31237`). Note that `head=84d8751c432b+` in the stamp carries a trailing `+` because I kept this `link.ld` edit uncommitted and reverted it after the test so later tasks retain the 4 MiB layout.
