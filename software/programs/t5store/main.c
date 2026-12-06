// SPDX-License-Identifier: MIT
// T5 Q3: compare stores to a device register (PUTC) vs RAM.

#include <mmio.h>
#include <stdint.h>
#include <stdio.h>

#define ZICSR_ON ".option push\n.option arch, +zicsr\n"
#define ZICSR_OFF "\n.option pop"

#define CSRR(csr)                                                         \
    ({                                                                    \
        uint32_t v_;                                                      \
        __asm__ volatile(ZICSR_ON "csrr %0, " #csr ZICSR_OFF : "=r"(v_)); \
        v_;                                                               \
    })

#define N 64

static volatile uint32_t ram_sink;

int main(void)
{
    uint32_t c0 = CSRR(mcycle);
    uint32_t i0 = CSRR(minstret);
    for (int k = 0; k < N; k++) {
        mmio_write32(SIMCTRL_BASE + SIMCTRL_PUTC, '.');
    }
    uint32_t c1 = CSRR(mcycle);
    uint32_t i1 = CSRR(minstret);

    uint32_t c2 = CSRR(mcycle);
    uint32_t i2 = CSRR(minstret);
    for (int k = 0; k < N; k++) {
        ram_sink = (uint32_t) k;
    }
    uint32_t c3 = CSRR(mcycle);
    uint32_t i3 = CSRR(minstret);

    printf("\nt5store: done\n");
    printf("perf: putc cycles %u\n", (unsigned) (c1 - c0));
    printf("perf: putc instret %u\n", (unsigned) (i1 - i0));
    printf("perf: ram cycles %u\n", (unsigned) (c3 - c2));
    printf("perf: ram instret %u\n", (unsigned) (i3 - i2));
    return 0;
}