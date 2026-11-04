"""Exact-set controls precede all variant timing. Serial only."""
from n1x995_common import *
from n1x995_physical_cl import encrypt,decode,keyset,physical_actions

def brute(cipher,crib,n,a,domains):
 found=set()
 for w in itertools.product(*domains):
  moves=physical_actions(n,a,w)
  for q in itertools.permutations(range(n)):
   ok=True
   for ct,cr in zip(cipher,crib):
    pos=list(q)
    for t,l in enumerate(ct):
     site=pos[l]
     if site%3 or site//3>=a:ok=False;break
     letter=site//3
     if t<len(cr)and letter!=cr[t]:ok=False;break
     pos=[moves[letter][p]for p in pos]
    if not ok:break
   if ok:found.add((tuple(w),q))
 return found

def controls(variant):
 backend='cp'if variant==3 else'cpp';rows=[];faults=[]
 for i in range(12):
  rng=random.Random(992100000+i);n=6;a=2;w=[rng.randrange(a)for _ in range(4)];q=list(range(n));rng.shuffle(q);pt=[[rng.randrange(a)for _ in range(9)]for _ in range(3)];ct=encrypt(pt,w,q,n,a)
  if i%3==2:ct[2][-1]=(ct[2][-1]+1)%n
  cr=[p[:i%4]for p in pt];dom=[list(range(a))for _ in range(4)]
  # Reproduce992's exact same12 reduced sets, rather than new convenient ones.
  oracle=brute(ct,cr,n,a,dom)
  got,s=solve(f'ctrl_v{variant}_tiny{i}',ct,cr,n,a,dom,cap=30,enum=1,variant=variant,seed=995200000+variant,backend=backend)
  assert s['status']in['EMPTY','EXHAUSTIVE']and keyset(got)==oracle,'FAILED_CONTROL reduced set';rows.append(s)
  if i==0:
   mutant=set(oracle);mutant.pop();assert mutant!=keyset(got);faults.append('Dropped legal key detected by exact set')
   dropped=got[0]['keyword'][0];changed=[d[:]for d in dom];changed[0].remove(dropped)
   faulty,fs=solve(f'ctrl_v{variant}_dropped_keyword',ct,cr,n,a,changed,cap=30,enum=1,variant=variant,seed=995200000+variant,backend=backend);rows.append(fs)
   assert fs['status']in['EMPTY','EXHAUSTIVE']and keyset(faulty)=={k for k in oracle if k[0][0]!=dropped}and keyset(faulty)!=oracle
   bad=got[0]['q'][:];bad[0]=bad[1]
   try:decode(ct,got[0]['keyword'],bad,n,a)
   except AssertionError:faults.append('Nonbijective naming rejected by separate replay')
   else:raise AssertionError('FAULT_NOT_CAUGHT')
   moves=physical_actions(n,a,w);pos=q[:];broken=[]
   for body in pt:
    row=[]
    for x in body:row.append(pos.index(3*x));pos=[moves[x][p]for p in pos]
    broken.append(row)
   assert broken!=ct;faults.append('Missing body reset changes ciphertext')
 for i in range(4):
  p=historical(S981/f'inputs/whole{i}.in');p.update(cap=60,variant=variant,seed=995200000+variant,backend=backend)
  got,s=solve(f'ctrl_v{variant}_whole{i}',**p);assert s['status']=='EXHAUSTIVE'and len(got)==1,'FAILED_CONTROL whole';rows.append(s)
 seal(f'CONTROLS_V{variant}_SEAL995.json',rows)
 for i in range(4):
  ans=read(S981/f'answers/whole{i}.json');got=[json.loads(x)for x in(G/'outputs'/f'ctrl_v{variant}_whole{i}.jsonl').read_text().splitlines()][0]
  assert got['keyword']==ans['w']and got['q']==ans['q']
  assert decode(historical(S981/f'inputs/whole{i}.in')['cipher'],got['keyword'],got['q'])==ans['source']['plaintext']
 write(R/f'CONTROLS_V{variant}_995.json',dict(passed=True,reduced_exact_sets=12,whole_exact_unique=4,faults=faults,rows=rows));clock('stage2_controls_complete',variant=variant)

def pilot():
 clock('stage2_begin');allrows=[];scores=[]
 for v in [1,2,3]:
  controls(v);rows=[]
  for i in range(4):
   p=dev(i);p.update(cap=60,variant=v,seed=995210000+v,backend='cp'if v==3 else'cpp')
   got,s=solve(f'pilot_v{v}_p{i}',**p);rows.append(s)
  seal(f'PILOT_V{v}_SEAL995.json',rows)
  count=0
  for i,s in enumerate(rows):
   ans=read(S981/f'answers/ladder2_{i}.json');got=[json.loads(x)for x in(G/'outputs'/(s['name']+'.jsonl')).read_text().splitlines()][:-1]
   exact=any(x['keyword']==ans['w']and x['q']==ans['q']for x in got)
   s['exact']=exact
   if s['status']=='EXHAUSTIVE':assert exact;count+=1
  label='VAR_CUTS_1X'if count>=3 else'VAR_PARTIAL'if count==2 else'VAR_SAME_WALL'
  scores.append(dict(variant=v,label=label,exhausted=count,rows=rows));allrows+=rows
  write(R/'PILOT995.json',dict(variants=scores));clock('stage2_pilot_checkpoint',variant=v,label=label,exhausted=count)
 best=min(scores,key=lambda x:(-x['exhausted'],sum(r['wall_seconds']for r in x['rows']),x['variant']))['variant']
 long=[]
 for i in range(4):
  p=dev(i);p.update(cap=300,variant=best,seed=995210000+best,backend='cp'if best==3 else'cpp');_,s=solve(f'long_v{best}_p{i}',**p);long.append(s)
 seal('LONG_OUTPUT_SEAL995.json',long)
 write(R/'BEST995.json',dict(best=best,ladder_variant=best if any(x['label']!='VAR_SAME_WALL'for x in scores)else 0,long=long))
 wrong=[]
 #20wrong nominal keywords per plant and per prior, sampled without replacement.
 #Singleton calls expose actual refutation time rather than dividing a capped menu.
 for model,domain in [('CL',list(itertools.product(range(27),repeat=4))),('A4',list(itertools.product(range(27),range(27),[0],[0])))]:
  for i in range(4):
   p=dev(i);ans=read(S981/f'answers/ladder2_{i}.json')
   if model=='A4':
    from n1x995_physical_a4 import encrypt as enc
    rng=random.Random(995220000+i);word=[rng.randrange(27),rng.randrange(27),0,0];p['cipher']=enc('M61_A4',word,ans['q'],ans['source']['plaintext'])
   else:word=ans['w']
   rng=random.Random(995221000+i);words=rng.sample([w for w in domain if list(w)!=word],20)
   for k,w in enumerate(words):
    p.update(domains=[[v]for v in w],cap=10,variant=best,model=model,seed=995210000+best,backend='cp'if best==3 else'cpp');got,s=solve(f'wrongcost_{model}_p{i}_{k}',**p);assert not got;wrong.append(s)
 write(R/'WRONG_COST995.json',dict(rows=wrong,rule='UNKNOWN refutations remain lower bounds; mean extrapolation is descriptive, no guaranteed menu completion.'))
 clock('stage2_complete',best=best)
if __name__=='__main__':pilot()
