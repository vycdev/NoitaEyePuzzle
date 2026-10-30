"""Owned input-only adapter for pinned555 P2; no evaluator import."""
import sys,types,importlib.util
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from core738 import ROOT,save,digest,clock,canon as _canon,split
def canon(seq):return tuple(_canon(seq))
REPO=ROOT.parents[1]
_history=None
def load(path,name):
    assert path=='results/differential_crib_solver_20261029/model.py'
    spec=importlib.util.spec_from_file_location(name,ROOT/'model518.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def history():
    global _history
    if _history is None:
        old=load('results/differential_crib_solver_20261029/model.py','old738_discovery')
        def make_case(n,scale,tag):
            p=old.params(n,a=3);p['f']=max(p['a'],p['f']);p['lengths']=[x*scale for x in p['lengths']]
            packet,answer=old.plant(p,tag)
            return p,packet['ciphertext'],answer
        _history=types.SimpleNamespace(old=old,split=split,make_case=make_case)
    return _history
def install():
    for name in ('common','common517','common476','common463'):sys.modules[name]=sys.modules[__name__]
    if 'solver270' not in sys.modules:
        from core738 import physical,legal
        shim=types.ModuleType('solver270');shim.physical=physical;shim.legal=legal;sys.modules['solver270']=shim
