# Wheel bot paper test

Updated 2026-12-07 · started 2026-10-12 · trading stops 2026-12-11 · simulated fills on real delayed quotes, no real orders

| Book | Value | Return | Worst drawdown | Expectancy per option trade |
|---|---|---|---|---|
| wheel_only | $196,945 | -1.53% | 3.3% | $-2,714.47 (2 closed) |
| core_wheel | $188,880 | -5.56% | 7.5% | $-5,944.65 (1 closed) |
| hold SPY (benchmark) | $185,434 | -7.28% | | |

## Open positions

- wheel_only / SPY: cash
- wheel_only / QQQ: 100 sh, short call 688 exp 2026-12-24 (sold $4.25)
- wheel_only / AAPL: cash, short put 340 exp 2026-12-31 (sold $3.80)
- wheel_only / MSFT: cash, short put 425 exp 2027-01-08 (sold $7.35)
- core_wheel / QQQ: 100 sh, short call 688 exp 2026-12-24 (sold $4.25)
- core_wheel / AAPL: cash
- core_wheel / MSFT: cash

## Today's skips

- wheel_only/SPY: not enough free cash for $69,500
- core_wheel/AAPL: not enough free cash for $33,000
- core_wheel/MSFT: not enough free cash for $42,500
