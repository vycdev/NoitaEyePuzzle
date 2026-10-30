"""Owned integration of the pinned661 E/corner reducers and ordered finalizer."""
from common685 import *
sys.path.insert(0,str(D/'reused611'))
import study599 as T
from second685 import verify
from scipy.stats import binom
L=(98,102,117,101,136,123,118,119,113);OFF=[sum(L[:i]) for i in range(9)]
TARGET=dict(R=363,J=111,M=252)
def graph(H):
    p=list(range(sum(L)));size=[1]*len(p)
    def root(x):
        while p[x]!=x:p[x]=p[p[x]];x=p[x]
        return x
    for h in H:
        for t in range(h['length']):
            a,b=root(OFF[h['i']]+h['start']+t),root(OFF[h['j']]+h['other_start']+t)
            if a!=b:
                if size[a]<size[b]:a,b=b,a
                p[b]=a;size[a]+=size[b]
    hist=collections.Counter(size[x] for x in range(len(p)) if p[x]==x);R=sum(s*c for s,c in hist.items() if s>1);J=sum(c for s,c in hist.items() if s>1)
    return dict(R=R,J=J,M=R-J,component_histogram={str(k):v for k,v in sorted(hist.items())})
def score(p):
    r=T.score(p);r.update(graph(p['H']));r['passage_histogram']=dict(collections.Counter(str(h['length']) for h in p['H']))
    r['point']=all(r[f]>=v for f,v in TARGET.items());r['E']=r['point'] and r['group_corner']
    for f,v in TARGET.items():r[f+'_alone']=r[f]>=v
    return r
def paired(a,b):
    assert len(a)==len(b)
    w=sum(bool(x) and not bool(y) for x,y in zip(a,b));l=sum(bool(y) and not bool(x) for x,y in zip(a,b));m=w+l
    return dict(wins=w,losses=l,ties=len(a)-m,n=len(a),zero_discordance=not m,p=float(binom.sf(w-1,m,.5)) if m else 1.)
def aggregate(rs):
    out={}
    for scope in ('all','en','fi'):
        out[scope]={}
        for a in ORDER:
            v=[r for r in rs if r['id']==a and (scope=='all' or r['language']==scope)]
            if not v:continue
            c=[r for r in v if r['group_corner']];n=len(v)
            z=dict(n=n,books=dict(collections.Counter(str(r['book']['id']) for r in v)),doubles=sum(r['doubles'] for r in v),floor_hits={f:sum(r['hits'][f] for r in v) for f in T.FLOORS},floor_medians={f:quant([r[f] for r in v],.5) for f in T.FLOORS},features={f:dict(overall=qs([r[f] for r in v]),corners=qs([r[f] for r in c])) for f in ('R','J','M','S2','E8','flatness','b','bc',*[f'occupancy_{s}' for s in T.BINS])},passage_lengths=dict(sum((collections.Counter(r['passage_histogram']) for r in v),collections.Counter())),component_sizes=dict(sum((collections.Counter(r['component_histogram']) for r in v),collections.Counter())))
            z['binding_floors']=[f for f in T.FLOORS if z['floor_hits'][f]==min(z['floor_hits'].values())]
            for f in ('joint','group_corner','E','point','R_alone','J_alone','M_alone','run13'):
                k=sum(bool(r[f]) for r in v);z[f]=dict(count=k,n=n,exact95=cp(k,n),zero_is_upper_bound=k==0)
            z['E_and_E8_le_227']=sum(r['E'] and r['E8'] is not None and r['E8']<=.227 for r in v)
            first=[sum(r['first_counts'][i] for r in v) for i in range(64)];risk=[sum(r['risk_counts'][i] for r in v) for i in range(64)]
            early=sum(first[:4])/sum(risk[:4]) if sum(risk[:4]) else 0;late=sum(first[4:8])/sum(risk[4:8]) if sum(risk[4:8]) else 0
            z['H']=late/early if early else None;z['first_counts']=first;z['risk_counts']=risk
            z['occupancy_pooled']={b:sum(sum(r['lag_counts'][lo:hi]) for r in v)/sum(sum(r['opportunities'][lo:hi]) for r in v) for b,(lo,hi) in zip(T.BINS,((0,4),(4,8),(8,16),(16,32),(32,64)))}
            out[scope][a]=z
    return out
def ratio(K,A):
    k,n=sum(r['E'] for r in K),len(K);a,m=sum(r['E'] for r in A),len(A)
    kl,kh=cp(k,n,.025);al,ah=cp(a,m,.025)
    return dict(K0_E=k,K0_n=n,arm_E=a,arm_n=m,estimate='INF' if not a and k else (None if not a else (k/n)/(a/m)),conservative_exact95=[kl/ah if ah else 'INF',kh/al if al else 'INF'],method='P(E|K0)/P(E|arm), ratio of simultaneous97.5% exact marginal intervals, Bonferroni>=95%; paired dependence permitted. E is rare in K0 too.')
def arm_verdict(A,K,N,status=None):
    byA={r['trial']:r for r in A};byK={r['trial']:r for r in K};byN={r['trial']:r for r in N};tt=sorted(set(byA)&set(byK));nt=sorted(set(byA)&set(byN));n=len(A)
    if not n:return dict(verdict=status or 'NO_COVARIANT_ARM',tests={})
    assert all(not r['E'] or r['group_corner'] for r in A+K+N)
    c=sum(r['group_corner'] for r in A);k=sum(r['group_corner'] for r in K);e=sum(r['E'] for r in A);ke=sum(r['E'] for r in K)
    testK=paired([byA[t]['group_corner'] for t in tt],[byK[t]['group_corner'] for t in tt]);testN=paired([byA[t]['group_corner'] for t in nt],[byN[t]['group_corner'] for t in nt])
    corner=c/len(A)>k/len(K) and testK['p']<=.025;joint=sum(r['joint'] for r in A)/len(A)>=sum(r['joint'] for r in K)/len(K)-.05
    erate=e*len(K)>=ke*len(A);bands={f:[quant([r[f] for r in A if r['group_corner']],.025),quant([r[f] for r in A if r['group_corner']],.975)] for f in TARGET}
    bandok=all(lo is not None and lo<=TARGET[f]<=hi for f,(lo,hi) in bands.items())
    reaches=c>=1 and bool(nt) and sum(byN[t]['group_corner'] for t in nt)>=sum(byA[t]['group_corner'] for t in nt)
    if status in ('FAILED_CONTROL','UNPOWERED','NO_COVARIANT_ARM','DOUBLES_KILL','FLOOR_KILL','MAP_KILL'):v=status
    elif reaches:v='NULL_REACHES'
    elif c>=7*n/64 and corner and testN['p']<=.025 and joint and e>=4 and erate and bandok:v='CANDIDATE'
    elif joint and corner and e>=2 and erate:v='PARTIAL'
    elif joint and corner and (not erate or e<2):v='MAP_LOSS'
    elif corner and not joint:v='FLOOR_TRADEOFF'
    else:v='NONE'
    if status=='DESCRIPTIVE_ONLY' and v in ('CANDIDATE','PARTIAL'):v='NONE'
    return dict(verdict=v,n=n,corners=c,E=e,joint_gate=joint,E_rate_gate=erate,band_gate=bandok,bands=bands,null_subset_n=len(nt),null_subset_arm_corners=sum(byA[t]['group_corner'] for t in nt),null_subset_null_corners=sum(byN[t]['group_corner'] for t in nt),tests=dict(corner_vs_K0=testK,corner_vs_null=testN),likelihood_ratio=ratio(K,A),power_status=status)
def finalizer(rs,kept,status=None,kills=None):
    kills=kills or {};out={}
    for scope in ('all','en','fi'):
        r=[x for x in rs if scope=='all' or x['language']==scope];K=[x for x in r if x['id']=='K0'];arms={}
        for a in kept:
            arms[a]=arm_verdict([x for x in r if x['id']==a],K,[x for x in r if x['id']==a+'_NULL'],status)
        ranking=sorted(kept,key=lambda a:(-sum(x['group_corner'] for x in r if x['id']==a),-(quant([x['J'] for x in r if x['id']==a],.5) or 0),ARMS.index(a)))
        best=ranking[0] if ranking else None
        if status in ('FAILED_CONTROL','UNPOWERED','NO_COVARIANT_ARM'):v=status
        elif not best:v=next((name for name in ('DOUBLES_KILL','FLOOR_KILL','MAP_KILL') if kills and name in kills.values()),'NONE')
        else:v=arms[best]['verdict']
        host='Unknown' if best and best.startswith('EDGE') else 'Letter-dependent';other='Context' if host=='Letter-dependent' else 'Letter-dependent'
        weights={'CANDIDATE':{host:3,'Heavy':-2,other:-1},'PARTIAL':{host:1,'Heavy':-1},'NONE':{'Heavy':1,'Unknown':-1}}.get(v,{})
        out[scope]=dict(verdict=v,best_arm=best,arms=arms,kills=kills,weights=weights)
    return out
def markdown(v):
    out=['|Scope|Verdict|Best arm|Weights|','|---|---|---|---|']
    for s in ('all','en','fi'):out.append('|'+ '|'.join(map(str,[s,v[s]['verdict'],v[s]['best_arm'],v[s]['weights']]))+'|')
    out+=['','|Scope|Arm|Verdict|Corner p K0 / null|E likelihood ratio K0:arm (95%)|','|---|---|---|---|---|']
    for s in ('all','en','fi'):
        for a in ARMS:
            if a not in v[s]['arms']:continue
            z=v[s]['arms'][a];lr=z['likelihood_ratio'];out.append('|'+ '|'.join(map(str,[s,a,z['verdict'],str(z['tests']['corner_vs_K0']['p'])+' / '+str(z['tests']['corner_vs_null']['p']),str(lr['estimate'])+' '+str(lr['conservative_exact95'])]))+'|')
    return '\n'.join(out)+'\n'
def table(z):
    out=['|Scope|Arm|n|Floor hits P/X/C/NC/T; binding|Joints (95%)|Corners (95%)|E (95%)|Median J|S2 / E8|','|---|---|---:|---|---|---|---|---:|---|']
    for s in ('all','en','fi'):
        for a in ORDER:
            if a not in z[s]:continue
            x=z[s][a];fmt=lambda f:str(x[f]['count'])+' '+str(x[f]['exact95'])
            out.append('|'+ '|'.join(map(str,[s,a,x['n'],'/'.join(str(x['floor_hits'][f]) for f in T.FLOORS)+'; '+','.join(x['binding_floors']),fmt('joint'),fmt('group_corner'),fmt('E'),x['features']['J']['overall']['median'],str(x['features']['S2']['overall']['median'])+' / '+str(x['features']['E8']['overall']['median'])]))+'|')
    return '\n'.join(out)+'\n'
def extended(z):
    out=['|Scope|Arm|Point / R / J / M alone|R / J / M overall q2.5 / median / q97.5|R / J / M within corners q2.5 / median / q97.5|Occupancy five bins (pooled)|H|Flat all / b / bc|13-run / doubles|E and E8<=.227|Passage lengths|','|---|---|---|---|---|---|---|---|---|---|---|']
    for s in ('all','en','fi'):
        for a in ORDER:
            if a not in z[s]:continue
            x=z[s][a];bands=lambda part:'; '.join('/'.join(str(x['features'][f][part][q]) for q in ('q025','median','q975')) for f in TARGET)
            out.append('|'+ '|'.join(map(str,[s,a,'/'.join(str(x[f]['count']) for f in ('point','R_alone','J_alone','M_alone')),bands('overall'),bands('corners'),'/'.join(str(x['occupancy_pooled'][b]) for b in T.BINS),x['H'],'/'.join(str(x['features'][f]['overall']['median']) for f in ('flatness','b','bc')),str(x['run13']['count'])+' / '+str(x['doubles']),x['E_and_E8_le_227'],x['passage_lengths']]))+'|')
    out+=['','Published T passage lengths: 25x3,26,27,28x8,30,33x3,34. Whole groups are the uncertainty unit; zero events give an upper bound.']
    return '\n'.join(out)+'\n'
def write_tables(rs,kept,base=D,prefix='',status=None,kills=None):
    z=aggregate(rs);v=finalizer(rs,kept,status,kills)
    for s in z:save(prefix+'SUMMARY_'+s.upper()+'.json',z[s],base)
    save(prefix+'VERDICT.json',v,base);(base/(prefix+'TABLES.md')).write_text(table(z));(base/(prefix+'EXTENDED.md')).write_text(extended(z));(base/(prefix+'VERDICT.md')).write_text(markdown(v))
    return z,v
