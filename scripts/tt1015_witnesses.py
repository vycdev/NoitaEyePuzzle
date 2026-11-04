"""Exact positive witnesses from repeated contiguous natural starts.

This enumerates a certified subset; it never substitutes a lower bound for a
complete positional or distinct-crib count. No Eye data is read.
"""
from tt1015_native import *

def main():
 clock('stage3_witness_before');stats=[];ex=exact_module();counts={x['cell']:x for x in read(R/'CENSUS1015.json')['cells']}
 for c in cells():
  rows=loadcell(c);by=collections.defaultdict(list);cls,members=layout(c['A']);seen=set();out=[]
  for r in rows:
   if len(r['text'])>=30:by[(r['runo'],tuple(cls[x]for x in r['text'][:2]))].append(r)
  for group in by.values():
   for s in group:
    for t in group:
     cs,ct=cls[s['text'][2]],cls[t['text'][2]]
     if cs==ct and len(cs)<2:continue
     rs=[s,s,s,t,t,t,t,t,t];strings=[r['text'][:n]for r,n in zip(rs,SHAPE)];sig=tuple(strings)
     if sig in seen:continue
     corrected=solve(strings,c['A'])
     if corrected is None:continue
     assert exact(corrected)and ex.valid(corrected)
     seen.add(sig);out.append(dict(id=c['cell']+':WITNESS:'+str(s['line'])+':'+str(t['line']),source=c['source'],representation=c['representation'],origin=c['origin'],cell=c['cell'],A=c['A'],tier='B',lines=[r['line']for r in rs],runos=[r['runo']for r in rs],prefixes=strings,corrected=corrected,new_raw_crib=not exact(strings),positive_subset=True,correction_certificate='independent shared-span oracle plus certified1010literal tree'))
     if len(out)>=1000:break
    if len(out)>=1000:break
   if len(out)>=1000:break
  if counts[c['cell']]['e1']['status']=='COMPLETE':assert len(out)<=counts[c['cell']]['e1']['B'],c['cell']
  p=G/'witness_entries'/f'{c["cell"]}.json';write(p,out)
  stats.append(dict(cell=c['cell'],A=c['A'],origin=c['origin'],source=c['source'],representation=c['representation'],tierB_positional_lower_bound=len(out),distinct_crib_lower_bound=len(out),new_distinct_lower_bound=sum(x['new_raw_crib']for x in out),compatible_proven=bool(out),entries_path=str(p.relative_to(ROOT)),entries_sha256=sha(p),not_a_complete_count=True))
  if len(stats)%10==0:clock('stage3_witness_progress',cells=len(stats))
 write(R/'POSITIVE_WITNESSES1015.json',dict(cells=stats,complete=len(stats)==98,all_retained_corrected_tuples_pass_literal1010=True,rule='up to1000distinct two-start tierBraw tuples/cell; no full census or tierAabsence credit'))
 clock('stage3_witness_checkpoint',cells=len(stats),compatible=sum(x['compatible_proven']for x in stats),retained=sum(x['distinct_crib_lower_bound']for x in stats))
if __name__=='__main__':main()
