from np1174_solver import *

def native_case(n,phases,tag,mode='all',domains=None,cap=15):
 b=G/f'inputs/control_{tag}.bin';o=G/f'outputs/control_{tag}.json';write_binary(b,n,phases,domains);subprocess.run([str(G/'np1174_native'),str(b),str(o),str(cap),mode],check=True);return read(o)

def reduced(name,seed):
 rng=random.Random(seed);n=83;P=2;chosen=[key_draw(name,seed+i)[0] for i in range(6)];maps=[]
 for p in range(P):maps.append([[value(name,k,B[a]) for a in range(3)] for k in chosen[p*3:p*3+3]])
 true=[rng.randrange(3),rng.randrange(3)];active=sorted(set(maps[0][true[0]]+maps[1][true[1]]))[:5]
 while len(active)<5:
  x=rng.randrange(n)
  if x not in active:active.append(x)
 active.sort();sig=list(range(n));sh=active.copy();rng.shuffle(sh)
 for x,y in zip(active,sh):sig[x]=y
 obs=[(p,a,sig[maps[p][true[p]][a]]) for p in range(P) for a in range(3)]
 domains=[sum(1<<v for v in active) if g in active else 1<<g for g in range(n)];phases=[]
 for p in range(P):
  glyphs=sorted({g for pp,a,g in obs if pp==p});s=np.zeros((3,len(glyphs),2),dtype=np.uint64)
  for k in range(3):
   for j,g in enumerate(glyphs):
    d=(1<<n)-1
    for pp,a,gg in obs:
     if pp==p and gg==g:d &= 1<<maps[p][k][a]
    s[k,j,0]=d&((1<<64)-1);s[k,j,1]=d>>64
  phases.append((glyphs,list(range(3)),s))
 brute=set()
 for ids in itertools.product(range(3),repeat=P):
  for perm in itertools.permutations(active):
   q=list(range(n))
   for g,x in zip(active,perm):q[g]=x
   if all(q[g]==maps[p][ids[p]][a] for p,a,g in obs):brute.add((ids,tuple(q)))
 got=native_case(n,phases,f'{name}_{seed}',domains=domains);actual={(tuple(s['ids']),tuple(s['q'])) for s in got['solutions']};assert actual==brute
 return dict(seed=seed,complete_keys=len(brute),tuples_tested=9*math.factorial(5),pass_exact_set=True,scope='Actual 83-coordinate design, 3-letter bank, 2 phases each restricted to 3 actual keys; complete 5! unknown naming permutations with 78 spectator names fixed')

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
 central=[]
 for y in range(83):
  h={0:y};queue=collections.deque([0]);valid=True
  while queue and valid:
   x=queue.popleft()
   for b in range(1,9):
    u=chart(b)[x];v=chart(b)[h[x]]
    if u in h and h[u]!=v:valid=False;break
    if u not in h:h[u]=v;queue.append(u)
  if valid and len(h)==83 and len(set(h.values()))==83:central.append([h[x] for x in range(83)])
 assert central==[list(range(83))]
 small=[]
 C=[0,2,4,1,3]
 for perm in itertools.permutations(range(5)):
  if all(perm[C[x]]==C[perm[x]] for x in range(5)):small.append(perm)
 write(R/'GAUGE1174.json',dict(full_chart_centralizer=central,centralizer_proof='Chart-generated orbit from 0 is all 83 sites. Each commuting bijection is fixed by its image of 0; all 83 possibilities checked.',allowed_common_output_shifts=gauges,naive_shift_gauge=False,proof='With identity prechart/body0, w->w+c forces naming conjugacy T_c on full coordinates. Every postchart requires C_b T_c = T_c C_b. Exhaustive 83*9*83 check admits c=0 only. No offset is fixed. A claim restricted to the 27-point bank could have accidental key-specific aliases; none are removed.',reduced_common_centralizer=dict(n=5,chart=C,count=len(small),permutations=small),scope='Complete translation-gauge census on actual charts; complete common-permutation centralizer on reduced instance; not a full S83 gauge classification'))
 write(R/'CONTROLS1174.json',dict(reduced=rows,faults=faults,mutant='accepts a wrong key when sigma coupling disabled',status='PASS',full_size='pending separate supplied-key calls'))
 clock('controls_complete')
if __name__=='__main__':main()
