import json,collections,pathlib,hashlib
base=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/canonical_saved_card_census_20261029'); dst=pathlib.Path('results/cohort_v5_stability_20261029')
cohorts=json.loads((base/'COHORT_INVENTORY.json').read_text()); names=['tc_late_onset|confirm|TB3|none','tc_late_onset|confirm|TB6|none','tc_be3_redteam|confirm|TB3|none','tb3_fresh_shape_marginals|fresh|TB3|none','marathon13|screen|Q4|original']
meta={x['cohort']:x for x in cohorts if x['cohort'] in names}; rs=collections.defaultdict(list)
for line in (base/'generated/RESCORED.jsonl').open():
 r=json.loads(line)
 if r['cohort'] in meta:rs[r['cohort']].append(r)
inventory=json.loads((base/'generated/ROW_INVENTORY.json').read_text()); inv={x['uid']:x for x in inventory if x['cohort'] in meta}
paths={'tc_late_onset':'/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated/confirm_packets.jsonl','tc_be3_redteam':'/Users/vycdev/code/NoitaEyePuzzle-lane4/results/tc_be3_redteam_20261029/generated/confirm_packets.jsonl','tb3_fresh_shape_marginals':'/Users/vycdev/code/NoitaEyePuzzle-lane6/results/tb3_fresh_shape_marginals_20261029/generated/main_packets.jsonl','marathon13':'/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon13_20261029/generated/screen_packets.jsonl'}
packets={}
for source,path in paths.items():
 for line in open(path):
  q=json.loads(line)
  for name,m in meta.items():
   if source==m['source'] and q['id']==m['arm'] and q.get('control')==m['control'] and q['trial'] in m['trials']:
    uid=name+'|'+str(q['trial']); assert uid not in packets;packets[uid]=q
inp={}
for line in (base/'generated/census_detector_input.jsonl').open():
 q=json.loads(line)
 if q['uid'] in inv: inp[q['uid']]=q['S']
results={}
for name,m in meta.items():
 r=rs[name];u={x['uid'] for x in r}; assert len(r)==m['n']==len(u);assert {x['trial'] for x in r}==set(m['trials']);assert all(x in packets and x in inv and x in inp for x in u)
 for x in u:
  q=packets[x];i=inv[x];assert q['S']==inp[x];assert q['language']==i['language'];assert str(q['book']['id'])==str(i['book']);assert q['source_hash']==i['producer_source_hash'];assert q['key_hash']==i['producer_key_hash']
 assert dict(collections.Counter(q['language'] for q in (packets[x] for x in u)))==m['languages'];assert dict(collections.Counter(str(packets[x]['book']['id']) for x in u))==m['books']
 results[name]={'packets':len(u),'identity_source_key_ciphertext_match':True,'languages':m['languages'],'books':m['books']}
(dst/'IDENTITY_CHECK.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results,indent=2))
