"""Freeze letter-free public form ties before synthetic validation."""
from sk1205_model import *

def classes(edges):
 p={}
 def root(v):
  p.setdefault(v,v)
  if p[v]!=v:p[v]=root(p[v])
  return p[v]
 for a,b in edges:
  a,b=tuple(a),tuple(b);p[root(b)]=root(a)
 out=collections.defaultdict(list)
 for v in p:out[root(v)].append(list(v))
 return sorted([sorted(v)for v in out.values()if len(v)>1])

def skeletons():
 openings=[((i,t),(j,t))for i,j,n in TREE for t in range(n)]
 masks=[((0,t),(1,t))for t in range(24,49)if MASK[t]]
 copies=[((i,s+t),(j,u+t))for i,s,j,u,n in COPIES for t in range(n)]
 s1=classes(openings);s2=classes(openings+masks+copies)
 wrong_copy=classes(openings+masks+[((i,s+t),(j,u+t+1))for i,s,j,u,n in COPIES for t in range(n)])
 wrong_open=classes([((i,t),(j,t+1))for i,j,n in TREE for t in range(n)]+masks+copies)
 return dict(S1=s1,S2=s2,WRONG_SHIFT_COPY=wrong_copy,WRONG_SHIFT_OPEN=wrong_open)

def freeze():
 clock('stage1_freeze_start');workers('stage1')
 sk=skeletons();out=dict(name='SKELETON1205',revision=1,framing='drop c0; physical body index0..8; solver cell0 is original c1; LTR; all1027 cells; no letters supplied',body_order=NAMES,body_lengths=L,levels=sk,construction=dict(S1='All equality portions before every public fork, all36 pairwise opening relationships. No inequality or literal letter is supplied.',S2='S1 plus E1/W1 equal mask blocks28..31 and36..48, plus34-cell literal plaintext copies at the inherited1183 aligned starts. Isomorphism is evidence motivating literal-copy hypotheses, not proof of equal plaintext.',wrong='WRONG_SHIFT_COPY shifts every target copied window one cell; WRONG_SHIFT_OPEN shifts every target opening one cell. Frozen faults, never eligible for Eye.'),public_fact_sources=[pin(ROOT/p)for p in ['scripts/cb1183_sources.py','scripts/m6e1202_common.py','notes/FORM_TEMPLATES_20261102.md','notes/MARATHON74_FORM_SKELETON_20261104.md']],provenance='Committed public structure only; no Eye packet or solver output read.',validation_seeds=list(range(1205100000,1205100200)),validation_languages='100 EN+100 FI; fresh seed per packet; same inherited segmented source/copy/mask law',null_seeds=list(range(1205150000,1205150200)),null='Lock every declared opening/fork/mask/copied span plus one-cell borders, shuffle remaining four-cell chunks independently; exact per-body histograms; no truth/plaintext grade for ciphertext nulls.')
 counts=[]
 for host in('M1-6','CARRY','A30'):
  A=30 if host=='A30'else 27
  for level in('S1','S2'):
   rank=sum(len(c)-1 for c in sk[level]);opening_rank=sum(len(c)-1 for c in sk['S1']);nominal=(8 if host=='CARRY'else 0)+(240 if level=='S2'else 0)
   counts.append(dict(host=host,level=level,literal_equality_rank=rank,opening_equality_rank=opening_rank,nonimplied_generators=nominal,nonimplied_nominal_bits=nominal*math.log2(A),copy_generators=238 if level=='S2'else 0,rejoin_generators=2 if level=='S2'else 0,initial_generators=8 if host=='CARRY'else 0,semantics='Uniform independent letter reference cost after proved forward-injectivity closure; NOT measured conditional entropy, Bayes evidence, or independent ciphertext constraints. Some special keys may imply further ties.'))
 out['information']=counts
 out['proof']=['At fixed key, glyph naming, phase and body chart the source-to-glyph map is injective (all source powers and charts are permutations).','M1-6/A30 reset to common BOS phase0. Equal glyph at t0 gives equal plaintext. Inductively equal previous plaintext gives equal reusable tau, hence equal phase and current plaintext while aligned ciphertext agrees before49. Every S1 tie is therefore redundant.','CARRY has no common incoming state at later body starts. Eight t0 equality hypotheses connect the nine bodies. Once supplied, all later S1 equalities follow by the same induction; no more opening generators are charged.','At t28 and t36 the preceding E1/W1 characters can differ. Equal glyphs then need not mean equal plaintext because their tau phases can differ. One equality hypothesis at each rejoin makes the remainder of that equal ciphertext run implied; charge2, not17.','Copied spans have different physical clocks, offsets and body charts and generally different glyph names. Isomorphic glyph patterns alone do not identify source symbols. Literal copies add34*(2+5)=238 nominal equality generators. All have explicit distinct physical coordinates.','Non-implied means no uniform entailment from these public structural facts across the host family. It does not claim an exact model count conditioned on the unopened full Eye ciphertext. The latter would itself require an admitted Eye search.']
 write(R/'SKELETON1205.json',out)
 pins=[pin(ROOT/p)for p in ['scripts/m6e1202_old.cpp','scripts/m6e1202_afhost.cpp','scripts/hv1201_solver.cpp','scripts/hv1201_afhost.cpp','results/m16eye_1202_20261108/PINS1202.json','results/hostvar_1201_20261108/VARIANTS1201.json','results/rgate_1199_20261108/SELECTOR1199.json']]
 # Verify OLD's inherited source pins, without reading an Eye input.
 pp=read(ROOT/'results/m16eye_1202_20261108/PINS1202.json')
 for row in pp['sources']:
  assert pin(ROOT/row['path'])['sha256']==row['sha256']
 write(R/'PINS1205.json',dict(status='PASS',pins=pins,start=START.isoformat(),deadline=DEADLINE.isoformat(),Eye_bytes_read=False,OLD_pin_verification=True))
 write(R/'STAGE1_FREEZE1205.json',dict(status='FROZEN',skeleton=pin(R/'SKELETON1205.json'),nonimplied_exists=True,code=pin(Path(__file__))))
 clock('stage1_skeleton_frozen');checkpoint('freeze public skeleton hypotheses and host implication proof')

def source_setup():
 # Public source bytes from the local prior lane1 run; no historical answers.
 source=read(ROOT/'results/hostvar_1201_20261108/SOURCES1201.json');rows=[]
 for x in source['books']:
  if x['role']!='plant':continue
  y=dict(x)
  for field in('raw','body'):
   p=ROOT/x[field]['path'];assert pin(p)['sha256']==x[field]['sha256'];q=G/'books'/p.name;shutil.copyfile(p,q);y[field]=pin(q)
  rows.append(y)
 write(R/'SOURCES1205.json',dict(books=rows,purpose='200 fresh validation plants and exposed pilot development, not owner gate books',law='Inherited1183/1199 segmented word-boundary continuations and exact opening/mask/copied-core edits.'))

# Isolate the pure inherited plant source law into owned globals; no old imports.
source=(ROOT/'scripts/rg1199_sources.py').read_text().replace("R/'SOURCES1199.json'","R/'SOURCES1205.json'")
nodes=[n for n in ast.parse(source).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in {'Corpus','source_packet'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),'owned1183_plant_law','exec'),globals())

def pattern(row):
 names={};return[names.setdefault(x,len(names))for x in row]
def structural_null(ct,seed):
 fixed=[set(range(max(fork(min(b,j),max(b,j))for j in range(9)if j!=b)+1))for b in range(9)]
 for b in(0,1):fixed[b].update(range(49))
 for i,s,j,u,n in COPIES:
  for b,t in((i,s),(j,u)):fixed[b].update(range(t-1,t+n+1))
 rng=random.Random(seed);out=[list(v)for v in ct]
 for b,row in enumerate(ct):
  pos=0
  while pos<len(row):
   if pos in fixed[b]:pos+=1;continue
   end=pos+1
   while end<len(row)and end not in fixed[b]:end+=1
   chunks=[row[t:min(t+4,end)]for t in range(pos,end,4)];rng.shuffle(chunks);out[b][pos:end]=sum(chunks,[]);pos=end
 checks=dict(lengths=list(map(len,out))==list(map(len,ct)),histograms=all(collections.Counter(a)==collections.Counter(b)for a,b in zip(ct,out)),locked=all(out[b][t]==ct[b][t]for b in range(9)for t in fixed[b]),copied_window_patterns=all(pattern(out[b][s:s+n])==pattern(ct[b][s:s+n])for i,t,j,u,n in COPIES for b,s in((i,t),(j,u))))
 assert all(checks.values());changes=sum(a!=b for x,y in zip(ct,out)for a,b in zip(x,y));assert changes>0
 return out,dict(seed=seed,checks=checks,changes=changes,scope='Ciphertext structural null; no planted plaintext. Raw copied spans/borders and all their isomorphisms preserved exactly; no readability-based rejection.')

def validate():
 clock('stage1_validation_start');source_setup();sk=read(R/'SKELETON1205.json');rows=[]
 for i,seed in enumerate(sk['validation_seeds']):
  lang='EN'if i<100 else'FI';pt,pr=source_packet(lang,seed);c=config();k,s=draw(c,seed+30000);ct=encode(c,k,s,pt);nu,cert=structural_null(ct,sk['null_seeds'][i]);row=dict(seed=seed,language=lang,ties={lev:ties_hold(pt,sk['levels'][lev])for lev in sk['levels']},null=cert)
  write(G/f'answers/validation_{i}.json',dict(plaintext=pt,provenance=pr,key=k,sigma=s));write(G/f'inputs/validation_{i}.json',dict(ct=ct));write(G/f'inputs/validation_null_{i}.json',dict(ct=nu));rows.append(row)
 summary=dict(status='PASS',plants=200,cells=200*1027,counts={lev:sum(x['ties'][lev]for x in rows)for lev in sk['levels']},structural_nulls=200,nulls_pass=sum(all(x['null']['checks'].values())for x in rows),minimum_null_changes=min(x['null']['changes']for x in rows),no_null_truth_grade=True,skeleton=pin(R/'SKELETON1205.json'))
 assert summary['counts']['S1']>=196 and summary['counts']['S2']>=196
 write(G/'validation_rows.json',rows);write(R/'VALIDATION1205.json',summary|dict(rows=pin(G/'validation_rows.json')))
 # Concrete local counterexamples to uniform plaintext-equality entailment.
 witnesses=[]
 for host in('M1-6','CARRY','A30'):
  c=config(host);k,s=draw(c,1205101000);k.update(period=13,rank=0,multiplier=1,power=1,shift=0,offsets=[0]*9,tau=[0]*c['alphabet'])
  # Distinct constant source cores with identical full glyph equality patterns.
  bypat=collections.defaultdict(list)
  for a in range(c['alphabet']):
   seq=[site(c,k,0,54+t,a,a)for t in range(34)];bypat[tuple(pattern(seq))].append(a)
  aa=next(v[:2]for v in bypat.values()if len(v)>1);a,b=aa
  pa=[a]*34;pb=[b]*34;xa=[site(c,k,0,54+t,a,a)for t in range(34)];xb=[site(c,k,1,57+t,b,b)for t in range(34)]
  assert pattern(xa)==pattern(xb)and pa!=pb
  witnesses.append(dict(host=host,kind='copied_isomorph_not_equal_plaintext',letters=aa,pattern=pattern(xa),full34_pattern_equal=True,all34_plaintext_ties_false=True))
  for t in(0,28,36):
   if t==0 and host!='CARRY':continue
   found=None
   for u in c['multipliers']:
    k['multiplier']=u
    for v,w in itertools.combinations(range(c['r']),2):
     left={site(c,k,0,t,a,0):a for a in range(c['alphabet'])for _ in[0]if not k['tau'].__setitem__(0,v)}
     k['tau'][0]=w
     for b in range(c['alphabet']):
      z=site(c,k,0,t,b,0)
      if z in left and left[z]!=b:found=dict(u=u,t=t,phases=[v,w],letters=[left[z],b],site=z);break
     if found:break
    if found:break
   assert found,(host,t);witnesses.append(dict(host=host,kind='different_incoming_phase_equal_glyph_unequal_plaintext',**found))
 write(R/'NONENTAILMENT_WITNESSES1205.json',dict(status='PASS',witnesses=witnesses,scope='Local incoming-state witnesses and full34-cell isomorph witnesses establish absence of uniform structural implication. Not full-Eye model counts or legal full-Eye keys.'))
 clock('stage1_complete',**summary);checkpoint('stage1 200 fresh skeleton plants and structural null checks pass')
if __name__=='__main__':{'freeze':freeze,'validate':validate}[sys.argv[1]]()
