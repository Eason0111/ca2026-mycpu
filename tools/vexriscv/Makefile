# SPDX-License-Identifier: MIT
# The VexRiscv baseline of the term project (docs/vexriscv-config.md): its RTL, its Verilator
# model and its benchmark rows, from the same ELF files as MyCPU's (PLATFORM=vexriscv).
#
#   make fetch          clone VexRiscv at the pinned commit into externals/VexRiscv
#   make rtl            generate build/vexriscv/VexRiscv_<MODE>.v (sbt, in the clone)
#   make model          build build/vexriscv/<mode>/Vsim (Verilator)
#   make software       the ELF files: rv32im_zicsr, PLATFORM=vexriscv (and QR_GF=bitwise)
#   make sim ELF=<file> run one program
#   make bench          Dhrystone, DureMark, CoreMark and the QR encoder on <MODE>
#                       -> build/bench/vexriscv-parts/<mode>[-i<w>-d<w>].csv
#   make bench-all      every MODE -> build/bench/vexriscv.csv (I_WAIT and D_WAIT as for bench)
#   make results        bench-all at I_WAIT=0 D_WAIT=0, then results/vexriscv/<MODE>.csv
#                       (Dhrystone, DureMark and CoreMark, with the mispredictions of the same
#                       runs) and results/console/VexRiscv/<MODE>/ (term project Section 1.4)
#   make mispredicts    the misprediction count of each mode between the markers, from the
#                       harness (docs/vexriscv-config.md), for Dhrystone, DureMark and CoreMark
#   make wave           the waveform of evidence.S on <MODE> and what it shows
#                       -> build/vexriscv/wave/<mode>[-i<w>-d<w>].{vcd,md,png}
#
# MODE=STATIC (the default), DYNAMIC or DYNAMIC_TARGET. I_WAIT and D_WAIT (default 0): the wait
# states added to VexRiscv's one-cycle minimum on each bus (the mapping of
# docs/vexriscv-config.md).

ROOT      := $(abspath ../..)
BUILD     ?= $(ROOT)/build
RISCV     ?= $(HOME)/riscv/toolchain
VERILATOR ?= verilator
SBT       ?= sbt
ARCH      := rv32im_zicsr

VEXRISCV_URL    ?= https://github.com/SpinalHDL/VexRiscv
VEXRISCV_COMMIT := baf7dc82f855eddaf5b0a20a6802c526f127e38a
VEXRISCV_DIR    ?= $(ROOT)/externals/VexRiscv

MODES  := STATIC DYNAMIC DYNAMIC_TARGET
MODE   ?= STATIC
I_WAIT ?= 0
D_WAIT ?= 0
ifneq ($(words $(MODE))$(filter-out $(MODES),$(MODE)),1)
$(error MODE must be one of: $(MODES); not '$(MODE)')
endif
mode      = $(shell echo $(1) | tr A-Z_ a-z-)
WAITS     := $(if $(filter-out 0,$(I_WAIT) $(D_WAIT)),-i$(I_WAIT)-d$(D_WAIT))
OUT       := $(BUILD)/vexriscv
RTL        = $(OUT)/VexRiscv_$(1).v
MODEL_DIR  = $(OUT)/$(call mode,$(1))
SW         := $(BUILD)/sw/vexriscv/$(ARCH)
SW_BITWISE := $(BUILD)/sw-qr-bitwise-vexriscv
BENCH_PART  = $(BUILD)/bench/vexriscv-parts/$(call mode,$(1))$(WAITS).csv

.PHONY: fetch rtl model software sim bench bench-all results mispredicts wave clean
fetch:
	@$(ROOT)/scripts/fetch-repo.sh $(VEXRISCV_URL) $(VEXRISCV_COMMIT) $(VEXRISCV_DIR)

rtl: $(call RTL,$(MODE))
$(OUT)/VexRiscv_%.v: GenMyCpuBaseline.scala | fetch
	@mkdir -p $(OUT)
	cp GenMyCpuBaseline.scala $(VEXRISCV_DIR)/src/main/scala/vexriscv/demo/
	cd $(VEXRISCV_DIR) && $(SBT) "runMain vexriscv.demo.GenMyCpuBaseline $* $(OUT)"
	@test -f $@

model: $(call MODEL_DIR,$(MODE))/Vsim
$(OUT)/%/Vsim: sim_main.cpp vexriscv.vlt $(ROOT)/sim/elf.cpp $(ROOT)/sim/elf.h
	@$(MAKE) --no-print-directory $(OUT)/VexRiscv_$$(echo $* | tr a-z- A-Z_).v
	@mkdir -p $(OUT)/$*/obj
	m=$$(echo $* | tr a-z- A-Z_); \
	$(VERILATOR) --cc --exe --build -j 0 -O3 --x-assign fast --x-initial fast --noassert --trace \
	    vexriscv.vlt --top-module VexRiscv_$$m --prefix Vcore -Mdir $(OUT)/$*/obj -o ../Vsim \
	    -CFLAGS "-O2 -I$(ROOT)/sim -DVEX_TOP=VexRiscv_$$m" \
	    $(OUT)/VexRiscv_$$m.v sim_main.cpp $(ROOT)/sim/elf.cpp

software:
	@$(MAKE) --no-print-directory -C $(ROOT)/software all PLATFORM=vexriscv ARCH=$(ARCH) BUILD=$(BUILD)
	@$(MAKE) --no-print-directory -C $(ROOT)/software qrcode PLATFORM=vexriscv ARCH=$(ARCH) QR_GF=bitwise \
	    BUILD=$(SW_BITWISE)

# the harness with this run's wait states, as one program for bench-run.sh
WRAPPER = $(call MODEL_DIR,$(MODE))/Vsim$(WAITS)
$(call MODEL_DIR,$(MODE))/Vsim-i%: $(call MODEL_DIR,$(MODE))/Vsim
	@printf '#!/bin/sh\nexec "%s" +i-wait=$(I_WAIT) +d-wait=$(D_WAIT) "$$@"\n' $< > $@ && chmod +x $@

ELF ?=
sim: model software
	$(call MODEL_DIR,$(MODE))/Vsim +elf=$(ELF) +i-wait=$(I_WAIT) +d-wait=$(D_WAIT) $(SIM_ARGS)

bench: model software $(WRAPPER)
	@BENCH_HPM=0 BENCH_CONSOLE=$(BUILD)/bench/console/VexRiscv/$(MODE)$(WAITS) $(ROOT)/scripts/bench-run.sh $(WRAPPER) $(SW) $(SW_BITWISE)/sw/vexriscv/$(ARCH) \
	    VexRiscv $(MODE)$(if $(WAITS),+i$(I_WAIT)+d$(D_WAIT)) $(ARCH) $(call BENCH_PART,$(MODE))

bench-all:
	@for m in $(MODES); do $(MAKE) --no-print-directory bench MODE=$$m || exit 1; done
	@{ head -n 1 $(call BENCH_PART,STATIC) && \
	   $(foreach m,$(MODES),tail -n +2 $(call BENCH_PART,$(m)) &&) true; } > $(BUILD)/bench/vexriscv.csv
	@echo "bench-all: wrote $(BUILD)/bench/vexriscv.csv"

# Section 1.4: the baseline rows, at the wait states of the baseline run (0 on both buses)
RESULTS ?= $(ROOT)/results/vexriscv
results:
	@test -z "$(WAITS)" || { echo "results: the baseline runs at I_WAIT=0 D_WAIT=0"; exit 1; }
	@$(MAKE) --no-print-directory bench-all
	python3 results.py --csv $(BUILD)/bench/vexriscv.csv --console $(BUILD)/bench/console/VexRiscv \
	    --out $(RESULTS)
	python3 $(ROOT)/scripts/term-results.py console --build $(BUILD) --results $(abspath $(RESULTS)/..) \
	    --core VexRiscv --config $(MODES)

# the harness's misprediction counts (sim_main.cpp): one "mispredict region=1 ..." line per run
mispredicts: software
	@for m in $(MODES); do \
	    $(MAKE) --no-print-directory model MODE=$$m || exit 1; \
	    for b in dhrystone duremark coremark; do \
	        printf '%s %s: ' $$m $$b; \
	        $(OUT)/$$(echo $$m | tr A-Z_ a-z-)/Vsim +elf=$(SW)/$$b.elf +i-wait=$(I_WAIT) +d-wait=$(D_WAIT) \
	            2>&1 >/dev/null | grep '^mispredict region=' || exit 1; \
	    done; \
	done

# the waveform evidence of docs/vexriscv-config.md: evidence.S, traced, then read by
# scripts/vexriscv-wave.py (a Markdown report, its checks for STATIC, and a picture if matplotlib is
# installed); the VCD opens in GTKWave or Surfer as well
OBJDUMP  := $(RISCV)/bin/riscv-none-elf-objdump
EVIDENCE := $(OUT)/evidence.elf
WAVE      = $(OUT)/wave/$(call mode,$(MODE))$(WAITS)
$(EVIDENCE): evidence.S
	@mkdir -p $(OUT)
	$(RISCV)/bin/riscv-none-elf-gcc -march=rv32im_zicsr -mabi=ilp32 -nostdlib -nostartfiles \
	    -Wl,-N -Wl,--no-warn-rwx-segments -Wl,-Ttext=0x80000000 -Wl,-e,_start -Wl,--build-id=none $< -o $@

wave: model $(EVIDENCE)
	@mkdir -p $(OUT)/wave
	$(call MODEL_DIR,$(MODE))/Vsim +elf=$(EVIDENCE) +i-wait=$(I_WAIT) +d-wait=$(D_WAIT) +trace=$(WAVE).vcd
	python3 $(ROOT)/scripts/vexriscv-wave.py --vcd $(WAVE).vcd --elf $(EVIDENCE) --objdump $(OBJDUMP) \
	    --mode $(MODE) --i-wait $(I_WAIT) --d-wait $(D_WAIT) --md $(WAVE).md --png $(WAVE).png

clean:
	rm -rf $(OUT) $(BUILD)/bench/vexriscv-parts $(BUILD)/bench/vexriscv.csv $(SW_BITWISE)
