"""Finalize the synthetic-only stage, freeze all conditional Eye routes."""
from cd1186_harness import *
from cd1186_model import *
def main():
 clock('stage2_finish_before')
 for p in [R/'PILOT1186.json',*R.glob('PILOT_SEAL_*.json')]:
  x=read(p);raw=p.read_bytes();write(G/'outputs'/('unabridged_'+p.name),x);write(p,x)

 write(R/'BUDGET_AMENDMENT1186.json',dict(before_fresh_ladder_gate_generation=True,exposed_pilot_cap_unchanged=600,ladder_gate_Eye_and_all12controls_cap=120,reason='Reserve the same budget for fresh validation and the13frozen actual/comparison calls within the3.5hourcap. This changes no completed run or grade. Original proposed600s ladder/gate caps remain historical; fresh protocol is frozen at120s before reserved cases.',H_cap=600))
 # Exact residue-connectivity certificate: equality at realizable t1..48
 # forces equality at t0 for any two allowed periods, so the initial audit's
 # t0..48 signature uniqueness also proves realizable t1..48 uniqueness.
 proofs=[]
 for P in(13,17,19,23):
  for Q in(13,17,19,23):
   parent=list(range(P+Q))
   def root(x):
    while parent[x]!=x:x=parent[x]
    return x
   for t in range(1,49):parent[root(t%P)]=root(P+t%Q)
   assert root(0)==root(P)
   proofs.append(dict(P=P,Q=Q,t0_forced_by_t1_to_48=True))
 initial=read(R/'ALIAS1186.json');assert initial['status']=='PASS'
 write(R/'ALIAS_REAL1186.json',dict(status='PASS',realizable_cells=[1,48],initial_audit=pin(R/'ALIAS1186.json'),period_pair_certificates=proofs,proof='For fixed previous letter, each time index carries a27tuple with periodP. Equality of two schedules at1..48 joins A[tmodP]toB[tmodQ]. Finite residue connectivity joins A0toB0 for every16periodpair; hence the audited0..48signature equality is implied. Uniqueness of audited signatures therefore implies uniqueness on realizable exposures1..48.',authoritative=True))
 # Mask-cache and full-first wrapper optimization after the entire original pilot cohort. No
 # semantic domain, inner branch order or paid-key menu changes; retain all V1 runs.
 m=child(['clang++','-std=c++17','-O3',ROOT/'scripts/cd1186_solver.cpp','-o',G/'cd1186_solver_v2'],120,'build_v2',True);assert m['reason']=='EXIT'
 m=child(['clang++','-std=c++17','-O3',ROOT/'scripts/cd1186_selftest.cpp','-o',G/'cd1186_selftest_v2'],120,'build_selftest_v2',True);assert m['reason']=='EXIT'
 m=child([G/'cd1186_selftest_v2',G/'outputs/selftest_v2.json'],120,'selftest_v2',True);assert m['reason']=='EXIT';assert read(G/'outputs/selftest_v2.json')['status']=='PASS'
 (G/'cd1186_solver').write_bytes((G/'cd1186_solver_v2').read_bytes());(G/'cd1186_solver').chmod(0o755)
 control=read(G/'answers/control.json');sp=dict(config=config(3),ct=control['ciphertext'],supplied=control['key'],sigma=control['sigma'],tau=control['key']['tau']);o=call(sp,60,'v2_control_supplied');check(o,config(3),control['ciphertext']);assert o['plaintext']==control['plaintext'];o=call(sp|dict(tau=[0]*27,crib=control['plaintext']),60,'v2_control_tau_mutant');assert o['status']=='UNSAT'

 # Reuse exposed pilot inputs, never claim this as fresh validation. All fresh
 # reserved ladder/gate cases remain untouched.
 from cd1186_stage2 import grade
 pp=read(R/'PILOT_INPUT_SEAL1186.json')['packets'];replays=[]
 for r in(2,3,6):
  out=[]
  for i,p in enumerate(pp[str(r)]):
   a=read(ROOT/p['answer']['path'])
   if(dt.datetime.now(dt.timezone.utc)-START).total_seconds()+610>8400:out.append(dict(status='UNRUN_TIME_LIMIT'));continue
   out.append(call(dict(config=config(r),ct=a['ciphertext']),600,f'v2_pilot_R_r{r}_{i}'))
  write(R/f'V2_R_SEAL_r{r}1186.json',dict(outputs=out,both_sealed_before_grading=True))
  gs=[grade(o,read(ROOT/p['answer']['path']))for o,p in zip(out,pp[str(r)])];replays.append(dict(r=r,outputs=out,grades=gs))
 write(R/'V2_PILOT1186.json',dict(rows=replays,exposed_same_inputs=True,fresh_gate_credit=False,change='Cache affine source coordinates and exact full-source unary masks by body and phase; identical domains, inner order and model; first-death mode first proves full legality then uses remaining cap for exact boundary; a capped boundary retains a completed full UNSAT proof.',V1_binary=pin(G/'pinned/cd1186_solver_v1'),V2_binary=pin(G/'cd1186_solver'),selftest=pin(G/'outputs/selftest_v2.json')))
 x=read(R/'MODEL1186.json');write(G/'pinned/MODEL1186_inherited_labels.json',x);x['configurations']={str(r):config(r)for r in(2,3,6)};x['metadata_correction']='Inherited config paid-count labels now include27log2(r); top-levelbits were already correct. No semantic parameter, search, input or completed grade changed.';write(R/'MODEL1186.json',x)
 from cd1186_readability import prepare
 prepare()
 from cd1186_eye import random_packet
 controls=[]
 for conditioned in(False,True):
  for i in range(6):
   label=('opening'if conditioned else'iid')+str(i);seed=(1186991000 if conditioned else 1186990000)+i;data=random_packet(seed,conditioned);assert data==random_packet(seed,conditioned)
   if conditioned:
    assert all(next(t for t,(a,b)in enumerate(zip(data[x],data[y]))if a!=b)==fork for x,y,fork in TREE)
    assert [a==b for a,b in zip(data[0][:49],data[1][:49])]==MASK
   path=G/f'inputs/comparison_packet_{label}.json';write(path,dict(ct=data));controls.append(dict(label=label,seed=seed,input=pin(path),seed_replayed=True))
 write(R/'COMPARISON_INPUT_SEAL1186.json',dict(controls=controls,before_Eye_bytes=True))
 f=dict(stage='FREEZE1186',before_Eye_bytes=True,packet_path='generated/fg1179/inputs/eye_once.json',packet_sha=SHA,readability_rule=RULE,first_death_cap=120,comparison_inputs=controls,readability_decoys='Every returned fullSAT gets one independently per-body shuffled equal-unigram decoy, seed1186992000+callindex. FrozenA27v3scores both; fullEyeSATaccepted stopsforverification.',first_death_controls=dict(iid=list(range(1186990000,1186990006)),opening=list(range(1186991000,1186991006))),unknown='Capped exact searches remain UNKNOWN; no gate/family exclusion/first-death rank credit.',selection='Among containing-K language-envelope M1 bands, minimize pooled standardized squared distance on six bins, ties smaller r; else r3. POWER_FAIL forces r3. No search result enters selection.',all_candidate_r=[2,3,6],profile=pin(R/'PROFILE_BANDS1186.json'),power=pin(R/'POWER1186.json'),model=pin(R/'MODEL1186.json'),aliases=pin(R/'ALIAS_REAL1186.json'),pilots=pin(R/'PILOT1186.json'),code=[pin(p)for p in sorted((ROOT/'scripts').glob('cd1186_*'))],binary=pin(G/'cd1186_solver'),H='If any selected R pilot lacks an exact output, supplied tau/naming hidden on both pilot plants, equal600s. Optional full-AF-global supplied diagnostic at120s distinguishes schedule enumeration from naming. No recovery credit.',Eye_route='Only if selected fresh R owner gate passes: exactlyone frozen M1 full Eye call with first-death and12matchedcomparisons; otherwise same one first-death legality call without recovery claim. SAT independently reencrypts, frozen readability+equal decoys; readableEyeSATstopsverification.',caps='All exposed pilots600s; selected ladder/gate120s unchanged if fullcallfits; firstdeath120s all13; hard3:10scientific cut thencloseout.',first_death_wrapper='Full legality first; if UNSAT, remaining same120s cap localizes exact boundary. A capped boundary is UNKNOWN independently of a completed full UNSAT proof. Same wrapper in freshRladder/gate, Eye andall12controls.',proof='M1tau aliases proved with realizable previous-letter exposures and inherited AF chart/offset support proof.',separation='Procedural separate answer/input/output files, one executor, not independent or OS enforced.')
 write(R/'FREEZE1186.json',f);clock('stage2_complete');checkpoint('FREEZE1186 sealed decoder profiles routes before any Eye bytes')
if __name__=='__main__':main()
