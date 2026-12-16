<!-- SPDX-License-Identifier: MIT -->
# VexRiscv Baseline Configuration

> **Status: DRAFT, proposed to the instructor, not yet agreed.** Section 1 of the term project
> requires the configuration to be chosen with the instructor and recorded here before the first
> VexRiscv measurement. Nothing below has been measured yet.

## What is compared

The pass condition of the term project compares MyCPU's DMIPS/MHz with VexRiscv's in the
`STATIC` prediction mode, measured under the same conditions as MyCPU (same compiled benchmark
objects, same compiler and flags, same memory timing, same simulator). `DYNAMIC` and
`DYNAMIC_TARGET` are measured and reported too, but are not pass conditions. VexRiscv's README
figures (1.21 DMIPS/MHz static, 1.38 dynamic with caches) are not the baseline.

## Source

| Item | Value |
|------|-------|
| Repository | https://github.com/SpinalHDL/VexRiscv |
| Commit | `baf7dc82f855eddaf5b0a20a6802c526f127e38a` |
| SpinalHDL | 1.13.0 (VexRiscv's `build.sbt`) |
| Generator | [`tools/vexriscv/GenMyCpuBaseline.scala`](../tools/vexriscv/GenMyCpuBaseline.scala) |

## Proposed configuration

VexRiscv's own demo `GenFullNoMmuNoCache` (RV32IM, five stages, no caches, no MMU), with three
changes. In this configuration the branch unit resolves branches and `jalr` in the memory stage, not in
execute: the email of 2026-12-15 to the instructor said execute, which was wrong, and the waveform
evidence below shows the memory stage.

1. the fetch unit's branch prediction is a parameter: `STATIC`, `DYNAMIC` or `DYNAMIC_TARGET`;
2. the user counters `cycle`/`cycleh` and `instret`/`instreth` are readable
   (`ucycleAccess` and `uinstretAccess` = `READ_ONLY`), since the benchmarks read them with
   `csrr`, as on MyCPU;
3. `DebugPlugin` and `YamlPlugin` are removed (no JTAG, no YAML file).

| Plugin | Parameters |
|--------|------------|
| `IBusSimplePlugin` | `resetVector = 0x80000000`, `prediction = <mode>`, `historyRamSizeLog2 = 10` (default), `compressedGen = false`, `cmdForkOnSecondStage = false`, `cmdForkPersistence = false`, `busLatencyMin = 1` (default) |
| `DBusSimplePlugin` | `catchAddressMisaligned = false`, `catchAccessFault = false` |
| `DecoderSimplePlugin` | `catchIllegalInstruction = true` |
| `RegFilePlugin` | `SYNC`, `zeroBoot = false` |
| `IntAluPlugin`, `SrcPlugin` | `separatedAddSub = false`, `executeInsertion = true` |
| `FullBarrelShifterPlugin` | |
| `HazardSimplePlugin` | every bypass enabled, nothing pessimistic |
| `MulPlugin` | the pipelined multiplier (execute, memory, write-back) |
| `DivPlugin` | the iterative divider (one bit per cycle), in the memory stage (`MulDivIterativePlugin`) |
| `CsrPlugin` | `CsrPluginConfig.small` with `ucycleAccess` and `uinstretAccess` read-only |
| `BranchPlugin` | `earlyBranch = false`: branches and `jalr` resolve in the **memory** stage (`branchStage = if(earlyBranch) execute else memory`, `BranchPlugin.scala` line 62); `catchAddressMisaligned = true` |

What each prediction mode is, in this commit's `IBusSimplePlugin`:

| Mode | Predictor | Storage |
|------|-----------|---------|
| `STATIC` | in decode: `jal` and backward conditional branches (`imm.b_sext.msb`) predicted taken, a redirect from decode | none |
| `DYNAMIC` | in decode: a 2-bit counter per PC (`historyCache`, indexed by `PC[11:2]`), the same redirect | 2^10 x 2 bits = 2,048 bits |
| `DYNAMIC_TARGET` | in fetch: a direct-mapped BTB, each line a 20-bit tag (`source`), a 2-bit counter (`branchWish`) and a 32-bit target | 2^10 x 54 bits = 55,296 bits (6.75 KiB, above MyCPU's 4 KiB budget) |

(From `src/main/scala/vexriscv/plugin/Fetcher.scala` at the pinned commit, lines 473-620.)

## Generation

```shell
git clone https://github.com/SpinalHDL/VexRiscv && cd VexRiscv
git checkout baf7dc82f855eddaf5b0a20a6802c526f127e38a
cp <ca2026-mycpu>/tools/vexriscv/GenMyCpuBaseline.scala src/main/scala/vexriscv/demo/
for m in STATIC DYNAMIC DYNAMIC_TARGET; do
    sbt "runMain vexriscv.demo.GenMyCpuBaseline $m <ca2026-mycpu>/build/vexriscv"
done
```

Each run writes `build/vexriscv/VexRiscv_<mode>.v`.

## Memory timing (wait-state mapping)

MyCPU's RAM answers a request accepted in cycle `t` in cycle `t + w`, with `w` = `I_WAIT` or
`D_WAIT` (`4-pipeline/src/main/scala/mycpu/pipeline/WaitStates.scala`); with `w = 0` it
answers in the same cycle. VexRiscv's simple buses cannot take an answer in the cycle of the
request: the instruction bus answers one cycle after the command at the earliest
(`busLatencyMin = 1`), and the data bus answers in the memory stage, one cycle after execute
issued the command. Both pipelines are built around their own minimum, which costs them no
bandwidth.

Proposed mapping: **`w` wait states on MyCPU = an answer `1 + w` cycles after the command on
VexRiscv**, that is, both cores with `w` wait states added to their own minimum latency. The
measured runs use `w = 0` on both ports (`I_WAIT=0 D_WAIT=0`); the optional run uses `w = 2`.

Alternative (if the instructor prefers equal absolute latency): MyCPU with `I_WAIT=1 D_WAIT=1`
against VexRiscv with no added wait state.

## Waveform evidence

The instructor asked (reply of 2026-12-16) for waveforms as evidence of the configuration.
`make -C tools/vexriscv wave MODE=<mode> [I_WAIT=W D_WAIT=W]` runs
[`tools/vexriscv/evidence.S`](../tools/vexriscv/evidence.S) with the harness's `+trace=` and writes
`build/vexriscv/wave/<mode>[-i<w>-d<w>].vcd` (every signal of the core; it opens in GTKWave or Surfer),
then [`scripts/vexriscv-wave.py`](../scripts/vexriscv-wave.py) reads it and writes a `.md` report and a
`.png` picture. For `STATIC` the script checks, from the waveform:

| What this document claims | What the waveform must show |
|---------------------------|-----------------------------|
| instruction and data buses answer `1 + W` cycles after the command | every `iBus` and every data read answered exactly `1 + W` cycles after its command |
| `STATIC` predicts `jal` and backward branches in decode, nothing else | `IBusSimplePlugin_predictionJumpInterface_valid` pulses for the backward `bnez` (twice) and the `jal`, and for nothing else |
| the branch unit corrects the rest, in the memory stage | `BranchPlugin_jumpInterface_valid` pulses for the loop exit, the forward taken `bnez` and the `ret`, each while that branch's PC is the memory stage's |
| the divider is iterative | the divider's counter runs for 32 cycles or more |

The results, with the picture, go in the development log.

## Harness

The same ELF files as MyCPU's, built once with one GCC (`results/toolchain.txt`), with the
VexRiscv platform back end in the platform slot of `software/runtime/link.ld`, so the measured
code has the same bytes at the same addresses on both cores (checked with
`riscv-none-elf-objdump -d`, `results/objdump/`). The Verilator 5.054 harness and the platform
back end are still to be written.
