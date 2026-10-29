import importlib.util,json,pathlib,sys
P=pathlib.Path('results/self_window_complete_screen_20261029'); source=pathlib.Path('results/self_window_encoder_screen_20261029');rows=[json.loads(x) for x in (source/'generated/selected.jsonl').read_text().splitlines()]
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
model=load('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/tc_be3_redteam_20261029/model.py','be3')
a=load('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/marathon12_20261029/independent.py','physical1')
b=load('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon13_20261029/independent.py','physical2')
result=json.loads((P/'generated/producer_roundtrip.json').read_text())
indices=json.loads((P/'generated/validation_selection.json').read_text())['codec'] if len(sys.argv)>1 and sys.argv[1]=='final' else [0,1,128,129,256,257,384,385,512,513,640,641]
for i in indices:
 row=rows[i];p=row['packet'];
 if row['cohort']=='141':
  for plain,cipher in zip(p['pt'],p['S']):assert model.encode(p['key'],plain)==cipher and model.decode(p['key'],cipher)==plain
  result.append({'index':i,'cohort':'141','characters':sum(map(len,p['S'])),'pass':True})
 elif row['cohort'] in ('Q4','TS4'):
  for plain,cipher in zip(p['pt'],p['S']):assert b.physical(p['key'],cipher)[0]==plain and b.physical(p['key'],plain,False)[0]==cipher
 else: assert a.decode(p)==p['pt']
assert len(result)==len(indices) and all(x['pass'] and x['characters']==1027 for x in result)
(P/'ROUNDTRIPS.json').write_text(json.dumps({'pass':True,'packets':result,'methods':'producer codec plus separate physical scatter/location decoder; 141 native independent model'},indent=2)+'\n');print(len(result),'supplied packets roundtrip',flush=True)
