# VexRiscv `STATIC` waveform evidence (`I_WAIT=2 D_WAIT=2`)

Trace: `static-i2-d2.vcd`, program `tools/vexriscv/evidence.S`, 118 cycles.

Signals read: `br` = `TOP.VexRiscv_STATIC.BranchPlugin_jumpInterface_valid`, `brpc` = `TOP.VexRiscv_STATIC.BranchPlugin_jumpInterface_payload`, `daddr` = `TOP.dBus_cmd_payload_address`, `dcmd` = `TOP.dBus_cmd_valid`, `divcnt` = `TOP.VexRiscv_STATIC.memory_DivPlugin_div_counter_value`, `drsp` = `TOP.dBus_rsp_ready`, `dwr` = `TOP.dBus_cmd_payload_wr`, `icmd` = `TOP.iBus_cmd_valid`, `ipc` = `TOP.iBus_cmd_payload_pc`, `irsp` = `TOP.iBus_rsp_valid`, `mstuck` = `TOP.VexRiscv_STATIC.memory_arbitration_isStuck`, `pc_d` = `TOP.VexRiscv_STATIC.decode_PC`, `pc_e` = `TOP.VexRiscv_STATIC.decode_to_execute_PC`, `pc_m` = `TOP.VexRiscv_STATIC.execute_to_memory_PC`, `pred` = `TOP.VexRiscv_STATIC.IBusSimplePlugin_predictionJumpInterface_valid`, `predpc` = `TOP.VexRiscv_STATIC.IBusSimplePlugin_predictionJumpInterface_payload`, `v_d` = `TOP.VexRiscv_STATIC.decode_arbitration_isValid`, `v_e` = `TOP.VexRiscv_STATIC.execute_arbitration_isValid`, `v_m` = `TOP.VexRiscv_STATIC.memory_arbitration_isValid`, `v_w` = `TOP.VexRiscv_STATIC.writeBack_arbitration_isValid`

## Summary

- Instruction bus: 28 answers, cmd-to-answer latency [3] cycles (expected 3).
- Data bus reads: 1 answers, latency [3] cycles (expected 3).
- Decode-stage predictions: 4
  - cycle 14: to 0x80000008 `loop: addi t0,t0,-1`, instruction in decode 0x8000000c `loop+4: bnez t0,80000008 <loop>`
  - cycle 22: to 0x80000008 `loop: addi t0,t0,-1`, instruction in decode 0x8000000c `loop+4: bnez t0,80000008 <loop>`
  - cycle 30: to 0x80000008 `loop: addi t0,t0,-1`, instruction in decode 0x8000000c `loop+4: bnez t0,80000008 <loop>`
  - cycle 52: to 0x80000058 `leaf: ret`, instruction in decode 0x80000028 `ahead: jal 80000058 <leaf>`
- Branch-unit redirects: 3
  - cycle 32: to 0x80000010 `loop+8: li t1,1`; memory stage holds 0x8000000c `loop+4: bnez t0,80000008 <loop>`; execute stage holds 0x80000010 `loop+8: li t1,1`
  - cycle 48: to 0x80000028 `ahead: jal 80000058 <leaf>`; memory stage holds 0x8000001c `skip: bnez t1,80000028 <ahead>`; execute stage holds 0x80000020 `skip+4: nop`
  - cycle 59: to 0x8000002c `ahead+4: li a0,100`; memory stage holds 0x80000058 `leaf: ret`; execute stage holds 0x8000005c `leaf+4: nop`
- Cycles with the divider counting: 33

## Checks of docs/vexriscv-config.md

- PASS: instruction bus answers 1 + I_WAIT cycles after the command
- PASS: data bus answers a read 1 + D_WAIT cycles after the command
- PASS: decode predicts the backward bnez taken all three times and the jal, nothing else
- PASS: the branch unit corrects the loop exit, the forward taken bnez and the ret
- PASS: each redirect comes while its branch is in the memory stage, and the stage is valid
- PASS: the divider counts for its 32 iterations or more

## Cycles

`valid` is `arbitration_isValid` of decode, execute, memory and write-back (1 = valid). A PC in
parentheses belongs to a stage that is not valid in that cycle: it is not an instruction.

| cycle | valid D E M W | PC in decode / execute / memory | events |
|---|---|---|---|
| 0 | 0000 | (0x80000000) / (0x80000000) / (0x80000000) |  |
| 1 | 0000 | (0x80000000) / (0x80000000) / (0x80000000) | iBus cmd 0x80000000 |
| 2 | 0000 | (0x80000000) / (0x80000000) / (0x80000000) |  |
| 3 | 0000 | (0x80000000) / (0x80000000) / (0x80000000) |  |
| 4 | 0000 | (0x80000000) / (0x80000000) / (0x80000000) | iBus cmd 0x80000004; iBus rsp |
| 5 | 1000 | 0x80000000 / (0x80000000) / (0x80000000) |  |
| 6 | 0100 | (0x80000004) / 0x80000000 / (0x80000000) |  |
| 7 | 0010 | (0x80000004) / (0x80000004) / 0x80000000 | iBus cmd 0x80000008; iBus rsp |
| 8 | 1001 | 0x80000004 / (0x80000004) / (0x80000004) |  |
| 9 | 0100 | (0x80000008) / 0x80000004 / (0x80000004) |  |
| 10 | 0010 | (0x80000008) / (0x80000008) / 0x80000004 | iBus cmd 0x8000000c; iBus rsp |
| 11 | 1001 | 0x80000008 / (0x80000008) / (0x80000008) |  |
| 12 | 0100 | (0x8000000c) / 0x80000008 / (0x80000008) |  |
| 13 | 0010 | (0x8000000c) / (0x8000000c) / 0x80000008 | iBus cmd 0x80000010; iBus rsp |
| 14 | 1001 | 0x8000000c / (0x8000000c) / (0x8000000c) | **decode prediction -> 0x80000008** |
| 15 | 0100 | (0x80000010) / 0x8000000c / (0x8000000c) | iBus cmd 0x80000008 |
| 16 | 0010 | (0x80000008) / (0x80000010) / 0x8000000c | iBus rsp |
| 17 | 0001 | (0x80000008) / (0x80000008) / (0x80000010) |  |
| 18 | 0000 | (0x80000008) / (0x80000008) / (0x80000008) | iBus cmd 0x8000000c; iBus rsp |
| 19 | 1000 | 0x80000008 / (0x80000008) / (0x80000008) |  |
| 20 | 0100 | (0x8000000c) / 0x80000008 / (0x80000008) |  |
| 21 | 0010 | (0x8000000c) / (0x8000000c) / 0x80000008 | iBus cmd 0x80000010; iBus rsp |
| 22 | 1001 | 0x8000000c / (0x8000000c) / (0x8000000c) | **decode prediction -> 0x80000008** |
| 23 | 0100 | (0x80000010) / 0x8000000c / (0x8000000c) | iBus cmd 0x80000008 |
| 24 | 0010 | (0x80000008) / (0x80000010) / 0x8000000c | iBus rsp |
| 25 | 0001 | (0x80000008) / (0x80000008) / (0x80000010) |  |
| 26 | 0000 | (0x80000008) / (0x80000008) / (0x80000008) | iBus cmd 0x8000000c; iBus rsp |
| 27 | 1000 | 0x80000008 / (0x80000008) / (0x80000008) |  |
| 28 | 0100 | (0x8000000c) / 0x80000008 / (0x80000008) |  |
| 29 | 0010 | (0x8000000c) / (0x8000000c) / 0x80000008 | iBus cmd 0x80000010; iBus rsp |
| 30 | 1001 | 0x8000000c / (0x8000000c) / (0x8000000c) | **decode prediction -> 0x80000008** |
| 31 | 0100 | (0x80000010) / 0x8000000c / (0x8000000c) | iBus cmd 0x80000008 |
| 32 | 0010 | (0x80000008) / (0x80000010) / 0x8000000c | iBus rsp; **branch unit redirect -> 0x80000010** |
| 33 | 0001 | (0x80000008) / (0x80000008) / (0x80000010) | iBus cmd 0x80000010 |
| 34 | 0000 | (0x80000010) / (0x80000008) / (0x80000008) | iBus rsp |
| 35 | 0000 | (0x80000010) / (0x80000010) / (0x80000008) |  |
| 36 | 0000 | (0x80000010) / (0x80000010) / (0x80000010) | iBus cmd 0x80000014; iBus rsp |
| 37 | 1000 | 0x80000010 / (0x80000010) / (0x80000010) |  |
| 38 | 0100 | (0x80000014) / 0x80000010 / (0x80000010) |  |
| 39 | 0010 | (0x80000014) / (0x80000014) / 0x80000010 | iBus cmd 0x80000018; iBus rsp |
| 40 | 1001 | 0x80000014 / (0x80000014) / (0x80000014) |  |
| 41 | 0100 | (0x80000018) / 0x80000014 / (0x80000014) |  |
| 42 | 0010 | (0x80000018) / (0x80000018) / 0x80000014 | iBus cmd 0x8000001c; iBus rsp |
| 43 | 1001 | 0x80000018 / (0x80000018) / (0x80000018) |  |
| 44 | 0100 | (0x8000001c) / 0x80000018 / (0x80000018) |  |
| 45 | 0010 | (0x8000001c) / (0x8000001c) / 0x80000018 | iBus cmd 0x80000020; iBus rsp |
| 46 | 1001 | 0x8000001c / (0x8000001c) / (0x8000001c) |  |
| 47 | 0100 | (0x80000020) / 0x8000001c / (0x8000001c) |  |
| 48 | 0010 | (0x80000020) / (0x80000020) / 0x8000001c | iBus cmd 0x80000028; iBus rsp; **branch unit redirect -> 0x80000028** |
| 49 | 0001 | (0x80000020) / (0x80000020) / (0x80000020) |  |
| 50 | 0000 | (0x80000028) / (0x80000020) / (0x80000020) |  |
| 51 | 0000 | (0x80000028) / (0x80000028) / (0x80000020) | iBus cmd 0x8000002c; iBus rsp |
| 52 | 1000 | 0x80000028 / (0x80000028) / (0x80000028) | **decode prediction -> 0x80000058** |
| 53 | 0100 | (0x8000002c) / 0x80000028 / (0x80000028) | iBus cmd 0x80000058 |
| 54 | 0010 | (0x80000058) / (0x8000002c) / 0x80000028 | iBus rsp |
| 55 | 0001 | (0x80000058) / (0x80000058) / (0x8000002c) |  |
| 56 | 0000 | (0x80000058) / (0x80000058) / (0x80000058) | iBus cmd 0x8000005c; iBus rsp |
| 57 | 1000 | 0x80000058 / (0x80000058) / (0x80000058) |  |
| 58 | 0100 | (0x8000005c) / 0x80000058 / (0x80000058) |  |
| 59 | 0010 | (0x8000005c) / (0x8000005c) / 0x80000058 | iBus cmd 0x8000002c; iBus rsp; **branch unit redirect -> 0x8000002c** |
| 60 | 0001 | (0x8000005c) / (0x8000005c) / (0x8000005c) |  |
| 61 | 0000 | (0x8000002c) / (0x8000005c) / (0x8000005c) |  |
| 62 | 0000 | (0x8000002c) / (0x8000002c) / (0x8000005c) | iBus cmd 0x80000030; iBus rsp |
| 63 | 1000 | 0x8000002c / (0x8000002c) / (0x8000002c) |  |
| 64 | 0100 | (0x80000030) / 0x8000002c / (0x8000002c) |  |
| 65 | 0010 | (0x80000030) / (0x80000030) / 0x8000002c | iBus cmd 0x80000034; iBus rsp |
| 66 | 1001 | 0x80000030 / (0x80000030) / (0x80000030) |  |
| 67 | 0100 | (0x80000034) / 0x80000030 / (0x80000030) |  |
| 68 | 0010 | (0x80000034) / (0x80000034) / 0x80000030 | iBus cmd 0x80000038; iBus rsp |
| 69 | 1001 | 0x80000034 / (0x80000034) / (0x80000034) |  |
| 70 | 0100 | (0x80000038) / 0x80000034 / (0x80000034) |  |
| 71 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | iBus rsp |
| 72 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 1 |
| 73 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 2 |
| 74 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 3 |
| 75 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 4 |
| 76 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 5 |
| 77 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 6 |
| 78 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 7 |
| 79 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 8 |
| 80 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 9 |
| 81 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 10 |
| 82 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 11 |
| 83 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 12 |
| 84 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 13 |
| 85 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 14 |
| 86 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 15 |
| 87 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 16 |
| 88 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 17 |
| 89 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 18 |
| 90 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 19 |
| 91 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 20 |
| 92 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 21 |
| 93 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 22 |
| 94 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 23 |
| 95 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 24 |
| 96 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 25 |
| 97 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 26 |
| 98 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 27 |
| 99 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 28 |
| 100 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 29 |
| 101 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 30 |
| 102 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 31 |
| 103 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | div counter 32 |
| 104 | 0010 | (0x80000038) / (0x80000038) / 0x80000034 | iBus cmd 0x8000003c; div counter 33 |
| 105 | 1001 | 0x80000038 / (0x80000038) / (0x80000038) |  |
| 106 | 0100 | (0x8000003c) / 0x80000038 / (0x80000038) | dBus write 0x80001000 |
| 107 | 0010 | (0x8000003c) / (0x8000003c) / 0x80000038 | iBus cmd 0x80000040; iBus rsp |
| 108 | 1001 | 0x8000003c / (0x8000003c) / (0x8000003c) |  |
| 109 | 0100 | (0x80000040) / 0x8000003c / (0x8000003c) | dBus read 0x80001000 |
| 110 | 0010 | (0x80000040) / (0x80000040) / 0x8000003c | iBus rsp |
| 111 | 0010 | (0x80000040) / (0x80000040) / 0x8000003c |  |
| 112 | 0010 | (0x80000040) / (0x80000040) / 0x8000003c | iBus cmd 0x80000044; dBus rsp |
| 113 | 1001 | 0x80000040 / (0x80000040) / (0x80000040) |  |
| 114 | 0100 | (0x80000044) / 0x80000040 / (0x80000040) |  |
| 115 | 0010 | (0x80000044) / (0x80000044) / 0x80000040 | iBus cmd 0x80000048; iBus rsp |
| 116 | 1001 | 0x80000044 / (0x80000044) / (0x80000044) |  |
| 117 | 0100 | (0x80000048) / 0x80000044 / (0x80000044) | dBus write 0x10001000 |
