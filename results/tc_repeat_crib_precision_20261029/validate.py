import json,pathlib,sys,importlib.util
from spec_detector import detect,graph
P=pathlib.Path('results/tc_repeat_crib_precision_20261029'); stage=sys.argv[1]; gs=json.loads((P/'generated'/(stage+'_graphs.json')).read_text()); rows=[]; n={}
spec=importlib.util.spec_from_file_location('independent','/Users/vycdev/code/NoitaEyePuzzle-lane2/results/two_class_deck_20261029/independent.py'); mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
with (P/'generated'/(stage+'_packets.jsonl')).open() as f:
 for d,g in zip(map(json.loads,f),gs):
  k=d['key']; assert all(k['actions'][a][p]!=k['read'][a] for a in range(len(k['read'])) for p in k['read'])
  assert d['doubles']==0 and all(x['guards']==0 for x in d['trace']) and d['roundtrip_characters']==1027
  arm=(d['id'],d['level']); n[arm]=n.get(arm,0)+1
  if n[arm]<=8:
   h=detect(d['S']); expected=[(x['i'],x['j'],x['start'],x['other_start'],x['length'],tuple(map(tuple,x['arrows']))) for x in d['H']]; assert sorted(h)==sorted(expected)
   assert mod.decode(d)==d['pt']; gg=graph(list(map(len,d['S'])),h); assert json.loads(json.dumps(gg))==g['graph']
   rows.append({'trial':d['trial'],'id':d['id'],'level':d['level'],'independent_detector_graph_physical_decode':'PASS'})
(P/(stage.upper()+'_VALIDATION.json')).write_text(json.dumps({'all_packets_universal_no_double_guard_and_roundtrip':sum(n.values()),'independent_first_eight_per_arm':rows},indent=2)+'\n')
