"""Test informed reuse against hand traces and independent location codec."""
import hashlib,itertools,json,datetime
from pathlib import Path
from atlas import Atlas
P=Path(__file__).parent
p=Path('/Users/vycdev/code/NoitaEyePuzzle/results/marathon16_20261029/generated/hand_packets.jsonl')
raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='fe524073431efc130a7b886f535efd6a6c2a912d9d3a1fdab74f76b0bda927a4'
hand={}
for q in map(json.loads,raw.splitlines()):
 if q['id'] in ('AC3','DC3'):
  e=Atlas(q['key'],214000000);out,states,_=e.gather(q['input'],trace=True)
  assert out==q['output'] and states==q['states'] and e.scatter(out,True)==q['input'];hand[q['id']]=len(states)
assert hand=={'AC3':48,'DC3':48}
roundtrips=decks=actions=0
for model in ('AC3','DC3'):
 key={'id':model,'trial':258000010,'deck':[2,4,0,1,3],'read':[0,2]};e=Atlas(key,258000000)
 for seq in itertools.product(range(2),repeat=8):
  c,_,_=e.gather(seq);assert e.scatter(seq)==c and e.scatter(c,True)==list(seq) and all(x!=y for x,y in zip(c,c[1:]));roundtrips+=1
 for deck in itertools.permutations(range(5)):
  seq=[0,1,1,0,1,0,0,1,1,1,0,0]
  a,_,_=e.gather(seq,deck=deck,h=[0,1,0]);b,_,_=e.gather(seq,deck=key['deck'],h=[1,0,1]);f={};rev={}
  for x,y in zip(a[3:],b[3:]):assert f.setdefault(x,y)==y and rev.setdefault(y,x)==x
  decks+=1
 for tag,u in e.maps.items():
  a=tag[-1]
  assert sorted(u)==list(range(5)) and key['read'][a] not in [u[r] for r in key['read']];actions+=1
receipt={'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'hand_ticks':hand,'tiny_roundtrips':roundtrips,'deck_covariance':decks,'ejecting_actions':actions,'physical_primitive_sha256':hashlib.sha256((P/'atlas.py').read_bytes()).hexdigest()}
(P/'CODEC_CHECK.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
