"""Step701 consumers: inherited661 E/floors plus frozen mask verdict."""
from common701 import *
sys.path.insert(0,str(D/'reused611'))
import study599 as T
from second701 import verify
from scipy.stats import binom
L=(98,102,117,101,136,123,118,119,113);OFF=[sum(L[:i]) for i in range(9)]
TARGET=dict(R=363,J=111,M=252)
MASK='1'*24+'0'*4+'1'*4+'0'*4+'1'*13
SHAPE='0'*4+'1'*4+'0'*4+'1'*13
def mask_routes(S):
 events=[];opening=[];shape=[]
 for i,j in itertools.combinations(range(len(S)),2):
  n=min(len(S[i]),len(S[j]));bits=''.join('1' if S[i][t]==S[j][t] else '0' for t in range(n));d=next((t for t,x in enumerate(bits) if x=='0'),n)
  if d>=13:opening.append(dict(pair=[i,j],position=0,length=d,kind='opening'))
  # Binding 13-run statistic retains the inherited post-first-fork lag1..64 horizon.
  lo=d+1;hi=min(n,d+65);t=lo
  while t<hi:
   if bits[t]=='0':t+=1;continue
   end=t+1
   while end<hi and bits[end]=='1':end+=1
   if end-t>=13:events.append(dict(pair=[i,j],position=t,length=end-t,kind='post-fork',lag=t-d))
   t=end
  for t in range(d,max(d,n-len(SHAPE)+1)):
   if bits[t:t+len(SHAPE)]==SHAPE:shape.append(dict(pair=[i,j],position=t))
 return dict(exact_mask=''.join('1' if a==b else '0' for a,b in zip(S[0],S[1]))[:49]==MASK,shape_mask=bool(shape),shape_events=shape,run13=bool(events),run_events=events,opening_run_events=opening)
def median_ci(xs,alpha=.05):
 if not xs:return [None,None]
 a=sorted(xs);n=len(a);k=0
 if 2**(1-n)>.05:return ['-INF','INF']
 while k+1<=n//2 and float(binom.cdf(k,n,.5))<=alpha/2:k+=1
 return [a[max(0,k-1)],a[min(n-1,n-k)]]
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
    r.update(mask_routes(p['S']));r['A']=p.get('A',{}).get('primary',0);r['A_any']=p.get('A',{}).get('any',0)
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
            z['A_sum']=sum(r.get('A',0) for r in v);z['A_any_sum']=sum(r.get('A_any',0) for r in v);z['mask_events_per_expected_window']=sum(r['exact_mask'] for r in v)/z['A_sum'] if z['A_sum'] else None;z['run_events']=[dict(trial=r['trial'],runs=r['run_events']) for r in v if r['run_events']];z['mask_trials']=[r['trial'] for r in v if r['exact_mask']];z['median_J_exact95']=median_ci([r['J'] for r in v])
            z['binding_floors']=[f for f in T.FLOORS if z['floor_hits'][f]==min(z['floor_hits'].values())]
            for f in ('joint','group_corner','E','point','R_alone','J_alone','M_alone','run13','exact_mask','shape_mask'):
                k=sum(bool(r[f]) for r in v);z[f]=dict(count=k,n=n,exact95=cp(k,n),zero_is_upper_bound=k==0)
            z['E_and_E8_le_227']=sum(r['E'] and r['E8'] is not None and r['E8']<=.227 for r in v)
            first=[sum(r['first_counts'][i] for r in v) for i in range(64)];risk=[sum(r['risk_counts'][i] for r in v) for i in range(64)]
            early=sum(first[:4])/sum(risk[:4]) if sum(risk[:4]) else 0;late=sum(first[4:8])/sum(risk[4:8]) if sum(risk[4:8]) else 0
            z['H']=late/early if early else None;z['first_counts']=first;z['risk_counts']=risk
            z['occupancy_pooled']={b:sum(sum(r['lag_counts'][lo:hi]) for r in v)/sum(sum(r['opportunities'][lo:hi]) for r in v) for b,(lo,hi) in zip(T.BINS,((0,4),(4,8),(8,16),(16,32),(32,64)))}
            out[scope][a]=z
    return out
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
def decide_counts(a,k,n,meta,status=None):
 """Actual finalizer core; power and observed rows call this exact function."""
 if status in ('FAILED_CONTROL','NO_COVARIANT_ARM','DOUBLES_KILL','FLOOR_KILL','MAP_KILL'):return status
 if a['doubles']:return 'DOUBLES_KILL'
 # Null subset comparison is counts on precisely matching block IDs.
 if (a['exact'] or a['run']) and (meta['null_arm_count']>0 or meta['null_count']>0) and meta['null_count']>=meta['null_arm_count']:return 'NULL_REACHES'
 if meta['constructive'] and meta['A_sum']<1:return 'SOURCE_LIMITED'
 joint=20*a['joint']*k['n']>=20*k['joint']*a['n']-a['n']*k['n']
 corners_ok=meta['corner_reverse_p']>.025
 mapok=meta['paired_median_J']>=-10
 exactK=a['exact']>k['exact'] and meta['exactK_p']<=.025
 exactN=meta['exactN_p']<=.025
 runK=a['run']>k['run'] and meta['runK_p']<=.025
 candidate=a['exact']>=8 and exactK and exactN and joint and corners_ok and mapok
 partial=(a['exact']>=6 and exactK) or runK
 if status=='DESCRIPTIVE_ONLY':return 'NONE'
 if candidate:return 'MASK_CANDIDATE'
 if partial and joint and corners_ok:return 'MASK_PARTIAL'
 if partial and (not joint or not corners_ok or not mapok):return 'MASK_MAP_LOSS'
 return 'NONE'
def arm_verdict(A,K,N,status=None,constructive=True):
 byA={r['trial']:r for r in A};byK={r['trial']:r for r in K};byN={r['trial']:r for r in N};tt=sorted(set(byA)&set(byK));nt=sorted(set(byA)&set(byN))
 if not A:return dict(verdict=status or 'NO_COVARIANT_ARM',tests={})
 count=lambda rs:dict(n=len(rs),exact=sum(r['exact_mask'] for r in rs),run=sum(r['run13'] for r in rs),joint=sum(r['joint'] for r in rs),corner=sum(r['group_corner'] for r in rs),doubles=sum(r['doubles'] for r in rs))
 def test(f,other,times):return paired([byA[t][f] for t in times],[other[t][f] for t in times])
 tests=dict(exact_vs_K0=test('exact_mask',byK,tt),exact_vs_null=test('exact_mask',byN,nt),run_vs_K0=test('run13',byK,tt),corner_K0_vs_arm=paired([byK[t]['group_corner'] for t in tt],[byA[t]['group_corner'] for t in tt]))
 # The null event is the union of exact mask and run13, computed per whole group.
 na=sum(byA[t]['exact_mask'] or byA[t]['run13'] for t in nt);nn=sum(byN[t]['exact_mask'] or byN[t]['run13'] for t in nt)
 ds=[byA[t]['J']-byK[t]['J'] for t in tt]
 meta=dict(null_arm_count=na,null_count=nn,null_subset_n=len(nt),constructive=constructive,A_sum=sum(r.get('A',0) for r in A),corner_reverse_p=tests['corner_K0_vs_arm']['p'],paired_median_J=statistics.median(ds),exactK_p=tests['exact_vs_K0']['p'],exactN_p=tests['exact_vs_null']['p'],runK_p=tests['run_vs_K0']['p'])
 return dict(verdict=decide_counts(count(A),count(K),count(N),meta,status),tests=tests,meta=meta,counts=dict(arm=count(A),K0=count(K),null=count(N)),paired_median_J_exact95=median_ci(ds),power_status=status)
def finalizer(rs,kept,status=None,kills=None):
 kills=kills or {};out={}
 for scope in ('all','en','fi'):
  r=[x for x in rs if scope=='all' or x['language']==scope];K=[x for x in r if x['id']=='K0'];arms={a:arm_verdict([x for x in r if x['id']==a],K,[x for x in r if x['id']==a+'_NULL'],status) for a in kept}
  ranking=sorted(kept,key=lambda a:(-sum(x['exact_mask'] for x in r if x['id']==a),-sum(x['run13'] for x in r if x['id']==a),-sum(x['group_corner'] for x in r if x['id']==a),-(quant([x['J'] for x in r if x['id']==a],.5) or 0),ARMS.index(a)))
  best=ranking[0] if ranking else None
  if status in ('FAILED_CONTROL','NO_COVARIANT_ARM'):v=status
  elif not best:v=next((name for name in ('DOUBLES_KILL','FLOOR_KILL','MAP_KILL') if name in kills.values()),'NONE')
  else:v=arms[best]['verdict']
  weights={'MASK_CANDIDATE':{'Unknown':3,'Heavy':-2,'Letter-dependent':-1},'MASK_PARTIAL':{'Unknown':1,'Heavy':-1}}.get(v,{})
  out[scope]=dict(verdict=v,best_arm=best,arms=arms,kills=kills,weights=weights)
 return out
def markdown(v):
 out=['|Scope|Verdict|Best arm|Weights|','|---|---|---|---|']
 for s in ('all','en','fi'):out.append('|'+ '|'.join(map(str,[s,v[s]['verdict'],v[s]['best_arm'],v[s]['weights']]))+'|')
 out+=['','|Scope|Arm|Verdict|Exact p K0 / null|Run p K0|Reverse corner p|Paired median J (exact95)|A|','|---|---|---|---|---|---|---|---|']
 for s in ('all','en','fi'):
  for a in ARMS:
   if a not in v[s]['arms']:continue
   z=v[s]['arms'][a];t=z['tests'];m=z['meta'];out.append('|'+ '|'.join(map(str,[s,a,z['verdict'],str(t['exact_vs_K0']['p'])+' / '+str(t['exact_vs_null']['p']),t['run_vs_K0']['p'],t['corner_K0_vs_arm']['p'],str(m['paired_median_J'])+' '+str(z['paired_median_J_exact95']),m['A_sum']]))+'|')
 return '\n'.join(out)+'\n'
def mask_table(z):
 out=['|Scope|Arm|n|Exact mask (95%)|Shape mask (95%)|Run13 (95%)|A primary / any|Mask / A|Median J exact95|','|---|---|---:|---|---|---|---|---|---|']
 for s in ('all','en','fi'):
  for a in ORDER:
   if a not in z[s]:continue
   x=z[s][a];fmt=lambda f:str(x[f]['count'])+' '+str(x[f]['exact95'])
   out.append('|'+ '|'.join(map(str,[s,a,x['n'],fmt('exact_mask'),fmt('shape_mask'),fmt('run13'),str(x['A_sum'])+' / '+str(x['A_any_sum']),x['mask_events_per_expected_window'],x['median_J_exact95']]))+'|')
 return '\n'.join(out)+'\n'
def write_tables(rs,kept,base=D,prefix='',status=None,kills=None):
 z=aggregate(rs);v=finalizer(rs,kept,status,kills)
 for s in z:save(prefix+'SUMMARY_'+s.upper()+'.json',z[s],base)
 save(prefix+'VERDICT.json',v,base)
 for name,text in [('TABLES',table(z)),('EXTENDED',extended(z)),('MASKS',mask_table(z)),('VERDICT',markdown(v))]:(base/(prefix+name+'.md')).write_text(text)
 return z,v
