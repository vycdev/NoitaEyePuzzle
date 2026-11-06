"""Seed replay and independent literal checks; never import original Eye data."""
from rc1140_census import *
from rc1140_count import enc

def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def main():
 clock('stage4_replay_before');build();build_batch();prepare_detector();counts=collections.Counter();characters=0;returned=0;ns=dict(NEW);defs(M95/'scripts/m95_1137_literal.py',{'literal'},ns)
 # All2688uniform-string seeds replay against exact recorded death cells.
 for line in (G/'count_rows.jsonl').open():
  r=json.loads(line)
  for row in r['random']:
   rng=random.Random(row['seed']);ct=[rng.randrange(83) for _ in range(49)];out=hist(r['cls'],r['model'],ct);assert out['first_death']==row['death'] and out['reach']==[27,27];counts['uniform_horizon_seeds']+=1
  for row in r['wrong']:
   i=row['seed']-1140100000;ct=read(G/f'answers/wrong_parent_{i}.json')['ciphertext'];assert hist(r['cls'],r['model'],ct[0][:49])['first_death']==row['death'];counts['wrong_design_horizons']+=1
 # Reconstruct both fresh wrong-design parents from their source seeds.
 books=read(R/'SOURCES1140.json')['books']
 for i in range(2):
  obj=read(G/f'answers/wrong_parent_{i}.json');rng=random.Random(obj['seed']);corpus=(ROOT/books[i]['normalized']['path']).read_text();pt=[list(map(ABC.index,corpus[(p:=rng.randrange(len(corpus)-l)):p+l])) for l in L];key=[rng.randrange(1,83),rng.randrange(83)];assert pt==obj['plaintext'] and key==obj['key'];ct=literal35(obj['cls'],obj['model'],key,pt);assert ct==obj['ciphertext'];counts['wrong_parent_source_key_seeds']+=1;returned+=1;characters+=1027
 for i,row in enumerate(read(G/'count_true_controls.json')):
  rng=random.Random(row['seed']);key=[rng.randrange(1,83),rng.randrange(83)]
  if row['cls'] not in ['FINITE','DECK']:key=[rng.randrange(4),*key]
  assert key==row['true_key'];pt=read(G/f'answers/wrong_parent_{i%2}.json')['plaintext'];ct=enc(row['cls'],row['model'],key,pt);assert hist(row['cls'],row['model'],ct[0][:49])['first_death'] is None;counts['own_design_controls']+=1
 # Both power source/key seeds and all8strict-null packet/certificateseeds.
 power=read(R/'POWER_PROTOCOL1140.json');dropped=[r for r in inventories() if r['status']=='SOURCE_SCREEN_REJECTED']
 for i,d in enumerate(power['members']):
  rng=random.Random(d['seed']);m=dropped[rng.randrange(len(dropped))];key=[rng.randrange(1,83),rng.randrange(83)];ans=read(G/f'answers/power_{i}.json');corpus=(ROOT/books[i+2]['normalized']['path']).read_text()[:25000];pt,prov=source(corpus,d['seed']);assert m['id']==d['id'] and key==ans['key'] and pt==ans['plaintext'] and canon(prov)==canon(ans['provenance']);ct=literal35(m['family'],m['mask'],key,pt);assert ct==read(G/f'inputs/power_plant_{i}.json')['ciphertext'];counts['power_source_key_seeds']+=1
 for kind in ['power','EYE']:
  for i in range(4):
   parent=read(G/f'inputs/power_plant_{i%2}.json')['ciphertext'] if kind=='power' else read(G/'inputs/EYE_INPUT1140.json')['ciphertext'];seed=(1140150000 if kind=='power' else 1140350000)+i;child,cert=strict_null(parent,seed);assert child==read(G/f'inputs/{kind}_null_{i}.json')['ciphertext'] if kind=='power' else child==read(G/f'inputs/EYE_NULL_{i}.json')['ciphertext'];cp=R/(f'POWER_NULL_{i}_CERT1140.json' if kind=='power' else f'EYE_NULL_{i}_CERT1140.json');assert canon(cert)==canon(read(cp));counts['strict_null_seeds']+=1
 # Independently re-encrypt every complete returned consumer key, selected
 # or not, and every deletion witness. Empty sets supply no readability.
 for row in read(R/'POWER_OUTPUT_SEAL1140.json')['outputs']:
  ct=read(G/f'inputs/power_{row["kind"]}_{row["case"]}.json')['ciphertext'];obj=read(ROOT/row['output']['path']);m=row['member']
  for sol in obj['census']['solutions']:assert literal35(m['family'],m['mask'],sol['key'],sol['plaintext'])==ct;returned+=1;characters+=sum(map(len,sol['plaintext']));counts['power_returned_keys']+=1
 for j,model in enumerate(NEW_MODELS):
  obj=read(G/f'answers/context_control_{model}.json');rng=random.Random(1140320000+j);key=[rng.randrange(4),rng.randrange(1,83),rng.randrange(83)];pt=[[rng.randrange(27) for _ in range(l)] for l in L];assert key==obj['key'] and pt==obj['plaintext'] and ns['literal'](model,key,pt)==obj['ciphertext'];counts['context_full_control_seeds']+=1
  for sol in obj['solutions']:assert ns['literal'](model,sol['key'],sol['plaintext'])==obj['ciphertext'];returned+=1;characters+=1027;counts['context_returned_keys']+=1
 for line in (G/'admission_rows.jsonl').open():
  row=json.loads(line)
  if 'mask' not in row:continue
  obj=read(ROOT/row['mask']['path']);assert obj['status']=='FEASIBLE';m=row['member'];pt=obj['plaintext'];ct=ns['literal'](m['model'],obj['key'],pt) if m['family']=='1137' else literal35(m['family'],m['mask'],obj['key'],pt);assert ct==obj['ciphertext'] and [a==b for a,b in zip(*ct)]==MASK;returned+=1;characters+=98;counts['mask_witness_keys']+=1
 for line in (G/'census_rows.jsonl').open():
  row=json.loads(line);m=row['member'];eye=read(G/'inputs/EYE_INPUT1140.json')['ciphertext'];packets=[(row['output'],eye)]+[(n['output'],read(G/f'inputs/EYE_NULL_{n["case"]}.json')['ciphertext']) for n in row['nulls']]
  for packet_pin,ct in packets:
   obj=read(ROOT/packet_pin['path'])
   for sol in obj['solutions']:
    cy=ns['literal'](m['model'],sol['key'],sol['plaintext']) if m['family']=='1137' else literal35(m['family'],m['mask'],sol['key'],sol['plaintext']);assert cy==ct;returned+=1;characters+=1027;counts['Eye_or_null_returned_keys']+=1
  if row['core'] is None:continue
  proof=read(ROOT/row['core']['path']);assert proof['status']=='UNSAT' and proof['deletion_minimal']
  for w in proof['deletion_witnesses']:
   cy=ns['literal'](m['model'],w['key'],[w['word']])[0] if m['family']=='1137' else literal35(m['family'],m['mask'],w['key'],[w['word']])[0];assert all(c['clock']==w['deleted'] or cy[c['clock']]==c['glyph'] for c in proof['cells']);assert any(c['clock']==w['deleted'] and cy[c['clock']]!=c['glyph'] for c in proof['cells']);returned+=1;characters+=len(w['word']);counts['deletion_witness_keys']+=1
  counts['deletion_minimal_cores']+=1
 # The two provisional prefixleads have literal words but fail envelopefact4.
 for lead in read(R/'REDTEAM1140.json')['provisional_leads']:
  mask=int(lead['id'].split('_')[1],16);ct=[66,5,48,62,13,75,29,24,61];out=partial35('DECK',mask,ct);assert out['status']=='SAT' and [0,*out['key']] in lead['keys'];assert literal35('DECK',mask,out['key'],[out['word']])[0]==ct;returned+=1;characters+=9;counts['quarantined_prefix_key_witnesses']+=1
 write(R/'SEED_REPLAY1140.json',dict(status='PASS',counts=dict(counts),new_original_Eye_imports=0,source_books=[b['book'] for b in books],method='Alluniformseeds,bothwrong-designparents,336own-designcontrols,2powerparents,24fullcontextcontrols,and8strictnullsregenerate. Horizon results use the independent literal counter.'))
 write(R/'REENCRYPTION1140.json',dict(status='PASS',returned_full_and_witness_keys=returned,characters=characters,counts=dict(counts),method='Separate original-card-position pushes for1135; separate direct recurrence for1137. Every complete returned consumer key, including nonselected keys, all787maskwitnesses, all deletionwitnesses, and both quarantinedprefixkeys re-encrypt literally. Reduced accepted sets were independently materialized by exhaustive source enumeration before use.'))
 clock('stage4_replay_complete',keys=returned,characters=characters);checkpoint('stage4 seed replay and every returned key literal re-encryption')
if __name__=='__main__':main()
