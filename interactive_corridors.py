"""Interactive conditional corridors; historical snapshots use only data available at origin."""
from pathlib import Path
import numpy as np
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from plotly.offline import get_plotlyjs

CYCLE = 210_000
PAGES = 'https://newyear2006.github.io/Btc-Spiral-Floor-Analysis/'


def price_at(x, h, p):
    return np.exp(np.interp(x, h, np.log(p), left=np.nan, right=np.nan))


def historical_snapshots(h, p):
    """Freeze current-cycle quantiles at last observed day <= midpoint. Completed cycles only.
    Forecast prices depend only on that prefix. Actual observations used separately for scoring.
    """
    result = []
    for cycle in range(int(h[0]//CYCLE), int(h[-1]//CYCLE)):
        start, end = cycle*CYCLE, (cycle+1)*CYCLE
        i = int(np.searchsorted(h, start+CYCLE//2, side='right'))-1
        if i < 1 or h[i] < start or h[i] < h[0]+CYCLE:
            continue
        hh, pp = h[:i+1], p[:i+1]
        origin = int(hh[-1])
        x = np.arange(max(start, int(hh[0])+CYCLE), origin+1)
        q = np.quantile(price_at(x,hh,pp)/price_at(x-CYCLE,hh,pp), [.1,.5,.9])
        # Prior-cycle prices are already known at origin. Include observed target heights for hover/scoring.
        z = np.unique(np.r_[origin, end, hh+CYCLE, h[(h>origin)&(h<=end)]])
        z = z[(z>=origin)&(z<=end)]
        base = price_at(z-CYCLE,hh,pp)
        if not np.all(np.isfinite(base)):
            continue
        bands = q[:,None]*base
        actual_mask = (h>origin)&(h<=end)
        actual = p[actual_mask]
        target_base = price_at(h[actual_mask]-CYCLE,hh,pp)
        inside = (actual>=q[0]*target_base)&(actual<=q[2]*target_base)
        result.append(dict(cycle=cycle, origin=origin, end=end, x=z, q=q, base=base, bands=bands,
                           training_blocks=len(x), partial_training=(x[0]>start),
                           observed_days=len(actual), inside_days=int(inside.sum())))
    return result


def dates_for(cal, x):
    return [mdates.num2date(float(d)).replace(tzinfo=None).isoformat() for d in cal.to_day(x)]


def custom(cal, x):
    return [[int(v), cal.label(v)] for v in x]


def line(fig, cal, x, y, name, color, dash=None, fill=None, showlegend=True, group=None, fillcolor=None):
    fig.add_trace(go.Scatter(x=dates_for(cal,x), y=np.asarray(y,dtype=float), customdata=custom(cal,x),
        name=name, mode='lines', line=dict(color=color,width=1.6,dash=dash), fill=fill, fillcolor=fillcolor,
        showlegend=showlegend, legendgroup=group, connectgaps=False,
        hovertemplate='%{customdata[1]} · Block %{customdata[0]:,}<br>USD %{y:,.2f}<extra>%{fullData.name}</extra>'))


def setup(fig, title, subtitle, log=False):
    fig.update_layout(title=dict(text=title+'<br><sup>'+subtitle+'</sup>',x=.02), template='plotly_white',
        autosize=True, height=760, hovermode='x unified', margin=dict(l=75,r=35,t=100,b=175),
        legend=dict(orientation='h',y=-.36,yanchor='top',x=0), yaxis=dict(title='BTC/USD',type='log' if log else 'linear',tickprefix='$',separatethousands=True),
        xaxis=dict(title='Calendar date (UTC)',showspikes=True,spikemode='across',spikesnap='cursor',
            rangeselector=dict(buttons=[dict(count=6,label='6m',step='month',stepmode='backward'),dict(count=1,label='1y',step='year',stepmode='backward'),dict(count=4,label='4y',step='year',stepmode='backward'),dict(step='all',label='All')]),
            rangeslider=dict(visible=True,thickness=.075)),
        updatemenus=[dict(type='buttons',direction='right',x=1,xanchor='right',y=1.17,buttons=[dict(label='Linear',method='relayout',args=[{'yaxis.type':'linear','yaxis.autorange':True}]),dict(label='Log',method='relayout',args=[{'yaxis.type':'log','yaxis.autorange':True}])],active=1 if log else 0)])
    return fig


def make_figures(h,p,cal,f,floor,q,factor):
    current=go.Figure()
    start=int(h[-1]//CYCLE*CYCLE)
    observed=np.unique(np.r_[h[(h>=start)],start])
    observed=observed[observed>=h[0]]
    line(current,cal,observed,price_at(observed,h,p),'BTC price','#356b9c')
    line(current,cal,f,floor*q[0],'10th percentile','#5795c8',group='band')
    line(current,cal,f,floor*q[2],'90th percentile','#5795c8',fill='tonexty',fillcolor='rgba(87,149,200,.22)',group='band')
    line(current,cal,f,floor*q[1],'Median scenario','#d98219')
    line(current,cal,f,floor*factor,'Historical minimum','#37814d','dash')
    line(current,cal,f,floor,'Contact floor','#b23b32','dot')
    current.add_vline(x=dates_for(cal,[h[-1]])[0],line_dash='dash',line_color='#777777')
    setup(current,'Bitcoin · Conditional price corridor',f'As of {cal.label(h[-1])}; future dates estimated at {cal.rate:.2f} blocks/day. Not a prediction interval.')
    snaps=historical_snapshots(h,p)
    history=go.Figure()
    allx=np.unique(np.concatenate([h]+[s['x'] for s in snaps]))
    line(history,cal,allx,price_at(allx,h,p),'BTC price (daily / log-interpolated)','#356b9c')
    for n,s in enumerate(snaps):
        x=s['x']; a,b,c=s['bands']; origin=cal.label(s['origin']); suffix=f' · {origin}'
        group=f'cycle{s["cycle"]}'
        line(history,cal,x,a,'10th percentile'+suffix,'#5795c8',showlegend=False,group=group)
        line(history,cal,x,c,'90th percentile'+suffix,'#5795c8',fill='tonexty',fillcolor='rgba(87,149,200,.22)',group=group)
        line(history,cal,x,b,'Median'+suffix,'#d98219',group=group)
        line(history,cal,x,s['base'],'Contact floor'+suffix,'#b23b32','dot',showlegend=False,group=group)
        history.add_vline(x=dates_for(cal,[s['origin']])[0],line_dash='dot',line_color='#888888')
    setup(history,'Bitcoin · Historical corridor replay','Completed cycles: frozen at last daily observation at/before midpoint; calendar dates realized retrospectively.',log=True)
    return current,history,snaps


def render_interactive(h,p,cal,f,floor,q,factor,out,folder):
    current,history,snaps=make_figures(h,p,cal,f,floor,q,factor)
    site=out/'interactive'; site.mkdir(parents=True,exist_ok=True)
    (site/'plotly.min.js').write_text(get_plotlyjs(),encoding='utf-8')
    for fig,name in [(current,'price-corridor'),(history,'historical-corridor')]:
        path=site/(name+'.html')
        fig.write_html(path,include_plotlyjs='directory',full_html=True,config={'responsive':True,'displaylogo':False,'scrollZoom':True})
        footer='<p style="font:14px system-ui;color:#555;margin:12px 24px">Data: <a href="https://blackalmanak.com/bitcoin/block-height/">Black Almanak</a> / <a href="https://coinmetrics.io/community-data/">Coin Metrics</a> (CC BY-NC 4.0 as attributed by source). Non-commercial research. <a href="https://github.com/newyear2006/Btc-Spiral-Floor-Analysis/blob/main/Show-Charts.md">Report and methodology</a>.</p>'
        path.write_text(path.read_text(encoding='utf-8').replace('</body>',footer+'</body>'),encoding='utf-8')
    (site/'index.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Bitcoin Spiral Floor charts</title><body style="font:18px system-ui;max-width:760px;margin:50px auto;padding:16px"><h1>Bitcoin Spiral Floor · Interactive charts</h1><p>Hover, zoom and compare dates and block heights.</p><p><a href="price-corridor.html">Current conditional price corridor</a></p><p><a href="historical-corridor.html">Historical corridor replay</a></p><p>Data: <a href="https://blackalmanak.com/bitcoin/block-height/">Black Almanak</a> / <a href="https://coinmetrics.io/community-data/">Coin Metrics</a> (CC BY-NC 4.0 as attributed by source). Non-commercial research. Conditional scenarios, not validated forecasts.</p><p><a href="https://github.com/newyear2006/Btc-Spiral-Floor-Analysis/blob/main/Show-Charts.md">Full report and methodology</a></p></body></html>''',encoding='utf-8')
    fig,ax=plt.subplots(figsize=(12,5.8)); ax.plot(cal.to_day(h),p,color='#356b9c',lw=1,label='BTC price')
    for n,s in enumerate(snaps):
        a,b,c=s['bands']; dx=cal.to_day(s['x']); ax.fill_between(dx,a,c,color='#5795c8',alpha=.23,label='Frozen 10th–90th percentile scenarios' if n==0 else None)
        ax.plot(dx,b,color='#d98219',lw=1.3,label='Frozen median' if n==0 else None); ax.axvline(cal.to_day(s['origin']),color='#888888',ls=':',lw=.8)
    ax.set_yscale('log'); ax.set(title='Historical corridor replay · completed cycles',xlabel='Date (UTC)',ylabel='BTC price (USD)'); ax.xaxis_date(); ax.grid(alpha=.2); ax.legend(loc='upper left',fontsize=8)
    fig.text(.5,.015,'Frozen at last observed day at/before cycle midpoint; future data excluded from calibration. Historical dates realized retrospectively.',ha='center',fontsize=8)
    fig.tight_layout(rect=(0,.045,1,1)); fig.savefig(folder/'historical-corridor.png',bbox_inches='tight'); plt.close(fig)
    return snaps


def report_lines(snaps,cal):
    lines=['', '## Historical corridor replay', '', f'[Open interactive historical chart]({PAGES}historical-corridor.html) · [Interactive current corridor]({PAGES}price-corridor.html) (requires GitHub Pages deployment).', '',
        '![Historical corridor replay](charts/btc-spiral-floor/historical-corridor.png)', '',
        'The full price history is shown from the first available observation. For each completed cycle with sufficient comparison data, the corridor is frozen at the last available daily observation at or before block phase 105,000. Quantiles use only the observed part of that cycle, with equal weighting of interpolated block heights. The previous-cycle price is already known. Calendar dates of replay targets are realized historical dates, not forecasts made at the origin. No future observations are used to calibrate the scenario. The first training cycle has incomplete coverage where earlier price history is unavailable.', '',
        '| Cycle | Forecast origin (UTC) | Origin block | Training blocks | 10th / median / 90th factor | Later daily observations inside band |', '|---|---|---:|---:|---|---:|']
    for s in snaps:
        q=s['q']; n=s['observed_days']; hit=s['inside_days']; coverage=f'{hit}/{n} ({hit/n:.1%})' if n else 'n/a'
        lines.append(f'| {s["cycle"]*CYCLE:,}–{s["end"]:,} | {cal.label(s["origin"])} | {s["origin"]:,} | {s["training_blocks"]:,}'+(' (partial)' if s['partial_training'] else '')+f' | {q[0]:.3f} / {q[1]:.3f} / {q[2]:.3f} | {coverage} |')
    lines+=['','Coverage is a descriptive replay score on observed daily prices after origin, not a probability or an independently validated forecast. The midpoint rule was selected retrospectively. Historical source revisions are not controlled.','']
    return lines
