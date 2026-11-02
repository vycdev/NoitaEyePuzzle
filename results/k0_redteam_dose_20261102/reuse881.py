"""Allowlisted, read-only reuse of public source constructors and B machinery.
Every imported module is relocated into task storage before any writes.
"""
from common881 import *
import types,importlib.util
LANE1=Path('/Users/vycdev/code/NoitaEyePuzzle')
def load(name,path):
 m=types.ModuleType(name);m.__file__=str(D/Path(path).name);sys.modules[name]=m;exec(compile(Path(path).read_bytes(),str(path),'exec'),m.__dict__);return m
import common881 as COMMON
for name in ['common878','common871']:sys.modules[name]=COMMON
for name,target in [('plan878.dylib',ROOT/'results/aligned_ancestry_20261102/generated/plan878.dylib'),('source878.dylib',ROOT/'results/aligned_ancestry_20261102/generated/source878.dylib'),('source871.dylib',ROOT/'results/aligned_ancestry_20261102/generated/source878.dylib'),('observe878.dylib',ROOT/'results/aligned_ancestry_20261102/generated/observe878.dylib')]:
 p=G/name
 if not p.exists():p.symlink_to(target)
COUNTER=load('counter878',ROOT/'results/aligned_ancestry_20261102/counter878.py')
SB=load('sb878',ROOT/'results/aligned_ancestry_20261102/sb878.py')
OLD=load('legacy_sites878',ROOT/'results/aligned_ancestry_20261102/legacy_sites878.py')
SITES=load('sites878',ROOT/'results/aligned_ancestry_20261102/sites878.py')
IARC=load('codec878',ROOT/'results/aligned_ancestry_20261102/codec878.py')
METRICS=load('metrics878',ROOT/'results/aligned_ancestry_20261102/metrics878.py')
RECOUNT=load('recount878',ROOT/'results/aligned_ancestry_20261102/recount878.py')
SB871=load('sb871',ROOT/'results/grammar_map_20261102/sb871.py')
ANCHOR=load('anchors_sb871',ROOT/'results/grammar_map_20261102/anchors_sb871.py')
# Existing759/F4 source functions with only the obsolete INPUT receipt request
# replaced by the supplied literal opening tree. No historical source rows loaded.
stub=types.ModuleType('run759');stub.__dict__.update(COMMON.__dict__);stub.LANE1=LANE1
oldread=read
stub.read=lambda p:dict(fork_pairs=TREE)if Path(p)==ROOT/'results/eye_map_source_20261030/INPUT.json'else oldread(p)
sys.modules['run759']=stub
SOURCE=load('source759',ROOT/'results/map_corner_redteam_20261031/source759.py')
stub=types.ModuleType('base762');stub.__dict__.update(COMMON.__dict__);stub.S=SOURCE;sys.modules['base762']=stub
FENCE=load('fence762',ROOT/'results/first_bin_fence_20261031/fence762.py')
PLAN_CACHE={}
def source_plan(kind):
 if kind in PLAN_CACHE:return PLAN_CACHE[kind]
 if kind in ['FSL','FENCED']:p=ANCHOR.plan('K0P')
 elif kind=='SB3L':p=ANCHOR.plan('I_ARC')
 elif kind=='F1L':
  SOURCE.BASE=[tuple(x)for x in oldread(ROOT/'results/eye_return_ties_20261030/SITES.json')['all_sites']if x[2]-FORK[tuple(x[:2])]<=32]
  FENCE.BASE_EARLY=FENCE.equalities(SOURCE.closure(SOURCE.BASE));FENCE.PLANS={};p=FENCE.plan(1,'F4');p['edges']=SOURCE.MAP+[(OFF[i]+t,OFF[j]+t)for i,j,f in TREE for t in range(f)]
 else:raise ValueError(kind)
 PLAN_CACHE[kind]=p;return p

def source(kind,trial,index,plan=None):
 if plan is None:plan=source_plan(kind)
 SB871.PLAN=plan;attempt=0
 while True:
  source_trial=trial+attempt*1000000
  if kind in ['FSL','F1L','SB3L','FENCED']:
   tags=[759000000,'source',source_trial,0]if kind=='SB3L'else[871,'source',source_trial]if kind=='FENCED'else[762000000,'source',source_trial,1 if kind=='F1L'else 0,'F4']
   native_seed=int.from_bytes(hashlib.sha256(canon(tags).encode()).digest()[:8],'little');SB871.seed=lambda *unused:native_seed
  else:SB871.seed=seed
  s=SB871.generate(source_trial,index);attempt+=1
  if not s['reject_no24']:break
 s.update(kind=kind,source_hash=digest(s['pt']),plan_hash=digest(plan),attempts=attempt)
 return s
