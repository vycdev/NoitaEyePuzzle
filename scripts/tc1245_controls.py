"""Prior exact fixtures, fresh physical checks, and finite puzzle censuses."""
from tc1245_model import *
def call(tag,p,cap=30):
 clock('call_'+tag);p=dict(p,cap=cap);ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json');assert not op.exists(),('DUPLICATE_OUTPUT',tag);write(ip,p);tick=time.monotonic()
 log=G/'outputs'/(tag+'.log')
 with log.open('w') as f:
  env=os.environ.copy();env['TC1245_CASE_STARTED_MONO']=str(tick);env['TC1245_ROOT']=str(ROOT);child=subprocess.Popen([PY,'-B','scripts/tc1245_sat.py',str(ip),str(op)],stdout=f,stderr=subprocess.STDOUT,env=env);event('CHILDREN1245',dict(tag=tag,event='launch',pid=child.pid,cap=cap));write(G/'own_child.json',dict(pid=child.pid,tag=tag));
  try:rc=child.wait(timeout=cap+20)
  except subprocess.TimeoutExpired:child.terminate();rc=child.wait(timeout=10)
  event('CHILDREN1245',dict(tag=tag,event='reap',pid=child.pid,returncode=rc))
 assert rc==0 and op.exists(),(tag,rc,log.read_text()[-3000:]);out=read(op)
 for key in out['keys']:verify(p,key)
 row=dict(tag=tag,input=pin(ip),output=pin(op),status=out['status'],reason=out['reason'],keys=len(out['keys']),seconds=out['seconds'],wall=time.monotonic()-tick,progress=out['progress']);dump('CALL_'+tag,row);return out,row
def expected(p):
 n=p['n'];a=p['a'];assert a==2;ans=set()
 for per in itertools.permutations(range(n)):
  T=[list(range(n)),list(per)]
  if not legal(T,n,a,2) or ('fixed_T' in p and T!=p['fixed_T']) or any(T[int(j)]!=row for j,row in p.get('fixed_actions',{}).items()):continue
  for q in itertools.permutations(range(n)):
   if 'fixed_q' in p and list(q)!=p['fixed_q']:continue
   text=decode(p['ciphertext'],pulls(T,n),q,n,a)
   if text is None:continue
   if any(v is not None and text[b][t]!=v for b,row in enumerate(p.get('crib',[])) for t,v in enumerate(row)):continue
   if any(text[b][t:t+l]!=text[c][u:u+l] for b,t,c,u,l in p.get('copies',[])):continue
   ans.add((tuple(map(tuple,T)),tuple(q),tuple(map(tuple,text))))
 return ans
def oracle(engine='matrix',version='base',**options):
 clock('oracle_'+engine);rows=[]
 for i in range(30):
  rng=random.Random(1234000000000+i);n=5;a=2;k=uniform_key(1234000010000+i,n,a);pt=[[rng.randrange(a) for _ in range(5+i%3)] for _ in range(2)];ct=physical(pt,k['T'],k['q'],n,a);p=dict(n=n,a=a,ciphertext=ct,crib=[r[:] for r in pt],enumerate_all=True,engine=engine)
  if i%5==0:p['fixed_T']=k['T']
  elif i%5==1:p['fixed_q']=k['q']
  elif i%5==2:p['crib'][1][-1]=None
  elif i%5==3:p['ciphertext']=[r[:] for r in ct];p['ciphertext'][0][1]=p['ciphertext'][0][0]
  else:p['copies']=[[0,0,1,0,1]]
  p.update(options);want=expected(p);out,r=call(engine+'_'+version+'_oracle'+str(i),p,30);got={(tuple(map(tuple,x['T'])),tuple(x['q']),tuple(map(tuple,x['plaintext']))) for x in out['keys']};assert out['complete'] and got==want,(i,len(got),len(want),out['status']);rows.append(r|dict(exact_keys=len(want),agreement=True));print(engine,version,'oracle',i,len(want),flush=True)
 dump('ORACLE_'+engine+'_'+version+'1245',dict(utc=utc(),status='PASS',cases=30,rows=rows,options=options,scope='Exactly regenerated1234native30-case input protocol, independent exhaustive legal action/naming/plaintext census.'))
def roundtrips():
 clock('roundtrip30');rows=[]
 for i in range(30):
  kind='S3' if i<15 else 'DISCOVERY';lang='EN' if i%2==0 else 'FI';p,a=plant(lang,1245000001000+i,kind=kind);p.update(crib=crib(a['plaintext'],'K',kind),fixed_key=dict(T=a['T'],q=a['q']));out,r=call('roundtrip'+str(i),p,15);assert out['status']=='SAT' and out['keys'][0]['plaintext']==a['plaintext'];rows.append(r)
 dump('ROUNDTRIPS1245',dict(utc=utc(),status='PASS',cases=30,characters=30*1027,rows=rows))
def unhinted():
 rows=[]
 for i in range(30):
  kind='S3' if i<15 else 'DISCOVERY';p,a=plant('EN' if i%2==0 else 'FI',1245000003000+i,kind=kind);p['fixed_key']=dict(T=a['T'],q=a['q']);out,r=call('unhinted_roundtrip'+str(i),p,15);assert out['status']=='SAT' and out['keys'][0]['plaintext']==a['plaintext'];rows.append(r)
 dump('UNHINTED_ROUNDTRIPS1245',dict(utc=utc(),status='PASS',cases=30,characters=30810,plaintext_cells_supplied=0,rows=rows))
def faults():
 clock('fullsize_faults');rows=[]
 for i,lang in enumerate(('EN','FI')):
  p,a=plant(lang,1245000002000+i);p['crib']=a['plaintext'];b,c=next((b,c) for b in range(9) for c in range(b+1,9) if a['plaintext'][b][0]==a['plaintext'][c][0]);bad=[r[:] for r in p['ciphertext']];bad[c][0]=next(v for v in range(83) if v not in (bad[b][0],bad[c][1]));invalid=[r[:] for r in a['T']];invalid[1]=list(range(83));invalid[1][1],invalid[1][2]=invalid[1][2],invalid[1][1];double=[r[:] for r in p['ciphertext']];double[0][1]=double[0][0]
  for label,packet in [('reset',dict(p,ciphertext=bad)),('odd',dict(p,fixed_T=invalid)),('double',dict(p,ciphertext=double))]:
   out,r=call('fault_'+lang+'_'+label,packet,30);assert out['status']=='UNSAT' and out['complete'];rows.append(r)
 dump('FAULTS1245',dict(utc=utc(),status='PASS',cases=6,rows=rows))
def domain():
 from tc1245_sat import MatrixWords
 rows=[]
 for n in (3,4,5,6,7):
  p=dict(n=n,a=2,cap=30,ciphertext=[[]],crib=[[]],fixed_q=list(range(n)),enumerate_all=True);out,r=call('domain_n'+str(n),p,30);want=expected(p);got={(tuple(map(tuple,x['T'])),tuple(x['q']),tuple(map(tuple,x['plaintext']))) for x in out['keys']};assert out['complete'] and got==want,(n,len(got),len(want));rows.append(r|dict(exact_keys=len(want)))
 dump('REDUCED_DOMAIN1245',dict(status='PASS',rows=rows))
def partial():
 rows=[]
 for i in range(12):
  n=4+i%2;rng=random.Random(1245000005000+i);k=uniform_key(1245000015000+i,n,2);pt=[[rng.randrange(2) for _ in range(6)] for b in range(2)];p=dict(n=n,a=2,ciphertext=physical(pt,k['T'],k['q'],n,2),crib=pt,fixed_actions={str(1 if i%2 else 0):k['T'][1 if i%2 else 0]},enumerate_all=True,group_words=2,bidirectional_words=bool(i%3))
  if i%4==3:p['fixed_actions']['1']=[1,0]+list(range(2,n))
  want=expected(p);out,r=call('partial_oracle'+str(i),p,30);got={(tuple(map(tuple,x['T'])),tuple(x['q']),tuple(map(tuple,x['plaintext']))) for x in out['keys']};assert out['complete'] and got==want;rows.append(r|dict(exact_keys=len(want),agreement=True))
 dump('PARTIAL_ACTION_ORACLE1245',dict(status='PASS',cases=12,rows=rows))
def fold_projection():
 from tc1245_fold import complete_facts,Contradiction,local_legal
 cases=[]
 for n in range(3,8):
  rs=banks(n,2);perms=[list(p) for p in itertools.permutations(range(n)) if local_legal(list(p),1,rs)]
  for i in range(200):
   rng=random.Random(1245000007000+n*1000+i);p=rng.choice(perms);facts={j:p[j] for j in range(n) if rng.random()<.6}
   if i%4==0 and facts:facts[rng.choice(list(facts))]=rng.randrange(n)
   want=[p for p in perms if all(p[j]==v for j,v in facts.items())]
   try:r=complete_facts(n,1,rs,facts);assert want;assert all(all(p[j]==v for p in want) for j,v in r['forced'].items());assert not r['enumerated'] or r['candidates']==len(want)
   except Contradiction:assert not want
   cases.append(dict(n=n,i=i,complete_keys=len(want)))
 dump('FOLD_ACTION_PROJECTION1245',dict(status='PASS',cases=len(cases),rows=cases))
def main():
 clock('stage2_controls_begin');oracle('matrix');oracle('explain');domain();roundtrips();faults();dump('CONTROLS1245',dict(utc=utc(),status='PASS',oracle_cases=60,action_domain_censuses=5,fullsize_roundtrips=30,faults=6,characters=30810));checkpoint('Stage2 exact controls')
if __name__=='__main__':globals()[sys.argv[1] if len(sys.argv)>1 else 'main']()
