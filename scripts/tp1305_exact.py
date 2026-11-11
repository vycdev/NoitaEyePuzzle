"""Unchanged1256 exact completion, with only partial-name unit clauses added."""
from tp1305_common import *
import types,functools,resource,heapq
import numpy as np
from threading import Timer
from pysat.solvers import Solver
from pysat.formula import IDPool
from pysat.card import CardEnc,EncType
def model_defs(path,names,ns):return defs(ROOT/path,names,ns)
fc=types.ModuleType('tc1245_common');fc.__dict__.update({k:v for k,v in globals().copy().items() if not k.startswith('__')});fc.defs=model_defs;sys.modules['tc1245_common']=fc
import tc1245_model as model
from tc1245_sat import MatrixWords as BaseMatrixWords,Cap
class MatrixWords(BaseMatrixWords):
 def setup(self):
  if not super().setup():return False
  for y,v in self.p.get('partial_names',{}).items():self.clause(self.q[int(y)][v])
  return True
RANK=8;BEAM=64;MASS=.01;MAX_ROWS=16;MIN_ROWS=8;MAX_ASSUMPTIONS=128
defs(ROOT/'scripts/rd1256_solver.py',{'exact'},globals())
def run(ip,op,cap):
 background();start=time.monotonic();os.environ['TC1245_CASE_STARTED_MONO']=str(start)
 p=dict(read(ip),cap=float(cap)-2,fold_words=True,engine='matrix',copies=[])
 # Complete naming is the existing tool's full fixed-q input. This branch
 # is unreachable for every predeclared Stage1 arm (<n pins).
 if len(p.get('partial_names',{}))==p['n']:p['fixed_q']=[p['partial_names'][str(y)] for y in range(p['n'])]
 out=exact(p,op,None,{})
 for k in out['keys']:
  model.verify(p,k);key=dict(q=inverse(k['q']),T=k['T']);assert certificate(p,key,k['plaintext']);assert all(key['q'][v]==int(y) for y,v in p['partial_names'].items())
 out.update(total_seconds=time.monotonic()-start,partial_pins=len(p['partial_names']));write(op,out)
if __name__=='__main__':run(sys.argv[1],sys.argv[2],float(sys.argv[3]))
