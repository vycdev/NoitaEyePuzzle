from naming951_native import *
from naming951_parents import standin,structural

def invariants():
 f=Free();rows=[]
 for i,rule in enumerate(RULES):
  clock('stage1_invariants_'+rule);out=(C.c_uint64*4)();start=time.monotonic();rc=f.lib.invariants951(i,20000,951000000+i*10000,out);assert rc==0,(rule,rc)
  row=dict(rule=rule,encryptions=int(out[0]),characters=int(out[1]),prefix_pairs=int(out[2]),warmup_occurrence_checks=int(out[3]),violations=0,seconds=time.monotonic()-start,seed=951000000+i*10000);rows.append(row);write(R/'INVARIANTS_PROGRESS.json',rows)
 write(R/'INVARIANTS.json',dict(rules=rows,total_encryptions=sum(r['encryptions']for r in rows),zero_violations=True,properties=['no adjacent repeats','warmup all-different perfect matching','reset plaintext/ciphertext LCP equality'],proof='NAMING_SPEC.md',full_size=True))

def reduced():
 f=Free();ind=Independent();rng=random.Random(951200000);rows=[];faults=[]
 for ri,rule in enumerate(RULES):
  clock('stage1_reduced_'+rule);w=[rng.randrange(2)for _ in range(6)];h=list(range(83));rng.shuffle(h);pt=[[rng.randrange(27)for _ in range(n)]for n in L];ct=ind.encrypt(pt,w,h,rule)
  route=[p for j in sorted(range(6),key=lambda j:(w[j],j))for p in range(j,83,6)];q=[route.index(h.index(c))for c in range(83)]
  # Four initial positions permuted freely; all others fixed, independently from keyword.
  selected=rng.sample(range(83),4);sites=[q[c]for c in selected];allowed=[[int(p==q[c]or(c in selected and p in sites))for p in range(83)]for c in range(83)]
  expected=[]
  for word in itertools.product(range(2),repeat=6):
   for perm in itertools.permutations(sites):
    qq=q[:]
    for c,p in zip(selected,perm):qq[c]=p
    hh=naming_from_q(list(word),qq);out,ds=ind.decode(ct,list(word),hh,rule)
    if out is not None:expected.append((word,qq,out))
  got=f.run(ct,rule,cap=30,nodes=5000000,domain=2,allowed=allowed,stop=False);assert not got['capped'],got;assert got['leaves']==len(expected),(rule,got,len(expected))
  if expected:assert any(list(x[0])==got['word']and x[1]==got['q']and x[2]==got['plaintext']for x in expected)
  rows.append(dict(rule=rule,tuples=64*24,legal=len(expected),dfs_leaves=got['leaves'],nodes=got['nodes'],sets_count_and_selected_witness_equal=True))
  # Six independent faults, each has a planted satisfying case before mutation.
  fixed=[[int(p==q[c])for p in range(83)]for c in range(83)]
  baseline=f.run(ct,rule,cap=15,nodes=5000000,domain=2,allowed=fixed);assert baseline['status']=='LEGAL'
  if ri==0:bad=[b[:]for b in ct];bad[0][1]=bad[0][0];mut=f.run(bad,rule);fault='adjacent equality'
  elif ri==1:bad=[b[:]for b in ct];bad[0][2]=bad[0][0];mut=f.run(bad,rule);fault='warmup lag2 equality'
  elif ri==2:
   badallowed=[x[:]for x in fixed];badallowed[ct[0][0]]=[int(p==1)for p in range(83)];mut=f.run(ct,rule,domain=2,allowed=badallowed);fault='first label fixed at nonreader'
  elif ri==3:
   badallowed=[x[:]for x in fixed];c0,c1=ct[0][:2];badallowed[c1]=badallowed[c0][:];mut=f.run(ct,rule,domain=2,allowed=badallowed);fault='duplicate initial-site injection'
  elif ri==4:
   badallowed=[x[:]for x in fixed];badallowed[ct[8][-1]]=[0]*83;mut=f.run(ct,rule,domain=2,allowed=badallowed);fault='omitted last-body label domain'
  else:
   bad=[b[:]for b in ct];bad[8][-1]=bad[8][-2];mut=f.run(bad,rule,domain=2,allowed=fixed);fault='last-body illegal return'
  assert mut['status']=='EMPTY',(rule,fault,mut);faults.append(dict(rule=rule,fault=fault,caught=True))
  write(G/f'reduced/{rule}.json',dict(ciphertext=ct,plaintext=pt,word=w,map=h,q=q,selected=selected,allowed=allowed,expected=[dict(word=list(a),q=b,plaintext=c)for a,b,c in expected],result=got))
 write(R/'FREE_EXACTNESS.json',dict(rows=rows,tuples=sum(x['tuples']for x in rows),faults=faults,caught=len(faults),scope='Full83-card deck and A27 readers, binary6-word action domain and4! naming permutations, all9 bodies; no affine or route assumption. Count plus independently decoded selected witness.'))

def power():
 f=Free();ind=Independent();rng=random.Random(951100000);rows=[]
 for ri,rule in enumerate(RULES):
  cases=[]
  for j in range(8):
   seed=951100000+ri*10000+j*100;clock('stage1_power_'+rule+'_'+str(j));rng=random.Random(seed)
   if j<4:
    w=key(seed)[:6];h=list(range(83));rng.shuffle(h);assert nonaffine(h);pt=[[rng.randrange(27)for _ in range(n)]for n in L];ct=ind.encrypt(pt,w,h,rule);answer=dict(word=w,map=h,plaintext=pt)
   else:
    parent=standin(seed,{});ct,cert=structural(parent,seed+1,{});answer=dict(parent=parent,certificate=cert)
   result=f.run(ct,rule);assert j>=4 or result['status']!='EMPTY','FALSE_REJECTION'
   if result['status']=='LEGAL':
    h2=naming_from_q(result['word'],result['q']);assert ind.encrypt(result['plaintext'],result['word'],h2,rule)==ct
   path=G/f'power/{rule}_{j}.json';write(path,dict(ciphertext=ct,answer=answer,result=result));cases.append(dict(index=j,kind='PLANT'if j<4 else'NULL',status=result['status'],nodes=result['nodes'],seconds=result['seconds'],body_depths=result['body_depths'],path=str(path.relative_to(R)),sha256=sha(path),certificate=answer.get('certificate')))
  keep=sum(c['status']!='EMPTY'for c in cases[:4]);reject=sum(c['status']=='EMPTY'for c in cases[4:]);disc=keep==4 and reject>=3
  rows.append(dict(rule=rule,label='DISCRIMINATING'if disc else'NAMING_FREE_TOO_LOOSE',truth_kept=keep,truth_legal=sum(c['status']=='LEGAL'for c in cases[:4]),truth_unknown=sum(c['status']=='UNKNOWN'for c in cases[:4]),nulls_rejected=reject,null_unknown=sum(c['status']=='UNKNOWN'for c in cases[4:]),cases=cases));write(R/'POWER_PILOT.json',dict(rows=rows,frozen_solver_sha256=sha(ROOT/'scripts/naming951_free.cpp'),seed_range=[951100000,951159999],raw_eye_read=False))
if __name__=='__main__':stage('stage1_'+sys.argv[1],{'invariants':invariants,'reduced':reduced,'power':power}[sys.argv[1]])
