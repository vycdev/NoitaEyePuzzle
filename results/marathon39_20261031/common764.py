"""Marathon39 serial harness; only committed geometry and synthetic packets."""
import sys,os,pathlib,json,hashlib,time,datetime,collections,itertools,statistics,math,copy,ctypes as C
P=pathlib.Path(__file__).resolve().parent;ROOT=P.parents[1];G=P/'generated'
sys.path[:0]=[str(P),str(ROOT/'results/map_corner_redteam_20261031'),str(ROOT/'results/cross_body_surface_20261031')]
import run759 as R
import source759 as S
import stages759 as W
import importlib.util
spec=importlib.util.spec_from_file_location('surface760_frozen',ROOT/'results/cross_body_surface_20261031/FROZEN_common760_precohort.py');V=importlib.util.module_from_spec(spec);spec.loader.exec_module(V)
import numpy as np
from scipy.stats import beta,binom,spearmanr
L,OFF,OPEN=R.L,R.OFF,R.OPEN
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='764000000')
START=datetime.datetime.fromisoformat('2026-10-31T06:16:02+00:00');END=START.timestamp()+14400
MAP=ROOT/'results/map_corner_confirm_20261031/generated/main';PROSE=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/flat_arm_redteam_20261030/generated/main');SAVED759=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/map_corner_redteam_20261031/generated/main')
canon=R.canon;digest=R.digest;stream=R.rows;load=R.read
sha=lambda p:hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def save(n,x,base=P):
 p=base/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage,delivery=False):
 now=datetime.datetime.now(datetime.timezone.utc);z=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),remaining_seconds=END-now.timestamp())
 with (P/'CLOCK.jsonl').open('a')as f:f.write(canon(z)+'\n')
 print(canon(z),flush=True);assert now.timestamp()<END-(0 if delivery else 1500);return z

def checkpoint(stage,t,**kw):save(stage.upper()+'_CHECKPOINT.json',dict(seconds=time.monotonic()-t,**kw));clock(stage+'_checkpoint')
def native():
 I=C.POINTER(C.c_int);R.lib=C.CDLL(str(G/'core751.dylib'));R.lib.discover.argtypes=[I,C.POINTER(R.Hit),C.c_int];R.lib.algebra.argtypes=[I,C.POINTER(R.Hit),C.c_int,C.POINTER(C.c_int64)]
 S.NATIVE=C.CDLL(str(G/'core759.dylib'));S.NATIVE.sample759.argtypes=[C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_void_p,C.c_uint64,C.c_void_p]
def hits(Sq):
 a,hs,n=R.detect(Sq);return [dict(i=h.i,j=h.j,start=h.s,other_start=h.u,length=h.n)for h in hs[:n]]
def desc(x):return V.desc(x)
def mid(x,t):return (sum(v<t for v in x)+.5*sum(v==t for v in x))/len(x) if x else None
def interval(k,n):return [float(beta.ppf(.025,k,n-k+1))if k else 0.,float(beta.ppf(.975,k+1,n-k))if k<n else 1.]
def surfmetrics(z):
 n=876;u=(n*z['p2']-1)/(n-1);a=np.array(z['M']['C']).reshape(7,5);o=np.array(z['M']['Op']).reshape(7,5);e=o*u
 ratio=lambda ss:float(a[ss].sum()/e[ss].sum())if e[ss].sum() else None
 near=(slice(1,5),slice(None));early=(slice(1,5),slice(0,3));late=(slice(1,5),slice(3,5))
 return dict(u=u,Lc=ratio(late)-ratio(early),r_lag=[float(a[1:5,k].sum()/e[1:5,k].sum())for k in range(5)],r_d=[float(a[k].sum()/e[k].sum())for k in range(7)],d2_over_d1=float(a[1].sum()/a[0].sum())if a[0].sum()else None,near_early_C=int(a[1:5,:3].sum()),near_late_C=int(a[1:5,3:].sum()),C_lag=[int(a[1:5,k].sum())for k in range(5)],Eu_lag=[float(e[1:5,k].sum())for k in range(5)])
