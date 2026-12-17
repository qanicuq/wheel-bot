# Wheel bot paper test

Updated 2026-12-17 · started 2026-12-14 · trading stops 2027-03-12 · simulated fills on real delayed quotes, no real orders

Round 1 (Oct 12 - Dec 11, 2026, $200,000 per book, 35% ticker cap, no dividends counted) final results: round1/STATUS.md

| Book | Value | Return | Worst drawdown | Expectancy per option trade |
|---|---|---|---|---|
| wheel_only | $500,748 | +0.15% | 0.3% | n/a (none closed yet) |
| core_wheel | $502,155 | +0.43% | 1.6% | n/a (none closed yet) |
| hold SPY (benchmark, with dividends) | $503,346 | +0.67% | | |

## Open positions

- wheel_only / SPY: cash, short put 681 exp 2027-01-15 (sold $7.61)
- wheel_only / QQQ: cash, short put 610 exp 2027-01-15 (sold $8.81)
- wheel_only / AAPL: cash
- wheel_only / MSFT: cash, short put 410 exp 2027-01-15 (sold $7.71)
- core_wheel / QQQ: cash, short put 610 exp 2027-01-15 (sold $8.81)
- core_wheel / AAPL: cash
- core_wheel / MSFT: cash, short put 410 exp 2027-01-15 (sold $7.71)

## Today's skips

- wheel_only/AAPL: skipped, IV rank 23%
- core_wheel/AAPL: skipped, IV rank 23%
