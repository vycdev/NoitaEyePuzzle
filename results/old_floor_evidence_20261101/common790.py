print('790_COMMON_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import os,sys,pathlib,json,hashlib,time,datetime,collections,itertools,statistics,math,ctypes as C
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
sys.path.insert(0,str(D))
START=datetime.datetime.fromisoformat('2026-11-01T02:10:22+00:00')
P782=ROOT/'results/fence_rail_parity_20261031';P787=ROOT/'results/arc_family_20261031'
B787=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/arc_family_20261031')
PRIMARY={'782':['R63_SB3L','IRREG_SB3L','K0_F2L','K0_F3L','K0_FSL'],'787':['Q4','Q4_WIDE','I_ARC','I_SB3L','R63_SB3L','K0_F1L','K0_FSL']}
NULL={'782':['IRREG_SB3L_NULL','K0_F2L_NULL','K0_F3L_NULL','K0_FSL_NULL'],'787':['Q4_NULL','Q4_WIDE_NULL','I_ARC_NULL']}
PATHS={'782':[P782/'generated/main'],'787':[B787/'generated/main/part0',B787/'generated/main/part1']}
L=[98,102,117,101,136,123,118,119,113];OFF=[0,98,200,317,418,554,677,795,914]
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb')as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def read(p):return json.loads(pathlib.Path(p).read_text())
def rows(p):
 with open(p)as f:
  for line in f:yield json.loads(line)
def save(n,x,base=D):
 p=base/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage,delivery=False,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);x=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=(now-START).total_seconds(),own_cpu_seconds=time.process_time(),**kw)
 with(D/'CLOCK.jsonl').open('a')as f:f.write(canon(x)+'\n')
 print(canon(x),flush=True);assert x['charged_awake_seconds']<10800-(0 if delivery else 1500);return x
def allowed(r,study):return r['id']in PRIMARY[study]+NULL[study]
def key(r,study):return (study,r['stage'],r['id'],r['trial'])
def metadata():
 z={}
 for s,p in [('782',P782),('787',P787)]:
  z[s]={}
  for name in (['COHORT_COUNTS.json','MAIN_ALLOCATION.json','MAIN_TABLES.json']if s=='782'else['MAIN_COUNTS_PART0.json','MAIN_COUNTS_PART1.json','MAIN_ALLOCATION.json','MAIN_COMPACT_TABLES.json']):
   q=read(p/name);z[s][name]={k:v for k,v in q.items()if k in ['actual','counts','input_counts','row_counts','n','irnull','knull','rep','accepted','dropped','seconds','timing','groups','row_counts','stage','expected'] and k!='groups'}
  print(s,z[s],flush=True)
 save('INDEX_METADATA.json',z)
if __name__=='__main__':metadata()
