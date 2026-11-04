"""Select fault-sensitive puzzle packets solely with physical brute force, then freeze."""
from sf1028_common import *
from sf1028_menu import input_file,parse,accepts
from sf1028_physical import encrypt,decode
PREV=ROOT/'results/skeleton_fields_1026_20261104';PG=PREV/'generated'
def sig(h):return(tuple(h['w']),tuple(h['q']),tuple(map(tuple,h['text'])))
def actions():
 buf=(G/'tables/reduced_A4.actions').read_bytes()
 return{(u,v,0,0):[list(buf[((u*2+v)*2+a)*6:((u*2+v)*2+a+1)*6])for a in range(2)]for u in range(2)for v in range(2)}
def red_encrypt(w,q,pt,acts):
 moves=[[P.index(p)for p in range(6)]for P in acts[tuple(w)]];out=[]
 for text in pt:
  pos=list(q);body=[]
  for a in text:body.append(pos.index(3*a));pos=[moves[a][p]for p in pos]
  out.append(body)
 return out
def enumerate_physical(ct,acts):
 out=set()
 for w,rows in acts.items():
  moves=[[P.index(p)for p in range(6)]for P in rows]
  for q in itertools.permutations(range(6)):
   pt=[];ok=True
   for body in ct:
    pos=list(q);text=[]
    for y in body:
     p=pos[y]
     if p not in [0,3]:ok=False;break
     a=p//3;text.append(a);pos=[moves[a][x]for x in pos]
    if not ok:break
    pt.append(text)
   if ok:out.add((w,q,tuple(map(tuple,pt))))
 return out
def filterset(raw,e):return{x for x in raw if accepts(x[2],e)}
def equal(text,r):
 b,t,c,u,n=r;return text[b][t:t+n]==text[c][u:u+n]
def verify(hs,p):
 for h in hs:
  assert accepts(h['text'],p)
  if p['N']==83:
   assert encrypt('M61_A4',h['w'],h['q'],h['text'],p['A'])==p['ct']
   assert decode('M61_A4',h['w'],h['q'],p['ct'],p['A'])==h['text']
  else:assert red_encrypt(h['w'],h['q'],h['text'],actions())==p['ct']
def select():
 clock('stage1_selection_start');check(1200,3600);start=time.monotonic();acts=actions();cases=[];tried=0;seen=set()
 # Four tie-focused, four inequality-focused, four combined. The consumer is
 # never called by this function; even fault sensitivity is an oracle set fact.
 for target in ['tie']*4+['inequality']*4+['combined']*4:
  while True:
   if time.monotonic()-start>=1200:
    write(R/'CONTROL_SELECTION1028.json',dict(passed=False,target=target,selected=len(cases),tried=tried,reason='20_MINUTE_BRUTE_FORCE_LIMIT',elapsed=time.monotonic()-start));return False
   seed=1028010000+tried;tried+=1;rng=random.Random(seed);length=rng.choice([2,3,4]);B=rng.choice([2,3]);w=rng.choice(list(acts));q=list(range(6));rng.shuffle(q);pt=[[rng.randrange(2)for _ in range(length)]for _ in range(B)];ct=red_encrypt(w,q,pt,acts)
   if digest(ct)in seen:continue
   raw=enumerate_physical(ct,acts)
   candidates=[[b,t,c,u,n]for b,c in itertools.combinations(range(B),2)for n in range(1,min(2,length)+1)for t in range(length-n+1)for u in range(length-n+1)]
   rng.shuffle(candidates);sensitive=[r for r in candidates if 0<sum(equal(x[2],r)for x in raw)<len(raw)]
   if not sensitive:continue
   e=dict(known=[[-1]*length for _ in range(B)],ties=[],unequal_fields=[])
   if target=='tie':e['ties']=[sensitive[0]]
   elif target=='inequality':e['unequal_fields']=[sensitive[0]]
   else:
    found=False
    for tie in sensitive:
     for neq in sensitive:
      good={x for x in raw if equal(x[2],tie)and not equal(x[2],neq)}
      dt={x for x in raw if not equal(x[2],neq)};dn={x for x in raw if equal(x[2],tie)}
      if good and dt-good and dn-good:e['ties']=[tie];e['unequal_fields']=[neq];found=True;break
     if found:break
    if not found:continue
   good=filterset(raw,e);assert good
   drop_tie=filterset(raw,dict(e,ties=[]));drop_neq=filterset(raw,dict(e,unequal_fields=[]));marked=[4]+([7]if drop_tie!=good else[])+([8]if drop_neq!=good else[])
   index=len(cases);case=dict(i=index,seed=seed,target=target,ct=ct,entry=e,raw_keys=len(raw),oracle_keys=len(good),set_sha256=digest(sorted(good)),sensitive_faults=marked,drop_tie_keys=len(drop_tie),drop_inequality_keys=len(drop_neq),delta_witnesses={str(f):list(sorted(delta)[0])for f,delta in [(4,good),(7,drop_tie-good),(8,drop_neq-good)]if delta})
   cases.append(case);seen.add(digest(ct));write(G/'ORACLE_SETS1028.json',[dict(i=c['i'],answers=[list(x)for x in sorted(filterset(enumerate_physical(c['ct'],acts),c['entry']))])for c in cases]);print('selected',index,target,seed,len(raw),len(good),marked,flush=True);break
 write(G/'FINITE_CASES1028.json',cases);sensitivity={str(f):[c['i']for c in cases if f in c['sensitive_faults']]for f in [4,7,8]};assert len(cases)>=12 and all(len(v)>=3 for v in sensitivity.values())
 write(R/'CONTROL_SUITE1028.json',dict(frozen_before_control_consumer_calls=True,consumer_calls_during_selection=0,complete_sets=len(cases),cases=cases,sensitivity=sensitivity,faults={'4':'unconditional unsound prune: branch contains enumerated legal answer','7':'drop ties: enumerated completion violates required equality','8':'drop inequalities: enumerated completion makes must-differ fields equal'},selection=dict(seed_base=1028010000,candidates_tried=tried,seconds=time.monotonic()-start,uses='independent physical enumeration only;4keywords x720fullnamings'),oracle_sets_sha256=sha(G/'ORACLE_SETS1028.json'),cases_sha256=sha(G/'FINITE_CASES1028.json'),consumer_binary_sha256=sha(G/'engine'),menus1026_sha256=sha(PREV/'MENUS1026.json'),failure_rule='stop task on any control failure,no repair or regrade after exposure',exposed_truths=4,gate_credit=False));clock('stage1_suite_frozen',sensitive_packets={k:len(v)for k,v in sensitivity.items()},tried=tried);return True
def run():
 clock('stage1_controls_start');suite=read(R/'CONTROL_SUITE1028.json');assert suite['consumer_binary_sha256']==sha(G/'engine');cases=read(G/'FINITE_CASES1028.json');oracles=read(G/'ORACLE_SETS1028.json');rows=[];full=[];faults=[]
 try:
  for case,expected in zip(cases,oracles):
   truth={(tuple(x[0]),tuple(x[1]),tuple(map(tuple,x[2])))for x in expected['answers']};name=f'C_TINY{case["i"]:02}';ip=input_file(name,case['ct'],case['entry'],2,N=6,cap=5,mode=1,rt=-1);s,hs=execute(name,ip,2,table=G/'tables/reduced_A4.actions',cap=5)
   assert s['exhaustive']and{sig(h)for h in hs}==truth;verify(hs,parse(ip));rows.append(dict(i=case['i'],keys=len(hs),set_sha256=digest(sorted(truth)),exhaustive=True))
  for i in range(4):
   oldip=PG/'inputs'/f'C_EXPOSED{i}.in';p=parse(oldip);A=p['A'];name=f'C_EXPOSED{i}';ip=input_file(name,p['ct'],p,A,cap=30);s,hs=execute(name,ip,A,cap=30);old=[h for h in records(PG/'outputs'/f'C_EXPOSED{i}.jsonl')if 'q'in h]
   assert s['exhaustive']and{sig(h)for h in hs}=={sig(h)for h in old};verify(hs,p);full.append(dict(i=i,A=A,keys=len(hs),same_complete_set=True))
  for fault in [7,8,4]:
   for index in suite['sensitivity'][str(fault)]:
    case=cases[index];expected=rows[index];name=f'C_FAULT{fault}_TINY{index:02}';ip=input_file(name,case['ct'],case['entry'],2,N=6,cap=5,mode=1,fault=fault,rt=-1);s,hs=execute(name,ip,2,table=G/'tables/reduced_A4.actions',cap=5);truth={(tuple(x[0]),tuple(x[1]),tuple(map(tuple,x[2])))for x in oracles[index]['answers']}
    assert s['exhaustive']and{sig(h)for h in hs}!=truth,('sensitive fault not caught',fault,index)
    e=dict(case['entry']);
    if fault==7:e['ties']=[]
    if fault==8:e['unequal_fields']=[]
    exact=set()if fault==4 else filterset(enumerate_physical(case['ct'],actions()),e)
    assert {sig(h)for h in hs}==exact,('fault differs from independent modeled fault',fault,index)
    faults.append(dict(fault=fault,case=index,caught=True,correct_keys=len(truth),fault_keys=len(hs),exhaustive=True))
 except Exception as err:
  write(R/'CONTROLS1028.json',dict(passed=False,failure=repr(err),complete_sets=rows,exposed=full,faults=faults,no_post_exposure_repair=True));clock('stage1_control_failed',error=repr(err));return False
 write(R/'CONTROLS1028.json',dict(passed=True,complete_sets=rows,exposed=full,faults=faults,sensitive_packets={k:len(v)for k,v in suite['sensitivity'].items()},no_post_exposure_repair=True));clock('stage1_controls_done',sets=len(rows),truths=len(full),faults=len(faults));return True
if __name__=='__main__':
 if sys.argv[1]=='select':select()
 elif sys.argv[1]=='run':run()
