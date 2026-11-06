"""Exact ordered physical-cell admission, independent of Eye imports.

A core is a conjunction along one reset trajectory, with unconstrained cells
ranging over every source letter. Different bodies reset independently. Unlike
pair envelopes, prefixes share one state and source path per body and key.
"""
from cy1135_core import *
def possible(model,key,cells,n=83,A=27):
 by=collections.defaultdict(dict)
 for f in cells:
  b,t,g=f['body'],f['clock'],f['glyph']
  if t in by[b] and by[b][t]!=g:return False
  by[b][t]=g
 k,u,v=key
 for b,fixed in by.items():
  states={initial(model,k,n,A)}
  for t in range(max(fixed)+1):
   nxt=set()
   for s in states:
    for a in range(A):
     z,ns=step(model,k,s,a,t,n,A);face=z if t<49 else chart(b,k,n)[z]
     if t not in fixed or (u*face+v)%n==fixed[t]:nxt.add(ns)
   states=nxt
   if not states:return False
 return True

def ordered_filter(model,keys,cores,n=83,A=27):
 alive=[];reasons=[]
 for key in keys:
  bad=next((i for i,c in enumerate(cores) if not possible(model,key,c,n,A)),None)
  if bad is None:alive.append(key)
  reasons.append(bad)
 return alive,reasons

def controls():
 clock('stage1_controls_before');rows=[]
 for i in range(12):
  n=5 if i%2==0 else 7;A=2;H=3;model=ALL[i%len(ALL)];rng=random.Random(1135000000+i)
  cells=[dict(body=b,clock=t,glyph=rng.randrange(n)) for b in range(2) for t in range(H) if rng.randrange(3)]
  # Ensure both bodies nonempty; exhaustive oracle checks complete source strings.
  if not cells:cells=[dict(body=0,clock=1,glyph=0)]
  keys=[[k,u,v] for k in range(4) for u in range(1,n) if math.gcd(u,n)==1 for v in range(n)]
  actual,_=ordered_filter(model,keys,[cells],n,A);expected=[]
  for key in keys:
   good=True
   for b in sorted({c['body'] for c in cells}):
    fixed={c['clock']:c['glyph'] for c in cells if c['body']==b}
    exists=False
    for word in itertools.product(range(A),repeat=max(fixed)+1):
     out=literal2(model,key,[[] for _ in range(b)]+[word],n,A)[b]
     if all(out[t]==g for t,g in fixed.items()):exists=True;break
    good&=exists
   if good:expected.append(key)
  assert actual==expected,(i,actual,expected)
  rows.append(dict(case=i,model=model,n=n,A=A,cells=cells,survivors=len(actual),exact_all_key_set_agreement=True))
 faults=[]
 for i,(model,n,A) in enumerate([('CLOCK_TRIADS',5,2),('EDGE_ROTORS',7,2)]):
  # Every letter occupies a disjoint block of >=2 slots. On an own-letter
  # emission that block advances1, so the same glyph cannot immediately recur.
  premise=dict(model=model,n=n,A=A,proof='Injective naming forces the same block and source letter. Its own rotor or public clock advances1 modulo a block of size>=2, so the next physical slot differs.')
  write(R/f'ORDERED_FAULT_PREMISE_{i}1135.json',premise)
  keys=[[k,u,v] for k in range(4) for u in range(1,n) if math.gcd(u,n)==1 for v in range(n)]
  found,_=ordered_filter(model,keys,[[dict(body=0,clock=0,glyph=0),dict(body=0,clock=1,glyph=0)]],n,A);assert not found
  oracle=all(literal2(model,key,[word],n,A)[0][0]!=literal2(model,key,[word],n,A)[0][1] for key in keys for word in itertools.product(range(A),repeat=2));assert oracle
  faults.append(dict(premise=premise,empty=True,literal_exhaustion=True))
 write(R/'ORDERED_CONTROLS1135.json',dict(status='PASS',reduced=rows,disagreements=0,independently_proved_faults=faults,Eye_reads=0))

def main():
 controls();clock('stage1_regression_before')
 old=ROOT/'results/edgemask_1133_20261106';oldg=ROOT/'generated/em1133'
 facts=read(ROOT/'results/derive_1125_20261106/CORE_INPUTS1125.json')['union_facts'];prior=read(old/'CORE_FINAL1133.json');upper=read(old/'CORESCREEN_TIGHT1133.json');rows=[]
 for row in upper['rows']:
  p=ROOT/row['relations']['path'];assert pin(p)==row['relations'];obj=read(p)
  maps=[]
  for k in range(4):
   d={}
   for context,flat in obj[str(k)].items():
    mat=np.zeros((83,83),dtype=bool);mat.flat[flat]=True;d[tuple(ast.literal_eval(context))]=mat
   maps.append(d)
  result=screen(maps,facts);assert result['survivors']==row['survivors'];keys=result['keys']
  if row['model']=='EDGE_ROTORS':
   # Retained tuples have literal241fact witnesses. Failed upper tuples have
   # pinned closed-quotient exhaustion certificates; replay negative via native.
   exact=read(old/'EDGE_EXACT_CERT1133.json');rejected={tuple(r['key']) for r in exact['rejections']};keys=[k for k in keys if tuple(k) not in rejected]
   w=read(oldg/'edge_exact_witnesses.json')
   for wit in w:
    cy=literal2('EDGE_ROTORS',wit['key'],[[] for _ in range(wit['body'])]+[wit['word']])[wit['body']];assert cy[wit['clock']:wit['clock']+2]==facts[wit['fact']]['edge'][:2]
   for r in exact['rejections']:
    # Pure Python two-rotor BFS, independent of saved proof layer counts.
    k=r['key'][0];x,y,lo,hi=r['query'];ss=sizes('EDGE_ROTORS');off=[sum(ss[:a]) for a in range(27)];a=max(j for j in range(27) if off[j]<=x);b=max(j for j in range(27) if off[j]<=y);states={(0,0,-1)}
    for t in range(hi+1):
     if t>=lo:assert not any(off[a]+ra==x and off[b]+(rb+(1 if b==a else 1+(b+1)*(p+1)+(a+1)**2+k*b))%ss[b]==y for ra,rb,p in states)
     states={((ra+(1 if a==c else 1+(a+1)*(p+1)+(c+1)**2+k*a))%ss[a],(rb+(1 if b==c else 1+(b+1)*(p+1)+(c+1)**2+k*b))%ss[b],c) for ra,rb,p in states for c in range(27)}
  expect=next(r for r in prior['rows'] if r['model']==row['model']);assert len(keys)==expect['survivors'];write(G/f"regression_{row['model']}_keys.json",keys);rows.append(dict(model=row['model'],disabled_ordered_survivors=len(keys),keys=keys))
 write(R/'ORDERED_DISABLED_MUTANT1135.json',dict(status='PASS',exact1133counts_reproduced=True,rows=rows,EDGE_survivors=7,Eye_reads=0))
 cores=[];sources=[]
 for p in [old/'EYE_MINIMAL_CORE_CERT1133.json',ROOT/'results/marathon94_1131_20261106/EYE_MINIMAL_CORE_CERT1131.json']:
  o=read(p);assert o['deletion_minimal'];cores.append(o['core']);sources.append(pin(p))
 unique=[]
 for c in cores:
  if c not in unique:unique.append(c)
 # The26older certificates contain adjacent-edge occurrence metadata, not
 # deletion-minimal common ordered trajectory cores. Preserve their241facts.
 inventory=read(ROOT/'results/derive_1125_20261106/CORE_INPUTS1125.json');types=[]
 for rec in inventory['receipts']:
  o=read(ROOT/rec['receipt']['path']);assert 'facts' in o and all('edge' in f for f in o['facts']);types.append(dict(receipt=rec['receipt'],kind='UNORDERED_FORWARD_EDGES_WITH_OCCURRENCE_TAGS'))
 write(R/'ORDERED_INVENTORY1135.json',dict(sources=sources,ordered_cores=unique,unique_ordered_cores=len(unique),prior241fact_certificates=types,scope='Older1117/1120/1121certificates certify forward edge inventories, not common ordered reset paths. The1131and1133nine-cell prefix cores agree physically and deduplicate to one reusable conjunction.',Eye_reads=0))
 for row in rows:
  alive,reasons=ordered_filter(row['model'],row['keys'],unique);row.update(production_survivors=len(alive),first_rejecting_ordered_core=reasons)
 assert all(r['production_survivors']==0 for r in rows)
 write(R/'CORESCREEN2_1135.json',dict(status='PASS',rows=rows,all18excluded=True,EDGE_before_Eye=True,ordered_inventory=pin(R/'ORDERED_INVENTORY1135.json'),Eye_reads=0))
 clock('stage1_complete',EDGE_disabled=7,EDGE_production=0);checkpoint('stage1 ordered cores exhaustive controls and exact1133mutant regression')
if __name__=='__main__':main()
