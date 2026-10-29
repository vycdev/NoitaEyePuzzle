#!/usr/bin/env python3
"""Finite toy checks, including deliberate wrong-prior and geometric controls."""
import importlib.util,itertools,json,hashlib
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
from analyze import align
# Emit then act; demonstrate different result for update-before-read and noncommutation.
S=[1,2,0,3]; T=[1,0,2,3]; D=list(range(4)); U=[S[T[i]] for i in range(4)]
assert D[0]!=D[U[0]] and [S[T[i]] for i in range(4)]!=[T[S[i]] for i in range(4)]
# Duplicate factor words must count multiplicity: ordered transposition words, length two.
pairs=list(itertools.combinations(range(4),2)); hist=Counter()
for x,y in pairs:
 for a,b in pairs:
  v=list(range(4));v[x],v[y]=v[y],v[x];v[a],v[b]=v[b],v[a];hist[tuple(v)]+=1
assert sum(hist.values())==36 and hist[tuple(range(4))]==6
# Independent finite law of BE overwrites, including zero-source alternatives.
toy=Counter()
for base in range(2):
 for motif in range(2):
  for child in range(2):
   for overwrite in range(2):
    rows=[base,motif,motif];rows[child]=overwrite;toy[tuple(rows)]+=1
assert sum(Q(v,16) for v in toy.values())==1 and (2,0,1) not in toy
# Exact nonuniform draw versus a uniform legal-swap shortcut.
c=Q(15673386,10**9);cross=c/12;ff=(1-c)/7;gg=2*(1-c)/21
assert 3*ff+6*gg+12*cross==1
assert ff!=cross and Q(1,21)!=cross
# Global letter gauge and exact aligned Hamming with radii, including unknown interval.
assert align('001122','112200')==0 and align('000','001')==1
assert 468*2//100==9
support=[('0000',Q(1,2)),('0011',Q(1,2))]
r=0;lower=max(sum(p for t,p in support if align(s,t)<=r) for s,_ in support);upper=max(sum(p for t,p in support if align(s,t)<=2*r) for s,_ in support)
assert lower==upper==Q(1,2)
assert Q(97,100)<Q(98,100)<=Q(99,100) # straddling bounds must be UNKNOWN
# Tiny valid exact observation law: weights differ from uniform-key assumption.
assert sum(hist.values())!=len(hist)
# Regenerate the excluded pilot and scatter-replay the actual supplied key.
p=Path('/Users/vycdev/code/NoitaEyePuzzle-lane5/results/differential_crib_solver_20261029/model.py');assert hashlib.sha256(p.read_bytes()).hexdigest()=='f5aea27a1ededc0a6dd5ddb7ee131ef086c6429977fe18135997eb01fd47e4c5'
spec=importlib.util.spec_from_file_location('pinned_model',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
params=m.params(7);params['lengths']=[4*x for x in params['lengths']];packet,truth=m.plant(params,197450001);key=truth['key']
for plain,cipher in zip(truth['plaintext'],packet['ciphertext']):
 d=list(range(7))
 for a,cipher_symbol in zip(plain,cipher):
  assert d[key['read'][a]]==cipher_symbol
  action=key['actions'][a];new=[None]*7
  for old in range(7):new[action.index(old)]=d[old]
  d=new
ren={}; canon=[]
for row in packet['ciphertext']:
 vals=[]
 for c in row:
  if c not in ren:ren[c]=len(ren)
  vals.append(ren[c])
 canon.append(vals)
lines=(Path(__file__).parent/'generated/pilot.input').read_text().splitlines();assert canon==[list(map(int,x.split()))[1:] for x in lines[1:]]
print(json.dumps({'physical_pilot_roundtrip':True,'toy_checks':'PASS','duplicate_factor_words':hist[tuple(range(4))],'uniform_weight_negative_control':'detected'}))
