"""Owned serial utilities for the Noita-native puzzle menu experiment."""
import os
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
R = ROOT / 'results/marathon70_990_20261104'
G = R / 'generated'
for name in ['tmp', 'cache', 'inputs', 'outputs', 'answers', 'assets', 'menus', 'books']:
    (G / name).mkdir(parents=True, exist_ok=True)
for name in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS']:
    os.environ[name] = '1'
for name in ['TMPDIR', 'TMP', 'TEMP']:
    os.environ[name] = str(G / 'tmp')
os.environ['XDG_CACHE_HOME'] = str(G / 'cache')
sys.dont_write_bytecode = True
import collections, datetime, hashlib, json, math, random, re, resource, subprocess, time
START = datetime.datetime.fromisoformat('2026-11-03T23:44:08+00:00')
L = [98,102,117,101,136,123,118,119,113]
OPEN = [24,24,24,5,9,5,20,20,20]
OFF = [sum(L[:i]) for i in range(9)]
TREE = [(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5) for i in range(9) for j in range(i+1,9)]
GROUPS = [([0,1,2],[28,31,34]),([0,1,2],[64,67,70]),([3,4,5,6,7],[28,31,34,37,40]),([3,8],[65,73]),([5,8],[78,39])]
PAIRS = [(b,s,bs[j],ss[j],34) for bs,ss in GROUPS for i,(b,s) in enumerate(zip(bs,ss)) for j in range(i+1,len(bs))]
RULES = ['T1','H2','H3','B3','L1','B2']
def abc(A): return 'abcdefghijklmnopqrstuvwxyz' + ('äöå' if A==30 else '') + ' '
def sha(p):
    with Path(p).open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def canon(x): return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)
def digest(x): return hashlib.sha256(canon(x).encode()).hexdigest()
def read(p): return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False)+'\n')
def append(p,x):
    with Path(p).open('a') as f: f.write(canon(x)+'\n')
def elapsed(): return (datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
def clock(stage,**kw):
    row=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=elapsed(),**kw)
    append(R/'CLOCK990.jsonl',row);print(canon(row),flush=True)
    assert elapsed()<14400,'Four-hour awake limit'
    return row
def pattern(x):
    d={};return [d.setdefault(v,len(d)) for v in x]
def framing(ct):
    assert list(map(len,ct))==L
    assert all(0<=v<83 for b in ct for v in b)
    assert all(a!=b for row in ct for a,b in zip(row,row[1:]))
    for b,c,n in TREE: assert ct[b][:n]==ct[c][:n] and ct[b][n]!=ct[c][n]
def domains(A,R): return [list(range(n)) for n in ([A]*6 if R in ['T1','B2'] else [12]*6 if R=='H2' else [3]*3+[4]*3 if R=='H3' else [13]*6 if R=='B3' else [16]*6)]
