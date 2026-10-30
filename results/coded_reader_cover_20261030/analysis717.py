"""Frozen707-independent717 reducer/finalizer; pinned705 detector/floors."""
from common717 import *
sys.path.insert(0,str(OLD))
import analysis705 as BASE
from scipy.stats import binom,beta
ARMS=load(D/'MENU.json')['arms'];ORDER=['K0','P5_BASE','P5_BASE_NULL',*sum(([a,a+'_NULL'] for a in ARMS),[]),'R_6_3']
TARGET=dict(R=363,J=111,M=252)
cp=BASE.cp;qs=BASE.qs;paired=BASE.paired
def run_events(S):
    out=[]
    for i,j in itertools.combinations(range(9),2):
        d=0
        while d<min(len(S[i]),len(S[j])) and S[i][d]==S[j][d]:d+=1
        t=d+1
        while t<min(len(S[i]),len(S[j])):
            if S[i][t]!=S[j][t]:t+=1;continue
            start=t
            while t<min(len(S[i]),len(S[j])) and S[i][t]==S[j][t]:t+=1
            if t-start>=13:out.append(dict(i=i,j=j,start=start,end=t,length=t-start,lag=start-d))
    return out
def score(p):
    r=BASE.score(p);r['run_events']=run_events(p['S']);r['run13']=bool(r['run_events'])
    r['exact_mask']=r['E1W1_mask'][:49]=='1'*24+'0'*4+'1'*4+'0'*4+'1'*13
    r['E_E8']=bool(r['E'] and r['E8'] is not None and r['E8']<=.227)
    r['coverage']=p.get('coverage');r['early_split']=p.get('early_split');r['construction']=p.get('key',{}).get('construction')
    r['gap_counts']={str(g):sum(s[t]==s[t+g] for s in p['S'] for t in range(len(s)-g)) for g in range(2,13)}
    return r
def aggregate(rs):
    old=BASE.ORDER;BASE.ORDER=ORDER
    try:z=BASE.aggregate(rs)
    finally:BASE.ORDER=old
    for scope,arms in z.items():
        for arm,v in arms.items():
            a=[r for r in rs if r['id']==arm and(scope=='all' or r['language']==scope)];c=[r for r in a if r['group_corner']]
            v['within_corner_RJM']={f:qs([r[f] for r in c]) for f in TARGET}
            v['E_E8']=dict(count=sum(r['E_E8'] for r in a),n=len(a),exact95=cp(sum(r['E_E8'] for r in a),len(a)))
            v['run_events']=[dict(trial=r['trial'],**e) for r in a for e in r['run_events']]
            v['coverage']={str(L):{f:qs([r['coverage'][L-1][f] for r in a if r['coverage']]) for f in ('Q','min_fraction','mean_fraction')} for L in range(1,5)}
            v['early_split']={f:sum((r['early_split'] or {}).get(f,0) for r in a) for f in ('equal_digit_hits','different_digit_hits','equal_digit_opportunities','different_digit_opportunities')}
            v['construction_totals']={f:sum((r['construction'] or {}).get(f,0) for r in a) for f in ('candidates','valid','rejected')}
    return z
def sign_lower(x,y):
    assert len(x)==len(y)
    w=sum(a<b for a,b in zip(x,y));l=sum(a>b for a,b in zip(x,y));return dict(wins=w,losses=l,ties=len(x)-w-l,p=float(binom.sf(w-1,w+l,.5)) if w+l else 1.)
def kills(rs):
    return BASE.kills(rs,ARMS)
def metrics(a,k,n):
    aa={r['trial']:r for r in a};kk={r['trial']:r for r in k};nn={r['trial']:r for r in n};ts=sorted(set(aa)&set(kk));ns=sorted(set(aa)&set(nn))
    pk=paired([aa[t]['group_corner'] for t in ts],[kk[t]['group_corner'] for t in ts]);pn=paired([aa[t]['group_corner'] for t in ns],[nn[t]['group_corner'] for t in ns])
    c=sum(r['group_corner'] for r in a);kc=sum(r['group_corner'] for r in k);nc=sum(r['group_corner'] for r in n);e=sum(r['E'] for r in a);ke=sum(r['E'] for r in k)
    cj=[r for r in a if r['group_corner']];bands={f:qs([r[f] for r in cj]) for f in TARGET}
    target_inside=bool(cj) and all(bands[f]['q025']<=v<=bands[f]['q975'] for f,v in TARGET.items())
    return dict(corners=c,K0_corners=kc,null_corners=nc,E=e,K0_E=ke,n=len(a),K0_p=pk['p'],null_p=pn['p'],above_K0=pk['wins']>pk['losses'] and pk['p']<.01,above_null=pn['wins']>pn['losses'] and pn['p']<.01,band=45<=statistics.median(r['S2'] for r in a)<=95,medianJ_gate=statistics.median(r['J'] for r in a)>=statistics.median(r['J'] for r in k)-5,target_inside=target_inside,rise=statistics.median(r['occupancy_5_8'] for r in a)>statistics.median(r['occupancy_1_4'] for r in a),E_gate=e>=3 and e*len(k)>=ke*len(a),tests=dict(C5_K0=pk,C5_null=pn),within_corner_RJM=bands)
def classify(m,status=None):
    if status in ('FAILED_CONTROL','FACTORY_FAULT','NO_ELIGIBLE_ARM','KILLED','NO_MECHANISM'):return status
    if m['null_corners']>=1 and not m['above_null']:return 'NULL_REACHES'
    if status=='UNPOWERED_COHORT':return status
    map_ok=m['medianJ_gate'] and m['target_inside']
    if m['above_K0'] and m['above_null'] and m['E_gate'] and m['band'] and map_ok and m['rise']:return 'CODED_CANDIDATE'
    if m['above_K0'] and m['above_null'] and m['band'] and not(map_ok and m['rise']):return 'CODED_PARTIAL'
    if m['above_K0'] and (not m['band'] or not map_ok):return 'MAP_TRADEOFF'
    return 'NONE'
def finalize(rs,arms,status=None):
    out={}
    for scope in ('all','en','fi'):
        r=[x for x in rs if scope=='all' or x['language']==scope];out[scope]={}
        for arm in arms:
            m=metrics([x for x in r if x['id']==arm],[x for x in r if x['id']=='K0'],[x for x in r if x['id']==arm+'_NULL']);out[scope][arm]=dict(verdict=classify(m,status),metrics=m)
    return out
def table(z):
    out=['|Scope|Arm|n|J5|Corners (exact95 rate)|E (exact95 rate)|median J|S2|E8|occupancy 1–4 /5–8|H|b|','|---|---|---:|---:|---|---|---:|---:|---:|---|---:|---:|']
    fmt=lambda v:f"{v['count']} [{v['exact95'][0]:.6g},{v['exact95'][1]:.6g}]"
    for scope in ('all','en','fi'):
        for arm in ORDER:
            if arm not in z[scope]:continue
            v=z[scope][arm];f=lambda k:v['features'][k]['median'];out.append('|'+ '|'.join(map(str,[scope,arm,v['n'],v['joint']['count'],fmt(v['group_corner']),fmt(v['E']),f('J'),f('S2'),f('E8'),'/'.join(f'{x:.7f}' for x in v['occupancy'][:2]),v['H'],f('b')]))+'|')
    return '\n'.join(out)+'\n'
def verdict_md(v):
    out=['|Scope|Arm|Verdict|p vs K0|p vs own null|','|---|---|---|---:|---:|']
    for s in ('all','en','fi'):
        for a in ARMS:
            if a in v[s]:
                q=v[s][a];out.append(f"|{s}|{a}|{q['verdict']}|{q['metrics']['K0_p']:.8g}|{q['metrics']['null_p']:.8g}|")
    return '\n'.join(out)+'\n'
