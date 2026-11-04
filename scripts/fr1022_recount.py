"""Separate file-based recount, independent physical puzzle replay, no search."""
from fr1022_common import *
from fr1022_physical import encrypt,decode

def parse(ip):
 z=Path(ip).read_text().split();N,A,B,base=map(int,z[:4]);ix=10;dom=[]
 for k in range(4):n=int(z[ix]);ix+=1;dom.append(list(map(int,z[ix:ix+n])));ix+=n
 fixed=list(map(int,z[ix:ix+N]));ix+=N;ct=[];crib=[]
 for b in range(B):
  n,c=map(int,z[ix:ix+2]);ix+=2;ct.append(list(map(int,z[ix:ix+n])));ix+=n;crib.append(list(map(int,z[ix:ix+c])));ix+=c
 assert ix==len(z)
 return dict(N=N,A=A,B=B,dom=dom,fixed=fixed,ct=ct,crib=crib,fault=int(z[7]),relation_t=int(z[9]))

def tiny_replay(h,ct,table):
 w=h['w'];buf=table.read_bytes();rs=[0,3];rows=[list(buf[((w[0]*2+w[1])*2+a)*6:((w[0]*2+w[1])*2+a+1)*6])for a in range(2)];out=[]
 for text in h['text']:
  positions=h['q'][:];body=[]
  for a in text:
   body.append(positions.index(rs[a]));inv=[rows[a].index(p)for p in range(6)];positions=[inv[p]for p in positions]
  out.append(body)
 assert out==ct

def main():
 clock('stage5_recount_start');calls=records(G/'CALLS1022.jsonl');assert len({s['name']for s in calls})==len(calls);fullw=chars=tinyw=faults=0;groups=collections.defaultdict(lambda:dict(calls=0,keys=0,caps=0,nodes=0,wall_seconds=0.))
 for s in calls:
  ip=ROOT/s['input'];op=ROOT/s['output'];assert sha(ip)==s['input_sha256']and sha(op)==s['output_sha256'];p=parse(ip);raw=records(op);hs=[h for h in raw if'q'in h];summary=raw[-1];assert summary['hits']==len(hs)==s['hits']and summary['status']==s['status']and summary['exhaustive']==s['exhaustive']
  if s['name'].startswith('S0_'):group='required_replay'
  elif s['name'].startswith('C_'):group='fault_controls'if p['fault']else'controls'
  elif s['name'].startswith('P_'):group='development_pilot'
  elif s['name'].startswith('GATE_'):group='fresh_gate'
  else:group='eye_null'if s['name'].startswith('EYE_n')else'eye'
  g=groups[group];g['calls']+=1;g['keys']+=len(hs);g['caps']+=not s['exhaustive'];g['nodes']+=s['nodes'];g['wall_seconds']+=s['wall_seconds']
  if p['fault']:faults+=1;continue
  for h in hs:
   assert sorted(h['q'])==list(range(p['N']))and all(h['w'][k]in p['dom'][k]for k in range(4));assert all(a<0 or h['q'][y]==a for y,a in enumerate(p['fixed']))
   if p['N']==83:
    assert encrypt('M61_A4',h['w'],h['q'],h['text'],p['A'])==p['ct'];assert decode('M61_A4',h['w'],h['q'],p['ct'],p['A'])==h['text'];fullw+=1;chars+=sum(map(len,h['text']))
   else:tiny_replay(h,p['ct'],G/'tables/reduced_A4.actions');tinyw+=1
   assert all(a<0 or h['text'][b][t]==a for b,row in enumerate(p['crib'])for t,a in enumerate(row))
   for b in range(p['B']):
    for c in range(b+1,p['B']):
     f=next((t for t,(a,z)in enumerate(zip(p['ct'][b],p['ct'][c]))if a!=z),min(len(p['ct'][b]),len(p['ct'][c])))
     assert h['text'][b][:f]==h['text'][c][:f]
     if f<min(len(p['ct'][b]),len(p['ct'][c])):assert h['text'][b][f]!=h['text'][c][f]
 controls=read(R/'CONTROLS1022.json');assert all(z['complete_sets']==12 and z['english_truths']==4 and z['english_negatives']==20 and len(z['faults'])==3 for z in controls['variants']if z['passed'])
 # Recompare all ordered control witnesses from the sealed files independently.
 for v in controls['surviving']:
  for z in next(q['checks']for q in controls['variants']if q['variant']==v):
   name=z['name'];a=[h for h in records(G/'outputs'/f'C_BASE_{name}.jsonl')if'q'in h];b=[h for h in records(G/'outputs'/f'C_{v}_{name}.jsonl')if'q'in h];assert a==b
 gate=None
 if(R/'GATE_RESULT1022.json').exists():
  receipt=read(R/'GATE_RESULT1022.json');rows=read(G/'GATE_ROWS1022.json');jobs=read(G/'GATE_JOBS1022.json');outseal=read(R/'GATE_OUTPUT_SEAL1022.json');assert all(sha(G/'outputs'/f'{s["name"]}.jsonl')==s['sha256']for s in outseal['outputs']);correct=[];neg=[];capped=0
  for i in range(4):
   ans=read(G/'answers'/f'GATE_A30_{i}.json');ct=next(j['ct']for j in jobs if j['tag']==f'p{i}');assert encrypt('M61_A4',ans['w'],ans['q'],ans['text'],30)==ct;fullw+=1;chars+=1027
   hs=[h for s in rows if s['tag']==f'p{i}'for h in records(ROOT/s['output'])if'q'in h];hs.sort(key=lambda h:(h['w'],h['q']));n=sum(a==b for x,y in zip(hs[0]['text'],ans['text'])for a,b in zip(x,y))if hs else 0;correct.append(n)
   neg.extend(s for s in rows if s['plant']==i and(s['tag']!=f'p{i}'or s['index']!=ans['hidden_index']))
  gate=dict(calls=len(rows),correct=correct,positive_passes=sum(n>=1007 for n in correct),negative_calls=len(neg),negative_empty=sum(s['exhaustive']and not s['hits']for s in neg),negative_keys=sum(s['hits']for s in neg),negative_caps=sum(not s['exhaustive']for s in neg),caps=sum(not s['exhaustive']for s in rows))
  passed=len(rows)==252 and gate['positive_passes']>=3 and len(neg)==248 and gate['negative_empty']==248
  assert passed==receipt['passed']and gate['correct']==[x['correct']for x in receipt['grades']]
  gate['passed']=passed
 null_replays=[]
 # Rebuild the stronger 1017 gate nulls and independently certify their law.
 from fr1022_nulls import null904
 from fr1022_null959 import certificate,independent_blocks,generate
 from fr1022_plants import PAIRS
 if(R/'PREPARATION1022.json').exists():
  jobs=read(OG/'GATE_A30_jobs.json')
  for row in read(R/'PREPARATION1022.json')['rows']:
   i=row['plant'];parent=next(j['ct']for j in jobs if j['tag']==f'p{i}')
   for k,c in enumerate(row['nulls']):
    saved=next(j['ct']for j in jobs if j['tag']==f'n{i}_{k}');nul,z=null904(parent,c['seed'],PAIRS);assert nul==saved and z['null_sha256']==c['null_sha256'];cert=certificate(parent,nul,z['permutation'],extra_pairs=PAIRS);assert all(v for key,v in cert['checks'].items()if key not in['labels','nontrivial_change']);null_replays.append(dict(kind='development',seed=c['seed'],same_bytes=True,independent_law=True))
 if(G/'GATE_JOBS1022.json').exists():
  jobs=read(G/'GATE_JOBS1022.json');certs=read(R/'GATE_NULL_CERTIFICATES1022.json')
  for c in certs:
   i,k=c['plant'],c['null'];parent=next(j['ct']for j in jobs if j['tag']==f'p{i}');saved=next(j['ct']for j in jobs if j['tag']==f'n{i}_{k}');nul,z=null904(parent,c['seed'],PAIRS);assert nul==saved and z['null_sha256']==c['null_sha256'];cert=certificate(parent,nul,z['permutation'],extra_pairs=PAIRS);assert all(v for key,v in cert['checks'].items()if key not in['labels','nontrivial_change']);assert set(sum(parent,[]))==set(sum(nul,[]));assert nul[0]==parent[0]and nul[1]==parent[1];null_replays.append(dict(kind='gate',seed=c['seed'],same_bytes=True,independent_law=True))
 if(R/'EYE_NULL_SEAL1022.json').exists():
  f=read(R/'EYE_RUN1022.json');parent=read(OLDROOT/read(OLD/'PINS1017.json')['packet933']['path'])['ciphertext'];ns=read(G/'EYE_NULLS1022.json');certs=read(R/'EYE_NULL_CERTIFICATES1022.json');hits=independent_blocks(parent)
  for n,c in zip(ns,certs):
   x,z=generate(parent,c['seed'],hits=hits);assert x==n and z['label']=='NULL_CERTIFIED';null_replays.append(dict(kind='eye',seed=c['seed'],same_bytes=True,independent_law=True))
 eye=read(R/'EYE_RESULT1022.json')if(R/'EYE_RESULT1022.json').exists()else None
 if eye:
  assert eye['eye_calls']==groups.get('eye',{}).get('calls',0)and eye['null_calls']==groups.get('eye_null',{}).get('calls',0)
  assert not eye['packet_read_for_conditioning']or gate and gate['passed']and eye['null_calls']==1632 and eye['null_caps']==0 and eye['null_keys']==0
 write(R/'RECOUNT1022.json',dict(passed=True,total_calls=len(calls),groups=dict(groups),fullsize_witnesses_physically_replayed=fullw,characters_reencrypted=chars,reduced_witnesses_physically_replayed=tinyw,fault_calls_excluded_from_witness_credit=faults,gate=gate,eye=eye,null_replays=null_replays,all_control_sets_recompared=True));clock('stage5_recount_done',calls=len(calls),fullsize_witnesses=fullw,characters=chars)
if __name__=='__main__':main()
