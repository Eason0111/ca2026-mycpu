<!-- SPDX-License-Identifier: MIT -->
# VexRiscv Baseline Configuration

> **Status.** Proposed to the instructor on 2026-12-15. He answered on 2026-12-16: "Provide waveform
> as evidence" (the configuration) and "Do measurements in advance" (the memory timing). The waveform
> evidence and the measurements below answer both. Which mapping of the memory timing, and which
> VexRiscv mode, the pass condition uses is his decision (see "Measured results").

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

## Measured results (2026-12-17)

Same ELF files (`rv32im_zicsr`, GCC 15.2.0, `-O2`), Verilator 5.054, `results/` in the repository.
Dhrystone in DMIPS/MHz, DureMark and CoreMark per MHz. `W` is the wait states added to each core's
own minimum: MyCPU answers `W` cycles after the request, VexRiscv `1 + W` cycles after the command.

| Core | Memory: answer after | Dhrystone | DureMark | CoreMark |
|------|----------------------|----------:|---------:|---------:|
| VexRiscv `STATIC` | 1 cycle (`W = 0`) | 0.822 | 14.26 | 2.343 |
| VexRiscv `DYNAMIC` | 1 cycle | 0.829 | 14.79 | 2.395 |
| VexRiscv `DYNAMIC_TARGET` | 1 cycle | 0.873 | 16.03 | 2.573 |
| VexRiscv `STATIC` | 3 cycles (`W = 2`) | 0.301 | 5.48 | 0.938 |
| MyCPU T4 `Forward`, no predictor | same cycle (`W = 0`) | 0.833 | 15.82 | 2.609 |
| MyCPU T4 `EarlyBranch`, no predictor | same cycle | 0.885 | 16.31 | 2.686 |
| MyCPU T4 `Forward`, no predictor | 1 cycle (`I_WAIT=1 D_WAIT=1`) | 0.590 | 11.52 | 2.044 |
| MyCPU T4 `EarlyBranch`, no predictor | 1 cycle | 0.645 | 11.86 | 2.107 |
| MyCPU T4 `Forward`, no predictor | 2 cycles (`W = 2`) | 0.457 | 9.06 | 1.680 |
| MyCPU T4 `EarlyBranch`, no predictor | 2 cycles | 0.507 | 9.31 | 1.734 |

Every row ran to exit 0 with the same retired-instruction counts on both cores (Dhrystone 243,020,
DureMark 921,133, CoreMark 11,528,899 between the markers).

What this means for the pass condition:

- **With the proposed mapping** (`W` added to each core's own minimum, `W = 0`), the unmodified T4
  already exceeds VexRiscv `STATIC` (0.885 against 0.822 DMIPS/MHz on `EarlyBranch`, 0.833 on
  `Forward`), and even `DYNAMIC_TARGET` (0.873). The pass condition, as it stands, needs no predictor.
- **With equal absolute latency** (both answering one cycle after the request: MyCPU `I_WAIT=1
  D_WAIT=1`, the same timing as T5's synchronous RAM), the unmodified T4 reaches 0.645, and a perfect
  predictor (every flush bubble removed, hpm event 5) at most 0.681 on `EarlyBranch` and 0.721 on
  `Forward`: below `STATIC`'s 0.822. In that run T4's Dhrystone loses 96,503 cycles waiting for the
  data memory (hpm event 7) and 43,509 waiting for the instruction memory (event 6, as many as the
  taken branches and jumps), while VexRiscv sends a data request in execute and takes the answer in
  memory, so a one-cycle memory costs its pipeline nothing. The gap there is the memory path, which a branch predictor
  cannot close.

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
| `STATIC` predicts `jal` and backward branches in decode, nothing else | `IBusSimplePlugin_predictionJumpInterface_valid` pulses each of the three times the backward `bnez` is decoded (the third, the loop exit, wrongly) and for the `jal`, and for nothing else |
| the branch unit corrects the rest, in the memory stage | `BranchPlugin_jumpInterface_valid` pulses for the loop exit, the forward taken `bnez` and the `ret`, each while that branch's PC is the memory stage's |
| the divider is iterative | the divider's counter runs for 32 cycles or more |

The results, with the picture, go in the development log.

## Harness

The same ELF files as MyCPU's, built once with one GCC (`results/toolchain.txt`), with the
VexRiscv platform back end in the platform slot of `software/runtime/link.ld`, so the measured
code has the same bytes at the same addresses on both cores (checked with
`riscv-none-elf-objdump -d`, `results/objdump/`). The Verilator 5.054 harness and the platform
back end are still to be written.
