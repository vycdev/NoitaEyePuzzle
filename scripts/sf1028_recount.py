"""Independent physical recount of this puzzle run; never makes search calls."""
from sf1028_common import *
from sf1028_menu import parse
from sf1028_physical import encrypt,decode

def holds(text,p):
 if any(v>=0 and text[b][t]!=v for b,row in enumerate(p['known'])for t,v in enumerate(row)):return False
 if p['fault']!=7:
  for b,t,c,u,n in p['ties']:
   if any(text[b][t+k]!=text[c][u+k]for k in range(n)):return False
 if p['fault']!=8:
  for b,t,c,u,n in p['unequal_fields']:
   if all(text[b][t+k]==text[c][u+k]for k in range(n)):return False
 return True

def sig(h):return(tuple(h['w']),tuple(h['q']),tuple(map(tuple,h['text'])))
def tiny_decode(w,q,ct):
 buf=(G/'tables/reduced_A4.actions').read_bytes();u,v=w[:2];pulls=[list(buf[((u*2+v)*2+a)*6:((u*2+v)*2+a+1)*6])for a in range(2)];forward=[[P.index(p)for p in range(6)]for P in pulls];texts=[]
 for body in ct:
  positions=list(q);text=[]
  for label in body:
   site=positions[label]
   if site not in [0,3]:return None
   a=site//3;text.append(a);positions=[forward[a][p]for p in positions]
  texts.append(text)
 return texts

def main():
 clock('stage4_recount_start');rows=records(G/'CALLS1028.jsonl');assert len({r['name']for r in rows})==len(rows);groups=collections.defaultdict(lambda:dict(calls=0,keys=0,caps=0,wall_seconds=0.,cpu_seconds=0.,nodes=0));full=tiny=characters=0
 for row in rows:
  ip=ROOT/row['input'];op=ROOT/row['output'];assert sha(ip)==row['input_sha256']and sha(op)==row['output_sha256'];p=parse(ip);raw=records(op);hs=[h for h in raw if 'q'in h];assert raw[-1]['hits']==row['hits']==len(hs)and raw[-1]['exhaustive']==row['exhaustive'];assert len({sig(h)for h in hs})==len(hs)
  name=row['name'];kind='replay'if name=='REPLAY1026'else'fault'if p['fault']else'finite_complete_sets'if p['N']==6 else'exposed_truth'if name.startswith('C_')else'pilot'if name.startswith('P_')else'gate'if name.startswith('GATE_')else'eye_null'if '_n'in name else'eye';g=groups[kind];g['calls']+=1;g['keys']+=len(hs);g['caps']+=not row['exhaustive'];g['wall_seconds']+=row['wall_seconds'];g['cpu_seconds']+=row['cpu_seconds'];g['nodes']+=row['nodes']
  for h in hs:
   assert sorted(h['q'])==list(range(p['N']))and all(h['w'][k]in p['domains'][k]for k in range(4))
   if p['N']==83:
    assert encrypt('M61_A4',h['w'],h['q'],h['text'],p['A'])==p['ct'];assert decode('M61_A4',h['w'],h['q'],p['ct'],p['A'])==h['text'];full+=1
   else:assert tiny_decode(h['w'],h['q'],p['ct'])==h['text'];tiny+=1
   assert holds(h['text'],p);characters+=sum(map(len,h['text']))
 # Reconstruct each tiny set without importing the selection oracle.
 checks=[];faultchecks=[];suite=read(R/'CONTROL_SUITE1028.json')
 for case in suite['cases']:
  index=case['i'];p=parse(G/'inputs'/f'C_TINY{index:02}.in');rawset=[]
  for u,v in itertools.product(range(2),repeat=2):
   w=(u,v,0,0)
   for q in itertools.permutations(range(6)):
    text=tiny_decode(w,q,p['ct'])
    if text is not None:rawset.append((w,q,tuple(map(tuple,text))))
  expected={x for x in rawset if holds(x[2],p)};raw=records(G/'outputs'/f'C_TINY{index:02}.jsonl');got={sig(h)for h in raw if 'q'in h};assert raw[-1]['exhaustive']and got==expected and digest(sorted(expected))==case['set_sha256'];checks.append(dict(i=index,keys=len(expected),set_sha256=digest(sorted(expected))))
  for fault in case['sensitive_faults']:
   p2=dict(p,fault=fault);fault_expected=set()if fault==4 else{x for x in rawset if holds(x[2],p2)};raw2=records(G/'outputs'/f'C_FAULT{fault}_TINY{index:02}.jsonl');actual={sig(h)for h in raw2 if 'q'in h};assert raw2[-1]['exhaustive']and actual==fault_expected and actual!=expected;faultchecks.append(dict(i=index,fault=fault,correct_keys=len(expected),fault_keys=len(actual),sensitivity_independently_confirmed=True))
 preserved=[]
 for row in read(R/'PINS1028.json')['files']:
  p=Path(row['path']);p=p if p.is_absolute()else ROOT/p;assert sha(p)==row['sha256'],p;preserved.append(dict(path=row['path'],sha256=row['sha256'],unchanged=True))
 m=read(ROOT/'results/skeleton_fields_1026_20261104/MENUS1026.json');assert sha(G/'engine')==m['binary_sha256']
 for row in m['menus']:assert sha(G/Path(row['path']).name)==row['sha256']and sha(ROOT/row['path'])==row['sha256']
 # Check aggregate task receipts against independent file counts.
 pilot=read(R/'PILOT1028.json');assert pilot['calls']==groups.get('pilot',{}).get('calls',0)
 for arm in pilot['arms']:
  rr=[r for r in rows if r['name'].startswith(f'P_A{arm["A"]}_{arm["rung"]}_')];assert len(rr)==arm['positive_calls']+arm['negative_calls'];assert sum(r['hits']for r in rr)==sum(x['keys']for x in arm['keys_per_call'])
 plants=[]
 for path in sorted((G/'answers').glob('*.json')):
  ans=read(path);A=ans['A'];ct=encrypt('M61_A4',ans['w'],ans['q'],ans['text'],A);assert decode('M61_A4',ans['w'],ans['q'],ct,A)==ans['text'];assert sum(map(len,ct))==1027;plants.append(dict(name=path.name,A=A,characters=1027,answer_sha256=sha(path),ciphertext_sha256=digest(ct)))
 write(R/'RECOUNT1028.json',dict(passed=True,total_native_calls=len(rows),groups=dict(groups),fullsize_native_witnesses_replayed=full,reduced_native_witnesses_replayed=tiny,native_witness_characters=characters,plant_answer_replays=len(plants),plant_answer_characters=1027*len(plants),plants=plants,complete_oracle_sets=checks,faults=faultchecks,sensitive_packets={str(f):sum(x['fault']==f for x in faultchecks)for f in [4,7,8]},pilot_calls=groups.get('pilot',{}).get('calls',0),gate_calls=groups.get('gate',{}).get('calls',0),eye_calls=groups.get('eye',{}).get('calls',0),eye_null_calls=groups.get('eye_null',{}).get('calls',0),no_search_rerun=True))
 write(R/'PRESERVATION1028.json',dict(passed=True,input_boundary_compliance=False,input_scope_deviation='INPUT_SCOPE_DEVIATION1028.json',files=preserved,production_consumer_and_menus_unchanged=True,shared_files_not_edited=True));clock('stage4_recount_done',calls=len(rows),full=full,tiny=tiny,characters=characters)
if __name__=='__main__':main()
