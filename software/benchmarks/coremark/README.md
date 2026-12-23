<!-- SPDX-License-Identifier: MIT -->
# CoreMark

[CoreMark](https://github.com/eembc/coremark) by EEMBC, for the term project
"Compact Dynamic Branch Prediction for MyCPU's Five-Stage RISC-V Pipeline". It runs
next to Dhrystone and DureMark in `make bench` (one `coremark` row per variant and build).

## Provenance

- Repository: https://github.com/eembc/coremark
- Pinned commit: `96a71e474305e2ba177bcc5427a46f5429582bc8` (2026-12-12, the 2026-Q4
  maintenance release; its `docs/revision_2026q4.md` lists the changes, none of which
  changes the workload)
- Copied verbatim from that commit: `core_list_join.c`, `core_main.c`, `core_matrix.c`,
  `core_state.c`, `core_util.c`, `coremark.h`, `LICENSE.md`.
- Written for MyCPU after the release's `barebones/` port: `core_portme.c`,
  `core_portme.h`.

## Build

`make -C software coremark` builds the performance run (seeds `0, 0, 0x66`, 2000 bytes
of data) with the runtime flags (`-O2`, `-march=$(ARCH)`) and
`-DPERFORMANCE_RUN=1 -DITERATIONS=$(CM_ITERATIONS)`. `CM_ITERATIONS` defaults to 40.
`core_portme.h` defines `HAS_FLOAT` 0, `FLAGS_STR` (which CoreMark prints as `Compiler flags`)
and a nonzero `ITERATIONS` of 40 for a build without `-DITERATIONS`; `TOTAL_DATA_SIZE` stays at
CoreMark's 2000.

## Timing and the validity check

The port measures time with `read_cycle()` (`runtime/include/mmio.h`): the user counter `cycle`,
or SimCtrl's cycle count in a build without Zicsr. One tick is one clock cycle at a nominal clock of
1 MHz, so CoreMark's `Iterations/Sec` reads as CoreMark/MHz. CoreMark rejects a run
shorter than 10 seconds, that is, here, shorter than 10,000,000 cycles. One iteration
retires 288,201 instructions in the `rv32im` builds (rv32emu v1.3), so 40 iterations
retire 11,528,899 instructions; a core retires at most one instruction per cycle, so every
run on every MyCPU variant and on VexRiscv lasts more than 10,000,000 cycles and passes the
check. The `rv32i` builds (multiplication in software) retire 28,855,139.

The timed region is CoreMark's own, around `iterate()`; `bench_mark_start` and
`bench_mark_stop` of the platform back end bracket it, as in Dhrystone, so the hpm events
cover the same region and one `perf: hpm` line follows it.

## Output

The lines whose values depend on the platform or the build (`Total ticks`, `Total time`,
`Iterations/Sec`, `Compiler version`, `Compiler flags`) are printed after `perf: `, which
the output checks ignore. At the end, `portable_fini` prints

    perf: cycles <read_cycle() over the region>
    perf: instret <read_instret() over the region>
    perf: cycles/iteration <n>
    perf: CoreMark/MHz*1000 <ITERATIONS * 10^9 / cycles>
    check: PASS

and `check: FAIL` with exit code 1 when CoreMark did not print
`Correct operation validated` or printed an error.

## Reference checksums

The performance run with 40 iterations gives, on rv32emu v1.3 (every build) and in a host
build of the same commit (`make PORT_DIR=linux ITERATIONS=40`, x86-64, GCC):

| CRC | Value |
|-----|-------|
| seedcrc | `0xe9f5` |
| crclist | `0xe714` |
| crcmatrix | `0x1fd7` |
| crcstate | `0x8e3a` |
| crcfinal | `0x65c5` |

`expected.txt` holds the whole console output without its `perf:` lines.
