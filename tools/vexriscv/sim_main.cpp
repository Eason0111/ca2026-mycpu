// SPDX-License-Identifier: MIT
// Verilator harness for the VexRiscv baseline of the term project
// (docs/vexriscv-config.md). It runs the ELF files of `make -C software
// PLATFORM=vexriscv` and reports like MyCPU's harness (sim/main.cpp), so
// scripts/bench-run.sh can run both:
//
//   Vsim +elf=<file> [+max-cycles=N] [+i-wait=W] [+d-wait=W] [+marks]
//        [+trace=<file.vcd> [+trace-start=N] [+trace-cycles=N]]
//
// Memory: 4 MiB of RAM at 0x80000000 (software/runtime/link.ld), loaded from
// the ELF, and SimCtrl at 0x10001000 (software/runtime/include/mmio.h): PUTC
// (0x04) prints a byte on stdout, a write to INSTRET_LO/HI (0x10/0x14) gives
// the retired-instruction count (the platform back end writes it with csrr
// before it exits), MARK (0x18) notes a benchmark marker, and EXIT (0x00) ends
// the run with the code written.
//
// Timing: both buses take one command per cycle (cmd.ready is always 1) and
// answer in order, at most one answer per cycle per bus. A command accepted in
// cycle t is answered in cycle t + 1 + W, W being +i-wait or +d-wait (default
// 0): one cycle is the minimum of VexRiscv's simple buses, and W the wait
// states added to it, as MyCPU's I_WAIT and D_WAIT add W to its own minimum
// (the mapping of docs/vexriscv-config.md). A read reads the RAM, and a write
// writes it, in the cycle the command is accepted, so the accesses happen in
// program order.
//
// Waveform: +trace=<file.vcd> writes every signal of the core (VCD) for the
// cycles from +trace-start (default 0) on, at most +trace-cycles of them
// (default 100000). Cycle c is dumped at time 2c, with the inputs of that cycle
// applied and clk low (what the rising edge samples), and at time 2c + 1, after
// the edge.
//
// Mispredictions (docs/vexriscv-config.md, "Predictor size and
// mispredictions"): a wrong prediction of a conditional branch, jal or jalr is
// corrected by BranchPlugin's jumpInterface, in the memory stage (earlyBranch =
// false); the harness counts one misprediction in each cycle in which
// jumpInterface is valid and the memory stage fires (moves its instruction on).
// For each region from a MARK 1 (bench_mark_start) to the next MARK 2
// (bench_mark_stop) it prints "mispredict region=<k> cycles=<c> instret=<i>
// mispredicts=<m>" on stderr, the counts of that region (instret from the core's
// minstret register, read when the harness sees each MARK write).
//
// Exit codes: the code written to EXIT; 124 when +max-cycles is reached; 2 for
// bad arguments, an unreadable ELF, or an access outside RAM and SimCtrl
// (reported with its address). On exit it prints "cycles=<n> instret=<m>" on
// stderr: the cycles from the end of reset to the cycle of the EXIT write, and
// the count the program wrote to INSTRET; then "mispredicts=<n>", the count of
// the whole run.

#include <cinttypes>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <memory>
#include <string>
#include <vector>

#include "Vcore.h"
#include "elf.h"
#include "verilated.h"
#include "verilated_vcd_c.h"

// VEX_TOP is the top module, VexRiscv_<MODE> (from the Makefile). The signals
// that vexriscv.vlt makes public are members of its class, Vcore_<VEX_TOP>,
// which the model reaches as its member <VEX_TOP>.
#define VEX_STR2(x) #x
#define VEX_STR(x) VEX_STR2(x)
#define VEX_CAT2(a, b) a##b
#define VEX_CAT(a, b) VEX_CAT2(a, b)
#include VEX_STR(VEX_CAT(Vcore_, VEX_TOP).h)
#define VEX_SIGNAL(model, signal) ((model)->VEX_TOP->signal)

namespace
{

constexpr uint32_t kRamBase = 0x80000000u;
constexpr uint32_t kRamBytes = 4u << 20;
constexpr uint32_t kSimCtrl = 0x10001000u;
constexpr uint32_t kExit = 0x00, kPutc = 0x04, kInstretLo = 0x10,
                   kInstretHi = 0x14, kMark = 0x18;

struct Answer {
    uint64_t due;   // the cycle in which it is answered
    uint32_t data;  // the instruction or the read data
};

struct Harness {
    std::vector<uint8_t> ram = std::vector<uint8_t>(kRamBytes, 0);
    std::deque<Answer> ibus, dbus;
    uint64_t cycle = 0;
    uint32_t instret_lo = 0, instret_hi = 0;
    bool exited = false, marks = false;
    // the misprediction counter, and its values at the last MARK 1
    uint64_t mispredicts = 0, minstret = 0;
    uint64_t mark_cycle = 0, mark_minstret = 0, mark_mispredicts = 0;
    bool in_region = false;
    unsigned regions = 0;
    int exit_code = 0;
    bool fault = false;

    bool in_ram(uint32_t a) const { return a - kRamBase < kRamBytes; }

    uint32_t read32(uint32_t a)
    {
        if (!in_ram(a & ~3u)) {
            std::fprintf(
                stderr,
                "vexriscv-sim: read of 0x%08x outside RAM in cycle %" PRIu64
                "\n",
                a, cycle);
            fault = true;
            return 0;
        }
        uint32_t o = (a & ~3u) - kRamBase, v;
        std::memcpy(&v, &ram[o], 4);
        return v;
    }

    void write(uint32_t a, uint32_t data, uint32_t mask)
    {
        if ((a & ~0xfffu) == kSimCtrl) {
            switch (a & 0xfffu) {
            case kExit:
                exited = true;
                exit_code = data & 0xff;
                break;
            case kPutc:
                std::putchar(static_cast<int>(data & 0xff));
                break;
            case kInstretLo:
                instret_lo = data;
                break;
            case kInstretHi:
                instret_hi = data;
                break;
            case kMark:
                if (marks)
                    std::fprintf(stderr, "mark %u cycle=%" PRIu64 "\n", data,
                                 cycle);
                if (data == 1) {
                    in_region = true;
                    mark_cycle = cycle;
                    mark_minstret = minstret;
                    mark_mispredicts = mispredicts;
                } else if (data == 2 && in_region) {
                    in_region = false;
                    std::fprintf(stderr,
                                 "mispredict region=%u cycles=%" PRIu64
                                 " instret=%" PRIu64 " mispredicts=%" PRIu64
                                 "\n",
                                 ++regions, cycle - mark_cycle,
                                 minstret - mark_minstret,
                                 mispredicts - mark_mispredicts);
                }
                break;
            default:
                std::fprintf(stderr, "vexriscv-sim: write to SimCtrl+0x%03x\n",
                             a & 0xfffu);
                fault = true;
            }
            return;
        }
        if (!in_ram(a & ~3u)) {
            std::fprintf(
                stderr,
                "vexriscv-sim: write of 0x%08x outside RAM in cycle %" PRIu64
                "\n",
                a, cycle);
            fault = true;
            return;
        }
        uint32_t o = (a & ~3u) - kRamBase;
        for (int b = 0; b < 4; b++)
            if (mask & (1u << b))
                ram[o + b] = static_cast<uint8_t>(data >> (8 * b));
    }
};

const char *value_of(const char *arg, const char *name)
{
    size_t n = std::strlen(name);
    return std::strncmp(arg, name, n) == 0 && arg[n] == '=' ? arg + n + 1
                                                            : nullptr;
}

bool parse_u64(const char *s, uint64_t *out)
{
    char *end = nullptr;
    unsigned long long v = std::strtoull(s, &end, 10);
    if (!*s || *end)
        return false;
    *out = v;
    return true;
}

}  // namespace

int main(int argc, char **argv)
{
    Verilated::commandArgs(argc, argv);
    std::string elf, trace;
    uint64_t max_cycles = 2000000000ull, i_wait = 0, d_wait = 0;
    uint64_t trace_start = 0, trace_cycles = 100000;
    Harness h;
    for (int i = 1; i < argc; i++) {
        const char *v;
        if ((v = value_of(argv[i], "+elf")))
            elf = v;
        else if ((v = value_of(argv[i], "+max-cycles")) &&
                 parse_u64(v, &max_cycles))
            ;
        else if ((v = value_of(argv[i], "+i-wait")) && parse_u64(v, &i_wait) &&
                 i_wait < 64)
            ;
        else if ((v = value_of(argv[i], "+d-wait")) && parse_u64(v, &d_wait) &&
                 d_wait < 64)
            ;
        else if ((v = value_of(argv[i], "+trace")) && *v)
            trace = v;
        else if ((v = value_of(argv[i], "+trace-start")) &&
                 parse_u64(v, &trace_start))
            ;
        else if ((v = value_of(argv[i], "+trace-cycles")) &&
                 parse_u64(v, &trace_cycles))
            ;
        else if (std::strcmp(argv[i], "+marks") == 0)
            h.marks = true;
        else if (std::strncmp(argv[i], "+verilator+", 11) != 0) {
            std::fprintf(stderr, "vexriscv-sim: bad argument '%s'\n", argv[i]);
            return 2;
        }
    }
    if (elf.empty()) {
        std::fprintf(stderr, "vexriscv-sim: missing +elf=<file>\n");
        return 2;
    }
    ElfImage image;
    std::string error;
    if (!elf_read(elf, kRamBase, kRamBytes, &image, &error)) {
        std::fprintf(stderr, "vexriscv-sim: %s: %s\n", elf.c_str(),
                     error.c_str());
        return 2;
    }
    if (image.entry != kRamBase) {
        std::fprintf(
            stderr,
            "vexriscv-sim: %s: entry 0x%08x, but VexRiscv resets to 0x%08x\n",
            elf.c_str(), image.entry, kRamBase);
        return 2;
    }
    for (const ElfSegment &s : image.segments)
        std::memcpy(&h.ram[s.addr - kRamBase], s.data.data(), s.data.size());

    auto ctx = std::make_unique<VerilatedContext>();
    ctx->traceEverOn(true);
    auto top = std::make_unique<Vcore>(ctx.get());
    std::unique_ptr<VerilatedVcdC> vcd;
    if (!trace.empty()) {
        vcd = std::make_unique<VerilatedVcdC>();
        top->trace(vcd.get(), 99);
        vcd->open(trace.c_str());
        if (!vcd->isOpen()) {
            std::fprintf(stderr, "vexriscv-sim: cannot write %s\n",
                         trace.c_str());
            return 2;
        }
    }
    auto dump = [&](uint64_t time) {
        if (vcd && h.cycle >= trace_start &&
            h.cycle - trace_start < trace_cycles)
            vcd->dump(time);
    };
    top->timerInterrupt = 0;
    top->externalInterrupt = 0;
    top->softwareInterrupt = 0;
    top->iBus_cmd_ready = 1;
    top->dBus_cmd_ready = 1;
    top->iBus_rsp_valid = 0;
    top->dBus_rsp_ready = 0;
    top->iBus_rsp_payload_error = 0;
    top->dBus_rsp_error = 0;

    // reset: eight cycles with reset high
    top->reset = 1;
    for (int i = 0; i < 8; i++) {
        top->clk = 0;
        top->eval();
        top->clk = 1;
        top->eval();
    }
    top->reset = 0;

    while (!h.exited) {
        if (h.cycle >= max_cycles) {
            std::fflush(stdout);
            std::fprintf(stderr,
                         "vexriscv-sim: +max-cycles=%" PRIu64 " reached\n",
                         max_cycles);
            return 124;
        }
        // the answers due in this cycle, one per bus
        top->clk = 0;
        bool irsp = !h.ibus.empty() && h.ibus.front().due <= h.cycle;
        bool drsp = !h.dbus.empty() && h.dbus.front().due <= h.cycle;
        top->iBus_rsp_valid = irsp;
        top->iBus_rsp_payload_inst = irsp ? h.ibus.front().data : 0;
        top->dBus_rsp_ready = drsp;
        top->dBus_rsp_data = drsp ? h.dbus.front().data : 0;
        top->eval();
        dump(2 * h.cycle);
        h.minstret = VEX_SIGNAL(top, CsrPlugin_minstret);
        if (VEX_SIGNAL(top, BranchPlugin_jumpInterface_valid) &&
            VEX_SIGNAL(top, memory_arbitration_isFiring))
            h.mispredicts++;

        // the commands of this cycle (cmd.ready is 1, so a valid command is
        // accepted)
        if (top->iBus_cmd_valid)
            h.ibus.push_back(
                {h.cycle + 1 + i_wait, h.read32(top->iBus_cmd_payload_pc)});
        if (top->dBus_cmd_valid) {
            uint32_t a = top->dBus_cmd_payload_address;
            if (top->dBus_cmd_payload_wr)
                h.write(a, top->dBus_cmd_payload_data,
                        top->dBus_cmd_payload_mask);
            else
                h.dbus.push_back(
                    {h.cycle + 1 + d_wait,
                     (a & ~0xfffu) == kSimCtrl ? 0u : h.read32(a)});
        }
        if (irsp)
            h.ibus.pop_front();
        if (drsp)
            h.dbus.pop_front();
        if (h.fault) {
            std::fflush(stdout);
            return 2;
        }

        top->clk = 1;
        top->eval();
        dump(2 * h.cycle + 1);
        if (!h.exited)
            h.cycle++;
    }
    top->final();
    if (vcd)
        vcd->close();
    std::fflush(stdout);
    uint64_t instret =
        (static_cast<uint64_t>(h.instret_hi) << 32) | h.instret_lo;
    std::fprintf(stderr, "cycles=%" PRIu64 " instret=%" PRIu64 "\n",
                 h.cycle + 1, instret);
    std::fprintf(stderr, "mispredicts=%" PRIu64 "\n", h.mispredicts);
    return h.exit_code;
}
