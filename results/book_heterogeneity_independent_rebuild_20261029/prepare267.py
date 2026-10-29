import itertools,collections,math,copy,shutil
from pathlib import Path
from fractions import Fraction as F
import numpy as np
from inputs267 import dump,load,digest
from engine267 import exact,pearson,sample_whole,holm
from audit267 import distribution,labelled_distribution,exact_again,write_bundle,finalize

def prepare(root,menu):
 tiny=[]
 for ns in [(2,2),(1,2,2),(3,),(1,1),(2,3,1),(1,3)]:
  N=sum(ns)
  for K in range(N+1):
   D=labelled_distribution(ns,K);assert D==distribution(ns,K)
   books=[i for i,n in enumerate(ns) for _ in range(n)]
   for inds in itertools.combinations(range(N),K):
    x=[sum(books[j]==i for j in inds) for i in range(len(ns))];a=exact([ns],[x]);b,floor=exact_again([ns],[x]);assert F(a['p_fraction'])==b and a['attainable_tied_floor']==str(floor)
   tiny.append(dict(ns=ns,K=K,labelled_subsets=math.comb(N,K)))
 # Confounded languages contribute zero separately; no pooled-language test.
 assert pearson([3],[2])+pearson([3],[0])==0
 for ns,x in [([2,3,1],[1,2,0]),([2,2],[1,1])]:assert pearson(ns,x)==pearson(ns,[n-a for n,a in zip(ns,x)])
 # Whole paired vector tiny law: every labelled permutation exactly, duplicate values retain multiplicity.
 rows=[dict(uid=str(i),book=i//2,language='en',cohort='tiny',corner=i<3,onset=i<1,step=0) for i in range(6)]
 joint=collections.Counter()
 for perm in itertools.permutations(range(6)):
  scores=[]
  for response in ('corner','onset'):
   x=[sum(rows[perm[i]][response] for i in range(b*2,(b+1)*2)) for b in range(3)];scores.append(str(pearson([2]*3,x)))
  joint[tuple(scores)]+=1
 # Independently sample Python random.shuffle rather than the production NumPy sampler.
 import random
 rng=random.Random(267000000);seen=collections.Counter();N=65536
 for _ in range(N):
  p=list(range(6));rng.shuffle(p);scores=[]
  for response in ('corner','onset'):
   x=[sum(rows[p[i]][response] for i in range(b*2,(b+1)*2)) for b in range(3)];scores.append(str(pearson([2]*3,x)))
  seen[tuple(scores)]+=1
 band=math.sqrt(math.log(2*len(joint)/.001)/(2*N));deviation=max(abs(seen[k]/N-v/math.factorial(6)) for k,v in joint.items());assert deviation<=band
 # Actual production sampler checked independently on the tiny law's response tails.
 sim,samples,hist=sample_whole(rows,[267000000,9],B=65536)
 for response in ('corner','onset'):
  ex=exact([[2]*3],[[sum(r[response] for r in rows if r['book']==b) for b in range(3)]])
  assert abs(sim[response]['exceedances']/65536-ex['p'])<=band
 # Full 40-test grids through actual exporter and finalizer.
 cohos=sorted(set(c for c,r in menu));rr=[]
 for co in cohos:
  for lang in ('en','fi'):
   for i in range(6):rr.append(dict(uid=f'{co}|{lang}|{i}',cohort=co,language=lang,book=i//2,corner=i<3,onset=i==0,step=0,key_semantic_sha256=f'{co}|{lang}|{i}'))
 expected=collections.Counter((r['cohort'],r['language'],r['book']) for r in rr)
 tests=[]
 for co,response in menu:
  ex=exact([[2]*3,[2]*3],[[1,2,0],[1,2,0]] if response=='corner' else [[1,0,0],[1,0,0]])
  # Populate counts from rows, so the fixtures use a genuinely complete grid.
  x=[[sum(r[response] for r in rr if r['cohort']==co and r['language']==la and r['book']==b) for b in range(3)] for la in ('en','fi')]
  ex=exact([[2]*3,[2]*3],x);tests.append(dict(ex,cohort=co,response=response,step=0))
 holm(tests);base=root/'rehearsal';receipts={}
 def trial(name,rs,ts,mutate=None,ev=None,exitcode=0):
  path=base/name;write_bundle(path,rs,ts,ev or {},exitcode)
  if mutate:mutate(path)
  receipt=finalize(path,len(rr),menu,dict(expected));receipts[name]=receipt;return receipt
 assert trial('PASS',rr,tests)['status']=='PASS'
 zero=copy.deepcopy(rr)
 for r in zero:r['corner']=False;r['onset']=False
 ztests=[dict(exact([[2]*3,[2]*3],[[0]*3,[0]*3]),cohort=co,response=response,step=0) for co,response in menu];holm(ztests)
 assert trial('all_degenerate',zero,ztests)['status']=='PASS'
 def rehash(path):
  f=load(path/'footer.json');rs=[__import__('json').loads(l) for l in (path/'rows.jsonl').read_text().splitlines()];ts=load(path/'tests.json');ev=load(path/'evidence.json');f.update(row_digest=digest(rs),test_digest=digest(ts),evidence_digest=digest(ev));dump(path/'footer.json',f)
 mutations={
 'missing_footer':lambda p:(p/'footer.json').unlink(),
 'missing_book':lambda p:(p/'BOOK_TABLE.json').unlink(),
 'missing_test':lambda p:dump(p/'tests.json',load(p/'tests.json')[:-1]),
 'truncated_rows':lambda p:(p/'rows.jsonl').write_text((p/'rows.jsonl').read_text()[:-9]),
 }
 for name,mut in mutations.items():assert trial(name,rr,tests,mut)['status']!='PASS'
 dup=rr+[rr[0]];assert trial('duplicate_row',dup,tests)['status']!='PASS'
 du=copy.deepcopy(rr);du[1]['key_semantic_sha256']=du[0]['key_semantic_sha256'];assert trial('duplicate_unit',du,tests)['status']!='PASS'
 assert trial('worker_failure',rr,tests,exitcode=7)['status']!='PASS'
 for name in ('margin','statistic','tail','decision'):
  rs=copy.deepcopy(rr);ts=copy.deepcopy(tests)
  if name=='margin':rs[0]['book']=999
  if name=='statistic':ts[0]['score']+=1;ts[0]['statistic']=float(F(ts[0]['score'],ts[0]['scale'])+F(ts[0]['constant']))
  if name=='tail':ts[0]['p_fraction']='1/100000';ts[0]['p']=.00001
  if name=='decision':ts[0]['reject_01']=not ts[0]['reject_01']
  assert trial('corrupt_'+name+'_valid_hash',rs,ts)['status']!='PASS'
 # MC route with shared draw evidence; coherent tail corruption and truncated stream.
 mtests=[];evidence={}
 for ci,co in enumerate(cohos):
  m,s,h=sample_whole([r for r in rr if r['cohort']==co],[267000000,10,ci],B=63);evidence[co]=dict(samples=s,histograms=h)
  for response in ('corner','onset'):mtests.append(dict(m[response],cohort=co,response=response,step=0))
 holm(mtests);assert trial('MC_PASS',rr,mtests,ev=evidence)['status']=='PASS'
 broken=copy.deepcopy(evidence);broken[cohos[0]]['histograms']['corner'][0]=(broken[cohos[0]]['histograms']['corner'][0][0],0)
 assert trial('truncated_MC_valid_hash',rr,mtests,ev=broken)['status']!='PASS'
 bad=copy.deepcopy(mtests);bad[0]['exceedances']-=1;bad[0]['p_fraction']=str(F(bad[0]['exceedances']+1,64));bad[0]['p']=float(F(bad[0]['p_fraction']));assert trial('corrupt_MC_tail_valid_hash',rr,bad,ev=evidence)['status']!='PASS'
 return dict(status='PASS',tiny_cases=tiny,independent_sampler=dict(draws=N,categories=len(joint),family_error_bound=.001,predeclared_Hoeffding_band=band,max_deviation=deviation),rehearsals=receipts)
