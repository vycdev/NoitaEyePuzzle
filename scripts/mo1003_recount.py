"""Separate serialized-packet recount using independent physical card moves."""
from mo1003_common import *
from mo1003_physical_cl import encrypt as cl_encrypt,decode as cl_decode
from mo1003_physical_a30 import encrypt as a4_encrypt
from mo1003_physical_a4 import encrypt as a27_encrypt

def unpack(path,fmt):
 tok=iter(Path(path).read_text().split());N,A,B=[int(next(tok))for _ in range(3)]
 if fmt=='981':base=int(next(tok));cap=float(next(tok));limit,enum,fault,skip=[int(next(tok))for _ in range(4)]
 elif fmt=='995':cap=float(next(tok));limit,enum,variant,seed,profile=[int(next(tok))for _ in range(5)]
 else:raise ValueError(fmt)
 domains=[[int(next(tok))for _ in range(int(next(tok)))]for _ in range(4)];fixed=[int(next(tok))for _ in range(N)];ct=[];crib=[]
 for _ in range(B):
  n,c=int(next(tok)),int(next(tok));ct.append([int(next(tok))for _ in range(n)]);crib.append([int(next(tok))for _ in range(c)])
 tail=[int(s)for s in tok];pairs=[]
 if tail:
  anchor,start,end,count=tail[:4];assert len(tail)==4+5*count;pairs=[tail[4+5*i:9+5*i]for i in range(count)]
 return N,A,domains,fixed,ct,crib,pairs

def main():
 clock('stage6_recount_begin');calls=[json.loads(s)for s in (R/'CALLS1003.jsonl').read_text().splitlines()];seen=set();characters=witnesses=0;statuses=collections.Counter();model_calls=collections.Counter();all_seals=[]
 for row in calls:
  name=row['name'];assert name not in seen;seen.add(name);ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');assert sha(ip)==row['input_sha256']and sha(op)==row['output_sha256']
  stream=[json.loads(s)for s in op.read_text().splitlines()];summary=stream[-1];hs=stream[:-1]
  for k in ['status','nodes','seconds']:assert summary[k]==row[k]
  assert len(hs)==summary.get('hits',summary.get('keys'))
  N,A,domains,fixed,ct,crib,pairs=unpack(ip,row['format']);is_a4=name=='replay991_gate0'or'_whole_A'in name
  model_calls['A4'if is_a4 else'CL']+=1;statuses[row['status']]+=1
  if summary.get('exhaustive'):assert summary['words']==math.prod(map(len,domains))
  for h in hs:
   w=h.get('w',h.get('keyword'));q=h['q'];assert len(w)==4 and all(a in d for a,d in zip(w,domains));assert sorted(q)==list(range(N))
   assert all(p<0 or p==v for p,v in zip(fixed,q))
   text=h.get('text')
   if text is None:assert not is_a4;text=cl_decode(ct,w,q,N,A)
   if is_a4:assert (a27_encrypt('M61_A4',w,q,text)if A==27 else a4_encrypt('M61_A4',w,q,text,A))==ct
   else:assert cl_encrypt(text,w,q,N,A)==ct
   assert all(p[:len(c)]==c for p,c in zip(text,crib))
   assert all(text[b][s:s+n]==text[c][t:t+n]for b,s,c,t,n in pairs)
   characters+=sum(map(len,text));witnesses+=1
  all_seals.append(dict(name=name,input_sha256=sha(ip),output_sha256=sha(op),witnesses=len(hs)))
 # Failed launch preserved: it produced neither a numerical call nor a witness.
 orphans=[]
 for p in (G/'outputs').glob('*.jsonl'):
  if p.stem not in seen:
   assert p.stat().st_size==0,('UNACCOUNTED_OUTPUT',p)
   causes={'control0_reference':'failed launcher before reference binary existed','predicate0_reference':'reference rejected N5/A2, outside its supported3A<=N chart'}
   assert p.stem in causes,('UNKNOWN_FAILED_ATTEMPT',p)
   orphans.append(dict(name=p.stem,bytes=0,classification=causes[p.stem]))
 pins=read(R/'PINS1003.json')['rows']
 for p in pins:assert sha(p['path'])==p['sha256'],('CHANGED_HISTORICAL_PIN',p['path'])
 pilot=read(R/'PILOT1003.json');freeze=read(R/'PILOT_FREEZE1003.json');assert sha(ROOT/'scripts/mo1003_engine.cpp')==freeze['engine_source_sha256']and sha(G/'engine')==freeze['engine_sha256']
 for p in read(R/'PILOT_OUTPUT_SEAL1003.json')['rows']:assert sha(G/'outputs'/(p['name']+'.jsonl'))==p['sha256']
 exact=0
 for grade in pilot['rows']:
  row=next(r for r in calls if r['name']==f"pilot_middle_p{grade['plant']}");assert grade['nodes']==row['nodes']
  assert grade['stage_nodes']==row['stage_nodes']and grade['reset_connections']==row['reset_connections']
  assert grade['v3_nodes_over_middle']==grade['v3_nodes']/max(1,grade['nodes']);exact+=bool(grade['middle_opens'])
 decision=read(R/'STAGE_DECISION1003.json');assert decision['gate_plants']==decision['eye_parent_nulls']==decision['eye_runs']==0
 assert pilot['label']=='MIDDLE_SAME_WALL'and exact==0
 write(R/'OUTPUT_SEAL1003.json',dict(rows=all_seals,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 write(R/'RECOUNT1003.json',dict(passed=True,calls=len(calls),statuses=dict(statuses),models=dict(model_calls),witnesses=witnesses,physical_characters=characters,historical_pins=len(pins),failed_launches=orphans,all_output_seals=True,pilot_label=pilot['label'],gate_plants=0,eye_runs=0,eye_input_read_or_hash=False,scope='Independent physical moves and serialized packet parsing; same executor, no independent human blinding.'))
 clock('stage6_recount_complete',calls=len(calls),witnesses=witnesses,characters=characters)
if __name__=='__main__':main()
