#!/usr/bin/env python3
"""Bitcoin halving spiral: piecewise log-linear interpolation in block height."""
import argparse
import json
from datetime import date, datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import FuncFormatter
import numpy as np
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

CYCLE = 210_000
URL = 'https://blackalmanak.com/data/charts/bitcoin-block-height.json'
SOURCE = 'https://blackalmanak.com/bitcoin/block-height/'
ROOT = Path(__file__).resolve().parent


def load_data(path=None, url=URL):
    if path:
        return json.loads(Path(path).read_text(encoding='utf-8'))
    with requests.Session() as session:
        session.mount('https://', HTTPAdapter(max_retries=Retry(total=3, backoff_factor=2, status_forcelist=[429, 500, 502, 503, 504], allowed_methods=['GET'], respect_retry_after_header=True)))
        response = session.get(url, timeout=(15, 60), headers={'User-Agent': 'Btc-Spiral-Floor-Analysis/1.0', 'Accept': 'application/json'})
        response.raise_for_status()
        return response.json()


def parse_data(data):
    if data.get('resolution') != 'day' or data.get('provisional_included') is not False:
        raise ValueError('Expected confirmed daily observations only')
    columns = [c['key'] for c in data['columns']]
    hi, pi = columns.index('height'), columns.index('price')
    rows = [(date.fromisoformat(r['d']), int(r['values'][hi]), float(r['values'][pi])) for r in data['rows'] if r['values'][pi] is not None]
    if len(rows) < 2:
        raise ValueError('Insufficient price history')
    dates, h, p = zip(*rows)
    h, p = np.array(h, dtype=np.int64), np.array(p, dtype=float)
    if np.any(np.diff(h) <= 0) or not np.all(np.isfinite(p)) or np.any(p <= 0):
        raise ValueError('Block heights must increase and prices must be finite and positive')
    if any((b-a).days != 1 for a,b in zip(dates, dates[1:])):
        raise ValueError('Missing or unordered daily prices; refusing to bridge data gaps')
    if h[-1]-h[0] < CYCLE:
        raise ValueError('Not enough history for a complete revolution')
    return dates, h, p


def price_at(x, h, logp):
    return np.exp(np.interp(x, h, logp, left=np.nan, right=np.nan))


def compare(h, p):
    """All breakpoints of log P(h) - log P(h-CYCLE), including cycle boundaries.
    Extrema cannot occur strictly inside a linear segment unless constant."""
    start, end = h[0]+CYCLE, h[-1]
    boundaries = np.arange((start//CYCLE+1)*CYCLE, end+1, CYCLE)
    k = np.unique(np.concatenate([h, h+CYCLE, boundaries, [start,end]]))
    k = k[(k>=start)&(k<=end)]
    lp = np.log(p)
    prev, now = price_at(k-CYCLE,h,lp), price_at(k,h,lp)
    return k, now, prev, now/prev


def future_floor(h,p):
    end = (h[-1]//CYCLE+1)*CYCLE
    k = np.unique(np.concatenate([h+CYCLE,[h[-1],end]]))
    k = k[(k>=h[-1])&(k<=end)]
    return k, price_at(k-CYCLE,h,np.log(p))


def usd(x): return f'${x:,.2f}'
def pct(x): return f'{(x-1)*100:+.4f}%'
def bn(x): return f'{int(x):,}'


class BlockCalendar:
    """Source-day labels for historical blocks and projected dates for future blocks."""
    def __init__(self, dates, h, window=90):
        if window < 1:
            raise ValueError('Date projection window must be positive')
        self.dates, self.h = dates, h
        self.days = np.asarray(mdates.date2num(dates), dtype=float) + 86399/86400  # nominal end of UTC day
        self.window = min(window, len(h)-1)
        self.rate = (h[-1]-h[-1-self.window])/self.window

    def to_day(self, x):
        x = np.asarray(x, dtype=float)
        y = np.interp(x, self.h, self.days)
        y = np.where(x > self.h[-1], self.days[-1]+(x-self.h[-1])/self.rate, y)
        # Extend only for chart-axis transformations, not price calculations.
        first_rate = (self.h[1]-self.h[0])/(self.days[1]-self.days[0])
        return np.where(x < self.h[0], self.days[0]+(x-self.h[0])/first_rate, y)

    def to_block(self, y):
        y = np.asarray(y, dtype=float)
        x = np.interp(y, self.days, self.h)
        x = np.where(y > self.days[-1], self.h[-1]+(y-self.days[-1])*self.rate, x)
        first_rate = (self.h[1]-self.h[0])/(self.days[1]-self.days[0])
        return np.where(y < self.days[0], self.h[0]+(y-self.days[0])*first_rate, x)

    def label(self, x):
        if x < self.h[0]:
            return 'before price history'
        if x > self.h[-1]:
            d = mdates.num2date(float(self.to_day(x))).date().isoformat()
            return f'{d} (est.)'
        # Assign to the first source day whose closing height reaches this block.
        # This is a day-bucket assignment, not a lookup of the block timestamp.
        idx = int(np.searchsorted(self.h, x, side='left'))
        return self.dates[idx].isoformat()

    def range_label(self, start, end):
        a, b = max(start, self.h[0]), min(end, self.h[-1])
        return f'{self.label(a)} – {self.label(b)}'


def corridor_factors(h,p):
    """Equal block weighting over the observed current cycle, not calendar days."""
    start = max(h[-1]//CYCLE*CYCLE, h[0]+CYCLE)
    x = np.arange(start,h[-1]+1)
    lp = np.log(p)
    r = price_at(x,h,lp)/price_at(x-CYCLE,h,lp)
    return np.quantile(r,[.1,.5,.9]), len(x)


def render(data, out, date_window=90):
    dates,h,p = parse_data(data)
    cal = BlockCalendar(dates,h,date_window)
    (q10,q50,q90), n_quantiles = corridor_factors(h,p)
    k,now,prev,ratio = compare(h,p)
    lp = np.log(p)
    j = int(np.argmin(ratio)); factor=float(ratio[j])
    f, floor = future_floor(h,p)
    if not np.all(np.isfinite(floor)):
        raise ValueError('Previous cycle does not cover forecast interval')
    start = h[-1]//CYCLE*CYCLE; end = start+CYCLE
    current_ratio = ratio[-1]
    folder = out/'charts'/'btc-spiral-floor'; folder.mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({'figure.facecolor':'white','axes.facecolor':'white','axes.spines.top':False,'axes.spines.right':False,'font.size':10,'axes.titleweight':'bold','savefig.dpi':160})
    colors=plt.get_cmap('tab10')
    fig,ax=plt.subplots(figsize=(8,8),subplot_kw={'projection':'polar'})
    # Positive radial offset maps USD prices logarithmically; no negative radii.
    offset=np.floor(np.log10(p.min()))-1
    theta=2*np.pi*h/CYCLE
    ax.plot(theta,np.log10(p)-offset,color='#e78b23',lw=.8)
    for i in np.unique(h//CYCLE):
        mask=h//CYCLE==i
        ax.plot(theta[mask],np.log10(p[mask])-offset,lw=1.5,color=colors(int(i)%10),label=f'{bn(i*CYCLE)}–{bn((i+1)*CYCLE)} | {cal.range_label(i*CYCLE,(i+1)*CYCLE)}')
    ticks=np.arange(np.ceil(np.log10(p.min())),np.ceil(np.log10(p.max()))+1)
    ax.set_yticks(ticks-offset, [f'${10.**x:,.3g}' if x<0 else f'${10.**x:,.0f}' for x in ticks]); ax.set_ylim(0,ticks[-1]-offset+.3)
    ax.set_theta_zero_location('N'); ax.set_theta_direction(-1)
    ax.set_xticks(np.arange(4)*np.pi/2,['Halving','52,500','105,000','157,500'])
    ax.set_title('Bitcoin Halving Spiral • one turn = 210,000 blocks',pad=24)
    ax.legend(loc='lower center',bbox_to_anchor=(.5,-.17),ncol=1,fontsize=8)
    fig.savefig(folder/'spiral.png',bbox_inches='tight'); plt.close(fig)

    def axes(title,ylabel):
        fig,ax=plt.subplots(figsize=(12,5.8)); ax.set(title=title,xlabel='Date (UTC)',ylabel=ylabel)
        locator=mdates.AutoDateLocator(minticks=4,maxticks=9)
        ax.xaxis.set_major_locator(locator); ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))
        top=ax.secondary_xaxis('top',functions=(cal.to_block,cal.to_day))
        top.set_xlabel('Block height'); top.xaxis.set_major_formatter(FuncFormatter(lambda x,_:f'{x:,.0f}'))
        ax.grid(alpha=.22)
        return fig,ax
    def save(fig,ax,name):
        ax.legend(loc='best',fontsize=8); fig.tight_layout(rect=(0,.045,1,1) if name=='cycle-floor.png' else None); fig.savefig(folder/name,bbox_inches='tight'); plt.close(fig)

    fig,ax=axes('Distance to previous halving spiral turn','Price ratio P(h) / P(h − 210,000)')
    ax.plot(cal.to_day(k),ratio,lw=1,color='#356b9c',label='Historical ratio'); ax.axhline(1,color='#b23b32',ls='--',label='Contact (ratio = 1)')
    ax.axhline(factor,color='#c78a25',ls=':',label=f'All-time minimum {factor:.4f}×'); ax.scatter(cal.to_day(k[j]),factor,color='#b23b32',zorder=5)
    ax.set_yscale('log'); ax.set_xlim(cal.to_day(k[0]),cal.to_day(k[-1])); save(fig,ax,'distance.png')

    # Include all breakpoints from previous and present price curves in the cycle.
    x=np.unique(np.concatenate([k,f,[start,end]])); x=x[(x>=start)&(x<=end)]
    y=price_at(x-CYCLE,h,lp); a=price_at(x,h,lp)
    fig,ax=axes('Current cycle: BTC price and conditional spiral floors','BTC price (USD)')
    ax.plot(cal.to_day(x),a,color='#356b9c',lw=1.5,label='BTC price'); ax.plot(cal.to_day(x),y,color='#b23b32',lw=1.3,label='Contact floor (0% gap)')
    ax.plot(cal.to_day(x),y*factor,color='#c78a25',lw=1.3,label=f'Historical minimum ratio ({pct(factor)})')
    ax.axvspan(cal.to_day(h[-1]),cal.to_day(end),color='#eeeeee',alpha=.6,label='Future / estimated dates'); ax.axvline(cal.to_day(h[-1]),color='#777777',ls=':')
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x,_:f'${x:,.0f}')); ax.set_xlim(cal.to_day(start),cal.to_day(end))
    ax.set_xlabel(f'Date (UTC) · next halving: {cal.label(end)}')
    fig.text(.5,.015,f'Future dates estimated at {cal.rate:.2f} blocks/day (last {cal.window} days).',ha='center',fontsize=9)
    fig.subplots_adjust(bottom=.15)
    save(fig,ax,'cycle-floor.png')

    fig,ax=axes('Bitcoin price: conditional scenario corridor through next halving','BTC price (USD)')
    fx=cal.to_day(f)
    ax.plot(cal.to_day(x),a,color='#356b9c',lw=1.5,label='BTC price (daily data)')
    ax.fill_between(fx,floor*q10,floor*q90,color='#5795c8',alpha=.23,label=f'10th–90th percentile scenarios ({q10:.2f}–{q90:.2f}×)')
    ax.plot(fx,floor*q50,color='#d98219',lw=1.6,label=f'Median scenario ({q50:.2f}×)')
    ax.plot(fx,floor*factor,color='#37814d',ls='--',lw=1.2,label=f'Historical minimum ({factor:.2f}×)')
    ax.plot(fx,floor,color='#b23b32',ls=':',lw=1.3,label='Contact floor (1×)')
    ax.axvline(cal.to_day(h[-1]),color='#777777',ls='--',label='Last observed day / start of projection')
    ax.set_xlim(cal.to_day(start),cal.to_day(end)); ax.set_ylim(bottom=0)
    ax.set_xlabel(f'Date (UTC) · next halving: {cal.label(end)}')
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_:f'${v:,.0f}'))
    fig.text(.5,.015,f'Future dates estimated at {cal.rate:.2f} blocks/day (last {cal.window} days). Descriptive scenarios, not a prediction interval.',ha='center',fontsize=9)
    ax.legend(loc='upper left',fontsize=8); fig.tight_layout(rect=(0,.045,1,1)); fig.savefig(folder/'price-corridor.png',bbox_inches='tight'); plt.close(fig)

    fig,ax=plt.subplots(figsize=(10.5,5.2)); ax.set(title='Halving cycles aligned by block phase',xlabel='Blocks since halving',ylabel='BTC price (USD)')
    for i in np.unique(h//CYCLE):
        xx=np.unique(np.concatenate([h[(h>=i*CYCLE)&(h<=(i+1)*CYCLE)], [i*CYCLE,(i+1)*CYCLE]])); yy=price_at(xx,h,lp)
        ax.plot(xx-i*CYCLE,yy,label=f'{bn(i*CYCLE)}–{bn((i+1)*CYCLE)} | {cal.range_label(i*CYCLE,(i+1)*CYCLE)}',color=colors(int(i)%10))
    ax.set_yscale('log'); ax.grid(alpha=.22); ax.xaxis.set_major_formatter(FuncFormatter(lambda x,_:f'{x:,.0f}')); save(fig,ax,'aligned-cycles.png')

    # Cycle minima include the endpoint as the limit of each completed cycle.
    summaries=[]
    for i in range(int(k[0]//CYCLE),int(k[-1]//CYCLE)+1):
        mask=(k>=i*CYCLE)&(k<=(i+1)*CYCLE); indices=np.flatnonzero(mask)
        m=indices[np.argmin(ratio[indices])]
        coverage='complete' if k[0]<=i*CYCLE and k[-1]>=(i+1)*CYCLE else 'partial'
        summaries.append((i,m,coverage))
    fig,ax=plt.subplots(figsize=(8.5,4.4)); vals=[ratio[m] for _,m,_ in summaries]
    bars=ax.bar([f'Cycle {i}\n{cal.label(k[m])}' for i,m,_ in summaries],vals,color='#c78a25'); ax.bar_label(bars,labels=[pct(v) for v in vals],padding=4); ax.set_ylim(0,max(vals)*1.2); ax.axhline(1,color='#b23b32',ls='--'); ax.set(title='Minimum distance by halving cycle',xlabel='Cycle and UTC date of minimum',ylabel='Minimum price ratio'); ax.grid(axis='y',alpha=.2); fig.tight_layout(); fig.savefig(folder/'cycle-minima.png',bbox_inches='tight'); plt.close(fig)

    m=int(np.argmin(floor)); M=int(np.argmax(floor))
    status='No contact in the interpolated historical series.' if factor>1 else 'Contact or overlap detected in the interpolated historical series.'
    lines=['# Bitcoin Halving Spiral Floor','',f'**Data through:** {dates[-1]} (closed UTC day) · **Block:** {bn(h[-1])}',f'**Source snapshot:** {data.get("generated_at","unknown")}', '',status,'', '## Current metrics','', '| Metric | Value |','|---|---:|',f'| BTC price | {usd(p[-1])} |',f'| Price 210,000 blocks earlier / contact floor | {usd(prev[-1])} |',f'| Current gap | {pct(current_ratio)} |',f'| All-time minimum gap | **{pct(factor)}** |',f'| Calibrated floor at latest block | {usd(prev[-1]*factor)} |',f'| Remaining blocks to next halving | {bn(end-h[-1])} |',f'| Estimated next halving date | {cal.label(end)} |',f'| Date projection rate (last {cal.window} days) | {cal.rate:.2f} blocks/day |',f'| Daily prices | {len(h):,} |',f'| Evaluated interpolation breakpoints | {len(k):,} |',f'| Breakpoints at or below contact | {np.count_nonzero(ratio<=1):,} |','', '## Historical minimum','',f'Block **{bn(k[j])}** ({cal.label(k[j])}): {usd(now[j])} vs. {usd(prev[j])} at block {bn(k[j]-CYCLE)} ({cal.label(k[j]-CYCLE)}).','', '| Cycle (blocks) | Coverage | Minimum block | Date | Ratio | Gap |','|---|---|---:|---|---:|---:|']
    for i,midx,coverage in summaries:
        lines.append(f'| {bn(i*CYCLE)}–{bn((i+1)*CYCLE)} | {coverage} | {bn(k[midx])} | {cal.label(k[midx])} | {ratio[midx]:.6f}× | {pct(ratio[midx])} |')
    lines+=['','## Conditional floor through next halving','',f'For the interval from the latest observation to block {bn(end)} (inclusive):','', '| Extremum | Block | Date (UTC) | Contact floor | Calibrated floor |','|---|---:|---|---:|---:|',f'| Minimum | {bn(f[m])} | {cal.label(f[m])} | {usd(floor[m])} | {usd(floor[m]*factor)} |',f'| Maximum | {bn(f[M])} | {cal.label(f[M])} | {usd(floor[M])} | {usd(floor[M]*factor)} |',f'| Next halving | {bn(f[-1])} | {cal.label(f[-1])} | {usd(floor[-1])} | {usd(floor[-1]*factor)} |','', '### Block checkpoints','', '| Block | Date (UTC) | Contact floor | Calibrated floor | 10th percentile | Median | 90th percentile |','|---:|---|---:|---:|---:|---:|---:|']
    for z in np.unique(np.r_[h[-1],np.arange((h[-1]//10000+1)*10000,end,10000),end]):
        v=float(price_at(z-CYCLE,h,lp)); lines.append(f'| {bn(z)} | {cal.label(z)} | {usd(v)} | {usd(v*factor)} | {usd(v*q10)} | {usd(v*q50)} | {usd(v*q90)} |')
    lines+=['','## Conditional price corridor','',f'Ratios from {n_quantiles:,} equally weighted block heights in the observed current cycle: 10th percentile **{q10:.6f}×**, median **{q50:.6f}×**, 90th percentile **{q90:.6f}×**. Each factor multiplies the price exactly 210,000 blocks earlier. This is a descriptive scenario range, not an 80% prediction interval. The factors update as new observations arrive.','',f'Date projection: {cal.rate:.6f} blocks/day, measured over the latest {cal.window} complete daily intervals, anchored to the nominal end of {dates[-1]} UTC at block {bn(h[-1])}. Future dates are estimates and may shift daily.','', 'Historical date labels use UTC source days: each block is assigned to the first day whose closing block height reaches or exceeds it. These are day-bucket assignments, not individually verified block timestamps. Calendar chart axes use a continuous mapping between daily observations for readability. Only projected dates carry the (est.) suffix. Aligned cycles and the spiral retain block phase as their axis; their legends show the observed date ranges.']
    for title,name in [('Halving spiral','spiral.png'),('Aligned cycles','aligned-cycles.png'),('Historical distance','distance.png'),('Cycle minimum gaps','cycle-minima.png'),('Current cycle and floor curves','cycle-floor.png'),('Conditional price corridor','price-corridor.png')]:
        lines+=['',f'## {title}','',f'![{title}](charts/btc-spiral-floor/{name})']
    lines+=['','## Method and limitations','','- A revolution is exactly 210,000 blocks, not four calendar years. Prices are interpolated linearly in log USD price between the daily end-of-day block heights; no extrapolation of observed prices.','- Ratio R(h) = P(h) / P(h − 210,000). Gap = (R − 1) × 100%. The union of both curves’ breakpoints and cycle boundaries captures extrema of this continuous piecewise log-linear model. Calendar dates are for display only and never enter the price calculations. Completed cycle intervals include their closing boundary.','- Contact floor = previous cycle price. Calibrated floor = previous cycle price × historical minimum ratio. These are conditional scenarios, not guaranteed supports. The latter is fitted in-sample, may decline as new data arrive and is not an out-of-sample forecast. If R ≤ 1, the strict no-contact hypothesis has failed in this model.','- Daily data cannot exclude intraday or individual-block contacts. The source uses miner timestamps for daily block heights.','- Raw input data are not republished here. Data attribution: [Black Almanak – BTC Block Height]('+SOURCE+'); prices from [Coin Metrics Community Data](https://coinmetrics.io/community-data/) (CC BY-NC 4.0). [Source methodology](https://blackalmanak.com/methodology/). Non-commercial use; review source terms before redistribution.','','Generated automatically by `btc_spiral_floor_analysis.py`.','']
    (out/'Show-Charts.md').write_text('\n'.join(lines),encoding='utf-8')
    print(f'{dates[-1]} | {len(h)} daily prices | minimum gap {pct(factor)} at {k[j]}')


def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--input',type=Path,help='Local JSON instead of download'); ap.add_argument('--url',default=URL); ap.add_argument('--date-window',type=int,default=90,help='Trailing days used to estimate blocks/day'); ap.add_argument('--output',type=Path,default=ROOT); ap.add_argument('--max-age-days',type=int,default=3,help='Reject stale downloads; local input is exempt'); args=ap.parse_args()
    data=load_data(args.input,args.url)
    dates,_,_=parse_data(data)
    if not args.input:
        age=(datetime.now(timezone.utc).date()-dates[-1]).days
        if age<1 or age>args.max_age_days: raise ValueError(f'Unexpected latest closed day {dates[-1]} (age={age})')
    args.output.mkdir(parents=True,exist_ok=True); render(data,args.output,args.date_window)

if __name__=='__main__': main()
