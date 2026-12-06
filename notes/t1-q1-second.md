# T1 Q1 prediction for a second divider
- Second divider: UART_DIVIDER = 1
- From the first measurement (divider 8): cycles = instret = 41658, SimCtrl console 33624, so 8034 more
- Prediction: cycles = instret ≈ 36900 (about 36600–37200), ~3300 more than SimCtrl console (and ~4750 fewer than divider 8); zero FIFO waiting.
- Derivation:
  - The 8034 extra cycles at divider 8 split into two parts:
    1. Fixed per-byte overhead of `uart_putc` / `uart_status` (independent of divider): ~14 extra instructions per byte × 232 bytes ≈ 3250 cycles.
    2. Polling wait when the 8-entry TX FIFO is full (depends on divider): ~8034 − 3250 ≈ 4780 cycles at divider 8 (80 cycles/byte).
  - With `UART_DIVIDER = 1`, each byte takes only 10 × 1 = 10 cycles to transmit. Because even the tightest `puts` + `uart_putc` + `uart_status` path takes more than 10 cycles per character, the UART drains faster than the core can write, so the TX FIFO never fills and polling wait drops to 0.
  - Only the fixed overhead remains: `cycles = instret ≈ 33624 + ~3250 ≈ 36900` (CPI is still 1, so `cycles == instret`).
