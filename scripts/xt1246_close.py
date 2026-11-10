"""Compact final receipts, owned-bulk inventory and lane-one pending rows."""
from xt1246_common import *
def main():
 clock('stage5_closeout_start');pilot=load(R/'PILOT1246.json');tail={}
 for rung in ('OT12','R'):
  p=R/f'TAIL_{rung}_GRADES1246.json'
  if p.exists():tail[rung]=load(p)
 assert not any(a['powered']for x in tail.values()for a in x['arms']),'A powered tail requires its gate disposition before closeout'
 # Complete selected candidate texts have already been independently replayed
 # during sealed grading. Validate that their compact receipts still bind
 # exactly to their immutable native output bytes.
 seals=['PILOT_SEAL1246.json']+[f'TAIL_{r}_SEAL1246.json'for r in tail]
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
 for x in launches:
  suffix='.txt'if x['engine']=='amortized'else'.json';assert (G/'outputs'/(x['label']+suffix)).exists()
 manifest=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()];total=sum(p['bytes']for p in manifest);assert total<3*1024**3
 dump('BULK_MANIFEST1246',dict(utc=utc(),total_bytes=total,files=manifest,regeneration='xt1246_stage0.py (use published reservation snapshot and fixed selectedSOURCES1246, not futureliveIDs); xt1246_laws.py freeze/controls; xt1246_contrast.py freeze/run; xt1246_engine.py prepare/control; xt1246_union_proof.py; xt1246_campaign.py pilot_freeze/pilot_run/pilot_grade; conditional ladderfunctions only ifpilotpowers; xt1246_tail.py anatomy/build/freeze/run; xt1246_close.py. Refuse overwrites of sealed outputs. Seeds/hashes/sourceURLs in receipts. Python3.12+numpy,clang++C++17; no installs.',timing='Native time and outcomes depend on host load. This manifest authenticates exact retained run bytes, not an assertion of deterministic timed search.'))
 dump('FINAL_CHECKS1246',dict(utc=utc(),native_launches=len(launches),native_children_completed_and_reaped=len(launches),maximum_numerical_workers=2,selected_outputs_rebound=len(outputs),all_frozen_engine_and_objective_hashes_match=True,python_syntax=True,own_bulk_bytes=total,minimum_logged_free_bytes=min(x['free_bytes']for x in logs),charged_awake_seconds=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds(),Eyes_fitted_calls=0,heldback_plants=0,owner_gate_unchanged=True,limitations='NoOSisolationclaim; generator writes separate evaluatoranswers, nativeinputs omit key/remainingplaintext, allselectedoutputssealed+pushedbeforegrading. TimedcapsUNKNOWN, neverfamilyexclusions.'))
 arms='; '.join(rung+' '+', '.join(a['arm']+f" owner{a['owner']}/{a['plants']} strict{a['strict']}/{a['plants']} nulls{a['readable_nulls']}/{a['nulls']}"for a in x['arms'])for rung,x in tail.items())
 note=ROOT/'notes/EXTRATIES_20261110.md';s=note.read_text();s+='\n## Final synthetic tail and closeout\n\n'+arms+'. All complete returned candidates have exact independent forward/inverse replay; partials never count as plaintext. No rung powers, no held-back plants or fitted Eye calls occur. The new lookahead does not retroactively change the stopped Stage3 result.\n\n'
 s+='The first pilot grading invocation failed because the extracted unchanged A27 function lacked its ABC global; the task-local namespace was repaired and the same sealed outputs were graded without another search. A conservative selected-leaf cap check was made explicit before answer reveal; this implements the already frozen within-budget rule. Later wrapper additions only select the separately frozen lookahead binary; the original binaries, language tables and input files remain unchanged and hash-checked.\n\n'
 s+=f'Final checks bind {len(outputs)} sealed selected outputs; {len(launches)} native launches finish and are reaped, with peak2workers. Own ignored bulk is {total/1024**2:.2f}MiB. See FINAL_CHECKS1246 and BULK_MANIFEST1246 for exact sizes, clock/free-disk values, frozen hash checks, seeds and reproduction. Staged artifact-budget and whitespace checks run before the final checkpoint. No shared-ledger/map edit or build occurs.\n\nNEXT: Freeze a largest consistent subset of the extra windows with S3, starting by removing the certified conflicting (7,65)/(8,63) window, and test its exact roots with newly matched controls before another decoder campaign.\n'
 note.write_text(s)
 pending=ROOT/'notes/pending/step1246_IDEAS_ROWS.md';pending.parent.mkdir(exist_ok=True);pending.write_text('# Step1246 — EXTRATIES, lane2\n\nNo readable Eye text appeared; allthreegeneric source laws pass engineering controls, but one new window and oneS3window jointly contradict the1233involution law on the Eye. The pairedL20pilot is UNPOWERED_TIES, the prescribed OT12/Rladder and gate are not authorized, and the separately sealed one-change synthetic tail gives '+arms+'.\n\n| Tier1 / idea | Prediction and exact test | Result and scope |\n|---|---|---|\n|1246-tielaws|Freeze S3(378),D(404),U(490); literalcopygenerator and28knownkeys/fourfaults perlaw.|All3generic laws pass28/28and4/4; bothnativeenginesrepeat28/28+4/4perlaw. Engineeringonly,0gatecredit. Dadds112anddrops86S3obligations.|\n|1246-contrast|Rebuild8parents+8shuffles preservingallD/U/S3relations,histograms,nodoubles,>=30changes; runexactownroot.|S3/D/UhistoricalrootEye+16nullsallSURVIVE,NO_CONTRAST. Extra exactinvolution rootrejectsUonEye+16nulls; nullsinheritprotectedbadcells,notcontrast.|\n|1246-Uproof|S3(7,33)/(8,32),33andnewD(7,65)/(8,63),27forcez7,64=z7,65=z7,66.|Aa²=idforcescipher64=66foranynaming;Eyeglyphs73!=21. ExactscopedINVERSEoftheconjunction,notDaloneorS3alone/noninvolutivefamilies.|\n|1246-pilot|PairedtrueD/S3tieson2freshintersectionplants,L20,600s,bilingualobjective;sealthenreveal.|Eacharm2/2exact/owner/strict. Dselected237.621/273.011s versusS3229.849/269.738s,same1027depth;belowfrozen20%effect,UNPOWERED_TIES. All48laddercallsunrunbycondition,not0/4failures.|\n|1246-tail|Oneexacttwooutputsupportlookaheadversusbaseline,Dties,freshdevelopmentplantsandmatchednulls,600s;sealsbeforegrades.|'+arms+'. NoheldbackgateorEye fittedrun; UNKNOWNforexclusion. [Report](../EXTRATIES_20261110.md).|\n\nNEXT: Freeze a largest consistent subset of the extra windows with S3 and test exact roots with newly matched controls before another decoder campaign.\n')
 clock('closeout_complete');checkpoint('EXTRATIES1246 final report receipts artifact checks and lane1 pending rows')
 print('FINAL_COMMIT',git('rev-parse','HEAD').decode().strip(),flush=True)
if __name__=='__main__':main()
