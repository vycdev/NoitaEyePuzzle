"""Seed replay and literal re-encryption; never opens the original Eye packet."""
from em1133_natural import *
import em1133_language as language

def main():
 clock('stage5_replay_before');seeds=[];reencrypt=[]
 for i in range(6):
  old=read(G/f'answers/core_plant_{i}.json');rng=random.Random(old['seed']);key=[i%4,1+rng.randrange(82),rng.randrange(83)];pt=[[rng.randrange(27) for _ in range(l)] for l in L];ct=literal2(old['model'],key,pt);assert key==old['key'] and pt==old['plaintext'] and ct==old['ciphertext'];seeds.append(dict(kind='core_full',seed=old['seed'],passed=True));reencrypt.append(dict(kind='core_full',characters=sum(L)))
 natural=read(R/'NATURAL1133.json');books=read(R/'NATURAL_SOURCES1133.json')['books']
 for row in natural['rows']:
  corpus=(ROOT/books[row['case']]['normalized']['path']).read_text()[:25000];pt,prov=projected_construct(row['k'],1133100000+row['case'],corpus);assert prov['status']==row['status']
  if pt is not None:
   old=read(ROOT/row['witness']['path']);assert pt==old['plaintext'];assert literal2('EDGE_ROTORS',old['key'],pt)==old['ciphertext'];reencrypt.append(dict(kind='natural_join',characters=sum(L)))
  seeds.append(dict(kind='natural_join',case=row['case'],k=row['k'],seed=1133100000+row['case'],status=prov['status'],passed=True))
 builds=read(R/'PILOT_INPUTS1133.json')['build'];books=read(R/'PILOT_SOURCES1133.json')['books']
 for case in range(2):
  old=read(G/f'answers/pilot_{case}.json');seed=1133200000+case;rng=random.Random(seed);key=[3,rng.randrange(1,83),rng.randrange(83)];assert key==old['key'];corpus=(ROOT/books[case]['normalized']['path']).read_text()[:25000];last=next(r for r in builds if r.get('case')==case and r.get('status')=='BUILT')['attempts'][-1]['base']
  for j in range(last+1):
   pt,prov=projected_construct(3,seed+10000*j,corpus,30);assert (pt is not None)==(j==last)
  assert pt==old['plaintext'];ct=literal2('EDGE_ROTORS',key,pt);assert ct==read(G/f'inputs/pilot_{case}.json')['ciphertext'];seeds.append(dict(kind='pilot_plant',seed=seed,base_attempts=last+1,passed=True));reencrypt.append(dict(kind='pilot_plant',characters=sum(L)))
 defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},language.__dict__)
 for i in range(4):
  parent=read(G/f'inputs/pilot_{i%2}.json')['ciphertext'];child,cert=language.strict_null(parent,1133250000+i);assert child==read(G/f'inputs/pilot_null_{i}.json')['ciphertext'];assert json.loads(json.dumps(cert))==read(R/f'PILOT_NULL_{i}_CERT1133.json');seeds.append(dict(kind='pilot_null',seed=1133250000+i,passed=True))
 # Frozen cache only; no second raw Eye import or new fitted call.
 eye=read(G/'inputs/EYE_INPUT1133.json')['ciphertext'];assert sha(G/'inputs/EYE_INPUT1133.json')==PACKET_SHA
 for i in range(4):
  child,cert=language.strict_null(eye,1133300000+i);assert child==read(G/f'inputs/EYE_NULL_{i}.json')['ciphertext'];assert json.loads(json.dumps(cert))==read(R/f'EYE_NULL_{i}_CERT1133.json');seeds.append(dict(kind='Eye_parent_null_from_frozen_cache',seed=1133300000+i,passed=True))
 calls=[json.loads(line) for line in (R/'CALLS1133.jsonl').read_text().splitlines()];returned=0
 for call in calls:
  op=ROOT/call['output']['path'];obj=read(op);label=op.stem
  for sol in obj['solutions']:
   if label.startswith('consumer_reduced_'):
    i=int(label.rsplit('_',1)[1]);rng=random.Random(1133110000+i);key=[rng.randrange(4),1+rng.randrange(4),rng.randrange(5)];pt=[[rng.randrange(2) for _ in range(l)] for l in [3,4]];ct=encode('EDGE_ROTORS',key,pt,5,2,2);got=literal2('EDGE_ROTORS',sol['key'],sol['plaintext'],5,2,2)
   elif label.startswith('pilot_'):
    kind,case=label.split('_')[1:];ct=read(G/f'inputs/pilot_{case}.json' if kind=='plant' else G/f'inputs/pilot_null_{case}.json')['ciphertext'];got=literal2('EDGE_ROTORS',sol['key'],sol['plaintext'])
   else:raise AssertionError('Unexpected nonempty output '+label)
   assert got==ct;returned+=1;reencrypt.append(dict(kind='returned_complete_consumer_key',label=label,key=sol['key'],characters=sum(map(len,sol['plaintext']))))
 edge=read(G/'edge_exact_witnesses.json');facts=read(ROOT/'results/derive_1125_20261106/CORE_INPUTS1125.json')['union_facts']
 for row in edge:
  b,t=row['body'],row['clock'];out=literal2('EDGE_ROTORS',row['key'],[[] for _ in range(b)]+[row['word']])[b];assert out[t:t+2]==facts[row['fact']]['edge'][:2]
 mask=read(G/'answers/mask_EDGE_ROTORS.json');assert literal2('EDGE_ROTORS',mask['key'],mask['plaintext'])==mask['ciphertext'];reencrypt.append(dict(kind='MASKSAT_full_witness',characters=sum(map(len,mask['plaintext']))))
 proof=read(R/'EYE_MINIMAL_CORE_CERT1133.json')
 for w in proof['deletion_witnesses']:
  out=literal2('EDGE_ROTORS',w['key'],[w['source_word']])[0];assert all(f['clock']==w['deleted_clock'] or out[f['clock']]==f['glyph'] for f in proof['core'])
 # All31historical synthetic witnesses were fixed assumptions in MASKSAT;
 # replay their literal full packets as well, without any historical Eye answer.
 for row in read(R/'MASKSAT_CONTROLS1133.json')['witnesses']:
  old=read(ROOT/row['input']['path']);assert literal2(row['model'],old['key'],old['plaintext'])==old['ciphertext'];reencrypt.append(dict(kind='historical_synthetic_witness',model=row['model'],characters=sum(map(len,old['plaintext']))))
 write(R/'SEED_REPLAY1133.json',dict(status='PASS',rows=seeds,records=len(seeds),original_Eye_packet_reads=0,frozen_Eye_cache_reads=True))
 write(R/'REENCRYPTION1133.json',dict(status='PASS',records=reencrypt,complete_consumer_returned_keys=returned,edge_path_witnesses=len(edge),deletion_witnesses=len(proof['deletion_witnesses']),named_character_records=len(reencrypt),named_characters=sum(r['characters'] for r in reencrypt),all_literal_checks_passed=True))
 clock('stage5_replay_complete',seed_records=len(seeds),complete_returned_keys=returned,edge_witnesses=len(edge));checkpoint('stage5 seed replay and independent literal reencryption')
if __name__=='__main__':main()
