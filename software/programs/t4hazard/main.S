// SPDX-License-Identifier: MIT
// T4 Q2: ALU-load (address) hazard (add a1, t1, t1; lw s0, 0(a1)).

    .text
    .globl  main
    .type   main, @function
main:
    addi    sp, sp, -16
    sw      ra, 12(sp)
    sw      s0, 8(sp)

    la      t1, cell
    srli    t1, t1, 1           # t1 = cell / 2, so t1 + t1 = cell
    li      t4, 1000
loop:
    add     a1, t1, t1          # ALU producer
    lw      s0, 0(a1)           # load address consumer
    addi    t4, t4, -1
    nop                         # 2 nops separate addi -> bnez (no extra RAW hazard)
    nop
    bnez    t4, loop

    la      a0, message
    call    puts
    li      a0, 0
    lw      s0, 8(sp)
    lw      ra, 12(sp)
    addi    sp, sp, 16
    ret
    .size   main, . - main

    .data
    .balign 16
cell:
    .word   9, 0, 0, 0

    .section .rodata
message:
    .string "t4hazard: done"