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
| Daily prices | 5,988 |
| Evaluated interpolation breakpoints | 9,246 |
| Breakpoints at or below contact | 0 |

## Historical minimum

Block **891,570** (2025-04-08): $76,351.43 vs. $56,911.70 at block 681,570 (2021-05-02 (~)).

| Cycle (blocks) | Coverage | Minimum block | Date | Ratio | Gap |
|---|---|---:|---|---:|---:|
| 210,000–420,000 | partial | 339,465 | 2015-01-17 (~) | 7.023497× | +602.3497% |
| 420,000–630,000 | complete | 440,531 | 2016-11-25 (~) | 3.202709× | +220.2709% |
| 630,000–840,000 | complete | 794,574 | 2023-06-15 (~) | 2.093738× | +109.3738% |
| 840,000–1,050,000 | partial | 891,570 | 2025-04-08 | 1.341577× | +34.1577% |

## Conditional floor through next halving

For the interval from the latest observation to block 1,050,000 (inclusive):

| Extremum | Block | Contact floor | Calibrated floor |
|---|---:|---:|---:|
| Minimum | 979,786 | $16,524.22 | $22,168.51 |
| Maximum | 1,044,585 | $73,081.58 | $98,044.56 |
| Next halving | 1,050,000 | $63,780.10 | $85,565.91 |

### Block checkpoints

| Block | Contact floor | Calibrated floor |
|---|---:|---:|
| 979,348 | $16,547.64 | $22,199.93 |
| 980,000 | $16,637.71 | $22,320.76 |
| 990,000 | $21,089.94 | $28,293.78 |
| 1,000,000 | $27,130.49 | $36,397.64 |
| 1,010,000 | $29,940.61 | $40,167.64 |
| 1,020,000 | $26,940.60 | $36,142.89 |
| 1,030,000 | $43,925.02 | $58,928.80 |
| 1,040,000 | $48,102.23 | $64,532.84 |
| 1,050,000 | $63,780.10 | $85,565.91 |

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

## Method and limitations

- A revolution is exactly 210,000 blocks, not four calendar years. Prices are interpolated linearly in log USD price between the daily end-of-day block heights; no extrapolation of observed prices.
- Ratio R(h) = P(h) / P(h − 210,000). Gap = (R − 1) × 100%. The union of both curves’ breakpoints and cycle boundaries captures extrema of this continuous piecewise log-linear model. (~) marks an approximate date. Completed cycle intervals include their closing boundary.
- Contact floor = previous cycle price. Calibrated floor = previous cycle price × historical minimum ratio. These are conditional scenarios, not guaranteed supports. The latter is fitted in-sample, may decline as new data arrive and is not an out-of-sample forecast. If R ≤ 1, the strict no-contact hypothesis has failed in this model.
- Daily data cannot exclude intraday or individual-block contacts. The source uses miner timestamps for daily block heights.
- Raw input data are not republished here. Data attribution: [Black Almanak – BTC Block Height](https://blackalmanak.com/bitcoin/block-height/); prices from [Coin Metrics Community Data](https://coinmetrics.io/community-data/) (CC BY-NC 4.0). [Source methodology](https://blackalmanak.com/methodology/). Non-commercial use; review source terms before redistribution.

Generated automatically by `btc_spiral_floor_analysis.py`.
