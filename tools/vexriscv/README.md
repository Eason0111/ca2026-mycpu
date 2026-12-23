<!-- SPDX-License-Identifier: MIT -->
# VexRiscv baseline (term project)

The VexRiscv core that MyCPU's branch predictors are compared with: its configuration, its RTL,
its Verilator harness and its benchmark rows. What is compared and why is in
[docs/vexriscv-config.md](../../docs/vexriscv-config.md).

| File | What |
|------|------|
| `GenMyCpuBaseline.scala` | the generator, copied into a VexRiscv clone at the pinned commit and run with sbt |
| `sim_main.cpp` | the Verilator harness: RAM at `0x80000000`, SimCtrl at `0x10001000`, `+i-wait`/`+d-wait`, `+trace=<file.vcd>`, the misprediction counter |
| `vexriscv.vlt` | the lint waiver of the generated RTL (a third-party core), and the three signals the misprediction counter reads |
| `results.py` | `results/vexriscv/<MODE>.csv` from the rows and the console logs of `bench-all` (term project, Section 1.4) |
| `evidence.S` | a short program for the waveform evidence (`make wave`; `scripts/vexriscv-wave.py` reads the trace) |
| `Makefile` | `fetch`, `rtl`, `model`, `software`, `sim`, `bench`, `bench-all`, `results`, `mispredicts`, `wave` |

```shell
make -C tools/vexriscv fetch                  # VexRiscv baf7dc82 -> externals/VexRiscv
make -C tools/vexriscv rtl MODE=STATIC        # build/vexriscv/VexRiscv_STATIC.v
make -C tools/vexriscv sim MODE=STATIC ELF=build/sw/vexriscv/rv32im_zicsr/dhrystone.elf
make -C tools/vexriscv bench-all              # build/bench/vexriscv.csv, the three modes
make -C tools/vexriscv results                # results/vexriscv/<MODE>.csv, results/console/VexRiscv (I_WAIT=0 D_WAIT=0)
make -C tools/vexriscv mispredicts            # the mispredictions between the markers, each mode
make -C tools/vexriscv bench MODE=STATIC I_WAIT=2 D_WAIT=2   # the optional run with wait states
make -C tools/vexriscv wave MODE=STATIC       # build/vexriscv/wave/static.{vcd,md,png}
```

The programs are those of `make -C software PLATFORM=vexriscv ARCH=rv32im_zicsr`: the same
objects as the mycpu build, with `runtime/platform_vexriscv.c` in the platform slot.
`make -C software check-identical` checks that the two builds differ only there
(`check-identical-vexriscv` is that part alone), and `scripts/term-objdump.py` writes and compares
their `.text` below the slot, the startup code included (`results/objdump/`).

The rows have the columns of `scripts/bench-run.sh` without the hpm columns (`BENCH_HPM=0`):
VexRiscv has no hpm events. `run_instret` is the count that the platform back end writes to
SimCtrl before it exits. `results/vexriscv/<MODE>.csv` has the columns `task` to `exit` of them, and
two of the measured region, from the harness's `mispredict region=1` line in the console log of the
same run: `hpm_instret` (instructions retired) and `mispredictions`, the two numbers of its MPKI.
