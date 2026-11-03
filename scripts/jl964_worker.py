"""One single-thread cube; never reads evaluator answers or Eye inputs."""
import os,sys,json,time,subprocess,signal
from pathlib import Path
for name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:os.environ[name]='1'
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
def offline():
 import socket,urllib.request
 def deny(*a,**k):raise RuntimeError('JL964_NO_NETWORK')
 socket.create_connection=deny;socket.getaddrinfo=deny;urllib.request.urlopen=deny
 old=socket.socket
 class Socket(old):
  def connect(self,a):
   if self.family in [socket.AF_INET,socket.AF_INET6]:deny()
   return super().connect(a)
 socket.socket=Socket

def native(p,cap,work):
 from jl964_common import maps,read,write
 from jl964_smt import verify
 from jl964_cube import contains,witness_values
 fixed=p['fixed'];r=fixed['read']
 if r[0]!=p['cube']['origin']:return dict(status='UNSAT',key=None,plaintext=[],proof='supplied read0 disagrees with cube origin')
 deck=fixed.get('D',[fixed.get('D_partial',{}).get(str(q),-1)for q in range(83)])
 # A partial deck is exact for the native propagator; supplied action maps
 # and bank fully determine all remaining state transitions.
 eq=[]
 for i,j,f in p['tree']:eq.extend((i,t,j,t)for t in range(f))
 for h in p['passages']:eq.extend((h['i'],h['start']+t,h['j'],h['other_start']+t)for t in range(h['length']))
 X=sorted(r)[:14];Y=sorted(set(range(83))-set(r))[:13]
 T=sum([fixed['actions_partial'].get(str(a),[-1 if q in X+Y else q for q in range(83)])for a in range(27)],[])
 ip=work.with_suffix('.txt');op=work.with_suffix('.native.json')
 lines=[f'83 27 9 {cap-.2} {p["solver_seed"]} 3 -1',' '.join(map(str,r)),' '.join(map(str,deck)),' '.join(map(str,T))]+[str(len(b))+' '+' '.join(map(str,b))for b in p['cipher']]+[f'1 {len(eq)} 0 0 0']+[' '.join(map(str,e))for e in eq]
 ip.write_text('\n'.join(lines)+'\n')
 proc=subprocess.Popen([str(ROOT/'results/joint_long_964_20261103/generated/native'),str(ip),str(op)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
 prior_term=signal.signal(signal.SIGTERM,timeout)
 try:
  _,err=proc.communicate(timeout=cap)
  assert proc.returncode==0,err
 except BaseException:
  proc.terminate();proc.communicate(timeout=5);raise
 finally:signal.signal(signal.SIGTERM,prior_term)
 z=read(op)
 if z['status']=='SAT':
  X=sorted(r)[:14];Y=sorted(set(range(83))-set(r))[:13];sw=[]
  for a in range(27):
   row=z['T'][a*83:(a+1)*83];pairs=[[q,v]for q,v in enumerate(row)if q<v];sw.append([v for v in pairs if v[0]in X]+[v for v in pairs if v[0]in Y])
  k=dict(N=83,A=27,D=z['D'],read=r,X=X,Y=Y,swaps=sw)
  if not contains(p['cube'],witness_values(k)):return dict(status='UNKNOWN',key=None,plaintext=[],reason='pilot native witness outside deeper cube; no exact refutation')
  # Fully supplied transitions/deck imply unique decoding. With partial deck,
  # a failed crib needs an SMT search rather than an UNSAT claim.
  if any(v>=0 and v!=z['plaintext'][b][t]for b,row in enumerate(p['crib'])for t,v in enumerate(row)):
   if -1 not in deck:return dict(status='UNSAT',key=None,plaintext=[],proof='fully supplied deterministic key decodes differently from mandatory crib')
   return dict(status='UNKNOWN',key=None,plaintext=[],reason='native candidate fails mandatory crib')
  verify(p,k,z['plaintext']);z['key']=k
 z['pilot_native_specialization']=True
 return z

class CubeTimeout(Exception):pass
def timeout(*a):raise CubeTimeout('own cube cap')
def compute(p,cap,output):
 assert not p.get('forecast'),'No extrapolation in964 cube worker'
 assert not p.get('truth_control')or p.get('pilot_witness'),'no truth oracle in formal arms'
 if p.get('pilot_ground'):
  from jl964_witness import evaluate
  return evaluate(p)
 if p.get('pilot_native'):return native(p,cap,Path(output))
 from jl964_smt import solve
 p['build_progress']=str(Path(output).with_suffix('.build.json'))
 return solve(p,max(.1,cap-.3),fixed=p.get('fixed'),expected=p['class_digest'])
def main():
 import argparse
 ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('output');ap.add_argument('--cap',type=float,required=True);a=ap.parse_args();offline();start=time.monotonic()
 from jl964_common import read,write
 p=read(a.input);signal.signal(signal.SIGALRM,timeout);signal.setitimer(signal.ITIMER_REAL,max(.1,a.cap-.2))
 try:
  try:z=compute(p,a.cap,a.output)
  except (CubeTimeout,subprocess.TimeoutExpired):z=dict(status='UNKNOWN',key=None,plaintext=[],own_worker_cap=True)
 finally:signal.setitimer(signal.ITIMER_REAL,0)
 z['worker_seconds']=time.monotonic()-start;z['cube']=p['cube'];write(a.output,z)
if __name__=='__main__':main()
