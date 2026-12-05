// SPDX-License-Identifier: MIT
// quiz-nn: write the routines of Problem E of the quiz here, in RV32I assembly.
// The contracts are in quiz-nn.h; the checks in main.c say what each routine
// must compute, and `make -C <task> quiz` prints what it costs.
//
// Rules: base RV32I only (no M, no CSR, no ecall: scripts/quiz-check.py reads this
// object file); a0 and a1 carry the arguments and the results; s0 to s11 and sp
// must come back as they were; a routine may call another one of this file.
// quiz_states (the array of states) is defined by main.c: use
// lui/addi with %hi(quiz_states) and %lo(quiz_states). The tables of the network
// come in through the pointer in a1 of quiz_net.

    .text

    .globl quiz_rank
    .type quiz_rank, @function
quiz_rank:                      # a0 = p * 1197 + o, p = a0, o = a1
    slli    t0, a0, 3
    add     t0, t0, a0          # q = 9p
    slli    t1, t0, 7           # 128q
    slli    t2, t0, 2           # 4q
    add     t1, t1, t2
    add     t1, t1, t0          # 133q = 1197p
    add     a0, t1, a1          # + o
    ret
    .size quiz_rank, .-quiz_rank

    .globl quiz_slot
    .type quiz_slot, @function
quiz_slot:                      # a0 = quiz_states + 130 * i, i = a0
    slli    t0, a0, 7
    slli    t1, a0, 1
    add     t0, t0, t1          # 130i
    lui     t1, %hi(quiz_states)
    addi    t1, t1, %lo(quiz_states)
    add     a0, t1, t0
    ret
    .size quiz_slot, .-quiz_slot

    .globl quiz_state_copy
    .type quiz_state_copy, @function
quiz_state_copy:                # element dst = element src, dst = a0, src = a1 (even)
    slli    t0, a0, 7
    slli    t1, a0, 1
    add     t0, t0, t1          # 130 * dst
    slli    t2, a1, 7
    slli    t3, a1, 1
    add     t2, t2, t3          # 130 * src
    lui     t4, %hi(quiz_states)
    addi    t4, t4, %lo(quiz_states)
    add     t0, t0, t4          # destination pointer
    add     t2, t2, t4          # source pointer
    addi    t5, t2, 128         # source end of the word part
copy_loop:
    lw      t3, 0(t2)
    sw      t3, 0(t0)
    addi    t2, t2, 4
    addi    t0, t0, 4
    bne     t2, t5, copy_loop   # 32 words
    lh      t3, 0(t2)           # last 2 bytes (byte 128..129)
    sh      t3, 0(t0)
    ret
    .size quiz_state_copy, .-quiz_state_copy

    .globl quiz_mul16
    .type quiz_mul16, @function
quiz_mul16:                     # a0 = a * b, a = a0, b = a1 from -4096 to 4096
    srai    t2, a1, 31          # sb = -1 if b < 0
    xor     a1, a1, t2
    sub     a1, a1, t2          # b = |b|
    li      t0, 0               # result
    beqz    a1, mul16_done
mul16_loop:
    andi    t1, a1, 1
    beqz    t1, mul16_skip
    add     t0, t0, a0          # result += a
mul16_skip:
    slli    a0, a0, 1
    srli    a1, a1, 1
    bnez    a1, mul16_loop
mul16_done:
    xor     t0, t0, t2
    sub     a0, t0, t2          # negate if b was negative
    ret
    .size quiz_mul16, .-quiz_mul16

    .globl quiz_net
    .type quiz_net, @function
quiz_net:                       # a0 = the sine of u in Q4.12, u = a0, tables at a1
    addi    sp, sp, -32
    sw      ra, 28(sp)
    sw      s0, 24(sp)
    sw      s1, 20(sp)
    sw      s2, 16(sp)
    sw      s3, 12(sp)
    sw      s4, 8(sp)
    sw      s5, 4(sp)
    mv      s0, a0              # s0 = u
    mv      s1, a1              # s1 = p
    lh      s3, 48(s1)
    slli    s3, s3, 12          # acc = B2 << 12
    li      s2, 0               # s2 = 2j
net_loop:
    add     s5, s1, s2          # s5 = p + 2j
    lh      a0, 0(s5)           # W[j]
    mv      a1, s0              # u
    call    quiz_mul16
    srai    a0, a0, 12
    lh      t0, 16(s5)          # B[j]
    add     a0, a0, t0          # z
    lui     t0, 0x4             # 16384
    add     a0, a0, t0          # t = z + 16384
    bgez    a0, net_lo_ok
    li      a0, 0               # t < 0 -> 0
net_lo_ok:
    lui     t0, 0x8
    addi    t0, t0, -1          # 32767
    bge     t0, a0, net_hi_ok
    mv      a0, t0              # t > 32767 -> 32767
net_hi_ok:
    srai    t1, a0, 10          # i
    andi    a1, a0, 1023        # f
    slli    t1, t1, 1
    add     t1, t1, s1          # p + 2i
    lh      s4, 50(t1)          # TAB[i]
    lh      t2, 52(t1)          # TAB[i+1]
    sub     a0, t2, s4          # TAB[i+1] - TAB[i]
    call    quiz_mul16          # (diff * f)
    srai    a0, a0, 10
    add     a1, s4, a0          # a = act(z)
    lh      a0, 32(s5)          # V[j]
    call    quiz_mul16
    add     s3, s3, a0          # acc += V[j] * a
    addi    s2, s2, 2
    li      t0, 16
    bne     s2, t0, net_loop
    srai    a0, s3, 12          # return acc >> 12
    lw      s5, 4(sp)
    lw      s4, 8(sp)
    lw      s3, 12(sp)
    lw      s2, 16(sp)
    lw      s1, 20(sp)
    lw      s0, 24(sp)
    lw      ra, 28(sp)
    addi    sp, sp, 32
    ret
    .size quiz_net, .-quiz_net

    .globl quiz_dfs
    .type quiz_dfs, @function
quiz_dfs:                       # a0 = sum over m = n..0 of (x ^ m), n = a0, x = a1
    bnez    a0, dfs_rec
    mv      a0, a1              # dfs(0, x) = x, no frame needed
    ret
dfs_rec:
    addi    sp, sp, -16         # one 16-byte frame per level
    sw      ra, 12(sp)
    xor     t0, a1, a0          # x ^ n
    sw      t0, 8(sp)           # keep it across the call
    addi    a0, a0, -1          # n - 1, a1 still x
    call    quiz_dfs
    lw      t0, 8(sp)
    add     a0, a0, t0          # dfs(n-1, x) + (x ^ n)
    lw      ra, 12(sp)
    addi    sp, sp, 16
    ret
    .size quiz_dfs, .-quiz_dfs