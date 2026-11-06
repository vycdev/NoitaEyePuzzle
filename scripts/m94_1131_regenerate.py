"""Regenerate only synthetic Marathon94 inputs; never reads an Eye packet.

python scripts/m94_1131_regenerate.py --verify-current
Public source downloads are used only when their exact local copies are absent.
"""
from m94_1131_language import *
from m94_1131_stage1 import corpus_paths
import argparse

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--verify-current',action='store_true');args=ap.parse_args();dest=G/'regenerated';dest.mkdir(exist_ok=True);count=0
 build_detectors();corpora=[p.read_text().strip()[:25000] for p in corpus_paths()]
 for row in read(R/'PROPOSALS1131.json')['rows']:
  for case in row['cases']:
   choices=[];chosen=None
   for k in range(4):
    pt,prov,ct=mask_construct(row['id'],k,case['seed'],corpora[case['case']]);choices.append(dict(k=k,status=prov['status'],bridges=prov['bridges']))
    if pt is not None:chosen=dict(model=row['id'],key=[k,1,0],seed=case['seed'],plaintext=pt,ciphertext=ct,provenance=prov);break
   assert json.loads(json.dumps(choices))==case['mechanical_attempts']
   if args.verify_current and chosen:
    old=read(ROOT/case['artifact']['path']);assert chosen['plaintext']==old['plaintext'] and chosen['ciphertext']==old['ciphertext']
   write(dest/f'development_{row["id"]}_{case["case"]}.json',dict(attempts=choices,witness=chosen));count+=1
 for i,m in enumerate(MODELS+ROUND2):
  rng=random.Random(1131170000+i);key=[rng.randrange(4),rng.randrange(1,83),rng.randrange(83)];pt=[[rng.randrange(27) for _ in range(l)] for l in L];ct=literal2(m,key,pt);obj=dict(model=m,seed=1131170000+i,key=key,plaintext=pt,ciphertext=ct)
  if args.verify_current:assert obj==read(G/f'answers/optional_full_{m}.json')
  write(dest/f'optional_full_{m}.json',obj);count+=1
 d=15
 for case,b in enumerate(read(R/'PILOT_SOURCES1131.json')['books']):
  path=ROOT/b['normalized']['path']
  if not path.exists():fresh=fetch_book(b['book']);assert fresh['normalized']['sha256']==b['normalized']['sha256']
  assert sha(path)==b['normalized']['sha256'];seed=1131200000+100*d+case;rng=random.Random(seed);key=[rng.randrange(4),rng.randrange(1,83),rng.randrange(83)];pt,prov,_=mask_construct('SINGLETON_CLOCK',key[0],seed,path.read_text()[:250000]);ct=literal2('SINGLETON_CLOCK',key,pt);null,cert=strict_null(ct,1131250000+100*d+case)
  if args.verify_current:
   assert ct==read(G/f'inputs/pilot_{case}.json')['ciphertext'];assert null==read(G/f'inputs/pilot_{case}_null.json')['ciphertext']
  write(dest/f'pilot_{case}.json',dict(key=key,plaintext=pt,ciphertext=ct,provenance=prov));write(dest/f'pilot_{case}_null.json',dict(ciphertext=null,certificate=cert));count+=2
 write(R/'REGENERATION_CHECK1131.json',dict(status='PASS',synthetic_records=count,verify_current=args.verify_current,Eye_reads=0,Eye_calls=0,command=f'{sys.executable} scripts/m94_1131_regenerate.py --verify-current'))
 print(json.dumps(dict(status='PASS',synthetic_records=count,Eye_reads=0)))
if __name__=='__main__':main()
