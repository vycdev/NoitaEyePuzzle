from rsync997_common import *
from rsync997_sources import fetch

def main():
 d=read(R/'GATE_SOURCES997.json');write(R/'GATE_SOURCES_INITIAL997.json',d);inv=read(R/'SOURCE_INVENTORY997.json');hs=set(inv['excluded_hashes'])
 for row in d['rows']:
  for k in['raw_sha256','normalized_sha256','collapsed_sha256']:
   if k in row:hs.add(row[k])
 plan=read(R/'GATE_SOURCE_SUPPLEMENT_PLAN997.json')
 for bid in plan['candidate_order']:
  try:
   row=fetch('A30',bid);assert not hs.intersection({row[k]for k in['raw_sha256','normalized_sha256','collapsed_sha256']}),'SOURCE_HASH_COLLISION'
   d['chosen']['A30'].append(bid);d['rows'].append(row);hs.update(row[k]for k in['raw_sha256','normalized_sha256','collapsed_sha256'])
  except Exception as e:d['rows'].append(dict(book=bid,alphabet='A30',rejected=str(e),source_supplement=True))
  clock('fresh_FI_supplement_checkpoint',book=bid,chosen=len(d['chosen']['A30']))
  write(R/'GATE_SOURCES997.json',d)
  if len(d['chosen']['A30'])==4:break
 assert len(d['chosen']['A30'])==4
 d.update(complete=True,inventory_sha256=sha(R/'SOURCE_INVENTORY997.json'),plan_sha256=sha(R/'GATE_SOURCE_PLAN997.json'),supplement_plan_sha256=sha(R/'GATE_SOURCE_SUPPLEMENT_PLAN997.json'),metadata_only_selection=True)
 write(R/'GATE_SOURCES997.json',d)
if __name__=='__main__':stage('stage3_public_source_supplement',main)
