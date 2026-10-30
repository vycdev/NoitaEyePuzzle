"""Production packet consumer and report writer."""
import json, pathlib
from scipy.stats import beta
from graph646 import recount
from lag646 import lag, decide
from reducer646 import reduce_pairs

def measure(q,fault=None,graph_options=None):
    if q.get('FAIL'): return {k:q[k] for k in ('trial','id','language','FAIL')}
    v=recount(q['S'],q['H'],**(graph_options or {})); v.update(lag(q['S'],1 if fault=='wrong_lag' else 0)); v.update(decide(v,fault)); v.update({k:q[k] for k in ('trial','id','language','book')}); v['doubles']=sum(a==b for s in q['S'] for a,b in zip(s,s[1:])); return v

def report(rows, fault=None):
    index={(r['trial'],r['id']):r for r in rows}
    if len(index)!=len(rows):raise ValueError('duplicate arm')
    trials=sorted({r['trial'] for r in rows}); arms=('DICE24','DICE24_NULL','K0')
    if set(index)!={(t,a) for t in trials for a in arms}:raise ValueError('missing arm')
    groups={}
    for arm in arms:
        for lang in ('pooled','en','fi'):
            rr=[index[t,arm] for t in trials if lang=='pooled' or index[t,arm]['language']==lang]
            good=[r for r in rr if not r.get('FAIL')]; n=len(good)
            group={'attempted':len(rr),'completed':n,'FAIL':len(rr)-n}
            for field in ('J5','J6','C5','C6'):
                k=sum(x[field] for x in good); group[field]={'count':k,'interval':[float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.] if n else None}
            group['floors']={name:sum(x[name]>=threshold if name!='closures' else x[name]>=threshold and x['closure_status']!='UNKNOWN' for x in good) for name,threshold in (('passages',18),('extras',13),('closures',69),('noncommuting',119),('triangle_agreements',25))}
            group['floors']['triangle_agreements']=sum(x['triangle_agreements']>=25 and x['triangle_failures']==0 for x in good)
            group['offset4']=sum(x['max_offsets']>=4 for x in good)
            group['S2_gate']=sum(45<=x['S2']<=95 for x in good)
            group['onset_gate']=sum(x['occupancy'][0] is not None and x['occupancy'][1] is not None and x['occupancy'][0]<=6/144 and x['occupancy'][1]>=8/144 for x in good)
            for field in ('S2','E8','counts','opportunities','raw_hits','raw_opportunities','occupancy','doubles','triangle_failures','closure_status'):group[field]=[x[field] for x in good]
            groups[arm+'/'+lang]=group
    comparisons={}
    for lang in ('pooled','en','fi'):
        chosen=[t for t in trials if lang=='pooled' or index[t,'DICE24']['language']==lang]
        complete=[t for t in chosen if not index[t,'DICE24_NULL'].get('FAIL')]
        for label in ('J5','J6','R','C5','C6'):
            value=lambda row: row['J5'] and not row['J6'] if label=='R' else row[label]
            r=reduce_pairs([(value(index[t,'DICE24_NULL']),value(index[t,'DICE24'])) if fault=='role_swap' else (value(index[t,'DICE24']),value(index[t,'DICE24_NULL'])) for t in complete]); missing=len(chosen)-len(complete); r.update(attempted=len(chosen),complete=len(complete),missing=missing,bounds=[(r['plus']-r['minus']-missing)/len(chosen),(r['plus']-r['minus']+missing)/len(chosen)] if chosen else None)
            if missing:r['verdict']='INCOMPLETE_NULL';r['p']=None
            comparisons[lang+'/'+label]=r
    return {'groups':groups,'comparisons':comparisons,'verdict':comparisons['pooled/C5']['verdict']}

def write(rows,directory,name):
    directory=pathlib.Path(directory);directory.mkdir(parents=True,exist_ok=True);out=report(rows)
    (directory/(name+'.json')).write_text(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n')
    lines=['| arm | n | J5 | J6 | C5 | C6 | S2 gate | onset gate |','|---|---:|---:|---:|---:|---:|---:|---:|']
    for arm in ('DICE24','DICE24_NULL','K0'):
        g=out['groups'][arm+'/pooled']; lines.append('| '+arm+' | '+str(g['completed'])+' | '+' | '.join(str(g[k]['count']) for k in ('J5','J6','C5','C6'))+' | '+str(g['S2_gate'])+' | '+str(g['onset_gate'])+' |')
    lines.extend(['',json.dumps(out['comparisons']['pooled/C5'],sort_keys=True),out['verdict']]);(directory/(name+'.md')).write_text('\n'.join(lines)+'\n');return out
