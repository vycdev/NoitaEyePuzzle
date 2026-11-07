"""Frozen A27 v3 and fixed reflection orientation, never an Eye fit."""
from zs1167_solver import *
import numpy as np
_MODEL=None
V3_SHA='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
defs(ROOT/'scripts/fs1076_readability.py',{'model'},globals());defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())
def prepare():
 old=read(ROOT/'results/commute_1164_20261107/READABILITY1164.json');assert old['rule_sha256']==V3_SHA
 for b in (11,84):
  p=ROOT/f'generated/cm1164/books/TRAIN{b}.txt';assert pin(p)['sha256']==next(v['normalized']['sha256'] for v in old['training'] if v['book']==b);(G/f'books/TRAIN{b}.txt').write_bytes(p.read_bytes())
 model();assert pin(G/'lm27.npy')['sha256']==old['table']['sha256']
 text=(G/'books/TRAIN11.txt').read_text();off=list(itertools.accumulate([0]+L));pt=[[ABC.index(c) for c in text[1000+off[b]:1000+off[b]+n]] for b,n in enumerate(L)];a=features(pt);b=independent_features(pt);assert all(abs(a[k]-b[k])<1e-7 for k in a)
 write(R/'ORIENTATION_SELECTOR1167.json',dict(status='FROZEN_BEFORE_ANY_PLANT_GRADE',rule_sha256=V3_SHA,table=pin(G/'lm27.npy'),training=[pin(G/f'books/TRAIN{b}.txt') for b in (11,84)],M1_reflection='a->26-a, sigma_prime[x]=sigma[78-x], d_prime[a]=-d[26-a]; both legal and exact reencryption checked',synthetic_selector='Compare frozen A27 v3 4gram score on both legal orientations; choose larger score, tie original. An orientation violating supplied naming or crib is ineligible. No search-language objective or threshold tuning.',Eye='Both orientation scores report-only; no language selection/fitting. Only complete exact reencrypting texts scored.',M2='No source-permutation optimization; first chronological witness remains the named output. Arbitrary source-name equivalence is disclosed and receives no98percentcredit.',control=a,independent=b))
def score(pt):
 a=features(pt);b=independent_features(pt);assert all(abs(a[k]-b[k])<1e-7 for k in a);return a

def reflected(o):
 k=o['key'];n=k['n'];A=k['A'];B=k['bank'];assert B==bank(n,A)
 nk=dict(k,reset=[k['reset'][(3*(A-1)-x)%n] for x in range(n)],shifts=[-k['shifts'][A-1-a]%n for a in range(A)])
 return o|dict(key=nk,plaintext=[[A-1-a for a in row] for row in o['plaintext']])
def orient(o,spec,eye=False):
 if o['status']!='SAT':return o
 opts=[o];scores=[score(o['plaintext'])];allowed=[True]
 if spec.get('model','M1')=='M1':
  other=reflected(o);verify(other['key'],other['plaintext'],spec['ciphertext']);opts.append(other);scores.append(score(other['plaintext']));ok=spec.get('supplied_naming') is None or spec['supplied_naming']==other['key']['reset']
  if spec.get('crib'):ok &= all(a is None or a==other['plaintext'][b][t] for b,row in enumerate(spec['crib']) for t,a in enumerate(row[:len(other['plaintext'][b])]))
  allowed.append(ok)
 chosen=0 if eye else max((i for i in range(len(opts)) if allowed[i]),key=lambda i:(scores[i]['score'],-i))
 return opts[chosen]|dict(orientation_scores=scores,orientation_eligible=allowed,selected_orientation=chosen,Eye_report_only=eye,A27_v3=scores[chosen])
if __name__=='__main__':prepare()
