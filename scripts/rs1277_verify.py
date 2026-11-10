"""Independent finite controls and public-ciphertext witness replay."""
from rs1277_common import *
from fractions import Fraction

def run():
 clock('verification_before')
 maps=list(itertools.permutations(range(5),2));pairs=triples=0
 for x in maps:
  for y in maps:
   literal=all(x[a]!=y[b] for a in range(2) for b in range(2))
   images=not any(g in y for g in x)
   assert literal==images;pairs+=literal
   for z in maps:
    if literal and all(y[a]!=z[b] for a in range(2) for b in range(2)):triples+=1
 assert pairs==120 and triples==720 and triples==20*6*6
 ct=eye();old=read(R/'NO_DOUBLE.json');results=[]
 for select,key in [(range(9),'full'),(range(2,9),'remove_E1_and_W1_entirely')]:
  brute=collections.defaultdict(lambda:[set(),set()])
  for i in select:
   for j in select:
    for t in range(min(len(ct[i]),len(ct[j])-1)):
     if ct[i][t]==ct[j][t+1]:
      brute[t,ct[i][t]][0].add(i);brute[t,ct[i][t]][1].add(j)
  serialized=[dict(position=t,glyph=g,left_bodies=sorted(a),right_bodies=sorted(b)) for (t,g),(a,b) in sorted(brute.items())]
  assert serialized==old[key]['witnesses'];results.append(dict(selection=key,witnesses=len(serialized),independent_cell_pair_enumeration=True))
 # Exact any-isomorph probability for the two nonoverlapping25-cell windows.
 # Count partitions by k blocks, then choose two independent glyph injections.
 n=25;st=[1]+[0]*n
 for t in range(n):st=[0]+[st[k-1]+k*st[k] for k in range(1,n+1)]
 falling=lambda n,k:math.prod(range(n-k+1,n+1))
 exact=Fraction(sum(st[k]*falling(83,k)**2 for k in range(1,n+1)),83**(2*n))
 # Direct matched known-plaintext stateless simulation. Disjoint clocks give
 # independent output draws, even for a literal copy of one fixed source word.
 sim=[]
 for wid in (1,4):
  clock('before_disjoint_window_batch',window=wid,packets=250000)
  rng=random.Random(1277200000000+wid);hits=0
  for _ in range(250000):
   a=[rng.randrange(83) for t in range(n)];b=[rng.randrange(83) for t in range(n)]
   f={};g={};ok=True
   for x,y in zip(a,b):
    if x in f and f[x]!=y or y in g and g[y]!=x:ok=False;break
    f[x]=y;g[y]=x
   hits+=ok
  p=float(exact);se=math.sqrt(p*(1-p)/250000);assert abs(hits/250000-p)<6*se
  sim.append(dict(window=wid,packets=250000,hits=hits,estimate=hits/250000,standard_error=se))
 dump('VERIFICATION',dict(passed=True,finite_all_pairs=dict(N=5,A=2,map_pairs=400,legal_pairs=pairs,three_map_schedules=8000,legal_schedules=triples,exact_markov_sampling_count=20*6*6),independent_eye_witness_replay=results,unconditional_any_isomorph_disjoint=dict(n=n,windows=[1,4],numerator=exact.numerator,denominator=exact.denominator,probability=float(exact),direct_matched_simulation=sim),scope='The rare conditional pattern probabilities are NOT the chance of any isomorph. Two matched disjoint windows have exact any-isomorph probability0.000341329875; this selection-qualified comparison does not authenticate copies. All729 conditioned packet incompatibility is exact and independent of such selection.'))
 dump('DEVELOPMENT',dict(repaired_precheck='Initial definition-only builder harness omitted READERS; NameError before any plant completed. Restored READERS=[3*a], then15/15 round trips passed. No failed scientific control was regraded.',discovery_scope='Initial filename-only inventory included results path names. No unrelated results contents, private fixture or historical plaintext answers were opened; subsequent reads used named predecessor/proof paths.',prior_art='notes/PERIODIC_NOREPEAT.md proves the same neighboring-image principle for period83 within-body maps. This task extends the census to shared absolute-position maps across bodies; no novelty claim for the proof.',stages_2_to_4='Skipped by Stage1 early-answer branch. No shape PROTOCOL, fresh prose reservation, pilot or main shape significance test was run; no claim of power or weak power.'))
 clock('verification_checkpoint',passed=True)
if __name__=='__main__':run()
