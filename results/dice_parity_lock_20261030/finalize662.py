"""Frozen row order and actual production finalizer, shared by power and writer."""
from common662 import *
from scipy.stats import binom,beta
import numpy as np
ARMS=('DICE24','DP24','DP24_NULL','K0')

def exact_p(plus,minus):
    return float(binom.sf(plus-1,plus+minus,.5)) if plus+minus else 1.

def endpoints(rows):
    if rows and isinstance(rows[0],list):return rows
    idx={}
    for r in rows:
        pair=idx.setdefault(r['trial'],{})
        if r['id'] in pair:raise ValueError('duplicate arm')
        pair[r['id']]=r
    out=[]
    for t in sorted(idx):
        if set(idx[t])!=set(ARMS):raise ValueError('missing arm')
        out.append([None if idx[t][arm].get('FAIL') else bool(idx[t][arm]['C5']) for arm in ARMS])
    return out

def paired(data,a,b):
    complete=[r for r in data if r[a] is not None and r[b] is not None]
    ct=[sum(2*bool(r[a])+bool(r[b])==i for r in complete) for i in range(4)]
    ps=[];completions=[]
    for fill in (False,True):
        c=ct.copy()
        for r in data:
            if r[a] is None or r[b] is None:
                x=r[a] if r[a] is not None else fill;y=r[b] if r[b] is not None else fill
                c[2*bool(x)+bool(y)]+=1
        p=exact_p(c[2],c[1]);ps.append(p);completions.append(c)
    return dict(counts_00_01_10_11=ct,missing=len(data)-len(complete),completion_counts=completions,p=max(ps),completion_p=ps)

def decision(rows,flags):
    data=endpoints(rows);n=len(data)
    if any(len(r)!=4 for r in data):raise ValueError('frozen row order')
    null_failures=sum(r[2] is None for r in data)
    tests={name:paired(data,a,b) for name,a,b in [('DP_vs_NULL',1,2),('DP_vs_K0',1,3),('DICE_vs_DP',0,1)]}
    counts={arm:sum(r[i] is True for r in data) for i,arm in enumerate(ARMS)}
    survives=tests['DP_vs_NULL']['p']<.01 and tests['DP_vs_K0']['p']<.01 and counts['DP24']>=4
    verdict='FAILED_CONTROL' if not flags.get('control_pass',True) else 'READING_WRONG' if not flags.get('reading_correct',True) else 'LOCK_PRESENT' if flags.get('eye_label')=='LOCK_PRESENT' else 'INCONCLUSIVE_NULL' if null_failures>.01*n else 'UNPOWERED' if not flags.get('powered',True) else 'DP_SURVIVES' if survives else 'DP_LOCK_DEPENDENT' if tests['DICE_vs_DP']['p']<.01 else 'DP_EQUIVOCAL'
    return dict(verdict=verdict,eye_label=flags.get('eye_label','NOT_READ'),blocks=n,null_failures=null_failures,C5=counts,tests=tests,DP_SURVIVES_rule=survives)

def interval(k,n):
    return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.] if n else None

def qtiles(values):
    vals=[v for v in values if v is not None]
    return dict(n=len(vals),undefined=len(values)-len(vals),quantiles=np.quantile(vals,[0,.025,.25,.5,.75,.975,1]).tolist() if vals else None)

def summarize(rows,flags):
    out=decision(rows,flags)
    if rows and isinstance(rows[0],list):return out
    groups={}
    scalar=('S2','E8','H','flatness','b','Lmax','R','J','M','U','OCT_lower','OCT_upper','packing_lower')
    for arm in ARMS:
        for lang in ('pooled','en','fi'):
            for rep in ('pooled',0,1,2,3):
                rr=[r for r in rows if r['id']==arm and (lang=='pooled' or r['language']==lang) and (rep=='pooled' or r.get('replica')==rep)]
                if not rr:continue
                good=[r for r in rr if not r.get('FAIL')];n=len(good);g=dict(attempted=len(rr),completed=n,failed=len(rr)-n)
                for field in ('J5','C5'):
                    k=sum(bool(r[field]) for r in good);g[field]=dict(count=k,n=n,interval95=interval(k,n))
                for field in scalar:g[field]=qtiles([r[field] for r in good])
                g['occupancy']=[qtiles([r['occupancy'][i] for r in good]) for i in range(5)]
                g['doubles']=sum(r['doubles'] for r in good);g['run13_count']=sum(r['run13_count'] for r in good);g['groups_with_run13']=sum(r['run13_count']>0 for r in good)
                first=[sum(r['first_counts'][i] for r in good) for i in range(64)];risk=[sum(r['risk_counts'][i] for r in good) for i in range(64)]
                early=sum(first[:4])/sum(risk[:4]) if sum(risk[:4]) else None;late=sum(first[4:8])/sum(risk[4:8]) if sum(risk[4:8]) else None
                g['pooled_H']=late/early if early else None;g['first_counts']=first;g['risk_counts']=risk
                groups[f'{arm}/{lang}/{rep}']=g
    out['groups']=groups
    out['language_comparisons']={lang:decision([r for r in rows if r['language']==lang],flags) for lang in ('en','fi')}
    out['paired_transitions']={}
    for field in ('J5','C5'):
        for lang in ('pooled','en','fi'):
            rr=[r for r in rows if lang=='pooled' or r['language']==lang];clones=[dict(r,C5=r.get(field)) for r in rr]
            out['paired_transitions'][field+'/'+lang]={f'{ARMS[a]}_vs_{ARMS[b]}':paired(endpoints(clones),a,b) for a,b in ((1,2),(1,3),(0,1),(0,3))}
    return out

def markdown(report):
    lines=[report['verdict']+'; Eye '+report['eye_label']+'.','', '| Arm | n | J5 (95% interval) | C5 (95% interval) |', '|---|---:|---|---|']
    for arm in ARMS:
        g=report.get('groups',{}).get(arm+'/pooled/pooled')
        if g:
            def fmt(field):
                x=g[field];return f"{x['count']}/{x['n']} [{x['interval95'][0]:.5f}, {x['interval95'][1]:.5f}]" if x['n'] else 'empty'
            lines.append(f"| {arm} | {g['completed']} | {fmt('J5')} | {fmt('C5')} |")
        else:lines.append(f"| {arm} | {report['blocks']} | fixture | {report['C5'][arm]} |")
    lines+=['', 'Exact paired comparisons: '+json.dumps(report['tests'],sort_keys=True), '']
    return '\n'.join(lines)

def render(md):
    from markdown_it import MarkdownIt
    return MarkdownIt('commonmark').enable('table').render(md)

def write(rows,directory,name,flags):
    directory=pathlib.Path(directory);directory.mkdir(parents=True,exist_ok=True);out=summarize(rows,flags)
    save(directory/(name+'.json'),out);md=markdown(out);(directory/(name+'.md')).write_text(md);(directory/(name+'.html')).write_text(render(md));return out
