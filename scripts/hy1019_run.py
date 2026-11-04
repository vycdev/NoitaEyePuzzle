import sys;sys.dont_write_bytecode=True
"""Serialized call boundary; search never receives evaluator plaintext/naming."""
from hy1019_common import *
from hy1019_actions import decode
PHYSICAL=load_module(ROOT/'scripts/fn1004_physical.py','physical')
def verify(w,p):
 text=decode(tuple(w['keyword']),w['q'],p['ct'],p['a'],p['n'])
 if text is None or any(t[:len(c)]!=c for t,c in zip(text,p['cr'])):return None
 if p['n']==83:assert PHYSICAL.encrypt('M61_A4',w['keyword'],w['q'],text,p['a'])==p['ct']
 return text

def seal(name,summaries):
 write(R/name,dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),outputs=[dict(name=s['name'],sha256=s['output_sha256'])for s in summaries],before_evaluator_comparison=True))

def default(ct,cr,A,N=83,word=None,cap=30,limit=1000000,en=0):
 return dict(ct=ct,cr=cr,a=A,n=N,domains=[[v]for v in word]if word is not None else[list(range(A)),list(range(A)),[0],[0]],q=[-1]*N,cap=cap,limit=limit,en=en,variant=0,seed=1013010000,profile=0)
