"""Reproduce TCWIDE inputs and independently re-encrypt sealed output keys."""
from wd1259_puzzle import *

def main():
 clock('final_input_replay',True);rows=[];verified=0;characters=0
 for cp in sorted(R.glob('INPUTS_*.json')):
  cases=read(cp)['cases'];regen={};packets=[]
  for c in cases:
   if c['type']!='plant':continue
   p,a=plant(c['language'],c['seed'],c['support'],600,role='cohort'if cp.stem.startswith('INPUTS_cohort')else'pilot');ip=G/'replay'/(c['tag']+'.json');ap=G/'replay'/(c['tag']+'.answer.json');write(ip,p);write(ap,a);assert pin(ip)['sha256']==c['input']['sha256'];assert pin(ap)['sha256']==c['answer']['sha256'];regen[c['input']['path']]=p;packets.append(p);rows.append(dict(tag=c['tag'],input_replayed=True,regenerated_answer_hash_matches=True))
  for c in cases:
   if c['type']=='shuffle':
    ref=regen[c['reference']['path']];text=[r[:]for r in ref['crib']];rng=random.Random(c['seed'])
    for row in text:rng.shuffle(row)
    p=dict(ref,crib=text,copies=[])
   elif c['type']=='null':
    index=0 if c['tag'].endswith('null0')else 2;p,cert=model.matched_null(packets[index],c['seed']);assert cert==read(ROOT/c['certificate']['path'])
   else:continue
   ip=G/'replay'/(c['tag']+'.json');write(ip,p);assert pin(ip)['sha256']==c['input']['sha256'];rows.append(dict(tag=c['tag'],input_replayed=True))
 for sp in sorted(R.glob('SEAL_*.json')):
  if '_INITIAL' in sp.stem:continue
  for r in read(sp)['rows']:
   p=read(ROOT/r['input']['path']);assert pin(ROOT/r['input']['path'])==r['input'];op=ROOT/r['output']['path'];assert pin(op)==r['output']
   for key in read(op)['keys']:
    model.verify(p,key);verified+=1;characters+=sum(map(len,key['plaintext']))
 for i in range(10):
  p,a=plant('EN'if i<5 else'FI',1259000001000+i,[4,8,16,24,32][i%5],30,supplied=True);path=G/'replay'/f'roundtrip{i}.json';write(path,p);assert pin(path)['sha256']==pin(G/'inputs'/f'roundtrip{i}.json')['sha256']
 dump('REPLAY1259',dict(utc=utc(),status='PASS',rows=rows,known_roundtrip_seed_replays=10,independent_sealed_certificates=verified,characters=characters,no_retained_answer_files_read=True,scope='Regenerated answers are hashed only against the committed input manifests; all sealed legal keys are independently physically and pulled-table re-encrypted.'))
 print('REPLAY PASS',len(rows),verified,characters,flush=True)
if __name__=='__main__':main()
