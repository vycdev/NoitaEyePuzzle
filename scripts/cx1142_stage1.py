from cx1142_engine import *
def brute(m,ct,crib):
 out=set()
 for N in itertools.permutations(range(m.n)):
  pt=[];ok=True
  for b,row in enumerate(ct):
   s=m.initial();rr=[]
   for t,g in enumerate(row):
    candidates=[a for a in range(m.A) if N[m.step(s,a,t,b)[0]]==g]
    if len(candidates)!=1:ok=False;break
    a=candidates[0];rr.append(a);_,s=m.step(s,a,t,b)
   if not ok:break
   pt.append(rr)
  if ok and all(row[:len(c)]==c for row,c in zip(pt,crib)):out.add((N,tuple(map(tuple,pt))))
 return out
def expand(r,ct,n):
 out=set();seen=set(sum(ct,[]))
 for rec in r['outputs']:
  N=rec['naming'];freez=[z for z,g in enumerate(N) if g not in seen];freeg=[N[z] for z in freez]
  for perm in itertools.permutations(freeg):
   nn=N[:]
   for z,g in zip(freez,perm):nn[z]=g
   out.add((tuple(nn),tuple(map(tuple,rec['plaintext']))))
 return out
def controls(ds):
 clock('stage1_controls_before');build();representatives={}
 for d in ds:
  key='DECK1140' if d['group']=='DECK1140' else d['model'];representatives.setdefault(key,d)
 comparisons=[];full=[]
 for fi,(family,d) in enumerate(representatives.items()):
  for i in range(12):
   seed=1142010000+fi*100+i;rng=random.Random(seed);m=Machine(d,i%len(d['settings']),5,2);pt=[[rng.randrange(2) for _ in range(5)] for _ in range(2)];N=list(range(5));rng.shuffle(N);ct=m.encode(pt,N);crib=[r[:1+i%3] for r in pt]
   if i%3==2:crib[1][0]^=1
   origins_py=m.origins(pt);origins_c,_=call('PATH',m,pt=pt,label=f'control_path_{fi}_{i}');assert origins_c==origins_py,'NATIVE_PATH'
   r,_=call('SOLVE',m,ct=ct,crib=crib,label=f'control_solve_{fi}_{i}',cap=1000000,seconds=10,maxout=100000)
   expected=brute(m,ct,crib);actual=expand(r,ct,m.n);assert r['status']!='CAPPED' and actual==expected,'EXHAUSTIVE_KEY_TEXT_SET'
   brute_crib=any(all(N0[z]==g for oo,cc in zip(m.origins(crib),ct) for z,g in zip(oo,cc)) for N0 in itertools.permutations(range(5)))
   sc,_=call('SCAN',m,ct=ct,pt=[crib],label=f'control_crib_{fi}_{i}');assert bool(sc['legal'])==brute_crib
   comparisons.append(dict(family=family,seed=seed,k=m.k,all_bijections=120,legal_keys=len(actual),agreement=True))
  # Cross the public chart boundary on fresh full-size software controls.
  for i in range(2):
   rng=random.Random(1142020000+fi*100+i);m=Machine(d,i);pt=[[rng.randrange(27) for _ in range(61)] for _ in range(9)];N=list(range(83));rng.shuffle(N);ct=m.encode(pt,N)
   native,_=call('PATH',m,pt=pt,label=f'full_path_{fi}_{i}');assert native==m.origins(pt);chars=literal_verify(m,pt,N,ct)
   full.append(dict(family=family,case=i,characters=chars,chart_boundary=True,independent_reencryption=True))
  print('CONTROL_FAMILY',family,flush=True)
 # Two forced equations require N(0)=N(1)=0. A bijection cannot satisfy them.
 d=next(d for d in ds if d['model']=='STABLE_EXTRACT');m=Machine(d);crib=[[0],[1]];ct=[[0],[0]]
 collision,_=call('SCAN',m,ct=ct,pt=[crib],label='fault_collision');assert not collision['legal']
 mutation='CHECK_MUTANT\n83 1\n'+rows_text([[0],[1]])+rows_text(ct);r=subprocess.run([str(G/'native')],input=mutation,text=True,capture_output=True,check=True);assert int(r.stdout)==2
 # Safety wrapper sends every reader to a reserve origin: no source can
 # emit the same card twice consecutively under any injective naming.
 assert all(not(set(U[:27])&set(range(27))) for U in m.U)
 double,_=call('SOLVE',m,ct=[[0,0]],crib=[[]],label='fault_double',cap=1000000,seconds=10);assert double['status']=='EMPTY'
 write(R/'CONTROLS1142.json',dict(status='PASS',reduced=comparisons,reduced_packets=len(comparisons),families=len(representatives),all_bijections_per_packet=120,full_size=full,faults=dict(forced_collision='EMPTY',no_adjacent_double='EMPTY',injectivity_off_mutant='ACCEPTS_FORCED_COLLISION'),reencrypted_returned_outputs=True,Eye_reads=0))
 return representatives

def countcrib(reps,menu):
 from scipy.stats import binomtest
 clock('stage1_countcrib_before');rows=[];rng=random.Random(1142030000);samples=4096
 def early_legal(m,crib,ct):
  N=[-1]*83;inv=[-1]*83
  for b,row in enumerate(crib):
   s=m.initial()
   for t,a in enumerate(row):
    z,ns=m.step(s,a,t,b);g=ct[b][t]
    if N[z] not in [-1,g] or inv[g] not in [-1,z]:return False
    N[z]=g;inv[g]=z;s=ns
  return True
 for name,d in reps.items():
  m=Machine(d,0);entry=menu['decoy'][rng.randrange(9360)]['crib']
  for rung in [24,52,151]:
   crib=[rr[:h] for rr,h in zip(entry,SHAPES[rung])];O=m.origins(crib);flat=sum(O,[]);D=len(set(flat));k=len(flat)
   logp=sum(math.log(83-j) for j in range(D))-k*math.log(83);p=math.exp(logp)
   # The native check measures the exact conditional law for this fixed path.
   inp=G/f'count/{name}_{rung}.txt';inp.parent.mkdir(parents=True,exist_ok=True)
   with inp.open('w') as f:
    f.write(f'CHECK\n83 {samples}\n')
    for i in range(samples):f.write(rows_text(O)+rows_text([[rng.randrange(83) for _ in rr] for rr in O]))
   with inp.open() as f:ret=subprocess.run([str(G/'native')],stdin=f,capture_output=True,text=True,check=True)
   survived=sum(int(s)>=0 for s in ret.stdout.split());pv=binomtest(survived,samples,p).pvalue;assert pv>1e-8,'COUNTCRIB_UNIFORM_DISAGREEMENT'
   rows.append(dict(family=name,rung=rung,cells=k,distinct_origins=D,uniform_probability=p,expected=samples*p,measured_survivors=survived,trials=samples,binomial_p=pv))
  # Exact random-naming prediction against all equal decoy paths: two path
  # partitions agree iff a bijection between their used origins exists.
  true=menu['decoy'][0]['crib'];ct=m.encode(true,list(range(83)))
  for rung in [24,52,151]:
   cribs=[[rr[:h] for rr,h in zip(e['crib'],SHAPES[rung])] for e in menu['decoy']]
   expected=[i for i,c in enumerate(cribs) if early_legal(m,c,ct)]
   # Literal complete paths independently qualify the early-stop estimator.
   assert all(early_legal(m,c,ct)==(partial(m.origins(c),ct,83) is not None) for c in cribs[:24])
   got,_=call('SCAN',m,ct=ct,pt=cribs,label=f'count_decoys_{name}_{rung}');actual=[i for i,_ in got['legal']];assert actual==expected,'COUNTCRIB_DECOY_DISAGREEMENT'
   rows.append(dict(family=name,rung=rung,law='fixed decoy0 plaintext; uniform random bijection cannot change either equality partition',trials=9360,exact_predicted_survivors=len(expected),measured_survivors=len(actual),true_entry_included=True))
  print('COUNTCRIB_FAMILY',name,flush=True)
 h=math.lgamma(84)/math.log(2)/(math.log2(83)-math.log2(27))
 write(R/'COUNTCRIB1142.json',dict(status='PASS',formula='For fixed origin path O with k cells and d distinct origins, P(legal iid uniform glyphs)=(83)_d/83^k. For ciphertext of a different fixed path under random naming, probability is 0 or 1 according to equality-partition isomorphism, not that iid formula.',uncribbed_first_moment_horizon=h,qualification='The 83!*(27/83)^k expression is a first moment for uniform independent observations; shared paths and locked prefix nulls invalidate an independence claim. Crib removals test exact design/entry pairs.',rows=rows,uniform_trials=samples,threshold=1e-8,Eye_reads=0))

def main():
 clock('stage1_before');ds,excluded=catalog();write(R/'DETERMINISM1142.json',dict(status='FROZEN_INVENTORY',designs=ds,design_count=len(ds),setting_count=sum(len(d['settings']) for d in ds),excluded=excluded,proof='Public reset and every action/read site are fixed by preceding plaintext and the declared mechanical setting. Naming is one shared bijection after public charts. A consistent partial injection extends to a full bijection. No missing clocks occur within any projected opening row; no hidden update choices are supplied or fitted.',scope='All requested committed survivors and1140contract additions, not every source-rejected member of prior marathons.'))
 menu=menus();reps=controls(ds);countcrib(reps,menu)
 clock('stage1_complete',designs=len(ds),settings=sum(len(d['settings']) for d in ds));checkpoint('stage1 deterministic inventory exhaustive controls and exact crib-count calibration')
def resume_count():
 ds=read(R/'DETERMINISM1142.json')['designs'];assert read(R/'CONTROLS1142.json')['status']=='PASS';reps={}
 for d in ds:reps.setdefault('DECK1140' if d['group']=='DECK1140' else d['model'],d)
 countcrib(reps,{kind:read(G/f'menus/{kind}.json') for kind in ['real','decoy']});clock('stage1_complete',designs=len(ds),settings=sum(len(d['settings']) for d in ds));checkpoint('stage1 deterministic inventory exhaustive controls and exact crib-count calibration')
if __name__=='__main__':resume_count() if len(sys.argv)>1 and sys.argv[1]=='resume_count' else main()
