"""Every synthetic returned physical key, plus independent rule reconstruction."""
from m103_1187_common import *
from m103_1187_independent import encrypt as independent_encrypt
from m103_1187_models import prefix,random_packet

def main():
 clock('stage5_replay_before');rows=[];seen=set();keys=0;chars=0;witness_references=set()
 def check(name,key,pt,ct,origin):
  nonlocal keys,chars
  if isinstance(key,dict) and 'sigma' in key:assert len(key['sigma'])==83 and all(type(v)==int for v in key['sigma']) and sorted(key['sigma'])==list(range(83)),(name,origin,'nonpermutationkey')
  else:
   affine=key['affine'] if isinstance(key,dict) else key;assert 1<=affine[0]<=82 and 0<=affine[1]<=82,(name,origin,'illegalaffinekey')
  assert independent_encrypt(name,key,pt)==ct,(name,origin);identity=hashlib.sha256(json.dumps(dict(name=name,key=key,pt=pt,ct=ct),sort_keys=True).encode()).hexdigest()
  rows.append(dict(origin=str(origin),name=name,characters=sum(map(len,pt)),identity=identity,pass_reencryption=True))
  if identity not in seen:keys+=1;chars+=sum(map(len,pt));seen.add(identity)
 # Each positive physical witness is an explicit source/key artifact.
 for p in sorted((G/'answers').glob('*.json')):
  if p.name.startswith('gate_') or p.name.startswith('ladder_'):continue
  x=read(p)
  if all(k in x for k in ('name','key','plaintext','ciphertext')):check(x['name'],x['key'],x['plaintext'],x['ciphertext'],p.relative_to(ROOT))
 # Only owned synthetic model inputs/outputs are opened here. Eye outputs are
 # replayed independently as returned inside Stage4, before its access closes.
 for p in sorted((G/'outputs').glob('*.json')):
  if p.name.startswith('eye'):continue
  x=read(p)
  if not isinstance(x,dict):continue
  if x.get('witnesses') and all(isinstance(w,str) for w in x['witnesses']):
   for w in x['witnesses']:
    wp=Path(w);assert wp.parent==G/'outputs' and wp.name.endswith('_witness.json') and wp.exists();witness_references.add(str(wp.relative_to(ROOT)))
  if 'boundary_witness' in x and 'name' in x and 'seed' in x:
   w=x['boundary_witness'];ct=random_packet(x['seed'],x['conditioned']);check(x['name'],w['key'],w['plaintext'],prefix(ct,x['first_death_cell']-1),p.relative_to(ROOT))
  if p.name.startswith('round2parentnull_') and x.get('legality',{}).get('boundary_witness'):
   rr=x['legality'];w=rr['boundary_witness'];name=p.stem[len('round2parentnull_'):].rsplit('_',1)[0];check(name,w['key'],w['plaintext'],prefix(x['ciphertext'],rr['first_death_cell']-1),p.relative_to(ROOT))
  if p.name.startswith('supplied_') and 'result' in x:
   for w in x['result'].get('witnesses',[]):check(x['name'],w['key'],w['plaintext'],x['ciphertext'],p.relative_to(ROOT))
  elif p.name.endswith('_witness.json') and all(k in x for k in ('key','plaintext','ciphertext')):
   # Exact descriptor comes from its pinned input counterpart.
   stem=p.name[:-len('_witness.json')];spec=read(G/f'inputs/{stem}.json');name=x.get('name') or next(n for n in read(R/'PROPOSALS_FINAL1187.json') if stem.startswith('a3_'+n['name']+'_'))['name'];check(name,x['key'],x['plaintext'],x['ciphertext'],p.relative_to(ROOT))
  elif 'witnesses' in x and x['witnesses']:
   candidates=[G/f'inputs/{p.stem}.json',G/f'inputs/{p.stem}_solve.json']
   specs=[read(q) for q in candidates if q.exists()];spec=next((s for s in specs if 'name' in s and 'ct' in s),None)
   if spec:
    for w in x['witnesses']:check(spec['name'],w['key'],w['plaintext'],prefix(spec['ct'],w.get('horizon',sum(map(len,spec['ct'])))),p.relative_to(ROOT))
   else:assert all(isinstance(w,str) for w in x['witnesses']),('Unmatchedreturnedwitness',p.name)
  elif p.name.startswith('alternative_') and x.get('status')=='SAT':
   spec=read(G/f'inputs/{p.stem}.json');check(spec['name'],x['key'],x['plaintext'],spec['ct'],p.relative_to(ROOT))
 # Sealed ladder/gate answers do not themselves establish any solver recovery,
 # but are independently physically regenerated for source/key audit.
 for stage in ('ladder','gate'):
  seal=R/f'{stage.upper()}_INPUT_SEAL1187.json'
  if not seal.exists():continue
  for row in read(seal)['rows']:
   a=read(ROOT/row['answer']['path']);ct=read(ROOT/row['input']['path'])['ciphertext'];check(row['name'],a['key'],a['plaintext'],ct,row['answer']['path'])
 assert witness_references<={r['origin'] for r in rows},('Unreplayedwitnessreferences',witness_references-{r['origin'] for r in rows})
 out=G/'outputs/synthetic_replay_manifest.json';write(out,dict(rows=rows));write(R/'REPLAY1187.json',dict(status='PASS',returned_and_witness_records=len(rows),checked_witness_references=len(witness_references),unique_keys_and_texts=keys,unique_characters=chars,manifest=pin(out),independent_code=pin('scripts/m103_1187_independent.py'),rules_exhaustive=pin(R/'INDEPENDENT_RULES1187.json'),Eye_replay='EveryStage4SATkeyindependentlyre-encryptedinsideStage4;nooriginalEyeimportorreopeninStage5'))
 clock('stage5_replay_complete',keys=keys,characters=chars)
if __name__=='__main__':main()
