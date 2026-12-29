# Wheel bot paper test

Updated 2026-12-29 · started 2026-12-14 · trading stops 2027-03-12 · simulated fills on real delayed quotes, no real orders

Round 1 (Oct 12 - Dec 11, 2026, $200,000 per book, 35% ticker cap, no dividends counted) final results: round1/STATUS.md

| Book | Value | Return | Worst drawdown | Expectancy per option trade |
|---|---|---|---|---|
| wheel_only | $503,299 | +0.66% | 0.3% | $454.87 (6 closed) |
| core_wheel | $512,911 | +2.58% | 1.6% | $456.20 (4 closed) |
| hold SPY (benchmark, with dividends) | $521,554 | +4.31% | | |

## Open positions

- wheel_only / SPY: cash, short put 722 exp 2027-01-29 (sold $5.69)
- wheel_only / QQQ: cash, short put 658 exp 2027-01-29 (sold $7.07)
- wheel_only / AAPL: cash
- wheel_only / MSFT: cash, short put 440 exp 2027-01-22 (sold $6.42)
- core_wheel / QQQ: cash, short put 658 exp 2027-01-29 (sold $7.07)
- core_wheel / AAPL: cash
- core_wheel / MSFT: cash, short put 440 exp 2027-01-22 (sold $6.42)

## Today's skips

- wheel_only/AAPL: skipped, earnings 2027-02-04 is before expiration 2027-02-05
- core_wheel/AAPL: skipped, earnings 2027-02-04 is before expiration 2027-02-05
