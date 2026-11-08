"""Preserve the CP-SAT control abort; finish only the passing native controls."""
from pp1191_common import *
from pp1191_controls import tiny,brute

def receipt(tag):
 s=read(R/f'SEAL_{tag}.json');o=read(ROOT/s['output']['path']) if s.get('output') else dict(status='FAILED_CONTROL');return {k:v for k,v in o.items() if k not in ('sigma','h','plaintext','prefix_witness','keysets')}|dict(output=s.get('output'),monitor=s['monitor'])
def main():
 clock('stage1_control_close');x=read(R/'CONTROLS_PROGRESS1191.json');boundaries=[]
 for i in range(4):
  m=tiny(1191000600+i)|dict(reset=3);rng=random.Random(1191000600+i);sig=list(range(5));rng.shuffle(sig);h=[rng.randrange(2) for _ in range(3)];pt=[[rng.randrange(3) for _ in range(7)] for _ in range(3)];ct=encode(m,pt,sig,h);ct[1][5]=(ct[1][5]+1)%5;exact=next((t for t in range(1,22) if not brute(m,prefix(ct,t))),None)
  tag=f'boundary_{i}_A'
  r=receipt(tag) if (R/f'SEAL_{tag}.json').exists() else call(dict(model=m,ct=ct,first_death=True,engine='A'),30,tag)
  assert r.get('first_death_cell')==exact;boundaries.append(dict(case=i,engine='A',expected=exact,result=r))
 faults=[dict(case=i,engine=e,independently_exhaustive_UNSAT=True,result=receipt(f'fault_{i}_{e}')) for i in range(2) for e in ('A','B')];assert all(v['result']['status']=='UNSAT' for v in faults)
 full=[dict(engine=e,correct=1027,result=receipt(f'fullkey_{e}')) for e in ('A','B')];assert all(v['result']['status']=='SAT' for v in full)
 failure=read(R/'SEAL_boundary_2_B.json');assert failure['monitor']['reason']=='CHILD_ERROR'
 write(R/'CONTROLS1191.json',dict(status='PASS_NATIVE_ONLY',A='PASS',B='DROPPED_FAILED_CONTROL',passing_engines=['A'],reduced_puzzles=12,keyset_comparisons=60,rows=x['rows'],propagator_removed_identical_cases=12,overprune_mutants=x['mutants'],faults=faults,fullkey=full,boundaries=boundaries,CP_failure=dict(stage='Additional reduced first-death scheduler control 2',expected_first_death=19,seal=failure,reason='OR-Tools aborted with its own Infeasible solution! assertion; no result returned. Encoding B dropped without a scientific pilot or retry.',artifact_exception='The abort log reports an automatic /tmp/wrong_response.pb.txt dump despite repository-local TMPDIR. This unexpected library dump was not opened, hashed, moved or deleted; no further CP-SAT calls are made.'),binary=pin(active_binary()),copy_rule=pin(R/'COPY_ANCHORS1191.json')))
 with (ROOT/'notes/PHASEPROP_20261108.md').open('a') as f:f.write('\nStage 0 committed and pushed; fresh reserved books are 71030, 71032, 71034, 71035, 71036, 71037, 71038, 71039. The initial book range was already reserved, and one native build had a JSON-string quoting error; both were corrected before exposure, with receipts preserved. Stage 1: 12 independent complete keysets match BINACT, LPFRONT, native A, CP-SAT B and propagator-removed A0 (60 comparisons). All 24 lost-support mutant comparisons are caught; both independent faults and supplied-key 1027/1027 pass for both engines. Native passes four additional exact first-death controls. CP-SAT aborts in additional prefix control 2 with its own “Infeasible solution!” assertion and is DROPPED_FAILED_CONTROL. Its log reports an unexpected automatic /tmp/wrong_response.pb.txt dump despite repository-local TMPDIR; that file was not opened, hashed, moved or deleted. No further CP-SAT call is authorized in this run.\n')
 clock('stage1_complete',A='PASS',B='DROPPED_FAILED_CONTROL');checkpoint('stage1 native exact controls pass CP-SAT dropped on independent prefix-control abort')
if __name__=='__main__':main()
