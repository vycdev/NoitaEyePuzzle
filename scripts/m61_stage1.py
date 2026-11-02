"""Fresh public-book map plants; diagnose, never optimize a floor."""
from m61_common import *
from m61_legacy_source import fetch
from m61_legacy_frame import map_packet
from m61_legacy_models import encode,draw_key,inverse
from m61_legacy_screen import passage_details
from m61_card import card,aggregate,FLOORS

BOOK_IDS=[46,74,76,1661]
MODELS=['E1','E5','E2','N3']

def main():
 checkpoint('stage1_before');started=time.monotonic()
 write(R/'STAGE1_PROTOCOL.json',dict(before_generation=True,models=MODELS,books=BOOK_IDS,n_per_model=16,source_seeds='940000000+i',key_seeds='940010000+100*model_index+i',frame='unchanged934 maximum-five18-pair word-window map',floors=FLOORS,decision='Report each floor separately. No design or source selection using these results.',numerical_stage_cap_seconds=900))
 write(R/'DIAGNOSIS_SOURCES.json',dict(rows=[fetch(b) for b in BOOK_IDS]))
 models=[];details=[]
 for mi,m in enumerate(MODELS):
  checkpoint('stage1_before_model',model=m);rows=[]
  for i in range(16):
   assert time.monotonic()-started<900,'stage1 15-machine-minute cap'
   src=map_packet(BOOK_IDS[i%4],940000000+i);key=draw_key(m,random.Random(940010000+100*mi+i));ct=encode(m,key,src['plaintext']);validate_framing(ct)
   assert inverse(m,key,ct)==src['plaintext']
   c,H=card(ct);rich=passage_details(ct,src['pairs']);maps=[]
   # Describe actual copied suffix transport without assuming state synchrony.
   for pair in src['pairs']:
    b,s,d,t,n=pair;x=ct[b][s+2:s+n];y=ct[d][t+2:t+n];diffs={(v-u)%83 for u,v in zip(x,y)}
    maps.append(dict(pair=pair,constant_translation_after_two=len(diffs)==1,offset=next(iter(diffs)) if len(diffs)==1 else None))
   c.update(index=i,source_book=BOOK_IDS[i%4],key=key,source_sha256=digest(src['plaintext']),ciphertext_sha256=digest(ct),rich_explicit_pairs=sum(x['strong_isomorph'] for x in rich),translated_after_two=sum(x['constant_translation_after_two'] for x in maps))
   rows.append(c);details.append(dict(model=m,index=i,source=src,key=key,ciphertext=ct,counter=c,detected_maps=H,explicit_maps=maps))
  agg=aggregate(rows);agg['requested_four_joint']=sum(all(x['hits'][k] for k in ['passages','closures','noncommuting','triangle_agreements']) for x in rows);models.append(dict(model=m,**agg,rows=rows));write(R/'DIAGNOSIS.json',dict(models=models,unchanged_counter_sha256=sha(ROOT/'scripts/m61_core751.cpp')))
  checkpoint('stage1_model_complete',model=m,joint=agg['joint'],floor_hits={k:v['hits'] for k,v in agg['floors'].items()})
 write(G/'diagnosis_packets.json',details)
 lines=['# Diagnosis of the M60 additive class','', 'Fresh plants only:16 keys per model, four fresh public English books (PG46/74/76/1661), unchanged maximum-five18-pair map frame and pinned core751 detector/algebra. Counts below are individual packet floor hits /16; ranges are the observed counter range. C5 thresholds and exact-A–E exception are unchanged. Closures saturate at69 exactly as pinned.','', '|Model|Passages≥18|Extras≥13|Offsets≥4|Closures≥69|Noncommuting≥119|Triangle≥25, no failures|All six|','|---|---:|---:|---:|---:|---:|---:|---:|']
 for row in models:
  cells=[str(row['floors'][k]['hits'])+'/16 ('+str(row['floors'][k]['minimum'])+'–'+str(row['floors'][k]['maximum'])+')' for k in FLOORS]
  lines.append('|'+row['model']+'|'+'|'.join(cells)+'|'+str(row['joint'])+'/16|')
 lines.extend(['','## Algebra and scope','', 'If two copies have identical increment-driving states from aligned position j onward, both use the same d_t and p′=p+d_t in F83. Their output difference is constant Δ, so the induced passage map is TΔ(y)=y+Δ (with the output multiplier absorbed). TΔTΓ=TΓTΔ; a collection of these genuine synchronized maps has zero noncommutator failures. E1 synchronizes after one common source letter; E2 after two. E5 and N3 have conditional synchronization, not universal synchronization at the first letter.','', 'This is NOT a theorem that an additive carrier can never create a noncommuting detected partial map. Unequal driving states can have unequal increment streams; incidental equality-pattern matches can also be nontranslations, especially finite weak windows. The unchanged detector must decide which actual finite maps are counted. Even a common arbitrary output relabelling preserves commutativity of genuine translations by conjugation. A changing state-dependent chart can break that restriction.',''])
 misses={r['model']:[k for k,v in r['floors'].items() if v['hits']==0] for r in models}
 lines.append('Floors with zero hits in this fixed synthetic cohort: '+canon(misses)+'. These are source/key-conditional finite misses, not universal impossibility or an Eye exclusion. All-zero legal Eye results in938 cannot be causally assigned to one summary counter from this experiment alone.')
 lines.extend(['','If some plants reach all floors, the next candidate is the local chronological legal-transition law (including reset/opening forks and affine naming), because938 rejected before language. The floor screen does not test whether one shared key can explain every position. In all cases new designs will replace synchronized translations by genuinely noncommuting chart transport, with no repetition of511’s degree83 classification.'])
 (R/'DIAGNOSIS.md').write_text('\n'.join(lines)+'\n')
 charge('stage1_fresh_diagnosis',time.monotonic()-started);checkpoint('stage1_complete',models=len(models))

if __name__=='__main__':main()
