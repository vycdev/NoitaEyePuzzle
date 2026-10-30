"""Pinned661 scores/graph and new literal owner finalizer, one frozen row order."""
from common739 import *
sys.path.insert(0,str(D/'reused611/vendor/results/marathon31_delayed_commit_20261030'))
import study548 as S
import counters as C
from types import SimpleNamespace
from scipy.stats import binom
T=SimpleNamespace(S=S,FLOORS={f:v for f,v in S.FLOORS.items() if f!='max_offsets'},BINS=('1_4','5_8','9_16','17_32','33_64'))
TARGET=dict(R=363,J=111,M=252);L=(98,102,117,101,136,123,118,119,113);OFF=[sum(L[:i]) for i in range(9)]
def gaps(bodies):
 counts=[sum(x==y for s in bodies for x,y in zip(s,s[g:])) for g in range(2,13)]
 O=sum(counts[1::2]);V=sum(counts[::2]);return dict(gap_counts=counts,O=O,V=V,gap_total=O+V,Omega=O/(O+V) if O+V else None)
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
def run_histogram(S):
 hist=collections.Counter()
 for a,b in itertools.combinations(S,2):
  d=C.lcp(a,b)
  if not 0<d<min(len(a),len(b)):continue
  for yes,g in itertools.groupby(a[i]==b[i] for i in range(d+1,min(d+65,len(a),len(b)))):
   if yes:hist[str(len(list(g)))]+=1
 return dict(sorted(hist.items()))
def joint_reduce(r):return all(r['hits'].values())
def corner_reduce(r):return joint_reduce(r) and 45<=r['S2']<=95 and r['occupancy_1_4']<=6/144 and r['occupancy_5_8']>=8/144
def E_reduce(r):return corner_reduce(r) and all(r[k]>=v for k,v in TARGET.items())
def score(p):
 r=S.score(p);r['six_joint']=r['joint'];r['six_hits']=r['hits'].copy();r['hits']={f:r['six_hits'][f] for f in T.FLOORS};r['joint']=all(r['hits'].values())
 r['group_corner']=corner_reduce(r)
 r['guards']=p['guards'];r['selected_guards']=p['selected_guards'];r.update(graph(p['H']));r['passage_histogram']=dict(collections.Counter(str(h['length']) for h in p['H']))
 r['point']=all(r[f]>=v for f,v in TARGET.items());r['E']=E_reduce(r)
 for f,v in TARGET.items():r[f+'_alone']=r[f]>=v
 r.update(gaps(p['S']));r['return_run_histogram']=run_histogram(p['S']);r['run13_count']=sum(v for k,v in r['return_run_histogram'].items() if int(k)>=13);r['exact_mask']=r['E1W1_mask'][:49]=='1'*24+'0'*4+'1'*4+'0'*4+'1'*13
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
            z=dict(n=n,books=dict(collections.Counter(str(r['book']['id']) for r in v)),doubles=sum(r['doubles'] for r in v),floor_hits={f:sum(r['hits'][f] for r in v) for f in T.FLOORS},floor_medians={f:quant([r[f] for r in v],.5) for f in T.FLOORS},features={f:dict(overall=qs([r[f] for r in v]),corners=qs([r[f] for r in c])) for f in ('R','J','M','S2','E8','Omega','O','V','gap_total','flatness','b','bc',*[f'occupancy_{s}' for s in T.BINS])},passage_lengths=dict(sum((collections.Counter(r['passage_histogram']) for r in v),collections.Counter())),component_sizes=dict(sum((collections.Counter(r['component_histogram']) for r in v),collections.Counter())))
            z['passage_lengths']=dict(sorted(z['passage_lengths'].items()));z['component_sizes']=dict(sorted(z['component_sizes'].items()));z['return_run_histogram']=dict(sorted(sum((collections.Counter(r.get('return_run_histogram',{})) for r in v),collections.Counter()).items()));z['run13_total']=sum(r.get('run13_count',0) for r in v);z['binding_floors']=[f for f in T.FLOORS if z['floor_hits'][f]==min(z['floor_hits'].values())]
            for f in ('joint','group_corner','E','point','R_alone','J_alone','M_alone','run13','exact_mask'):
                k=sum(bool(r[f]) for r in v);z[f]=dict(count=k,n=n,exact95=cp(k,n),zero_is_upper_bound=k==0)
            z['E_and_E8_le_227']=sum(r['E'] and r['E8'] is not None and r['E8']<=.227 for r in v)
            z['E_and_E8_le_227_exact95']=cp(z['E_and_E8_le_227'],n)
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
def decide(f,status=None):
 if status in ('FAILED_CONTROL','NO_ELIGIBLE_ARM','KILLED'):return status
 if f['null_reaches']:return 'NULL_REACHES'
 if status=='UNPOWERED_COHORT':return status
 if f['gain'] and f['E_gate'] and f['S2_band'] and f['map_band'] and f['rise'] and f.get('Omega_OK',True):return 'CANDIDATE'
 if f['gain'] and f['S2_band'] and (not f['map_band'] or not f['rise']):return 'PARTIAL'
 if f['gain'] and (not f['S2_band'] or not f['map_band']):return 'MAP_TRADEOFF'
 return 'NONE'

def arm_verdict(A,K,N,status=None):
 byA={r['trial']:r for r in A};byK={r['trial']:r for r in K};byN={r['trial']:r for r in N};tt=sorted(set(byA)&set(byK));nt=sorted(set(byA)&set(byN));n=len(A)
 if not n:return dict(verdict=status or 'NO_ELIGIBLE_ARM',tests={})
 testK=paired([byA[t]['group_corner'] for t in tt],[byK[t]['group_corner'] for t in tt]);testN=paired([byA[t]['group_corner'] for t in nt],[byN[t]['group_corner'] for t in nt])
 c=sum(r['group_corner'] for r in A);k=sum(r['group_corner'] for r in K);e=sum(r['E'] for r in A);ke=sum(r['E'] for r in K)
 bands={f:[quant([r[f] for r in A if r['group_corner']],.025),quant([r[f] for r in A if r['group_corner']],.975)] for f in TARGET}
 flags=dict(null_reaches=any(r['group_corner'] for r in N) and testN['p']>=.01,gain=testK['p']<.01 and testN['p']<.01 and c*len(K)>k*n,E_gate=e>=3 and e*len(K)>=ke*n,S2_band=45<=statistics.median(r['S2'] for r in A)<=95,map_band=all(lo is not None and lo<=TARGET[f]<=hi for f,(lo,hi) in bands.items()),Omega_OK=not gap_placement(A)['OUT'],rise=statistics.median(r['occupancy_5_8'] for r in A)>statistics.median(r['occupancy_1_4'] for r in A))
 return dict(verdict=decide(flags,status),n=n,corners=c,E=e,flags=flags,bands=bands,null_subset_n=len(nt),null_subset_arm_corners=sum(byA[t]['group_corner'] for t in nt),null_subset_null_corners=sum(byN[t]['group_corner'] for t in nt),tests=dict(corner_vs_K0=testK,corner_vs_null=testN),likelihood_ratio=ratio(K,A),power_status=status)

def finalizer(rs,kept,status=None,kills=None,instrument=False):
 out={};priority={'CANDIDATE':0,'PARTIAL':1,'MAP_TRADEOFF':2,'NONE':3,'UNPOWERED_COHORT':4,'NULL_REACHES':5,'KILLED':6,'NO_ELIGIBLE_ARM':7,'FAILED_CONTROL':8}
 for scope in ('all','en','fi'):
  r=[x for x in rs if scope=='all' or x['language']==scope];K=[x for x in r if x['id']=='K0'];arms={a:arm_verdict([x for x in r if x['id']==a],K,[x for x in r if x['id']==a+'_NULL'],status) for a in kept}
  ranking=sorted(kept,key=lambda a:(priority[arms[a]['verdict']],-arms[a].get('corners',0),-sum(x['joint'] for x in r if x['id']==a),ARMS.index(a)))
  best=ranking[0] if ranking else None;v=status if status in ('FAILED_CONTROL','NO_ELIGIBLE_ARM','KILLED') else arms[best]['verdict'] if best else 'NO_ELIGIBLE_ARM'
  weights={'CANDIDATE':{'Letter-dependent':3,'Heavy':-2,'Context':-1},'PARTIAL':{'Letter-dependent':1,'Heavy':-1},'NONE':{'Heavy':1,'Unknown':-1} if instrument else {}}.get(v,{})
  out[scope]=dict(verdict=v,best_arm=best,arms=arms,kills=kills or {},weights=weights if scope=='all' else {},instrument_gate=instrument)
 return out

def markdown(v):
 out=['|Scope|Verdict|Best arm|Weights|','|---|---|---|---|']
 for s in ('all','en','fi'):out.append('|'+ '|'.join(map(str,[s,v[s]['verdict'],v[s]['best_arm'],v[s]['weights']]))+'|')
 out+=['','|Scope|Arm|Verdict|Corner p K0 / null|E ratio K0:arm (95%)|','|---|---|---|---|---|']
 for s in ('all','en','fi'):
  for a in ARMS:
   if a not in v[s]['arms']:continue
   z=v[s]['arms'][a]
   if not z['tests']:continue
   lr=z['likelihood_ratio'];out.append('|'+ '|'.join(map(str,[s,a,z['verdict'],str(z['tests']['corner_vs_K0']['p'])+' / '+str(z['tests']['corner_vs_null']['p']),str(lr['estimate'])+' '+str(lr['conservative_exact95'])]))+'|')
 return '\n'.join(out)+'\n'

def write_tables(rs,kept,base=D,prefix='',status=None,kills=None,instrument=False):
 z=aggregate(rs);v=finalizer(rs,kept,status,kills,instrument)
 for s in z:save(prefix+'SUMMARY_'+s.upper()+'.json',z[s],base)
 save(prefix+'VERDICT.json',v,base);(base/(prefix+'TABLES.md')).write_text(table(z));(base/(prefix+'EXTENDED.md')).write_text(extended(z));(base/(prefix+'VERDICT.md')).write_text(markdown(v))
 return z,v

def gap_placement(A):
 v=[r['Omega'] for r in A if r.get('Omega') is not None];n=len(v)
 if not n:return dict(n=0,p=None,OUT=False)
 # Twice the smaller inclusive add-one empirical tail, capped at one.
 lo=(1+sum(x<=5/11 for x in v))/(n+1);hi=(1+sum(x>=5/11 for x in v))/(n+1);p=min(1.,2*min(lo,hi))
 return dict(n=n,p=p,lower_tail=lo,upper_tail=hi,OUT=p<=.02)
def pilot_kills(rs):
 by={(r['id'],r['trial']):r for r in rs};ts=sorted(r['trial'] for r in rs if r['id']=='K0');kj=sum(by['K0',t]['joint'] for t in ts);out={}
 for a in ARMS:
  v=[by[a,t] for t in ts];loss=statistics.median(by[a,t]['J']-by['K0',t]['J'] for t in ts);s2=statistics.median(r['S2'] for r in v);j5=sum(r['joint'] for r in v);p=paired([by['K0',t]['joint'] for t in ts],[by[a,t]['joint'] for t in ts])
  triggers=[]
  if any(r['doubles'] for r in v):triggers.append('NO_DOUBLE_KILL')
  if gap_placement(v)['OUT']:triggers.append('GAP_KILL')
  if loss< -10:triggers.append('MAP_KILL')
  if not 45<=s2<=95:triggers.append('BAND_KILL')
  if 2*j5<kj and p['p']<.01:triggers.append('FLOOR_KILL')
  out[a]=dict(kill=triggers[0] if triggers else None,all_triggers=triggers,paired_median_J_difference=loss,medianS2=s2,J5=j5,K0_J5=kj,floor_test=p)
 return out

# One shared production kill consumer for the pilot and pre-block rehearsals.
def kill_arm(v,K):
 byK={r['trial']:r for r in K};loss=statistics.median(r['J']-byK[r['trial']]['J'] for r in v);s2=statistics.median(r['S2'] for r in v);aj=sum(r['joint'] for r in v);kj=sum(r['joint'] for r in K);p=paired([byK[r['trial']]['joint'] for r in v],[r['joint'] for r in v]);gp=gap_placement(v);tr=[]
 if any(r['doubles'] for r in v):tr.append('NO_DOUBLE_KILL')
 if gp['OUT']:tr.append('GAP_KILL')
 if loss<-10:tr.append('MAP_KILL')
 if not 45<=s2<=95:tr.append('BAND_KILL')
 if 2*aj<kj and p['p']<.01:tr.append('FLOOR_KILL')
 return dict(kill=tr[0] if tr else None,all_triggers=tr,paired_median_J_difference=loss,medianS2=s2,J5=aj,K0_J5=kj,floor_test=p,gap=gp)
