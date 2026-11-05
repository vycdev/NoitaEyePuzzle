"""Checkpoint the failed coverage prerequisite without drawing new plants."""
from mt1053_common import *
def main():
 clock('stage1_stop_before');z=read(R/'TIES1053.json')
 if z['status']=='TIES_ABSENT_A4'and any(v['positions']for v in z['rows']):
  write(G/'TIES_INITIAL_LABEL1053.json',z)
  z.update(status='TIES_BELOW_COVERAGE',label_correction='The first wrapper conflated a failed250position threshold with zero detectableties. Seven and fifteen hits are present. Only the label is corrected; no ciphertext, plant, seed, tie, purity result or threshold changes.',stage2_admitted=False)
  write(R/'TIES1053.json',z)
 assert not z['stage2_admitted']
 res=read(R/'RESERVATIONS1053.json');sources=read(R/'SOURCES_DEVELOPMENT1053.json')
 res.update(status='DEVELOPMENT_COMPLETE_COVERAGE_STOP',used_ids=[b['book']for b in sources['books']],plant_count=2,development_sources=pin(R/'SOURCES_DEVELOPMENT1053.json'),pilot_plants=0,gate_plants=0,stage0_reservation_commit='6e08638f9',source_rejects=sources['rejects'])
 write(R/'RESERVATIONS1053.json',res)
 reason='Stage1requires at least250detectedtrimmedtie positions per developmentplant. Case0has229. The coverage prerequisite fails; no redraw, detector retuning, margin change or stage2/3/4search is admitted. Case1alsohas98.52percent purity, which would permitSOFTonly ifcoveragehadpassed.'
 write(R/'CONTROLS1053.json',dict(status='STAGE2_NOT_ADMITTED',reason=reason,stage1_independent_detector_cases=2,stage1_all18copies_and36opening_forks_checked=True,stage2_reduced_sets=0,stage2_faults=0,stage2_supplied_key_truths=0,stage2_untied_transcripts=0))
 write(R/'PILOT1053.json',dict(status='NOT_ADMITTED_STAGE1_COVERAGE',reason=reason,plants=0,nulls=0,search_calls=0,arms={a:dict(owner_successes=None,positive_trials=0,null_emissions=None,null_trials=0)for a in ['P1','T-SOFT','T-HARD']},no_zero_of_four_claim=True))
 write(R/'ANATOMY1053.json',dict(status='NOT_APPLICABLE_NO_SEARCH',true_root_ranks=None,names_bound=None,names_correct=None,untied_vs_tied=None,best_states=0))
 write(R/'GATE1053.json',dict(status='NOT_ADMITTED_STAGE1_COVERAGE',reason=reason,plants=0,nulls=0,search_calls=0,request_draft_exists=False,eye_tie_clauses_read=False,eye_menu_read=False,eye_search_calls=0,submission=False))
 with(ROOT/'notes/MAP_TIED_P1_20261105.md').open('a')as f:f.write('''

Stage 0 completed at **06:18:56 UTC (4.993 charged minutes)**, covering **1,327 metadata observations / 332 unique blobs**, all fifteen available clone heads plus fetched origin/main. The inaccessible protected namespaces are 1045/1050; 1053 had no prior reservation when the audit ran. Commit `6e08638f9` then published this run's reservation before any plant existed. Two candidate development books failed public download/language checks; the two accepted fresh sources are PG41917 and PG72611, pooled across both development plants. All sixteen candidate IDs remain reserved.

Stage 1 completed at **06:21:09 UTC (7.203 charged minutes)**. Both synthetic packets satisfy all 36 opening forks, all eighteen copied windows, 363 copied positions in 111 classes, and exact independent physical decoding. The frozen native detector agrees exactly with the independent brute-force detector on both complete packets.

|Development plant|Detector passages|Trimmed tie positions|True / asserted pairs|False pairs|Purity|
|---|---:|---:|---:|---:|---:|
|0|7|229|159/159|0|100%|
|1|15|262|200/203|3|98.52%|

**TIES_BELOW_COVERAGE.** The task's prerequisite says “copies must produce detectable isomorph ties covering at least 250 positions per plant”. Plant 0 has 229, so the prerequisite fails. Ties are present: the initial wrapper's TIES_ABSENT_A4 label overstated the result and is corrected without changing any measurement; its first receipt is preserved under ignored storage. Plant 1's three false pairs also prevent treating all detector ties as guaranteed plaintext equalities. Its purity would require the soft arm if the coverage prerequisite had passed. No seed, source draw, detector parameter or margin is changed after observing this result.

Stages 2–4 are **not admitted by the failed Stage 1 coverage prerequisite**. There are zero decoder calls, zero pilot/gate plants and zero null trials. P1, T-SOFT and T-HARD therefore have no pilot denominator or null-emission measurement; none is reported as 0/4 or as a successful negative control. Names bound/correct and root-rank anatomy are not applicable. The 96-letter rung is not run because it is conditional on an admitted 48-letter pilot. No REQUEST_DRAFT_1053.json exists; no Eye tie clauses, 512-entry menu, Eye ciphertext or long-job tree is read, searched or fitted.

Readable passages exist only in the deliberately assembled synthetic answers. No unknown-key plaintext is emitted. This prerequisite failure supplies no cipher-family exclusion, recovery-gate credit or new cipher SIGNAL. Closeout independently recounts the builder, public-source windows, detector ties and physical encryptions; it does not retry the failed qualification.
''')
 clock('stage1_stop_checkpoint',status=z['status'],search_calls=0)
if __name__=='__main__':main()
