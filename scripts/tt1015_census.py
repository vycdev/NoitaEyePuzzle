"""Historical literal baseline and bounded tolerant natural-window census."""
from tt1015_native import *

def baseline():
 clock('stage2_e0_before');t=exact_module();results=[]
 for c in cells():
  rows=loadcell(c);total=t.hash_count(rows);distinct=t.hash_count(rows,distinct=True)
  # Historical cells all have same-passage total zero. Recompute that fact
  # independently; then neither A nor B needs a positional traversal.
  by=collections.defaultdict(list)
  for row in rows:by[row['runo']].append(row)
  same=sum(t.hash_count(rs)for rs in by.values());assert same==0
  got=dict(A=0,B=0,C=total,total=total);expected={k:c['counts'][k]for k in got}
  assert got==expected,(c['cell'],got,expected)
  if c['origin']==1002:assert distinct==c['distinct_cribs_total']
  results.append(dict(cell=c['cell'],origin=c['origin'],A=c['A'],counts=got,distinct=distinct,window_sha256=sha(c['path'])))
  if len(results)%10==0:clock('stage2_e0_progress',cells=len(results))
  write(R/'E0_RECOUNT1015.json',dict(cells=results,complete=len(results)==98,literal_baseline=True))
 clock('stage2_e0_checkpoint',cells=len(results),agreements=len(results))

def census():
 clock('stage3_before');old={x['cell']:x for x in read(R/'E0_RECOUNT1015.json')['cells']};allcells=cells();allcells=allcells[:1]+sorted(allcells[1:],key=lambda x:(x['windows'],x['cell']));start=time.monotonic();out=[]
 # The first historical cell is the required five-minute pilot. Remaining
 # cells are priced from that pilot and attempted smallest first, with exact unfinished cells recorded; menu ordering is separately frozen.
 for c in allcells:
  remain=1800-(time.monotonic()-start)
  if remain<10:break
  rows=loadcell(c);cap=min(300,remain-2);clock('stage3_cell_before',cell=c['cell'],cap_seconds=cap)
  res=run(rows,c['A'],'CENSUS_'+c['cell'],cap=cap)
  row=dict(cell=c['cell'],source=c['source'],representation=c['representation'],origin=c['origin'],A=c['A'],role=c['role'],windows=len(rows),e0=old[c['cell']],e1=res)
  if res['status']=='COMPLETE':
   assert res['total']>=old[c['cell']]['counts']['total'] and res['distinct']>=old[c['cell']]['distinct']
   row.update(newly_compatible=old[c['cell']]['counts']['total']==0 and res['total']>0,new_distinct_cribs=res['distinct']-old[c['cell']]['distinct'])
   es=entries(res,rows,c);p=G/'cell_entries'/f'{c["cell"]}.json';write(p,es);row.update(retained_entries=len(es),entries_path=str(p.relative_to(ROOT)),entries_sha256=sha(p),all_retained_corrections_exact=True)
  out.append(row);write(R/'CENSUS1015.json',dict(cells=out,complete=len(out)==98 and all(x['e1']['status']=='COMPLETE'for x in out),unrun_cells=[x['cell']for x in allcells[len(out):]],budget_seconds=1800,seconds=time.monotonic()-start))
  if len(out)==1:
   cost=time.monotonic()-start;weight=sum(x['windows']for x in allcells)/max(1,c['windows']);pilot=dict(cell=c['cell'],seconds=cost,window_weighted_seconds_estimate=cost*weight,estimate_is_not_guarantee=True,status=res['status']);write(R/'CENSUS_PILOT1015.json',pilot)
  clock('stage3_cell_checkpoint',cell=c['cell'],status=res['status'],seconds=res.get('wall_seconds'),newly_compatible=row.get('newly_compatible'))
 clock('stage3_checkpoint',cells=len(out),complete_cells=sum(x['e1']['status']=='COMPLETE'for x in out),newly_compatible=sum(x.get('newly_compatible',False)for x in out))
if __name__=='__main__':baseline()if '--e0'in sys.argv else census()
