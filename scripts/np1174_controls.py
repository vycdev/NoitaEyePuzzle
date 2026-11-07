from np1174_solver import *

def native_case(n,phases,tag,mode='all',domains=None,cap=15):
 b=G/f'inputs/control_{tag}.bin';o=G/f'outputs/control_{tag}.json';write_binary(b,n,phases,domains);subprocess.run([str(G/'np1174_native'),str(b),str(o),str(cap),mode],check=True);return read(o)

def reduced(name,seed):
 # Complete reduced key set: 2 phases, three distinct actual design maps each,
 # projected injectively to a 5-label toy alphabet, all 5! naming permutations.
 rng=random.Random(seed);n=5;maps=[];params=list(itertools.islice(options(name),300));chosen=rng.sample(params,6)
 for p in range(2):
  rows=[]
  for k in chosen[p*3:p*3+3]:
   vals=[value(name,k,B[a]) for a in range(3)];order={v:i for i,v in enumerate(sorted(vals))};rows.append([order[v] for v in vals])
  maps.append(rows)
 true=[rng.randrange(3),rng.randrange(3)];sig=list(range(n));rng.shuffle(sig);obs=[]
 for p in range(2):
  for a in range(3):obs.append((p,a,sig[maps[p][true[p]][a]]))
 phases=[]
 for p in range(2):
  glyphs=sorted({g for pp,a,g in obs if pp==p});s=np.zeros((3,len(glyphs),2),dtype=np.uint64)
  for k in range(3):
   for j,g in enumerate(glyphs):
    d=(1<<n)-1
    for pp,a,gg in obs:
     if pp==p and gg==g:d &= 1<<maps[p][k][a]
    s[k,j,0]=d
  phases.append((glyphs,list(range(3)),s))
 brute=set()
 for ids in itertools.product(range(3),repeat=2):
  for q in itertools.permutations(range(n)):
   if all(q[g]==maps[p][ids[p]][a] for p,a,g in obs):brute.add((ids,q))
 got=native_case(n,phases,f'{name}_{seed}');actual={(tuple(s['ids']),tuple(s['q'])) for s in got['solutions']};assert actual==brute
 return dict(seed=seed,complete_keys=len(brute),tuples_tested=9*math.factorial(n),pass_exact_set=True,scope='Actual design induced rank-order 3-letter maps on 5-label toy; all reduced phase keys and naming completions enumerated')

def main():
 clock('controls_before');rows={}
 for name in ('POLEFIX17','TRIADIC17'):rows[name]=[reduced(name,1174200000+i) for i in range(6)]
 # Two exact Hall/empty faults; also exercise distinct Q glyphs sharing a site.
 faults=[]
 for i,ds in enumerate(([1,1,4,8,16],[0,2,4,8,16])):
  s=np.zeros((1,5,2),dtype=np.uint64);s[0,:,0]=ds;o=native_case(5,[(list(range(5)),[0],s)],f'fault_{i}');assert o['status']=='UNSAT';faults.append(o['status'])
 s=np.zeros((1,5,2),dtype=np.uint64);s[0,:,0]=[1,1,4,8,16];o=native_case(5,[(list(range(5)),[0],s)],'mutant','mutant');assert o['status']=='SAT';assert len(set(o['solutions'][0]['q']))==5
 # Returned mutant q is invalid for its supports, hence demonstrably wrong.
 assert any(not int(s[0,g,0])>>q&1 for g,q in enumerate(o['solutions'][0]['q']))
 # Gauge: common output shifts must commute with every public chart, once
 # body-zero/full-coordinate map makes the candidate naming translation forced.
 gauges=[]
 for c in range(83):
  ok=all(chart(b)[(x+c)%83]==(chart(b)[x]+c)%83 for b in range(9) for x in range(83))
  if ok:gauges.append(c)
 assert gauges==[0]
 # Reduced full-coordinate common permutations: translation and all S5 maps.
 small=[]
 C=[0,2,4,1,3]
 for perm in itertools.permutations(range(5)):
  if all(perm[C[x]]==C[perm[x]] for x in range(5)):small.append(perm)
 write(R/'GAUGE1174.json',dict(allowed_common_output_shifts=gauges,naive_shift_gauge=False,proof='With identity prechart/body0, w->w+c forces naming conjugacy T_c on full coordinates. Every postchart requires C_b T_c = T_c C_b. Exhaustive 83*9*83 check admits c=0 only. No offset is fixed. A claim restricted to the 27-point bank could have accidental key-specific aliases; none are removed.',reduced_common_centralizer=dict(n=5,chart=C,count=len(small),permutations=small),scope='Complete translation-gauge census on actual charts; complete common-permutation centralizer on reduced instance; not a full S83 gauge classification'))
 write(R/'CONTROLS1174.json',dict(reduced=rows,faults=faults,mutant='accepts a wrong key when sigma coupling disabled',status='PASS',full_size='pending separate supplied-key calls'))
 clock('controls_complete')
if __name__=='__main__':main()
