"""Generate four fixed fresh controls once, after source/model freeze."""
from collections import Counter
from datetime import datetime,timezone
import hashlib,importlib.util,json,random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
PLANT=ROOT/'results/recency_natural_plant_v1/recency_natural_plant_v1.py'
LENGTHS=[98,102,117,101,136,123,118,119]
CASES=[('EN_675','EN','English',0.675,2026100831,'data/reference_texts/kalevala_english_pg5186.txt','e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017','ABCDEFGHIJKLMNOPQRSTUVWXYZ'),
       ('EN_875','EN','English',0.875,2026100832,'data/reference_texts/kalevala_english_pg5186.txt','e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017','ABCDEFGHIJKLMNOPQRSTUVWXYZ'),
       ('FI_675','FI','Finnish',0.675,2026100833,'data/reference_texts/kalevala_finnish_pg7000.txt','23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631','ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ'),
       ('FI_875','FI','Finnish',0.875,2026100834,'data/reference_texts/kalevala_finnish_pg7000.txt','23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631','ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ')]
def sha(b):return hashlib.sha256(b).hexdigest()
def save(name,obj):
 with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,sort_keys=True,indent=2);f.write('\n')
def main():
 started=json.loads((OUT/'STARTED.json').read_bytes())
 for row in started['pins']:assert sha((ROOT/row['path']).read_bytes())==row['sha256'],row['path']
 spec=importlib.util.spec_from_file_location('plant',PLANT);plant=importlib.util.module_from_spec(spec);spec.loader.exec_module(plant)
 cases=[];truth=[]
 for cid,language,name,fraction,seed,rel,expected,alphabet in CASES:
  raw=(ROOT/rel).read_bytes();assert sha(raw)==expected
  normalized,normalization=plant.normalize_pg(raw,alphabet);offset=int(fraction*len(normalized));target=normalized[offset:offset+sum(LENGTHS)]
  if len(target)!=914:raise RuntimeError(f'{cid}: fixed source target not available; no resampling')
  bodies=[];pos=0
  for n in LENGTHS:bodies.append(target[pos:pos+n]);pos+=n
  counts=Counter(target);per_body=[Counter(b) for b in bodies];present,minima,sizes=plant.allocate(counts,alphabet,per_body)
  rng=random.Random(seed);labels=list(range(83));rng.shuffle(labels);pools={};key=[None]*83;at=0
  for char in present:
   pool=labels[at:at+sizes[char]];at+=sizes[char];pools[char]=pool
   for label in pool:key[label]=char
  assert at==83 and all(x is not None for x in key)
  cipher,trace,used=plant.encode(bodies,present,sizes,pools,seed+100)
  assert len(used)==83 and [[key[x] for x in b] for b in cipher]==[list(x) for x in bodies]
  for body in cipher:
   last={}
   for label in body:
    char=key[label];assert last.get(char)!=label;last[char]=label
  cases.append({'case_id':cid,'language':language,'alphabet':alphabet,'ciphertext_bodies':cipher,
   'source_fraction':fraction,'normalized_source_offset':offset,'body_lengths':LENGTHS})
  truth.append({'case_id':cid,'language':language,'plain_bodies':bodies,'key_label_to_plain_character':key,
   'pool_sizes':{c:sizes[c] for c in present},'target_sha256_utf8':sha(target.encode('utf-8')),
   'encoder_trace':trace})
  # Metadata is reported without saving source plaintext or map into solver input.
 save('SOLVER_INPUT.json',{'schema':'contextual_fresh_recovery_v1_solver_input','cases':cases})
 save('TRUTH_SEPARATE.json',{'schema':'contextual_fresh_recovery_v1_truth_separate','cases':truth})
 fixture=(OUT/'SOLVER_INPUT.json').read_bytes();traw=(OUT/'TRUTH_SEPARATE.json').read_bytes()
 save('PREPARE_RESULT.json',{'status':'PASS','fixture_sha256':sha(fixture),'truth_sha256':sha(traw),
  'case_order':[x[0] for x in CASES],'seeds':[x[4] for x in CASES],'lengths':LENGTHS,'events_per_case':914,
  'all_83_labels_covered':True,'resampling':False,'source_reference_sha256':{'EN':'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017','FI':'23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631'},
  'truth_opened_by_solver':False,'scope':'Fresh synthetic controls only; all eight bodies fitted, no holdout.'})
 print(json.dumps({'status':'PASS','cases':[{'case_id':c['case_id'],'fraction':c['source_fraction'],'cipher_sha256':sha(json.dumps(c['ciphertext_bodies'],separators=(',',':')).encode())} for c in cases]}))
if __name__=='__main__':main()
