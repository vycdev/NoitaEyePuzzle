"""Pinned five floors/corner and passage graph; owned frozen705 decisions."""
from common705 import *
sys.path.insert(0,str(D/'reused611'))
import study599 as T
import reducers644 as RED
from scipy.stats import binom
TARGET=dict(R=363,J=111,M=252)
def score(p):
    r=T.score(p);r.update(zip(('R','J','M'),RED.repeat_map(p['S'],p['H'])))
    r['E']=r['group_corner'] and all(r[k]>=v for k,v in TARGET.items())
    r['passage_histogram']=dict(collections.Counter(str(h['length']) for h in p['H']))
    r['code_mean']=p.get('code',{}).get('mean');r['terminal_prefixes']=[len(f['terminal_prefix']) for f in p.get('frames',[])]
    r['exact_mask']=r['E1W1_mask']=='1'*24+'0'+'1'*13+'0'*(98-38)
    return r
def paired(a,b):
    assert len(a)==len(b)
    w=sum(bool(x) and not bool(y) for x,y in zip(a,b));l=sum(bool(y) and not bool(x) for x,y in zip(a,b));m=w+l
    return dict(wins=w,losses=l,ties=len(a)-m,n=len(a),p=float(binom.sf(w-1,m,.5)) if m else 1.)
def aggregate(rs):
    out={}
    for scope in ('all','en','fi'):
        out[scope]={}
        for a in ORDER:
            v=[r for r in rs if r['id']==a and(scope=='all' or r['language']==scope)]
            if not v:continue
            n=len(v);z=dict(n=n,books=dict(collections.Counter(str(r['book']['id']) for r in v)),doubles=sum(r['doubles'] for r in v),floor_hits={f:sum(r['hits'][f] for r in v) for f in T.FLOORS},features={f:qs([r[f] for r in v]) for f in ('R','J','M','S2','E8','b','C6','code_mean',*[f'occupancy_{s}' for s in T.BINS])},passage_lengths=dict(sum((collections.Counter(r['passage_histogram']) for r in v),collections.Counter())))
            for f in ('joint','group_corner','E','six_joint','run13','exact_mask'):
                k=sum(bool(r[f]) for r in v);z[f]=dict(count=k,n=n,exact95=cp(k,n))
            hit=[sum(r['lag_counts'][i] for r in v) for i in range(64)];opp=[sum(r['opportunities'][i] for r in v) for i in range(64)];first=[sum(r['first_counts'][i] for r in v) for i in range(64)];risk=[sum(r['risk_counts'][i] for r in v) for i in range(64)]
            z['occupancy']=[sum(hit[lo:hi])/sum(opp[lo:hi]) for lo,hi in ((0,4),(4,8),(8,16),(16,32),(32,64))]
            eh=sum(first[:4])/sum(risk[:4]) if sum(risk[:4]) else 0;lh=sum(first[4:8])/sum(risk[4:8]) if sum(risk[4:8]) else 0
            z['H']=lh/eh if eh else None;z['rise']=z['occupancy'][1]>z['occupancy'][0];z['hazard_risk']=risk;z['first_events']=first
            out[scope][a]=z
    return out
def classify(m,status=None):
    if status=='FAILED_CONTROL':return status
    if status=='KILLED':return status
    if m['null_corners']>=1 and not(m['above_null'] and m['null_p']<.01):v='NULL_REACHES'
    elif m['both_languages'] and m['above_K0'] and m['K0_p']<.01 and m['above_null'] and m['null_p']<.01 and m['medianJ_gate'] and m['band'] and m['rise'] and m['E_gate']:v='CODED_CANDIDATE'
    elif m['above_K0'] and m['K0_p']<.01 and m['above_null'] and m['null_p']<.01 and m['band']:v='CODED_PARTIAL'
    elif m['above_K0'] and m['K0_p']<.01 and not(m['medianJ_gate'] and m['E_gate']):v='MAP_TRADEOFF'
    else:v='NONE'
    if status=='UNPOWERED_COHORT' and v in ('CODED_CANDIDATE','CODED_PARTIAL'):return 'UNPOWERED_COHORT'
    return v
def metrics(A,K,N):
    aa={r['trial']:r for r in A};kk={r['trial']:r for r in K};nn={r['trial']:r for r in N};ts=sorted(set(aa)&set(kk));ns=sorted(set(aa)&set(nn))
    pk=paired([aa[t]['group_corner'] for t in ts],[kk[t]['group_corner'] for t in ts]);pn=paired([aa[t]['group_corner'] for t in ns],[nn[t]['group_corner'] for t in ns])
    e=sum(r['E'] for r in A);ke=sum(r['E'] for r in K);c=sum(r['group_corner'] for r in A);kc=sum(r['group_corner'] for r in K);nc=sum(r['group_corner'] for r in N)
    early=sum(sum(r['lag_counts'][:4]) for r in A)/sum(sum(r['opportunities'][:4]) for r in A);late=sum(sum(r['lag_counts'][4:8]) for r in A)/sum(sum(r['opportunities'][4:8]) for r in A)
    langs=[]
    for lang in ('en','fi'):
        lt=[t for t in ts if aa[t]['language']==lang];ln=[t for t in ns if aa[t]['language']==lang]
        x=paired([aa[t]['group_corner'] for t in lt],[kk[t]['group_corner'] for t in lt]);y=paired([aa[t]['group_corner'] for t in ln],[nn[t]['group_corner'] for t in ln]);langs.append(x['wins']>x['losses'] and x['p']<.01 and y['wins']>y['losses'] and y['p']<.01)
    return dict(null_corners=nc,above_null=pn['wins']>pn['losses'],null_p=pn['p'],above_K0=c*len(K)>kc*len(A),K0_p=pk['p'],both_languages=all(langs),medianJ_gate=statistics.median(r['J'] for r in A)>=statistics.median(r['J'] for r in K)-5,band=45<=statistics.median(r['S2'] for r in A)<=95,rise=late>early,E_gate=e>=3 and e*len(K)>=ke*len(A),corners=c,E=e,n=len(A),tests=dict(C5_K0=pk,C5_null=pn,J5_K0=paired([aa[t]['joint'] for t in ts],[kk[t]['joint'] for t in ts]),J5_null=paired([aa[t]['joint'] for t in ns],[nn[t]['joint'] for t in ns])),paired_median_J_difference=statistics.median(aa[t]['J']-kk[t]['J'] for t in ts))
def kills(rs,arms):
    out={};K={r['trial']:r for r in rs if r['id']=='K0'}
    for a in arms:
        A=[r for r in rs if r['id']==a];ds=[r['J']-K[r['trial']]['J'] for r in A];bad=paired([K[r['trial']]['joint'] for r in A],[r['joint'] for r in A]);sj=sum(r['joint'] for r in A);kj=sum(K[r['trial']]['joint'] for r in A);s2=statistics.median(r['S2'] for r in A)
        reason='NO_DOUBLE_KILL' if any(r['doubles'] for r in A) else 'MAP_KILL' if statistics.median(ds)<-10 else 'BAND_KILL' if not 45<=s2<=95 else 'FLOOR_KILL' if 2*sj<kj and bad['p']<.01 else None
        out[a]=dict(kill=reason,median_paired_J=statistics.median(ds),median_S2=s2,J5=sj,K0_J5=kj,floor_test=bad)
    return out
def finalize(rs,arms,status=None):
    out={};allmetrics={a:metrics([r for r in rs if r['id']==a],[r for r in rs if r['id']=='K0'],[r for r in rs if r['id']==a+'_NULL']) for a in arms}
    for scope in ('all','en','fi'):
        r=[x for x in rs if scope=='all' or x['language']==scope];out[scope]={}
        for a in arms:
            m=metrics([x for x in r if x['id']==a],[x for x in r if x['id']=='K0'],[x for x in r if x['id']==a+'_NULL']);m['both_languages']=allmetrics[a]['both_languages'];out[scope][a]=dict(verdict=classify(m,status),metrics=m)
    return out
def table(z):
    lines=['|Scope|Arm|n|J5|C5|E|median J|median S2|E8|occupancy1–4 /5–8|H|b|C6 scalar|13-run|','|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|']
    for s in ('all','en','fi'):
        for a in ORDER:
            if a not in z[s]:continue
            v=z[s][a];f=lambda k:v['features'][k]['median'];vals=[s,a,v['n'],v['joint']['count'],v['group_corner']['count'],v['E']['count'],f('J'),f('S2'),f('E8'),'/'.join(f'{x:.6f}' for x in v['occupancy'][:2]),v['H'],f('b'),f('C6'),v['run13']['count']];lines.append('|'+ '|'.join(map(str,vals))+'|')
    return '\n'.join(lines)+'\n'
def verdict_md(v):
    lines=['|Scope|Arm|Verdict|C5 p vs K0|C5 p vs own null|','|---|---|---|---:|---:|']
    for s in ('all','en','fi'):
        for a in ARMS:
            if a in v[s]:
                x=v[s][a];lines.append(f"|{s}|{a}|{x['verdict']}|{x['metrics']['K0_p']}|{x['metrics']['null_p']}|")
    return '\n'.join(lines)+'\n'
