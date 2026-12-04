// SPDX-License-Identifier: MIT
// quiz-arith: write the routines of Problem C of the quiz here, in RV32I
// assembly. The contracts are in quiz-arith.h; the checks in main.c say what each
// routine must compute, and `make -C <task> quiz` prints what it costs.
//
// Rules: base RV32I only (no M, no CSR, no ecall: scripts/quiz-check.py reads this
// object file); a0 and a1 carry the arguments and the results; s0 to s11 and sp
// must come back as they were; a routine may call another one of this file.

    .text

    .globl quiz_mulu
    .type quiz_mulu, @function
quiz_mulu:                      # a0 = a * b modulo 2^32, a = a0, b = a1
    bgeu    a0, a1, mulu_start  # make b (a1) the smaller one: fewer iterations
    mv      t1, a0
    mv      a0, a1
    mv      a1, t1
mulu_start:
    li      t0, 0               # result
    beqz    a1, mulu_done
mulu_loop:
    andi    t1, a1, 1           # low bit of b
    beqz    t1, mulu_skip
    add     t0, t0, a0          # result += a
mulu_skip:
    slli    a0, a0, 1           # a <<= 1
    srli    a1, a1, 1           # b >>= 1 (logical)
    bnez    a1, mulu_loop
mulu_done:
    mv      a0, t0
    ret
    .size quiz_mulu, .-quiz_mulu

    .globl quiz_qmul15
    .type quiz_qmul15, @function
quiz_qmul15:                    # a0 = a * b in Q15, rounded, a tie away from zero
    xor     t5, a0, a1
    srai    t5, t5, 31          # s = -1 if the product is negative, else 0
    srai    t1, a0, 31
    xor     a0, a0, t1
    sub     a0, a0, t1          # a = |a|
    srai    t1, a1, 31
    xor     a1, a1, t1
    sub     a1, a1, t1          # b = |b|
    bgeu    a0, a1, qmul_start  # smaller one as multiplier
    mv      t1, a0
    mv      a0, a1
    mv      a1, t1
qmul_start:
    li      t0, 0               # m = |a| * |b|
    beqz    a1, qmul_round
qmul_loop:
    andi    t1, a1, 1
    beqz    t1, qmul_skip
    add     t0, t0, a0
qmul_skip:
    slli    a0, a0, 1
    srli    a1, a1, 1
    bnez    a1, qmul_loop
qmul_round:
    lui     t1, 0x4             # 0x4000 (too big for addi)
    add     t0, t0, t1
    srli    t0, t0, 15          # r = (m + 0x4000) >> 15
    xor     t0, t0, t5
    sub     a0, t0, t5          # put the sign back
    ret
    .size quiz_qmul15, .-quiz_qmul15

    .globl quiz_udivmod
    .type quiz_udivmod, @function
quiz_udivmod:                   # a0 = n / d, a1 = n % d (unsigned, d != 0)
    li      t0, 0               # r
    li      t1, 32              # count
udiv_loop:
    srli    t2, t0, 31          # carry = top bit of r before the shift
    slli    t0, t0, 1
    srli    t3, a0, 31
    or      t0, t0, t3          # r = (r << 1) | (n >> 31)
    slli    a0, a0, 1           # n <<= 1
    bnez    t2, udiv_sub        # r overflowed: certainly >= d
    bltu    t0, a1, udiv_next   # r < d: quotient bit 0
udiv_sub:
    sub     t0, t0, a1          # r -= d
    ori     a0, a0, 1           # quotient bit 1
udiv_next:
    addi    t1, t1, -1
    bnez    t1, udiv_loop
    mv      a1, t0              # remainder last (a1 held d until now)
    ret
    .size quiz_udivmod, .-quiz_udivmod

    .globl quiz_isqrt
    .type quiz_isqrt, @function
quiz_isqrt:                     # a0 = floor(sqrt(x)), a1 = x - a0 * a0
    li      t0, 0               # res
    lui     t1, 0x40000         # bit = 1 << 30
isqrt_shrink:
    bgeu    a0, t1, isqrt_check # stop when bit <= x (bit = 0 always stops)
    srli    t1, t1, 2
    j       isqrt_shrink
isqrt_check:
    beqz    t1, isqrt_done
isqrt_loop:
    add     t2, t0, t1          # tmp = res + bit
    srli    t0, t0, 1           # res >>= 1 (both branches)
    bltu    a0, t2, isqrt_next
    sub     a0, a0, t2          # x -= tmp
    add     t0, t0, t1          # res += bit
isqrt_next:
    srli    t1, t1, 2
    bnez    t1, isqrt_loop
isqrt_done:
    mv      a1, a0              # remainder first
    mv      a0, t0              # then the root
    ret
    .size quiz_isqrt, .-quiz_isqrt

    .globl quiz_smin
    .type quiz_smin, @function
quiz_smin:                      # a0 = the smaller of a0 and a1 (signed)
    slt     t0, a0, a1          # 1 if a0 < a1
    sub     t0, zero, t0        # mask: all ones if a0 < a1
    xor     t1, a0, a1
    and     t1, t1, t0
    xor     a0, a1, t1          # a0 < a1 ? a0 : a1
    ret
    .size quiz_smin, .-quiz_smin

    .globl quiz_clz5
    .type quiz_clz5, @function
quiz_clz5:                      # a0 = the leading zeros of a0 (a0 != 0)
    li      t0, 0               # n
    srli    t1, a0, 16
    bnez    t1, clz5_8
    addi    t0, t0, 16
    slli    a0, a0, 16
clz5_8:
    srli    t1, a0, 24
    bnez    t1, clz5_4
    addi    t0, t0, 8
    slli    a0, a0, 8
clz5_4:
    srli    t1, a0, 28
    bnez    t1, clz5_2
    addi    t0, t0, 4
    slli    a0, a0, 4
clz5_2:
    srli    t1, a0, 30
    bnez    t1, clz5_1
    addi    t0, t0, 2
    slli    a0, a0, 2
clz5_1:
    srli    t1, a0, 31          # last step without a branch:
    xori    t1, t1, 1           # +1 if the top bit is still 0
    add     a0, t0, t1
    ret
    .size quiz_clz5, .-quiz_clz5