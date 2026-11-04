"""Separate serialized-packet recount and physical witness replay, not grades."""
from n1x995_common import *
from n1x995_physical_cl import decode as decode_cl
from n1x995_physical_a4 import encrypt as encrypt_a4
from n1x995_models import pull
def parse(p):
 t=iter(p.read_text().split());n,a,b=int(next(t)),int(next(t)),int(next(t));cap=float(next(t));limit,enum,variant,seed,profile=[int(next(t))for _ in range(5)]
 dom=[[int(next(t))for _ in range(int(next(t)))]for _ in range(4)];q=[int(next(t))for _ in range(n)];ct=[];cr=[]
 for _ in range(b):
  length,known=int(next(t)),int(next(t));ct.append([int(next(t))for _ in range(length)]);cr.append([int(next(t))for _ in range(known)])
 assert list(t)==[];return n,a,dom,q,ct,cr
def a4decode(ct,w,q):
 text=[]
 for body in ct:
  pos=q[:];row=[]
  for label in body:
   reader=pos[label];assert reader%3==0 and reader//3<27;letter=reader//3;row.append(letter);p=pull('M61_A4',tuple(w),letter);dest=[p.index(i)for i in range(83)];pos=[dest[i]for i in pos]
  text.append(row)
 assert encrypt_a4('M61_A4',w,q,text)==ct;return text
def main():
 clock('stage6_before_recount');calls=[json.loads(x)for x in(G/'CALLS995.jsonl').read_text().splitlines()];assert len({c['name']for c in calls})==len(calls);groups={};wcount=chars=0
 for c in calls:
  ip=G/'inputs'/(c['name']+'.in');op=G/'outputs'/(c['name']+'.jsonl');assert sha(ip)==c['input_sha256']and sha(op)==c['output_sha256'];rows=[json.loads(x)for x in op.read_text().splitlines()];summary=rows[-1];witnesses=rows[:-1];assert len(witnesses)==summary['keys']==c['keys'];assert summary['status']==c['status']
  n,a,dom,fixed,ct,cr=parse(ip)
  if summary['status']in['EMPTY','EXHAUSTIVE']:assert summary['keywords_finished']==summary['keywords_started']==math.prod(map(len,dom))
  assert summary['keywords_finished']<=summary['keywords_started']
  seen=set();fresh_truth_retained=False
  if c['name'].startswith(('anatomy_','order_','pilot_','long_'))and c['status']in['EMPTY','EXHAUSTIVE']:
   i=int(re.search(r'_p(\d)',c['name'])[1]);ans=read(S981/f'answers/ladder2_{i}.json');assert any(w['keyword']==ans['w']and w['q']==ans['q']for w in witnesses),'Exhaustive development plant omitted truth'
  for w in witnesses:
   k=(tuple(w['keyword']),tuple(w['q']));assert k not in seen;seen.add(k);assert all(v in d for v,d in zip(w['keyword'],dom));assert all(p<0 or w['q'][l]==p for l,p in enumerate(fixed));text=decode_cl(ct,w['keyword'],w['q'],n,a)if c['model']=='CL'else a4decode(ct,w['keyword'],w['q']);assert all(t[:len(p)]==p for t,p in zip(text,cr));wcount+=1;chars+=sum(map(len,text))
   if c['name'].startswith('fresh_')and c['name'].endswith('_plant'):fresh_truth_retained |=text==read(G/'answers'/(c['name'].removesuffix('_plant')+'.json'))['source']['plaintext']
  if c['name'].startswith('fresh_')and c['name'].endswith('_plant')and c['status']in['EMPTY','EXHAUSTIVE']:assert fresh_truth_retained,'FAILED_CONTROL exhaustive fresh plant omitted planted plaintext'
  group=c['name'].split('_')[0];z=groups.setdefault(group,dict(calls=0,witnesses=0,caps=0,wall_seconds=0,cpu_seconds=0));z['calls']+=1;z['witnesses']+=len(witnesses);z['caps']+=summary['status']=='UNKNOWN';z['wall_seconds']+=c['wall_seconds'];z['cpu_seconds']+=c['cpu_seconds']
 seals=0
 for p in sorted(R.glob('*SEAL995.json')):
  if 'INPUT'in p.name:continue
  for entry in read(p)['rows']:
   assert sha(G/'outputs'/(entry['name']+'.jsonl'))==entry['sha256'];seals+=1
 changed=[x['path']for x in read(R/'PINS995.json')['rows']if sha(x['path'])!=x['sha256']];assert not changed
 build=read(R/'BUILD995.json');revision=read(R/'REVISION_BUILD995.json')
 assert sha(G/'engine')==build['binary']and sha(ROOT/'scripts/n1x995_engine.cpp')==build['source']
 assert sha(G/'A4.actions')==build['a4']['sha256']
 assert sha(G/'baseline')==build['baseline_binary_sha256']and sha(ROOT/'scripts/n1x995_baseline.cpp')==build['baseline_source_sha256']
 assert sha(G/'engine_r2')==revision['binary_sha256']and sha(ROOT/'scripts/n1x995_engine_r2.cpp')==revision['source_sha256']
 write(R/'RECOUNT995.json',dict(passed=True,actual_calls=len(calls),witnesses=wcount,physically_reencrypted_characters=chars,output_seal_entries=seals,historical_pins=len(read(R/'PINS995.json')['rows']),changed_pins=changed,groups=groups,solver_wall_minutes=sum(x['wall_seconds']for x in calls)/60,solver_cpu_minutes=sum(x['cpu_seconds']for x in calls)/60,conservative_machine_minutes=elapsed()/60));clock('stage6_recount_complete',calls=len(calls),witnesses=wcount,seals=seals)
if __name__=='__main__':main()
