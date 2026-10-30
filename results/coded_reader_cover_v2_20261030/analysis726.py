"""Frozen707-independent717 reducer/finalizer; pinned705 detector/floors."""
from common726 import *
sys.path.insert(0,str(D/'reused705'))
import analysis705 as BASE
from scipy.stats import binom,beta
import consumers726 as C
ARMS=load(D/'MENU.json')['arms'];ORDER=['K0','P5_BASE','P5_BASE_NULL',*sum(([a,a+'_NULL'] for a in ARMS),[]),'R_6_3']
TARGET=dict(R=363,J=111,M=252)
cp=BASE.cp;qs=BASE.qs;paired=C.paired
run_events=C.run_events
def score(p):
    r=BASE.score(p)
    r['S2']=C.s2(r['lag_counts'])
    for name,v in zip(BASE.T.BINS,C.occupancy(r['lag_counts'],r['opportunities'])):r['occupancy_'+name]=v
    r['hits']=C.floor_hits(r);r['joint']=C.j5(r['hits']);r['group_corner']=C.corner(r)
    r.update(zip(('R','J','M'),C.rjm(p['S'],p['H'],BASE.RED)));r['E']=C.event(r)
    r['run_events']=run_events(p['S']);r['run13']=bool(r['run_events'])
    r['exact_mask']=C.mask_count(r['E1W1_mask'])
    r['E_E8']=C.event_e8(r)
    r['coverage']=p.get('coverage');r['early_split']=p.get('early_split');r['construction']=p.get('key',{}).get('construction')
    r['measured_coverage']=p.get('coverage')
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
            v['early_split']={f:sum((r['early_split'] or {}).get(f,0) for r in a) for f in ('equal_digit_hits','different_digit_hits','equal_digit_opportunities','different_digit_opportunities','equal_digit_unmoved_hits','equal_digit_dynamic_reader_hits','different_digit_chance_hits','equal_digit_common_continuation_unmoved_hits','equal_digit_other_history_hits')}
            v['construction_totals']={f:sum((r['construction'] or {}).get(f,0) for r in a) for f in ('candidates','valid','rejected')}
            v['gap_counts']={str(g):sum(r['gap_counts'][str(g)] for r in a) for g in range(2,13)}
            v['gap_opportunities']={str(g):sum((1027-9*g) for r in a) for g in range(2,13)}
            v['median_J_minus_own_null']=statistics.median(r['J'] for r in a)-statistics.median(r['J'] for r in rs if r['id']==arm+'_NULL' and(scope=='all' or r['language']==scope)) if any(r['id']==arm+'_NULL' and(scope=='all' or r['language']==scope) for r in rs) else None
    return z
def sign_lower(x,y):
    assert len(x)==len(y)
    w=sum(a<b for a,b in zip(x,y));l=sum(a>b for a,b in zip(x,y));return dict(wins=w,losses=l,ties=len(x)-w-l,p=float(binom.sf(w-1,w+l,.5)) if w+l else 1.)
def kills(rs):
    out={};K={r['trial']:r for r in rs if r['id']=='K0'}
    for arm in ARMS:
        a=[r for r in rs if r['id']==arm];ds=[r['J']-K[r['trial']]['J'] for r in a];p=paired([K[r['trial']]['joint'] for r in a],[r['joint'] for r in a]);sj=sum(r['joint'] for r in a);kj=sum(K[r['trial']]['joint'] for r in a)
        reason='NO_DOUBLE_KILL' if C.no_double_kill(a) else 'MAP_KILL' if C.map_kill(ds) else 'BAND_KILL' if C.band_kill([r['S2'] for r in a]) else 'FLOOR_KILL' if C.floor_kill(sj,kj,p['p']) else None
        out[arm]=dict(kill=reason,median_paired_J=statistics.median(ds),median_S2=statistics.median(r['S2'] for r in a),J5=sj,K0_J5=kj,floor_test=p)
    return out
def metrics(a,k,n):
    aa={r['trial']:r for r in a};kk={r['trial']:r for r in k};nn={r['trial']:r for r in n};ts=sorted(set(aa)&set(kk));ns=sorted(set(aa)&set(nn))
    pk=paired([aa[t]['group_corner'] for t in ts],[kk[t]['group_corner'] for t in ts]);pn=paired([aa[t]['group_corner'] for t in ns],[nn[t]['group_corner'] for t in ns])
    c=sum(r['group_corner'] for r in a);kc=sum(r['group_corner'] for r in k);nc=sum(r['group_corner'] for r in n);e=sum(r['E'] for r in a);ke=sum(r['E'] for r in k)
    cj=[r for r in a if r['group_corner']];bands={f:qs([r[f] for r in cj]) for f in TARGET}
    target_inside=bool(cj) and C.target_band(bands)
    return dict(corners=c,K0_corners=kc,null_corners=nc,E=e,K0_E=ke,n=len(a),K0_p=pk['p'],null_p=pn['p'],above_K0=pk['wins']>pk['losses'] and pk['p']<.01,above_null=pn['wins']>pn['losses'] and pn['p']<.01,band=45<=statistics.median(r['S2'] for r in a)<=95,medianJ_gate=statistics.median(r['J'] for r in a)>=statistics.median(r['J'] for r in k)-5,target_inside=target_inside,rise=C.median_rise([r['occupancy_1_4'] for r in a],[r['occupancy_5_8'] for r in a]),E_gate=e>=3 and e*len(k)>=ke*len(a),tests=dict(C5_K0=pk,C5_null=pn),within_corner_RJM=bands)
def classify(m,status=None):
    if status in ('FAILED_CONTROL','NO_ELIGIBLE_ARM','KILLED','NO_MECHANISM'):return status
    if C.null_reaches(m['null_corners'],m['above_null']):return 'NULL_REACHES'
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
