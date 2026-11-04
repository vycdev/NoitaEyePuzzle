from rsync997_common import *
import rsync997_fallback_models as M
from rsync997_fallback_source import prepare
from rsync997_models import facts

def freeze():
 assert not(R/'FALLBACK_STARTED997.json').exists();ledger=(ROOT/'notes/IDEAS.md').read_text().splitlines();rows=[]
 for j in range(8):
  near=['IM28-RESET','IM16-AD','M71-QW','M71-TD'][j%4];quotes=[s for s in ledger if near in s]
  if not quotes:near='IM31-PIPE_SUM';quotes=[s for s in ledger if near in s]
  rows.append(dict(index=j,global_index=32+j,id=M.IDS[j],alphabet=M.AA[j],new_scoped=j%2==0,nearest=near,nearest_quote=quotes[0]if quotes else'',domain=M.DOMAIN,key_bits=math.log2(M.DOMAIN),clock_reset_rate=M.RATE[j],letter_permutation_multiplier=M.MULT[j]))
 write(R/'FALLBACK_FREEZE997.json',dict(rows=rows,before_plants=True,models_sha256=sha(ROOT/'scripts/rsync997_fallback_models.py'),source_sha256=sha(ROOT/'scripts/rsync997_fallback_source.py'),key='m1..82,q0..82,b0..82; affine output naming fully paid. Public fixed nonlinear naming and fixed letter order have no free parameters.',rule='Current raw=(state+jump[a])mod83, guard equal-to-previous by +1. Independent jumps guarantee unique newest-letter decode. After space reset state=q+rate*(t+1); otherwise state=raw. Space-free strings need not synchronize. This is outside uniformSY3.',source='Same933 reset tree and24/32 two-letter variable form, with spaces27/35. Copied24-letter phrases start after a space and include6 preceding source characters; same relocated18-pair topology. At most32 source-only feasibility attempts; no ciphertext selection.',screen_seeds='997100000+10*(32+j)+i source;997110000+10*(32+j)+i key;i0,1',books={'A27':[4980,2917],'A30':[11940,13593]},all_properties_both_plants=True,full_mask_required=True,flatness_numerator_max=159644))
def run():
 assert not(R/'FALLBACK_STARTED997.json').exists(),'NO_FALLBACK_RETRY';write(R/'FALLBACK_STARTED997.json',dict(freeze_sha256=sha(R/'FALLBACK_FREEZE997.json')));rows=[]
 for j in range(8):
  alpha='A'+str(M.AA[j]);plants=[]
  for i,bid in enumerate(read(R/'FALLBACK_FREEZE997.json')['books'][alpha]):
   src=prepare(alpha,bid,997100000+10*(32+j)+i);key=random.Random(997110000+10*(32+j)+i).randrange(M.DOMAIN);ct=M.encode(j,key,src['plaintext']);assert M.decode(j,key,ct)==src['plaintext']
   name=f'fb_screen_{j:02d}_{i}';write(G/'inputs'/f'{name}.json',dict(ciphertext=ct,proposal=j));write(G/'answers'/f'{name}.json',dict(key=key,source=src));plants.append(dict(index=i,key=key,facts=facts(ct,src),input_sha256=digest(ct),answer_sha256=sha(G/'answers'/f'{name}.json'),source_attempt=src['construction_attempt']))
  failed=sorted({n for p in plants for n,v in p['facts']['checks'].items()if not v});row=dict(index=j,global_index=32+j,id=M.IDS[j],new=j%2==0,label='MECH_COMPATIBLE'if not failed else'MECH_INCOMPATIBLE',failed=failed,plants=plants);rows.append(row)
  write(R/'SCREEN_FB997.json',dict(rows=rows,compatible=sum(r['label']=='MECH_COMPATIBLE'for r in rows),full_mask_required=True,plants=2*len(rows)));clock('fallback_screen_checkpoint',id=M.IDS[j],label=row['label'],failed=failed)
if __name__=='__main__':stage('stage2_fallback_'+sys.argv[1],{'freeze':freeze,'run':run}[sys.argv[1]])
