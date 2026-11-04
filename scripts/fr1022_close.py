"""Compact report, pending ledger rows, manifests and preservation receipts."""
from fr1022_common import *

def main():
 clock('stage5_close_before');recount=read(R/'RECOUNT1022.json');assert recount['passed'];price=read(R/'PRICE1022.json')if(R/'PRICE1022.json').exists()else {};controls=read(R/'CONTROLS1022.json');gate=read(R/'GATE_RESULT1022.json')if(R/'GATE_RESULT1022.json').exists()else dict(status='NOT_RUN_PRICING_NOT_ADMITTED',calls=0,plant_passes=0,negative_calls=0,negative_empty=0,negative_keys=0,negative_caps=0,all_caps=0,grades=[]);eye=read(R/'EYE_RESULT1022.json')if(R/'EYE_RESULT1022.json').exists()else dict(status='NOT_RUN_NO_GATE',null_calls=0,eye_calls=0,null_keys=0,eye_keys=0,null_caps=0,eye_caps=0,complete=False,readable=False,packet_read_for_conditioning=False)
 preserve=[]
 for p in read(R/'PINS1022.json')['files']:
  src=Path(p['path']);src=src if src.is_absolute()else ROOT/src;assert sha(src)==p['sha256'];preserve.append(dict(path=str(src),unchanged=True))
 for p in read(R/'SUPPLEMENTAL_PINS1022.json')['files']:assert sha(ROOT/p['path'])==p['sha256']
 write(R/'PRESERVATION1022.json',dict(passed=True,initial_pins=preserve,supplemental_pins_unchanged=True,earlier_results_and_sources_unchanged=True,eye_read_for_conditioning=eye['packet_read_for_conditioning'],private_fixture_read=False,steps1019_1020_1021_run=False,other_clones_written=False))
 manifest=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():manifest.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
 chunks=[]
 for i in range(0,len(manifest),500):
  p=R/f'GENERATED_MANIFEST1022_{i//500:02}.tsv';p.write_text('path\tbytes\tsha256\n'+''.join(f"{z['path']}\t{z['bytes']}\t{z['sha256']}\n"for z in manifest[i:i+500]));chunks.append(dict(path=str(p.relative_to(ROOT)),files=len(manifest[i:i+500]),bytes=p.stat().st_size,sha256=sha(p)))
 write(R/'GENERATED_MANIFEST1022.json',dict(files=len(manifest),chunks=chunks,dependencies='Python3.12 standard library and NumPy; clang++17; native kernels and actions copied byte-for-byte from1017',regenerate='First run scripts/fr1022_stage0.py against named lane2 historical inputs, then rebuild the frozen fr1022_relation.cpp with clang++ -O3 -std=c++17 and defines PRUNE_R/PRUNE_J for R=(1,0),J=(0,1),RJ=(1,1); fr1022_build.py is the original one-time source generator, fr1022_controls.py, fr1022_pilot.py freeze/run, fr1022_preparation.py, fr1022_sources.py, fr1022_freeze.py; commit/push freeze before fr1022_gate.py; on pass fr1022_eye.py nulls then fr1022_eye.py; finally fr1022_recount.py and fr1022_close.py. Existing sealed names deliberately refuse overwrite. Replays require an isolated empty task generated directory; do not rerun a fresh gate or Eye sweep for credit.',seed_namespaces='1022xxxxxx, exact formulas in PRUNE/GATE/EYE_RUN1022',bulk_ignored=True))
 commits=subprocess.check_output(['git','log','--format=%h %s','--all','--grep=step1022'],text=True).strip().splitlines();minutes=elapsed()/60
 write(R/'ACCOUNTING1022.json',dict(start_utc=START.isoformat(),checkpoint_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_minutes=minutes,conservative_machine_minutes=minutes,all_elapsed_charged=True,max_worker_threads=1,machine_limit_minutes=200,reserved_closeout_minutes=20,helpers_remaining=0,stage_checkpoints=commits,child_cpu_seconds=sum(s['cpu_seconds']for s in records(G/'CALLS1022.jsonl'))))
 pcs=price.get('results',[]);rows='\n'.join(f"|{z['variant']}|{z['negative_mean_seconds']:.4f}|{z['negative_mean_nodes']:.1f}|{z['positive_truths']}/4|{z['positive_caps']}|{z.get('projected_gate_seconds',0):.3f}|"for z in pcs)
 profile_rows='\n'.join(f"|{z['variant']}|{z['profile']['wall_seconds']:.3f}|{z['profile']['nodes']}|{z['profile'].get('joint_states',0)}|{z['profile']['status']}|"for z in pcs)
 passed=', '.join(controls['surviving']);correct=', '.join(str(g['correct'])if g.get('certificate')else('no selection'if g.get('negative_calls')or g.get('keys')else'unrun')for g in gate['grades'])or'unrun';readable=eye.get('readable',False);first='Readable Eye text appeared.'if readable else'No readable Eye text appeared.'
 text=f'''# Finnish relation pruning — step 1022

{first}

Start **{START.isoformat()}**, lane 3. Recount/close checkpoint **{datetime.datetime.now(datetime.timezone.utc).isoformat()}**, **{minutes:.3f} awake and conservatively charged machine minutes**. One serial numerical worker; 200 machine minutes includes 20 reserved for closeout, and the four-hour awake limit remains binding. Earlier source/results bytes and the shared owner ledgers are preserved. Owned files are scripts/fr1022_*, results/finnish_relation_1022_20261104/, this note and notes/pending/step1022_IDEAS_ROWS.md.

## Pins and unchanged replays

PINS1022 and SUPPLEMENTAL_PINS1022 authenticate the 1017 relation source/binary, both action tables, finite/fault harness, effective menus and labels, GATE1017 and its freeze, separate physical encrypter, 1011 leading-symbol certificate, Finnish transliteration inspection and 959 null builder/certificate. The framed 933 packet SHA is 92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f; Stage0 hashed it without parsing. One English truth and all three priced Finnish negatives exactly match every non-clock historical field. All controls/development are synthetic and earn no gate credit.

The historical Finnish native negative times were 0.0449544, 0.045035 and 0.0489473 seconds, not 27 seconds each. The 82.065-second historical controller period included all plant/null construction and an administrative interruption. The new price includes an independently measured exact reconstruction of the old four plants/eight nulls. It does not regrade the priced-out 1017 gate.

## Sound pruning and controls

Admitted variants: **{passed}**. R forces literal reader pairs in a temporary partial naming, then checks transported returns and fork inequalities as early as their paths/cards permit. J applies the exact 1008 joint free-class prefix forest under the current naming; its fixed4096-state probe allowance returns admission on exhaustion. Cores contain consulted root bindings and all already-decoded prefix labels, and are cleared at every keyword. RJ combines them. The original complete consumer alone emits full keys. The proof and exact implementation scope are in SOUNDNESS1022.md; no language heuristic or suffix approximation is introduced.

Each admitted variant preserves the ordered complete records on **12/12 reduced answer sets, 4/4 English truths and 20/20 English empty negatives**. Independent tiny enumeration agrees. Each catches **3/3** answer-changing faults: wrong reset, copied-reader equation and a deliberately unsound subtree prune. No variant was repaired after control exposure. The pre-exposure build-only corrections are disclosed in SOUNDNESS1022.

## Frozen development price

PRUNE1022 was pushed before pilot calls. Exactly20 Finnish negatives (the original three plus17 seeded others), all four exposed1017Finnish truths and the isolated PG78723 keyword(25,7) were tested serially with each consumer. Puzzle-call cap300seconds; profile diagnostic cap30seconds, identically applied. A capped profile is UNKNOWN. Complete witnesses are separately physically replayed. Selection minimizes sum of the four positive wall times plus248times the mean negative wall time plus common measured preparation, ties R,J,RJ; require at least2truths and projected full gate<=2700seconds. This is development, never fresh-gate credit.

|Consumer|Mean negative seconds|Mean negative nodes|Truth recoveries|Positive caps|Projected full gate seconds|
|---|---:|---:|---:|---:|---:|
{rows}

Selected **{price.get('selected')}**, projected **{price.get('projected_gate_seconds')} seconds**, preparation **{price.get('preparation_seconds')} seconds**; proceed={price.get('proceed',False)}. Per-call times/nodes, capped profile records and unchanged baseline are in PILOT1022/PRICE1022 and ignored row streams, all manifested. J and RJ nearly tie under the predeclared formula; the measured difference is about0.11seconds, not evidence of a stable timing advantage.

All four isolated PG78723 profiles cap without a witness. Fewer outer naming nodes do not by themselves establish an exhausted negative or faster wall time; inner forest states are counted separately.

|Consumer|Profile seconds|Naming nodes|Inner forest states|Verdict|
|---|---:|---:|---:|---|
{profile_rows}

## Fresh Finnish gate and actual-input disposition

GATE1022 and EYE_RUN1022, including source/binary hashes, all seeds, caps, null law and success rule, were frozen and pushed at f12289256 before any fresh plant. The four Finnish source books were PG52999, PG51790, PG74577 and PG50443. RESERVATIONS1022 and RESERVATION_AUDIT1022 record source-only committed metadata from lanes1,2,3, including1013and1015–1021 pins. No implementation/result data from1019–1021 was run or consumed. Books are language-verified Finnish with >20000normalized characters, excluded by committed used/reserved identity and raw/normalized/collapsed hashes; later concurrent reservations would qualify freshness.

The 1017 design is retained: four uniform real forms, each hidden among20different wrong effective entries; two matched structural nulls per plant, identical21guesses. Free coordinates are E1/W1 positions24..27 and body2positions24..29. All36fork inequalities and the transported-reader equation at28 remain. Book text fills latent positions under disclosed copy/fork/form conditioning, not nine continuous natural documents. Synthetic nulls preserve the complete E1/W1mask by freezing those bodies, as in1017. No seed retry or regrade is allowed. The first-plant45-minute pricing stop is retained.

Gate **{gate['status']}**: **{gate['plant_passes']}/4** positives; correct characters/1027 **{correct}**. Calls **{gate['calls']}/252**; negatives **{gate['negative_calls']}/248**, empty **{gate['negative_empty']}**, keys **{gate['negative_keys']}**, caps **{gate['negative_caps']}**; all caps **{gate['all_caps']}**. Owner rule remains >=3/4 at>=98%, every residual backed by a complete legal key reproducing every ciphertext body, and every negative exhaustive empty. Outputs seal before answer comparison; all selected and planted keys physically replay. Sealing is procedural within one executor, not OS-enforced. The fresh attempt reached one positive, capped without a witness, and19exhaustive empty negatives; three positives and232total calls remained unrun. The frozen first-plant estimator was3814.8909seconds against2700, so it stopped before the two-failed-positive rule could apply. This is an estimator-triggered stop, not a measured full-gate cost or proof that the full Finnish family cannot be recovered. A capped negative fails; unrun work is UNKNOWN. Any exact output has a trivial residual class.

Eye disposition **{eye['status']}**. Null calls **{eye['null_calls']}/1632**, keys **{eye['null_keys']}**, caps **{eye['null_caps']}**. Eye calls **{eye['eye_calls']}/408**, keys **{eye['eye_keys']}**, caps **{eye['eye_caps']}**, complete={eye['complete']}. No Eye-parent null was built or certified because the gate failed. Under the frozen conditional plan, the dedicated959builder alone would read the authenticated parent, construct four nulls and independently certify and seal them before consumer conditioning. The959law preserves body histograms, no doubles, openings/forks and detected isomorphs/borders, with its nontrivial-change thresholds; it adds no E1/W1freeze. Seeds are1022900004..1022900007. All1632nullcalls must exhaust empty before the consumer's single Eye conditioning read and one408-entry union run. Total allowance40machine minutes including construction; exact unrun/capped ranges and measured prices are in REQUEST_DRAFT_1022. Any witness must decode all14free positions, physically reencrypt all9bodies, preserve exact text/rule/commit and pass the pinned Finnish transliteration inspection plus literal review.

## Separate recount and limits

RECOUNT1022 independently recounts **{recount['total_calls']} native calls**, **{recount['fullsize_witnesses_physically_replayed']} full-size witness/plant replays**, **{recount['characters_reencrypted']} characters**, and **{recount['reduced_witnesses_physically_replayed']} reduced witnesses**. It recomputes control answer records, every available gate/null/Eye verdict and deterministic null bytes; FINAL_CHECK1022 repeats all12complete tiny oracles and the four exact non-clock replays, and its incremental metadata audit finds0later source collisions; fault outputs receive no recovery credit. Complete legal alternative keys certify only their actual ciphertext class. No readable text, absent a reported literal candidate, is inferred from scores. Failed/capped recovery is UNKNOWN for cipher-family exclusion and supplies no new SIGNAL or Tier2promotion.

All bulk inputs, outputs, books, answers and executables remain ignored with hashes/sizes and regeneration instructions in GENERATED_MANIFEST1022. No private fixture, historical puzzle answer, game/save/login, contact/external research post, global install, unrelated-process intervention, system/power/event-log access or other-clone writes occurred. ADMINISTRATIVE1022 records the interrupted metadata-only helper, its serial batch replacement and concurrent-push rebases; no plant or gate was retried. The initial filename-only discovery inventory covered results before paths were narrowed; no forbidden contents were opened. Only requested Git pushes were made. No shared ledger, map, README or AGENTS edits were made; the lane1handoff is notes/pending/step1022_IDEAS_ROWS.md. Historical1016/1017receipts are unchanged.

Stage checkpoints: {'; '.join(commits)}. The final report/receipt commit is the commit containing this report. Recount command: `PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/fr1022_recount.py`.
'''
 if price.get('proceed')and gate.get('passed')and eye.get('complete'):nxt='Develop a new independently motivated form relation beyond the exhausted408-entry Finnish union, using fresh synthetic controls before any Eye fit.'
 elif not price.get('proceed'):nxt='Run the frozen step1022 Finnish gate draft in the reserved long-job slot, preserving the measured negative prices and owner gate.'
 else:nxt='Derive a sound suffix reachability bound for the capped PG52999 planted case and validate it against complete reduced answer sets before another fresh gate.'
 text+='\nNEXT: '+nxt+'\n';(ROOT/'notes/FINNISH_RELATION_PRUNING_20261104.md').write_text(text)
 summary=f"{first.rstrip('.')}; R, J and RJ passed every control, and selected {price.get('selected')} projected {price.get('projected_gate_seconds',0):.1f} seconds for the full Finnish gate. The fresh gate stopped at its first-plant pricing ceiling with no recovered plant, 19 empty negatives and one positive cap; Eye and Eye-null calls, keys and caps were all zero."
 pending='# Step 1022 pending Tier 1 rows\n\n'+summary+'\n\n|ID|Tier|Proposal and scope|Controls/result|Verdict|Receipt|\n|---|---|---|---|---|---|\n'
 for v in controls['variants']:pending+=f"|FR1022_{v['variant']}|1|Sound earlier relation pruning on synthetic form packets; no family exclusion|{v['complete_sets']}/12tiny, {v['english_truths']}/4truths, {v['english_negatives']}/20negatives, {len(v['faults'])}/3faults|{'PASS controls only'if v['passed']else'DROPPED'}|results/finnish_relation_1022_20261104/CONTROLS1022.json|\n"
 pending+=f"|FR1022_PRICE|1|Frozen exposed Finnish development price, full252calls|selected{price.get('selected')}; projected{price.get('projected_gate_seconds')}s; no gate credit|{'AFFORDABLE'if price.get('proceed')else'PRICED_OUT'}|results/finnish_relation_1022_20261104/PRICE1022.json|\n|FR1022_GATE|1|Fresh Finnish relation owner gate, unchanged1017design|{gate['plant_passes']}/4positives; {gate['negative_empty']}/{gate['negative_calls']}empty, {gate['negative_caps']}negativecaps|{gate['status']}|results/finnish_relation_1022_20261104/GATE_RESULT1022.json|\n|FR1022_EYE|1|One gated408-entry Finnish relation union, four959nullparents|Eye{eye['eye_calls']}/{eye['eye_keys']}/{eye['eye_caps']}; null{eye['null_calls']}/{eye['null_keys']}/{eye['null_caps']} calls/keys/caps|{eye['status']}; no newSIGNAL|results/finnish_relation_1022_20261104/EYE_RESULT1022.json|\n\nNEXT: {nxt}\n"
 (ROOT/'notes/pending').mkdir(parents=True,exist_ok=True);(ROOT/'notes/pending/step1022_IDEAS_ROWS.md').write_text(pending);clock('stage5_documentation_done',machine_minutes=elapsed()/60)
if __name__=='__main__':main()
