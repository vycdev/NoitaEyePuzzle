"""Supplement verification of the Stage2 admission proof for committed older core summaries.

No occurrence index is read; only the exact pinned certified core atlas. The universal origin proof covers
all unary/intersection/Hall cores; these exact walks additionally check every
single-glyph fact group listed in the compact1103/1107receipts and the pinned certified1110atlas.
"""
from m92_1120_sources import *
def main():
 clock('stage2_older_core_supplement_before');groups=[]
 x=read(ROOT/'results/marathon89_1103_20261106/CORE_ANATOMY1103.json')
 for r in x['rows']:groups.append((f'1103:{r["packet"]}',[(v['body'],v['offset']) for v in r['facts']]))
 # Both distinct1104Eye core types are literally printed in its committed note.
 groups += [('1104:F3_E3E4',[(4,5),(6,9)]),('1104:F3_E1W4',[(0,1),(7,71)])]
 x=read(ROOT/'results/deckfamily_1107_20261106/CORE_ATLAS1107.json')
 for arm,v in x['arms'].items():
  for r in v['top']:groups.append((f'1107:{arm}',[(p['body_index'],p['position']) for p in r['facts']]))
 x=read(ROOT/'results/ktier_1110_20261106/MINCORE_ATLAS1110.json');full=x['full_atlas'];source=locate(full['path']);assert sha(source)==full['sha256'];atlas=read(source);certified=atlas['certified'];assert len(certified)==x['certified_member_cores']
 assert len({tuple(tuple(v) for v in r['facts']) for r in certified})==x['certified_distinct_fact_types']
 for r in certified:
  assert len({v[2] for v in r['facts']})==1;groups.append(('1110:higherorder',[(v[0],v[1]) for v in r['facts']]))
 rows=[]
 for m in read(R/'PROPOSALS1120.json')['admitted']+['GRAY_JUMP']:
  D=steps(m);reach=[{0}]
  for k in range(140):reach.append({(x+d)%83 for x in reach[-1] for d in D})
  inv=[[chart(m,b).index(x) for x in range(83)] for b in range(9)];rr=[]
  for tag,positions in groups:
   by=collections.defaultdict(list)
   for b,t in positions:by[b].append(t)
   valid=[]
   for x in range(83):
    ok=True
    for b,tt in by.items():
     prev=-1;s=0
     for t in sorted(set(tt)):
      target=x if t<49 else inv[b][x]
      if (target-s)%83 not in reach[t-prev]:ok=False;break
      prev=t;s=target
     if not ok:break
    if ok:valid.append(x)
   assert valid,(m,tag,positions)
   rr.append(dict(source=tag,facts=positions,common_site=valid[0],sites=len(valid)))
  rows.append(dict(model=m,groups=len(rr),all_exact_walks_admit=True,checks=rr))
 write(R/'OLDER_CORE_ADMISSION1120.json',dict(status='PASS',certified1110=19,distinct1110=13,atlas_source=str(source),atlas_pin=full,groups_per_design=len(groups),designs=len(rows),rows=rows,scope='Additional exact single-glyph walk feasibility checks for every group in the compact1103/1107summaries and all19certified1110member cores and both1104Eye core types. The full20141row unary/intersection/Hall atlas is covered by the universal common-early/full-late origin-domain proof, not by selective group sampling. No occurrence index or Eye packet read; the exact pinned1110certified atlas is accessed read-only in lane1. This supplement changes no design, seed, solver or power decision.',full_unary_proof=pin(R/'PROPOSALS1120.json'),supplement_timing='Admission proof completion before FREEZE1120, after the synthetic pilot. No target or recovery-outcome retuning.'))
 clock('stage2_older_core_supplement_complete',groups=len(groups),designs=len(rows));checkpoint('stage2 supplement exact older higher-order core admission walks')
if __name__=='__main__':main()
