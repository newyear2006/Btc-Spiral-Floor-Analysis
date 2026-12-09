# Bitcoin Halving Spiral Floor

**Data through:** 2026-12-08 (closed UTC day) · **Block:** 979,348
**Source snapshot:** 2026-12-09T07:32:15+00:00

No contact in the interpolated historical series.

## Current metrics

| Metric | Value |
|---|---:|
| BTC price | $47,362.33 |
| Price 210,000 blocks earlier / contact floor | $16,547.64 |
| Current gap | +186.2181% |
| All-time minimum gap | **+34.1577%** |
| Calibrated floor at latest block | $22,199.93 |
| Remaining blocks to next halving | 70,652 |
| Estimated next halving date | 2028-04-08 (est.) |
| Date projection rate (last 90 days) | 145.14 blocks/day |
| Daily prices | 5,988 |
| Evaluated interpolation breakpoints | 9,246 |
| Breakpoints at or below contact | 0 |

## Historical minimum

Block **891,570** (2025-04-08): $76,351.43 vs. $56,911.70 at block 681,570 (2021-05-02 (interp.)).

| Cycle (blocks) | Coverage | Minimum block | Date | Ratio | Gap |
|---|---|---:|---|---:|---:|
| 210,000–420,000 | partial | 339,465 | 2015-01-18 (interp.) | 7.023497× | +602.3497% |
| 420,000–630,000 | complete | 440,531 | 2016-11-25 (interp.) | 3.202709× | +220.2709% |
| 630,000–840,000 | complete | 794,574 | 2023-06-16 (interp.) | 2.093738× | +109.3738% |
| 840,000–1,050,000 | partial | 891,570 | 2025-04-08 | 1.341577× | +34.1577% |

## Conditional floor through next halving

For the interval from the latest observation to block 1,050,000 (inclusive):

| Extremum | Block | Date (UTC) | Contact floor | Calibrated floor |
|---|---:|---|---:|---:|
| Minimum | 979,786 | 2026-12-12 (est.) | $16,524.22 | $22,168.51 |
| Maximum | 1,044,585 | 2028-03-02 (est.) | $73,081.58 | $98,044.56 |
| Next halving | 1,050,000 | 2028-04-08 (est.) | $63,780.10 | $85,565.91 |

### Block checkpoints

| Block | Date (UTC) | Contact floor | Calibrated floor | 10th percentile | Median | 90th percentile |
|---:|---|---:|---:|---:|---:|---:|
| 979,348 | 2026-12-08 | $16,547.64 | $22,199.93 | $27,848.38 | $45,570.99 | $94,270.74 |
| 980,000 | 2026-12-13 (est.) | $16,637.71 | $22,320.76 | $27,999.96 | $45,819.04 | $94,783.86 |
| 990,000 | 2027-02-20 (est.) | $21,089.94 | $28,293.78 | $35,492.73 | $58,080.18 | $120,147.97 |
| 1,000,000 | 2027-04-30 (est.) | $27,130.49 | $36,397.64 | $45,658.50 | $74,715.41 | $154,560.56 |
| 1,010,000 | 2027-07-08 (est.) | $29,940.61 | $40,167.64 | $50,387.72 | $82,454.28 | $170,569.62 |
| 1,020,000 | 2027-09-15 (est.) | $26,940.60 | $36,142.89 | $45,338.93 | $74,192.46 | $153,478.75 |
| 1,030,000 | 2027-11-22 (est.) | $43,925.02 | $58,928.80 | $73,922.39 | $120,966.33 | $250,237.84 |
| 1,040,000 | 2028-01-30 (est.) | $48,102.23 | $64,532.84 | $80,952.30 | $132,470.05 | $274,035.09 |
| 1,050,000 | 2028-04-08 (est.) | $63,780.10 | $85,565.91 | $107,336.93 | $175,645.77 | $363,350.83 |

## Conditional price corridor

Ratios from 139,349 equally weighted block heights in the observed current cycle: 10th percentile **1.682922×**, median **2.753928×**, 90th percentile **5.696931×**. Each factor multiplies the price exactly 210,000 blocks earlier. This is a descriptive scenario range, not an 80% prediction interval. The factors update as new observations arrive.

Date projection: 145.144444 blocks/day, measured over the latest 90 complete daily intervals, anchored to the nominal end of 2026-12-08 UTC at block 979,348. Future dates are estimates and may shift daily.

The date axis shows UTC daily observation dates. Historical dates at sampled heights are as reported by the source; intervening block dates are interpolated, not verified timestamps. Aligned cycles and the spiral keep block phase as their axis; a single calendar axis would be misleading. Their legends show the observed date range of each cycle.

## Halving spiral

![Halving spiral](charts/btc-spiral-floor/spiral.png)

## Aligned cycles

![Aligned cycles](charts/btc-spiral-floor/aligned-cycles.png)

## Historical distance

![Historical distance](charts/btc-spiral-floor/distance.png)

## Cycle minimum gaps

![Cycle minimum gaps](charts/btc-spiral-floor/cycle-minima.png)

## Current cycle and floor curves

![Current cycle and floor curves](charts/btc-spiral-floor/cycle-floor.png)

## Conditional price corridor

![Conditional price corridor](charts/btc-spiral-floor/price-corridor.png)

## Method and limitations

- A revolution is exactly 210,000 blocks, not four calendar years. Prices are interpolated linearly in log USD price between the daily end-of-day block heights; no extrapolation of observed prices.
- Ratio R(h) = P(h) / P(h − 210,000). Gap = (R − 1) × 100%. The union of both curves’ breakpoints and cycle boundaries captures extrema of this continuous piecewise log-linear model. (interp.) marks an interpolated historical date; (est.) marks a projected future date. Daily observations are positioned at the nominal end of their UTC day, not the actual block timestamp. Date estimates are labels only and never enter the price calculations. Completed cycle intervals include their closing boundary.
- Contact floor = previous cycle price. Calibrated floor = previous cycle price × historical minimum ratio. These are conditional scenarios, not guaranteed supports. The latter is fitted in-sample, may decline as new data arrive and is not an out-of-sample forecast. If R ≤ 1, the strict no-contact hypothesis has failed in this model.
- Daily data cannot exclude intraday or individual-block contacts. The source uses miner timestamps for daily block heights.
- Raw input data are not republished here. Data attribution: [Black Almanak – BTC Block Height](https://blackalmanak.com/bitcoin/block-height/); prices from [Coin Metrics Community Data](https://coinmetrics.io/community-data/) (CC BY-NC 4.0). [Source methodology](https://blackalmanak.com/methodology/). Non-commercial use; review source terms before redistribution.

Generated automatically by `btc_spiral_floor_analysis.py`.
