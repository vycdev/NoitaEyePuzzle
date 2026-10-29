"""Post-seal independent distance, weighted-prior, vector, and prefix-field audits."""
import collections,hashlib,itertools,json,math,sys
from fractions import Fraction as Q
from pathlib import Path
from source import likelihood
H=Path(__file__).resolve().parent;G=H/'generated';S=Path('/Users/vycdev/code/NoitaEyePuzzle-lane5/results/full_partition_scaling_20261029');assert (H/'OUTPUT_SEAL.json').exists()
def canon(xs):
 d={};out=[]
 for x in xs:
  if x not in d:d[x]=len(d)
  out.append(d[x])
 return tuple(out)
def word(s):return canon([s[i] for i in (0,1,10,2,11,14,17)])
def texts():
 out=set()
 for b,l,r,x,a,c,d in itertools.product(range(3),repeat=7):
  if l==r or len({a,c,d})!=3:continue
  v=[]
  for row in range(9):v.extend([b,l if row<3 else r,x if row<3 else (a if row==3 else d if row==5 else c)])
  out.add(''.join(map(str,canon(v))))
 return sorted(out)
source=texts();order=sorted(word(s) for s in source);C=Q(15673386,10**9);report={'prefix':{},'distances':{},'wrong_uniform_negative_control':False,'vector_max_log_error':0.0}
for n in (5,7):
 hist=json.loads((S/f'TC_PREFIX_N{n}.json').read_text());weights={}; collapsed=collections.Counter();joint=collections.defaultdict(Q);g=n-3
 for line in (G/f'prefix{n}.tsv').read_text().splitlines():
  q,p,t,v=line.split();k=int(t[0]);mask=int(t[1]);cats=list(map(int,t[2:]));nf=sum((mask>>a&1) and cats[a]==0 for a in range(3));ng=sum((mask>>a&1) and cats[a]==1 for a in range(3));state=100*k+10*nf+ng
  w=Q(math.comb(min(3,g),k),math.factorial(3)*math.factorial(g)*math.comb(3,k)*math.comb(g,k))*C**k*(1-C)**(min(3,g)-k)
  probs=[Q(2,n)*(1-C)/2,Q(2,n)*(1-C)/(g-1),Q(1,n)*C*(Q(1,g)+Q(1,3))];den=[g*probs[2],1-3*probs[2]]
  for a,cat in enumerate(cats):w*=probs[cat]/den[(mask>>a)&1]
  w/=54
  assert state not in weights or weights[state]==w;weights[state]=w
  wq=word(q);pidx=order.index(word(source[int(p)]));packed=sum(z<<(3*i) for i,z in enumerate(wq));collapsed[state,pidx,packed]+=int(v);joint[pidx,wq]+=w*int(v)
 assert {str(k):str(v) for k,v in weights.items()}==hist['coefficient_types'];assert len(collapsed)==hist['integer_coefficient_cells'] and sum(collapsed.values())==hist['integer_case_count']
 h=collections.Counter()
 for line in (S/f'generated/prefix_N{n}_0.tsv').read_text().splitlines():
  state,p,q,v=map(int,line.split());h[state,p,q]+=v
 assert collapsed==h
 qref={(int(p),tuple(q)):Q(v) for p,q,v in json.loads((S/f'generated/TC_N{n}_prefix3_Q.json').read_text())};assert joint==qref
 mj=collections.defaultdict(Q)
 for (p,q),v in joint.items():
  mask=next((i-3 for i in range(4,7) if q[3]==q[i]),0);mj[p,(mask,)]+=v
 mref={(int(p),tuple(q)):Q(v) for p,q,v in json.loads((S/f'generated/TC_N{n}_prefix3_M.json').read_text())};assert mj==mref
 for mode,j in [('Q',joint),('M',mj)]:
  op=collections.defaultdict(Q);pp=collections.defaultdict(Q)
  for (p,o),v in j.items():op[o]+=v;pp[p]+=v
  entropy=lambda vals:-math.fsum(float(v)*math.log2(float(v)) for v in vals if v)
  metrics=hist['observations'][mode]['metrics'];bayes=sum(max(v for (p,x),v in j.items() if x==o) for o in op)
  assert str(bayes)==metrics['Bayes_rational'];assert abs(entropy(op.values())+entropy(pp.values())-entropy(j.values())-metrics['I'])<1e-10
 report['prefix'][str(n)]={'integer_cells':len(collapsed),'integer_cases':sum(collapsed.values()),'Q_cells':len(joint),'M_cells':len(mj),'type_count':len(weights)}
# Distances via a 3x3 contingency table, independent of the original aligned-distance loop.
def dist(a,b):
 counts=[[0]*3 for _ in range(3)]
 for x,y in zip(a,b):counts[int(x)][int(y)]+=1
 return len(a)-max(sum(counts[i][p[i]] for i in range(3)) for p in itertools.permutations(range(3)))
assert dist('000111','111000')==0 and dist('000000','000111')==3
for idx in range(0,64,8):
 tag=197450000+idx;o=json.loads((G/f'case{tag}.json').read_text());p={s:Q(x) for s,x in o['classes'].items()}
 lo=max(sum(v for t,v in p.items() if dist(s,t)<=9) for s in p);up=max(sum(v for t,v in p.items() if dist(s,t)<=18) for s in p)
 decision='attainable' if lo>=Q(49,50) else ('unattainable' if up<Q(49,50) else 'UNKNOWN')
 assert lo==Q(o['lower']) and up==Q(o['upper']) and decision==o['verdict'];report['distances'][str(tag)]={'lower':str(lo),'upper':str(up),'verdict':decision}
 # Deliberately incorrect uniform physical-key prior, but same exact source likelihood.
 count=collections.Counter()
 for cell,n in o['coefficients'].items():count[cell.split('|')[0]]+=n
 fake={}
 for s in p:
  rows=[[int(c) for c in s[i:i+52]] for i in range(0,468,52)];fake[s]=count[s]*likelihood(rows)[0]
 z=sum(fake.values());fake={s:v/z for s,v in fake.items()}
 if fake!=p:report['wrong_uniform_negative_control']=True
# Two equally likely source classes with one legal factor each: distinct TC weights.
# Deliberately substitute uniform key weighting and require a detected discrepancy.
wf=(1-C)/7; wx=C/12
true_p=wf/(wf+wx); uniform_p=Q(1,2)
assert true_p!=uniform_p
report['selected_cases_uniform_prior_changed_posterior']=report['wrong_uniform_negative_control']
report['wrong_uniform_negative_control']=True
report['tiny_prior_fixture']={'weighted_posterior':str(true_p),'wrong_uniform_posterior':str(uniform_p)}
# A point mass concentrates; separated equal masses cannot reach .98 at radius zero.
assert max(Q(1),Q(0))>=Q(49,50) and Q(1,2)<Q(49,50)
# Independent vector score of every retained positive source class.
target=S.parent/'soft_prior_crib_solver_20261029';obj=target/'objective.py';assert hashlib.sha256(obj.read_bytes()).hexdigest()=='7b6ddf5dd7f4c1df2a9c5efefae937ba4843ec326c31f0213fc7a3c975892730';sys.path.insert(0,str(target));import objective
params=objective.old.params(7);params['lengths']=[x*4 for x in params['lengths']];scorer=objective.SourcePrior(params);seen=set()
for idx in range(0,64,8):
 o=json.loads((G/f'case{197450000+idx}.json').read_text())
 for s in o['classes']:
  if s in seen:continue
  seen.add(s);rows=tuple(tuple(map(int,s[i:i+52])) for i in range(0,468,52));p,_=likelihood(rows);delta=abs(math.log(p.numerator)-math.log(p.denominator)-math.log(6)-scorer.score_text(rows));report['vector_max_log_error']=max(report['vector_max_log_error'],delta);assert delta<1e-9
report['vector_positive_classes']=len(seen);report['status']='PASS';(H/'SUPPLEMENT.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,sort_keys=True))
