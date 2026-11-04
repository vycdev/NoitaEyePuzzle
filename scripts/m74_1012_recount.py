"""Separate saved-record audit; no search consumer or campaign imports."""
from m74_1012_common import *
from m74_1012_physical import encrypt,decode

def parse(p):
 vals=list(map(float,p.read_text().split()));it=iter(vals)
 def integer():
  v=next(it);assert v.is_integer();return int(v)
 N,A,B,base=[integer()for _ in range(4)];cap=next(it);limit,mode,fault,skip=[integer()for _ in range(4)]
 domains=[]
 for _ in range(4):n=integer();domains.append([integer()for _ in range(n)])
 q=[integer()for _ in range(83)];ct=[];crib=[]
 for _ in range(B):
  n,c=integer(),integer();ct.append([integer()for _ in range(n)]);crib.append([integer()for _ in range(c)])
 assert list(it)==[]
 assert N==83 and B==9 and base==A and A in[27,30]and limit==1000 and(mode,fault,skip)==(0,0,-1)
 assert domains==[list(range(A)),list(range(A)),[0],[0]]and q==[-1]*83
 assert list(map(len,ct))==L and list(map(len,crib))==SHAPE
 return A,cap,ct,crib

def main():
 clock('stage5_recount_before')
 calls=[json.loads(s)for s in(G/'CALLS1012.jsonl').read_text().splitlines()];names=[x['name']for x in calls];assert len(set(names))==len(names)
 totals=collections.Counter();byA={27:collections.Counter(),30:collections.Counter()};fullw=0;fullchars=0
 for c in calls:
  name=c['name'];assert name.startswith('POWER_'),'Unexpected actual/null/gate call'
  ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');assert sha(ip)==c['input_sha256']and sha(op)==c['output_sha256']
  A,cap,ct,crib=parse(ip);assert A==c['A']and cap==c['cap'];rows=[json.loads(s)for s in op.read_text().splitlines()];s=rows[-1];hs=rows[:-1]
  for k in s:assert c[k]==s[k]
  assert s['hits']==len(hs)
  if s['exhaustive']:assert s['words']==A*A
  if name.endswith('_r2'):
   prior=next(x for x in calls if x['name']==name[:-3]+'_r1');assert prior['status']=='UNKNOWN'and cap==600
  else:assert cap==60
  for h in hs:
   assert len(h['w'])==4 and 0<=h['w'][0]<A and 0<=h['w'][1]<A and h['w'][2:]==[0,0]
   assert sorted(h['q'])==list(range(83));assert list(map(len,h['text']))==L
   assert encrypt('M61_A4',h['w'],h['q'],h['text'],A)==ct
   assert decode('M61_A4',h['w'],h['q'],ct,A)==h['text']
   assert all(t[:len(k)]==k for t,k in zip(h['text'],crib));fullw+=1;fullchars+=1027
  totals['physical_calls']+=1;totals['keys']+=len(hs);totals['caps']+=not s['exhaustive'];totals['native_seconds']+=s['seconds'];totals['worker_wall_seconds']+=c['wall_seconds']
  byA[A]['physical_calls']+=1;byA[A]['keys']+=len(hs);byA[A]['caps']+=not s['exhaustive']
  byA[A]['wrong_calls']+=c['kind']!='real' or not hs
 for f in R.glob('POWER_OUTPUT_SEAL_*_1012.json'):
  seal=read(f);assert digest(seal['outputs'])==seal['digest']
  for x in seal['outputs']:assert sha(G/'outputs'/(x['name']+'.jsonl'))==x['sha256']
 for f in R.glob('POWER_INPUT_SEAL_*_1012.json'):
  for c in read(f)['plants']:
   assert sha(G/'inputs'/(c['name']+'.json'))==c['input_sha256'];assert sha(G/'answers'/(c['name']+'.json'))==c['answer_sha256']
   ans=read(G/'answers'/(c['name']+'.json'));ct=read(G/'inputs'/(c['name']+'.json'))['ct']
   assert encrypt('M61_A4',ans['w'],ans['q'],ans['text'],ans['A'])==ct
   cs=[x for x in calls if x['name'].startswith(c['name']+'_real_')and x['entry']==ans['truth_entry']];selected=[]
   for row in cs:selected +=[json.loads(s)for s in(G/'outputs'/(row['name']+'.jsonl')).read_text().splitlines()][:-1]
   assert selected and selected[0]['text']==ans['text']
 # Replay and random-letter mask evidence live outside the campaign call stream.
 A,cap,ct,crib=parse(G/'inputs/STAGE0_REPLAY.in');replayrows=[json.loads(s)for s in(G/'outputs/STAGE0_REPLAY.jsonl').read_text().splitlines()]
 for h in replayrows[:-1]:assert encrypt('M61_A4',h['w'],h['q'],h['text'],A)==ct
 mask_chars=0
 for h in read(G/'SKELETON_WITNESSES1012.json'):
  assert encrypt('M61_A4',h['w'],h['q'],h['text'],h['A'])==h['ct'];mask_chars+=sum(map(len,h['text']))
 # Counters and witness identities agree with all power grades, independently.
 power=read(R/'POWER1012.json');assert power['complete']and len(power['families'])==16
 assert sum(g['finished_logical_calls']for g in power['families'])==sum(n.endswith('_r1')for n in names)
 totals['logical_calls']=sum(n.endswith('_r1')for n in names)
 totals['unresolved_caps']=sum(not next((x for x in calls if x['name']==n[:-3]+'_r2'),next(x for x in calls if x['name']==n))['exhaustive']for n in names if n.endswith('_r1'))
 assert all(g['passed']for g in power['families'])
 pin=read(R/'PINS1012.json')
 for name,v in pin['files'].items():assert sha(Path(name)if name.startswith('/')else ROOT/name)==v['sha256']
 write(R/'RECOUNT1012.json',dict(passed=True,scope='separate saved-input parser and physical card replay; no engine/campaign import',campaign=dict(totals),per_alphabet={str(a):dict(v)for a,v in byA.items()},pilot_witnesses=fullw,pilot_reencrypted_characters=fullchars,historical_replay_witnesses=len(replayrows)-1,historical_reencrypted_characters=1027*(len(replayrows)-1),mask_witness_packets=4,mask_reencrypted_characters=mask_chars,owner_gate_calls=0,owner_gates=0,eye_calls=0,eye_keys=0,eye_caps=0,eye_parent_null_calls=0,eye_parent_null_keys=0,eye_parent_null_caps=0,all_returned_witnesses_reencrypted=True,pins_preserved=True))
 clock('stage5_recount_pass',calls=len(calls),keys=fullw)
if __name__=='__main__':main()
