"""Synthetic-only tuple/route/physical controls and three deliberate faults."""
from dnam961_native import *
from dnam961_python949 import physical as literal

def main():
 workers=clock('stage2_controls_before');start=time.monotonic();ph=Physical();rows=[];routechecks=0;physicalchars=0
 for A in [30,27]:
  e=LayoutEngine(A);old=Engine(G/('engine942.dylib'if A==30 else'engine946.dylib'),A,'T1')
  # All stable rank representatives, every nominal q, both alphabets. This is
  # an exact check of all layout dependencies, not a random-deck sample.
  for name in IDS:
   for q in parameters(name):
    e.config('T1',name,q)
    for ri,cols in enumerate(ROUTES):
     w=[0]*6;v=0
     for d,j in enumerate(cols):
      if d and cols[d-1]>j:v+=1
      w[j]=v
     out=(C.c_int*83)();e.lib.route961(ri,out);assert list(out)==route(name,w,q),('LAYOUT_SPEC',name,q,ri);routechecks+=1
  for ri,rule in enumerate(RULES):
   seed=961010000+A*1000+ri*10;rng=random.Random(seed);k=[rng.randrange(2)for _ in range(6)]+[rng.randrange(1,83),rng.randrange(83)];pt=split([rng.randrange(A)for _ in range(1027)])
   old=Engine(G/('engine942.dylib'if A==30 else'engine946.dylib'),A,rule)
   base_ct=ph.encrypt(A,rule,pt,k,'BASE',[]);bl,bs=old.labels(base_ct);nl,ns=e.labels(base_ct,rule,'BASE')
   assert bl==nl and bs==[ns['checks'],ns['probes'],ns['tests']]
   inp=dict(A=2,ciphertext=base_ct,labels=bl);total=words(2,bl,[-1]*6);orig=old.search(inp,0,total,30);copy=e.one(base_ct,nl,rule,'BASE',domain=2,cap=30)
   assert not copy['capped']and [(tuple(x[0]),digest(split(x[1])))for x in orig['hits']]==[(tuple(h['key']),digest(h['plaintext']))for h in copy['hits']],('BASE_CATALOGUE',A,rule)
   row=dict(A=A,rule=rule,full_warmup_catalogue=len(bl),reduced_domain=2,word_completions=total,base_tuple_catalogue_exact=True,base_keys=len(copy['hits']),layout_tests=[])
   for name in IDS:
    qs=parameters(name);checks=[]
    for q in dict.fromkeys([qs[0],qs[-1]]):
     ct=ph.encrypt(A,rule,pt,k,name,q)
     # Independent literal pulls and independently copied949 location maps.
     direct,dep=literal(A,rule,pt,k,initial_deck=deck(name,k[:6],q,k[6],k[7]));assert direct==ct
     back,dep=literal(A,rule,ct,k,True,deck(name,k[:6],q,k[6],k[7]));assert back==pt and dep==L;physicalchars+=2054
     labels,ls=e.labels(ct,rule,name,q);out=e.one(ct,labels,rule,name,q,domain=2,cap=30);assert not out['capped']
     expected=[];labelset=set(map(tuple,labels));affines=sorted({(m,o)for r,m,o in labels})
     for w in itertools.product(range(2),repeat=6):
      rid=ROUTES.index(tuple(sorted(range(6),key=lambda j:(w[j],j))))
      for m,o in affines:
       if(rid,m,o)not in labelset:continue
       kk=list(w)+[m,o];txt,d=ph.decode(A,rule,ct,kk,name,q)
       if txt is not None:expected.append(dict(key=kk,q=list(q),plaintext=txt))
     assert signature(out['hits'])==signature(expected),('REFERENCE_CATALOGUE',A,rule,name,q)
     assert any(h['key']==k and h['plaintext']==pt for h in out['hits'])
     checks.append(dict(q=list(q),total=out['total'],legal=len(out['hits']),catalogue_exact=True))
    row['layout_tests'].append(dict(layout=name,checks=checks))
   rows.append(row)
 # Three deliberate test mutants, all expected to disagree on deterministic
 # nonidentity fixtures; correct reference remains fixed and is never tuned.
 A=30;rule='H2';k=key(961019999,A);pt=split([random.Random(961019998+i).randrange(A)for i in range(1027)]);name='KEYWORD_FIRST';q=(1,4,0);ct=ph.encrypt(A,rule,pt,k,name,q);h=ph.h(k,name,q)
 canonical=ph.reference.encrypt(A,rule,pt,k);inv=[h.index(i)for i in range(83)];wrong=[[inv[x]for x in b]for b in canonical];assert wrong!=ct
 wrongparam=ph.encrypt(A,rule,pt,k,name,(1,4,1));assert wrongparam!=ct
 e=LayoutEngine(A);e.config(rule,name,q);ri=ROUTES.index(tuple(sorted(range(6),key=lambda j:(k[j],j))));before=(C.c_int*83)();e.lib.route961(ri,before);e.config(rule,name,(1,4,1));after=(C.c_int*83)();e.lib.route961(ri,after);assert list(before)!=list(after)and list(after)==route(name,k[:6],(1,4,1))
 faults=[dict(fault='wrong renaming direction',caught=wrong!=ct),dict(fault='wrong layout parameter',caught=wrongparam!=ct),dict(fault='stale deck cache after parameter switch',caught=list(before)!=list(after))]
 write(R/'ENGINE_EQUIVALENCE.json',dict(label='PASS',base_parent_engines_identical_bytes=sha(ROOT/'scripts/a30_speed942_engine.cpp')==sha(ROOT/'scripts/a27_speed946_engine.cpp'),rows=rows,all_stable_rank_and_nominal_parameter_routes=routechecks,independent_physical_characters=physicalchars,faults=faults,scope='Exact full warmup tuple catalogues and complete binary-word accepted catalogues versus both parents; complete binary-word accepted catalogues versus independent949 for each layout at first/last q; all q and720stable ranks route-exhaustive. Native action expansion is unchanged; independent literal-deck packets check all six rules/both alphabets. No Eye data.'))
 charge('stage2_synthetic_controls',time.monotonic()-start);clock('stage2_controls_checkpoint',label='PASS',routechecks=routechecks)
if __name__=='__main__':main()
