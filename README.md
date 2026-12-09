# Btc-Spiral-Floor-Analysis

A block-height-based Bitcoin halving spiral analysis, inspired by the project structure of [Btc-Powerlaw-Analysis](https://github.com/newyear2006/Btc-Powerlaw-Analysis).

**[Show charts and latest results →](Show-Charts.md)**

![Bitcoin halving spiral](charts/btc-spiral-floor/spiral.png)

## Hypothesis

At the same phase of consecutive halving cycles, is the BTC/USD price always higher? One revolution is exactly 210,000 blocks. The price ratio `P(h) / P(h-210000)` measures separation; 1 means contact, below 1 means overlap. Two conditional floor curves are displayed: the previous cycle itself and that curve multiplied by the historical minimum ratio. Neither is a prediction or guaranteed support.

## Calendar dates and price corridor

All price comparisons remain in block height. Time-series charts use a UTC calendar axis at the bottom and a block-height axis at the top. The spiral and aligned-cycle charts retain their shared block phase; their legends identify observed calendar ranges. The minimum-gap chart and report include dates of the minima.

Historical date labels use the UTC dates in the source without suffixes. Each intermediate block is assigned to the first UTC day whose closing block height reaches or exceeds it; individual block timestamps are not independently verified. Continuous chart axes still interpolate between daily observations, placed at the nominal end of each UTC day, for readability. Future dates (`est.`) are projected from the last closed UTC day using the average block production over the most recent 90 daily intervals, recalculated on every run. Use `--date-window 90` to change this lookback. Calendar estimates never affect the price model and are not exact halving dates.

The new `price-corridor.png` extends the price chart through the next halving using the 10th, 50th and 90th percentiles of the observed current-cycle ratio P(h)/P(h−210,000), weighting each interpolated integer block equally. The resulting range is a conditional descriptive scenario, not a statistically validated prediction interval or a guaranteed price range. The report lists these scenarios alongside both floors and estimated dates. As the cycle changes, the quantiles are recalculated from the new cycle's observed blocks and can be unstable when few blocks have elapsed.

## Automation

The GitHub Actions workflow runs daily at 09:37 UTC (after the source's usual update), or manually from **Actions → Update Bitcoin spiral charts → Run workflow**. It downloads confirmed daily prices and block heights, runs tests, regenerates six PNG charts and `Show-Charts.md`, then commits changes. No API key required for the configured public endpoint. A failed or stale download fails the workflow rather than publishing an outdated snapshot as fresh.

Create an empty repository and push these files (including hidden `.github/`). If commits fail, check **Settings → Actions → General → Workflow permissions** and branch protection rules. The workflow requests `contents: write`. Scheduled runs execute on the default branch and GitHub may disable schedules for inactive public repositories.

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

Override the download URL with `--url`; change the destination with `--output`. The input must follow the Black Almanak daily JSON schema. The program validates positive prices, strictly increasing priced block heights, consecutive daily observations, and freshness for downloads. It does not extrapolate prices beyond the source history.

## Data and licensing

Block-height data: [Black Almanak](https://blackalmanak.com/bitcoin/block-height/), [methodology](https://blackalmanak.com/methodology/). Prices: Coin Metrics Community Data (CC BY-NC 4.0, as attributed in the source). This project is intended for non-commercial research. Raw source JSON is not committed; generated charts and summary metrics retain attribution. Review provider terms before commercial use or redistribution. Daily price sampling and log-linear interpolation cannot establish what occurred at every individual block or intraday. The historical minimum is descriptive and fitted on the same data, not an independently validated forecast.
