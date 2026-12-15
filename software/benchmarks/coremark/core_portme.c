/* SPDX-License-Identifier: Apache-2.0 */
/* MyCPU port of CoreMark (EEMBC), after barebones/core_portme.c of the pinned
 * release (see README.md and core_portme.h).
 *
 * The timed region is CoreMark's own (start_time to stop_time, around
 * iterate()): bench_mark_start and bench_mark_stop of the platform back end
 * bracket it, as in Dhrystone, so the hpm events cover the same region and a
 * "perf: hpm" line follows it.
 *
 * At the end, portable_fini prints the counts on "perf:" lines and
 * "check: PASS" when CoreMark validated the run (known seeds, matching CRCs,
 * at least 10 seconds on the nominal 1 MHz clock); otherwise "check: FAIL" and
 * exit code 1, so a wrong run fails the benchmark scripts.
 */

#include "coremark.h"
#include "core_portme.h"

#include <mmio.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#if VALIDATION_RUN
volatile ee_s32 seed1_volatile = 0x3415;
volatile ee_s32 seed2_volatile = 0x3415;
volatile ee_s32 seed3_volatile = 0x66;
#endif
#if PERFORMANCE_RUN
volatile ee_s32 seed1_volatile = 0x0;
volatile ee_s32 seed2_volatile = 0x0;
volatile ee_s32 seed3_volatile = 0x66;
#endif
#if PROFILE_RUN
volatile ee_s32 seed1_volatile = 0x8;
volatile ee_s32 seed2_volatile = 0x8;
volatile ee_s32 seed3_volatile = 0x8;
#endif
volatile ee_s32 seed4_volatile = ITERATIONS;
volatile ee_s32 seed5_volatile = 0;

/* One tick is one cycle of a nominal 1 MHz clock (core_portme.h). */
#define EE_TICKS_PER_SEC 1000000u

static uint64_t start_cycle, stop_cycle, start_instret, stop_instret;
static int saw_error, saw_validated;

void start_time(void)
{
    bench_mark_start();
    start_cycle = read_cycle();
    start_instret = read_instret();
}

void stop_time(void)
{
    stop_cycle = read_cycle();
    stop_instret = read_instret();
    bench_mark_stop();
}

CORE_TICKS get_time(void)
{
    return (CORE_TICKS) (stop_cycle - start_cycle);
}

secs_ret time_in_secs(CORE_TICKS ticks)
{
    return (secs_ret) ticks / (secs_ret) EE_TICKS_PER_SEC;
}

ee_u32 default_num_contexts = 1;

/* The lines of CoreMark's report whose values depend on the platform or the
 * build: printed after "perf: ", which the output checks ignore. */
static const char *const perf_prefixes[] = {
    "Total ticks",    "Total time (secs)", "Iterations/Sec",
    "Compiler version", "Compiler flags",
};

/* The runtime's <string.h> has no strncmp or strstr. */
static int starts_with(const char *s, const char *prefix)
{
    while (*prefix)
        if (*s++ != *prefix++)
            return 0;
    return 1;
}

static int contains(const char *s, const char *word)
{
    for (; *s; s++)
        if (starts_with(s, word))
            return 1;
    return 0;
}

int ee_printf(const char *fmt, ...)
{
    char buf[256];
    va_list ap;
    int n;
    size_t i;

    va_start(ap, fmt);
    n = vsnprintf(buf, sizeof(buf), fmt, ap);
    va_end(ap);

    if (contains(buf, "ERROR") || starts_with(buf, "Errors detected") ||
        starts_with(buf, "Cannot validate"))
        saw_error = 1;
    if (starts_with(buf, "Correct operation validated"))
        saw_validated = 1;
    for (i = 0; i < sizeof(perf_prefixes) / sizeof(perf_prefixes[0]); i++) {
        if (starts_with(buf, perf_prefixes[i])) {
            printf("perf: ");
            break;
        }
    }
    printf("%s", buf);
    return n;
}

void portable_init(core_portable *p, int *argc, char *argv[])
{
    (void) argc;
    (void) argv;
    if (sizeof(ee_ptr_int) < sizeof(ee_u8 *))
        ee_printf("ERROR! Please define ee_ptr_int to a type that holds a pointer!\n");
    if (sizeof(ee_u32) != 4)
        ee_printf("ERROR! Please define ee_u32 to a 32b unsigned type!\n");
    p->portable_id = 1;
}

void portable_fini(core_portable *p)
{
    uint64_t cycles = stop_cycle - start_cycle;
    uint64_t instret = stop_instret - start_instret;
    int ok = saw_validated && !saw_error;

    p->portable_id = 0;
    printf("perf: cycles %llu\n", (unsigned long long) cycles);
    printf("perf: instret %llu\n", (unsigned long long) instret);
    if (cycles) {
        printf("perf: cycles/iteration %llu\n",
               (unsigned long long) (cycles / ITERATIONS));
        /* ITERATIONS / (cycles / 10^6) * 1000 */
        printf("perf: CoreMark/MHz*1000 %llu\n",
               (unsigned long long) ((uint64_t) ITERATIONS * 1000000000ull / cycles));
    }
    printf("check: %s\n", ok ? "PASS" : "FAIL");
    if (!ok)
        exit(1);
}
