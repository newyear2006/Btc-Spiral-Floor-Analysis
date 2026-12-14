# Bitcoin Halving Spiral Floor

**Data through:** 2026-12-12 (closed UTC day) · **Block:** 979,888
**Source snapshot:** 2026-12-13T07:33:07+00:00

No contact in the interpolated historical series.

## Current metrics

| Metric | Value |
|---|---:|
| BTC price | $47,567.58 |
| Price 210,000 blocks earlier / contact floor | $16,578.48 |
| Current gap | +186.9236% |
| All-time minimum gap | **+34.1577%** |
| Minimum log-gap | **0.127616** |
| Calibrated floor at latest block | $22,241.31 |
| Remaining blocks to next halving | 70,112 |
| Estimated next halving date | 2028-04-11 (est.) |
| Date projection rate (last 90 days) | 144.44 blocks/day |
| Daily prices | 5,992 |
| Evaluated interpolation breakpoints | 9,253 |
| Breakpoints at or below contact | 0 |

## Research hypothesis A: asymptotic convergence

Working thesis: successive Bitcoin spiral turns approach each other on a logarithmic scale. The relevant observable is `log10(P(h) / P(h − 210,000))`. A value of 0 means exact contact; positive values mean separation.

| Cycle (blocks) | Coverage | Minimum block | Date | Min ratio | Min log-gap | Gap |
|---|---|---:|---|---:|---:|---:|
| 210,000–420,000 | partial | 339,465 | 2015-01-18 | 7.023497× | 0.846553 | +602.3497% |
| 420,000–630,000 | complete | 440,531 | 2016-11-25 | 3.202709× | 0.505517 | +220.2709% |
| 630,000–840,000 | complete | 794,574 | 2023-06-16 | 2.093738× | 0.320922 | +109.3738% |
| 840,000–1,050,000 | partial | 891,570 | 2025-04-08 | 1.341577× | 0.127616 | +34.1577% |

Illustrative exponential fit of the minimum log-gap: `D_min(n) ≈ 0.9127 · exp(-0.6131 · n)` with cycle index `n` starting at the first observed comparison cycle (including partial coverage).
Implied half-life of the log-gap under this fit: **1.13 cycles**. This fit is descriptive only and based on very few cycles.

## Historical minimum

Block **891,570** (2025-04-08): $76,351.43 vs. $56,911.70 at block 681,570 (2021-05-02).

## Conditional floor through next halving

For the interval from the latest observation to block 1,050,000 (inclusive):

| Extremum | Block | Date (UTC) | Contact floor | Calibrated floor |
|---|---:|---|---:|---:|
| Minimum | 979,888 | 2026-12-12 | $16,578.48 | $22,241.31 |
| Maximum | 1,044,585 | 2028-03-04 (est.) | $73,081.58 | $98,044.56 |
| Next halving | 1,050,000 | 2028-04-11 (est.) | $63,780.10 | $85,565.91 |

### Block checkpoints

| Block | Date (UTC) | Contact floor | Calibrated floor | 10th percentile | Median | 90th percentile |
|---:|---|---:|---:|---:|---:|---:|
| 979,888 | 2026-12-12 | $16,578.48 | $22,241.31 | $27,912.97 | $45,751.46 | $94,400.79 |
| 980,000 | 2026-12-13 (est.) | $16,637.71 | $22,320.76 | $28,012.68 | $45,914.89 | $94,738.01 |
| 990,000 | 2027-02-21 (est.) | $21,089.94 | $28,293.78 | $35,508.85 | $58,201.69 | $120,089.84 |
| 1,000,000 | 2027-05-01 (est.) | $27,130.49 | $36,397.64 | $45,679.24 | $74,871.73 | $154,485.78 |
| 1,010,000 | 2027-07-09 (est.) | $29,940.61 | $40,167.64 | $50,410.60 | $82,626.79 | $170,487.10 |
| 1,020,000 | 2027-09-16 (est.) | $26,940.60 | $36,142.89 | $45,359.52 | $74,347.68 | $153,404.50 |
| 1,030,000 | 2027-11-24 (est.) | $43,925.02 | $58,928.80 | $73,955.96 | $121,219.41 | $250,116.77 |
| 1,040,000 | 2028-02-02 (est.) | $48,102.23 | $64,532.84 | $80,989.06 | $132,747.20 | $273,902.51 |
| 1,050,000 | 2028-04-11 (est.) | $63,780.10 | $85,565.91 | $107,385.67 | $176,013.25 | $363,175.05 |

## Conditional price corridor

Ratios from 139,889 equally weighted block heights in the observed current cycle: 10th percentile **1.683686×**, median **2.759689×**, 90th percentile **5.694175×**. Each factor multiplies the price exactly 210,000 blocks earlier. This is a descriptive scenario range, not an 80% prediction interval.

## Bitcoin vs. fiat spirals

For the conceptual Bitcoin/fiat spirals, the global dollar system and monetary data, see [Bitcoin vs. Fiat — Spiral Research](Bitcoin-vs-Fiat.md).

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

[Open interactive price corridor](https://newyear2006.github.io/Btc-Spiral-Floor-Analysis/price-corridor.html) · hover for date, block height and USD values (requires GitHub Pages).

## Asymptotic convergence

![Asymptotic convergence](charts/btc-spiral-floor/asymptotic-convergence.png)

## Historical corridor replay

[Open interactive historical chart](https://newyear2006.github.io/Btc-Spiral-Floor-Analysis/historical-corridor.html) · [Interactive current corridor](https://newyear2006.github.io/Btc-Spiral-Floor-Analysis/price-corridor.html) (requires GitHub Pages deployment).

![Historical corridor replay](charts/btc-spiral-floor/historical-corridor.png)

The full price history is shown from the first available observation. For each completed cycle with sufficient comparison data, the corridor is frozen at the last available daily observation at or before block phase 105,000. Quantiles use only the observed part of that cycle, with equal weighting of interpolated block heights. The previous-cycle price is already known. Calendar dates of replay targets are realized historical dates, not forecasts made at the origin. No future observations are used to calibrate the scenario. The first training cycle has incomplete coverage where earlier price history is unavailable.

| Cycle | Forecast origin (UTC) | Origin block | Training blocks | 10th / median / 90th factor | Later daily observations inside band |
|---|---|---:|---:|---|---:|
| 210,000–420,000 | 2014-08-10 | 314,981 | 36,031 (partial) | 1795.556 / 4115.466 / 12140.585 | 0/698 (0.0%) |
| 420,000–630,000 | 2018-05-28 | 524,883 | 104,884 | 6.030 / 13.402 / 30.882 | 619/713 (86.8%) |
| 630,000–840,000 | 2022-05-04 | 734,937 | 104,938 | 4.188 / 14.476 / 30.226 | 359/716 (50.1%) |

Coverage is a descriptive replay score on observed daily prices after origin, not a probability or an independently validated forecast. The midpoint rule was selected retrospectively. Historical source revisions are not controlled.


## Method and limitations

- A revolution is exactly 210,000 blocks, not four calendar years. Prices are interpolated linearly in log USD price between the daily end-of-day block heights; no extrapolation of observed prices.
- Ratio `R(h) = P(h) / P(h − 210,000)`. Gap = `(R − 1) × 100%`. The union of both curves’ breakpoints and cycle boundaries captures extrema of this continuous piecewise log-linear model. Calendar dates are for display only and never enter the price calculations.
- Historical date labels use UTC source days without a suffix. Future dates are estimated (`est.`) from recent average block production.
- The asymptotic-convergence fit is descriptive and based on very few cycles. It should be read as a hypothesis generator, not as a validated law.
- The intervention overlay uses a hand-curated list of selected public interventions. Event envelopes, monthly purchase rates, allotments and backstops are not fully comparable across institutions or time. The overlay is illustrative, not a complete monetary aggregate. The separate M2 charts use consistent nominal USD values and do not establish that fiat collapses.
- Daily data cannot exclude intraday or individual-block contacts. The source uses miner timestamps for daily block heights.
- Raw input data are not republished here. Data attribution: [Black Almanak – BTC Block Height](https://blackalmanak.com/bitcoin/block-height/); prices from [Coin Metrics Community Data](https://coinmetrics.io/community-data/) (CC BY-NC 4.0). [Source methodology](https://blackalmanak.com/methodology/). Non-commercial use; review source terms before redistribution.

Generated automatically by `btc_spiral_floor_analysis.py`.
