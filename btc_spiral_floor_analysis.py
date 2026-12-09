#!/usr/bin/env python3
"""Bitcoin halving spiral analysis with floor, corridor and macro overlays."""
import argparse
import json
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

CYCLE = 210_000
URL = 'https://blackalmanak.com/data/charts/bitcoin-block-height.json'
SOURCE = 'https://blackalmanak.com/bitcoin/block-height/'
ROOT = Path(__file__).resolve().parent

MACRO_EVENTS = [
    dict(date='2010-11-03', label='Fed QE2', family='Fed', amount_bn=600, unit='USD bn', note='Treasury purchases announced'),
    dict(date='2011-12-21', label='ECB LTRO I', family='ECB', amount_bn=489, unit='EUR bn', note='3-year LTRO allotment'),
    dict(date='2012-02-29', label='ECB LTRO II', family='ECB', amount_bn=530, unit='EUR bn', note='Second 3-year LTRO allotment'),
    dict(date='2015-01-22', label='ECB APP', family='ECB', amount_bn=60, unit='EUR bn/month', note='Monthly purchase pace at launch'),
    dict(date='2020-03-15', label='Fed COVID QE', family='Fed', amount_bn=700, unit='USD bn', note='Emergency QE relaunch'),
    dict(date='2020-03-18', label='ECB PEPP', family='ECB', amount_bn=750, unit='EUR bn', note='Pandemic Emergency Purchase Programme'),
    dict(date='2020-06-04', label='ECB PEPP +600', family='ECB', amount_bn=600, unit='EUR bn', note='PEPP envelope expansion'),
    dict(date='2020-12-10', label='ECB PEPP +500', family='ECB', amount_bn=500, unit='EUR bn', note='PEPP envelope expansion'),
    dict(date='2023-03-12', label='Fed BTFP', family='Fed', amount_bn=25, unit='USD bn (backstop)', note='Treasury backstop for BTFP'),
]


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
    h = np.asarray(h, dtype=np.int64)
    p = np.asarray(p, dtype=float)
    if np.any(np.diff(h) <= 0) or not np.all(np.isfinite(p)) or np.any(p <= 0):
        raise ValueError('Block heights must increase and prices must be finite and positive')
    if any((b - a).days != 1 for a, b in zip(dates, dates[1:])):
        raise ValueError('Missing or unordered daily prices; refusing to bridge data gaps')
    if h[-1] - h[0] < CYCLE:
        raise ValueError('Not enough history for a complete revolution')
    return list(dates), h, p


def price_at(x, h, logp):
    return np.exp(np.interp(x, h, logp, left=np.nan, right=np.nan))


def compare(h, p):
    start, end = h[0] + CYCLE, h[-1]
    boundaries = np.arange((start // CYCLE + 1) * CYCLE, end + 1, CYCLE)
    k = np.unique(np.concatenate([h, h + CYCLE, boundaries, [start, end]]))
    k = k[(k >= start) & (k <= end)]
    lp = np.log(p)
    prev = price_at(k - CYCLE, h, lp)
    now = price_at(k, h, lp)
    return k, now, prev, now / prev


def future_floor(h, p):
    end = (h[-1] // CYCLE + 1) * CYCLE
    k = np.unique(np.concatenate([h + CYCLE, [h[-1], end]]))
    k = k[(k >= h[-1]) & (k <= end)]
    return k, price_at(k - CYCLE, h, np.log(p))


def usd(x):
    return f'${x:,.2f}'


def pct(x):
    return f'{(x - 1) * 100:+.4f}%'


def bn(x):
    return f'{int(x):,}'


class BlockCalendar:
    """Source-day labels for historical blocks and projected dates for future blocks."""

    def __init__(self, dates, h, window=90):
        if window < 1:
            raise ValueError('Date projection window must be positive')
        self.dates = dates
        self.h = np.asarray(h)
        self.days = np.asarray(mdates.date2num(dates), dtype=float) + 86399 / 86400
        self.window = min(window, len(h) - 1)
        self.rate = (h[-1] - h[-1 - self.window]) / self.window

    def to_day(self, x):
        x = np.asarray(x, dtype=float)
        y = np.interp(x, self.h, self.days)
        y = np.where(x > self.h[-1], self.days[-1] + (x - self.h[-1]) / self.rate, y)
        first_rate = (self.h[1] - self.h[0]) / (self.days[1] - self.days[0])
        return np.where(x < self.h[0], self.days[0] + (x - self.h[0]) / first_rate, y)

    def to_block(self, y):
        y = np.asarray(y, dtype=float)
        x = np.interp(y, self.days, self.h)
        x = np.where(y > self.days[-1], self.h[-1] + (y - self.days[-1]) * self.rate, x)
        first_rate = (self.h[1] - self.h[0]) / (self.days[1] - self.days[0])
        return np.where(y < self.days[0], self.h[0] + (y - self.days[0]) * first_rate, x)

    def label(self, x):
        if x < self.h[0]:
            return 'before price history'
        if x > self.h[-1]:
            d = mdates.num2date(float(self.to_day(x))).date().isoformat()
            return f'{d} (est.)'
        idx = int(np.searchsorted(self.h, x, side='left'))
        return self.dates[idx].isoformat()

    def range_label(self, start, end):
        a, b = max(start, self.h[0]), min(end, self.h[-1])
        return f'{self.label(a)} – {self.label(b)}'


@dataclass
class MacroPoint:
    when: date
    label: str
    family: str
    amount_bn: float
    unit: str
    note: str
    block: float
    price: float


def corridor_factors(h, p):
    start = max(h[-1] // CYCLE * CYCLE, h[0] + CYCLE)
    x = np.arange(start, h[-1] + 1)
    lp = np.log(p)
    r = price_at(x, h, lp) / price_at(x - CYCLE, h, lp)
    return np.quantile(r, [0.1, 0.5, 0.9]), len(x)


def event_points(dates, h, p, event_defs=MACRO_EVENTS):
    date_nums = np.asarray([mdates.date2num(d) for d in dates], dtype=float)
    blocks = np.interp(date_nums, date_nums, h)
    logp = np.log(p)
    out = []
    for ev in event_defs:
        d = date.fromisoformat(ev['date'])
        dn = mdates.date2num(d)
        if dn < date_nums[0] or dn > date_nums[-1]:
            continue
        block = float(np.interp(dn, date_nums, h))
        price = float(price_at(block, h, logp))
        out.append(MacroPoint(d, ev['label'], ev['family'], float(ev['amount_bn']), ev['unit'], ev['note'], block, price))
    return out


def cycle_summaries(k, ratio):
    out = []
    for i in range(int(k[0] // CYCLE), int(k[-1] // CYCLE) + 1):
        mask = (k >= i * CYCLE) & (k <= (i + 1) * CYCLE)
        idx = np.flatnonzero(mask)
        if len(idx) == 0:
            continue
        m = idx[np.argmin(ratio[idx])]
        coverage = 'complete' if k[0] <= i * CYCLE and k[-1] >= (i + 1) * CYCLE else 'partial'
        out.append((i, m, coverage))
    return out


def minimum_log_gap_series(k, ratio):
    series = []
    for i, m, coverage in cycle_summaries(k, ratio):
        series.append(dict(cycle=i, min_ratio=float(ratio[m]), log_gap=float(np.log10(ratio[m])), index=float(i - (k[0] // CYCLE)), coverage=coverage, block=int(k[m])))
    return series


def fit_decay(series):
    arr = np.asarray([s['log_gap'] for s in series], dtype=float)
    x = np.arange(len(arr), dtype=float)
    mask = arr > 0
    if mask.sum() < 2:
        return None
    b, a = np.polyfit(x[mask], np.log(arr[mask]), 1)
    fitted = np.exp(a + b * x)
    return dict(a=float(np.exp(a)), b=float(b), fitted=fitted)


def setup_time_axes(cal, title, ylabel):
    fig, ax = plt.subplots(figsize=(12, 5.8))
    ax.set(title=title, xlabel='Date (UTC)', ylabel=ylabel)
    locator = mdates.AutoDateLocator(minticks=4, maxticks=9)
    ax.xaxis.set_major_locator(locator)
    ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))
    top = ax.secondary_xaxis('top', functions=(cal.to_block, cal.to_day))
    top.set_xlabel('Block height')
    top.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f'{x:,.0f}'))
    ax.grid(alpha=0.22)
    return fig, ax


def render(data, out, date_window=90):
    dates, h, p = parse_data(data)
    cal = BlockCalendar(dates, h, date_window)
    event_pts = event_points(dates, h, p)
    (q10, q50, q90), n_quantiles = corridor_factors(h, p)
    k, now, prev, ratio = compare(h, p)
    summaries = cycle_summaries(k, ratio)
    log_series = minimum_log_gap_series(k, ratio)
    decay = fit_decay(log_series)

    lp = np.log(p)
    j = int(np.argmin(ratio))
    factor = float(ratio[j])
    f, floor = future_floor(h, p)
    start = h[-1] // CYCLE * CYCLE
    end = start + CYCLE
    current_ratio = float(ratio[-1])
    folder = out / 'charts' / 'btc-spiral-floor'
    folder.mkdir(parents=True, exist_ok=True)

    plt.rcParams.update({'figure.facecolor': 'white', 'axes.facecolor': 'white', 'axes.spines.top': False, 'axes.spines.right': False, 'font.size': 10, 'axes.titleweight': 'bold', 'savefig.dpi': 160})
    colors = plt.get_cmap('tab10')
    event_colors = {'Fed': '#b23b32', 'ECB': '#356b9c'}

    # Spiral
    fig, ax = plt.subplots(figsize=(8, 8), subplot_kw={'projection': 'polar'})
    offset = np.floor(np.log10(p.min())) - 1
    theta = 2 * np.pi * h / CYCLE
    ax.plot(theta, np.log10(p) - offset, color='#e78b23', lw=.8)
    for i in np.unique(h // CYCLE):
        mask = h // CYCLE == i
        ax.plot(theta[mask], np.log10(p[mask]) - offset, lw=1.5, color=colors(int(i) % 10), label=f'{bn(i*CYCLE)}–{bn((i+1)*CYCLE)} | {cal.range_label(i*CYCLE, (i+1)*CYCLE)}')
    ticks = np.arange(np.ceil(np.log10(p.min())), np.ceil(np.log10(p.max())) + 1)
    ax.set_yticks(ticks - offset, [f'${10.**x:,.3g}' if x < 0 else f'${10.**x:,.0f}' for x in ticks])
    ax.set_ylim(0, ticks[-1] - offset + .3)
    ax.set_theta_zero_location('N')
    ax.set_theta_direction(-1)
    ax.set_xticks(np.arange(4) * np.pi / 2, ['Halving', '52,500', '105,000', '157,500'])
    ax.set_title('Bitcoin Halving Spiral • one turn = 210,000 blocks', pad=24)
    ax.legend(loc='lower center', bbox_to_anchor=(.5, -.17), ncol=1, fontsize=8)
    fig.savefig(folder / 'spiral.png', bbox_inches='tight')
    plt.close(fig)

    # Monetary intervention spiral overlay
    fig, ax = plt.subplots(figsize=(8.4, 8.4), subplot_kw={'projection': 'polar'})
    ax.plot(theta, np.log10(p) - offset, color='#d8d8d8', lw=.7, alpha=.8)
    for i in np.unique(h // CYCLE):
        mask = h // CYCLE == i
        ax.plot(theta[mask], np.log10(p[mask]) - offset, lw=1.1, color=colors(int(i) % 10), alpha=.85)
    for ev in event_pts:
        t = 2 * np.pi * ev.block / CYCLE
        r = np.log10(ev.price) - offset
        size = 35 + 25 * np.log10(ev.amount_bn + 1)
        ax.scatter([t], [r], s=size**2/12, color=event_colors.get(ev.family, '#444444'), alpha=.85, edgecolors='white', linewidths=.6)
        ax.annotate(ev.label, xy=(t, r), xytext=(6, 3), textcoords='offset points', fontsize=8)
    ax.set_yticks(ticks - offset, [f'${10.**x:,.3g}' if x < 0 else f'${10.**x:,.0f}' for x in ticks])
    ax.set_ylim(0, ticks[-1] - offset + .3)
    ax.set_theta_zero_location('N')
    ax.set_theta_direction(-1)
    ax.set_xticks(np.arange(4) * np.pi / 2, ['Halving', '52,500', '105,000', '157,500'])
    ax.set_title('Bitcoin spiral with major liquidity interventions', pad=24)
    fed_proxy = plt.Line2D([], [], color=event_colors['Fed'], marker='o', linestyle='None', label='Fed event')
    ecb_proxy = plt.Line2D([], [], color=event_colors['ECB'], marker='o', linestyle='None', label='ECB event')
    ax.legend(handles=[fed_proxy, ecb_proxy], loc='lower center', bbox_to_anchor=(.5, -.1), ncol=2, fontsize=8)
    fig.savefig(folder / 'monetary-intervention-spiral.png', bbox_inches='tight')
    plt.close(fig)

    # Ratio distance
    fig, ax = setup_time_axes(cal, 'Distance to previous halving spiral turn', 'Price ratio P(h) / P(h − 210,000)')
    ax.plot(cal.to_day(k), ratio, lw=1, color='#356b9c', label='Historical ratio')
    ax.axhline(1, color='#b23b32', ls='--', label='Contact (ratio = 1)')
    ax.axhline(factor, color='#c78a25', ls=':', label=f'All-time minimum {factor:.4f}×')
    ax.scatter(cal.to_day(k[j]), factor, color='#b23b32', zorder=5)
    ax.set_yscale('log')
    ax.set_xlim(cal.to_day(k[0]), cal.to_day(k[-1]))
    ax.legend(loc='best', fontsize=8)
    fig.tight_layout()
    fig.savefig(folder / 'distance.png', bbox_inches='tight')
    plt.close(fig)

    # Current cycle and floor
    x = np.unique(np.concatenate([k, f, [start, end]]))
    x = x[(x >= start) & (x <= end)]
    y = price_at(x - CYCLE, h, lp)
    a = price_at(x, h, lp)
    fig, ax = setup_time_axes(cal, 'Current cycle: BTC price and conditional spiral floors', 'BTC price (USD)')
    ax.plot(cal.to_day(x), a, color='#356b9c', lw=1.5, label='BTC price')
    ax.plot(cal.to_day(x), y, color='#b23b32', lw=1.3, label='Contact floor (0% gap)')
    ax.plot(cal.to_day(x), y * factor, color='#c78a25', lw=1.3, label=f'Historical minimum ratio ({pct(factor)})')
    ax.axvspan(cal.to_day(h[-1]), cal.to_day(end), color='#eeeeee', alpha=.6, label='Future / estimated dates')
    ax.axvline(cal.to_day(h[-1]), color='#777777', ls=':')
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f'${v:,.0f}'))
    ax.set_xlim(cal.to_day(start), cal.to_day(end))
    ax.set_xlabel(f'Date (UTC) · next halving: {cal.label(end)}')
    fig.text(.5, .015, f'Future dates estimated at {cal.rate:.2f} blocks/day (last {cal.window} days).', ha='center', fontsize=9)
    ax.legend(loc='best', fontsize=8)
    fig.tight_layout(rect=(0, .045, 1, 1))
    fig.savefig(folder / 'cycle-floor.png', bbox_inches='tight')
    plt.close(fig)

    # Corridor
    fig, ax = setup_time_axes(cal, 'Bitcoin price: conditional scenario corridor through next halving', 'BTC price (USD)')
    fx = cal.to_day(f)
    ax.plot(cal.to_day(x), a, color='#356b9c', lw=1.5, label='BTC price (daily data)')
    ax.fill_between(fx, floor * q10, floor * q90, color='#5795c8', alpha=.23, label=f'10th–90th percentile scenarios ({q10:.2f}–{q90:.2f}×)')
    ax.plot(fx, floor * q50, color='#d98219', lw=1.6, label=f'Median scenario ({q50:.2f}×)')
    ax.plot(fx, floor * factor, color='#37814d', ls='--', lw=1.2, label=f'Historical minimum ({factor:.2f}×)')
    ax.plot(fx, floor, color='#b23b32', ls=':', lw=1.3, label='Contact floor (1×)')
    ax.axvline(cal.to_day(h[-1]), color='#777777', ls='--', label='Last observed day / start of projection')
    ax.set_xlim(cal.to_day(start), cal.to_day(end))
    ax.set_ylim(bottom=0)
    ax.set_xlabel(f'Date (UTC) · next halving: {cal.label(end)}')
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f'${v:,.0f}'))
    fig.text(.5, .015, f'Future dates estimated at {cal.rate:.2f} blocks/day (last {cal.window} days). Descriptive scenarios, not a prediction interval.', ha='center', fontsize=9)
    ax.legend(loc='upper left', fontsize=8)
    fig.tight_layout(rect=(0, .045, 1, 1))
    fig.savefig(folder / 'price-corridor.png', bbox_inches='tight')
    plt.close(fig)

    # aligned cycles
    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    ax.set(title='Halving cycles aligned by block phase', xlabel='Blocks since halving', ylabel='BTC price (USD)')
    for i in np.unique(h // CYCLE):
        xx = np.unique(np.concatenate([h[(h >= i * CYCLE) & (h <= (i + 1) * CYCLE)], [i * CYCLE, (i + 1) * CYCLE]]))
        yy = price_at(xx, h, lp)
        ax.plot(xx - i * CYCLE, yy, label=f'{bn(i*CYCLE)}–{bn((i+1)*CYCLE)} | {cal.range_label(i*CYCLE, (i+1)*CYCLE)}', color=colors(int(i) % 10))
    ax.set_yscale('log')
    ax.grid(alpha=.22)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:,.0f}'))
    ax.legend(loc='best', fontsize=8)
    fig.tight_layout()
    fig.savefig(folder / 'aligned-cycles.png', bbox_inches='tight')
    plt.close(fig)

    # Cycle minima
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    vals = [ratio[m] for _, m, _ in summaries]
    bars = ax.bar([f'Cycle {i}\n{cal.label(k[m])}' for i, m, _ in summaries], vals, color='#c78a25')
    ax.bar_label(bars, labels=[pct(v) for v in vals], padding=4)
    ax.set_ylim(0, max(vals) * 1.2)
    ax.axhline(1, color='#b23b32', ls='--')
    ax.set(title='Minimum distance by halving cycle', xlabel='Cycle and UTC date of minimum', ylabel='Minimum price ratio')
    ax.grid(axis='y', alpha=.2)
    fig.tight_layout()
    fig.savefig(folder / 'cycle-minima.png', bbox_inches='tight')
    plt.close(fig)

    # Asymptotic convergence chart
    fig, ax = plt.subplots(figsize=(9.2, 5.1))
    xidx = np.arange(len(log_series), dtype=float)
    ylog = np.asarray([s['log_gap'] for s in log_series])
    labels = [f"{bn(s['cycle']*CYCLE)}–{bn((s['cycle']+1)*CYCLE)}" for s in log_series]
    ax.plot(xidx, ylog, marker='o', lw=1.6, color='#356b9c', label='Observed minimum log-gap')
    if decay:
        ax.plot(xidx, decay['fitted'], ls='--', color='#c78a25', label='Exponential fit')
    ax.axhline(0, color='#b23b32', ls=':', label='Contact on a log scale')
    for xi, yi, s in zip(xidx, ylog, log_series):
        ax.annotate(f"{yi:.3f}\n{cal.label(s['block'])}", (xi, yi), xytext=(0, 8), textcoords='offset points', ha='center', fontsize=8)
    ax.set_xticks(xidx, labels)
    ax.set_ylabel('log10(P(h) / P(h − 210,000)) at cycle minimum')
    ax.set_xlabel('Halving cycle')
    ax.set_title('Asymptotic convergence hypothesis')
    ax.grid(alpha=.22)
    ax.legend(loc='best', fontsize=8)
    fig.tight_layout()
    fig.savefig(folder / 'asymptotic-convergence.png', bbox_inches='tight')
    plt.close(fig)

    # Bitcoin vs Fiat spiral comparison (conceptual research view)
    fig = plt.figure(figsize=(13, 6.2))
    ax1 = fig.add_subplot(1, 2, 1, projection='polar')
    ax1.plot(theta, np.log10(p) - offset, color='#356b9c', lw=1.2)
    ax1.set_theta_zero_location('N')
    ax1.set_theta_direction(-1)
    ax1.set_xticks(np.arange(4) * np.pi / 2, ['Halving', '52,500', '105,000', '157,500'])
    ax1.set_yticks(ticks - offset, [f'${10.**x:,.0f}' if x >= 0 else f'${10.**x:,.3g}' for x in ticks])
    ax1.set_title('Bitcoin price spiral\n(order around a fixed 210k-block cadence)', pad=20)

    ax2 = fig.add_subplot(1, 2, 2, projection='polar')
    if event_pts:
        ev_theta = np.array([2 * np.pi * ev.block / CYCLE for ev in event_pts])
        ev_r_raw = np.log10(np.array([ev.amount_bn for ev in event_pts]))
        ev_r = ev_r_raw - ev_r_raw.min() + 0.8
        ax2.plot(ev_theta, ev_r, color='#888888', lw=.9, alpha=.7)
        for ev, t, r in zip(event_pts, ev_theta, ev_r):
            ax2.scatter([t], [r], color=event_colors.get(ev.family, '#444444'), s=70)
            ax2.annotate(ev.label, xy=(t, r), xytext=(5, 4), textcoords='offset points', fontsize=7)
        ax2.set_yticks(np.linspace(ev_r.min(), ev_r.max(), min(4, len(event_pts))))
        tick_vals = np.interp(ax2.get_yticks(), [ev_r.min(), ev_r.max()], [10 ** ev_r_raw.min(), 10 ** ev_r_raw.max()])
        ax2.set_yticklabels([f'{v:,.0f} bn' for v in tick_vals])
    ax2.set_theta_zero_location('N')
    ax2.set_theta_direction(-1)
    ax2.set_xticks(np.arange(4) * np.pi / 2, ['Halving', '52,500', '105,000', '157,500'])
    ax2.set_title('Fiat liquidity intervention spiral\n(event-based, irregular and illustrative)', pad=20)
    fig.suptitle('Bitcoin order vs. fiat liquidity interventions', y=.98, fontsize=13, fontweight='bold')
    fig.text(.5, .02, 'Left: observed BTC price path in halving-block time. Right: selected central-bank intervention events sized by announced envelope / backstop. The right panel is an event-study visual aid, not a complete monetary aggregate.', ha='center', fontsize=9)
    fig.tight_layout(rect=(0, .05, 1, .96))
    fig.savefig(folder / 'bitcoin-vs-fiat-spirals.png', bbox_inches='tight')
    plt.close(fig)

    m = int(np.argmin(floor))
    M = int(np.argmax(floor))
    status = 'No contact in the interpolated historical series.' if factor > 1 else 'Contact or overlap detected in the interpolated historical series.'

    lines = [
        '# Bitcoin Halving Spiral Floor', '',
        f'**Data through:** {dates[-1]} (closed UTC day) · **Block:** {bn(h[-1])}',
        f'**Source snapshot:** {data.get("generated_at", "unknown")}', '',
        status, '',
        '## Current metrics', '',
        '| Metric | Value |', '|---|---:|',
        f'| BTC price | {usd(p[-1])} |',
        f'| Price 210,000 blocks earlier / contact floor | {usd(prev[-1])} |',
        f'| Current gap | {pct(current_ratio)} |',
        f'| All-time minimum gap | **{pct(factor)}** |',
        f'| Minimum log-gap | **{np.log10(factor):.6f}** |',
        f'| Calibrated floor at latest block | {usd(prev[-1]*factor)} |',
        f'| Remaining blocks to next halving | {bn(end-h[-1])} |',
        f'| Estimated next halving date | {cal.label(end)} |',
        f'| Date projection rate (last {cal.window} days) | {cal.rate:.2f} blocks/day |',
        f'| Daily prices | {len(h):,} |',
        f'| Evaluated interpolation breakpoints | {len(k):,} |',
        f'| Breakpoints at or below contact | {np.count_nonzero(ratio<=1):,} |',
        '',
        '## Research hypothesis A: asymptotic convergence', '',
        'Working thesis: successive Bitcoin spiral turns approach each other on a logarithmic scale. The relevant observable is `log10(P(h) / P(h − 210,000))`. A value of 0 means exact contact; positive values mean separation.', '',
        '| Cycle (blocks) | Coverage | Minimum block | Date | Min ratio | Min log-gap | Gap |',
        '|---|---|---:|---|---:|---:|---:|'
    ]
    for i, midx, coverage in summaries:
        lines.append(f'| {bn(i*CYCLE)}–{bn((i+1)*CYCLE)} | {coverage} | {bn(k[midx])} | {cal.label(k[midx])} | {ratio[midx]:.6f}× | {np.log10(ratio[midx]):.6f} | {pct(ratio[midx])} |')
    if decay:
        half_life = np.log(0.5) / decay['b'] if decay['b'] < 0 else float('nan')
        lines += ['', f'Illustrative exponential fit of the minimum log-gap: `D_min(n) ≈ {decay["a"]:.4f} · exp({decay["b"]:.4f} · n)` with cycle index `n` starting at the first fully observed comparison cycle.', f'Implied half-life of the log-gap under this fit: **{half_life:.2f} cycles**. This fit is descriptive only and based on very few cycles.']

    lines += ['', '## Historical minimum', '', f'Block **{bn(k[j])}** ({cal.label(k[j])}): {usd(now[j])} vs. {usd(prev[j])} at block {bn(k[j]-CYCLE)} ({cal.label(k[j]-CYCLE)}).', '',
              '## Conditional floor through next halving', '', f'For the interval from the latest observation to block {bn(end)} (inclusive):', '',
              '| Extremum | Block | Date (UTC) | Contact floor | Calibrated floor |', '|---|---:|---|---:|---:|',
              f'| Minimum | {bn(f[m])} | {cal.label(f[m])} | {usd(floor[m])} | {usd(floor[m]*factor)} |',
              f'| Maximum | {bn(f[M])} | {cal.label(f[M])} | {usd(floor[M])} | {usd(floor[M]*factor)} |',
              f'| Next halving | {bn(f[-1])} | {cal.label(f[-1])} | {usd(floor[-1])} | {usd(floor[-1]*factor)} |', '',
              '### Block checkpoints', '',
              '| Block | Date (UTC) | Contact floor | Calibrated floor | 10th percentile | Median | 90th percentile |', '|---:|---|---:|---:|---:|---:|---:|']
    for z in np.unique(np.r_[h[-1], np.arange((h[-1] // 10000 + 1) * 10000, end, 10000), end]):
        v = float(price_at(z - CYCLE, h, lp))
        lines.append(f'| {bn(z)} | {cal.label(z)} | {usd(v)} | {usd(v*factor)} | {usd(v*q10)} | {usd(v*q50)} | {usd(v*q90)} |')

    lines += ['', '## Conditional price corridor', '', f'Ratios from {n_quantiles:,} equally weighted block heights in the observed current cycle: 10th percentile **{q10:.6f}×**, median **{q50:.6f}×**, 90th percentile **{q90:.6f}×**. Each factor multiplies the price exactly 210,000 blocks earlier. This is a descriptive scenario range, not an 80% prediction interval.', '',
              '## Research hypothesis B: Bitcoin order vs. fiat liquidity', '',
              'Interpretative thesis: Bitcoin appears to move toward a clearer block-time order, while fiat crisis management requires repeated and potentially growing interventions. The charts below do **not** prove this claim; they are research visuals meant to help inspect the idea.', '',
              '| Date | Institution | Event | Announced envelope / backstop | BTC price | Block (approx.) |', '|---|---|---|---:|---:|---:|']
    for ev in event_pts:
        lines.append(f'| {ev.when.isoformat()} | {ev.family} | {ev.label} | {ev.amount_bn:,.0f} {ev.unit} | {usd(ev.price)} | {bn(ev.block)} |')

    for title, name in [
        ('Halving spiral', 'spiral.png'),
        ('Aligned cycles', 'aligned-cycles.png'),
        ('Historical distance', 'distance.png'),
        ('Cycle minimum gaps', 'cycle-minima.png'),
        ('Current cycle and floor curves', 'cycle-floor.png'),
        ('Conditional price corridor', 'price-corridor.png'),
        ('Asymptotic convergence', 'asymptotic-convergence.png'),
        ('Monetary intervention spiral', 'monetary-intervention-spiral.png'),
        ('Bitcoin vs. fiat spirals', 'bitcoin-vs-fiat-spirals.png'),
    ]:
        lines += ['', f'## {title}', '', f'![{title}](charts/btc-spiral-floor/{name})']

    lines += ['', '## Method and limitations', '',
              '- A revolution is exactly 210,000 blocks, not four calendar years. Prices are interpolated linearly in log USD price between the daily end-of-day block heights; no extrapolation of observed prices.',
              '- Ratio `R(h) = P(h) / P(h − 210,000)`. Gap = `(R − 1) × 100%`. The union of both curves’ breakpoints and cycle boundaries captures extrema of this continuous piecewise log-linear model. Calendar dates are for display only and never enter the price calculations.',
              '- Historical date labels use UTC source days without a suffix. Future dates are estimated (`est.`) from recent average block production.',
              '- The asymptotic-convergence fit is descriptive and based on very few cycles. It should be read as a hypothesis generator, not as a validated law.',
              '- The macro / fiat charts use a hand-curated list of selected public interventions. Event envelopes, monthly purchase rates, allotments and backstops are not fully comparable across institutions or time. These charts are therefore illustrative event studies, not a complete monetary aggregate or a proof that a “fiat spiral dissolves”.',
              '- Daily data cannot exclude intraday or individual-block contacts. The source uses miner timestamps for daily block heights.',
              f'- Raw input data are not republished here. Data attribution: [Black Almanak – BTC Block Height]({SOURCE}); prices from [Coin Metrics Community Data](https://coinmetrics.io/community-data/) (CC BY-NC 4.0). [Source methodology](https://blackalmanak.com/methodology/). Non-commercial use; review source terms before redistribution.', '',
              'Generated automatically by `btc_spiral_floor_analysis.py`.', '']
    (out / 'Show-Charts.md').write_text('\n'.join(lines), encoding='utf-8')
    print(f'{dates[-1]} | {len(h)} daily prices | minimum gap {pct(factor)} at {k[j]} | {len(event_pts)} macro events')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input', type=Path, help='Local JSON instead of download')
    ap.add_argument('--url', default=URL)
    ap.add_argument('--date-window', type=int, default=90, help='Trailing days used to estimate blocks/day')
    ap.add_argument('--output', type=Path, default=ROOT)
    ap.add_argument('--max-age-days', type=int, default=3, help='Reject stale downloads; local input is exempt')
    args = ap.parse_args()
    data = load_data(args.input, args.url)
    dates, _, _ = parse_data(data)
    if not args.input:
        age = (datetime.now(timezone.utc).date() - dates[-1]).days
        if age < 1 or age > args.max_age_days:
            raise ValueError(f'Unexpected latest closed day {dates[-1]} (age={age})')
    args.output.mkdir(parents=True, exist_ok=True)
    render(data, args.output, args.date_window)


if __name__ == '__main__':
    main()
