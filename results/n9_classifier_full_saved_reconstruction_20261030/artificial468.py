#!/usr/bin/env python3
"""Serialized artificial controls; all inputs invented for step 468."""
import hashlib, itertools, json, math, pathlib, tempfile
from fractions import Fraction as F
import rebuild468 as r
P=pathlib.Path(__file__).resolve().parent/'generated'/'artificial468'
P.mkdir(parents=True,exist_ok=True)
def packet(draws, rows):
 return {'stats':{'draws':draws},'classes':[{'plaintext':list(t),'source':str(s),'class_mass':str(m)} for t,s,m in rows]}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify(p,h):return digest(p)==h
A=(0,1,2)*12; B=(0,1,2)*9+(0,2,1)*3; C=(0,1,2)*8+(2,1,0)*4
raw=[packet(2,[(A,F(1),F(1,3)),(B,F(1),F(1,6))]),packet(1,[(A,F(1),F(1,6)),(B,F(1),F(1,3))])]
p=P/'468000000.json';p.write_text(json.dumps(raw,sort_keys=True));h=digest(p)
seeds=[r.readseed(x) for x in json.loads(p.read_text())]; s=r.summary(seeds); assert s['total_defined'] and s['stopping']
# Every naming maps to the same anonymous class, but same ball does not imply same centre.
for perm in r.PERMS: assert r.canonical(tuple(perm[x] for x in A))==r.canonical(A)
q=r.pool([(1,{A:(F(1),F(1)),B:(F(1),F(1))})],radius=9)
assert q['centre']==0 and q['ball'][0].tolist()==q['ball'][1].tolist() and r.centrehash(A)!=r.centrehash(B)
for n in (2,3,4,8):
 v=list(r.vectors(n));assert sum(m for _,m in v)==n**n
# Compare count-vector expansion to independent ordered resampling for rational means.
values=[F(1,7),F(2,7),F(4,7),F(6,7)]
compressed=[]
for counts,m in r.vectors(4):compressed += [sum((counts[i]*values[i] for i in range(4)),F(0))/4]*m
ordered=[sum((values[i] for i in seq),F(0))/4 for seq in itertools.product(range(4),repeat=4)]
assert sorted(compressed)==sorted(ordered)
assert r.summary([(1,{})]*4)['stopping'][-1]['n']==4
for x in (None,0): assert r.classify(True,False,8,7,x,1,0,False,False)=='UNRESOLVED'
assert r.classify(True,False,8,7,F(1,100),1,0,False,False)=='STABLE-INFORMATION'
assert r.classify(True,False,8,7,F(-1,100),1,0,False,False)=='UNRESOLVED'
for name,mutation in [('fraction',lambda x:x[0]['classes'][0].update(class_mass='2/3')),('report',lambda x:x.append({'reported':'altered'})),('certificate',lambda x:x.append({'certificate':'altered'}))]:
 z=json.loads(p.read_text());mutation(z);f=P/(name+'.json');f.write_text(json.dumps(z,sort_keys=True));assert not verify(f,h)
assert verify(p,h)
result={'serialized_roundtrip':True,'six_permutations':True,'same_ball_distinct_centres':True,'count_vectors_2_3_4_8':True,'ordered_four_exact_rational':True,'empty_max_stopping':True,'classifier_gap_changes_label':True,'hash_faults':['fraction','report','certificate'],'limits':'No independent physical witness test; no full comparison/prose/empty-storage rebuild, cap-status or missing-seed injection.'}
(P/'controls.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n'); print(json.dumps(result))
