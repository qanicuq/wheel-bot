# Wheel bot paper test

Updated 2026-12-04 · started 2026-10-12 · trading stops 2026-12-11 · simulated fills on real delayed quotes, no real orders

| Book | Value | Return | Worst drawdown | Expectancy per option trade |
|---|---|---|---|---|
| wheel_only | $197,902 | -1.05% | 3.3% | $-2,714.47 (2 closed) |
| core_wheel | $190,970 | -4.52% | 7.5% | $-5,944.65 (1 closed) |
| hold SPY (benchmark) | $187,669 | -6.17% | | |

## Open positions

- wheel_only / SPY: cash
- wheel_only / QQQ: 100 sh, short call 688 exp 2026-12-24 (sold $4.25)
- wheel_only / AAPL: cash, short put 340 exp 2026-12-31 (sold $3.80)
- wheel_only / MSFT: cash
- core_wheel / QQQ: 100 sh, short call 688 exp 2026-12-24 (sold $4.25)
- core_wheel / AAPL: cash
- core_wheel / MSFT: cash

## Today's skips

- wheel_only/SPY: not enough free cash for $70,500
- wheel_only/MSFT: skipped, crash filter
- core_wheel/AAPL: not enough free cash for $33,000
- core_wheel/MSFT: skipped, crash filter
