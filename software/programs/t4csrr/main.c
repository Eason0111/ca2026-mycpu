// SPDX-License-Identifier: MIT
// T4 Q3: a loop that reads minstret with csrr in every iteration.

#include <mmio.h>
#include <stdint.h>
#include <stdio.h>

// copied from software/programs/perf/main.c
#define ZICSR_ON ".option push\n.option arch, +zicsr\n"
#define ZICSR_OFF "\n.option pop"

#define CSRR(csr)                                                         \
    ({                                                                    \
        uint32_t v_;                                                      \
        __asm__ volatile(ZICSR_ON "csrr %0, " #csr ZICSR_OFF : "=r"(v_)); \
        v_;                                                               \
    })

#define N 1000

int main(void)
{
    uint32_t sum = 0;
    uint32_t c0 = CSRR(mcycle);
    uint32_t i0 = CSRR(minstret);

    for (int k = 0; k < N; k++) {
        sum += CSRR(minstret);
    }

    uint32_t c1 = CSRR(mcycle);
    uint32_t i1 = CSRR(minstret);

    printf("perf: cycles %u\n", (unsigned) (c1 - c0));
    printf("perf: instret %u\n", (unsigned) (i1 - i0));
    printf("perf: sum %u\n", (unsigned) sum);

    printf("t4csrr: done\n");
    return 0;
}