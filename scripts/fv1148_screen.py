"""Frozen class definitions, exact reduced censuses and synthetic witnesses."""
from fv1148_solver import *

FACTS=['83_OF_125_AND_DIGITS','NO_ADJACENT_DOUBLES','OFFSET_ISOMORPHS_1054','FLATNESS_1054','OPENING_TREE_AND_MASK','F1100']

def freeze():
 clock('stage1_classdef_before')
 ranking=[dict(rank=1,id='HILL83',cheapness=1.,plausibility=.30,product=.30,reason='Two inverse rows can be exhaustively filtered in83^2-1steps; linear polygraphy enlarges the27-output alphabet without a deck.'),dict(rank=2,id='TRITHEMIUS83',cheapness=.8,plausibility=.20,product=.16,reason='Cheap only after selecting a schedule; broad unspecified schedule is unidentifiable, and dial variants are heavily explored.'),dict(rank=3,id='FEISTEL83',cheapness=.05,plausibility=.25,product=.0125,reason='Unknown round functions require a substantially larger search; no cheap complete inverse-row decision.'),dict(rank=4,id='NOMENCLATOR',cheapness=.02,plausibility=.20,product=.004,reason='Variable-length word segmentation and an unspecified dictionary multiply framing and source priors.')]
 write(R/'CLASSDEF1148.json',dict(status='FROZEN_BEFORE_SCIENTIFIC_TESTS',source_alphabet='A27 ranks0..25=a..z,26=space; each Hill5 rank has its literal three base5digits. A30 deferred, not tested.',output='Canonical numeric0..124 trigrams for digit models; observations restricted to0..82. HILL83 outputs0..82. No free glyph naming.',QTRIFID125=dict(table='Any injection of27named letters into125cells:125!/(125-27)!keys. Three coordinate rows, concatenate rows over each block, retrigram, permute output digit positions by a public orientation.',periods=PERIODS,period0='Whole current body',orientations=[list(o) for o in ORIENTATIONS],input_axis_and_digit_relabelling=dict(menu='All6axis permutations and8independent per-axis identity/reflection choices before writing coordinate rows.',alias_proof='Each is a bijection on125cells; composing an arbitrary injection with it gives exactly the same set of injections. These48syntactic keys add zero distinct all-text functions and are represented canonically by the composed table.'),modes=MODES,carry='1144FINAL_STATE port: only state is read-only table, carried unchanged; completed/final-short blocks are flushed at every body. Exact reset alias, not a claim about continuous unflushed blocks.',legality='Inverse fractionation is fixed; common table exists iff at most27distinct inverse cells across all bodies. Output histogram is a permutation of coordinate digits per block for identity orientation; any orientation also permutes digits, so total five-digit histogram is exactly preserved blockwise. Unlike consecutive A27 ranks, unknown cells need not contain a0:768<1027 cannot exclude it.'),HILL5=dict(k=[2,3],matrix='One common GL(3k,F5)matrix, column vectors of3kconsecutive source digits, body clock0reset.',tail='Final incomplete character block is copied unchanged. This is a strict explicit unpadded subclass; no zero padding, truncation or ciphertext stealing.',modes=MODES,carry='Read-only matrix final-state carry is exactly RESET.',k1='Refuted: a fixed invertible3digit matrix maps27source ranks to at most27whole glyphs.'),HILL83=dict(k=[2],matrix='One common GL(2,F83)matrix, column vectors of two consecutive A27 ranks.',tail='Odd final character is copied unchanged.',modes=MODES,carry='Read-only matrix final-state carry is exactly RESET.'),third_class_ranking=ranking,selected_third='HILL83',mechanical_menu_count=dict(QTRIFID125=19*6,HILL5=2,HILL83=1),budgets=dict(screen_seconds=2400,solver_per_call_seconds=30,pilot_language_seconds=45,pilot_per_case_seconds=90,stage5_seconds=1200),source_contract='One fresh public-prose source and one uniform legal key draw, no redraw based on recovery or output histogram. Check83distinct,range0..82,no-doubles,fullopeningtree/mask and1054 on emitted ciphertext; preserve any failure and give it no power/gate credit.',transport='1085 finite-path relabelling iff equality partitions agree; universal maps must commute with transitions. Partial noncommuting detected maps alone exclude none of these polygraphic classes.',Eye_payload_imports=0))
 clock('stage1_classdef_complete');checkpoint('stage1 freeze three literal classes and ranked third choice')

def reduced_q(case):
 q=2;d=2+case%2;A=2;lengths=[2,2];N=sum(lengths);p=[1,2,0][case%3];orientation=list(range(d)) if case<3 else list(reversed(range(d)))
 keys=list(itertools.permutations(range(q**d),A));images=set();calls=0
 for table in keys:
  for x in itertools.product(range(A),repeat=N):
   pp=reshape(list(x),lengths);ct=qtrifid_encode(pp,dict(table=table),p,orientation,q=q,d=d);images.add(tuple(flatten(ct)));calls+=1
   for a,b in zip(pp,ct):
    step=p or len(a)
    for t in range(0,len(a),step):assert collections.Counter(v for z in a[t:t+step] for v in digits(table[z],q,d))==collections.Counter(v for z in b[t:t+step] for v in digits(z,q,d))
 predicted=set()
 for y in itertools.product(range(q**d),repeat=N):
  cells=qtrifid_cells(reshape(list(y),lengths),p,orientation,q=q,d=d)
  if len(set(flatten(cells)))<=A:predicted.add(y)
 assert images==predicted
 return dict(case=case,base=q,dimensions=d,A=A,period=p,orientation=orientation,keys=len(keys),source_sequences=A**N,key_source_calls=calls,ciphertext_domain=(q**d)**N,SAT=len(images),disagreements=0,verifies=['Unknown injection iff inverse support<=A','Block digit multiset preservation','Inverse and literal output orientation','RESET=FINAL_TABLE'])

def reduced_hill(case,which):
 if which=='HILL5':q=2;n=3;A=6;k=1;H=2+case%2;domain=8
 else:q=3;n=2;A=2;k=2;H=2+case%2;domain=3
 keys=[reshape(list(z),[n]*n) for z in itertools.product(range(q),repeat=n*n) if rank(reshape(list(z),[n]*n),q)==n]
 images=set();calls=0
 # H independent blocks, no tail; the reduced source embedding is explicit.
 for M in keys:
  for p in itertools.product(range(A),repeat=k*H):
   out=[]
   for t in range(0,len(p),k):
    x=digits(p[t],q,n) if which=='HILL5' else list(p[t:t+k]);y=mv(M,x,q);out.extend([value(y,q)] if which=='HILL5' else y)
   images.add(tuple(out));calls+=1
 allvectors=[list(v) for v in itertools.product(range(q),repeat=n) if any(v)]
 predicted=set()
 for cy in itertools.product(range(domain),repeat=k*H):
  C=[digits(c,q,n) for c in cy] if which=='HILL5' else [list(cy[t:t+k]) for t in range(0,len(cy),k)]
  found=False
  if which=='HILL83':
   rows=[v for v in allvectors if all(sum(x*y for x,y in zip(v,c))%q<A for c in C)];found=rank(rows,q)==n
  else:
   for h in allvectors:
    active=[c for c in C if sum(x*y for x,y in zip(h,c))%q==1]
    mids=[v for v in allvectors if all(sum(x*y for x,y in zip(v,c))%q==0 for c in active)]
    # q=2 has both low digits legal, exactly mirroring A=q^2+2=6.
    if any(rank([h,m,l],q)==n for m in mids for l in allvectors):found=True;break
  if found:predicted.add(cy)
 assert images==predicted
 return dict(case=case,field=q,n=n,k=k,A=A,blocks=H,keys=len(keys),key_source_calls=calls,ciphertext_domain=domain**(k*H),SAT=len(images),disagreements=0,scope='Complete digit-space analogue with every key and source. HILL5 reduces field to2 and letter embedding to0..5 in3digits; HILL83 reduces field to3,A2,two-cell blocks. Not a claim that tiny finite support is a full-size fact witness.')

def full_facts(ct):
 xs=flatten(ct);C=collections.Counter(xs);N=len(xs)
 return dict(range83=all(0<=g<83 for g in xs),labels=len(C),no_doubles=all(a!=b for r in ct for a,b in zip(r,r[1:])),pearson=sum((C[g]-N/83)**2/(N/83) for g in range(83)),max_count=max(C.values()),forks=sum(lcp(ct[i],ct[j])==f for i,j,f in TREE),mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK,F=any(ct[i][t]==ct[j][t+1] for i in range(9) for j in range(9) if i!=j for t in range(48)),digit_histogram=[sum(d==z for g in xs for d in digits(g)) for z in range(5)])

def iso_witness(model,setting,seed):
 import ctypes
 rng=random.Random(seed);base=[rng.randrange(27) for _ in range(33)];pt=[[rng.randrange(27) for _ in range(n)] for n in L]
 if model=='QTRIFID125':
  table=[value(d) for d in itertools.product(range(3),repeat=3)];index={x:i for i,x in enumerate(table)};perms=list(itertools.permutations(range(3)))
  names=[[index[value([perms[b%6][d] for d in digits(x)])] for x in table] for b in range(9)]
  key=dict(table=table)
 else:
  names=[]
  for b in range(9):
   z=list(range(27));rng.shuffle(z);names.append(z)
  n=3*setting['k'] if model=='HILL5' else setting['k'];key=dict(matrix=[[int(i==j) for j in range(n)] for i in range(n)])
 for b in range(9):pt[b][54+3*b:54+3*b+33]=[names[b][x] for x in base]
 ct=encrypt(model,key,pt,setting);assert ct==independent_encrypt(model,key,pt,setting)
 lib=G/'metrics.dylib'
 if not lib.exists():
  src=ROOT/'scripts/fv1148_metrics.cpp';src.write_text((ROOT/'scripts/m96_1141_metrics.cpp').read_text());subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(src),'-o',str(lib)],check=True)
 def arr(x):return (ctypes.c_int*len(x))(*x)
 out=(ctypes.c_int*(8+len(COPIES)))();fn=ctypes.CDLL(str(lib)).cy_metrics;fn.argtypes=[ctypes.c_void_p]*3+[ctypes.c_int,ctypes.c_void_p]
 assert fn(arr(flatten(ct)),arr(L),arr(sum(map(list,COPIES),[])),len(COPIES),out)==0
 metrics=dict(zip(['detected','non_identity','merged','closures','raw_closures','noncommuting','defined_comparisons','copies_found'],map(int,out[:8])))
 p=G/f'controls/iso_{model}_{setting.get("k",3)}.json';write(p,dict(model=model,setting=setting,key=key,plaintext=pt,ciphertext=ct,metrics=metrics))
 return dict(artifact=pin(p),metrics=metrics,reencrypts=True,scope='Individual full-framing isomorph-count existence witness using a legal special key. Not a joint83-label/flatness/prose witness.')

def support_witness(model,setting,seed):
 """Finite exhaustive block menu; synthetic arbitrary A27, never prose power."""
 k=3 if model=='QTRIFID125' else setting['k'];key=draw_key(model,seed,setting);allowed=[]
 for x in itertools.product(range(27),repeat=k):
  y=encrypt(model,key,[list(x)],setting)[0]
  if all(g<83 for g in y) and all(a!=b for a,b in zip(y,y[1:])):allowed.append((list(x),y))
 support=set(g for _,y in allowed for g in y);rng=random.Random(seed+1);pt=[];ct=[];counts=[0]*83
 if support!=set(range(83)):return dict(status='UNKNOWN',reason='This finite key did not span all83legal glyphs.',support=len(support),key=key)
 for n in L:
  a=[];c=[]
  while len(a)+k<=n:
   choices=rng.sample(allowed,min(128,len(allowed)));choices=[z for z in choices if not c or z[1][0]!=c[-1]]
   x,y=min(choices,key=lambda z:sum(counts[g] for g in z[1]));a+=x;c+=y
   for g in y:counts[g]+=1
  rem=n-len(a)
  if rem:
   for x in itertools.product(range(27),repeat=rem):
    y=encrypt(model,key,[list(x)],setting)[0]
    if all(g<83 for g in y) and all(u!=v for u,v in zip(c[-1:]+y,(c[-1:]+y)[1:])):a+=x;c+=y;break
  assert len(a)==n;pt.append(a);ct.append(c)
 assert independent_encrypt(model,key,pt,setting)==ct
 p=G/f'controls/support_{model}_{setting.get("k",3)}.json';write(p,dict(model=model,setting=setting,key=key,plaintext=pt,ciphertext=ct))
 f=full_facts(ct)
 return dict(status='WITNESS',artifact=pin(p),facts=f,support_blocks=len(allowed),all_source_blocks=27**k,reencrypts=True)

def opening_witness(model,setting,seed,cap=25):
 from ortools.sat.python import cp_model
 key=draw_key(model,seed,setting);m=cp_model.CpModel();P=[];C=[]
 for b,n in enumerate(L):
  ps=[m.new_int_var(0,26,f'a{b}_{t}') for t in range(n)];P.append(ps)
  if model=='QTRIFID125':
   cs=[];coords=[]
   for t,a in enumerate(ps):
    ds=[m.new_int_var(0,4,f'x{b}_{t}_{j}') for j in range(3)];m.add_allowed_assignments([a]+ds,[(v,*digits(key['table'][v])) for v in range(27)]);coords.append(ds)
   k=setting['period'] or n
   for t in range(0,n,k):
    z=coords[t:t+k];buf=[c[j] for j in range(3) for c in z]
    for u in range(0,len(buf),3):
     g=m.new_int_var(0,82,f'g{b}_{len(cs)}');m.add(g==sum(buf[u+j]*[25,5,1][i] for i,j in enumerate(setting['orientation'])));cs.append(g)
  else:
   k=setting['k'];field=5 if model=='HILL5' else 83;cs=[]
   for t in range(0,n//k*k,k):
    if field==5:
     x=[]
     for j,a in enumerate(ps[t:t+k]):
      ds=[m.new_int_var(0,4,f'x{b}_{t+j}_{h}') for h in range(3)];m.add_allowed_assignments([a]+ds,[(v,*digits(v)) for v in range(27)]);x+=ds
    else:x=ps[t:t+k]
    y=[]
    for j,row in enumerate(key['matrix']):
     v=m.new_int_var(0,field-1,f'y{b}_{t}_{j}');m.add_modulo_equality(v,sum(r*z for r,z in zip(row,x)),field);y.append(v)
    if field==5:
     for j in range(0,len(y),3):
      g=m.new_int_var(0,82,f'g{b}_{len(cs)}');m.add(g==25*y[j]+5*y[j+1]+y[j+2]);cs.append(g)
    else:cs+=y
   cs+=ps[n//k*k:]
  C.append(cs)
 for i,j,f in TREE:
  for t in range(f):m.add(C[i][t]==C[j][t])
  m.add(C[i][f]!=C[j][f])
 for t,eq in enumerate(MASK):m.add(C[0][t]==C[1][t]) if eq else m.add(C[0][t]!=C[1][t])
 for row in C:
  for x,y in zip(row,row[1:]):m.add(x!=y)
 m.add(C[0][5]==C[3][6])  # literal existential1100F witness.
 solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=cap;solver.parameters.random_seed=seed%2147483647
 status=solver.solve(m);r=dict(status=solver.status_name(status),seconds=solver.wall_time,key_seed=seed)
 if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
  pt=[[solver.value(a) for a in row] for row in P];ct=[[solver.value(a) for a in row] for row in C]
  assert encrypt(model,key,pt,setting)==ct==independent_encrypt(model,key,pt,setting)
  p=G/f'controls/opening_{model}_{setting.get("k",3)}.json';write(p,dict(model=model,setting=setting,key=key,plaintext=pt,ciphertext=ct));r.update(artifact=pin(p),facts=full_facts(ct),reencrypts=True)
 return r

def identity_opening_witness(model,setting,seed):
 # Independent, constructive full-size certificate, no solver cap. The
 # identity matrix is a legal member of both Hill classes. Its existence
 # suffices for opening compatibility; it is not the later random key prior.
 N=sum(L);off=[sum(L[:b]) for b in range(9)];parent=list(range(N))
 def root(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 def join(a,b):parent[root(b)]=root(a)
 for i,j,f in TREE:
  for t in range(f):join(off[i]+t,off[j]+t)
 for t,eq in enumerate(MASK):
  if eq:join(t,off[1]+t)
 join(5,off[3]+6)
 edges=collections.defaultdict(set)
 def neq(a,b):
  a,b=root(a),root(b);assert a!=b;edges[a].add(b);edges[b].add(a)
 for b,n in enumerate(L):
  for t in range(n-1):neq(off[b]+t,off[b]+t+1)
 for i,j,f in TREE:neq(off[i]+f,off[j]+f)
 for t,eq in enumerate(MASK):
  if not eq:neq(t,off[1]+t)
 rng=random.Random(seed);colors={}
 for v in sorted({root(i) for i in range(N)},key=lambda v:(-len(edges[v]),v)):
  colors[v]=rng.choice([a for a in range(27) if a not in {colors[w] for w in edges[v] if w in colors}])
 pt=[[colors[root(off[b]+t)] for t in range(n)] for b,n in enumerate(L)];n=3*setting['k'] if model=='HILL5' else setting['k'];key=dict(matrix=[[int(i==j) for j in range(n)] for i in range(n)]);ct=encrypt(model,key,pt,setting)
 assert pt==ct==independent_encrypt(model,key,pt,setting);f=full_facts(ct);assert f['forks']==36 and f['mask49'] and f['no_doubles'] and f['F']
 path=G/f'controls/identity_opening_{model}_{setting["k"]}.json';write(path,dict(model=model,setting=setting,key=key,plaintext=pt,ciphertext=ct))
 return dict(status='CONSTRUCTIVE_WITNESS',artifact=pin(path),facts=f,reencrypts=True)

def faults():
 rows=[]
 for model in ['QTRIFID125','HILL5','HILL83']:
  st=dict(period=3,orientation=[0,1,2],k=2);key=draw_key(model,114800,st);pt=[[0,1,2,3]]
  bad=copy.deepcopy(key)
  if model=='QTRIFID125':bad['table'][1]=bad['table'][0]
  else:bad['matrix'][1]=bad['matrix'][0].copy()
  try:encrypt(model,bad,pt,st);rejected=False
  except AssertionError:rejected=True
  assert rejected
  if model=='QTRIFID125':
   # Wrong per-body support mutant accepts two individually tiny tables.
   ct=[[0],[124]];true=qtrifid_solve(ct,A=1,periods=[1],orientations=[(0,1,2)])['status'];mutant=all(len(set(r))<=1 for r in ct);assert true=='UNSAT' and mutant
   fault=dict(packet=ct,A=1,correct=true,mutant_accepts=mutant,reason='Common table must cover union across bodies.')
  else:
   field=5 if model=='HILL5' else 83;o=hill_solve([[0,0,82]],2,field,cap=5);assert o['status']=='UNSAT' and o['certificate']=='IDENTITY_TAIL_OUTSIDE_A27'
   fault=dict(packet=[[0,0,82]],correct=o,mutant='Omitting final identity-tail membership accepts an illegal plaintext rank82.')
  rows.append(dict(model=model,proved_faults=2,invalid_key_rejected=rejected,solver_mutant_rejected=fault))
 return dict(status='PASS',proved_faults=6,rows=rows)

def run():
 clock('stage1_exact_screen_before');frozen(R/'CLASSDEF1148.json');rows=[]
 for model in ['QTRIFID125','HILL5','HILL83']:
  toy=[reduced_q(i) if model=='QTRIFID125' else reduced_hill(i,model) for i in range(6)]
  print('CENSUS',model,sum(r['key_source_calls'] for r in toy),flush=True)
  for k in ([2,3] if model=='HILL5' else [2] if model=='HILL83' else [3]):
   st=dict(period=3,orientation=[0,1,2],k=k,mode='RESET');sup=support_witness(model,st,1148020000+k);op=opening_witness(model,st,1148030000+k);iso=iso_witness(model,st,1148040000+k)
   cells={f:dict(status='UNKNOWN',reason='No full-size class certificate for this joint fact. Reduced census is not lifted to full1054counts.') for f in FACTS}
   if sup['status']=='WITNESS':
    f=sup['facts']
    if f['range83'] and f['labels']==83:cells['83_OF_125_AND_DIGITS']=dict(status='WITNESS',receipt=sup['artifact'],digits=f['digit_histogram'])
    if f['no_doubles']:cells['NO_ADJACENT_DOUBLES']=dict(status='WITNESS',receipt=sup['artifact'])
    if f['pearson']<=180 and f['max_count']<=35:cells['FLATNESS_1054']=dict(status='WITNESS',receipt=sup['artifact'],pearson=f['pearson'],max_count=f['max_count'])
   if op.get('reencrypts'):
    f=op['facts'];assert f['forks']==36 and f['mask49'] and f['F'] and f['no_doubles']
    cells['OPENING_TREE_AND_MASK']=dict(status='WITNESS',receipt=op['artifact']);cells['F1100']=dict(status='WITNESS',receipt=op['artifact'])
   im=iso['metrics']
   if im['non_identity']>=18 and im['detected']>=18 and im['merged']>=12 and im['closures']>=7 and im['noncommuting']>=119:cells['OFFSET_ISOMORPHS_1054']=dict(status='WITNESS',receipt=iso['artifact'],metrics=im)
   rows.append(dict(model=model,k=k if model!='QTRIFID125' else None,verdict='UNKNOWN',cells=cells,reduced_instances=toy,support_witness=sup,opening_witness=op,isomorph_witness=iso))
 write(R/'EXHAUSTIVE1148.json',dict(status='PASS',instances=18,rows=[dict(model=m,instances=next(r for r in rows if r['model']==m)['reduced_instances']) for m in ['QTRIFID125','HILL5','HILL83']],full_size_lift=False))
 write(R/'FAULTS1148.json',faults())
 rows.append(dict(model='HILL5',k=1,verdict='REFUTED',decisive='A fixed3x3matrix maps27inputranks into at most27printedglyphs;83distinct labels are impossible. Identity tails add only source27ranks already among that same fixed substitution only when the fixed tail is identical; with mixed transformed/body-tail outputs the union can be54, still<83.',bound=54))
 # k1 has no incomplete character block, so actual bound is27.
 rows[-1]['bound']=27;rows[-1]['decisive']='k1has no incomplete character block. FixedGL3(F5)mapsA27 to at most27glyphs, less than83.'
 write(R/'FAMILY_SCREEN1148.json',dict(status='COMPLETE_WITH_EXPLICIT_UNKNOWN_CELLS',rows=rows,transport='1054partial noncommutation is not universal continuation equivariance; no unjustified affine/global-map exclusion.',Trifid_exact_consequence='For every key and every block the five digit counts of output exactly equal the counts in the chosen table coordinates of that plaintext block. Unknown injection has no fixed zero minimum. This is tested at each complete reduced key/source pair.',scope='Witnesses for individual facts are distinct synthetic packets, not a jointsource law or plaintext recovery. Uncertified1054offset-count cells stayUNKNOWN, neverADMITTEDorREFUTED.',Eye_payload_imports=0))
 clock('stage1_complete',parent_classes=3,reduced_instances=18,proved_faults=6);checkpoint('stage1 exact class screen reduced censuses and synthetic physical witnesses')

if __name__=='__main__':globals()[sys.argv[1]]()
