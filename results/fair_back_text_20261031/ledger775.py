"""Lane1 delivery only: opaque pending-row fold and existing map-node update."""
from base775 import *
def update(origin_commit):
 clock('delivery_ledger_before',delivery=True);assert read(D/'VALIDATION.json')['passed'];final=read(D/'FINAL_LABEL.json');assert final['label']=='BX_K0'
 path=ROOT/'notes/IDEAS.md';raw=path.read_bytes();before=hashlib.sha256(raw).hexdigest();folded=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  content=p.read_bytes();raw+=b'\n\n'+content+b'\n';folded.append(dict(path=str(p.relative_to(ROOT)),bytes=len(content),sha256=hashlib.sha256(content).hexdigest(),origin=origin_commit));p.unlink()
 summary=('The Eye messages remain unreadable.\n'
 'Today I tested whether removing one extra text constraint helps a delayed model match their repeated groups.\n'
 'The corrected model still made oversized groups and lost the frozen small-group comparison to the instant model.\n'
 'Saved simulations show that accidental overlaps can reconnect the groups even after the forced constant run is removed.\n'
 'The comparison depends on assumed text matches and permits no key search on the real messages.\n').encode()
 first,separator,rest=raw.partition(b'\n\n');assert separator;raw=summary+b'\n'+rest
 marker=b'<!-- fair-back-text step775 -->'
 if marker not in raw:
  block='''\n\n<!-- fair-back-text step775 -->
## Step775 — fair BACK3X text

|Date / Tier / ID|Hypothesis and test|Result and numerical scope|
|---|---|---|
|2026-10-31 /Tier1 /775-source|Spare only W4/E5−2[67,102) from BACK3; unchanged759 feasibility, global no24 rejection before cipher.|UNCLEAR;ROOT_CONFIRMED252/256;settled floorR368/J113/M12,no forced W4@63–66run;8192 admitted trials after100whole-trial drops;all sources checked.|
|2026-10-31 /Tier1 /775-fair|Frozen paired CMm5 census, R63_BX against own-dial K0 and matched own null; no Eye fit.|UNCLEAR;BX_K0;CMm5 R63_BX14/8192,K0_W126/8192,K0_F140/8192,K0_BX0/4096,W218/4096,null0/8192;pairedK0_F1>BX p=.0002677177514;GIANT_STAYS,RUN_UNCHANGED,COST_NONE;zero recovery credit;[report](FAIR_BACK_TEXT_20261031.md).|
|2026-10-31 /Tier1 /775-step|One exposed0/3 first-hold event on explicit insertion and replacement companions,1024trials/machine/condition.|UNCLEAR;INDEL_SEPARATES,zero weight;insertionR6/TWIN/K0=815/772/0;replacement3K0/R6=232/0, replacement4=100/0. Direction depends on edit assumption;no family odds or Eye run.|
'''
  raw+=block.encode()
 path.write_bytes(raw);assert not list((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'))
 old=read(D/'PENDING_FOLD.json')if(D/'PENDING_FOLD.json').exists()else dict(folds=[]);old['folds'].append(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),origin=origin_commit,files=folded,ledger_before=before,ledger_after=sha(path)));old['all_pending_folded']=True;old['opaque_contents_preserved']=True;save('PENDING_FOLD.json',old)
 mp=ROOT/'data/research-map.json';data=read(mp);node=next(n for n in data['nodes']if n['id']=='stateful');statement=' Step775 fair BACK3X text: fresh CMm5 counts14/8192 for R_6_3 versus40/8192 for K0_F1 give BX_K0 (pairedp=.000267718). Giants remain68.01% versus44.92% on unchangedW2;RUN_UNCHANGED,COST_NONE. This is a conditional synthetic source/detector comparison, not recovery or a family exclusion.'
 if 'Step775 fair BACK3X text:'not in node['observed']:node['observed']+=statement
 limit=' Step775 BACK, the spared window, merged card, n5 and RUN5 are post hoc to exposed Eye geometry; no key bits, recovery-gate credit or Eye-run permission follow.'
 if 'Step775 BACK,'not in node['limits']:node['limits']+=limit
 node['next']='For the frozen BACK3X comparison, trace which accidental passage overhangs create giant classes on saved packets. Keep stopped recovery searches stopped until new owner direction.'
 for p,label in [('notes/FAIR_BACK_TEXT_20261031.md','Step775 fair BACK3X full paired census and limits'),('results/fair_back_text_20261031/FINAL_LABEL.json','Frozen BX_K0 verdict and zero-weight auxiliary labels')]:
  if not any(e['path']==p for e in node['evidence']):node['evidence'].append(dict(path=p,label=label))
 mp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n');save('MAP_UPDATE.json',dict(node='stateful',new_node=False,route_status_unchanged=node['status'],no_scoreboard_change=True,evidence_added='notes/FAIR_BACK_TEXT_20261031.md'));checkpoint('delivery_ledger',folded=len(folded));return dict(folded=len(folded),node='stateful')
