# Wheel bot paper test

Updated 2026-12-08 · started 2026-10-12 · trading stops 2026-12-11 · simulated fills on real delayed quotes, no real orders

| Book | Value | Return | Worst drawdown | Expectancy per option trade |
|---|---|---|---|---|
| wheel_only | $197,328 | -1.34% | 3.3% | $-1,737.33 (3 closed) |
| core_wheel | $188,776 | -5.61% | 7.5% | $-2,863.85 (2 closed) |
| hold SPY (benchmark) | $185,074 | -7.46% | | |

## Open positions

- wheel_only / SPY: cash
- wheel_only / QQQ: 100 sh, short call 690 exp 2027-01-15 (sold $5.96)
- wheel_only / AAPL: cash, short put 340 exp 2026-12-31 (sold $3.80)
- wheel_only / MSFT: cash, short put 425 exp 2027-01-08 (sold $7.35)
- core_wheel / QQQ: 100 sh, short call 690 exp 2027-01-15 (sold $5.96)
- core_wheel / AAPL: cash
- core_wheel / MSFT: cash

## Today's skips

- wheel_only/SPY: not enough free cash for $69,000
- core_wheel/AAPL: not enough free cash for $33,000
- core_wheel/MSFT: not enough free cash for $43,500
