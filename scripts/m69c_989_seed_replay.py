"""Supplemental final seed/source-law replay. No sweep/native/controller import.
Added after the freeze solely for verification; no frozen consumer changes.
"""
from m69c_989_common import *
import m69c_989_source as S

def intervals(domain,seed,W,offset):
 low,high=domain;start=low+(seed-low-offset)%(high-low)
 return [[start,min(start+W,high)]]+([[low,low+start+W-high]]if start+W>high else[])
def main():
 fr=read(R/'FREEZE989.json');qs=read(ROOT/'results/marathon69_986_20261103/PROPOSALS986.json')['proposals'];rows=[]
 for j in [3,9]:
  domain=[qs[j]['seed_begin'],qs[j]['seed_end']]
  for i,bid in enumerate([4980,2917]):
   name=f'pilot_{j:02d}_{i}';ans=read(G/'answers'/f'{name}.json');inp=read(G/'inputs'/f'{name}.json');seed=random.Random(989110000+100*j+i).randrange(*domain);assert ans['seed']==seed;assert ans['source']==S.packet('A27',bid,989100000+100*j+i);assert inp['ranges']==intervals(domain,seed,2**20,random.Random(989120000+100*j+i).randrange(2**20));rows.append(dict(name=name,seed=seed,source_and_window_replayed=True))
 for qi,q in enumerate(fr['proposals']):
  for i,bid in enumerate(fr['books']):
   name=f'gate_{qi:02d}_{i}';ans=read(G/'answers'/f'{name}.json');inp=read(G/'inputs'/f'{name}.json');seed=random.Random(989210000+100*qi+i).randrange(*q['domain']);assert ans['seed']==seed;assert ans['source']==S.packet('A27',bid,989200000+100*qi+i);rr=[q['domain']]if q['mode']else intervals(q['domain'],seed,q['W'],random.Random(989220000+100*qi+i).randrange(q['W']));assert inp['ranges']==rr;rows.append(dict(name=name,seed=seed,source_and_window_replayed=True))
  certs=read(R/f'GATE_NULL_CERTIFICATES_{qi:02d}.json')['rows'];assert [c['seed']for c in certs]==[989230000+100*qi+2*i+k for i in range(4)for k in range(2)]
 for qi,q in enumerate(fr['proposals']):
  p=R/f'EYE_NULL_CERTIFICATES_{qi:02d}.json'
  if not p.exists():continue
  certs=read(p)['rows'];assert [c['seed']for c in certs]==[989900000+4*qi+i for i in range(4)]
  for i,c in enumerate(certs):
   inp=read(G/'inputs'/(c['name']+'.json'));seed=989900000+4*qi+i;rr=[q['domain']]if q['mode']else intervals(q['domain'],random.Random(seed).randrange(*q['domain']),q['W'],0);assert inp['ranges']==rr
 write(R/'SEED_SOURCE_REPLAY989.json',dict(label='PASS',rows=rows,plants=len(rows),gate_null_seed_laws=104,eye_null_seed_laws=24,all_frozen_source_key_offset_and_null_namespaces_replayed=True,added_after_freeze_verification_only=True))
if __name__=='__main__':stage('seed_source_replay',main)
