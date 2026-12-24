# Bitcoin vs. Fiat — Spiral Research

[← Bitcoin charts and floor analysis](Show-Charts.md) · [Repository overview](README.md)

**Bitcoin data through:** 2026-12-23 (UTC) · **Block:** 981,362

## Bitcoin vs. fiat spirals

![Conceptual Bitcoin and central-bank liquidity spirals](assets/spiral-concept.png)

*Conceptual illustration: Bitcoin (left) and central-bank liquidity (right). Not measured data or a forecast.*

### The research thesis

Bitcoin has a fixed monetary issuance cadence in block time. The hypothesis is that its successive **logarithmic price gaps** approach zero asymptotically while remaining positive. This would describe convergence of price ratios, not necessarily a bounded USD price, lower volatility, or increasing order in every economic sense.

The contrasting hypothesis is that repeated crisis responses can increase dependence on liquidity provision in the global fiat system. An outward-opening spiral illustrates one possible trajectory of expanding liquidity needs. It is not evidence that the monetary system must collapse. Bitcoin price is not the same quantity as fiat money or credit.

The two propositions are separate and falsifiable. The observed BTC log-gap history is in [the Bitcoin analysis](Show-Charts.md#asymptotic-convergence). A contact or overlap contradicts the strict non-contact hypothesis; flat or declining relative funding gaps challenge the expansion hypothesis. A growing absolute gap alone is compatible with constant percentage growth.

## The global dollar system

![Schematic layers of the global dollar system, from monetary base to international funding](assets/dollar-system.svg)

*Conceptual layers only. Circle areas do not indicate volumes. The monetary base includes bank reserves, which are not part of M2; these layers are not strict accounting subsets. Stocks and payment obligations may overlap and must not be added.*

The eurodollar system is a global network of dollar-denominated banking and funding outside the United States, not a European currency. US M2 captures domestic broad money under its statistical definition; it does not capture all offshore dollar deposits, loans, bonds or FX funding. Central-bank balance sheets, broad money, credit and derivative obligations describe different mechanisms.

## Indicators and scope

| Layer / indicator | Source | What it measures | Status |
|---|---|---|---|
| US monetary base | [FRED BOGMBASE](https://fred.stlouisfed.org/series/BOGMBASE) | Currency in circulation and reserve balances | Research candidate |
| US broad money M2 | [FRED M2SL](https://fred.stlouisfed.org/series/M2SL) | Broad money stock, monthly | Automatically updated below |
| Dollar credit outside the US | [BIS GLI, table E2.1](https://data.bis.org/topics/GLI/tables-and-dashboards/BIS%2CGLI_E2_1%2C1.0) | Bank loans and debt securities to non-banks, quarterly | Research candidate |
| FX swaps and forwards | [BIS OTC derivatives](https://data.bis.org/topics/OTC_DER) | Derivative positions and funding obligations; not money stock | Research candidate |
| Fed assets | [FRED WALCL](https://fred.stlouisfed.org/series/WALCL) | Central-bank balance sheet | Research candidate |
| Central-bank dollar swaps | [FRED SWPT](https://fred.stlouisfed.org/series/SWPT) | Outstanding Fed liquidity swaps, weekly | Research candidate |

For scale, the BIS reported USD 14.7 trillion of dollar credit to non-banks outside the US at end-March 2026 ([release](https://www.bis.org/publications/202607-commentary-ibs-gli)). A separate BIS study estimated over USD 80 trillion in outstanding dollar repayment obligations in FX swaps, forwards and currency swaps in mid-2022 ([study](https://www.bis.org/publications/qr-202212/dollar-debt-fx-swaps-and-forwards-huge-missing-and-growing)). These are dated examples of different measures, not current totals or additive components of M2.

## Why liquidity dependence matters

In her speech [Navigating stormy waters: reflections on monetary policy](https://www.ecb.europa.eu/press/key/date/2026/html/ecb.sp261105_1~5e97d9d5a0.en.html) (5 November 2026), Isabel Schnabel discussed a ratchet effect: liquidity demand can remain elevated after central-bank balance sheets shrink, potentially increasing vulnerability to liquidity stress. See also Acharya, Chauhan, Rajan and Steffen, [Liquidity Dependence and the Waxing and Waning of Central Bank Balance Sheets](https://www.nber.org/papers/w31050). This is motivation for research, not a proof of ever-larger interventions or eventual fiat collapse.

## Empirical comparison — US M2

**Scope:** this is a domestic broad-money proxy, not a measurement of the entire eurodollar system. Global BIS and additional FRED series above are documented research candidates, not yet automated.

### Historical money supply: a test of the idea

Instead of mixing intervention sizes, currencies and lending facilities, use one consistent stock: seasonally adjusted US M2 (broad money). This is not central-bank reserves or a central-bank balance sheet. Both spirals use the same Bitcoin block phase; BTC has a logarithmic USD radius, M2 a linear USD-trillion radius. Different units and radial scales mean that the shapes cannot be compared quantitatively by eye.

**Common observation period:** 2010-07-31 – 2026-11-30. US M2 increased from $8.64 trillion to $23.62 trillion (+173.3%).

![Observed Bitcoin and US M2 spirals](charts/btc-spiral-floor/bitcoin-vs-fiat-spirals.png)

### Does the distance between fiat turns increase?

The absolute gap is M2(h) − M2(h − 210,000); the relative gap is 100 × (M2(h)/M2(h − 210,000) − 1). The latter is equivalent in direction to a logarithmic gap. This distinguishes increasing nominal amounts from accelerating percentage growth.

![Absolute and relative M2 cycle gaps](charts/btc-spiral-floor/money-supply-cycle-gap.png)

Latest gap: **+2.31 trillion USD** (+10.84%). Peak absolute gap: **7.74 trillion USD** (2022-03-31). The observed gaps may grow or shrink; the series does not establish a permanent acceleration or a future collapse.

Source: [Federal Reserve H.6 / FRED M2SL](https://fred.stlouisfed.org/series/M2SL). Monthly averages are assigned to their reference month-end block heights, not publication dates. The preceding-turn value uses linear interpolation between monthly block-height observations. No forward extrapolation, no global fiat aggregate, and no causal inference. Data are subject to revisions.


## Monetary interventions in Bitcoin block time

![Selected central-bank events on the Bitcoin spiral](charts/btc-spiral-floor/monetary-intervention-spiral.png)

Selected events are located at the closing block of their UTC reference day. Equal marker sizes avoid implying that announced purchase envelopes, allotments, monthly rates and guarantees are comparable. This is not a complete event inventory.

| Date | Institution | Event | Reported amount | BTC price (USD) | Day-end block |
|---|---|---|---:|---:|---:|
| 2010-11-03 | Fed | Fed QE2 | 600 USD bn | $0.19 | 89,435 |
| 2011-12-21 | ECB | ECB LTRO I | 489 EUR bn | $3.89 | 158,519 |
| 2012-02-29 | ECB | ECB LTRO II | 530 EUR bn | $4.87 | 169,135 |
| 2015-01-22 | ECB | ECB APP | 60 EUR bn/month | $233.65 | 340,108 |
| 2020-03-15 | Fed | Fed COVID QE | 700 USD bn | $5,358.61 | 621,784 |
| 2020-03-18 | ECB | ECB PEPP | 750 EUR bn | $5,392.49 | 622,126 |
| 2020-06-04 | ECB | ECB PEPP +600 | 600 EUR bn | $9,813.36 | 633,094 |
| 2020-12-10 | ECB | ECB PEPP +500 | 500 EUR bn | $18,294.85 | 660,825 |
| 2023-03-12 | Fed | Fed BTFP | 25 USD bn (backstop) | $22,065.98 | 780,537 |

## Next empirical tests

- Add homogeneous international dollar credit, swap-line usage and balance-sheet series separately; keep original frequencies and observation dates.
- Compare absolute, relative and log gaps at the same 210,000-block phase. Where appropriate, normalize by nominal GDP to distinguish scale from acceleration.
- Compare crisis peaks and post-crisis baselines of the same liquidity measure, rather than a mechanically rising running maximum.
- Test BTC price ratios against the chosen liquidity measures, including decreases and counterexamples; do not infer causation from a shared trend.

Data and methodological details for BTC: [Show-Charts.md](Show-Charts.md#method-and-limitations). Historical dates use source UTC day buckets. No future fiat trajectory is estimated.

Generated by `btc_spiral_floor_analysis.py` using `macro_research.py` and `money_supply_analysis.py`.
