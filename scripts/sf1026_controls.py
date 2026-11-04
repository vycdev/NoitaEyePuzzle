"""Complete blank-field answer sets, independently moved physical cards."""
from sf1026_common import *
from sf1026_menu import input_file,parse,accepts
from sf1026_physical import encrypt,decode
def sig(h):return(tuple(h['w']),tuple(h['q']),tuple(map(tuple,h['text'])))
def actions():
 buf=(G/'tables/reduced_A4.actions').read_bytes()
 return{(u,v,0,0):[list(buf[((u*2+v)*2+a)*6:((u*2+v)*2+a+1)*6])for a in range(2)]for u in range(2)for v in range(2)}
def oracle(ct,e,acts):
 out=set()
 for w,rows in acts.items():
  moves=[[P.index(p)for p in range(6)]for P in rows]
  for q in itertools.permutations(range(6)):
   pt=[];ok=True
   for body in ct:
    pos=list(q);text=[]
    for y in body:
     p=pos[y]
     if p not in[0,3]:ok=False;break
     a=p//3;text.append(a);pos=[moves[a][x]for x in pos]
    if not ok:break
    pt.append(text)
   if ok and accepts(pt,e):out.add((w,q,tuple(map(tuple,pt))))
 return out
def red_encrypt(w,q,pt,acts):
 # Physical position of each card; no naming propagation or lazy decks.
 moves=[[P.index(p)for p in range(6)]for P in acts[tuple(w)]];out=[]
 for text in pt:
  pos=list(q);body=[]
  for a in text:body.append(pos.index(3*a));pos=[moves[a][p]for p in pos]
  out.append(body)
 return out
def verify(hs,p):
 for h in hs:
  assert accepts(h['text'],p)
  if p['N']==83:
   assert encrypt('M61_A4',h['w'],h['q'],h['text'],p['A'])==p['ct']
   assert decode('M61_A4',h['w'],h['q'],p['ct'],p['A'])==h['text']
  else:assert red_encrypt(h['w'],h['q'],h['text'],actions())==p['ct']
def main():
 clock('stage1_controls_start');check(200,3000)
 shutil.copy2(OG/'tables/reduced_A4.actions',G/'tables/reduced_A4.actions');acts=actions();rng=random.Random(1026010000);cases=[];truths=[]
 for i in range(12):
  w=rng.choice(list(acts));q=list(range(6));rng.shuffle(q);x=[rng.randrange(2)for _ in range(4)];y=[x[0],1-x[1],x[1],x[2]];z=[x[0],rng.randrange(2),1-x[1],x[2]]
  pt=[x,y,z];ct=red_encrypt(w,q,pt,acts);e=dict(known=[[-1]*4 for _ in range(3)],ties=[[0,1,1,2,2]],unequal_fields=[[0,1,2,2,2]])
  cases.append(dict(i=i,ct=ct,entry=e));truths.append(oracle(ct,e,acts));assert truths[-1]
 write(G/'FINITE_CASES1026.json',cases);write(R/'CONTROL_FREEZE1026.json',dict(seed=1026010000,cases_sha256=sha(G/'FINITE_CASES1026.json'),menus_sha256=sha(R/'MENUS1026.json'),complete_set_cases=12,oracle='4keywords x720 complete physical namings; all fields full A2; offset2-character tie and inequality',exposed_truths=4,faults={'7':'drop all explicit ties','8':'drop all explicit inequalities','4':'unconditional unsound prune'},failure_rule='stop entire task, no repair after exposure',gate_credit=False))
 rows=[];faults=[];full=[]
 try:
  for case,truth in zip(cases,truths):
   name=f'C_TINY{case["i"]:02}';ip=input_file(name,case['ct'],case['entry'],2,N=6,cap=5,mode=1,rt=-1);s,hs=execute(name,ip,2,table=G/'tables/reduced_A4.actions',cap=5)
   assert s['exhaustive']and{sig(h)for h in hs}==truth;verify(hs,parse(ip));rows.append(dict(i=case['i'],keys=len(hs),oracle_keys=len(truth),set_sha256=digest(sorted(truth)),exhaustive=True))
  # Exposed full-size truths check the consumer with no added restrictions;
  # each remains a valid subset witness at every relaxed blank rung.
  exposed=[('C_EN0','IO_S_EN0',27),('C_EN1','IO_S_EN1',27),('P_S_EASY0','P_S_EASY0',30),('P_S_EASY1','P_S_EASY1',30)]
  for i,(source,output,A)in enumerate(exposed):
   src=OG/'inputs'/f'{source}.in';p=parse(src);name=f'C_EXPOSED{i}';ip=input_file(name,p['ct'],p,A,cap=30);s,hs=execute(name,ip,A,cap=30)
   old=[h for h in records(OG/'outputs'/f'{output}.jsonl')if'q'in h];assert s['exhaustive']and{sig(h)for h in hs}=={sig(h)for h in old};verify(hs,p);full.append(dict(i=i,A=A,keys=len(hs),same_complete_set=True))
  for fault in[7,8,4]:
   caught=None
   for case,truth in zip(cases,truths):
    name=f'C_FAULT{fault}_TINY{case["i"]:02}';ip=input_file(name,case['ct'],case['entry'],2,N=6,cap=5,mode=1,fault=fault,rt=-1);s,hs=execute(name,ip,2,table=G/'tables/reduced_A4.actions',cap=5)
    if s['exhaustive']and{sig(h)for h in hs}!=truth:caught=dict(case=case['i'],expected=len(truth),fault_keys=len(hs));break
   assert caught is not None,('fault not caught',fault);faults.append(dict(fault=fault,caught=True,**caught))
 except Exception as err:
  write(R/'CONTROLS1026.json',dict(passed=False,failure=repr(err),complete_sets=rows,exposed=full,faults=faults,no_post_exposure_repair=True));clock('stage1_control_failed',error=repr(err));return
 write(R/'CONTROLS1026.json',dict(passed=True,complete_sets=rows,exposed=full,faults=faults,no_post_exposure_repair=True));clock('stage1_controls_done',passed=True,sets=len(rows),truths=len(full),faults=len(faults))
if __name__=='__main__':main()
