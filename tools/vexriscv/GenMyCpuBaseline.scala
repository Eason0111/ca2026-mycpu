// SPDX-License-Identifier: MIT
// The VexRiscv configuration that MyCPU's branch predictors are compared with (term project,
// docs/vexriscv-config.md). It is VexRiscv's own demo GenFullNoMmuNoCache at the pinned commit,
// with three changes: the branch prediction of the fetch unit is a parameter (STATIC, DYNAMIC or
// DYNAMIC_TARGET), the user counters cycle and instret are readable (the benchmarks read them
// with csrr), and the debug and YAML plugins are left out.
//
// It is compiled inside a VexRiscv clone at the pinned commit (tools/vexriscv/README.md):
//   cp GenMyCpuBaseline.scala <VexRiscv>/src/main/scala/vexriscv/demo/
//   cd <VexRiscv> && sbt "runMain vexriscv.demo.GenMyCpuBaseline STATIC <out dir>"
// which writes <out dir>/VexRiscv_STATIC.v, whose top module is VexRiscv_STATIC.

package vexriscv.demo

import spinal.core._
import vexriscv.{plugin, VexRiscv, VexRiscvConfig}
import vexriscv.plugin._

object GenMyCpuBaseline {
  def cpu(prediction: BranchPrediction) = new VexRiscv(
    config = VexRiscvConfig(
      plugins = List(
        new IBusSimplePlugin(
          resetVector = 0x80000000L,
          cmdForkOnSecondStage = false,
          cmdForkPersistence = false,
          prediction = prediction,
          catchAccessFault = false,
          compressedGen = false
        ),
        new DBusSimplePlugin(
          catchAddressMisaligned = false,
          catchAccessFault = false
        ),
        new DecoderSimplePlugin(
          catchIllegalInstruction = true
        ),
        new RegFilePlugin(
          regFileReadyKind = plugin.SYNC,
          zeroBoot = false
        ),
        new IntAluPlugin,
        new SrcPlugin(
          separatedAddSub = false,
          executeInsertion = true
        ),
        new FullBarrelShifterPlugin,
        new HazardSimplePlugin(
          bypassExecute = true,
          bypassMemory = true,
          bypassWriteBack = true,
          bypassWriteBackBuffer = true,
          pessimisticUseSrc = false,
          pessimisticWriteRegFile = false,
          pessimisticAddressMatch = false
        ),
        new MulPlugin,
        new DivPlugin,
        new CsrPlugin(
          CsrPluginConfig.small.copy(
            ucycleAccess = CsrAccess.READ_ONLY,
            uinstretAccess = CsrAccess.READ_ONLY
          )
        ),
        new BranchPlugin(
          earlyBranch = false,
          catchAddressMisaligned = true
        )
      )
    )
  )

  def main(args: Array[String]): Unit = {
    val modes = Map("STATIC" -> STATIC, "DYNAMIC" -> DYNAMIC, "DYNAMIC_TARGET" -> DYNAMIC_TARGET)
    if (args.length != 2 || !modes.contains(args(0))) {
      System.err.println("usage: GenMyCpuBaseline STATIC|DYNAMIC|DYNAMIC_TARGET <out dir>")
      sys.exit(2)
    }
    val mode = args(0)
    SpinalConfig(targetDirectory = args(1))
      .generateVerilog(cpu(modes(mode)).setDefinitionName(s"VexRiscv_$mode"))
  }
}
