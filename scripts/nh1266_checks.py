"""Production-fitted finite equivalence checks and known-key puzzle controls."""
from nh1266_campaign import *

def sig(k):return tuple(map(tuple,k['T'])),tuple(k['q'])

def tiny(p,output):
 # The production layered solver must return a fitted certificate itself.
 o=solve(p,output);assert o['keys'],'PRODUCTION_TINY_FAILED'
 n=p['n'];a=p['a'];rs=model.banks(n,a);perms=list(itertools.permutations(range(n)));Qall=np.asarray(perms);domains=[];P=np.load(str(output)+'.marginals.npy');Q=np.load(str(output)+'.names.npy')
 for j in range(a):
  legal=[]
  for row in perms:
   T=[list(range(n)) for _ in range(a)];T[j]=list(row)
   if model.legal(T,n,a,2):legal.append(list(row))
  got,_=candidates(P[j],j,rs,limit=None,exhaustive=True);assert {tuple(z['row']) for z in got}=={tuple(z) for z in legal};domains.append(legal)
 brute=set();converted=set();tuples=0;ctflat=[y for rr in p['ciphertext'] for y in rr]
 for T in itertools.product(*domains):
  path=[]
  for text in p['crib']:
   deck=list(range(n))
   for x in text:
    path.append(deck[rs[x]]);rot=deck[1:]+deck[:1];deck=[rot[v] for v in T[x]]
  good=np.all(Qall[:,ctflat]==np.asarray(path),axis=1);tuples+=len(Qall)
  for ix in np.flatnonzero(good):brute.add((tuple(map(tuple,T)),tuple(Qall[ix].tolist())))
  for key in complete_names(p,list(T),Q,all_completions=True):converted.add(sig(key))
 assert brute==converted and brute and sig(o['keys'][0]) in brute,'EXACT_NAME_COMPLETION_SET_MISMATCH'
 # Complete SAT solution set after the very same Horizon layer channeling.
 h=Horizon(p,str(output)+'.enum');h.advance(h.w.search_cap);assert h.done and h.status=='SAT';w=h.w;found=set();timer=Timer(max(.01,w.search_cap-w.elapsed()),w.s.interrupt);timer.daemon=True;timer.start();complete=False
 try:
  while True:
   w.checktime();ok=w.s.solve_limited(expect_interrupt=True)
   if ok is None:raise Cap('TINY_ENUM_CAP')
   if not ok:complete=True;break
   sm={v for v in w.s.get_model() if v>0};T,q,pt=w.candidate(sm)
   if w.gate_refine(sm,T):continue
   key=dict(T=T,q=q,plaintext=pt);model.verify(p,key);found.add(sig(key));w.clause(*set([-w.action[j][r][v] for j,rr in enumerate(T) for r,v in enumerate(rr)]+[-w.q[g][v] for g,v in enumerate(q)]))
 finally:timer.cancel();timer.join();h.close()
 assert complete and found==brute,'LAYER_SAT_SOLUTION_SET_MISMATCH'
 o['exhaustive']=dict(n=n,a=a,tuples=tuples,brute_keys=len(brute),converted_keys=len(converted),layered_sat_keys=len(found),sets_equal=True,production_fitted_certified=True);write(output,o);return o

def main():
 clock('stage2_checks');ensure_freeze();rounds=[];faults=[];tinies=[];qs=[]
 for i in range(10):
  p,ans=plant('EN' if i<5 else 'FI',1266000001000+i,0,30,'K');o,r=launch('roundtrip'+str(i),p);assert o['keys'];rounds.append(r)
  if i==0:
   bad=[rr[:] for rr in p['ciphertext']];bad[0][0]=next(v for v in range(83) if v not in bad[0][:2]);post=[];rs=model.banks(83,27)
   for text in ans['plaintext']:
    deck=[ans['q'].index(v) for v in range(83)];rr=[]
    for x in text:
     deck=deck[1:]+deck[:1]
     for u,v in model.canonical_tape(ans['T'][x]):deck[u],deck[v]=deck[v],deck[u]
     rr.append(deck[rs[x]])
    post.append(rr)
   for tag,ct in [('reset_fault',bad),('timing_fault',post)]:
    out,rec=launch(tag,dict(p,ciphertext=ct));assert out['status']=='UNSAT' and not out['keys'];faults.append(rec)
 dump('ROUNDTRIPS1266',dict(status='PASS',cases=10,characters=10270,rows=rounds));dump('FAULTS1266',dict(status='PASS',rows=faults));checkpoint('Stage2 full-key roundtrips and fault rejection')
 for i,(n,a) in enumerate(((6,2),(7,2),(8,2))):
  rng=random.Random(1266000002000+i);key=model.uniform_key(1266000002100+i,n,a);text=[[rng.randrange(a) for _ in range(14+i)],[rng.randrange(a) for _ in range(16+i)]];p=dict(n=n,a=a,crib=text,ciphertext=model.physical(text,key['T'],key['q'],n,a),fixed_actions={'0':key['T'][0]},cap=180,copies=[])
  out,r=launch('tiny'+str(n),p,'tiny');assert out['exhaustive']['sets_equal'];tinies.append(dict(r,check=out['exhaustive']));dump('TINY1266',dict(status='RUNNING',rows=tinies))
 dump('TINY1266',dict(status='PASS',rows=tinies));checkpoint('Stage2 finite name and move solution sets agree')
 source=ROOT/'generated/nm1260/inputs/pinned1256_names_k26.json';expected=read(ROOT/'results/tcnames_1260_20261110/CONTROLS1260.json')['supplied_names_k26']['input'];assert pin(source)==expected
 out,r=launch('pinned1256_names_k26',read(source));dump('SUPPLIED_NAMES1266',dict(status='PASS' if out['keys'] else 'FAIL',row=r,source=expected));assert out['keys'],'SUPPLIED_NAME_26_REPRODUCTION_FAILED'
 for k in (1,4,8):
  cases=[]
  for i,lang in enumerate(('EN','FI')):
   tag=f'qual{k}_{lang}';p,ans=plant(lang,1266000010000+k*10+i,k,600,'T','pilot');write(G/'inputs'/(tag+'.json'),p);write(G/'answers'/(tag+'.json'),ans);cases.append(dict(tag=tag,type='plant',k=k,language=lang,seed=1266000010000+k*10+i,input=pin(G/'inputs'/(tag+'.json')),answer=pin(G/'answers'/(tag+'.json')),role='pilot'))
  dump('INPUTS_qualification'+str(k),dict(cases=cases));rows=run_cases('qualification'+str(k),cases);g=grade('qualification'+str(k),cases,rows);qs.append(dict(k=k,certified=g['certified'],plants=g['plants']));dump('QUALIFICATION1266',dict(rows=qs));checkpoint('Stage2 qualification k'+str(k))
  if g['certified']!=2:
   dump('CONTROLS1266',dict(status='FAIL',stop='Names-unknown k'+str(k)+' qualification failed',qualification=qs));return
 dump('CONTROLS1266',dict(status='PASS',roundtrips=10,tiny_sets=len(tinies),faults=2,names_supplied_k26=True,qualification=qs));checkpoint('Stage2 checks complete')
if __name__=='__main__':main()
