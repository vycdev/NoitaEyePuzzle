import json,collections,pathlib
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';base=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030/generated/main')
hist=collections.defaultdict(collections.Counter)
with (base/'rows.jsonl').open() as f:
 for line in f:
  r=json.loads(line)
  for scope in ('all',r['language']):
   hist[(r['id'],scope,'all')][r['max_offsets']]+=1
   if r['group_corner']:hist[(r['id'],scope,'corner')][r['max_offsets']]+=1
ids=set(json.load(open(D/'VALIDATION.json'))['slow_distinct_trials']);n=0
with (base/'packets.jsonl').open() as f,(base/'rows.jsonl').open() as g:
 for pl,rl in zip(f,g):
  p=json.loads(pl);r=json.loads(rl)
  if p['trial'] not in ids:break
  sets=collections.defaultdict(set)
  for h in p['H']:sets[h['i'],h['j']].add(h['offset'])
  assert max(map(len,sets.values()),default=0)==r['max_offsets'];n+=1
assert n==80
v={'status':'PASS','scope':'Saved max-offset field, report only; independently rebuilt from passage alignments on the 80-audit-packet sample. It is never a corner or threshold criterion.','sample_rebuilt':n,'histograms':{'/'.join(k):dict(sorted(c.items())) for k,c in sorted(hist.items())}}
(D/'OFFSETS.json').write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')
