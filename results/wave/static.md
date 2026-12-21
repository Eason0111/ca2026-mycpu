# VexRiscv `STATIC` waveform evidence (`I_WAIT=0 D_WAIT=0`)

Trace: `static.vcd`, program `tools/vexriscv/evidence.S`, 71 cycles.

Signals read: `br` = `TOP.VexRiscv_STATIC.BranchPlugin_jumpInterface_valid`, `brpc` = `TOP.VexRiscv_STATIC.BranchPlugin_jumpInterface_payload`, `daddr` = `TOP.dBus_cmd_payload_address`, `dcmd` = `TOP.dBus_cmd_valid`, `divcnt` = `TOP.VexRiscv_STATIC.memory_DivPlugin_div_counter_value`, `drsp` = `TOP.dBus_rsp_ready`, `dwr` = `TOP.dBus_cmd_payload_wr`, `icmd` = `TOP.iBus_cmd_valid`, `ipc` = `TOP.iBus_cmd_payload_pc`, `irsp` = `TOP.iBus_rsp_valid`, `mstuck` = `TOP.VexRiscv_STATIC.memory_arbitration_isStuck`, `pc_d` = `TOP.VexRiscv_STATIC.decode_PC`, `pc_e` = `TOP.VexRiscv_STATIC.decode_to_execute_PC`, `pc_m` = `TOP.VexRiscv_STATIC.execute_to_memory_PC`, `pred` = `TOP.VexRiscv_STATIC.IBusSimplePlugin_predictionJumpInterface_valid`, `predpc` = `TOP.VexRiscv_STATIC.IBusSimplePlugin_predictionJumpInterface_payload`, `v_d` = `TOP.VexRiscv_STATIC.decode_arbitration_isValid`, `v_e` = `TOP.VexRiscv_STATIC.execute_arbitration_isValid`, `v_m` = `TOP.VexRiscv_STATIC.memory_arbitration_isValid`, `v_w` = `TOP.VexRiscv_STATIC.writeBack_arbitration_isValid`

## Summary

- Instruction bus: 35 answers, cmd-to-answer latency [1] cycles (expected 1).
- Data bus reads: 1 answers, latency [1] cycles (expected 1).
- Decode-stage predictions: 4
  - cycle 6: to 0x80000008 `loop: addi t0,t0,-1`, instruction in decode 0x8000000c `loop+4: bnez t0,80000008 <loop>`
  - cycle 9: to 0x80000008 `loop: addi t0,t0,-1`, instruction in decode 0x8000000c `loop+4: bnez t0,80000008 <loop>`
  - cycle 12: to 0x80000008 `loop: addi t0,t0,-1`, instruction in decode 0x8000000c `loop+4: bnez t0,80000008 <loop>`
  - cycle 23: to 0x80000058 `leaf: ret`, instruction in decode 0x80000028 `ahead: jal 80000058 <leaf>`
- Branch-unit redirects: 3
  - cycle 14: to 0x80000010 `loop+8: li t1,1`; memory stage holds 0x8000000c `loop+4: bnez t0,80000008 <loop>`; execute stage holds 0x80000010 `loop+8: li t1,1`
  - cycle 21: to 0x80000028 `ahead: jal 80000058 <leaf>`; memory stage holds 0x8000001c `skip: bnez t1,80000028 <ahead>`; execute stage holds 0x80000020 `skip+4: nop`
  - cycle 27: to 0x8000002c `ahead+4: li a0,100`; memory stage holds 0x80000058 `leaf: ret`; execute stage holds 0x8000005c `leaf+4: nop`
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
| 2 | 0000 | (0x80000000) / (0x80000000) / (0x80000000) | iBus cmd 0x80000004; iBus rsp |
| 3 | 1000 | 0x80000000 / (0x80000000) / (0x80000000) | iBus cmd 0x80000008; iBus rsp |
| 4 | 1100 | 0x80000004 / 0x80000000 / (0x80000000) | iBus cmd 0x8000000c; iBus rsp |
| 5 | 1110 | 0x80000008 / 0x80000004 / 0x80000000 | iBus cmd 0x80000010; iBus rsp |
| 6 | 1111 | 0x8000000c / 0x80000008 / 0x80000004 | iBus cmd 0x80000008; iBus rsp; **decode prediction -> 0x80000008** |
| 7 | 0111 | (0x80000010) / 0x8000000c / 0x80000008 | iBus cmd 0x8000000c; iBus rsp |
| 8 | 1011 | 0x80000008 / (0x80000010) / 0x8000000c | iBus cmd 0x80000010; iBus rsp |
| 9 | 1101 | 0x8000000c / 0x80000008 / (0x80000010) | iBus cmd 0x80000008; iBus rsp; **decode prediction -> 0x80000008** |
| 10 | 0110 | (0x80000010) / 0x8000000c / 0x80000008 | iBus cmd 0x8000000c; iBus rsp |
| 11 | 1011 | 0x80000008 / (0x80000010) / 0x8000000c | iBus cmd 0x80000010; iBus rsp |
| 12 | 1101 | 0x8000000c / 0x80000008 / (0x80000010) | iBus cmd 0x80000008; iBus rsp; **decode prediction -> 0x80000008** |
| 13 | 0110 | (0x80000010) / 0x8000000c / 0x80000008 | iBus cmd 0x8000000c; iBus rsp |
| 14 | 1011 | 0x80000008 / (0x80000010) / 0x8000000c | iBus cmd 0x80000010; iBus rsp; **branch unit redirect -> 0x80000010** |
| 15 | 0001 | (0x8000000c) / (0x80000008) / (0x80000010) | iBus cmd 0x80000014; iBus rsp |
| 16 | 1000 | 0x80000010 / (0x8000000c) / (0x80000008) | iBus cmd 0x80000018; iBus rsp |
| 17 | 1100 | 0x80000014 / 0x80000010 / (0x8000000c) | iBus cmd 0x8000001c; iBus rsp |
| 18 | 1110 | 0x80000018 / 0x80000014 / 0x80000010 | iBus cmd 0x80000020; iBus rsp |
| 19 | 1111 | 0x8000001c / 0x80000018 / 0x80000014 | iBus cmd 0x80000024; iBus rsp |
| 20 | 1111 | 0x80000020 / 0x8000001c / 0x80000018 | iBus cmd 0x80000028; iBus rsp |
| 21 | 1111 | 0x80000024 / 0x80000020 / 0x8000001c | iBus cmd 0x80000028; iBus rsp; **branch unit redirect -> 0x80000028** |
| 22 | 0001 | (0x80000028) / (0x80000024) / (0x80000020) | iBus cmd 0x8000002c; iBus rsp |
| 23 | 1000 | 0x80000028 / (0x80000028) / (0x80000024) | iBus cmd 0x80000058; iBus rsp; **decode prediction -> 0x80000058** |
| 24 | 0100 | (0x8000002c) / 0x80000028 / (0x80000028) | iBus cmd 0x8000005c; iBus rsp |
| 25 | 1010 | 0x80000058 / (0x8000002c) / 0x80000028 | iBus cmd 0x80000060; iBus rsp |
| 26 | 1101 | 0x8000005c / 0x80000058 / (0x8000002c) | iBus cmd 0x80000064; iBus rsp |
| 27 | 1110 | 0x80000060 / 0x8000005c / 0x80000058 | iBus cmd 0x8000002c; iBus rsp; **branch unit redirect -> 0x8000002c** |
| 28 | 0001 | (0x80000064) / (0x80000060) / (0x8000005c) | iBus cmd 0x80000030; iBus rsp |
| 29 | 1000 | 0x8000002c / (0x80000064) / (0x80000060) | iBus cmd 0x80000034; iBus rsp |
| 30 | 1100 | 0x80000030 / 0x8000002c / (0x80000064) | iBus cmd 0x80000038; iBus rsp |
| 31 | 1110 | 0x80000034 / 0x80000030 / 0x8000002c | iBus cmd 0x8000003c; iBus rsp |
| 32 | 1111 | 0x80000038 / 0x80000034 / 0x80000030 | iBus rsp |
| 33 | 1011 | 0x80000038 / (0x80000038) / 0x80000034 |  |
| 34 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 1 |
| 35 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 2 |
| 36 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 3 |
| 37 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 4 |
| 38 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 5 |
| 39 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 6 |
| 40 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 7 |
| 41 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 8 |
| 42 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 9 |
| 43 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 10 |
| 44 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 11 |
| 45 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 12 |
| 46 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 13 |
| 47 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 14 |
| 48 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 15 |
| 49 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 16 |
| 50 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 17 |
| 51 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 18 |
| 52 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 19 |
| 53 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 20 |
| 54 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 21 |
| 55 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 22 |
| 56 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 23 |
| 57 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 24 |
| 58 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 25 |
| 59 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 26 |
| 60 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 27 |
| 61 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 28 |
| 62 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 29 |
| 63 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 30 |
| 64 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 31 |
| 65 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | div counter 32 |
| 66 | 1010 | 0x80000038 / (0x80000038) / 0x80000034 | iBus cmd 0x80000040; div counter 33 |
| 67 | 1101 | 0x8000003c / 0x80000038 / (0x80000038) | iBus cmd 0x80000044; iBus rsp; dBus write 0x80001000 |
| 68 | 1110 | 0x80000040 / 0x8000003c / 0x80000038 | iBus cmd 0x80000048; iBus rsp; dBus read 0x80001000 |
| 69 | 1111 | 0x80000044 / 0x80000040 / 0x8000003c | iBus cmd 0x8000004c; iBus rsp; dBus rsp |
| 70 | 1111 | 0x80000048 / 0x80000044 / 0x80000040 | iBus cmd 0x80000050; iBus rsp; dBus write 0x10001000 |
