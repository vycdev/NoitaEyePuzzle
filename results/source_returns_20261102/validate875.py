"""Saved-packet independent observer and full-table reconstruction."""
from common875 import *
from stage1_875 import stream
from pipeline875 import recount_packet
from decoder875 import decode
import decision875 as DEC
def run():
 clock('close_validation_before');start=time.monotonic();power=read(D/'POWER.json');stages=['pilot']+(['anatomy','laws'] if power['pass'] else []);results={};parents={};keys={}
 for stage in stages:
  folder=G/stage;checked=collections.Counter();counts=collections.Counter();corners=collections.Counter();balanced=collections.defaultdict(collections.Counter);rows=[]
  for name in ['packets.jsonl','null_packets.jsonl']:
   if not (folder/name).exists():continue
   for p in stream(folder/name):
    r=p['row'];c=r['cell'];counts[c]+=1;rows.append(r)
    assert r['packet_hash']==digest(p['S'])
    if r['parent_hash'] is None:
     assert r['source_hash']==digest(p['pt']);parents[(stage,c,r['index'])]=r['packet_hash']
     for plain,cipher in zip(p['pt'],p['S']):assert decode(cipher,p['key'])==(plain,0)
     if c.startswith('REAL__'):keys[(r['machine'],r['index'])]=digest(p['key'])
     if stage=='laws':assert digest(p['key'])==keys[(r['machine'],r['index'])],'law/REAL keys not paired'
    else:
     parent=parents[(stage,c.removesuffix('_NULL'),r['index'])];assert r['parent_hash']==parent and r['null_law']==r['law']
    if r['index']<16 or r['CMm5']:
     recount_packet(p);checked[c]+=1;balanced[c][r['language']]+=r['index']<16;corners[c]+=bool(r['CMm5'])
  assert all(balanced[c]==dict(en=8,fi=8) for c in counts),(stage,balanced)
  saved=list(stream(folder/'rows.jsonl'));assert canon(rows)==canon(saved),'packet/row reconstruction differs'
  if stage=='laws':rows+=list(stream(G/'anatomy/rows.jsonl'))
  table=DEC.reduce(rows,dict(complete=True,powered=stage!='pilot',faults=[]));original=read(D/(stage.upper()+'.json'));assert canon(table)==canon(original),'verdict/table reconstruction differs'
  results[stage]=dict(rows=dict(counts),separate_recounts=dict(checked),all_CMm5_corners=dict(corners),first16_balanced={c:dict(v) for c,v in balanced.items()},table_sha256=digest(table),table_equal=True,decode_every_physical_packet=True)
 # Rebuild16 balanced literal source/null rows per selected census cell.
 from law875 import structural_null
 from counter875 import shape,decorate,tie_bins_independent
 import census875 as CS
 selected_sources={};frames=read(D/'FRAMES.json');revisions=read(D/'REVISION_SELECTION.json')
 for group in ['stage1','revision']:
  paths=[G/'stage1/sources.jsonl'] if group=='stage1' else [G/'revision'/(ident+'.sources.jsonl') for ident in revisions.values()]
  rows_paths=[G/'stage1/rows.jsonl'] if group=='stage1' else [G/'revision'/(ident+'.jsonl') for ident in revisions.values()]
  wanted={(r['setting'],r['index']):r for path in rows_paths for r in stream(path) if r['index']<16}
  for path in paths:
   for s in stream(path):
    if s['index']>=16:continue
    ident=s['setting'];parts=[(ident,s['pt'])]
    if s['law']!='PROSE':parts.append((ident+'_NULL',structural_null(s,s['trial'])['pt']))
    for cell,pt in parts:
     r=wanted[cell,s['index']];wins=CS.literal_windows(pt,True);sh=shape(wins);assert all(sh[k]==r[k] for k in sh);assert tie_bins_independent(pt)==r['tie_bins'];selected_sources[cell]=selected_sources.get(cell,0)+1
 assert all(n==16 for n in selected_sources.values())
 from protocol875 import RW,RD,FORCED
 census=read(D/'REVISION_CENSUS.json');selection_scores={};source_tables={}
 for ordinal,spec in enumerate(RW+RD):
  ident=spec['id'];rs=list(stream(G/'revision'/(ident+'.jsonl')));z=census[ident]
  for half in ['selection','confirmation']:
   rr=[r for r in rs if r['setting']==ident and r['half']==half]
   for name in ['MAPW','NO_CONF','NO_RJ','CORE']:
    assert all(r[name]==card_from_row(r,name) for r in rr)
    assert sum(r[name] for r in rr)==z[half][name]
   assert len(rr)==z[half]['n']==1024
  rr=[r for r in rs if r['setting']==ident+'_NULL' and r['half']=='confirmation'];assert sum(r['MAPW'] for r in rr)==z['null_confirmation']['MAPW']
  ss=list(stream(G/'revision'/(ident+'.sources.jsonl')));proposals=sum(s['trial']-(875300000+ordinal*10000000+s['index']*1000)+1 for s in ss);assert proposals==z['rejection']['proposals']
  rr=[r for r in rs if r['setting']==ident and r['half']=='selection'];means=[sum(r['tie_bins'][j] for r in rr)/len(rr) for j in range(5)];chi=sum((x-y)**2/y for x,y in zip(means,FORCED));selection_scores[ident]=(sum(r['MAPW'] for r in rr),-chi)
  source_tables[ident]=digest({k:z[k] for k in ['selection','confirmation','null_confirmation','rejection']})
 for law in ['RW','RD']:
  ids=sorted(s['id'] for s in RW+RD if s['law']==law);assert max(ids,key=lambda x:(*selection_scores[x],-ids.index(x)))==revisions[law]
 write(D/'VALIDATION.json',dict(status='PASS',stages=results,literal_source_cells=selected_sources,source_table_rebuild=source_tables,selection_rebuilt_from_selection_only=True,seconds=time.monotonic()-start,independence='Prior separately written inverse-location decoder and occurrence-boundary/BFS/oriented-cycle observer copied read-only into owned files; one author, no blind-human independence claim.'))
 allrows=list(stream(G/'pilot/rows.jsonl')) if not power['pass'] else list(stream(G/'anatomy/rows.jsonl'))+list(stream(G/'laws/rows.jsonl'))
 z=DEC.reduce(allrows,dict(complete=True,powered=power['pass'],faults=[]));write(D/'FINAL.json',z);(D/'FINAL_TABLES.md').write_text(DEC.render(z));checkpoint('close_validation_complete',seconds=time.monotonic()-start,label=z['label'],anatomy=z['anatomy']['label'])
def card_from_row(r,name):
 from counter875 import card
 return card(r,conf=name not in ['NO_CONF','CORE'],rj=name not in ['NO_RJ','CORE'])
if __name__=='__main__':run()
