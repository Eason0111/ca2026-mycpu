# T3 Q1, measured: where does the timer land?

- My program: `t3timer` (`irqtrap` with `PERIOD = 997` and a `divu` in the loop of `checksum`), [`software/programs/t3timer/main.c`](https://github.com/Eason0111/ca2026-mycpu/blob/66d63064df5f82d378c4a1b93437c16e49f00fcc/software/programs/t3timer/main.c)
- Prediction: [`notes/t3-q1.md`](https://github.com/Eason0111/ca2026-mycpu/blob/84d8751c432b8c700f21bfe897a65f31fc385989/notes/t3-q1.md) (commit [`84d8751`](https://github.com/Eason0111/ca2026-mycpu/commit/84d8751c432b8c700f21bfe897a65f31fc385989), 2026-12-06 16:49)

## Commands

```
cd ~/ca2026-mycpu/3-csr-trap
make sim ELF=../build/sw/mycpu/rv32im_zicsr/t3timer.elf SIM_ARGS="+retire-log=$HOME/hw3-logs/t3-q1.retire" 2>&1 | grep -E "Vsim|checksum|ticks|wfi|mie|^perf|cycles=" | tee ~/hw3-logs/t3-q1-measure.log
awk '/^idle/{c+=$2} /^pc=/{c++} {printf "%d\t%s\n", c, $0}' ~/hw3-logs/t3-q1.retire > ~/hw3-logs/t3-q1.cyc
grep -n -B3 -A1 "trap=[0-9a-f]" ~/hw3-logs/t3-q1.cyc | head -60
```

## Results

The output and the records around each trap (the first column is the cycle of the record):

```
/home/eason/ca2026-mycpu/build/t3/Vsim +elf=../build/sw/mycpu/rv32im_zicsr/t3timer.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=84d8751c432b nonce=0d35c1c29648' +retire-log=/home/eason/hw3-logs/t3-q1.retire
checksum: 4a728c41
ticks: 6
wfi: 2 more ticks, woken at least twice
mie: 00000000, mip.MTIP: 1, bad causes: 0
perf: 6 of 8 ticks landed in the checksum
cycles=142651 instret=37550
```
