from rsync997_common import *
import rsync997_models as M
from rsync997_source import prepare

def freeze():
 ledger=(ROOT/'notes/IDEAS.md').read_text().splitlines();research=(ROOT/'data/research-map.json').read_text();rows=[]
 for j,name in enumerate(M.IDS):
  near=M.NEAREST[j];matches=[line for line in ledger if near in line]
  rows.append(dict(index=j,id=name,family='FC3_arbitrary_public_clock'if j<8 else'SY3_clockless',alphabet=M.AA[j],new_scoped=M.NEW[j],nearest=near,nearest_quote=matches[0]if matches else'Nearest named mechanism absent as literal row ID; see327 finite-memory reader row.',research_map_has_nearest=near in research,key_domain=M.DOMAIN,key_bits=math.log2(M.DOMAIN),naming='All affine83 output naming counted in m,b; alphabet order and circuit fixed publicly. q is paid salt0..40.',novelty='Complete no-deck window codec with parity palettes and exact whole-key census. New-scoped refers only to this full circuit, not invention of finite-memory ciphers.'))
 write(R/'MEMBERS997.json',dict(rows=rows,new=sum(M.NEW),extensions=16-sum(M.NEW),rules_sha256=sha(ROOT/'scripts/rsync997_models.py'),source_sha256=sha(ROOT/'scripts/rsync997_source.py'),source_construction='933 prefix tree, shared E1/W1 opening with explicit isolated edits24/32. Same18-copy topology as996, relocated to after49 with3 preceding source letters, length24 rather than34. This avoids imposing long period3 prose through opening and is disclosed as a different synthetic source law.',screen_seeds='997100000+10*j+i source;997110000+10*j+i key;i=0,1',source_retries='At most32 source-only attempts +1000*attempt; no encryption seen by source builder',full_mask_required=True,both_plants_required=True,books={'A27':[4980,2917],'A30':[11940,13593]},no_eye_selection=True))

def run():
 assert not(R/'SCREEN_STARTED997.json').exists(),'NO_SCREEN_RETRY'
 write(R/'SCREEN_STARTED997.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),freeze_sha256=sha(R/'MEMBERS997.json')))
 rows=[]
 for j in range(16):
  plants=[];alpha='A'+str(M.AA[j]);books=read(R/'MEMBERS997.json')['books'][alpha]
  for i in range(2):
   src=prepare(alpha,books[i],997100000+10*j+i);key=random.Random(997110000+10*j+i).randrange(M.DOMAIN);ct=M.encode(j,key,src['plaintext']);assert M.decode(j,key,ct)==src['plaintext']
   name=f'screen_{j:02d}_{i}';write(G/'inputs'/f'{name}.json',dict(ciphertext=ct));write(G/'answers'/f'{name}.json',dict(key=key,source=src))
   plants.append(dict(index=i,key=key,input_sha256=digest(ct),answer_sha256=sha(G/'answers'/f'{name}.json'),facts=M.facts(ct,src),source_attempt=src['construction_attempt']))
  failed=sorted({n for p in plants for n,v in p['facts']['checks'].items()if not v});row=dict(index=j,id=M.IDS[j],new=M.NEW[j],label='MECH_COMPATIBLE'if not failed else'MECH_INCOMPATIBLE',failed=failed,plants=plants);rows.append(row)
  write(R/'SCREEN997.json',dict(rows=rows,compatible=sum(r['label']=='MECH_COMPATIBLE'for r in rows),full_mask_required=True,plants=2*len(rows)));clock('screen_member_checkpoint',id=M.IDS[j],label=row['label'],failed=failed)
 print(canon([(z['id'],z['label'],z['failed'])for z in rows]))
if __name__=='__main__':stage('stage2_'+sys.argv[1],{'freeze':freeze,'run':run}[sys.argv[1]])
