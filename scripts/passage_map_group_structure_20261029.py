"""Frozen passage-map experiment: clock, protocol, exact affine feasibility, pilots."""
import os,json,time,hashlib,datetime as dt,sys,random,itertools
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DATA=Path(os.environ.get('NOITA_DATA_ROOT','/Users/vycdev/code/NoitaEyePuzzle'))
OUT=(ROOT/os.environ.get('NOITA_GROUP_OUTPUT','results/passage_map_group_structure_20261029')).resolve();GEN=OUT/'generated'
assert OUT.is_relative_to(ROOT)
START=os.environ.get('NOITA_GROUP_START_UTC','2026-10-28T21:09:26+00:00');SEED=202610292109
os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
def read(p):return json.loads(Path(p).read_text())
def put(p,x):Path(p).write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def pin(p):
 b=Path(p).read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
 b=read(OUT/'CLOCK_BASE.json');e=b['charged_before_anchor_s']+(time.monotonic_ns()-b['anchor_monotonic_ns'])/1e9
 r=dict(stage=stage,utc=dt.datetime.now(dt.timezone.utc).isoformat(),elapsed_awake_s=e,remaining_s=10800-e)
 with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(r)+'\n')
 if e>=10800:raise TimeoutError('three-hour cap')
 return r
def freeze():
 assert not (OUT/'PROTOCOL.json').exists(),'Refuse to replace a frozen protocol; use a fresh NOITA_GROUP_OUTPUT under generated.'
 OUT.mkdir(parents=True,exist_ok=True);GEN.mkdir(exist_ok=True)
 now=dt.datetime.now(dt.timezone.utc);put(OUT/'CLOCK_BASE.json',dict(start_utc=START,anchor_monotonic_ns=time.monotonic_ns(),charged_before_anchor_s=(now-dt.datetime.fromisoformat(START)).total_seconds(),cap_s=10800))
 p=dict(start_utc=START,cap_s=10800,seed=SEED,tier=1,eye_input='The 18 canonical saved maps in committed DETECTOR_REPLAY.json. No key/plaintext fitting or decoding. Saved INPUT packet is used only for frozen-detector replay check and the explicitly requested block-null generator; no raw Eye input file is opened.',
 inputs=['results/isomorph_selection_matched_20261028/DETECTOR_REPLAY.json','results/idea_marathon_5_20261028/OBSERVED_REPLAY.json','results/selection_matched_families_20261028/EYE_SCORES.json','results/idea_marathon_5_20261028/generated/INPUT.json','results/selection_matched_families_20261028/generated/NULL_STARTS.json','results/selection_matched_families_20261028/PROTOCOL.json','results/selection_matched_families_20261028/STAGE1_DIAGNOSTICS.json'],
 stages=['freeze; replay saved detector check','exact affine pilot before any eye affine solve','eye affine only if entire pilot passes','completion-free map structure','identical controls, report and delivery'],
 pilot=dict(affine=32,corrupted=32,random=64,seconds_per_case=60,initial_case_cap_s=5,pilot_total_cap_s=1200,workers=1,stop_rule='All128cases are tested; initial5s limits conserve budget. Any UNKNOWN or incorrect normalized phi fails the pilot; no retuning on cases. If initial pilot passes, repeat undecided up to60s within total cap. Eye affine and maximum-subset inference unavailable on failure.',matched='Per-map source domains are exactly the saved source domains; affine images come from random shared phi. Range-overlap constraints cannot simultaneously be held fixed under arbitrary affine positives; report this unavoidable mismatch.',positive_law='Uniform phi; slopes cycle through1,82 and random nonzero slopes; translations b!=0 for a=1. Domain sizes equal saved maps. Corrupt three random maps by independent random image injections of same sizes.',success='32/32exact normalized phi,32/32corrupted max>=15 with proved maximum,64/64random proven UNSAT and all<=60s. Verify every SAT witness independently. Gauge fixes labels0and1 to0and1.'),
 affine=dict(model='CP-SAT integer all-different phi[83], a_i1..82,b_i0..82, modular equations using exact products and quotients; cycle/path necessary filters; maximize enabled maps for subset. Never call timeout UNSAT.',eye=['all18','A-E','W1-E2 four-offset cluster','maximum compatible subset','dihedral slopes1,82','cyclic powers slopes1']),
 structure=dict(cycles='Every component of a partial injection is an open path or closed cycle; parity only for closed restriction. No full-permutation parity inferred.',union='Undirected graph of all x->m_i(x) edges on all83 labels. Every component is an invariant set for a componentwise completion, and every orbit of every completion is a union of components.',monoid='All freely reduced words over maps and inverses through length4. Prune compositions with domain<3. Count exact identity partial maps on>=3points excluding words whose message endpoints compose to same message, zero net position offset, and nonempty aligned interval. This exclusion removes every timed positional word even if numeric identity holds on extra labels too. Count distinct partial maps domain>=10 over same words including empty identity. Report all versus extras-dependent counts; extras-dependent means words involving at least one non-A-E map. Empty word and immediate inverse backtracks do not count as relations.',cluster='Offsets[-25,5,10,40]. Test commuting extensions using all jointly defined two-step arrows. Power constraint g^(offset/5), with signed exponents[-5,1,2,8]; also test a common additive offset shift by differencing pairs. Exact finite permutation model within60s; UNKNOWN if capped.',chart='Optional only: vertices are observed window contexts; zero-net-position cycles impose chart consistency. Report a constructive upper bound and elementary lower bound, not a fitted cipher.'),
 statistics=['closed_cycles_extra','fixed_points_extra','largest_union_component','identity_words_extra','distinct_maps_ge10_extra','commutation_failures_extra','cluster_power_obstruction','affine_max_subset_if_pilot_passes'],
 tails=dict(closed_cycles_extra='upper',fixed_points_extra='upper',largest_union_component='lower',identity_words_extra='upper',distinct_maps_ge10_extra='upper',commutation_failures_extra='upper',cluster_power_obstruction='lower',affine_max_subset_if_pilot_passes='upper'),
 controls=dict(target_sets_each=8192,comparators=['certified_block_null','matched_random_partial_bijections','cycle83_swap1_100_P2_pooled','nonabelian_letter_permutations_P2_pooled','planted_affine'],block='Reuse unchanged independent step60 Sampler, eight dispersed chains,65536burn-in,256thinning,1024draws/chain. Recheck frozen Rhat<1.05 and both ESS>=400 on changed and extras; otherwise label uncertified. A-E only relabelled, so only extras-dependent endpoints compared; largest component uses all edges and is extras-dependent only relative to the fixed A-E baseline.',random='For each source and target label occurrence preserve exact within-side set overlap by one common source permutation and one independent target permutation, and randomize each map pairing uniformly. This preserves domain/range set intersections and sizes, but not cross-domain-range intersections; separate fixed-support pairing control preserves ALL set intersections exactly and is used as the primary random control.',pooled='Fresh supplied-key P2 source from step60 exact edited-tree mechanism and9pinned books; with-replacement200char excerpts, new seed, independent key each packet. Pool detected passages in exact window-length bins; each output set draws without replacement18maps matching saved lengths, in deterministic FIFO order; map positions/labels remain intact, chart identities count only within original packet IDs. Max65536packets/law, or1800seconds/law; stop at8192sets; if scarce report achieved count and no confirmatory p unless resolution<=.005. Minimum128sets requested; no manufactured passages. Main map sets may share packet ancestors; report dependence.',affine='8192fresh sets with witnessed affine phi, same domains and lengths, unrelated charts; supplied witnesses provide SAT without recovery.'),
 inference=dict(correction='Bonferroni40=8endpoints*5comparators, not reduced if pilot/controls unavailable',M=40,N=8192,min_corrected_p=40/8193,threshold_corrected=.05,required_resolution=.005,p='inclusive add-one tails (1+count)/(N+1); unknown solver endpoint unavailable, not zero. No p if actual resolution>0.005. Positive controls are explicitly model-conditioned, not cipher evidence.',historical='18maps and prior structure exposed. Retrospective conditional screen, no holdout or family exclusion.'),
 budget=dict(pilot_s=1200,each_pool_law_s=1800,controls_reserve_s=1200,delivery_reserve_s=1200,max_processes_threads=6),safety='No private/scratch search, raw Eye file, historical answers, decoding, game/login/contact/post/settings/power logs or other-process actions. Writes only task worktree, ignored generated, and optional venv. No AGENTS growth. One executor, no subagents.')
 assert p['inference']['min_corrected_p']<=.005
 put(OUT/'PROTOCOL.json',p);put(OUT/'FREEZE.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),protocol=pin(OUT/'PROTOCOL.json'),detector=pin(ROOT/'scripts/isomorph_selection_matched_20261028.cjs'),clock=clock('stage1 frozen before new eye statistic')))
 print(json.dumps(read(OUT/'FREEZE.json')))
def map_decomp(h):
 d=dict(h['arrows']);rev={y:x for x,y in d.items()};seen=set();paths=[];cycles=[]
 for x in d:
  if x not in rev:
   a=[x];seen.add(x)
   while a[-1] in d:a.append(d[a[-1]]);seen.add(a[-1])
   paths.append(a)
 for x in d:
  if x not in seen:
   a=[];z=x
   while z not in seen:a.append(z);seen.add(z);z=d[z]
   assert z==x;cycles.append(a)
 return paths,cycles
def slopes(h):
 paths,cy=map_decomp(h);d=dict(h['arrows']);fixed=sum(x==y for x,y in d.items());nonfixed=any(x!=y for x,y in d.items());out=[]
 for a in range(1,83):
  if a==1:
   if not nonfixed:out.append(a)
   elif not fixed and all(len(c)==83 for c in cy):out.append(a)
  else:
   order=next(k for k in (1,2,41,82) if pow(a,k,83)==1)
   if fixed<=1 and all(len(c)==1 or len(c)==order for c in cy) and all(len(p)-1<order for p in paths):out.append(a)
 return out
def solve(H,seconds=5,maximum=False,allowed=None):
 from ortools.sat.python import cp_model
 t=time.monotonic();m=cp_model.CpModel();p=[m.new_int_var(0,82,f'p{x}') for x in range(83)];m.add_all_different(p);m.add(p[0]==0);m.add(p[1]==1)
 sels=[];aa=[];bb=[];filters=[]
 for i,h in enumerate(H):
  A=slopes(h);A=[a for a in A if allowed is None or a in allowed];filters.append(A);sel=m.new_bool_var(f's{i}');sels.append(sel)
  if not maximum:m.add(sel==1)
  if not A:m.add(sel==0);A=[1]
  a=m.new_int_var_from_domain(cp_model.Domain.from_values(A),f'a{i}');b=m.new_int_var(0,82,f'b{i}');aa.append(a);bb.append(b)
  for x,y in h['arrows']:
   prod=m.new_int_var(0,6724,'t');q=m.new_int_var(0,82,'q');m.add_multiplication_equality(prod,[a,p[x]]);m.add(prod+b==p[y]+83*q).only_enforce_if(sel)
 if maximum:m.maximize(sum(sels))
 s=cp_model.CpSolver();s.parameters.max_time_in_seconds=seconds;s.parameters.num_search_workers=1;s.parameters.random_seed=SEED%2147483647
 status=s.solve(m);r=dict(status=s.status_name(status),seconds=time.monotonic()-t,filters=filters,bound=s.best_objective_bound if maximum else None)
 if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
  phi=[s.value(v) for v in p];sel=[i for i,v in enumerate(sels) if s.value(v)];ab=[[s.value(aa[i]),s.value(bb[i])] for i in range(len(H))]
  assert len(set(phi))==83 and all((ab[i][0]*phi[x]+ab[i][1])%83==phi[y] for i in sel for x,y in H[i]['arrows'])
  r.update(phi=phi,selected=sel,size=len(sel),ab=ab)
 return r
def affine_plant(H,rng,corrupt=0):
 phi=rng.sample(range(83),83);inverse=[phi.index(x) for x in range(83)];out=[]
 for i,h in enumerate(H):
  a=[1,82,rng.randrange(1,83)][i%3];b=rng.randrange(1,83) if a==1 else rng.randrange(83)
  out.append({**{k:v for k,v in h.items() if k!='arrows'},'arrows':[[x,inverse[(a*phi[x]+b)%83]] for x,_ in h['arrows']]})
 for i in rng.sample(range(len(H)),corrupt):
  ys=rng.sample(range(83),len(out[i]['arrows']));out[i]['arrows']=[[x,y] for (x,_),y in zip(out[i]['arrows'],ys)]
 inv=pow((phi[1]-phi[0])%83,-1,83);norm=[(x-phi[0])*inv%83 for x in phi]
 return out,norm
def pilot():
 clock('stage2 before affine pilot');H=read(OUT/'MAPS.json');rows=[];t=time.monotonic();rng=random.Random(SEED+1000)
 for kind,n in [('affine',32),('corrupted',32),('random',64)]:
  for trial in range(n):
   if kind=='random':
    P=[{**h,'arrows':[[x,y] for (x,_),y in zip(h['arrows'],rng.sample(range(83),len(h['arrows'])))]} for h in H];truth=None
   else:P,truth=affine_plant(H,rng,3 if kind=='corrupted' else 0)
   remaining=1200-(time.monotonic()-t)
   result=solve(P,min(5,max(.01,remaining)),maximum=kind=='corrupted') if remaining>0 else dict(status='NOT_RUN_BUDGET')
   result.pop('filters',None);row=dict(kind=kind,trial=trial,**result)
   row['exact_normalized_phi']=result.get('phi')==truth if truth else None
   row['success']=(result['status']=='OPTIMAL' and (row['exact_normalized_phi'] if kind=='affine' else result.get('size',0)>=15 if kind=='corrupted' else False)) if kind!='random' else result['status']=='INFEASIBLE'
   rows.append(row)
   with (GEN/'PILOT_ROWS.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
   if trial%8==0:print(json.dumps({k:v for k,v in row.items() if k not in ('phi','ab','selected')}),flush=True);clock('stage2 pilot '+kind+' '+str(trial))
 summary={k:dict(cases=n,success=sum(r['success'] for r in rows if r['kind']==k),statuses={s:sum(r['status']==s for r in rows if r['kind']==k) for s in sorted({r['status'] for r in rows if r['kind']==k})},max_seconds=max(r.get('seconds',0) for r in rows if r['kind']==k)) for k,n in [('affine',32),('corrupted',32),('random',64)]}
 passed=all(r['success'] for r in rows);put(OUT/'PILOT.json',dict(summary=summary,passed=passed,eye_affine_authorized=passed,rows_file=pin(GEN/'PILOT_ROWS.jsonl'),clock=clock('stage2 pilot checkpoint; affine stopped if power fails')));print(json.dumps(summary))
if __name__=='__main__':
 {'freeze':freeze,'pilot':pilot,'clock':lambda:print(json.dumps(clock(' '.join(sys.argv[2:]))))}[sys.argv[1]]()
