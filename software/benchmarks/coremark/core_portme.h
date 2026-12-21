/* SPDX-License-Identifier: Apache-2.0 */
/* MyCPU port of CoreMark (EEMBC), after barebones/core_portme.h of the pinned
 * release (see README.md). Only this file and core_portme.c are MyCPU's; the
 * other sources are the release's, unchanged.
 *
 * Time is the mcycle counter: one tick is one clock cycle, at a nominal clock
 * of 1 MHz (EE_TICKS_PER_SEC). "Iterations/Sec" then reads as CoreMark/MHz,
 * and the fixed ITERATIONS is chosen so that every run is longer than CoreMark's
 * 10-second minimum on that clock, so the validity check passes on every core.
 * The numbers that depend on the platform are printed on "perf:" lines.
 */

#ifndef CORE_PORTME_H
#define CORE_PORTME_H

#include <stddef.h>
#include <stdint.h>

#define HAS_FLOAT  0
#define HAS_TIME_H 0
#define USE_CLOCK  0
#define HAS_STDIO  0
/* ee_printf is core_portme.c's: it marks the platform-dependent lines with
 * "perf: " and notes CoreMark's own error lines. */
#define HAS_PRINTF 0
#define HAS_C99    0

#ifndef COMPILER_VERSION
#ifdef __GNUC__
#define COMPILER_VERSION "GCC" __VERSION__
#else
#define COMPILER_VERSION "unknown"
#endif
#endif
/* The flags are those of software/Makefile (CFLAGS and CFLAGS_coremark).
 * CoreMark prints COMPILER_FLAGS, which defaults to FLAGS_STR. */
#ifndef FLAGS_STR
#define FLAGS_STR "-O2 (software/Makefile)"
#endif
#ifndef COMPILER_FLAGS
#define COMPILER_FLAGS FLAGS_STR
#endif
#define MEM_LOCATION   "STATIC"

typedef signed short   ee_s16;
typedef unsigned short ee_u16;
typedef int32_t        ee_s32;
typedef float          ee_f32;
typedef unsigned char  ee_u8;
typedef uint32_t       ee_u32;
typedef ee_u32         ee_ptr_int;
typedef size_t         ee_size_t;

#define align_mem(x) (void *) (4 + (((ee_ptr_int) (x) - 1) & ~3))

#define CORETIMETYPE ee_u32
typedef ee_u32 CORE_TICKS;

#define SEED_METHOD SEED_VOLATILE
#define MEM_METHOD  MEM_STATIC
#define MULTITHREAD 1
#define USE_PTHREAD 0
#define USE_FORK    0
#define USE_SOCKET  0
#define MAIN_HAS_NOARGC   1
#define MAIN_HAS_NORETURN 0

/* The performance run: seeds 0, 0, 0x66, whose CRCs CoreMark knows. */
#ifndef PERFORMANCE_RUN
#define PERFORMANCE_RUN 1
#endif
/* A fixed, nonzero count: 0 would make CoreMark calibrate it at run time.
 * software/Makefile passes the same number (CM_ITERATIONS, README.md). */
#ifndef ITERATIONS
#define ITERATIONS 40
#endif
#if ITERATIONS <= 0
#error "CoreMark needs a fixed nonzero ITERATIONS"
#endif

extern ee_u32 default_num_contexts;

typedef struct CORE_PORTABLE_S {
    ee_u8 portable_id;
} core_portable;

void portable_init(core_portable *p, int *argc, char *argv[]);
void portable_fini(core_portable *p);
int ee_printf(const char *fmt, ...) __attribute__((format(printf, 1, 2)));

#if !defined(PROFILE_RUN) && !defined(PERFORMANCE_RUN) && !defined(VALIDATION_RUN)
#if (TOTAL_DATA_SIZE == 1200)
#define PROFILE_RUN 1
#elif (TOTAL_DATA_SIZE == 2000)
#define PERFORMANCE_RUN 1
#else
#define VALIDATION_RUN 1
#endif
#endif

#endif /* CORE_PORTME_H */
