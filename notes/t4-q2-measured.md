# T4 Q2, measured: one hazard, three variants

- My sequence: ALU-load (address), `add a1, t1, t1; lw s0, 0(a1)`
- My program: `t4hazard`, [`software/programs/t4hazard/main.S`](https://github.com/Eason0111/ca2026-mycpu/blob/66d63064df5f82d378c4a1b93437c16e49f00fcc/software/programs/t4hazard/main.S)
- Prediction: [`notes/t4-q2.md`](https://github.com/Eason0111/ca2026-mycpu/blob/1b2aabd808185c85eb4659b4c85e0cc6850b98c3/notes/t4-q2.md) (commit [`1b2aabd`](https://github.com/Eason0111/ca2026-mycpu/commit/1b2aabd808185c85eb4659b4c85e0cc6850b98c3), 2026-12-06 16:07)

## Commands

```
cd ~/ca2026-mycpu/4-pipeline
for v in Stall Forward EarlyBranch; do echo "== $v"; make sim VARIANT=$v ELF=../build/sw/mycpu/rv32im_zicsr/t4hazard.elf SIM_ARGS="+retire-log=$HOME/hw3-logs/t4-q2-$v.retire" 2>&1 | grep -E "Vsim|t4hazard|cycles="; done | tee ~/hw3-logs/t4-q2-measure.log
for v in Stall Forward EarlyBranch; do echo "== $v"; sed -n '3000,3012p' ~/hw3-logs/t4-q2-$v.retire; done
```

## Results

```
== Stall
/home/eason/ca2026-mycpu/build/t4-stall/Vsim +elf=../build/sw/mycpu/rv32im_zicsr/t4hazard.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=1b2aabd80818 nonce=2b201c3ebe99' +retire-log=/home/eason/hw3-logs/t4-q2-Stall.retire
t4hazard: done
cycles=10368 instret=6171
== Forward
/home/eason/ca2026-mycpu/build/t4-forward/Vsim +elf=../build/sw/mycpu/rv32im_zicsr/t4hazard.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=1b2aabd80818 nonce=0b44d9ea5e18' +retire-log=/home/eason/hw3-logs/t4-q2-Forward.retire
t4hazard: done
cycles=8297 instret=6171
== EarlyBranch
/home/eason/ca2026-mycpu/build/t4-earlybranch/Vsim +elf=../build/sw/mycpu/rv32im_zicsr/t4hazard.elf +max-cycles=500000000 +stamp='id=Q36151150 email=(hidden) head=1b2aabd80818 nonce=047745906492' +retire-log=/home/eason/hw3-logs/t4-q2-EarlyBranch.retire
t4hazard: done
cycles=7262 instret=6171
```

Records 3000 to 3012 of the retire log, `Stall`:

```
pc=80000068 inst=fffe8e93 next=8000006c rd=29 val=00000276 mem=- csr=- trap=- halt=0 mip=-
pc=8000006c inst=00000013 next=80000070 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
pc=80000070 inst=00000013 next=80000074 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
pc=80000074 inst=fe0e96e3 next=80000060 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
idle 2
pc=80000060 inst=006305b3 next=80000064 rd=11 val=80001cc0 mem=- csr=- trap=- halt=0 mip=-
idle 2
pc=80000064 inst=0005a403 next=80000068 rd=8 val=00000009 mem=r:80001cc0:4:00000009 csr=- trap=- halt=0 mip=-
pc=80000068 inst=fffe8e93 next=8000006c rd=29 val=00000275 mem=- csr=- trap=- halt=0 mip=-
pc=8000006c inst=00000013 next=80000070 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
pc=80000070 inst=00000013 next=80000074 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
pc=80000074 inst=fe0e96e3 next=80000060 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
idle 2
```

`Forward`:

```
pc=8000006c inst=00000013 next=80000070 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
pc=80000070 inst=00000013 next=80000074 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
pc=80000074 inst=fe0e96e3 next=80000060 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
idle 2
pc=80000060 inst=006305b3 next=80000064 rd=11 val=80001cc0 mem=- csr=- trap=- halt=0 mip=-
pc=80000064 inst=0005a403 next=80000068 rd=8 val=00000009 mem=r:80001cc0:4:00000009 csr=- trap=- halt=0 mip=-
pc=80000068 inst=fffe8e93 next=8000006c rd=29 val=0000023f mem=- csr=- trap=- halt=0 mip=-
pc=8000006c inst=00000013 next=80000070 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
pc=80000070 inst=00000013 next=80000074 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
pc=80000074 inst=fe0e96e3 next=80000060 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
idle 2
pc=80000060 inst=006305b3 next=80000064 rd=11 val=80001cc0 mem=- csr=- trap=- halt=0 mip=-
pc=80000064 inst=0005a403 next=80000068 rd=8 val=00000009 mem=r:80001cc0:4:00000009 csr=- trap=- halt=0 mip=-
```

`EarlyBranch`:

```
pc=80000068 inst=fffe8e93 next=8000006c rd=29 val=00000240 mem=- csr=- trap=- halt=0 mip=-
pc=8000006c inst=00000013 next=80000070 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
pc=80000070 inst=00000013 next=80000074 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
pc=80000074 inst=fe0e96e3 next=80000060 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
idle 1
pc=80000060 inst=006305b3 next=80000064 rd=11 val=80001cc0 mem=- csr=- trap=- halt=0 mip=-
pc=80000064 inst=0005a403 next=80000068 rd=8 val=00000009 mem=r:80001cc0:4:00000009 csr=- trap=- halt=0 mip=-
pc=80000068 inst=fffe8e93 next=8000006c rd=29 val=0000023f mem=- csr=- trap=- halt=0 mip=-
pc=8000006c inst=00000013 next=80000070 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
pc=80000070 inst=00000013 next=80000074 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
pc=80000074 inst=fe0e96e3 next=80000060 rd=0 val=00000000 mem=- csr=- trap=- halt=0 mip=-
idle 1
pc=80000060 inst=006305b3 next=80000064 rd=11 val=80001cc0 mem=- csr=- trap=- halt=0 mip=-
```
