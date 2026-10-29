import sys,json,hashlib
from pathlib import Path
from codec220 import run,returns
base=Path('/Users/vycdev/code/NoitaEyePuzzle-lane13/results/ts_frame_capability_valid_screen_20261029')
p=base/'generated/attempt209/pilot_packets.jsonl'; assert hashlib.sha256(p.read_bytes()).hexdigest()=='513f7b611a796a1dcdd4e963ba2a53fc5fe2b604f805f3f10a963dfb285ee802'
protocol=json.loads((base/'PREPARED_PROTOCOL.json').read_text()); trials=protocol['pilot_trials'][:8]; found=[]
with p.open() as f:
 for line in f:
  q=json.loads(line)
  if q['trial'] not in trials or q['h'] not in (2,4) or q['control']: continue
  k=dict(q['key'],U=q['key']['actions']);
  for pt,c,tr in zip(q['pt'],q['S'],q['trace']):
   out,g=run(pt,k,q['h']); assert out==c and g==tr['guards']; assert run(c,k,q['h'],True)==(pt,g)
  assert sum(returns(q['S']))==q['values']['S2'],(q['trial'],q['h'],sum(returns(q['S'])),q['values']['S2'])
  found.append((q['trial'],q['h'],q['language']))
assert len(found)==16 and len({x[0] for x in found})==8
print(json.dumps({'authenticated_sha256':'513f7b611a796a1dcdd4e963ba2a53fc5fe2b604f805f3f10a963dfb285ee802','replay':found,'characters':16*1027}))
