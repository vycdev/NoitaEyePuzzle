"""Independent receipt recount, including physical re-encryption of every witness."""
from lfnm984_common import *
from lfnm984_physical import replay
def parse(path):
 vals=Path(path).read_text().split();at=0
 def take():
  nonlocal at
  x=int(vals[at]);at+=1;return x
 N=take();A=take();B=take();base=take();cap=float(vals[at]);at+=1
 limit=take();mode=take();fault=take();skip=take();domains=[]
 for _ in range(4):domains.append([take()for _ in range(take())])
 naming=[take()for _ in range(N)];ct=[];crib=[]
 assert(N,A,B,base,cap,limit,mode,fault,skip)==(83,27,9,27,60.0,100000,0,0,-1)
 assert all(d==list(range(27))for d in domains)and naming==[-1]*83
 for _ in range(B):
  n=take();c=take();ct.append([take()for _ in range(n)]);crib.append([take()for _ in range(c)])
 assert at==len(vals)
 return ct,crib,domains
def main(pilot=False):
 clock('stage5_recount_before'if not pilot else'pilot_independent_recount_before');start=time.monotonic()
 calls=[json.loads(s)for s in(G/'calls.jsonl').read_text().splitlines()]
 if(R/'ACCOUNTING_CHECKPOINT984.json').exists():
  checkpoint=read(R/'ACCOUNTING_CHECKPOINT984.json');archive=G/'machine_through_gate_archive.jsonl'
  assert sha(archive)==checkpoint['archive_sha256']
  archived=[json.loads(s)for s in archive.read_text().splitlines()]
  assert sum(r['seconds']for r in archived)==checkpoint['before_seconds']==checkpoint['after_seconds']
  carried=json.loads((G/'machine.jsonl').read_text().splitlines()[0]);assert carried['seconds']==checkpoint['before_seconds']and carried['archive_sha256']==sha(archive)
 if pilot:calls=[s for s in calls if s['name'].startswith(('pilot_','timing_'))]
 byname={s['name']:s for s in calls};assert len(byname)==len(calls);witnesses=characters=0;full_keywords=0
 for s in calls:
  name=s['name'];ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl')
  assert sha(ip)==s['input_sha256']and sha(op)==s['output_sha256'];out=[json.loads(x)for x in op.read_text().splitlines()];summary=out[-1]
  assert summary['hits']==len(out)-1==s['hits']and summary['status']==s['status']
  ct,c,dom=parse(ip);assert math.prod(map(len,dom))==531441
  if s['exhaustive']:assert summary['words']==531441;full_keywords+=531441
  for h in out[:-1]:
   characters+=replay(h['w'],h['q'],h['text'],ct);witnesses+=1
   assert all(b[:len(p)]==p for b,p in zip(h['text'],c))
  assert(s['exhaustive']==(s['status']in['EMPTY','EXHAUSTIVE']))
 for seal in ['PILOT_SEAL.json','TIMING_SEAL.json']+([]if pilot else['GATE_OUTPUT_SEAL984.json','EYE_NULL_OUTPUT_SEAL984.json','EYE_OUTPUT_SEAL984.json']):
  if not(R/seal).exists():continue
  for name,hash_ in read(R/seal)['outputs'].items():assert sha(G/'outputs'/(name+'.jsonl'))==hash_
 table=[]
 for label,letters in [('SHAPE981',225),('SE',223),('SW',211)]:
  recovery=0
  for i in range(4):
   name=f'pilot_{label}_{i}_plant';s=byname[name];out=[json.loads(x)for x in(G/'outputs'/(name+'.jsonl')).read_text().splitlines()][:-1]
   truth=read(OLD/'generated/answers'/f'ladder1_{i}.json')['source']['plaintext'];recovery+=s['exhaustive']and len(out)==1 and out[0]['text']==truth
  controls=[s for n,s in byname.items()if n.startswith('pilot_'+label+'_')and not n.endswith('_plant')]
  table.append(dict(shape=label,letters=letters,recoveries=int(recovery),wrong_keys=sum(s['hits']for s in controls if s['name'].endswith('_wrong')),null_keys=sum(s['hits']for s in controls if s['name'].endswith('_null')),control_caps=sum(not s['exhaustive']for s in controls),truth_caps=sum(not s['exhaustive']for n,s in byname.items()if n.startswith('pilot_'+label+'_')and n.endswith('_plant'))))
 assert table==read(R/'PILOT984.json')['table']
 timing=[s for s in calls if s['name'].startswith('timing_')];assert len(timing)==100 and all(s['status']=='EMPTY'for s in timing)
 times=[s['wall_seconds']for s in timing];published=read(R/'WRONG_MENU_TIMING.json');assert times==published['seconds']and abs(sum(times)/100-published['mean'])<1e-12
 gate_result=None;eye_result=None;plantcharacters=0
 if not pilot and(R/'GATE_OUTPUT_SEAL984.json').exists():
  assert(R/'GATE_INPUT_SEAL984.json').exists();f=read(R/'FREEZE984.json');rr=read(R/'GATE984_RESULT.json');m=menus()['A27_real'];grades=[]
  for i in range(4):
   ans=read(G/'answers'/f'gate_{i}.json');packet=read(G/'inputs'/f'gate_{i}.json');ct=packet['ciphertext'];hidden=random.Random(984100000+i).randrange(2000);assert hidden==ans['hidden_index']
   sample=list(range(2000))if f['menu_size']==2000 else sorted(random.Random(984120000+i).sample([x for x in range(2000)if x!=hidden],499)+[hidden]);assert sample==packet['menu_indices']
   assert sha(G/'answers'/f'gate_{i}.json')==read(R/'GATE_INPUT_SEAL984.json')['records'][i]['answer_sha256']
   pt=ans['text'];validate_framing(pt);assert all(pt[b][s:s+n]==pt[c][t:t+n]for b,s,c,t,n in ans['pairs'])and len(ans['pairs'])==18
   book=(G/'books'/f'A27_{ans["book"]}.txt').read_text();cr=crib(m[hidden],f['shape'])
   for b,row in enumerate(pt):
    for j,a in enumerate(row):
     origin=ans['origins'][str(ans['ids'][OFF[b]+j])]
     expected=ABC.index(book[origin['offset']])if origin['kind']=='book'else cr[origin['body']][origin['position']]
     assert a==expected
   plantcharacters+=replay(ans['w'],ans['q'],pt,ct)
   right=byname[f'gate_p{i}_m{hidden:04d}'];out=[json.loads(x)for x in(G/'outputs'/(right['name']+'.jsonl')).read_text().splitlines()][:-1];out.sort(key=lambda x:(x['w'],x['q']))
   correct=[sum(x==y for b,c in zip(h['text'],pt)for x,y in zip(b,c))for h in out]
   wrong=[byname[f'gate_p{i}_m{x:04d}']for x in sample if x!=hidden];null=[]
   for j in range(2):
    q=read(G/'inputs'/f'gate_null_{i}_{j}.json');expected=sorted(random.Random(984210000+4*i+j).sample([x for x in range(2000)if x!=hidden],250)+[hidden]);assert q['menu_indices']==expected
    null.extend(byname[f'gate_n{i}_{j}_m{x:04d}']for x in expected)
   unique=right['exhaustive']and len(out)==1 and out[0]['unseen']==0
   recovered=bool(out)and right['exhaustive']and correct[0]>=1007 and(not unique or correct[0]==1027)and all(s['status']=='EMPTY'for s in wrong+null)
   g=rr['rows'][i];assert correct==g['correct']and unique==g['unique_key']and recovered==g['recovery']
   assert sum(s['hits']for s in wrong)==g['wrong_keys']and sum(s['hits']for s in null)==g['null_keys']
   assert sum(not s['exhaustive']for s in wrong+null+[right])==g['caps'];grades.append(recovered)
  assert len(read(R/'GATE_CALL_INDEX984.json'))==4*f['menu_size']+8*251==rr['calls']
  assert sum(grades)==rr['recoveries'];assert rr['passed']==(sum(grades)>=3 and rr['control_keys']==rr['caps']==0);gate_result=rr
 if not pilot and(R/'EYE984_RESULT.json').exists():
  er=read(R/'EYE984_RESULT.json');index=read(R/'EYE_CALL_INDEX984.json');nindex=read(R/'EYE_NULL_CALL_INDEX984.json')
  assert len(index)==2200 and len(nindex)==2000
  assert[x['menu_index']for x in index if x['tag']=='eye_real']==list(range(2000))
  assert[x['menu_index']for x in index if x['tag']=='eye_decoy']==list(range(200))
  for i in range(4):assert[x['menu_index']for x in nindex if x['tag']==f'eye_n{i}']==sorted(random.Random(984910000+i).sample(range(2000),500))
  real=sum(byname[x['name']]['hits']for x in index if x['tag']=='eye_real');decoy=sum(byname[x['name']]['hits']for x in index if x['tag']=='eye_decoy');null=sum(byname[x['name']]['hits']for x in nindex);caps=sum(not byname[x['name']]['exhaustive']for x in index+nindex)
  label='EYE_LOOSE'if decoy or null else'EYE_PARTIAL'if caps else'EYE_CANDIDATE'if real else'EYE_EMPTY'
  assert(real,decoy,null,caps,label)==(er['real_keys'],er['decoy_keys'],er['null_keys'],er['caps'],er['label']);eye_result=er
 result=dict(pass_recount=True,calls=len(calls),exhaustive=sum(s['exhaustive']for s in calls),caps=sum(not s['exhaustive']for s in calls),nominal_keywords_in_exhaustive_calls=full_keywords,witnesses=witnesses,witness_characters=characters,planted_characters=plantcharacters,pilot=table,wrong_menu_mean=sum(times)/100,gate=gate_result,eye=eye_result)
 write(R/('PILOT_RECOUNT984.json'if pilot else'RECOUNT984.json'),result);charge('pilot_recount'if pilot else'final_recount',time.monotonic()-start);clock('pilot_independent_recount_checkpoint'if pilot else'stage5_recount_checkpoint',calls=len(calls),witnesses=witnesses)
if __name__=='__main__':main('--pilot'in sys.argv)
