"""Independent finite exact-set oracle, faults and full physical replay."""
from fnc972_common import *
from fnc972_native import Engine
from fnc972_reference import encrypt,decode,maps

def sig(h):return(tuple(h['word']),tuple(h['q']),tuple(tuple(v)for v in h['plaintext']))
def run():
 eng=Engine();rows=[];faults=[];rng=random.Random(972010000)
 for ri,rule in enumerate(RULES):
  for A,N in [(3,11),(4,13)]:
   for rep in range(3):
    w=[rng.randrange(2)for _ in range(6)];q=list(range(N));rng.shuffle(q);pt=[[rng.randrange(A)for _ in range(9)],[rng.randrange(A)for _ in range(8)]];ct=encrypt(pt,w,q,rule,A,N);selected=rng.sample(range(N),3);sites=[q[c]for c in selected];allowed=[[int(p==q[c]or(c in selected and p in sites))for p in range(N)]for c in range(N)]
    crib=[row[:[0,3,6][rep]]for row in pt];expected=set();trials=0
    for word in itertools.product(range(2),repeat=6):
     for perm in itertools.permutations(sites):
      qq=q[:]
      for c,p in zip(selected,perm):qq[c]=p
      text=decode(ct,word,qq,rule,A,N);trials+=1
      if text is not None and all(row[:len(pr)]==pr for row,pr in zip(text,crib)):expected.add((word,tuple(qq),tuple(tuple(v)for v in text)))
    z=eng.run(ct,rule,A,crib,cap=20,maxhits=0,N=N,domain=2,allowed=allowed,canonical=False);got=set(map(sig,z['hits']));assert z['exhaustive']and got==expected,('FAILED_CONTROL',rule,A,rep,len(expected),len(got),z['status'])
    for h in z['hits']:assert encrypt(h['plaintext'],h['word'],h['q'],rule,A,N)==ct
    rows.append(dict(rule=rule,A=A,N=N,rep=rep,trials=trials,keys=len(got),text_classes=len({h[2]for h in got}),nodes=z['stats']['nodes'],exact_key_and_text_sets=True));write(G/f'controls/{rule}_{A}_{rep}.json',dict(ciphertext=ct,crib=crib,allowed=allowed,result=z,expected=[list(x)for x in sorted(expected)]))
  # Six independently satisfiable faults checked across six rules.
  fixed=[[int(p==q[c])for p in range(N)]for c in range(N)];baseline=eng.run(ct,rule,A,pt,cap=10,maxhits=0,N=N,domain=2,allowed=fixed,canonical=False);assert baseline['hits']and baseline['exhaustive']
  bad=[r[:]for r in ct];badcrib=[r[:]for r in pt];badallow=[r[:]for r in fixed]
  if ri==0:bad[0][1]=bad[0][0];fault='adjacent equal output'
  elif ri==1:badcrib[1][0]=(badcrib[1][0]+1)%A;fault='wrong reset opening letter'
  elif ri==2:badallow[ct[0][0]]=[0]*N;fault='empty required naming domain'
  elif ri==3:badallow[ct[0][1]]=badallow[ct[0][0]][:];fault='two labels forced to one site'
  elif ri==4:bad[1][-1]=(bad[1][-1]+1)%N;fault='wrong final output'
  else:badcrib[0][-1]=(badcrib[0][-1]+1)%A;fault='wrong final known plaintext letter'
  mut=eng.run(bad,rule,A,badcrib,cap=10,maxhits=0,N=N,domain=2,allowed=badallow,canonical=False);assert mut['status']=='EMPTY',('FAILED_CONTROL_FAULT',rule,fault,mut['status']);faults.append(dict(rule=rule,fault=fault,caught=True))
  clock('stage1_reduced_checkpoint',rule=rule,exact_cases=len(rows),faults=len(faults))
 full=[]
 for ri,rule in enumerate(RULES):
  for A in [27,30]:
   rr=random.Random(972020000+ri*100+A);w=[rr.randrange(A)for _ in range(6)];q=list(range(83));rr.shuffle(q);pt=[[rr.randrange(A)for _ in range(n)]for n in L];ct=encrypt(pt,w,q,rule,A);allowed=[[int(p==q[c])for p in range(83)]for c in range(83)]
   # Supplied naming and binary word controls exercise unknown-key path machinery.
   wb=[x%2 for x in w];cb=encrypt(pt,wb,q,rule,A);z=eng.run(cb,rule,A,[row[:30]for row in pt],cap=15,maxhits=0,domain=2,allowed=allowed,canonical=False);assert z['exhaustive']and any(h['word']==wb and h['plaintext']==pt for h in z['hits']),('FAILED_CONTROL_FULL',rule,A,z['status'])
   for h in z['hits']:assert encrypt(h['plaintext'],h['word'],h['q'],rule,A)==cb
   # Confirm all action-period aliases against independent Python, full words.
   canonical=[w[j]%(12 if rule=='H2'else(3 if j<3 else 4)if rule=='H3'else 13 if rule=='B3'else 16 if rule=='L1'else A)for j in range(6)]
   assert maps(rule,A,w)==maps(rule,A,canonical)
   full.append(dict(rule=rule,A=A,characters=1027,legal=len(z['hits']),planted_found=True,all_physical_reencryptions=True,aliases_equal=True))
 write(R/'CONTROLS.json',dict(label='ENGINE_SOUND',reduced=rows,tuple_trials=sum(r['trials']for r in rows),exact_set_cases=len(rows),faults=faults,faults_caught=len(faults),full=full,physical_keys=sum(r['legal']for r in full),scope='Exact nominal key/naming/text sets on N11/A3 and N13/A4, binary six-digit word, three freely permutable labels, full remaining naming fixed; production unobserved-label permutations represented symbolically.'))
if __name__=='__main__':stage('stage1_controls',run)
