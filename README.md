# Btc-Spiral-Floor-Analysis

A block-height-based Bitcoin halving spiral analysis, inspired by the project structure of [Btc-Powerlaw-Analysis](https://github.com/newyear2006/Btc-Powerlaw-Analysis).

**[Show charts and latest Bitcoin results →](Show-Charts.md)**

**[Bitcoin vs. Fiat — Spiral Research →](Bitcoin-vs-Fiat.md)**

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

The conceptual figure supplied for this project appears at the beginning of the [separate Bitcoin vs. Fiat research page](Bitcoin-vs-Fiat.md). It illustrates converging BTC log-price turns versus a hypothetical expanding liquidity path. It is not a forecast or empirical proof.

The separate research page also contains a schematic of global dollar funding layers and a roadmap of BIS and FRED indicators. Only M2 is currently fetched automatically; it is not the entire eurodollar system.

The empirical comparison uses US M2 (seasonally adjusted monthly broad money; [FRED M2SL](https://fred.stlouisfed.org/series/M2SL)), not mixed intervention volumes. Both observed spirals share block phase and the common observation period, but use explicitly different radial scales: logarithmic USD for BTC, linear USD trillions for M2. A second chart measures the absolute and relative M2 gap versus exactly 210,000 blocks earlier. It can decrease as well as increase. M2 is not central-bank liquidity or a global money stock.

- `assets/spiral-concept.png` (static illustration)
- `monetary-intervention-spiral.png` (selected events, uniform marker size)
- `bitcoin-vs-fiat-spirals.png` (empirical BTC/M2 comparison)
- `money-supply-cycle-gap.png` (absolute and relative M2 gaps)

FRED monthly averages are assigned to their reference month-end block heights for historical visualization, not publication dates. Prior-cycle M2 is interpolated linearly in block height. The series is revisable. No M2 projections are made. The workflow fetches M2 with no key; if the request fails or the data are over 100 days behind the latest BTC day, the BTC report still updates and explicitly marks M2 unavailable instead of displaying stale charts. For offline use pass `--m2-input /path/to/M2SL.csv` or `--skip-m2`.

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
5. rewrites `Show-Charts.md` and `Bitcoin-vs-Fiat.md`,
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

## Interactive charts (GitHub Pages)

[Interactive current corridor](https://newyear2006.github.io/Btc-Spiral-Floor-Analysis/price-corridor.html) · [Historical corridor replay](https://newyear2006.github.io/Btc-Spiral-Floor-Analysis/historical-corridor.html).

In repository **Settings → Pages → Build and deployment → Source**, select **GitHub Actions** once. Run the existing update workflow. It generates an offline-capable `interactive/` site, uploads only that folder and deploys it to Pages after publishing the Markdown/PNG updates. The directory is deliberately gitignored; do not commit generated HTML or the shared Plotly library. Locally open `interactive/index.html` after running the script. Links target the original project URL; forks must adjust `PAGES` in `interactive_corridors.py` and the links.

The historical replay freezes the same current-cycle quantile rule at the last observed day at or before phase 105,000 for each eligible completed cycle. Only prices known at the origin are used to compute the forecast. Observed later daily prices are used solely for comparison. Earlier prices may be unavailable, and source revisions and retrospective model selection are not controlled. Historical target dates are realized dates, not as-of-origin estimates.
