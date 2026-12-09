"""US M2 as a separate, homogeneous monetary aggregate in Bitcoin block time."""
import csv
import io
import calendar
from datetime import date
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import FuncFormatter
import numpy as np
import requests

CYCLE = 210_000
SOURCE = 'https://fred.stlouisfed.org/series/M2SL'
CSV_URL = 'https://fred.stlouisfed.org/graph/fredgraph.csv'


def parse_m2(text):
    reader = csv.DictReader(io.StringIO(text.lstrip('\ufeff')))
    if not reader.fieldnames or 'M2SL' not in reader.fieldnames:
        raise ValueError('Missing M2SL column')
    key = next((k for k in ('observation_date', 'DATE', 'date') if k in reader.fieldnames), None)
    if key is None:
        raise ValueError('Missing observation date')
    rows = []
    for row in reader:
        if row['M2SL'].strip() in ('', '.'):
            continue
        d = date.fromisoformat(row[key])
        value = float(row['M2SL'])
        if not np.isfinite(value) or value <= 0 or d.day != 1:
            raise ValueError('Invalid M2 monthly observation')
        # FRED labels the reference month by its first day. Place the monthly
        # aggregate at month end for visual alignment; not the release date.
        rows.append((d.replace(day=calendar.monthrange(d.year, d.month)[1]), value / 1000))
    rows.sort()
    if len(rows) < 2 or any((b.year-a.year)*12+b.month-a.month != 1 for (a,_),(b,_) in zip(rows, rows[1:])):
        raise ValueError('M2 history missing or duplicate months')
    return rows


def load_m2(path=None):
    if path is not None:
        return parse_m2(Path(path).read_text(encoding='utf-8-sig'))
    response = requests.get(CSV_URL, params={'id':'M2SL','cosd':'2010-07-01'}, timeout=(10,30))
    response.raise_for_status()
    return parse_m2(response.text)


def align_m2(rows, dates, h):
    # Exact day-bucket match. No projecting M2 or BTC beyond shared coverage.
    lookup = dict(zip(dates, h))
    matched = [(d, lookup[d], v) for d,v in rows if d in lookup]
    if len(matched) < 2:
        raise ValueError('Insufficient overlapping M2 and Bitcoin history')
    ds, blocks, vals = zip(*matched)
    return ds, np.asarray(blocks), np.asarray(vals)


def cycle_gap(blocks, vals):
    """Absolute and relative changes, comparing the same block phase."""
    previous = np.interp(blocks-CYCLE, blocks, vals, left=np.nan, right=np.nan)
    return vals-previous, 100*(vals/previous-1)


def render_money_supply(rows, dates, h, p, folder):
    ds, blocks, vals = align_m2(rows, dates, h)
    m = (h >= blocks[0]) & (h <= blocks[-1])
    btc_h, btc_p = h[m], p[m]
    offset = np.floor(np.log10(btc_p.min()))-1
    fig, axes = plt.subplots(1,2,figsize=(12,6.6),subplot_kw={'projection':'polar'})
    left,right=axes
    left.plot(2*np.pi*btc_h/CYCLE,np.log10(btc_p)-offset,color='#d99020',lw=1.6)
    ticks=np.arange(np.ceil(np.log10(btc_p.min())),np.ceil(np.log10(btc_p.max()))+1)
    left.set_yticks(ticks-offset,[f'${10.**x:,.0f}' if x>=0 else f'${10.**x:.2g}' for x in ticks]); left.set_ylim(0,ticks[-1]-offset+.4)
    left.set_title('Bitcoin price\nLogarithmic radius (USD)',pad=22)
    right.plot(2*np.pi*blocks/CYCLE,vals,color='#648cbd',lw=2)
    right.scatter(2*np.pi*blocks[-1]/CYCLE,vals[-1],color='#648cbd',s=30,zorder=3)
    limit=max(5,5*np.ceil(vals.max()/5))
    right.set_ylim(0,limit*1.04); rt=np.arange(5,limit+1,5)
    right.set_yticks(rt,[f'${x:g}T' for x in rt]); right.set_title('US broad money (M2)\nLinear radius (USD trillions)',pad=22)
    for ax in axes:
        ax.set_theta_zero_location('N'); ax.set_theta_direction(-1)
        ax.set_xticks(np.arange(4)*np.pi/2,['Halving','52,500','105,000','157,500'])
        ax.grid(alpha=.3); ax.tick_params(labelsize=9); ax.set_rlabel_position(30)
    fig.suptitle('Bitcoin vs. fiat: observed historical spirals',fontweight='bold',fontsize=15,y=.97)
    fig.text(.5,.10,f'Common period: {ds[0]} to {ds[-1]}  |  One turn = 210,000 blocks',ha='center',fontsize=10)
    fig.text(.5,.065,f'M2: ${vals[0]:.2f}T → ${vals[-1]:.2f}T ({(vals[-1]/vals[0]-1)*100:+.1f}%). Different radial scales; visual spacing is not directly comparable.',ha='center',fontsize=9)
    fig.text(.5,.025,'Source: Federal Reserve H.6 / FRED M2SL; BTC: Black Almanak / Coin Metrics. Monthly M2 placed at reference month end.',ha='center',fontsize=8)
    fig.subplots_adjust(left=.06,right=.94,bottom=.18,top=.79,wspace=.36)
    fig.savefig(folder/'bitcoin-vs-fiat-spirals.png',bbox_inches='tight'); plt.close(fig)

    absolute, relative = cycle_gap(blocks,vals)
    fig,axs=plt.subplots(2,1,sharex=True,figsize=(10.5,6.6))
    for ax,y,label in zip(axs,[absolute,relative],['Change in M2 (USD trillions)','Change in M2 (%)']):
        ax.plot(ds,y,color='#648cbd',lw=1.9); ax.axhline(0,color='#777777',lw=.8); ax.set_ylabel(label); ax.grid(alpha=.25)
        for b in range(CYCLE, int(blocks[-1])+1,CYCLE):
            if blocks[0]<=b<=blocks[-1]:
                index=int(np.searchsorted(h,b,side='left')); ax.axvline(dates[index],ls=':',color='#999999',lw=.8)
    axs[0].set_title('Is the fiat spiral widening? M2 versus 210,000 blocks earlier')
    axs[-1].set_xlabel('Reference month end (UTC) · dotted lines = halvings')
    locator=mdates.AutoDateLocator(); axs[-1].xaxis.set_major_locator(locator); axs[-1].xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))
    fig.text(.5,.015,'Source: FRED M2SL. Prior-cycle M2 linearly interpolated in block height. No forecast; decreases are retained.',ha='center',fontsize=9)
    fig.tight_layout(rect=(0,.045,1,1)); fig.savefig(folder/'money-supply-cycle-gap.png',bbox_inches='tight'); plt.close(fig)
    return ds,blocks,vals,absolute,relative


def comparison_markdown(result=None, error=None):
    lines=['', '## Bitcoin vs. fiat spirals', '',
        '### The concept: convergence vs. expansion', '',
        '![Conceptual comparison of converging Bitcoin turns and expanding central-bank liquidity](assets/spiral-concept.png)', '',
        '*Conceptual illustration supplied for this project. Left: successive logarithmic BTC price gaps tend towards zero. Right: an illustrative scenario of increasing liquidity requirements. Neither curve is a measured path or a forecast; an expanding spiral alone does not demonstrate monetary collapse.*', '',
        '### Historical money supply: a test of the idea', '',
        'Instead of mixing intervention sizes, currencies and lending facilities, use one consistent stock: seasonally adjusted US M2 (broad money). This is not central-bank reserves or a central-bank balance sheet. Both spirals use the same Bitcoin block phase; BTC has a logarithmic USD radius, M2 a linear USD-trillion radius. Different units and radial scales mean that the shapes cannot be compared quantitatively by eye.']
    if result is None:
        lines += ['', '**M2 data unavailable for this run.** The conceptual image remains valid as an illustration; no new empirical money-supply chart is shown.']
    else:
        ds,blocks,vals,absolute,relative=result
        lines += ['', f'**Common observation period:** {ds[0]} – {ds[-1]}. US M2 increased from ${vals[0]:.2f} trillion to ${vals[-1]:.2f} trillion ({100*(vals[-1]/vals[0]-1):+.1f}%).', '',
            '![Observed Bitcoin and US M2 spirals](charts/btc-spiral-floor/bitcoin-vs-fiat-spirals.png)', '',
            '### Does the distance between fiat turns increase?', '',
            'The absolute gap is M2(h) − M2(h − 210,000); the relative gap is 100 × (M2(h)/M2(h − 210,000) − 1). The latter is equivalent in direction to a logarithmic gap. This distinguishes increasing nominal amounts from accelerating percentage growth.', '',
            '![Absolute and relative M2 cycle gaps](charts/btc-spiral-floor/money-supply-cycle-gap.png)', '',
            f'Latest gap: **{absolute[-1]:+.2f} trillion USD** ({relative[-1]:+.2f}%). Peak absolute gap: **{np.nanmax(absolute):.2f} trillion USD** ({ds[int(np.nanargmax(absolute))]}). The observed gaps may grow or shrink; the series does not establish a permanent acceleration or a future collapse.']
    lines += ['', 'Source: [Federal Reserve H.6 / FRED M2SL](https://fred.stlouisfed.org/series/M2SL). Monthly averages are assigned to their reference month-end block heights, not publication dates. The preceding-turn value uses linear interpolation between monthly block-height observations. No forward extrapolation, no global fiat aggregate, and no causal inference. Data are subject to revisions.', '']
    return lines
