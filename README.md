# Btc-Spiral-Floor-Analysis

A block-height-based Bitcoin halving spiral analysis, inspired by the project structure of [Btc-Powerlaw-Analysis](https://github.com/newyear2006/Btc-Powerlaw-Analysis).

**[Show charts and latest results →](Show-Charts.md)**

![Bitcoin halving spiral](charts/btc-spiral-floor/spiral.png)

## What this repository does

This project studies Bitcoin in **block time** rather than calendar time.
A full revolution of the spiral is exactly **210,000 blocks**.
The central observable is the separation ratio:

```text
R(h) = P(h) / P(h - 210,000)
```

where `h` is block height and `P(h)` is the BTC/USD price.

- `R(h) > 1` means the current spiral turn remains above the previous turn.
- `R(h) = 1` means the turns touch.
- `R(h) < 1` means overlap.

The repository generates:

1. the Bitcoin halving spiral,
2. historical distance / floor charts,
3. a future scenario corridor through the next halving,
4. a logarithmic convergence module,
5. macro / liquidity overlay spirals.

## Research modules

### 1) Spiral floor hypothesis

At the same phase of consecutive halving cycles, is BTC/USD always above the previous cycle?
This yields two conditional floor curves:

- **contact floor** = previous cycle price,
- **calibrated floor** = previous cycle price × historical minimum ratio.

These are conditional scenarios, not guaranteed supports.

### 2) Asymptotic convergence hypothesis

A stronger thesis is that Bitcoin spiral turns approach each other **asymptotically on a logarithmic scale**.
The relevant measure is:

```text
D(h) = log10(P(h) / P(h - 210,000))
```

If `D(h)` stays positive but trends toward zero across cycles, the spiral turns would get ever closer without touching.
This repository visualizes that idea in `asymptotic-convergence.png`.

### 3) Bitcoin order vs. fiat liquidity hypothesis

A second exploratory module overlays major central-bank liquidity interventions onto Bitcoin block time.
The purpose is not to prove causality, but to inspect whether Bitcoin’s spiral exhibits increasing internal order while fiat crisis management appears increasingly dependent on recurring interventions.

This module includes:

- `monetary-intervention-spiral.png`
- `bitcoin-vs-fiat-spirals.png`

These charts are **illustrative event-study visuals**, not proof that a “fiat spiral dissolves”.

## Calendar dates and future projections

All price comparisons remain in block height.
Time-series charts use:

- a **UTC calendar axis** at the bottom,
- a **block-height axis** at the top.

Historical date labels use the source UTC days **without suffixes**.
Future dates are labeled **`(est.)`** and projected from the average block production over the most recent 90 daily intervals.

Calendar estimates are for readability only and never affect the price model.

## Automation

The GitHub Actions workflow runs daily at **09:37 UTC** (after the source usually updates), or manually from:

**Actions → Update Bitcoin spiral charts → Run workflow**

The workflow:

1. downloads the latest daily JSON,
2. validates freshness and consistency,
3. runs tests,
4. regenerates charts,
5. rewrites `Show-Charts.md`,
6. commits updated artifacts.

No API key is required for the configured public endpoint.

## Local usage

Python 3.12 recommended:

```sh
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python btc_spiral_floor_analysis.py
```

Offline / reproducible snapshot:

```sh
python btc_spiral_floor_analysis.py --input /path/to/bitcoin-block-height.json
```

Override the download URL with `--url`; change the destination with `--output`.

## Methodological limitations

- One revolution is exactly 210,000 blocks, not four calendar years.
- Prices are interpolated linearly in **log price** between observed daily end-of-day block heights.
- Daily data cannot exclude intraday or individual-block contacts.
- The convergence fit is descriptive and based on very few cycles.
- Macro / liquidity charts use a **hand-curated list of selected events**. Event envelopes, purchase paces, allotments and backstops are not fully comparable.
- The “Bitcoin order vs. fiat liquidity” view is a research hypothesis, not a demonstrated law.

## Data and licensing

Block-height data: [Black Almanak](https://blackalmanak.com/bitcoin/block-height/), [methodology](https://blackalmanak.com/methodology/).
Prices: Coin Metrics Community Data (CC BY-NC 4.0, as attributed in the source).

This project is intended for non-commercial research.
Raw source JSON is not committed; generated charts and summary metrics retain attribution.
Review provider terms before commercial use or redistribution.
