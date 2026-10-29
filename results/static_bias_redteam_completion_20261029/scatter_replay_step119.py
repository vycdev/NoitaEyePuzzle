import json,pathlib,sys
p=pathlib.Path('results/static_bias_redteam_completion_20261029');sys.path.insert(0,str(p));from study_step119 import scatter
base=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/static_label_bias_20261029/generated');out=[]
for fn,ident,rg in [('confirm_packets.jsonl','Hb-m20-L3',range(105200000,105200016)),('pilot_packets.jsonl','BASE-m20',range(105020000,105020008))]:
 for line in (base/fn).open():
  q=json.loads(line)
  if q['id']==ident and q['trial'] in rg:out.append({'trial':q['trial'],'scatter_roundtrip':[scatter(q['key'],s,q['strength']) for s in q['S']]==q['pt']})
(p/'SCATTER_REPLAY.json').write_text(json.dumps(out,indent=2)+'\n');print(len(out),sum(x['scatter_roundtrip'] for x in out))
