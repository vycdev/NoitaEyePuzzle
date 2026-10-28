"""Deterministic audit correcting scheduling of squared-word witnesses; no new word menu."""
import sys
sys.dont_write_bytecode=True
from affine_certificates_run_20261029 import *
import csv
clock('stage1 affine squared-word ordering audit before stage1 cap')
rng=random.Random(SEED+600000)
H=read(ROOT/'results/passage_map_group_structure_20261029/MAPS.json')
for j in range(32):
 P,_=plant(H,rng,'dihedral');assert not scan(P,2)['certificates']
old=read(OUT/'A_DIHEDRAL.json');oldraw=read(GEN/'A_dihedral_ALL_CERTIFICATES.json');put(GEN/'A_dihedral_v1_ALL_CERTIFICATES.json',oldraw)
r=scan(H,2);put(GEN/'A_dihedral_ALL_CERTIFICATES.json',r);ae={8,17,14,2,11};cluster={1,2,3,4}
def best(S):
 mask=sum(1<<i for i in S);cs=[c for c in r['certificates'] if c['mask']&mask==c['mask']];return min(cs,key=lambda c:(len(c['word']),c['word'])) if cs else None
selected={k:best(s) for k,s in [('all18',set(range(18))),('A-E',ae),('W1-E2',cluster)]};mm=maxima(r['certificates']);mm.pop('masks');mm['extras']=len(set(mm['selected'])-ae)
assert mm==old['maximum_certificate_free'];assert all((v and len(v['word']))==(old['certificates'][k] and len(old['certificates'][k]['word'])) for k,v in selected.items())
minimal=[c for c in r['certificates'] if not any(d['mask']!=c['mask'] and d['mask']&c['mask']==d['mask'] for d in r['certificates'])]
put(OUT/'A_DIHEDRAL.json',dict(mode='dihedral',max_word_length=6,certificates=selected,minimal_hyperedges=minimal,maximum_certificate_free=mm,scan={k:v for k,v in r.items() if k!='certificates'},necessary_only=True))
table=[['map']+list(range(18))]+[[i]+[len(c['word']) if (c:=best({i,j})) else '' for j in range(18)] for i in range(18)]
with (OUT/'A_DIHEDRAL_PAIRS.csv').open('w') as f:csv.writer(f).writerows(table)
with (OUT/'A_DIHEDRAL_TRIPLES.csv').open('w') as f:
 writer=csv.writer(f);writer.writerow(['i','j','k','certificate_length','word'])
 for s in itertools.combinations(range(18),3):
  c=best(s);writer.writerow([*s,len(c['word']) if c else '',','.join(map(str,c['word'])) if c else ''])
summary=read(OUT/'A_SUMMARY.json');summary['summary']['dihedral']['shortest']=selected;put(OUT/'A_SUMMARY.json',summary)
put(OUT/'A_ORDER_AUDIT.json',dict(issue='A square of length2k was originally scheduled for pruning at prefix lengthk. Certificates and maximum feasibility bounds remain sound, but this could skip shorter competing witnesses. Pruning now waits until actual certificate length<=current enumeration length.',scope='Deterministic corrected replay of the identical saved maps and frozen length<=6 menu, not an extra word length or new eye fit.',positive_dihedral_recheck=32,false_certificates=0,three_verdicts_unchanged=True,maximum_certificate_free_unchanged=True,decider_reused_unchanged=True,old_nodes=oldraw['nodes'],corrected_nodes=r['nodes'],clock=clock('stage1 affine order audit checkpoint')))
print('dihedral order audit: verdicts and exact maximum unchanged;32/32 sound controls')
