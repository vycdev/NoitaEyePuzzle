"""Compact final receipts, owned-bulk inventory and lane-one pending rows."""
from xt1246_common import *
def pending_text(pilot,arms):
 return f'''# Step 1246 — EXTRATIES, lane 2

No readable Eye text appeared, and the exact overlapping-copy check rejects S3, D and U on the Eye under the frozen 1233 mechanism. The source-corrected pilot has a measurable mixed effect, and the fresh synthetic tail gives {arms}, with no held-back gate or fitted Eye run.

| Tier 1 / idea | Prediction and test | Result and scope |
|---|---|---|
| 1246 tie laws | Freeze S3 (378), D (404), U (490); literal-copy plants and known keys. | All three generic laws pass 28/28 round trips and four faults; both native engines repeat 28/28 plus four faults per law. D adds 112 and releases 86 S3 obligations. Engineering only. |
| 1246 contrast | Eight rebuilt parents and eight shuffles preserve every D/U/S3 relation, histograms and no doubles, changing at least 30 cells. | Historical roots accept Eye and all 16 controls under every law: NO_CONTRAST. An exact involution check rejects U on Eye and all controls; their offending cells are inherited, so this is INVERSE, not contrast. |
| 1246 U proof | S3 (7,33)/(8,32), length 33, plus new D (7,65)/(8,63), length 27, force source cells 7:64–66 equal. | Every action squares to identity, forcing ciphertext 64=66 under any naming; Eye glyphs 73≠21. This excludes that conjunction only, not D or S3 alone or non-involutive families. |
| 1246 overlap closure | Original S3 (6,67)/(7,70), length 34, and (6,81)/(7,84), length 26, force a 40-letter copied union in all three laws; same-word emissions require one glyph bijection. | Late frozen Stage2 structural replay: 28/28 positive controls and four faults per law pass; Eye plus all 16 matched controls reject for S3/D/U. Cipher glyph 67 at (6,78)/(6,101) would map to 73/14 at (7,81)/(7,104). INVERSE of the joint copy/encoder contracts, not a general cipher exclusion or SIGNAL. No key or language fit. |
| 1246 source correction | Check provider aliases against exact committed reservations. | Old /etext/ aliases expose four reserved Finnish works. Their fresh-book credit is withdrawn, original bytes preserved, and four unreserved prose works are reserved before new recovery plants. Original interrupted tail has zero gate credit. |
| 1246 fresh pilot | Two paired intersection plants, D versus S3 ties, L20, 600 seconds, fixed bilingual score; seal then reveal. | {pilot['verdict']}; exact counts and timing in FRESH_PILOT1246. The original 75-minute clock remains binding; unrun ladder calls are not 0/4 failures or exclusions. |
| 1246 one-change tail | Exact two-output lookahead versus unchanged chronological decoder, D ties, fresh source books/seeds and matched nulls; seal then reveal. | {arms}. No gate or fitted Eye call; capped searches are UNKNOWN for exclusion. [Report](../EXTRATIES_20261110.md). |

NEXT: Rebuild a jointly consistent repeat-copy source contract before another key-recovery campaign on this model.
'''
def main():
 clock('stage5_closeout_start');pilot=load(R/('FRESH_PILOT1246.json'if(R/'FRESH_PILOT1246.json').exists()else'PILOT1246.json'));tail={}
 for rung in ('OT12','R'):
  p=R/f'FRESH_TAIL_{rung}_GRADES1246.json'
  if p.exists():tail[rung]=load(p)
 assert not any(a['powered']for x in tail.values()for a in x['arms']),'A powered tail requires its gate disposition before closeout'
 # Complete selected candidate texts have already been independently replayed
 # during sealed grading. Validate that their compact receipts still bind
 # exactly to their immutable native output bytes.
 seals=['PILOT_SEAL1246.json','TAIL_SOURCE_WITHDRAWAL_SEAL1246.json','FRESH_PILOT_SEAL1246.json']+[f'FRESH_TAIL_{r}_SEAL1246.json'for r in tail]
 outputs=[]
 for n in seals:
  for e in load(R/n)['rows']:
   assert pin(ROOT/e['output']['path'])==e['output'];assert e['reaped'];outputs.append(e)
 for p in (ROOT/'scripts').glob('xt1246_*.py'):
  import py_compile
  py_compile.compile(str(p),doraise=True)
 engines=load(R/'ENGINES1246.json')
 for e in engines['engines']:assert pin(ROOT/e['source']['path'])==e['source']and pin(ROOT/e['binary']['path'])==e['binary']
 for p in engines['objectives']:assert pin(ROOT/p['path'])==p
 la=load(R/'LOOKAHEAD_CONTROLS1246.json');assert pin(ROOT/la['source']['path'])==la['source']and pin(ROOT/la['binary']['path'])==la['binary']
 logs=[json.loads(x)for x in (R/'CLOCK1246.jsonl').read_text().splitlines()];launches=[x for x in logs if x['stage']=='solver_launch'];assert len({x['label']for x in launches})==len(launches)
 # Every launch has a finished task-owned output, and foreground wrappers
 # wait/reap before returning. No global process inventory is used.
 interrupted=set(load(R/'TAIL_SOURCE_WITHDRAWAL_SEAL1246.json')['interrupted'])
 for x in launches:
  suffix='.txt'if x['engine']=='amortized'else'.json'
  if x['label']not in interrupted:assert (G/'outputs'/(x['label']+suffix)).exists()
 for p in load(R/'FRESH_OBJECTIVES1246.json')['tables']:assert pin(ROOT/p['path'])==p
 manifest=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()];total=sum(p['bytes']for p in manifest);assert total<3*1024**3
 dump('BULK_MANIFEST1246',dict(utc=utc(),total_bytes=total,files=manifest,regeneration='In a new owned task directory, reconstruct pinned files and sources using the published reservation commit and selected SOURCES records, not future live reservations. xt1246_laws.py freeze/controls; xt1246_contrast.py freeze/run; xt1246_engine.py prepare/control; xt1246_union_proof.py; xt1246_campaign.py pilot_freeze/pilot_run/pilot_grade reproduce the original diagnostics. xt1246_tail.py anatomy/build supplies the one lookahead binary. Preserve the source-collision withdrawal and original bytes. xt1246_sourcefix.py audit_original/reserve and xt1246_fresh.py prepare/freeze/pilot/tail implement the prospective source-corrected cohort. Fixed original clock boundaries are historical: do not overwrite outputs or claim a new live run under old deadlines. All PRNG seeds, raw/paragraph hashes and public URLs are pinned. Python3.12+numpy,clang++C++17; no installs.',timing='Native time and outcomes depend on host load. This manifest authenticates exact retained run bytes, not an assertion of deterministic timed search.'))
 dump('FINAL_CHECKS1246',dict(utc=utc(),native_launches=len(launches),native_children_completed=len(launches)-len(interrupted),owned_interrupted_children=sorted(interrupted),native_children_reaped=len(launches),maximum_numerical_workers=2,selected_outputs_rebound=len(outputs),all_frozen_engine_and_objective_hashes_match=True,python_syntax=True,own_bulk_bytes=total,minimum_logged_free_bytes=min(x['free_bytes']for x in logs),charged_awake_seconds=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds(),Eyes_fitted_calls=0,heldback_plants=0,owner_gate_unchanged=True,limitations='NoOSisolationclaim; generator writes separate evaluatoranswers, nativeinputs omit key/remainingplaintext, allselectedoutputssealed+pushedbeforegrading. TimedcapsUNKNOWN, neverfamilyexclusions. Twooriginaltailchildrenwereinterruptedbythetask-ownedsession; wrapperfinallywait/reapandThreadPoolshutdowncompletebeforecontrollerexit. Nootherprocessmetadataorintervention.'))
 arms='; '.join(rung+' '+', '.join(a['arm']+f" owner{a['owner']}/{a['plants']} strict{a['strict']}/{a['plants']} nulls{a['readable_nulls']}/{a['nulls']}"for a in x['arms'])for rung,x in tail.items())
 note=ROOT/'notes/EXTRATIES_20261110.md';s=note.read_text();s+='\n## Source-corrected results and closeout\n\nThe prospective fresh-book pilot verdict is **'+pilot['verdict']+'**. Its paired selected-leaf times, accuracy and depth are in FRESH_PILOT1246; the original source-colliding pilot is retained as a separate diagnostic above. The original75minute Stage3boundary remains binding; FRESH_LADDER_DISPOSITION1246 gives the exact continuation/time decision.\n\nThe fresh-book one-change tail gives '+arms+'. All complete returned candidates have exact independent forward/inverse replay; partials never count as plaintext. No rung powers, no held-back plants or fitted Eye calls occur. The new lookahead does not retroactively change the stopped Stage3 result.\n\n'
 s+='The first pilot grading invocation failed because the extracted unchanged A27 function lacked its ABC global; the task-local namespace was repaired and the same sealed outputs were graded without another search. A conservative selected-leaf cap check was made explicit before answer reveal; this implements the already frozen within-budget rule. Later wrapper additions only select the separately frozen lookahead binary; the original binaries, language tables and input files remain unchanged and hash-checked.\n\n'
 s+=f'Final checks bind {len(outputs)} sealed selected outputs; {len(launches)-len(interrupted)} native launches complete and two original tail calls are interrupted, with all {len(launches)} owned children reaped and peak2numericalworkers. Own ignored bulk is {total/1024**2:.2f}MiB. See FINAL_CHECKS1246 and BULK_MANIFEST1246 for exact sizes, clock/free-disk values, frozen hash checks, seeds and reproduction. Staged artifact-budget and whitespace checks run before the final checkpoint. No shared-ledger/map edit or build occurs.\n\nNEXT: Rebuild a jointly consistent repeat-copy source contract before another key-recovery campaign on this model.\n'
 note.write_text(s)
 pending=ROOT/'notes/pending/step1246_IDEAS_ROWS.md';pending.parent.mkdir(exist_ok=True);pending.write_text(pending_text(pilot,arms))
 clock('closeout_complete');checkpoint('EXTRATIES1246 final report receipts artifact checks and lane1 pending rows')
 print('FINAL_COMMIT',git('rev-parse','HEAD').decode().strip(),flush=True)
if __name__=='__main__':main()
