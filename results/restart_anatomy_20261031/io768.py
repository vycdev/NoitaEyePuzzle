print('768_IO_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import os,sys,pathlib,json,hashlib,time,datetime,collections,itertools,statistics,math,ctypes as C
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated';OLD=ROOT/'results/map_corner_redteam_20261031'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='768000000',UV_THREADPOOL_SIZE='1')
sys.path.insert(0,str(D));sys.path.insert(1,str(OLD))
START=datetime.datetime(2026,10,31,9,32,43,tzinfo=datetime.timezone.utc)
L=[98,102,117,101,136,123,118,119,113];OFF=[0,98,200,317,418,554,677,795,914]
MACHINES=['K0','R_6_3'];HYP=['H0','S1','S2','S3','S4','ISLAND','I1','NS1','NS2','FM1','FM2']
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(pathlib.Path(p).read_text())
def save(n,x):
 p=D/n;p.parent.mkdir(exist_ok=True,parents=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def rows(p):
 with pathlib.Path(p).open() as f:
  for line in f:yield json.loads(line)
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);v=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),own_cpu_seconds=time.process_time(),**kw)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(canon(v)+'\n')
 print(canon(v),flush=True);assert v['awake_seconds']<10800;return v
def state():
 assert sha(D/'CONTROL_LEDGER.json')==(D/'CONTROL_LEDGER.sha256').read_text().strip()
 return read(D/'CONTROL_LEDGER.json')
def seal_state(x):
 save('CONTROL_LEDGER.json',x);(D/'CONTROL_LEDGER.sha256').write_text(sha(D/'CONTROL_LEDGER.json')+'\n')
class Hit(C.Structure):_fields_=[(x,C.c_int) for x in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]
def ints(x):return (C.c_int*len(x))(*x)
LIB=None;CODEC=None
def native():
 global LIB,CODEC
 if LIB is None:
  LIB=C.CDLL(str(OLD/'generated/core751.dylib'));LIB.discover.argtypes=[C.c_void_p,C.POINTER(Hit),C.c_int]
  CODEC=C.CDLL(str(OLD/'generated/core759.dylib'));CODEC.codec759.argtypes=[C.c_void_p,C.c_int]+[C.c_void_p]*4+[C.c_int]*4+[C.c_void_p]
 return LIB
def detect(S):
 native();assert list(map(len,S))==L;hs=(Hit*4096)();n=LIB.discover(ints(sum(S,[])),hs,4096);assert n>=0
 return [dict(i=h.i,j=h.j,start=h.s,end=h.t,other_start=h.u,other_end=h.v,offset=h.d,length=h.n,distinct=h.n-h.rich,arrows=[[a,h.f[a]] for a in range(83) if h.f[a]>=0]) for h in hs[:n]]
def codec(k,seq,physical=False):
 native();out=ints([0]*len(seq));kind=1 if k['kind']=='RAIL' else 2 if k['kind']=='IRREG' else 0
 rc=CODEC.codec759(ints(seq),len(seq),ints(k['deck']),ints(k['read']),ints(sum(k['actions'],[])),ints(k['S']),len(k['read']),k['d'],kind,int(physical),out);assert rc==0,rc;return list(out)
def inspect():
 clock('stage0_inspect');save('START.json',dict(start_utc=START.isoformat(),cap_seconds=10800,reserve_seconds=1500,namespace=768000000))
 maps=read(ROOT/'results/passage_map_group_structure_20261029/MAPS.json')
 print('MAPS',canon([{k:v for k,v in h.items() if k!='arrows'} for h in maps]),flush=True)
 for p in [OLD/'generated/main/keys.jsonl',OLD/'generated/main/packets.jsonl',ROOT/'results/first_bin_fence_20261031/LOW_AUDIT.json',pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/flat_arm_redteam_20261030/generated/main/packets.jsonl')]:
  if p.exists():
   q=next(rows(p)) if p.suffix=='.jsonl' else read(p);print(str(p),list(q),flush=True)
 print('BOOKS',[(x['book'],x['language'],x['alphabet'],len(x['text'])) for x in read('/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030/generated/books.json')],flush=True)
if __name__=='__main__':inspect()
