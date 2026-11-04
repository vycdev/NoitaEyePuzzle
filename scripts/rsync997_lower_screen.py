from rsync997_common import *
import rsync997_lower_models as M
from rsync997_lower_source import prepare_for
from rsync997_models import facts

def freeze():
 assert not(R/'LOWER_STARTED997.json').exists();ledger=(ROOT/'notes/IDEAS.md').read_text().splitlines();rows=[]
 for j in range(40):
  kind=M.TYPES[j//8];near='737-THREE_BANK_TURNSTILE'if kind=='FC0'else'IM21-LF4';qq=[s for s in ledger if near in s]
  if not qq:near='IM31-PIPE_SUM';qq=[s for s in ledger if near in s]
  rows.append(dict(index=j,global_index=40+j,id=M.IDS[j],family=kind,k=M.KS[j//8],alphabet=M.AA[j],new_scoped=j%8>=4,nearest=near,nearest_quote=qq[0]if qq else'',domain=M.DOMAIN,history_exponent=j%8+1,clock_rate=M.RATES[j%8]if j<24 else None))
 write(R/'LOWER_FREEZE997.json',dict(rows=rows,before_plants=True,reason='Complete all remaining family/bound pairs in the already frozen k0..3 law menu. Clockless SY0/FC0 were excluded by83>A and receive no members. The primary3-bound and space-triggered outputs remain unchanged.',models_sha256=sha(ROOT/'scripts/rsync997_lower_models.py'),source_sha256=sha(ROOT/'scripts/rsync997_lower_source.py'),base_source_sha256=sha(ROOT/'scripts/rsync997_source.py'),canonical_source_covers=M.VARIABLES,source_rule='Same933 tree and18-copy topology relocated after49,3 preceding source characters. E1/W1 differ at the fixed canonical minimum support cover: k0 eight positions;k1 four;k2 four. These are synthetic source hypotheses, not inferred unique plaintext positions. At most32 source-only base feasibility attempts, no ciphertext/key used.',screen_seeds='997600000+10*j+i source;997610000+10*j+i key;j0..39,i0..1',books={'A27':[4980,2917],'A30':[11940,13593]},all_properties_both_plants=True,full_mask_required=True,flatness_numerator_max=159644))
def run():
 assert not(R/'LOWER_STARTED997.json').exists(),'NO_LOWER_SCREEN_RETRY';write(R/'LOWER_STARTED997.json',dict(freeze_sha256=sha(R/'LOWER_FREEZE997.json')));rows=[]
 for j in range(40):
  alpha='A'+str(M.AA[j]);plants=[]
  for i,bid in enumerate(read(R/'LOWER_FREEZE997.json')['books'][alpha]):
   src=prepare_for(j,alpha,bid,997600000+10*j+i);key=random.Random(997610000+10*j+i).randrange(M.DOMAIN);ct=M.encode(j,key,src['plaintext']);assert M.decode(j,key,ct)==src['plaintext'];name=f'lower_screen_{j:02d}_{i}'
   write(G/'inputs'/f'{name}.json',dict(ciphertext=ct,proposal=j));write(G/'answers'/f'{name}.json',dict(key=key,source=src));plants.append(dict(index=i,key=key,facts=facts(ct,src),input_sha256=digest(ct),answer_sha256=sha(G/'answers'/f'{name}.json'),source_attempt=src['construction_attempt']))
  failed=sorted({n for p in plants for n,v in p['facts']['checks'].items()if not v});row=dict(index=j,global_index=40+j,id=M.IDS[j],new=j%8>=4,label='MECH_COMPATIBLE'if not failed else'MECH_INCOMPATIBLE',failed=failed,plants=plants);rows.append(row)
  write(R/'SCREEN_LOWER997.json',dict(rows=rows,compatible=sum(r['label']=='MECH_COMPATIBLE'for r in rows),full_mask_required=True,plants=2*len(rows)));clock('lower_screen_checkpoint',id=M.IDS[j],label=row['label'],failed=failed)
if __name__=='__main__':stage('stage2_lower_'+sys.argv[1],{'freeze':freeze,'run':run}[sys.argv[1]])
