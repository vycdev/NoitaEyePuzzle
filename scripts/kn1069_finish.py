"""Close the mandatory naming-wall stop, preserve delivered ledgers, validate."""
from kn1069_common import *
def fold():
    ledger=ROOT/'notes/IDEAS.md';raw=ledger.read_bytes();records=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        body=p.read_bytes();h=hashlib.sha256(body).hexdigest();marker=f'\n\n<!-- FOLD1069 {h} {p.name} -->\n'.encode();raw+=marker;start=len(raw);raw+=body
        assert hashlib.sha256(raw[start:start+len(body)]).hexdigest()==h
        raw+=b'\n<!-- END_FOLD1069 -->\n';records.append(dict(path=str(p.relative_to(ROOT)),sha256=h,bytes=len(body),embedded_start_byte=start,body_preserved_verbatim=True))
    ledger.write_bytes(raw)
    for z in records:
        assert sha(ROOT/z['path'])==z['sha256'];(ROOT/z['path']).unlink()
    write(R/'LEDGER_FOLD1069.json',dict(files=records,all_delivered_pending_removed=True,scope='Only delivered notes/pending handoffs read and removed. No1064/1065resulttree or protected long-job tree accessed for folding. Byte-for-byte original handoff bodies embedded inIDEAS, with originalSHA256; no link rewriting.'))
    return records
def main():
    clock('stage5_before');pilot=read(R/'PILOT1069.json');assert pilot['verdict']=='KR_WALL'
    controls=read(R/'CONTROLS1069.json');anatomy=read(R/'ANATOMY1069.json');recount=read(R/'RECOUNT1069.json');assert controls['status']==recount['status']=='PASS'
    plants=sorted([v for v in pilot['grades'] if v['kind']=='plant'],key=lambda v:v['case']);nulls=[v for v in pilot['grades'] if v['kind']=='null'];success=sum(v['owner_success'] for v in plants);nullkeys=sum(v['emissions'] for v in nulls)
    assert recount['calls']==29 and recount['roles']==dict(reduced_control=10,full_key_control=4,fault_control=3,pilot_plant=4,pilot_null=4,postseal_truth_trace=4)
    write(R/'LADDER1069.json',dict(status='NOT_ADMITTED',reason='Both1063wallplantsdidnotrecoverunderfrozen300secondknownrootpilot.',calls=0,fresh_plants_generated=0,shortest_passing_rung=None,verdict='KR_WALL',gate_credit=0))
    write(R/'GATE1069.json',dict(status='NOT_ADMITTED',protocol_frozen=False,plants_generated=0,calls=0,request_drafted=False,unknown_root_rank_measured=False,unknown_root_price_measured=False,eye_calls=0,reason='Stage2mandatoryKR_WALLstop; Stage3and4conditionalrequirementsnotmet.'))
    write(R/'INPUT_SCOPE1069.json',dict(status='QUALIFIED_SETUP_DEVIATIONS',event='Initial discovery before12:08:08UTC ran rg--files over notes/scripts/results and filtered task-related filenames.',enumeration_argv=['rg','--files','notes','scripts','results'],rule='AGENTS exact allowlist forbids broad recursive results discovery, including filename-only enumeration.',content_exposure='Filename enumeration only; no result content read by this command, no scratch traversal, no Eye packet/private fixture read or hash.',correction='Subsequent data reads use exact task paths or the explicitly prescribed corrected1066metadata-audit pathspecs. Exposed synthetic1063calibration plants are authorized; no fresh/blind/gate credit claimed.',build_temporary_scope='Initial manualclang build inherited /var/folders/hm/mnf_m3g51_d_r70bwck_8pl40000gn/T/ rather than explicitly setting repositoryTMPDIR. Transient compiler artifacts were not audited or searched. Subsequent helper compilations inherit kn1069_common repository-local temporary/cache settings; regeneration command corrected.',verdict_effect='Disclosed procedural scope deviations; no numericalcontrolfailure or target-input inference. KR_WALL remains a failed synthetic decoder pilot.'))
    for p in read(R/'PINS1069.json')['files']:assert sha(p['path'])==p['sha256'],('historical pin changed',p['path'])
    for p in read(R/'PILOT_FREEZE1069.json')['files']:assert sha(p['path'])==p['sha256'],('frozen pilot asset changed',p['path'])
    records=fold();nexttask='Develop exact naming constraints across copied passages before both starting decks are known, then test on the two supplied-root 1063 wall plants.'
    table='\n'.join(f'|{g["case"]}|{g["root_bound"]}|{g["maximum_bound"]}|{g["maximum_partial_correct_names"]}|{g["correct_characters"] if g["emissions"] else "no output"}|{g["seconds"]:.3f}|{g["status"]}|' for g in plants)
    ranks='\n'.join(f'|{a["case"]}|{a["root_bound"]}|{a["guessed_names"]}|{a["ranked_first"]}|{a["nonfirst"]}|{a["maximum_rank"]}|{a["rank_minus_one_sum"]}|' for a in anatomy['rows'])
    wall_anatomy=[]
    for i in [1,2]:
        a=next(v for v in anatomy['rows'] if v['case']==i);g=next(v for v in plants if v['case']==i);w=a['first_wrong']
        wall_anatomy.append(f'Plant {i}: the first non-first true choice occurs at zero-based body {w["body"]}, position {w["position"]}, card {w["label"]}; its true name ranks {w["rank"]} of {w["choices"]}. The true planted path has {a["nonfirst"]} non-first choices in total, while the capped search completed discrepancy budget {g["completed_discrepancy_budget"]} and was exploring budget {g["active_discrepancy_budget"]}. Only {g["maximum_partial_correct_names"]} of the {g["maximum_bound"]} names in its largest recorded partial assignment are correct.')
    wall_anatomy='\n\n'.join(wall_anatomy)
    starts=read(R/'PINS1069.json');reservations=read(R/'RESERVATIONS1069.json');preflight=read(R/'PILOT_PREFLIGHT1069.json')
    readable=f'Readable text appeared only in synthetic supplied-key controls and post-seal truth diagnostics{", plus the successful pilot cases" if success else ""}. **KR_WALL**: {success}/4 pilot recoveries; the two required wall plants do not both pass. No Eye packet was read, hashed or fitted.'
    report=f'''# Known-root A4 naming decoder — step 1069

{readable}

## Scope, clock and reservations

Start **{START.isoformat()}**, lane 1, one numerical worker and one library thread. Every elapsed wall second is conservatively charged as awake time. The stricter overall limit is 200 minutes, including 15 minutes for closeout; research cutoff 185 minutes. CLOCK1069 records stage entries, each call entry and stage checkpoints. No helper is left running.

Unchanged 1066 propagation source and action table, all four 1063 plants and sealed P1 streams, the 1013 LDS source and English character table, and the 1040 English prior are pinned in PINS1069. Search uses only the frozen 1013 order-five table; the 1040 prior is pinned but not mixed into or selected against these plants. Historical source/result bytes stay unchanged. Stage 0 uses the corrected 1066 audit across 1004 and 1006–1069 with explicit used_ids and books fields; protected numeric and textual long-job aliases are excluded before listing. Its {reservations['audit']['observations']}metadata observations and missing-step qualifications are preserved in RESERVATIONS1069. Primary-path coverage is missing for {reservations['audit']['missing_steps']}; protected namespaces are not opened to fill that gap, and the own 1069 reservation necessarily follows the audit. No claim about unseen protected source contents is made. Sixteen candidate English book IDs, disjoint from the accessible audited calibration/training IDs, were pushed as {read(R/'PUBLISHED1069.json')['reservations_commit']} before any new plant. No fresh text plant is generated after the mandatory wall stop; all sixteen reservations remain unused.

**Input-scope deviation:** initial filename-only discovery ran `rg --files notes scripts results` with a task-name filter before exact paths were resolved. This exceeded the AGENTS exact-allowlist rule for results discovery. That command enumerated filenames, not result contents, and did not traverse scratch. Subsequent data reads were allowlisted or part of the explicitly prescribed metadata audit. No Eye packet or private fixture was read or hashed. INPUT_SCOPE1069 preserves this qualification; this is not claimed as an entirely scope-compliant precheck.

**Build temporary-directory qualification:** the initial manual compiler invocation inherited the macOS temporary directory rather than explicitly setting the repository temporary directory. Its transient object-file placement was not audited. Subsequent helper compilation uses the repository-local settings in kn1069_common, all retained outputs are repository-local, and the regeneration command now explicitly sets the compiler temporary/cache directories. No system temporary directory was searched or cleaned.

## Decoder and exact constraints

The supplied root fixes the A4 action table. The new decoder reuses the unchanged 1066 card assignment, reader, advance and language primitives. It propagates chronological body resets, crib letters, shared-opening equalities, singleton card domains, and the equality constraints of all 18 supplied copied passages. The full copy geometry is supplied, rather than using the impure detector ties of 1063 plant 2.

For equal plaintext blocks, let D1,D2 be their known starting origin decks. Common subsequent pulls imply q[v]=D2(D1^-1(q[u])) for every aligned ciphertext label pair(u,v). The decoder captures each starting deck only when its exact decoded prefix reaches that position; it then propagates these bijections and their inverses, including fixed-point constraints for repeated labels. This is an exact implication, not a guessed plaintext relation. Until both starting decks are reached, that block supplies only its plaintext equality constraints.

At the next unknown card in the most advanced body, each available letter assignment receives full exact propagation. Contradictory branches are removed; survivors are ordered by the frozen character log-likelihood of the newly forced continuation across bodies, with letter index breaking ties. Limited-discrepancy search charges one for each non-first surviving choice. It never uses planted names for normal recovery. Each emitted complete bijection must reproduce every ciphertext position with independent body resets, satisfy all cribs/equalities, and pass a separate physical-card re-encryption. Unused names have a deterministic bijective completion. There is no annealing, replica exchange, root slicing or Eye consumer.

## Controls

All 10 reduced-deck cases match complete independent brute-force answer sets over 5,040 namings each: 50,400 tuples. The recount independently rebuilds and saves all ten sets from raw token inputs. Four full-size supplied-key controls re-encrypt 4,108 characters exactly. Wrong root, one-character crib offset and missing body reset each emit zero keys. The three faults supply all true card names, testing physical rejection without relying on naming search. No persistent wrong value or FAILED_CONTROL occurs. Post-seal truth traces also verify every forced name on each true path against the planted name. These controls validate exact acceptance and the tested propagation, not full-size search completeness.

## Frozen naming-wall pilot

All four exposed 1063 development plants use 48 supplied letters ([24,24,0,0,0,0,0,0,0]), the true root, all 18 copy blocks and a 300 native-second cap. Plants 1 and 2 are the prior wall plants; 0 and 3 are prior passing sanity checks. Four nulls have the same shape, body histograms, no doubles, opening forks, full E1/W1 equality mask and exact copy patterns. Their fixed-seed finite within-body transpositions preserve every copy position under the identity common relabelling. No threshold is selected from their outputs.

Preflight correction: the inherited rejection null constructor capped with return -2 at seed 1069220001 before any pilot decoder call. Its initial freeze and partial input/certificate bytes are preserved by PILOT_FREEZE_INITIAL1069 and PILOT_PREFLIGHT1069. Before any search, the null law was replaced by 10,000 constrained transposition proposals per body. This changes no decoder, source plant, search cap or seed. Every final null passes its explicit structural certificate. No null is discarded based on decoder output.

All 8 pilot streams are sealed before answer-derived accuracy and truth-path rank queries. These are previously exposed calibration plants, with procedural separation only; no fresh/blinded owner-gate claim is made.

|Plant|Names forced at root|Most names bound in a state surviving propagation|Correct names in that maximum-bound state|Correct plaintext /1027|Native seconds|Status|
|---|---:|---:|---:|---|---:|---|
{table}

Bound names include search choices and are not automatically correct; the fourth column is separately graded. Capped/incomplete namings are never projected into recovered text. The detailed bound/correct-name/time curves are authenticated in PILOT1069. A positive would require at least 98% characters and a legal complete naming re-encrypting every body; every residual would be certified by that alternative witness and the planted witness. Actual positive emissions are graded individually in PILOT1069.

The four nulls emit **{nullkeys}/4keys**. Their statuses are {', '.join(v['status'] for v in sorted(nulls,key=lambda v:v['case']))}. Silence within a cap does not prove the absence of a legal plaintext. No readable Eye text appears, no new cipher SIGNAL or family exclusion follows, and supplied-root controls/diagnostics earn no owner-gate credit.

## Where language ordering fails

|Plant|Root-forced names|Language branch names|True name ranked first|Non-first choices|Worst rank|Sum(rank−1)|
|---|---:|---:|---:|---:|---:|---:|
{ranks}

{wall_anatomy}

ANATOMY1069 lists the first wrong-first choice with body/position/label, every branch rank and all 83 names classified as root-forced, later exact-forced, language branch or unobserved completion. Exact-forced names have no language rank. The truth traces run only after the sealed pilot; they cannot change or regrade the frozen search. These diagnostics use the answer and are not recoveries.

## Conditional stages and closeout

**KR_WALL** requires Stage 5 closeout: the two wall plants do not both recover. Stage 3 has zero calls and zero fresh plants. No shorter rung passes; the 24-letter and crib-free rungs are untested. At 48 letters the two supplied 24-letter prefixes repeat the same opening; with hard shared-opening equalities, a single 24-letter E1 prefix conveys those same unique letters to W1/E2. This information equivalence is not an observed ladder pass. Stage 4 root ranking/price, owner gate and long-job request are not admitted and not run. GATE1069 records zero plants/calls and no drafted request. No Eye run is permitted by this result.

The independent raw-stream recount covers **{recount['calls']}nativecalls**, **{recount['witnesses']}witnessrecords** and **{recount['physically_reencrypted_characters']}physically re-encrypted characters**, including reduced/full-key/truth-trace controls separately from pilot recoveries. Every native output is accounted for. Native search total is {recount['native_seconds']:.3f}seconds. Pins, compact receipts and hashes authenticate ignored bulk artifacts under generated/kn1069. No source package was installed. Delivered pending handoffs folded: {len(records)}; their original byte bodies and hashes are retained in IDEAS/LEDGER_FOLD1069. No 1064/1065 result path or protected long-job tree is written.

Only owned code/results, the report, shared ledger/README and the requested existing research-map node are updated. Artifact budget, map build and map tests are recorded in VALIDATION1069. No private fixture, historical Eye answer, game/save/login, contact, external research post, other-process intervention, system/power setting or event log is accessed.

NEXT: {nexttask}
'''
    (ROOT/'notes/KNOWN_ROOT_NAMING_20261105.md').write_text(report)
    daily=f'''<!-- BEGIN_DAILY_STEP1069 -->
## Daily summary — November 5, 2026, step 1069

We built an exact card-naming decoder that uses repeated passages and a fixed English character model.
All ten small exhaustive comparisons, four supplied-key examples and three deliberately broken examples passed their controls.
The frozen four-example pilot recovered {success} complete messages, and it did not recover both examples that had stalled before.
All four matched shuffled examples produced {nullkeys} complete outputs, so the required naming-wall pass still was not achieved.
No Eye puzzle text was accessed, and the shorter-opening tests and recovery gate stopped at their declared entry rule.
<!-- END_DAILY_STEP1069 -->

<!-- BEGIN_STEP1069 -->
## Step 1069 — Known-root A4 naming decoder

|Date / tier / ID|Hypothesis and fixed test|Result and scope|
|---|---|---|
|2026-11-05 / Tier 1 / new1578|Exact shared-opening, all18copy and card-relabelling propagation followed by frozen character-ordered LDS can cross the 1063 naming wall at a supplied root; require both wall plants and silent nulls before shorter cribs.|UNCLEAR / KR_WALL: {success}/4 owner-rule pilot recoveries at 300 seconds; wall results in report, null emissions {nullkeys}/4. All 10 complete tiny sets / 4 full keys / 3 faults pass. No fresh ladder, unknown-root price, owner gate, request or Eye packet access. Caps remain UNKNOWN for family exclusion.|

[Report](KNOWN_ROOT_NAMING_20261105.md) · [Controls](../results/known_root_naming_1069_20261105/CONTROLS1069.json) · [Pilot](../results/known_root_naming_1069_20261105/PILOT1069.json) · [Anatomy](../results/known_root_naming_1069_20261105/ANATOMY1069.json) · [Independent recount](../results/known_root_naming_1069_20261105/RECOUNT1069.json).

NEXT: {nexttask}
<!-- END_STEP1069 -->

'''
    ledger=ROOT/'notes/IDEAS.md';ledger.write_bytes(daily.encode()+ledger.read_bytes())
    (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**The supplied-root naming decoder remains blocked: KR_WALL. No Eye packet was accessed.**

Exact copy constraints plus language-ordered search recovered {success}/4 synthetic examples at 300 seconds each, without recovering both prior wall examples. All four matched nulls emitted {nullkeys} keys. Ten complete small answer sets, four supplied-key replays and three fault controls passed. Shorter cribs and the owner gate were not admitted.

[Report](notes/KNOWN_ROOT_NAMING_20261105.md) · [Pilot](results/known_root_naming_1069_20261105/PILOT1069.json) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)

NEXT: {nexttask}
''')
    p=ROOT/'data/research-map.json';data=read(p);node=next(v for v in data['nodes'] if v['id']=='short-rule-free-naming-crib')
    summary=f'Step1069supplied-root exact naming: KR_WALL, {success}/4pilotplants at 300 seconds and nullkeys{nullkeys}/4; exact shared-opening/all18copy-relabelling propagation plus frozen1013language-orderedLDS. Controls10tinysets/4fullkeys/3faultspass; independent{recount["calls"]}callrecount. No shorter rung, unknown-root price, gate, request or Eye access. Capped naming remainsUNKNOWN for exclusion.'
    node['observed']+=' '+summary;node['limits']+=' Step1069uses previously exposed1063calibrationplants and supplied true roots/full copy geometry; neither a fresh gate nor an Eye decoder.';node['next']=nexttask
    for label,path in [('Step1069known-root naming and mandatory wall stop','notes/KNOWN_ROOT_NAMING_20261105.md'),('Step1069sealed pilot and rank anatomy','results/known_root_naming_1069_20261105/ANATOMY1069.json'),('Step1069independent raw-stream recount','results/known_root_naming_1069_20261105/RECOUNT1069.json')]:node['evidence'].append(dict(label=label,path=path))
    data['history'].insert(0,dict(date='2026-11-05',summary=summary));write(p,data)
    # Verify embedded handoff byte slices after the new prefix shifts offsets.
    prefix=len(daily.encode());raw=ledger.read_bytes()
    for z in records:
        z['embedded_start_byte']+=prefix;assert hashlib.sha256(raw[z['embedded_start_byte']:z['embedded_start_byte']+z['bytes']]).hexdigest()==z['sha256']
    foldreceipt=read(R/'LEDGER_FOLD1069.json');foldreceipt['files']=records;write(R/'LEDGER_FOLD1069.json',foldreceipt)
    checks=[]
    for args in [[sys.executable,'scripts/build_research_map.py'],['node','tests/test_research_map.cjs']]:
        s=subprocess.run(args,cwd=ROOT,text=True,capture_output=True);assert s.returncode==0,(args,s.stdout,s.stderr);checks.append(dict(command=args,exit_code=s.returncode,stdout=s.stdout))
    hashes=[pin(ROOT/'scripts'/v) for v in ['kn1069_common.py','kn1069_stage0.py','kn1069_engine.cpp','kn1069_run.py','kn1069_controls.py','kn1069_nulls.py','kn1069_pilot.py','kn1069_recount.py','kn1069_finish.py']]
    write(R/'VALIDATION1069.json',dict(status='PASS',checks=checks,source_pins=hashes,controls='PASS',recount='PASS',verdict='KR_WALL',eye_packet_reads=0,eye_packet_hashes=0,owner_gate_credit=0))
    clock('stage5_validated',verdict='KR_WALL',charged_limit_minutes=200)
    owned=['README.md','notes/IDEAS.md','notes/KNOWN_ROOT_NAMING_20261105.md','data/research-map.json','research-map.html',str(R.relative_to(ROOT))]+[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('kn1069_*')]+[v['path'] for v in records]
    subprocess.run(['git','add','--',*owned],check=True)
    s=subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],text=True,capture_output=True);assert s.returncode==0,s.stderr;checks.append(dict(command=[sys.executable,'scripts/check_artifact_budget.py'],exit_code=0,stdout=s.stdout))
    v=read(R/'VALIDATION1069.json');v['checks']=checks;write(R/'VALIDATION1069.json',v)
    # Deleted handoffs are already staged above; a second explicit git-add of
    # their now-absent index paths would fail. Existing owned paths suffice.
    h=checkpoint('1069 close known-root naming wall with sealed controls and recount',[p for p in owned if (ROOT/p).exists()])
    assert not subprocess.check_output(['git','status','--porcelain'],text=True).strip(),'final tree not clean'
    assert subprocess.check_output(['git','rev-parse','HEAD'],text=True)==subprocess.check_output(['git','rev-parse','origin/main'],text=True)
    print(canon(dict(verdict='KR_WALL',commit=h,clean=True,charged_awake_minutes=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()/60)),flush=True)
if __name__=='__main__':main()
