"""Separate file-based recount: independent physical replay, no puzzle search."""
from fl1024_common import *
from fl1024_controls import parse
from fl1024_physical import encrypt,decode
from fl1024_oracle import oracle,sig

def tiny_replay(h,p):
 buf=(G/'tables/reduced_A4.actions').read_bytes();u,v=h['w'][:2];actions=[list(buf[((u*2+v)*2+a)*6:((u*2+v)*2+a+1)*6])for a in range(2)];out=[]
 for text in h['text']:
  positions=h['q'][:];body=[]
  for a in text:
   body.append(positions.index(3*a));inv=[actions[a].index(j)for j in range(6)];positions=[inv[j]for j in positions]
  out.append(body)
 assert out==p['ct']

def main():
 clock('stage5_recount_start');calls=records(G/'CALLS1024.jsonl');assert len({s['name']for s in calls})==len(calls);groups=collections.defaultdict(lambda:dict(calls=0,keys=0,caps=0,nodes=0,wall_seconds=0.));full=tiny=chars=faults=0
 for s in calls:
  ip=ROOT/s['input'];op=ROOT/s['output'];assert sha(ip)==s['input_sha256']and sha(op)==s['output_sha256'];p=parse(ip);raw=records(op);summary=raw[-1];hs=[h for h in raw if'q'in h];assert summary['hits']==len(hs)==s['hits']and summary['status']==s['status']and summary['exhaustive']==s['exhaustive']
  kind='fault_controls'if p['fault']in[1,4,5]else'anatomy_truth_supplied'if s['name'].startswith('AN_')else'io_replay'if s['name'].startswith('IO_')else'controls'if s['name'].startswith('C_')else'pilot'if s['name'].startswith('P_')else'gate'if s['name'].startswith('GATE_')else'eye_null'if s['name'].startswith('EYE_n')else'eye'
  z=groups[kind];z['calls']+=1;z['keys']+=len(hs);z['caps']+=s['status']=='UNKNOWN';z['nodes']+=s['nodes'];z['wall_seconds']+=s['wall_seconds']
  if p['fault']in[1,4]:faults+=1;continue
  for h in hs:
   assert sorted(h['q'])==list(range(p['N']))and all(h['w'][k]in p['domains'][k]for k in range(4));assert all(v<0 or h['q'][y]==v for y,v in enumerate(p['fixed']))
   if p['N']==83:
    assert encrypt('M61_A4',h['w'],h['q'],h['text'],p['A'])==p['ct'];assert decode('M61_A4',h['w'],h['q'],p['ct'],p['A'])==h['text'];full+=1;chars+=sum(map(len,h['text']))
   else:tiny_replay(h,p);tiny+=1
   assert all(a<0 or h['text'][b][t]==a for b,r in enumerate(p['crib'])for t,a in enumerate(r))
   for b in range(p['B']):
    for c in range(b+1,p['B']):
     f=next((t for t,(a,z)in enumerate(zip(p['ct'][b],p['ct'][c]))if a!=z),min(len(p['ct'][b]),len(p['ct'][c])));assert h['text'][b][:f]==h['text'][c][:f]
     if f<min(len(p['ct'][b]),len(p['ct'][c])):assert h['text'][b][f]!=h['text'][c][f]
 # Recompute the independent finite oracle and compare actual complete files.
 buf=(G/'tables/reduced_A4.actions').read_bytes();actions={(u,v,0,0):[list(buf[((u*2+v)*2+a)*6:((u*2+v)*2+a+1)*6])for a in range(2)]for u in range(2)for v in range(2)}
 for i in range(12):
  name=f'TINY{i:02}';p=parse(G/'inputs'/f'C_{name}.in');truth=oracle(p['ct'],p['crib'],actions)
  for v in ['BASE','J','L','S']:
   op=G/'outputs'/f'C_{v}_{name}.jsonl';raw=records(op);assert raw[-1]['exhaustive']and{sig(h)for h in raw if'q'in h}==truth
 c=read(R/'CONTROLS1024.json');assert c['surviving']==['S'];s=next(v for v in c['variants']if v['variant']=='S');assert s['complete_sets']==12 and s['english_truths']==4 and s['finnish_negatives']==20 and len(s['faults'])==3
 # Re-evaluate the sealed development truth results without another search.
 pilot=read(R/'PILOT1024.json');from fl1024_pilot import hard_jobs,answer_for
 for j in hard_jobs():
  ans=answer_for(j)
  for row in [r for r in pilot['rows']if r['book']==j['id']]:
   op=G/'outputs'/f'{row["name"]}.jsonl';seal=read(G/f'SEAL_{row["name"]}.json');assert sha(op)==seal['output_sha256'];hs=[h for h in records(op)if'q'in h];truth=[h for h in hs if h['text']==ans['text']];assert bool(truth)==row['truth']
   assert row['first_truth_seconds']==min((h['seconds_at_emit']for h in truth),default=None)
 gatecheck=None
 if (R/'GATE_RESULT1024.json').exists()and(G/'GATE_ROWS1024.json').exists():
  g=read(R/'GATE_RESULT1024.json');rr=read(G/'GATE_ROWS1024.json');jobs=read(G/'GATE_JOBS1024.json');seal=read(R/'GATE_OUTPUT_SEAL1024.json');assert all(sha(G/'outputs'/f'{z["name"]}.jsonl')==z['sha256']for z in seal['outputs']);correct=[];negs=[];owners=[]
  from fl1024_certificate import certificate as cert
  for i in range(4):
   ans=read(G/'answers'/f'GATE_A30_{i}.json');ct=next(j['ct']for j in jobs if j['tag']==f'p{i}');assert encrypt('M61_A4',ans['w'],ans['q'],ans['text'],30)==ct;full+=1;chars+=1027
   hs=[h for row in rr if row['tag']==f'p{i}'for h in records(ROOT/row['output'])if'q'in h];hs.sort(key=lambda h:(h['w'],h['q']));c=cert(hs[0],ans,ct,30)if hs else None;correct.append(c['correct']if c else 0);owners.append(bool(c and c['certified']and c['correct']>=1007));assert bool(c and c['certified']and c['correct']>=1007)==g['grades'][i]['passed']
   negs.extend(row for row in rr if row['plant']==i and(row['tag']!=f'p{i}'or row['index']!=ans['hidden_index']))
  passed=len(rr)==252 and sum(owners)>=3 and len(negs)==248 and all(row['status']=='EMPTY'and row['exhaustive']for row in negs);assert passed==g['passed']
  gatecheck=dict(passed=passed,calls=len(rr),correct=correct,negative_calls=len(negs),negative_empty=sum(row['status']=='EMPTY'and row['exhaustive']for row in negs),caps=sum(not row['exhaustive']for row in rr))
  # Independently rebuild/certify every generated matched gate null.
  from fl1024_nulls import null904
  from fl1024_null959 import certificate as nullcert
  from fl1024_plants import PAIRS
  for c in read(R/'GATE_NULL_CERTIFICATES1024.json'):
   i,k=c['plant'],c['null'];parent=next(j['ct']for j in jobs if j['tag']==f'p{i}');saved=next(j['ct']for j in jobs if j['tag']==f'n{i}_{k}');n,z=null904(parent,c['seed'],PAIRS);assert n==saved and z['null_sha256']==c['null_sha256'];cc=nullcert(parent,n,z['permutation'],extra_pairs=PAIRS);assert all(v for key,v in cc['checks'].items()if key not in ['labels','nontrivial_change'])
write(R/'RECOUNT1024.json',dict(passed=True,total_native_calls=len(calls),groups=dict(groups),fullsize_witnesses_physically_replayed=full,reduced_witnesses_physically_replayed=tiny,characters_reencrypted=chars,fault_answer_changes_excluded=faults,gate=gatecheck,complete_oracle_cases=12,no_search_rerun=True));clock('stage5_recount_done',calls=len(calls),full_witnesses=full,characters=chars)
if __name__=='__main__':main()
