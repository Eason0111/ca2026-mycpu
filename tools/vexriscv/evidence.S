# SPDX-License-Identifier: MIT
# A short program whose waveform shows what the VexRiscv configuration does
# (docs/vexriscv-config.md, "Waveform evidence"): where the STATIC prediction
# acts, where branches are resolved, the iterative divider, and how many cycles
# the buses take to answer. Built and run by "make -C tools/vexriscv wave";
# scripts/vexriscv-wave.py reads the trace. Linked at 0x80000000, VexRiscv's
# reset vector; it ends with a write to SimCtrl EXIT.

    .section .text
    .globl _start
_start:
    li      sp, 0x80001000
    li      t0, 3
loop:
    addi    t0, t0, -1
    # backward branch: predicted taken in decode; taken twice, then not taken
    # once, which the branch unit corrects
    bnez    t0, loop
    li      t1, 1
    # forward branch, not taken: not predicted, nothing to correct
    beqz    t1, skip
    nop
skip:
    # forward branch, taken: not predicted, so the branch unit redirects
    bnez    t1, ahead
    nop
    nop
ahead:
    # jal: predicted taken in decode
    jal     ra, leaf
    li      a0, 100
    li      a1, 7
    # the iterative divider: 100 / 7
    div     a2, a0, a1
    # a write and a read on the data bus
    sw      a2, 0(sp)
    lw      a3, 0(sp)
    # SimCtrl EXIT with code 0
    li      t2, 0x10001000
    sw      zero, 0(t2)
    # padding, so that no jump is in the pipeline when the run ends
    nop
    nop
    nop
1:  j       1b

leaf:
    # jalr: not predicted by STATIC, resolved by the branch unit
    ret
    # padding: fetched after the ret and flushed by its redirect
    nop
    nop
    nop
    nop
