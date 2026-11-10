"""Exact stateless puzzle-map algebra; no Eye key fitting or decoding."""
from rs1277_common import *
from fractions import Fraction

def falling(n,k):return math.prod(range(n-k+1,n+1))
def poly_mul(a,b):
 c=[0]*(len(a)+len(b)-1)
 for i,x in enumerate(a):
  for j,y in enumerate(b):c[i+j]+=x*y
 return c

def forbidden_injections(k,edges):
 """Exact rook-polynomial inclusion/exclusion on sparse forbidden cells."""
 edges=set(edges);adj=collections.defaultdict(set)
 for a,b in edges:adj['r',a].add(('c',b));adj['c',b].add(('r',a))
 seen=set();rook=[1];components=[]
 for root in adj:
  if root in seen:continue
  todo=[root];seen.add(root);vertices=[]
  while todo:
   v=todo.pop();vertices.append(v)
   for w in adj[v]:
    if w not in seen:seen.add(w);todo.append(w)
  rows=[v[1] for v in vertices if v[0]=='r'];cols=[v[1] for v in vertices if v[0]=='c'];idx={c:i for i,c in enumerate(cols)}
  dp={0:1}
  for a in rows:
   nxt=collections.defaultdict(int)
   for mask,count in dp.items():
    nxt[mask]+=count
    for _,b in adj['r',a]:
     bit=1<<idx[b]
     if not mask&bit:nxt[mask|bit]+=count
   dp=nxt
  p=[0]*(min(len(rows),len(cols))+1)
  for mask,count in dp.items():p[mask.bit_count()]+=count
  rook=poly_mul(rook,p);components.append([len(rows),len(cols)])
 total=sum((-1)**m*r*falling(N-m,k-m) for m,r in enumerate(rook))
 assert 0<=total<=falling(N,k)
 return total,rook,components

def consistent(a,b):
 f={};g={}
 for x,y in zip(a,b):
  if x in f and f[x]!=y or y in g and g[y]!=x:return False
  f[x]=y;g[y]=x
 return True

def known_examples():
 # Check rook count against direct small finite injections, independently.
 rng=random.Random(12771001);tiny=[]
 global N
 for z in range(12):
  old=N;N=7;k=4;edges={(rng.randrange(k),rng.randrange(k)) for _ in range(6)}
  exact,_,_=forbidden_injections(k,edges)
  brute=sum(all(v[a]!=b for a,b in edges) for v in itertools.permutations(range(7),k))
  assert exact==brute;tiny.append(dict(edges=sorted(edges),count=exact));N=old
 # Global constant-shift maps are commuting; powers C^t S0 are one example.
 n=83;c=list(range(1,n))+[0];s0=list(range(n));rng.shuffle(s0)
 ss=[s0]
 for t in range(140):ss.append(compose(c,ss[-1]))
 rel=lambda s,t:compose(ss[t],inverse(ss[s]))
 F=rel(52,64);Gg=rel(61,36)
 assert all(rel(t,t+12)==F for t in range(52,77))
 assert all(rel(t,t-25)==Gg for t in range(61,86))
 assert compose(F,Gg)==compose(Gg,F)
 # Forward/read-back supplied-key copy controls use only synthetic letters.
 word=[k%27 for k in range(25)]
 power_rows=[]
 for start in (52,64,61,36):
  row=[ss[start+k][3*a] for k,a in enumerate(word)]
  assert [inverse(ss[start+k])[y]//3 for k,y in enumerate(row)]==word
  power_rows.append(row)
 assert power_rows[1]==[F[y] for y in power_rows[0]]
 assert power_rows[3]==[Gg[y] for y in power_rows[2]]
 # A general local constant-shift schedule need not commute. The0/1 clock
 # graph is a forest, so arbitrary noncommuting F/G extend along its edges.
 F0=list(range(n));G0=list(range(n));F0[0],F0[1]=F0[1],F0[0];G0[1],G0[2]=G0[2],G0[1]
 assert compose(F0,G0)!=compose(G0,F0)
 adj=collections.defaultdict(list)
 for start,d,op in [(52,12,F0),(61,-25,G0)]:
  for t in range(start,start+25):adj[t].append((t+d,op));adj[t+d].append((t,inverse(op)))
 assign={};roots=[]
 for t in adj:
  if t in assign:continue
  roots.append(t);assign[t]=list(range(n));todo=[t]
  while todo:
   a=todo.pop()
   for b,p in adj[a]:
    val=compose(p,assign[a])
    if b in assign:assert assign[b]==val
    else:assign[b]=val;todo.append(b)
 assert all(compose(assign[t+12],inverse(assign[t]))==F0 for t in range(52,77))
 assert all(compose(assign[t-25],inverse(assign[t]))==G0 for t in range(61,86))
 local_rows=[]
 for start in (52,64,61,36):
  row=[assign[start+k][3*a] for k,a in enumerate(word)]
  assert [inverse(assign[start+k])[y]//3 for k,y in enumerate(row)]==word
  local_rows.append(row)
 assert local_rows[1]==[F0[y] for y in local_rows[0]]
 assert local_rows[3]==[G0[y] for y in local_rows[2]]
 # These examples establish algebra only; no all729 or Eye-key claim.
 return dict(rook_exhaustive_checks=tiny,global_power_example=dict(states=len(ss),shift12_constant=True,shift_minus25_constant=True,commutes=True,synthetic_copy_roundtrips=4),local_counterexample=dict(clock_vertices=len(adj),clock_edges=50,components=len(roots),cycle_rank=50-len(adj)+len(roots),constant_on_both_windows=True,noncommuting=True,synthetic_copy_roundtrips=4,does_not_fit_eye=True,no_double_not_asserted=True))

def columns(ct,selected,postdiv_only=False):
 out=[];ns=builders();starts={i:min(d for a,b,d in ns['PAIRS'] if a==i or b==i) for i in selected}
 for t in range(max(L)-1):
  left={ct[i][t] for i in selected if t<len(ct[i]) and (not postdiv_only or t>=starts[i])}
  right={ct[i][t+1] for i in selected if t+1<len(ct[i]) and (not postdiv_only or t+1>=starts[i])}
  for g in sorted(left&right):
   aa=[i for i in selected if t<len(ct[i]) and ct[i][t]==g]
   bb=[j for j in selected if t+1<len(ct[j]) and ct[j][t+1]==g]
   assert all(i!=j for i in aa for j in bb)
   out.append(dict(position=t,glyph=g,left_bodies=aa,right_bodies=bb))
 return out

def run():
 clock('stage1_exact_algebra_before')
 ct=eye();full=columns(ct,list(range(9)));leave=columns(ct,list(range(2,9)))
 assert len(full)==59 and len(leave)==47
 dump('NO_DOUBLE',dict(all729_theorem='For stateless injective S_t, forbidding every adjacent plaintext pair is equivalent to image(S_t) intersect image(S_(t+1)) empty. Every observed cross-clock common glyph contradicts this, independently of source-copy premises.',full=dict(collisions=len(full),clocks=len({v['position'] for v in full}),witnesses=full),remove_E1_and_W1_entirely=dict(collisions=len(leave),clocks=len({v['position'] for v in leave}),witnesses=leave),eye_primary_unchanged=[12,29,4],probability_under_conditioned_arm=0,copy_flags_required=[],scope='Exact exclusion of the specified all729 stateless prior. Conditioning only the occurring bigrams would be a different, still-open prior. Do not infer an unconditional exclusion of all stateless schedules.'))
 examples=known_examples();dump('KNOWN_ALGEBRA',examples)
 h=read(ROOT/'results/commute_backbone_1252_20261110/HANDOFF.json')['obstruction']
 for z in h['coordinates']:
  i,s=z['left'];j,t=z['right'];assert [ct[i][s],ct[j][t]]==z['arrow']
 f=dict(h['F']);g=dict(h['G']);assert f[g[33]]==65 and g[f[33]]==77
 dump('STRUCTURED',dict(global_shift_theorem='If S_(t+d) S_t^-1=R_d and S_(t+e) S_t^-1=R_e hold at every state needed for the square, then R_d R_e=R_e R_d. On a two-sided connected integer clock with allowed shifts generating1, the schedule is C^t S0. Thus globally shift-homogeneous schedules cannot realize the0/1 square when both copies are literal.',conditional_flags=[0,1],conditional_windows=h['windows'],square='F(G(33))=65 !=77=G(F(33))',required_literal_cells=50,total_S3_windows=18,no_authentication_of_copies=True,partial_map_caveat='An observed copy constrains only the used letter at each clock. Full ratio maps need not be equal; independent maps can make chance isomorphs even for literal source copies.',local_only_counterexample=examples['local_counterexample'],generic_1251_clauses='Do not transfer generic persistent right-action closure cuts to arbitrary time schedules. Only laws with the same proven constant-map/identical-state closure inherit those clauses. Fact34 excludes globally commuting transports, not arbitrary window-local schedules.',noncopy_requirement='To retain global cyclic/commuting stateless maps, at least one of copy0/copy1 must fail; other1252 guarded cuts may require more releases. Independent maps do not need constant global transports and can make chance isomorphs.'))
 clock('stage1_algebra_checkpoint',all729_stateless_excluded=True,full_collisions=len(full),removed_collisions=len(leave))
 # Exact iid-position probability conditioned on each observed left word.
 # A planted word k mod27 has different letters at every same-clock overlap
 # for every nominated nonzero offset. Thus each overlapped right output is
 # uniform over82 labels excluding that clock's left output; others over83.
 # Relabelling is a uniform injection on the k observed source glyph classes.
 windows=read(ROOT/'results/coreskel3_1225_20261109/SKELETON1225.json')['windows']
 rows=[];simN=20000;rawN=10000
 for w in windows:
  clock('before_window_simulation_batch',window=w['clause'],importance_packets=simN,raw_packets=rawN)
  i,s,j,t,n=[w[k] for k in ('i','start','j','other_start','length')];d=t-s;left=ct[i][s:s+n];right=ct[j][t:t+n]
  assert consistent(left,right) and d%27!=0
  labels=sorted(set(left));index={g:k for k,g in enumerate(labels)};k=len(labels)
  board={(index[left[a]],index[left[a+d]]) for a in range(n) if 0<=a+d<n}
  overlap=max(0,n-abs(d));count,rook,components=forbidden_injections(k,board)
  denominator=N**(n-overlap)*(N-1)**overlap
  exact=Fraction(count,denominator);base=Fraction(falling(N,k),denominator)
  rng=random.Random(1277100000000+w['clause']);accepted=rawhits=0
  for z in range(simN):
   image=rng.sample(range(N),k)
   accepted+=all(image[a]!=labels[b] for a,b in board)
  for z in range(rawN):
   v=[]
   for a in range(n):
    if 0<=a+d<n:
     x=rng.randrange(N-1);forbid=left[a+d];v.append(x+(x>=forbid))
    else:v.append(rng.randrange(N))
   rawhits+=consistent(left,v)
  est=float(base)*accepted/simN
  # A conservative finite standard-error guard; this is a control, not Eye p.
  se=float(base)*math.sqrt(max(.01,accepted/simN*(1-accepted/simN))/simN)
  assert abs(est-float(exact))<=6*se
  paired_adj=[]
  for a in range(n):
   for b in range(n):
    if abs((s+a)-(t+b))==1 and left[a]==right[b]:paired_adj.append([a,b,left[a]])
  rows.append(dict(id=w['clause'],i=i,s=s,j=j,t=t,n=n,offset=d,distinct_left_glyphs=k,same_clock_overlap=overlap,conditional_iid_exact=dict(numerator=exact.numerator,denominator=exact.denominator,probability=float(exact),rook_polynomial=rook,forbidden_components=components),matched_conditional_importance=dict(N=simN,accepted_injective_maps=accepted,estimate=est,standard_error=se),direct_conditional_simulation=dict(N=rawN,hits=rawhits),observed_pair_cross_adjacent_conflicts=paired_adj,probability_of_these_exact_observed_rows_under_all729=0 if paired_adj else None))
 dump('WINDOW_PROBABILITIES',dict(rows=rows,condition='Condition on the observed first ciphertext row. Plant literal source word k mod27 at these two exact offsets. Under independent unconditioned uniform injections, compute the chance that the second row has the same equality pattern (any injective relabelling). Same-clock letters differ for every nominated lag; use exact rook-polynomial inclusion/exclusion. Matched simulation samples the conditional event by importance, plus ordinary direct samples. This is not the unconditional chance of any isomorph and not an Eye p-value.',no_double_caveat='These iid calculations drop the inherited all729 conditioning to quantify the broader stateless alternative. Under the actual specified all729 arm the complete Eye packet has exact probability zero by NO_DOUBLE, independent of copy hypotheses. Null entries below mean the within-window witness alone did not decide that row, not positive likelihood.',selection='All18 isomorph windows were selected using these ciphertexts. Do not multiply these dependent probabilities or use them as discovery-corrected evidence for literal copies.',source_prior='Cyclic A27 synthetic word is a specified known-key algebra control, not public prose likelihood or a recovered source.',importance_packets=18*simN,direct_packets=18*rawN))
 dump('STAGE1',dict(status='SPECIFIED_STATELESS_PRIOR_EXCLUDED',shape_test_required=False,reason='Exact all729 no-double obstruction; no source-copy premise is needed. Cyclic/global shift-homogeneous schedules are additionally refuted conditional on copy0 and copy1. Arbitrary window-local schedules and occurrence-only no-double priors remain outside the exclusion.',copy_premise_share=dict(all729_result='0/18 required',commuting_square='2/18 required: flags0/1,50 literal cell pairs; not authenticated'),shapes='Skipped under Stage1 early-answer branch; no power pilot or main Eye shape p-values.'))
 clock('stage1_checkpoint',windows=len(rows),shape_skipped=True)
if __name__=='__main__':run()
