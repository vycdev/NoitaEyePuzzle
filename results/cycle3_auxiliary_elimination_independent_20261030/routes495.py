import os,sys,json,time,subprocess,hashlib,math,random
from pathlib import Path
from model495 import Encoding
from science473 import make,physical,actions
R=Path(__file__).resolve().parent; G=R/'generated'; PY=sys.executable
os.environ.update({k:'1' for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','PYTHONDONTWRITEBYTECODE']});os.environ['TMPDIR']=str(G)
def dump(p,x): p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def unpack(x):return (tuple(x['deck']),tuple(map(tuple,x['actions'])))
def pack(k):return {'deck':list(k[0]),'actions':[list(t) for t in k[1]]}
def generate(seed,n,a,folder):
 p,k=make(seed,n,a); dump(folder/'packet.json',p);dump(folder/'answer.json',pack(k));return {'seed':seed,'packet':sha(folder/'packet.json'),'answer':sha(folder/'answer.json')}
def writecnf(e,path):
 with path.open('w') as f:
  f.write(f'p cnf {e.top} {len(e.cnf)}\n')
  for c in e.cnf:f.write(' '.join(map(str,c))+' 0\n')
def audit(p,k):
 n=p['n']; deck,ts=k
 if sorted(deck)!=list(range(n)) or len(ts)!=len(p['reads']):return False
 for a,t in enumerate(ts):
  if tuple(t) not in actions(n,p['reads'][a],p['reads']):return False
 for word,cipher in zip(p['words'],p['cipher']):
  d=list(deck)
  for a,c in zip(word,cipher):
   if d[p['reads'][a]]!=c:return False
   d=[d[(ts[a][i]+1)%n] for i in range(n)]
 return True
def worker(packet,arm,out,control=None):
 from pysat.solvers import Solver
 start=time.monotonic();p=json.loads(Path(packet).read_text()); key=unpack(json.loads(Path(control).read_text())) if control else None
 t=time.monotonic();e=Encoding(p,arm=='variant',key);build=time.monotonic()-t
 t=time.monotonic();cp=Path(out).with_suffix('.cnf');writecnf(e,cp);write=time.monotonic()-t
 t=time.monotonic()
 with Solver(name='cadical195',bootstrap_with=e.cnf) as s:
  s.configure({'seed':495})
  load=time.monotonic()-t;t=time.monotonic();sat=s.solve();search=time.monotonic()-t;t=time.monotonic();k=e.key(s.get_model()) if sat else None;extract=time.monotonic()-t
 t=time.monotonic();valid=audit(p,k) if k else None;aud=time.monotonic()-t
 if k and not valid:raise ValueError('physical audit failed')
 dump(Path(out),dict(status='SAT' if sat else 'UNSAT_UNCERTIFIED',key=pack(k) if k else None,valid=valid,arm=arm,packet_sha=sha(Path(packet)),cnf_sha=sha(cp),variables=e.top,clauses=len(e.cnf),rows=e.rows,observations=e.observations,build=build,write=write,load=load,search=search,extract=extract,audit=aud,worker=time.monotonic()-start))
def run(packet,arm,out,control=None,cap=180):
 out.parent.mkdir(parents=True,exist_ok=True);args=[PY,__file__,'worker',str(packet),arm,str(out)]+([str(control)] if control else []); start=time.monotonic()
 try:
  p=subprocess.run(args,timeout=cap,capture_output=True,text=True,env=os.environ)
  if p.returncode: raise RuntimeError(p.stderr[-2000:])
  result=json.loads(out.read_text())
 except subprocess.TimeoutExpired:result={'status':'UNKNOWN','arm':arm,'packet_sha':sha(packet)}
 result['total']=time.monotonic()-start;result['cap']=cap;dump(out,result);return result
def compare(p,b,v):
 assert set(b)==set(v) and len(b)==len(set(b)) and len(v)==len(set(v))
 assert all(audit(p,k) for k in b)
def report(rows):
 out=[]
 for seed,b,v in rows:
  assert b['arm']=='baseline' and v['arm']=='variant' and b['packet_sha']==v['packet_sha']
  for x in (b,v):
   assert x['status'] in ('SAT','UNKNOWN','UNSAT_UNCERTIFIED') and 0<=x['total']<=x['cap']+2
   if x['status']=='SAT':assert x['valid'] and x['key']
  if b['status']==v['status']=='SAT':
   assert b['rows']==v['rows'] and b['observations']==v['observations']
   n=20
   assert b['variables']-v['variables']==(n-1)*b['rows']
   assert b['clauses']-v['clauses']==(3*n-3)*b['rows']-(n-1)*b['observations']
  out.append({'seed':seed,'baseline':b,'variant':v})
 return out
def rebuild(folder,out,seed,n,a,supplied=False):
 generate(seed,n,a,out);assert sha(folder/'packet.json')==sha(out/'packet.json') and sha(folder/'answer.json')==sha(out/'answer.json')
 p=json.loads((out/'packet.json').read_text());k=unpack(json.loads((out/'answer.json').read_text())) if supplied else None
 for arm in ('baseline','variant'):
  e=Encoding(p,arm=='variant',k);writecnf(e,out/(arm+'.cnf'));original=folder/(arm+'.json'); data=json.loads(original.read_text())
  if data['status']=='SAT':assert sha(out/(arm+'.cnf'))==data['cnf_sha'] and audit(p,unpack(data['key']))
if __name__=='__main__' and sys.argv[1]=='worker':worker(*sys.argv[2:])
