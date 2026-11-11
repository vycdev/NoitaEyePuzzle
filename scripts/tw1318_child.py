"""One inclusive 1200-second synthetic practice-puzzle call."""
from tw1318_common import *
import numpy as np,types,signal,ctypes
from scipy.optimize import linear_sum_assignment
CAP=1200
ss=dict(globals())
extract(ROOT/'scripts/tw1318_soft.py',{'sinkhorn','evidence','initialise','hard','anchors','bootstrap','joint_step','joint_relax','prepare'},ss)
extract(ROOT/'scripts/tq1283_child.py',{'native_input','parse'},globals())
def parse_extended(path):
 tokens=iter(Path(path).read_text().split());assert next(tokens)=='TR1313';assert next(tokens)=='1'
 n,a,m=[int(next(tokens)) for _ in range(3)]
 seconds,when=[float(next(tokens)) for _ in range(2)];iterations,accepted,restarts=[int(next(tokens)) for _ in range(3)]
 objective,lm=[float(next(tokens)) for _ in range(2)];valid,known=[int(next(tokens)) for _ in range(2)]
 key=dict(readers=[int(next(tokens)) for _ in range(a)],q=[int(next(tokens)) for _ in range(n)],T=[[int(next(tokens)) for _ in range(n)] for _ in range(a)])
 pt=[[int(next(tokens)) for _ in range(int(next(tokens)))] for _ in range(m)];assert next(tokens,None) is None
 return dict(key=key,plaintext=pt,native_seconds=seconds,selected_at_native_seconds=when,proposals=iterations,accepted=accepted,restarts=restarts,objective=objective,lm=lm,reader_hits=valid,crib_hits=known)
def solve(ip,op,cap=CAP):
 start=float(os.environ.get('TR1313_STARTED_MONO',time.monotonic()));p=read(ip);op=Path(op);child=None
 try:os.nice(10);nice_available=True
 except PermissionError:nice_available=False
 qos=getattr(ctypes.CDLL(None),'pthread_set_qos_class_self_np',None);qos_result=qos(9,0) if qos is not None else None
 def remaining():return cap-(time.monotonic()-start)
 def interrupted(*_):raise TimeoutError('OUTER_INCLUSIVE_CAP')
 signal.signal(signal.SIGTERM,interrupted)
 stem=op.with_suffix('');nativein=Path(str(stem)+'.native_input');nativeout=Path(str(stem)+'.native_output');warm=Path(str(stem)+'.warm')
 native_input(p,nativein);mode=p.get('solver_mode','baseline');binary=G/'search_block'
 # Functions share this namespace: the packet's CURRENT layout drives every
 # smoother bank and the exact legal rounder. No true layout enters unknown calls.
 ss['model_banks']=lambda n,a:p['readers'][:]
 try:
  if any(x is not None for row in p['crib'] for x in row):
   soft=ss['prepare'](p,stem,min(120.,remaining()-30))
   clock('solver_round_child_'+op.stem,launch=True)
   native([str(binary),'--round',str(soft),str(warm)],max(1,remaining()-20))
   vals=list(map(int,warm.read_text().split()));n=p['n'];a=p['a']
   assert legal(dict(q=vals[:n],T=[vals[n+j*n:n+(j+1)*n] for j in range(a)],readers=p['readers']),n,a)
  clock('solver_search_child_'+op.stem,launch=True)
  args=[str(binary),str(nativein),str(G/f'lm_{p["language"]}.bin'),str(nativeout),str(max(.01,remaining()-3)),str(p.get('solver_seed',1283)),str(warm)]
  args.append('1' if mode in ('unknown','ceiling') else '0')
  if mode=='ceiling':
   namefile=Path(str(stem)+'.names');namefile.write_text(' '.join(map(str,p['names'])));args.append(str(namefile))
  native(args,max(1,remaining()-1))
  out=(parse if mode=='baseline' else parse_extended)(nativeout);out['key'].setdefault('readers',p['readers']);out['legal_key']=legal(out['key'],p['n'],p['a']);assert out['legal_key']
  if mode=='ceiling':assert out['key']['q']==p['names']
  if mode not in ('unknown','ceiling'):assert out['key']['readers']==p['readers']
  out['certificate']=certificate(p,out['key'],out['plaintext'])
  out.update(status='CERTIFIED' if out['certificate'] else 'CAPPED',reason=None if out['certificate'] else 'BUDGET_NO_COMPLETE_CIPHERTEXT_DECODE',seconds=time.monotonic()-start,own_background_qos_result=qos_result,own_nice_available=nice_available)
  assert out['seconds']<=cap;write(op,out)
 finally:
  if child is not None and child.poll() is None:child.kill();child.wait()
if __name__=='__main__':solve(sys.argv[1],sys.argv[2],float(sys.argv[3]) if len(sys.argv)>3 else CAP)
