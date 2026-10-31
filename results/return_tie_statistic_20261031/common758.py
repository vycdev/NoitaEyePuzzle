"""Step758 synthetic calibration; launch through isolated boot754."""
import sys,os,pathlib,json,hashlib,datetime,time,collections,itertools,math,statistics,copy,random,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2];P=pathlib.Path(__file__).resolve().parent;G=P/'generated'
sys.path.insert(0,str(ROOT/'results/marathon38_20261031'))
import common756 as V
from stage1_756 import cluster_split
from site752 import relocate,closure_stats
from place752 import fast_filter
from physical747 import verify
import source756
import numpy as np
from scipy.stats import spearmanr,rankdata
from scipy.special import expit
from scipy.optimize import minimize
L,OPEN,OFF,NAMES,fork,UF=V.L,V.OPEN,V.OFF,V.NAMES,V.fork,V.UF
load,stream,sha,objsha,edges,graph,qs=V.load,V.stream,V.sha,V.objsha,V.edges,V.graph,V.qs
O=ROOT/'results/eye_return_ties_20261030';Q=ROOT/'results/map_corner_confirm_20261031';M=ROOT/'results/marathon38_20261031'
START=datetime.datetime.fromisoformat('2026-10-31T03:46:21+00:00');END=START.timestamp()+10800;RESEARCH_END=END-1500
PY='/Users/vycdev/eyeloop/venv/bin/python';BOOT=ROOT/'results/key_selected_return_20261031/boot754.py'
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='758000000')
def save(n,x,base=P):
 p=base/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage,delivery=False):
 now=datetime.datetime.now(datetime.timezone.utc);r=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=(now-START).total_seconds(),remaining_seconds=END-now.timestamp())
 with(P/'CLOCK.jsonl').open('a')as f:f.write(json.dumps(r)+'\n')
 print(json.dumps(r),flush=True);assert now.timestamp()<(END if delivery else RESEARCH_END),'delivery reserve';return r
def checkpoint(stage,t,**z):save(stage.upper()+'_CHECKPOINT.json',dict(seconds=time.monotonic()-t,**z));clock(stage+'_checkpoint')
def rng(*tags):return random.Random(int.from_bytes(hashlib.sha256(json.dumps([758000000,*tags],separators=(',',':')).encode()).digest()[:8],'little'))
TREE=[]
for c in range(max(L)):
 gg=[tuple(i for i in g if c<L[i])for g in V.node_groups(c)];gg=[g for g in gg if g]
 for a,b in itertools.combinations(gg,2):
  i,j=a[0],b[0];lag=c-fork(i,j)
  if 1<=lag<=64:TREE.append((a,b,c,lag,next(k for k,(lo,hi)in enumerate(V.BINS)if lo<=lag<=hi)))
def events(seq=None,sites=None):
 ss=set(map(tuple,sites))if sites is not None else None;out=[]
 for a,b,c,lag,k in TREE:
  aliases=[(min(i,j),max(i,j),c)for i in a for j in b]
  hit=any(h in ss for h in aliases)if ss is not None else seq[a[0]][c]==seq[b[0]][c]
  if hit:out.append(dict(a=a,b=b,i=a[0],j=b[0],c=c,lag=lag,bin=k,aliases=aliases))
 return out
def components_at_clock(ev):
 out={}
 for c in set(e['c']for e in ev):
  es=[e for e in ev if e['c']==c];u=UF(9)
  for e in es:u.join(e['i'],e['j'])
  groups=collections.Counter(u.root(x)for x in set(e[k]for e in es for k in('i','j')))
  for e in es:out[e['i'],e['j'],c]=groups[u.root(e['i'])]
 return out
def event_summary(p):
 ev=events(p['S']);co=components_at_clock(ev);true=tc=ac=0
 for e in ev:
  tie=p['pt'][e['i']][e['c']]==p['pt'][e['j']][e['c']];big=co[e['i'],e['j'],e['c']]>=3;true+=tie;tc+=tie and big;ac+=(not tie)and big
 n=len(ev);return dict(events=n,t=true/n if n else 0.,cluster_share=(tc+ac)/n if n else 0.,true_returns=true,accidental_returns=n-true,true_cluster=tc,accidental_cluster=ac)
FEATURES=['same_clock_component','neighbor_1','neighbor_2','neighbor_4','node_pair_total']+['lag_'+str(k)for k in range(5)]+['map_sides_'+str(k)for k in range(3)]+['forces_gap_le2','forces_triple']
POINT={OFF[i]+t:(i,t)for i,n in enumerate(L)for t in range(n)}
def forced_flags(u,ra,rb,members=None):
 if ra==rb:return 0,0
 if members is None:members={u.root(g[0]):g for g in u.groups()}
 by=collections.defaultdict(dict)
 for r in(ra,rb):
  for x in members[r]:
   i,t=POINT[x];by[i][t]=r
 near=triple=False
 for ts in by.values():
  for t,r in ts.items():
   near|=any(t+d in ts and r!=ts[t+d]for d in(1,2))
   triple|=t+1 in ts and t+2 in ts and len({r,ts.get(t+1),ts.get(t+2)})>1
 return int(near),int(triple)
def features(seq,H,sites=None):
 """Accepts no plaintext, book, trial, language or machine."""
 ev=events(seq,sites);co=components_at_clock(ev);times=collections.defaultdict(list)
 for e in ev:times[e['a'],e['b']].append(e['c'])
 es=edges(H);u=graph(es,True);mapn={x for e in es for x in e};cache={};members={u.root(g[0]):g for g in u.groups()}
 for e in ev:
  i,j,c=e['i'],e['j'],e['c'];rr=tuple(sorted((u.root(OFF[i]+c),u.root(OFF[j]+c))))
  if rr not in cache:cache[rr]=forced_flags(u,*rr,members=members)
  ts=times[e['a'],e['b']];sides=int(OFF[i]+c in mapn)+int(OFF[j]+c in mapn)
  e['x']=[co[i,j,c]]+[int(any(0<abs(t-c)<=d for t in ts))for d in(1,2,4)]+[len(ts)]+[int(e['bin']==k)for k in range(5)]+[int(sides==k)for k in range(3)]+list(cache[rr])
 return ev
def row(p,cell,family,stage,with_features=False):
 z=dict(uid=f'{stage}/{p["trial"]}/{p["id"]}',trial=p['trial'],cell=cell,family=family,machine=p['machine'],language=p['language'],stage=stage,**event_summary(p))
 if with_features:
  ev=features(p['S'],p['H']);z['X']=[e['x']for e in ev];z['y']=[int(p['pt'][e['i']][e['c']]==p['pt'][e['j']][e['c']])for e in ev]
 return z
def countband(n):return '<40'if n<40 else'40-54'if n<55 else'55-95'if n<=95 else'>95'
def tieband(t):return '<.35'if t<.35 else'.35-.60'if t<=.60 else'>.60'
def finite(x):return float(x)if np.isfinite(x)else None
def corr(x,y):return finite(spearmanr(x,y).statistic)if len(x)>2 and len(set(x))>1 and len(set(y))>1 else None
def reliability(v):
 halves=[]
 for r in v:
  h=[[],[]]
  for e in r.get('audit_events',[]):h[e[2]].append(e)
  if not all(h):continue
  halves.append([[sum(e[0]for e in a)/len(a),len(a),sum(e[1]for e in a)/len(a)]for a in h])
 if not halves:return None
 rs=[corr([x[0][k]for x in halves],[x[1][k]for x in halves])for k in range(3)]
 full=[max(0,min(1,2*r/(1+r)))if r is not None and r>-1 else None for r in rs]
 ceil=lambda a,b:math.sqrt(full[a]*full[b])if full[a]is not None and full[b]is not None else None
 return dict(half_rho=dict(zip(['share','count','t'],rs)),spearman_brown=dict(zip(['share','count','t'],full)),share_t_ceiling=ceil(0,2),share_count_ceiling=ceil(0,1),scope='Deterministic hash split of event opportunities. Sampling ceiling only, not crossed-source key reliability; dependent clocks limit interpretation.')
def summarize(v):
 n=sum(r['events']for r in v);t=sum(r['true_returns']for r in v);a=n-t
 boxes={f'{b}/{c}':dict(n=0)for b in('<40','40-54','55-95','>95')for c in('<.35','.35-.60','>.60')}
 for r in v:boxes[countband(r['events'])+'/'+tieband(r['t'])]['n']+=1
 return dict(n=len(v),events=qs([r['events']for r in v]),true_share=qs([r['t']for r in v]),cluster_share=qs([r['cluster_share']for r in v]),true_clustered_rate=sum(r['true_cluster']for r in v)/t if t else None,accidental_clustered_rate=sum(r['accidental_cluster']for r in v)/a if a else None,spearman_share_count=corr([r['cluster_share']for r in v],[r['events']for r in v]),spearman_share_t=corr([r['cluster_share']for r in v],[r['t']for r in v]),reliability=reliability(v),boxes=boxes)
LABELS=['FAILED_CONTROL','INCOMPLETE','STAT_WEAK','TIES_MOST','ACCIDENTS_MOST','MIXED']
def validate_table(rows):
 seen=set()
 for r in rows:
  assert r['uid']not in seen;seen.add(r['uid']);assert r['family']!='SITES','SITES leakage'
  assert r['feature_names']==FEATURES,'forbidden feature'
  assert r['fit_role']in('train','calibration','test')
  assert r['coverage_role']=='other_machine_heldout','in-sample coverage'
  assert len(r['event_folds'])==r['events']and len(set(r['event_folds']))<=1,'event fold leakage'
  assert r['fold']==(r['trial']//9)%2,'block split'
 return dict(status='PASS',rows=len(rows))
def finalizer(rows,eye,ledger_path=P/'CONTROL_LEDGER.json'):
 state=load(ledger_path);assert sha(ledger_path)==load(ledger_path.with_name('CONTROL_STATE_SEAL.json'))['ledger_sha256']
 validate_table(rows);rep=state['repairs'];failed=not state['controls_pass']or len(rep['wrong_value_logic'])>2 or len(rep['postblock_no_value'])>2 or len(rep['formatting'])>3
 if failed:label='FAILED_CONTROL'
 elif not state['complete']:label='INCOMPLETE'
 elif not state['gate_pass']:label='STAT_WEAK'
 elif eye['lower']>=.5 and all(eye['estimate']>eye['low_q975'][m]for m in('FRAME_PRODUCT_c32','K0')):label='TIES_MOST'
 elif eye['upper']<=.35 and all(eye['estimate']<eye['high_q025'][m]for m in('FRAME_PRODUCT_c32','K0')):label='ACCIDENTS_MOST'
 else:label='MIXED'
 return dict(label=label,control_state=state,eye=eye)
def render(z):return z['label']+'\n'+json.dumps(z['eye'],sort_keys=True)+'\n'
