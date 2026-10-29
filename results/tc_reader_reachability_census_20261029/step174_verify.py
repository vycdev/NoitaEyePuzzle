# Post-census independent verification, sealed before execution; no historical codec imports.
import json,pathlib,collections,hashlib,datetime
P=pathlib.Path(__file__).resolve().parent
roots=[pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029'),pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/tc_be3_redteam_20261029')]
rows=[]; sources=[]; allwords=0
for cohort,root in zip((121,141),roots):
 packets=[json.loads(s) for s in (root/'generated/confirm_packets.jsonl').read_text().splitlines() if json.loads(s)['id']=='TB3']
 for i,p in enumerate(packets):
  k=p['key']; read=k['read'];acts=k['actions']; observed=set();actioncells=set();count=0
  for plain,cipher in zip(p['pt'],p['S']):
   # Physical scatter: inverse action sends each old card to its new site.
   state=k['deck'][:]
   for a,y in zip(plain,cipher):
    assert state[read[a]]==y
    bank={state[site]:b for b,site in enumerate(read)};assert bank[y]==a
    scatter=[None]*83
    for destination,source in enumerate(acts[a]):scatter[source]=destination
    after=[None]*83
    for old in range(83):after[scatter[old]]=state[old]
    state=after;count+=1
   if i<8:
    for t,(a,y) in enumerate(zip(plain,cipher)):
     site=read[a]
     for b in reversed(plain[:t]):
      actioncells.add((b,site));site=acts[b][site]
     observed.add(site);assert k['deck'][site]==y
  assert count==1027; allwords+=count
  rows.append({'cohort':cohort,'index':i,'trial':p['trial'],'characters':count,'backward_checked':i<8,'backward_initial_coordinates':len(observed) if i<8 else None,'backward_action_cells':len(actioncells) if i<8 else None})
  sources.append((p['book']['id'],p['book']['start'],p['language']))
prior=json.loads((P/'generated/rows.json').read_text())
for a,b in zip(rows,prior):
 assert a['cohort']==b['cohort'] and a['trial']==b['trial']
 if a['backward_checked']:assert a['backward_initial_coordinates']==b['observed_coordinates']
counts=collections.Counter(sources)
result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'physical_records':len(rows),'characters':allwords,'backward_records':sum(x['backward_checked'] for x in rows),'backward_action_cells_range':[min(x['backward_action_cells'] for x in rows if x['backward_checked']),max(x['backward_action_cells'] for x in rows if x['backward_checked'])], 'book_start_duplicate_groups':sum(v>1 for v in counts.values()),'book_start_duplicate_pairs':sum(v*(v-1)//2 for v in counts.values()),'records':rows}
(P/'generated/independent.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='records'}))
