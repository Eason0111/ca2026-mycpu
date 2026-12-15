// SPDX-License-Identifier: MIT
// Platform back end for the VexRiscv Verilator harness of the term project
// (docs/vexriscv-config.md, tools/vexriscv/). The harness maps SimCtrl at the
// same address as MyCPU's models (SIMCTRL_BASE), with the registers that this
// file writes:
//   Console: SimCtrl PUTC.
//   Exit:    the retired-instruction count (instret, by csrr) written to
//   SimCtrl
//            INSTRET_LO and INSTRET_HI, which the harness reports, then SimCtrl
//            EXIT, which ends the simulation. (On MyCPU these two registers are
//            read-only counters; the harness has no other way to see instret.)
//   Markers: SimCtrl MARK (1 = start, 2 = stop), which the harness notes with
//   the
//            cycle and instret counts at that moment.
// VexRiscv's configuration has no hpm counters and no writable mtvec, so
// platform_init does nothing and the markers print no "perf: hpm" line; the
// programs read cycle and instret with csrr, as on MyCPU. Linked after the
// program objects, in the platform slot of runtime/link.ld, so the program's
// code and addresses are those of the mycpu build (VER-06).

#include <mmio.h>

#include "syscalls.h"

void platform_init(void) {}

void platform_putchar(int c)
{
    mmio_write32(SIMCTRL_BASE + SIMCTRL_PUTC, (uint8_t) c);
}

void platform_exit(int code)
{
    uint64_t instret = read_instret();

    mmio_write32(SIMCTRL_BASE + SIMCTRL_INSTRET_LO, (uint32_t) instret);
    mmio_write32(SIMCTRL_BASE + SIMCTRL_INSTRET_HI, (uint32_t) (instret >> 32));
    mmio_write32(SIMCTRL_BASE + SIMCTRL_EXIT, (uint8_t) code);
    for (;;)
        ;
}

void bench_mark_start(void)
{
    mmio_write32(SIMCTRL_BASE + SIMCTRL_MARK, 1);
}

void bench_mark_stop(void)
{
    mmio_write32(SIMCTRL_BASE + SIMCTRL_MARK, 2);
}
