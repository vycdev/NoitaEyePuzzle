from rsync997_common import *
from rsync997_sources import fetch

def main():
 inv=read(R/'SOURCE_INVENTORY997.json');ids=set(inv['excluded_ids']);hs=set(inv['excluded_hashes']);main=read(R/'GATE_SOURCES997.json')
 for row in main['rows']+read(R/'GATE_FB_SOURCES997.json')['rows']:
  ids.add(row['book'])
  for k in['raw_sha256','normalized_sha256','collapsed_sha256']:
   if k in row:hs.add(row[k])
 ids.update([4980,2917,11940,13593]);fi=read(R/'GATE_SOURCE_SUPPLEMENT_PLAN997.json')['candidate_order']
 candidates={'A27':[b for b in range(71501,71651)if b not in ids],'A30':[b for b in fi if b not in ids]}
 write(R/'GATE_LOWER_SOURCE_PLAN997.json',dict(before_plants=True,candidates=candidates,selection='First4 per needed alphabet >=100000 normalized characters. Disjoint IDs and raw/exact/collapsed hashes from original506-manifest inventory PLUS every main-gate source/rejected book. No ciphertext or scores used.',main_sources_sha256=sha(R/'GATE_SOURCES997.json'),fallback_sources_sha256=sha(R/'GATE_FB_SOURCES997.json'),inventory_sha256=sha(R/'SOURCE_INVENTORY997.json')))
 chosen={};rows=[]
 for alpha in ['A27','A30']:
  chosen[alpha]=[]
  for bid in candidates[alpha]:
   try:
    row=fetch(alpha,bid,100000);assert not hs.intersection({row[k]for k in['raw_sha256','normalized_sha256','collapsed_sha256']}),'SOURCE_HASH_COLLISION'
    chosen[alpha].append(bid);rows.append(row);hs.update(row[k]for k in['raw_sha256','normalized_sha256','collapsed_sha256'])
   except Exception as e:rows.append(dict(book=bid,alphabet=alpha,rejected=str(e)))
   write(R/'GATE_LOWER_SOURCES997.json',dict(chosen=chosen,rows=rows,complete=False));clock('lower_fresh_source',alphabet=alpha,book=bid,chosen=len(chosen[alpha]))
   if len(chosen[alpha])==4:break
  assert len(chosen[alpha])==4,('SOURCE_CANDIDATES_EXHAUSTED',alpha)
 write(R/'GATE_LOWER_SOURCES997.json',dict(chosen=chosen,rows=rows,complete=True,plan_sha256=sha(R/'GATE_LOWER_SOURCE_PLAN997.json'),metadata_only_selection=True))
if __name__=='__main__':stage('stage3_lower_fresh_sources',main)
