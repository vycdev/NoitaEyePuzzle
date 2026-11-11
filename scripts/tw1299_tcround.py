"""Owned-storage1256 comparison, with the explicitly inverted card-name map.

This is a component diagnostic, not a second fixed-solver validation cohort.
The pinned1256 numerical functions, beam and exact completion are unchanged.
"""
from tw1299_common import *
import types, functools, resource, heapq
import numpy as np
from threading import Timer
from pysat.solvers import Solver
from pysat.formula import IDPool
from pysat.card import CardEnc, EncType

def model_defs(path,names,ns):return defs(ROOT/path,names,ns)
fc=types.ModuleType('tc1245_common')
fc.__dict__.update({k:v for k,v in globals().copy().items() if not k.startswith('__')})
fc.defs=model_defs;sys.modules['tc1245_common']=fc
import tc1245_model as model
from tc1245_sat import MatrixWords, Cap
ss=dict(globals());defs(ROOT/'scripts/rx1254_soft.py',{'sinkhorn','evidence','initialise','em_step','relax'},ss)
relax=ss['relax']
RANK=8;BEAM=64;MASS=.01;MAX_ROWS=16;MIN_ROWS=8;MAX_ASSUMPTIONS=128
defs(ROOT/'scripts/rd1256_solver.py',{'local_legal','candidates','replay','round_tables','exact','solve'},globals())

def main(ip,op,cap):
    background();start=float(os.environ.get('TQ1283_STARTED_MONO',time.monotonic()))
    os.environ['TC1245_CASE_STARTED_MONO']=str(start)
    p=read(ip);p=dict(p,fixed_q=inverse(p['fixed_q']),cap=cap,fold_words=True,engine='matrix',copies=[])
    out=solve(p,op)
    for k in out['keys']:
        model.verify(p,k)
        assert certificate(dict(p,fixed_q=None),dict(q=inverse(k['q']),T=k['T']),k['plaintext'])
    assert time.monotonic()-start<cap
    print('TCROUND1256',out['status'],out['seconds'],flush=True)

if __name__=='__main__':main(sys.argv[1],sys.argv[2],float(sys.argv[3]))
