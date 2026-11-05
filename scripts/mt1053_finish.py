"""Compact handoff, generated manifest and final task-owned scope check."""
from mt1053_common import *
def main():
 clock('closeout_before');recount=read(R/'RECOUNT1053.json');assert recount['status']=='PASS'
 pending=ROOT/'notes/pending/step1053_IDEAS_ROWS.md'
 pending.parent.mkdir(parents=True,exist_ok=True)
 pending.write_text('''# Step 1053 lane 2 handoff

We built two fresh English A4 plants with all eighteen Eye-shaped copied passages and all 36 opening forks, and independently replayed their sources, physical encryptions and detected ties. The unchanged detector and six-letter trim covered 229 and 262 positions at 100% and 98.52% purity, so the required 250 positions per plant failed and no decoder pilot, owner gate, Eye search or request draft was admitted.

| Date / tier / task | Hypothesis and expected result | Test and numerical result | Status and limits |
|---|---|---|---|
|2026-11-05 / Tier 1 / step1053|Exact copied interior passages provide enough ciphertext-only ties to admit a P1 naming pilot at the 48-letter shape.|Two fresh English A4 plants; exact 18 copies/36 forks, 363 copied positions in 111 classes; m=6 detector ties: 229 positions,159/159 true pairs and 262 positions,200/203 true pairs; both detector replays and 2,054-character physical replays pass.|UNCLEAR / TIES_BELOW_COVERAGE: first plant misses the frozen250-position prerequisite. Zero search calls; all arms, null emissions, anatomy,96-letter rung and owner gate are not measured. No REQUEST_DRAFT_1053. [Report](../MAP_TIED_P1_20261105.md), [recount](../../results/map_tied_p1_1053_20261105/RECOUNT1053.json).|

NEXT: Measure detector-strength and six-letter-trimming losses against the eighteen exact copied passages on a fresh A4 Eye-geometry cohort.
''')
 with(ROOT/'notes/MAP_TIED_P1_20261105.md').open('a')as f:f.write('''

The independent recount is **PASS**: two source/seed replays, both separate physical implementations on **2,054 characters**, all eighteen ciphertext-isomorphic copy windows per plant, all 36 opening forks, every disclosed public-book overlay and exact native/brute-force detector agreement. The graph independently reconstructs 363 positions/111 classes/365 direct pairs/482 closure pairs, or 514 positions/153 classes with openings. Thirty overlay occurrences per plant use ten source windows, in addition to six base-builder joins; only one of the 36 individual passage endpoint pairs in each plant happens to land at two word boundaries. Fixed overlapping map coordinates constrain the endpoints; the word-boundary preference applies to source overlay windows and does not justify calling the complete bodies continuous prose.

As a post-outcome description only, the same detector hits cover **316/348 positions before trimming** and **229/262 after m=6 trimming**. All eighteen imposed copy windows are ciphertext-isomorphic, but only **6/18 and 10/18** pass the detector's strength/literal screens at exactly those declared window ends. Maximal-hit merging and extension differ from counting the eighteen map windows. These diagnostics do not change the detector, source prior or failed prerequisite and are not a fresh calibration.

The first recount adapter compared in-memory tuple locations with JSON lists and stopped after reconstructing the same text. Canonical JSON comparison corrected that metadata-only mismatch; the initial error receipt is retained under generated storage, and no search or plant draw was repeated. Initial discovery used a filtered filename-only inventory over results that was broader than the exact-path rule; it opened or hashed no protected fixture, historical Eye answer or protected job content. Subsequent scientific access used the named inputs and committed metadata allowlist. Source downloads are the four originally reserved development candidates; two failed the English-language check and two supplied both development plants. No other source role is consumed.

The task edits only scripts/mt1053_*, this results directory, this report and notes/pending/step1053_IDEAS_ROWS.md. The shared ledger, README, AGENTS and research-map files are untouched; no map build is run. Generated books, packets, answers, detector library, temporary files and caches stay ignored and have a SHA-256/size manifest. No Eye search, menu read, pinned Eye tie-clause read, protected long-job access, private fixture, game/save/login, installation, contact, external research post, other-process intervention, settings change or power/event-log access occurs. All own helpers have exited after closeout.

NEXT: Measure detector-strength and six-letter-trimming losses against the eighteen exact copied passages on a fresh A4 Eye-geometry cohort.
''')
 write(R/'REPRODUCE1053.json',dict(python=PY,dependencies=['Python3.12standardlibrary','clang++ with C++17'],workers=1,threads=1,seeds=dict(source=[1053100000,1053100001],key=[1053200000,1053200001],reservation_order=1053000000),offline_saved_input_verification=f'{PY} scripts/mt1053_recount.py',plant_regeneration=f'{PY} scripts/mt1053_plants.py',detector_regeneration=f'{PY} scripts/mt1053_ties.py',regeneration_scope='Use the committed frozen RESERVATIONS1053 and its two accepted public sources, check all raw/normalized/collapsed hashes. Regeneration may change timestamps and platform linker IDs, never source draws, key seeds, plaintext or detector ties. Do not rerun stage0againstnewlaneheads to reproduce the originalreservation audit.',freshness='Saved metadata inventory pins all committed heads and blobs; only permittedmetadata was read. Recount verifies original pushedpreplant reservation.',no_search_binary_built=True))
 changed=subprocess.check_output(['git','status','--porcelain','--untracked-files=all'],text=True).splitlines()
 allowed=['scripts/mt1053_','results/map_tied_p1_1053_20261105/','notes/MAP_TIED_P1_20261105.md','notes/pending/step1053_IDEAS_ROWS.md']
 assert all(any(row[3:].startswith(p)for p in allowed)for row in changed),changed
 elapsed=clock('closeout_checkpoint',recount='PASS',pilot_calls=0,owner_gate_calls=0,request_draft=False)
 write(R/'ACCOUNTING1053.json',dict(start_utc=START.isoformat(),awake_minutes_at_closeout=elapsed,charged_machine_minutes_at_closeout=elapsed,publication_allowance_minutes=5,conservative_charge_upper_minutes=elapsed+5,budget_machine_minutes=200,awake_cap_minutes=210,maximum_numerical_workers=1,library_threads_each=1,native_search_seconds=0,all_own_helpers_complete=True,termination='Failed frozenStage1coverage prerequisite; no dependentsearchadmitted.',original_restart_extension_needed=False))
 manifest=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()]
 write(R/'GENERATED_MANIFEST1053.json',dict(files=manifest,count=len(manifest),total_bytes=sum(z['bytes']for z in manifest),scripts=[pin(p)for p in sorted((ROOT/'scripts').glob('mt1053_*'))],reproduction=pin(R/'REPRODUCE1053.json')))
 print('Closeout complete; only task-owned files changed.',flush=True)
if __name__=='__main__':main()
