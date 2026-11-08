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
 from cd1186_readability import prepare
 prepare()
 f=dict(stage='FREEZE1186',before_Eye_bytes=True,packet_path='generated/fg1179/inputs/eye_once.json',packet_sha=SHA,readability_rule=RULE,first_death_cap=120,first_death_controls=dict(iid=list(range(1186990000,1186990006)),opening=list(range(1186991000,1186991006))),unknown='Capped exact searches remain UNKNOWN; no gate/family exclusion/first-death rank credit.',selection='Among containing-K language-envelope M1 bands, minimize pooled standardized squared distance on six bins, ties smaller r; else r3. POWER_FAIL forces r3. No search result enters selection.',all_candidate_r=[2,3,6],profile=pin(R/'PROFILE_BANDS1186.json'),power=pin(R/'POWER1186.json'),model=pin(R/'MODEL1186.json'),aliases=pin(R/'ALIAS_REAL1186.json'),pilots=pin(R/'PILOT1186.json'),code=[pin(p)for p in sorted((ROOT/'scripts').glob('cd1186_*'))],binary=pin(G/'cd1186_solver'),H='If selected R pilot has no exact output, supplied tau/naming hidden on both pilot plants, equal600s. Optional full-AF-global supplied diagnostic at600s distinguishes schedule enumeration from naming. No recovery credit.',Eye_route='Only if selected fresh R owner gate passes: exactlyone frozen M1 full Eye call with first-death and12matchedcomparisons; otherwise same one first-death legality call without recovery claim. SAT independently reencrypts, frozen readability+equal decoys; readableEyeSATstopsverification.',caps='All exposed pilots600s; selected ladder/gate120s unchanged if fullcallfits; firstdeath120s all13; hard3:10scientific cut thencloseout.',proof='M1tau aliases proved with realizable previous-letter exposures and inherited AF chart/offset support proof.',separation='Procedural separate answer/input/output files, one executor, not independent or OS enforced.')
 write(R/'FREEZE1186.json',f);clock('stage2_complete');checkpoint('FREEZE1186 sealed decoder profiles routes before any Eye bytes')
if __name__=='__main__':main()
