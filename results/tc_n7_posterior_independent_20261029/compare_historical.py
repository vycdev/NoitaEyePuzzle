"""Post-seal exact comparison; reads only the specified step197 numeric files."""
import collections,hashlib,itertools,json,math,sys
from fractions import Fraction as Q
from pathlib import Path
H=Path(__file__).resolve().parent;G=H/'generated';S=Path('/Users/vycdev/code/NoitaEyePuzzle-lane5/results/full_partition_scaling_20261029')
if not (H/'OUTPUT_SEAL.json').is_file():raise RuntimeError('outputs must be sealed before historical comparison')
manifest={r['path']:r for r in json.loads((S/'GENERATED_MANIFEST.json').read_text())['files']}
def historical(rel):
 p=S/rel;m=manifest[rel];b=p.read_bytes();assert len(b)==m['bytes'] and hashlib.sha256(b).hexdigest()==m['sha256'];return b.decode()
def canonical(xs):
 d={};o=[]
 for x in xs:
  if x not in d:d[x]=len(d)
  o.append(d[x])
 return tuple(o)
def word(s):return canonical([s[i] for i in (0,1,10,2,11,14,17)])
def texts():
 out=set()
 for b,l,r,x,a,c,d in itertools.product(range(3),repeat=7):
  if l==r or len({a,c,d})!=3:continue
  vals=[]
  for row in range(9):vals.extend([b,l if row<3 else r,x if row<3 else (a if row==3 else d if row==5 else c)])
  out.add(''.join(map(str,canonical(vals))))
 return sorted(out)
source=texts();srcword=sorted(word(s) for s in source);assert len(source)==len(set(srcword))==54
own=collections.Counter()
for line in (G/'prefix7.tsv').read_text().splitlines():
 q,p,t,v=line.split();k=int(t[0]);mask=int(t[1]);cats=list(map(int,t[2:]));nf=sum((mask>>a&1) and cats[a]==0 for a in range(3));ng=sum((mask>>a&1) and cats[a]==1 for a in range(3));state=100*k+10*nf+ng
 w=word(q);packed=sum(x<<(3*i) for i,x in enumerate(w));own[state,srcword.index(word(source[int(p)])),packed]+=int(v)
hist=collections.Counter()
for line in historical('generated/prefix_N7_0.tsv').splitlines():
 s,p,q,c=map(int,line.split());hist[s,p,q]+=c
diffs=[]
if own!=hist:diffs.append({'prefix_coefficient_cells_different':sum(own[k]!=hist[k] for k in own.keys()|hist.keys())})
ours=json.loads((G/'prefix7.json').read_text());joint={}
for key,val in ours['joint'].items():
 q,p=key.split(':');joint[(srcword.index(word(source[int(p)])),word(q))]=Q(val)
reference={(int(p),tuple(q)):Q(v) for p,q,v in json.loads(historical('generated/TC_N7_prefix3_Q.json'))}
if joint!=reference:diffs.append({'prefix_joint_cells_different':sum(joint.get(k)!=reference.get(k) for k in joint.keys()|reference.keys())})
for idx in range(0,64,8):
 tag=197450000+idx;ours=json.loads((G/f'case{tag}.json').read_text());ref=json.loads(historical(f'generated/posterior/case{tag}.json'))
 histmass={''.join(map(str,r['plaintext'])):Q(r['posterior']) for r in ref['normalized_weights']};ourmass={k:Q(v) for k,v in ours['classes'].items()}
 case=[]
 if ourmass!=histmass:case.append('class masses')
 for a,b in [('bayes','Bayes_class_exact'),('lower','ball_lower_exact'),('upper','ball_upper_exact')]:
  if Q(ours[a])!=Q(ref[b]):case.append(a)
 if Q(ours['likelihood_sum'])/35!=Q(ref['marginal_named_q_probability']):case.append('marginal likelihood')
 if ours['all_classes']!=ref['complete_plaintext_classes'] or len(ourmass)!=ref['positive_classes']:case.append('class counts')
 verdict='attainable' if ref['posterior98_attainable'] else 'unattainable' if ref['posterior98_unattainable'] else 'UNKNOWN'
 if ours['verdict']!=verdict:case.append('ball verdict')
 ent=-math.fsum(float(v)*math.log2(float(v)) for v in ourmass.values())
 if abs(ent-ref['conditional_entropy'])>1e-10:case.append('entropy')
 ourcoef=collections.Counter()
 for key,count in ours['coefficients'].items():
  text,k,mask,cats=key.split('|');k=int(k);mask=int(mask);cats=list(map(int,cats));nf=sum((mask>>a&1) and cats[a]==0 for a in range(3));ng=sum((mask>>a&1) and cats[a]==1 for a in range(3));ourcoef[(100*k+10*nf+ng,text)]+=count
 refcoef=collections.Counter()
 for line in historical(f'generated/posterior/case{tag}.tsv').splitlines():
  state,text,count,*_=line.split('\t');refcoef[int(state),text]+=int(count)
 if ourcoef!=refcoef:case.append('integer coefficient cells')
 if case:diffs.append({'tag':tag,'fields':case})
 print(tag,ours['verdict'],'differences',case,flush=True)
result={'status':'PASS' if not diffs else 'DISCREPANCY','differences':diffs,'prefix_cells':len(own),'posterior_cases':8,'exact_comparisons':'prefix coefficients and Q joint; posterior coefficients, classes, likelihood, Bayes, ball; entropy tolerance 1e-10'}
(H/'COMPARISON.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result),flush=True)
if diffs:sys.exit(1)
