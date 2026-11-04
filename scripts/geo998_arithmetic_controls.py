from geo998_arithmetic import *
def main():
 clock('ARITH_controls_before');subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/geo998_arithmetic.cpp'),'-o',str(G/'arithmetic')],check=True);rows=[]
 for j,p in enumerate(IDS):
  rng=random.Random(998600000+j);A=ALPHA[p];char=0;tiny=[];mutants=[]
  for i in range(1000):
   key=(rng.randrange(720),rng.randrange(1,83),rng.randrange(83),rng.randrange(83));pt=[[rng.randrange(A)for _ in range(1+i%29)]for _ in range(1+i%3)];ct=encode(p,key,pt);assert ct==physical(p,key,pt)and decode(p,key,ct)==pt;char+=sum(map(len,pt))
  for i in range(4):
   os=rng.sample(orders(),3);ms=rng.sample(range(1,83),3);qs=rng.sample(range(83),5);bs=rng.sample(range(83),3);key=(os[1]['id'],ms[1],qs[1],bs[1]);pt=[[rng.randrange(A)for _ in range(16)]for _ in range(2)];ct=physical(p,key,pt)
   if i%2:ct[-1][-1]=rng.randrange(83)
   expected={};hist=collections.Counter()
   for o,m,q,b in itertools.product(os,ms,qs,bs):
    k=(o['id'],m,q,b);text,d=decode(p,k,ct,True);hist[d]+=1
    if text is not None:expected[k]=text
   hits,s=solve(f'arith_control_{p}_{i}',p,ct,os,ms,qs,bs,cap=30);actual={(z['order'],z['m'],z['q'],z['b']):z['text']for z in hits};assert actual==expected,(p,i,'SET_MISMATCH');assert s['depth_histogram']=={str(d):n for d,n in hist.items()},(p,i,'DEPTH_MISMATCH');tiny.append(s)
   ct=physical(p,key,pt)
   for y in range(83):
    bad=[row[:]for row in ct];bad[-1][-1]=y;text,d=decode(p,key,bad,True)
    if text is None and d==31:break
   assert text is None and d==31
   hits,s=solve(f'arith_mutant_{p}_{i}',p,bad,[os[1]],[ms[1]],[qs[1]],[bs[1]],cap=30);assert not hits and s['max_legal_depth']==31;mutants.append(s)
  rows.append(dict(prior=p,roundtrips=1000,characters=char,reduced_complete_sets=4,last_symbol_faults=4,calls=tiny+mutants,status='PASS'));print(p,'ARITHcontrolsPASS',flush=True)
 write(R/'CONTROLS_ARITH998.json',dict(status='PASS',rows=rows,roundtrips=6000,engine_sha256=sha(G/'arithmetic'),source_sha256=sha(ROOT/'scripts/geo998_arithmetic.cpp'),fast_census='All83qchoices paid and counted exactly; share suffix legality only because x_t-x_previous is independentofq. Per-bodyinitialletters still checkedfor eachq, everybodyreset/lastsymbolincluded. Reducedcompletekeysets and depthhistograms agree withindependentstraightdecode.'))
 clock('ARITH_controls_checkpoint')
if __name__=='__main__':main()
