"""Owned step756 harness. Run only through the pinned isolated boot754."""
import sys,os,pathlib,json,datetime,time,hashlib,collections,itertools,statistics,math,subprocess,copy,random
sys.dont_write_bytecode=True
P=pathlib.Path(__file__).resolve().parent; ROOT=P.parents[1];G=P/'generated';O=ROOT/'results/eye_return_ties_20261030';Q=ROOT/'results/map_corner_confirm_20261031'
sys.path[:0]=[str(P),str(O),str(Q)]
import core752 as C
from core752 import L,OPEN,OFF,NAMES,FLOORS,fork,UF,graph,edges,shape,cp,exact,paired,delta,balanced,objsha,sha,load,stream,qs
import source750 as S, analysis750 as A
import numpy as np
from scipy.stats import fisher_exact,mannwhitneyu,spearmanr,binomtest
START=datetime.datetime.fromisoformat('2026-10-31T02:55:34+00:00');DEADLINE=START.timestamp()+14400;RESEARCH_END=DEADLINE-1500
PY='/Users/vycdev/eyeloop/venv/bin/python';BASES=['K0','R_6_3','FRAME_PRODUCT_c32'];BINS=C.BINS
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='756000000')
def save(n,x,base=P):
 p=base/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage,delivery=False):
 now=datetime.datetime.now(datetime.timezone.utc);r=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=(now-START).total_seconds(),remaining_seconds=DEADLINE-now.timestamp())
 with (P/'CLOCK.jsonl').open('a')as f:f.write(json.dumps(r)+'\n')
 print(json.dumps(r),flush=True);assert now.timestamp()<(DEADLINE if delivery else RESEARCH_END);return r
def checkpoint(stage,t0,**data):
 save(stage.upper()+'_CHECKPOINT.json',dict(seconds=time.monotonic()-t0,**data));clock(stage+'_checkpoint')
def node_groups(c):
 u=UF(9)
 for i,j in itertools.combinations(range(9),2):
  if c<fork(i,j):u.join(i,j)
 return [g for g in u.groups()if any(c<L[i] for i in g)]
def event_metrics(seq=None,sites=None,exclude=False):
 """Count unordered opening-tree nodes at each absolute clock, once each."""
 counts=[0]*5;den=[0]*5;first8=all32=0;clusters=returns=0;rest8=rest32=0
 ss=set(map(tuple,sites))if sites is not None else None
 for c in range(max(L)):
  gg=[[i for i in g if c<L[i]]for g in node_groups(c)];gg=[g for g in gg if g]
  u=UF(len(gg));hits=[]
  for a,b in itertools.combinations(range(len(gg)),2):
   pairs=[(min(i,j),max(i,j))for i in gg[a]for j in gg[b]];i,j=pairs[0];f=fork(i,j);lag=c-f
   if lag<=0 or lag>64:continue
   if exclude and all((p in ((0,1),(6,8)) if exclude==True else (set(p).issubset({0,1,2}) or set(p).issubset({6,7,8})))for p in pairs):continue
   k=next(k for k,(lo,hi)in enumerate(BINS)if lo<=lag<=hi);den[k]+=1
   hit=any((i,j,c)in ss for i,j in pairs)if ss is not None else seq[i][c]==seq[j][c]
   if hit:
    counts[k]+=1;u.join(a,b);hits.append((a,b,k));returns+=1
    if lag<=32:
     all32+=1;first8+=lag<=8
     if not all(p in ((0,1),(6,8))for p in pairs):rest32+=1;rest8+=lag<=8
  big={x for g in u.groups()if len(g)>=3 for x in g}
  clusters+=sum(a in big and b in big for a,b,k in hits)
 return dict(bins=counts,positions=den,rates83=[83*x/n if n else None for x,n in zip(counts,den)],E8=first8/all32 if all32 else None,rest_E8=rest8/rest32 if rest32 else None,cluster_share=clusters/returns if returns else 0,cluster_returns=clusters,returns=returns)
def gates(r):return C.gates(r)
def run_node(worker,src,dst,cap=600):
 with dst.with_suffix('.log').open('w')as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(worker),str(src),str(dst),str(min(time.time()+cap,RESEARCH_END))],stdout=log,stderr=log,check=True,timeout=cap)
