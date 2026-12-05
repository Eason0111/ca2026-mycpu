// SPDX-License-Identifier: MIT
// quiz-sine: write the routines of Problem D of the quiz here, in RV32I
// assembly. The contracts are in quiz-sine.h; the checks in main.c say what each
// routine must compute, and `make -C <task> quiz` prints what it costs.
//
// Rules: base RV32I only (no M, no CSR, no ecall: scripts/quiz-check.py reads this
// object file); a0 and a1 carry the arguments and the results; s0 to s11 and sp
// must come back as they were; a routine may call another one of this file.
// Coefficients: A = 51421, B = 20922, C = 2269 (A - B + C = 32768,
// A - 3B + 5C = 0), Q = 1024.

    .text

    .globl quiz_f32_to_bf16
    .type quiz_f32_to_bf16, @function
quiz_f32_to_bf16:               # a0 = the BF16 pattern of the binary32 pattern a0 (no NaN)
    srli    t0, a0, 16
    andi    t0, t0, 1           # lowest kept bit (ties to even)
    li      t1, 0x7FFF
    add     a0, a0, t1
    add     a0, a0, t0          # + 0x7FFF + lsb: round to nearest even
    srli    a0, a0, 16
    ret
    .size quiz_f32_to_bf16, .-quiz_f32_to_bf16

    .globl quiz_fold
    .type quiz_fold, @function
quiz_fold:                      # a0 = r (0 to Q), a1 = 1 when the sine of the angle a0 is negative
    srli    a1, a0, 11
    andi    a1, a1, 1           # neg = bit 11 (second half of the turn)
    andi    a0, a0, 0x7FF       # p = angle within the half turn
    li      t0, 1024
    bgeu    t0, a0, fold_done   # p <= Q: already r
    slli    t0, t0, 1           # 2048 (one instruction, li would take two)
    sub     a0, t0, a0          # r = 2048 - p
fold_done:
    ret
    .size quiz_fold, .-quiz_fold

    .globl quiz_mulq15
    .type quiz_mulq15, @function
quiz_mulq15:                    # a0 = (a0 * a1) >> 15, unsigned, the product below 2^32
    li      t0, 0               # result
mq_loop:
    andi    t1, a1, 1
    beqz    t1, mq_skip
    add     t0, t0, a0
mq_skip:
    slli    a0, a0, 1
    srli    a1, a1, 1
    bnez    a1, mq_loop         # a1 = 0 on entry: one empty pass, result 0
    srli    a0, t0, 15
    ret
    .size quiz_mulq15, .-quiz_mulq15

    .globl quiz_sinq
    .type quiz_sinq, @function
quiz_sinq:                      # a0 = P(x / Q) in Q15, x = a0 from 0 to Q
    addi    sp, sp, -16
    sw      ra, 12(sp)
    sw      s0, 8(sp)
    sw      s1, 4(sp)
    slli    s0, a0, 5           # u = x / 1024 in Q15
    mv      a0, s0
    mv      a1, s0
    call    quiz_mulq15
    mv      s1, a0              # u2
    li      a1, 2269            # C as the multiplier: 12-bit, fewer iterations
    call    quiz_mulq15         # a0 = u2 still: C * u2 >> 15
    li      t0, 20922           # B
    sub     a1, t0, a0          # t = B - C*u2
    mv      a0, s1
    call    quiz_mulq15         # u2 * t >> 15
    li      t0, 51421           # A
    sub     a1, t0, a0          # t = A - u2*(B - C*u2)
    mv      a0, s0
    call    quiz_mulq15         # u * t >> 15 = the answer
    lw      s1, 4(sp)
    lw      s0, 8(sp)
    lw      ra, 12(sp)
    addi    sp, sp, 16
    ret
    .size quiz_sinq, .-quiz_sinq