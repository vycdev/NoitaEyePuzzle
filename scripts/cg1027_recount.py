"""Independent recount from immutable serialized calls and physical card moves."""
from cg1027_common import *
def main():
 clock('stage4_recount_start');
 for f in read(R/'PINS1027.json')['files']:assert sha(f['path'])==f['sha256']
 for f in read(R/'BUILD1027.json')['files']:assert sha(f['path'])==f['sha256']
 for r in read(R/'CONTROLS1027.json')['reduced']:
  hs=[json.loads(t)for t in Path(r['call']['output']['path']).read_text().splitlines()][:-1];assert hashlib.sha256(repr(sorted(keyset(hs))).encode()).hexdigest()==r['set_sha256']
 for f in [read(R/'PINS1027.json')['replay']['input'],read(R/'PINS1027.json')['replay']['output'],read(R/'EXPOSED_1X_REPLAY1027.json')['input'],read(R/'EXPOSED_1X_REPLAY1027.json')['output']]:assert sha(f['path'])==f['sha256']
 calls=[json.loads(s)for s in (G/'CALLS1027.jsonl').read_text().splitlines()];names=set();witnesses=characters=0;normal_witnesses=0;fault_rows=0;rows=[]
 for c in calls:
  assert c['name']not in names;names.add(c['name']);ip=Path(c['input']['path']);op=Path(c['output']['path']);assert sha(ip)==c['input']['sha256']and sha(op)==c['output']['sha256'];p=historical(ip);out=[json.loads(s)for s in op.read_text().splitlines()];s=out[-1]
  for k,v in s.items():assert c[k]==v,(c['name'],k)
  assert len(out)-1==s['hits'];fault=bool(p['fault'])
  if fault:fault_rows+=1
  for h in out[:-1]:
   assert sorted(h['q'])==list(range(p['n']))
   text=decode(p['ct'],h['w'],h['q'],p['n'],p['a']);assert text==h['text'];assert all(x[:len(y)]==y for x,y in zip(text,p['cr']));witnesses+=1;characters+=sum(map(len,text));normal_witnesses+=not fault
  if s['exhaustive']and not p['fault']:assert s['words']==math.prod(map(len,p['dom']))
  rows.append(dict(name=c['name'],hits=s['hits'],exhaustive=s['exhaustive'],nodes=s['nodes'],keywords=s['words'],seconds=c['wall_seconds']))
 pilot=read(R/'PILOT_OUTPUT_SEAL1027.json');assert len(pilot['rows'])==18
 grades=read(R/'PILOT1027.json');dev=power=0;neg=0
 for r in pilot['rows']:
  c=next(c for c in calls if c['name']==r['name']);assert c==r['summary'];p=read(G/(r['name']+'_packet.json'));hs=[json.loads(x)for x in Path(c['output']['path']).read_text().splitlines()][:-1]
  if r['kind']in ['development','positive']:
   a=read(H981/f'answers/ladder2_{r["plant"]}.json')if r['kind']=='development'else read(G/f'answers/power{r["plant"]}.json');truth=a['source']['plaintext']if r['kind']=='development'else a['text'];exact=any(decode(p['ct'],h['w'],h['q'])==truth for h in hs)
   if r['kind']=='development':dev+=exact
   else:power+=exact
   # Independently replay every planted answer, including capped positive inputs.
   assert encrypt(truth,a['w'],a['q'])==p['ct']
  else:neg+=1;assert not hs
 assert dev==grades['development_recoveries']and power==grades['power_recoveries']and neg==12
 extra_witnesses=extra_characters=0
 for packet,output in [(H981/'inputs/whole0.in',read(R/'PINS1027.json')['replay']['output']['path']),(H981/'inputs/ladder2_3_plant.in',read(R/'EXPOSED_1X_REPLAY1027.json')['output']['path'])]:
  p=historical(packet)
  for h in [json.loads(t)for t in Path(output).read_text().splitlines()][:-1]:
   text=decode(p['ct'],h['keyword'],h['q']);assert all(x[:len(y)]==y for x,y in zip(text,p['cr']));extra_witnesses+=1;extra_characters+=sum(map(len,text))
 root=read(R/'ROOT_CENSUS1027.json');rootcalls=read(root['calls']['path']);assert root['status']=='PASS'and sha(root['calls']['path'])==root['calls']['sha256']
 for r in rootcalls:
  assert sha(r['input']['path'])==r['input']['sha256']and sha(r['output']['path'])==r['output']['sha256'];p=historical(r['input']['path']);out=[json.loads(t)for t in Path(r['output']['path']).read_text().splitlines()];assert len(out)==1 and out[0]==r['summary']and out[0]['words']==math.prod(map(len,p['dom']))and out[0]['language_evaluations']==0 and out[0]['hits']==0
  if r['kind']=='control':assert r['surviving_keywords']==r['independent_physical_count']
 write(G/'RECOUNT_CALLS1027.json',rows)
 write(R/'RECOUNT1027.json',dict(status='PASS',calls=len(calls),separate992_calls=2,root_census_calls=len(rootcalls),root_census_wall_seconds=sum(r['wall_seconds']for r in rootcalls),native_calls_including_992=len(calls)+2+len(rootcalls),all_witnesses_including_992=witnesses+extra_witnesses,all_characters_including_992=characters+extra_characters,witnesses=witnesses,reencrypted_characters=characters,planted_answer_replay_characters=6*1027,development_exact=dev,power_exact=power,negative_calls=neg,exhaustive=sum(c['exhaustive']for c in calls),caps=sum(c['status']=='UNKNOWN'for c in calls),witness_limits=sum(c['status']=='WITNESS_LIMIT'for c in calls),fault_calls=fault_rows,serial_solver_wall_seconds=sum(c['wall_seconds']for c in calls),call_recount=pin(G/'RECOUNT_CALLS1027.json'),stage0_replay='Two separately pinned 992 historical replays:2054 characters',eye_calls=0,null_eye_calls=0))
 clock('stage4_recount_complete',calls=len(calls),witnesses=witnesses,characters=characters)
if __name__=='__main__':main()
