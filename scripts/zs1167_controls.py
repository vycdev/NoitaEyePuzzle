"""Complete tiny key-set oracle and independent production-law controls."""
from zs1167_run import *
def main():
 clock('stage1_controls_before');rows=[]
 import cm1164_controls as old
 os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
 for case in range(6):
  n=5;A=2;r=random.Random(1164010000+case);k=old.draw(1164010000+case,n,A);pt=[[r.randrange(A) for _ in range(6)],[r.randrange(A) for _ in range(5)]];ct=old.emit(k,pt)
  expected=old.brute(ct,n,A);o,se,raw=control_call(dict(ciphertext=ct,n=n,A=A,model='M1',enumerate_keys=True),'oracle'+str(case))
  if o['status']=='CAPPED':rows.append(dict(case=case,status='CAPPED',expected_keys=len(expected)));continue
  actual={(tuple(v[:n]),tuple(v[n:n+A])) for v in raw['key_rows']};assert o['status']=='COMPLETE' and actual==expected,(case,len(actual),len(expected));rows.append(dict(case=case,status='PASS',complete_key_set_equal=True,key_count=len(actual),seconds=o['seconds'],nodes=o['nodes']))
 # Partial-crib complete key sets validate modular re-elimination independently.
 cribchecks=[]
 for case in range(6):
  n=5;A=2;r=random.Random(1164010000+case);k=old.draw(1164010000+case,n,A);pt=[[r.randrange(A) for _ in range(6)],[r.randrange(A) for _ in range(5)]];ct=old.emit(k,pt);crib=[pt[0][:3],pt[1][:2]];expected=set()
  for co,ds in old.brute(ct,n,A):
   reset=[0]*n
   for g,x in enumerate(co):reset[x]=g
   key=dict(n=n,A=A,reset=reset,bank=bank(n,A),shifts=list(ds));got=[]
   for body in ct:
    state=0;out=[]
    for g in body:
     site=(co[g]-state)%n;a=key['bank'].index(site);out.append(a);state=(state+ds[a])%n
    got.append(out)
   if all(got[b][:len(row)]==row for b,row in enumerate(crib)):expected.add((co,ds))
  o,se,raw=control_call(dict(ciphertext=ct,n=n,A=A,model='M1',crib=crib,enumerate_keys=True),'criboracle'+str(case));actual={(tuple(v[:n]),tuple(v[n:n+A])) for v in raw.get('key_rows',[])};assert o['status']=='COMPLETE' and actual==expected
  cribchecks.append(dict(case=case,keys=len(actual),complete_key_set_equal=True))
 # M2 tiny independent enumeration over every injection and both legal shifts.
 extra=[];bankcrib=[];symmetry=[]
 for case in range(2):
  n=5;A=2;k=draw(1167011000+case,'M2',n,A);r=random.Random(1167011000+case);pt=[[r.randrange(A) for _ in range(5)],[r.randrange(A) for _ in range(4)]];ct=emit(k,pt);expected=set()
  for B in itertools.permutations(range(n),A):
   es=[v for v in range(n) if -v%n not in B]
   for reset in itertools.permutations(range(n)):
    inv={g:x for x,g in enumerate(reset)}
    for ee in itertools.product(es,repeat=A):
     key=dict(n=n,A=A,reset=list(reset),bank=list(B),shifts=[(ee[a]+B[a])%n for a in range(A)])
     ok=True
     for row in ct:
      s=0
      for g in row:
       site=(inv[g]-s)%n
       if site not in B:ok=False;break
       a=B.index(site);s=(s+key['shifts'][a])%n
      if not ok:break
     if ok:expected.add((tuple(inv[g] for g in range(n)),tuple(key['shifts']),tuple(B)))
  o,se,raw=control_call(dict(ciphertext=ct,n=n,A=A,model='M2',enumerate_keys=True),'bankoracle'+str(case));actual={(tuple(v[:n]),tuple(v[n:n+A]),tuple(v[n+A:])) for v in raw.get('key_rows',[])}
  assert o['status']=='COMPLETE' and actual==expected,(case,len(actual),len(expected));extra.append(dict(case=case,status='PASS',key_count=len(actual),complete_key_set_equal=True,seconds=o['seconds']))
  crib=[pt[0][:3],pt[1][:2]];filtered=set()
  for co,ds,bb in expected:
   got=[]
   for body in ct:
    state=0;out=[]
    for g in body:
     site=(co[g]-state)%n;a=bb.index(site);out.append(a);state=(state+ds[a])%n
    got.append(out)
   if all(got[b][:len(row)]==row for b,row in enumerate(crib)):filtered.add((co,ds,bb))
  oo,ss,rr=control_call(dict(ciphertext=ct,n=n,A=A,model='M2',crib=crib,enumerate_keys=True),'bankcriboracle'+str(case));actual={(tuple(v[:n]),tuple(v[n:n+A]),tuple(v[n+A:])) for v in rr.get('key_rows',[])};assert oo['status']=='COMPLETE' and actual==filtered;bankcrib.append(dict(case=case,keys=len(actual),complete_key_set_equal=True))
  oo,ss,rr=control_call(dict(ciphertext=ct,n=n,A=A,model='M2'),'symmetrywitness'+str(case));assert oo['status']=='SAT';symmetry.append(dict(case=case,status='SAT',exact_reencryption=True,bank=oo['key']['bank']))
 faults=[]
 o,s,r=control_call(dict(ciphertext=[[0],[1]],crib=[[0],[0]],model='M1'),'fault_reset');assert o['status']=='UNSAT';faults.append(dict(status='UNSAT',proof='Same first named letter and reset must emit the same glyph; distinct glyphs0and1 contradict this.'))
 k=draw(1167020000);outside=next(x for x in range(83) if x not in {k['reset'][b] for b in k['bank']});o,s,r=control_call(dict(ciphertext=[[outside]],model='M1',supplied_naming=k['reset']),'fault_bank');assert o['status']=='UNSAT';faults.append(dict(status='UNSAT',proof='Known naming first emission lies in the27reader sites; selected glyph is outside their image.'))
 prod,s,r=control_call(dict(ciphertext=[[0,0]],model='M1'),'mechanism_production');mut,s,r=control_call(dict(ciphertext=[[0,0]],model='M1',mutant=True),'mechanism_off');assert prod['status']=='UNSAT' and mut['status']=='SAT'
 full=[]
 for model in ('M1','M2'):
  for case in range(2):
   seed=1167030000+100*(model=='M2')+case;k=draw(seed,model);r=random.Random(seed);pt=[[r.randrange(27) for _ in range(n)] for n in L];ct=emit(k,pt);verify(k,pt,ct)
   o,s,raw=control_call(dict(ciphertext=ct,model=model,supplied_naming=k['reset'],supplied_bank=k['bank'],supplied_shifts=k['shifts']),'full_'+model+str(case));assert o['status']=='SAT' and o['plaintext']==pt;verify(o['key'],o['plaintext'],ct);write(G/f'answers/control_{model}{case}.json',dict(seed=seed,key=k,plaintext=pt,ciphertext=ct));full.append(dict(model=model,case=case,status='PASS',correct=1027,independent_reencryption=True,seconds=o['seconds']))
 write(R/'CONTROLS1167.json',dict(status='PASS' if all(r['status']=='PASS' for r in rows) else 'CAPPED',reduced1164=rows,M2_reduced=extra,partial_crib_oracles=cribchecks,M2_partial_crib_oracles=bankcrib,symmetry_controls=symmetry,faults=faults,mechanism_off=dict(production=prod['status'],mutant=mut['status'],proof='Remove no-double translation avoidance by imposing d=0. The mutant emits a fixed reader glyph twice, which the production law forbids.'),full_key=full))
 if '--skip-old' in sys.argv:return
 # Prior K-rung diagnostic uses only the explicitly named synthetic plant.
 oldtruth=read(ROOT/'generated/cm1164/answers/ladder0.json');oldct=read(ROOT/'generated/cm1164/inputs/ladder0.json')['ciphertext']
 o,s,r=call(dict(ciphertext=oldct,model='M1',supplied_naming=oldtruth['key']['reset']),600,'old1164_K')
 correct=sum(a==b for a,b in zip(sum(oldtruth['plaintext'],[]),sum(o.get('plaintext',[]),[]))) if o['status']=='SAT' else None
 write(R/'K1164_COMPARISON1167.json',dict(seed=1164100000,ZSUCC=compact(o),correct=correct,CP_SAT1164=dict(status='CAPPED',cap_seconds=600),speedup_lower_bound=600/o['seconds'] if o['status']=='SAT' else None,not_fresh_gate_credit=True,seal=pin(G/'outputs/old1164_K.seal.json')))
 clock('stage1_controls_complete',old_K=o['status'],seconds=o.get('seconds'))
if __name__=='__main__':main()
