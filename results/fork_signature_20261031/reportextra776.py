print('776_REPORT_EXTRA_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common776 import P,load
def enhance(lines,near,null):
 saved=load(P/'SAVED_FIRST_RETURNS_FULL.json');md=['# Saved busiest-pair first returns','', 'Descriptive only: pairs ranked by lag1–32 return count, first return searched to the shorter body end. These sources are not the near-copy prior. The exposed Eye selection is included for comparison and supplies no independent test.','', '|Stream / cell / control|Blocks|Both first returns exactly4|Share|','|---|---:|---:|---:|','|Eyes, exposed selection|1|1|1.000000|']
 for key,q in sorted(saved['groups'].items()):md.append('|'+key+'|'+str(q['n'])+'|'+str(q['both4'])+'|'+format(q['both4_rate'],'.6f')+'|')
 md.extend(['','Full first-return-lag histograms are in SAVED_FIRST_RETURNS_FULL.json. Both-at4 counts match the frozen Stage1 receipts exactly.'])
 (P/'SAVED_BOTH4_TABLE.md').write_text('\n'.join(md)+'\n')
 i=next(i for i,s in enumerate(lines)if s.startswith('The saved SHORT_RUN_WITNESS'))
 lines.insert(i+1,'The complete saved original/null both-at4 comparison beside the exposed Eye card is in [SAVED_BOTH4_TABLE](../results/fork_signature_20261031/SAVED_BOTH4_TABLE.md); full lag histograms remain in the corresponding JSON receipt.')
 i=next(i for i,s in enumerate(lines)if s.startswith('NEAR2:'))
 lines.insert(i+1,'The corrected exact capacity enumeration reaches B='+str(near['capacity']['maximum_B'])+' across '+str(near['capacity']['profiles'])+' quotation profiles, below the required210. The independent pre-quotation upper bound is118. This does not exclude a different pack that permits compatible overlaps.')
 i=next(i for i,s in enumerate(lines)if s.startswith('Validation:'))
 lines.insert(i,'Both failed nulls have one free W4 position. Its histogram-required symbol duplicates a fixed neighbor, giving a direct zero-completion certificate in NULL_SLOT_CERTIFICATES; no replacement null or zero-valued control was inserted.')
 i=next(i for i,s in enumerate(lines)if s.startswith('Repairs are'))
 lines.insert(i,'Late descriptive packing-helper repair: a771-specific injection anchor was absent from767, so the independent capacity assertion rejected the unreserved result218 before any source/cipher draw. The failed intermediate is preserved; the corrected767 anchor is asserted to occur exactly once and the entire geometry is re-enumerated. This helper failure has zero primary weight under the frozen rule.')
 return lines
