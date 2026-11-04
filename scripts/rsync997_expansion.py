from rsync997_common import *
import rsync997_extended as M
from rsync997_source import prepare

def freeze():
 assert not(R/'EXPANSION_STARTED997.json').exists()
 rows=[];ledger=(ROOT/'notes/IDEAS.md').read_text().splitlines()
 for j in range(16,32):
  near='737-THREE_BANK_TURNSTILE'if j<24 else'IM16-AD';matches=[s for s in ledger if near in s]
  rows.append(dict(index=j,id=M.IDS[j],alphabet=M.AA[j],new_scoped=j%2==0,nearest=near,nearest_quote=matches[0]if matches else'',domain=M.DOMAIN,family='FC3 clock rotation'if j<24 else'Specific-space reset, no uniform k synchronization claimed',public_clock_rate=M.RATES[j-16]if j<24 else None))
 write(R/'EXPANSION_FREEZE997.json',dict(rows=rows,reason='One initial compatible member; authorized fallback/expansion before pilot, no failed screen is retried. Add public palette rotations to examine less repetitive clocks, and space-triggered state resets outside uniform-SY3.',models_sha256=sha(ROOT/'scripts/rsync997_extended.py'),base_models_sha256=sha(ROOT/'scripts/rsync997_models.py'),source_sha256=sha(ROOT/'scripts/rsync997_source.py'),source_recipe_unchanged=True,screen_seeds='997100000+10*j+i /997110000+10*j+i, j16..31,i0..1',all_properties_both_plants=True,flatness_numerator_max=159644,full_mask_required=True))

def run():
 assert not(R/'EXPANSION_STARTED997.json').exists(),'NO_EXPANSION_RETRY'
 write(R/'EXPANSION_STARTED997.json',dict(freeze_sha256=sha(R/'EXPANSION_FREEZE997.json')))
 initial=read(R/'SCREEN997.json');write(R/'SCREEN_INITIAL997.json',initial);rows=initial['rows']
 for j in range(16,32):
  plants=[];alpha='A'+str(M.AA[j]);books=read(R/'MEMBERS997.json')['books'][alpha]
  for i in range(2):
   src=prepare(alpha,books[i],997100000+10*j+i);key=random.Random(997110000+10*j+i).randrange(M.DOMAIN);ct=M.encode(j,key,src['plaintext']);assert M.decode(j,key,ct)==src['plaintext']
   name=f'screen_{j:02d}_{i}';write(G/'inputs'/f'{name}.json',dict(ciphertext=ct));write(G/'answers'/f'{name}.json',dict(key=key,source=src));plants.append(dict(index=i,key=key,input_sha256=digest(ct),answer_sha256=sha(G/'answers'/f'{name}.json'),facts=M.facts(ct,src),source_attempt=src['construction_attempt']))
  failed=sorted({n for p in plants for n,v in p['facts']['checks'].items()if not v});row=dict(index=j,id=M.IDS[j],new=j%2==0,label='MECH_COMPATIBLE'if not failed else'MECH_INCOMPATIBLE',failed=failed,plants=plants);rows.append(row)
  write(R/'SCREEN997.json',dict(rows=rows,compatible=sum(r['label']=='MECH_COMPATIBLE'for r in rows),full_mask_required=True,plants=2*len(rows),expansion_freeze_sha256=sha(R/'EXPANSION_FREEZE997.json')));clock('expansion_member_checkpoint',id=M.IDS[j],label=row['label'],failed=failed)
 print(canon([(z['id'],z['label'])for z in rows]))
if __name__=='__main__':stage('stage2_expansion_'+sys.argv[1],{'freeze':freeze,'run':run}[sys.argv[1]])
