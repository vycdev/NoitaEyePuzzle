"""Independent cell-statistic, polynomial mass and labelled-row oracles; strict finalizer."""
import itertools,collections,math,copy,json
from fractions import Fraction as F
from pathlib import Path
from inputs267 import load,dump,digest

def statistic(ns,x):
 N=sum(ns);K=sum(x)
 if K in (0,N) or len(ns)==1:return F(0)
 t=F(0)
 for n,a in zip(ns,x):
  for count,total in ((a,K),(n-a,N-K)):
   expected=F(n*total,N);t+=(count-expected)**2/expected
 return t

def distribution(ns,K):
 # Polynomial coefficient extraction in event-count degree and exact statistic.
 N=sum(ns)
 if K in (0,N) or len(ns)==1:return {F(0):math.comb(N,K)}
 D={(0,F(0)):1};processed=0
 for n in ns:
  E=collections.defaultdict(int);processed+=n
  for (k,t),weight in D.items():
   for a in range(max(0,K-k-(N-processed)),min(n,K-k)+1):
    cell=F(0)
    for count,total in ((a,K),(n-a,N-K)):
     expected=F(n*total,N);cell+=(count-expected)**2/expected
    E[k+a,t+cell]+=weight*math.comb(n,a)
  D=E
 return {t:w for (k,t),w in D.items() if k==K}
def exact_again(nslist,xlist):
 D={F(0):1};den=1
 for ns,x in zip(nslist,xlist):
  K=sum(x);den*=math.comb(sum(ns),K);E=collections.defaultdict(int)
  for t,w in distribution(ns,K).items():
   for u,v in D.items():E[t+u]+=w*v
  D=E
 assert sum(D.values())==den
 T=sum(statistic(n,x) for n,x in zip(nslist,xlist));p=F(sum(w for t,w in D.items() if t>=T),den)
 return p,F(D[max(D)],den)
def labelled_distribution(ns,K):
 books=[j for j,n in enumerate(ns) for _ in range(n)];D=collections.Counter()
 for subset in itertools.combinations(range(len(books)),K):
  ct=collections.Counter(books[i] for i in subset);D[statistic(ns,[ct[j] for j in range(len(ns))])]+=1
 return dict(D)

def groups(rows,co,response):
 rr=[r for r in rows if r['cohort']==co];nss=[];xss=[]
 for lang in sorted(set(r['language'] for r in rr)):
  z=[r for r in rr if r['language']==lang];bs=sorted(set(r['book'] for r in z));ns=[];xs=[]
  for b in bs:
   g=[r for r in z if r['book']==b];ns.append(len(g));xs.append(sum(bool(r[response]) for r in g))
  nss.append(ns);xss.append(xs)
 return nss,xss

def independent_holm(tests):
 order=sorted(tests,key=lambda t:(F(t['p_fraction']),t['cohort'],t['response']));running=F(0);result={}
 for rank,t in enumerate(order):
  adjusted=min(F(1),F(t['p_fraction'])*(len(tests)-rank));running=max(running,adjusted);result[t['cohort'],t['response']]=running
 return result

def tables(rows,tests):
 tmap={(t['cohort'],t['response']):t for t in tests};book=[];langrows=[];cohort=[]
 for co in sorted(set(r['cohort'] for r in rows)):
  rr=[r for r in rows if r['cohort']==co]
  for response in ('corner','onset'):
   t=tmap[co,response];events=sum(r[response] for r in rr);effects=[]
   for language in sorted(set(r['language'] for r in rr)):
    z=[r for r in rr if r['language']==language];ev=sum(r[response] for r in z);rates=[]
    for b in sorted(set(r['book'] for r in z)):
     g=[r for r in z if r['book']==b];a=sum(r[response] for r in g);n=len(g);rest=len(z)-n;rates.append(a/n)
     book.append(dict(cohort=co,step=rr[0]['step'],response=response,language=language,book=b,events=a,n=n,rate=a/n,leave_one_book_out_events=ev-a,leave_one_book_out_n=rest,leave_one_book_out_rate=(ev-a)/rest if rest else None,p=t['p'],holm_p=t['holm_p'],reject_01=t['reject_01']))
    degen=ev in (0,len(z)) or len(rates)==1
    effects.append(dict(language=language,n=len(z),events=ev,rate=ev/len(z),degenerate=degen,book_rate_range=max(rates)-min(rates)))
    langrows.append(dict(cohort=co,response=response,language=language,n=len(z),events=ev))
   cohort.append(dict(t,events=events,n=len(rr),rate=events/len(rr),language_effects=effects,pearson_V=math.sqrt(t['statistic']/len(rr))))
 return book,cohort,langrows

def write_bundle(path,rows,tests,evidence,worker_exit=0):
 path=Path(path);path.mkdir(parents=True,exist_ok=True)
 with (path/'rows.jsonl').open('w') as f:
  for r in rows:f.write(json.dumps(r,sort_keys=True)+'\n')
 dump(path/'tests.json',tests);dump(path/'evidence.json',evidence)
 for name,data in zip(('BOOK_TABLE.json','COHORT_TABLE.json','LANGUAGE_RATES.json'),tables(rows,tests)):dump(path/name,data)
 dump(path/'footer.json',dict(rows=len(rows),tests=len(tests),row_digest=digest(rows),test_digest=digest(tests),worker_exit=worker_exit,complete=True,evidence_digest=digest(evidence)))

def finalize(path,expected_rows,expected_menu,expected_design,deep=True):
 path=Path(path);report=dict(status='INCOMPLETE',reasons=[])
 try:
  footer=load(path/'footer.json');rows=[json.loads(l) for l in (path/'rows.jsonl').read_text().splitlines()];tests=load(path/'tests.json');evidence=load(path/'evidence.json')
  assert footer['worker_exit']==0,'worker failure';assert footer['complete'],'incomplete marker'
  assert len(rows)==expected_rows==footer['rows'],'missing/extra row'
  assert len({r['uid'] for r in rows})==len(rows),'duplicate row'
  assert {(t['cohort'],t['response']) for t in tests}==set(expected_menu) and len(tests)==len(expected_menu)==footer['tests'],'missing/duplicate test'
  assert digest(rows)==footer['row_digest'] and digest(tests)==footer['test_digest'] and digest(evidence)==footer['evidence_digest'],'hash mismatch'
  margins=collections.Counter((r['cohort'],r['language'],r['book']) for r in rows);assert dict(margins)==expected_design,'book margin mismatch'
  seen_units=set()
  for r in rows:
   for field in ('key_semantic_sha256','plaintext_sha256','baseline_source_hash','source_trial','key_trial'):
    if r.get(field) is not None:
     u=(r['cohort'],field,r[field]);assert u not in seen_units,'duplicate whole unit';seen_units.add(u)
  decisions=independent_holm(tests);exact_n=0
  for t in tests:
   ns,x=groups(rows,t['cohort'],t['response']);T=sum(statistic(n,a) for n,a in zip(ns,x))
   assert T==F(t['score'],t['scale'])+F(t['constant']) and float(T)==t['statistic'],'statistic mismatch'
   assert t['p']==float(F(t['p_fraction'])),'p float mismatch'
   if 'attainable_tied_floor' in t:assert t['attainable_tied_floor']==maximum_floor_vertices(ns,x),'maximum tie floor mismatch'
   if t['method']=='exact' and deep:
    p,floor=exact_again(ns,x);assert p==F(t['p_fraction']),'exact tail mismatch';assert str(floor)==t['attainable_tied_floor'],'attainable floor mismatch';exact_n+=1
   elif t['method']=='Monte Carlo':
    h=evidence[t['cohort']]['histograms'][t['response']];assert sum(v for s,v in h)==t['B'],'truncated MC stream'
    ex=sum(v for s,v in h if s>=t['score']);ties=sum(v for s,v in h if s==t['score'])
    assert ex==t['exceedances'] and ties==t['ties'],'MC tail mismatch'
    assert F(t['p_fraction'])==F(ex+1,t['B']+1),'plus-one mismatch'
   h=decisions[t['cohort'],t['response']];assert float(h)==t['holm_p'] and (h<=F(1,100))==t['reject_01'],'decision mismatch'
  new=tables(rows,tests)
  for name,data in zip(('BOOK_TABLE.json','COHORT_TABLE.json','LANGUAGE_RATES.json'),new):assert load(path/name)==data,'table mismatch '+name
  byuid={r['uid']:r for r in rows};sample_n=0
  for co,ev in evidence.items():
   ts={t['response']:t for t in tests if t['cohort']==co}
   for sample in ev['samples']:
    for response,t in ts.items():
     T=F(0)
     for g in sample['groups']:
      original=[byuid[u] for u in g['uids']];perm=g['permutation'];assert sorted(perm)==list(range(len(original)))
      bs=sorted(set(r['book'] for r in original));ns=[];xs=[]
      for b in bs:
       inds=[j for j,r in enumerate(original) if r['book']==b];ns.append(len(inds));xs.append(sum(original[perm[j]][response] for j in inds))
      T+=statistic(ns,xs)
     assert T==F(sample['scores'][response],t['scale'])+F(t['constant']),'allocation score mismatch'
     obs=F(t['score'],t['scale'])+F(t['constant']);assert (T>=obs)==sample['tail'][response],'allocation tie mismatch';sample_n+=1
  report=dict(status='PASS',rows=len(rows),tests=len(tests),book_cells=len(new[0]),exact_tails_second_engine=exact_n,labelled_sample_decisions=sample_n)
 except (AssertionError,FileNotFoundError,KeyError,ValueError,TypeError) as e:
  report['reasons'].append(str(e));
  if not isinstance(e,FileNotFoundError):report['status']='DISCREPANCY'
 dump(path/'FINALIZER.json',report);return report

def audit_pilot(ns_by_design,rows,evidence):
 fixed=0;allocations=0;emap={(e['design'],e['effect'],e['control'],e['replicate']):e for e in evidence}
 for r in rows:
  if r['replicate']>=8:continue
  ns=ns_by_design[r['design']];x=r['x'];T=sum(statistic(n,a) for n,a in zip(ns,x));assert str(T)==r['statistic']
  if r['method']=='exact':p,_=exact_again(ns,x)
  else:
   e=emap[r['design'],r['effect'],r['control'],r['replicate']];s=e['null_sorted'];scale=e['scale'];c=F(e['constant']);boundary=(T-c)*scale;assert boundary.denominator==1
   # Independent Python tally rather than NumPy searchsorted.
   count=sum(v>=boundary.numerator for v in s);p=F(1+count,len(s)+1)
   for j in range(4):
    aa=[a[j] for a in e['first_allocations']];U=sum(statistic(n,a) for n,a in zip(ns,aa));z=(U-c)*scale;assert z.denominator==1 and z.numerator in s;allocations+=1
  assert p==F(r['p_fraction']) and (p<=F(1,4000))==r['reject'];fixed+=1
 return dict(status='PASS',fixed_decisions=fixed,fixed_allocations=allocations)

def maximum_floor_vertices(nslist,xlist):
 """Independent convex-polytope vertex oracle; no count-score DP reuse."""
 mass=1;den=1
 for ns,x in zip(nslist,xlist):
  K=sum(x);N=sum(ns);den*=math.comb(N,K)
  if K in (0,N) or len(ns)==1:mass*=math.comb(N,K);continue
  vertices=set()
  for free in range(len(ns)):
   rest=[j for j in range(len(ns)) if j!=free]
   for bounds in itertools.product((0,1),repeat=len(rest)):
    v=[0]*len(ns)
    for j,b in zip(rest,bounds):v[j]=b*ns[j]
    v[free]=K-sum(v)
    if 0<=v[free]<=ns[free]:vertices.add(tuple(v))
  values={v:statistic(ns,v) for v in vertices};maximum=max(values.values());mass*=sum(math.prod(math.comb(n,a) for n,a in zip(ns,v)) for v,t in values.items() if t==maximum)
 return str(F(mass,den))
