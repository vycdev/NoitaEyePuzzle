"""Post-seal reproducibility, checkpoint replay and compact closeout."""
from study920 import *
def audit():
    clock('postseal_audit_before')
    pilot=read(D/'PILOT.json');assert len(pilot['rows'])==40
    charged=sum(json.loads(x)['seconds'] for x in (D/'MACHINE.jsonl').read_text().splitlines() if json.loads(x)['stage'].startswith('native_pilot_'))
    charge('pilot_wrapper_overhead',max(0,sum(r['seconds'] for r in pilot['rows'])-charged))
    assert pin(D/'JOINT.md')['sha256']==read(D/'FREEZE.json')['sha256']
    for h in read(D/'PILOT_CODE_PINS.json')['files']:assert pin(h['path'])==h
    for h in read(D/'PINS.json')['inputs']:assert pin(h['path'])==h
    meta=read(D/'PILOT_INPUTS.json')['rows'];replays=[]
    for i,(seed,index) in enumerate(zip([920030301,920030302,920030303,920030304],[0,2,1,3])):
        src=timed('source_replay',lambda:source(seed,index));k=target_key(seed+920000000000)
        broken=timed('null_replay',lambda:source(seed+700000,index,False))
        eq,tree=framing(True)
        for b in range(9):
            keep=1+max(f for u,v,f in tree if b in (u,v));broken['pt'][b][:keep]=src['pt'][b][:keep]
        wc,wk=timed('K_replay',lambda:wrong_cipher(src['pt'],k,seed+900000))
        for kind,pt,ct,key in [('plant',src['pt'],encrypt(k,src['pt']),k),('broken',broken['pt'],encrypt(k,broken['pt']),k),('K_N1',src['pt'],wc,wk)]:
            r=next(r for r in meta if r['id']==f'pilot_{i}_{kind}');p=read(r['input']);truth=read(r['truth'])
            assert pin(r['input'])['sha256']==r['input_hash']
            assert p['cipher']==ct and truth['plaintext']==pt and truth['key']==key
            assert list(map(len,ct))==L
            assert all(ct[u][:f]==ct[v][:f] and ct[u][f]!=ct[v][f] for u,v,f in tree)
            if kind=='plant':assert all(pt[b][t]==pt[c][v] for b,t,c,v in eq)
            if kind=='broken':assert any(pt[b][t]!=pt[c][v] for b,t,c,v in eq)
            replays.append(dict(id=r['id'],input_hash=r['input_hash'],seed_replay=True,characters=1027))
    for r in pilot['rows']:
        for h in r['cube_outputs']:assert pin(h['path'])==h
    # Resume a completed arm through its real entry point. Any attempt to run a
    # native cube, including a finished UNKNOWN-at-cap cube, is a test failure.
    import study920 as S
    old=S.core;calls=[]
    def forbid(*args,**kw):calls.append(kw);raise AssertionError('finished cube repeated')
    S.core=forbid
    before={h['path']:pin(h['path']) for r in pilot['rows'] for h in r['cube_outputs']}
    try:
        for rung in ('J1','R1','J2','J3'):
            original=next(r for r in pilot['rows'] if r['rung']==rung)
            entry=next(x for x in meta if x['id']==original['id'])
            resumed=S.case_arm(entry,rung)
            for f in ('status','nodes','seconds','cubes_closed','cube_fraction_closed'):assert resumed[f]==original[f]
    finally:S.core=old
    assert not calls and all(pin(p)==h for p,h in before.items())
    resume=dict(pilot_checkpoint_replay='PASS',rungs=4,finished_cubes_repeated=0,cube_hashes_unchanged=len(before),longjob_kill_resume='NOT_APPLICABLE_ON_JOINT_WALL',scope='Real pilot entry points loaded finished durable outcomes; no long-job kill/restart claim.')
    atomic(D/'RESUME_TEST.json',resume)
    (D/'resume-test.log').write_text('PASS: replayed one complete arm at each rung via case_arm. Native core replaced by a failure sentinel. Zero finished cubes repeated. All 80 cube hashes unchanged.\nLong-job process kill/restart is not applicable when the frozen decision is JOINT_WALL.\n')
    # Independent readability implementation agrees with the pinned917 formula
    # on exposed supplied-key membership controls, never on unsealed answers.
    sys.path.insert(0,str(ROOT/'results/small_key_longjob_20261102'))
    import readability917 as V
    checks=[]
    for i in range(4):
        pt=read(G/'membership/truth'/f'membership_{i}_plant.json')['plaintext']
        f=V.features_v3(pt,27);rule=read(ROOT/'results/small_key_longjob_20261102/READABILITY_FREEZE.json')['rules']['27']
        expected=V.accepts_v3(f,rule,27);got=readability(pt)
        assert got['accepted']==expected
        for x,y in [(got['features']['score'],f['score']),(got['features']['unigram_plus2_oov'],f['unigram_cost']+2*f['oov_chars']),(got['features']['llr'],f['llr']['1.0'])]:assert abs(x-y)<1e-7
        checks.append(dict(case=i,accepted=expected,matched=True))
    os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
    rebuilt=forecast(pilot['rows']);assert rebuilt==read(D/'FORECAST.json')
    atomic(D/'AUDIT.json',dict(passed=True,inputs_replayed=replays,output_hashes_verified=80,protocol_code_and_historical_pins_unchanged=True,readability_formula_checks=checks,forecast_rebuilt=True,resume=resume))
    clock('postseal_audit_complete')
def report():
    p=read(D/'PILOT.json');f=read(D/'FORECAST.json');c=read(D/'CONTROLS.json')
    # A conditional request/program is deliberately absent on this branch.
    assert f['label']=='JOINT_WALL', 'Build and test the authorized long job for a positive branch before reporting.'
    atomic(D/'REQUEST_RECEIPT.json',dict(written=False,name='joint_pairs',step=920,reason='Frozen JOINT_WALL: neither GATE_FITS nor CLIMB; stage4 skipped; no existing queue file accessed or modified.'))
    summary=[]
    for rung in ('J1','R1','J2','J3'):
        rows=[x for x in p['rows'] if x['rung']==rung];plants=[x for x in rows if x['kind']=='plant'];nulls=[x for x in rows if x['kind']!='plant']
        summary.append(dict(rung=rung,plants_solved=sum(x['status']=='SAT' for x in plants),plant_closed=sum(x['cubes_closed'] for x in plants),plant_cubes=8,nulls_sat=sum(x['status']=='SAT' for x in nulls),nulls_unsat=sum(x['status']=='UNSAT' for x in nulls),nulls_unknown=sum(x['status']=='UNKNOWN' for x in nulls),all_closed=sum(x['cubes_closed'] for x in rows),all_cubes=2*len(rows),nodes=sum(x['nodes'] for x in rows),seconds=sum(x['seconds'] for x in rows)))
    machine=sum(json.loads(x)['seconds'] for x in (D/'MACHINE.jsonl').read_text().splitlines())
    lines=['# Step 920 joint repeated-passage solver','',
    '**Task scope: INCOMPLETE at the requested600-second allowance; frozen50-second pilot: JOINT_WALL at J1/J2/J3, depth-one cubes.** No readable unknown plaintext and no complete plant witness. This is a bounded solver wall, not an exclusion of I_ARC or an inference about Eye plaintext. No Eye input was read, hashed or fitted.','',
    'The engine is pinned P874 with hard shared-plaintext classes, injective initial-label decisions and an exhaustive positive-gap outer bank iterator for J3. R0 replay reproduced the867 input hash and all structural counters; the332 LF4 identify replay again returned exactly one class. The 18 original passage pairs merge into910’s12 windows with exactly the same363 positions/111 classes. Together with openings they leave666 source classes versus918 with openings alone:252 additional positional equalities.','',
    'JOINT.md was SHA256-frozen before fresh plants. Two30-second J1 engineering throwaways selected P before the main pilot. Free letters are32-sweep conditional four-gram Gibbs draws under the frozen equality plan, with no24 source acceptance; these are not contiguous natural prose. The four pilot books are1400/1342 English and11940/13691 Finnish, the latter explicitly transliterated to A27. The A27 readability rule remains the frozen English917 rule and is not recalibrated for Finnish.','',
    'There is an explicit budget incompatibility in the task:40 arms at600 seconds require400 machine minutes, while the pilot cap is35. Before any fresh draw, the protocol therefore fixed50 seconds per arm (two25-second cubes), treating600 seconds as a ceiling. Results below establish only these frozen smaller-cap outcomes, not600-second case failures.','',
    '| Rung | Plants solved | Plant cubes closed | All cubes closed | Null SAT / UNSAT / UNKNOWN | Nodes | Solver/wrapper seconds |','|---|---:|---:|---:|---:|---:|---:|']
    for r in summary:lines.append(f"| {r['rung']} | {r['plants_solved']}/4 | {r['plant_closed']}/8 | {r['all_closed']}/{r['all_cubes']} | {r['nulls_sat']} / {r['nulls_unsat']} / {r['nulls_unknown']} | {r['nodes']} | {r['seconds']:.3f} |")
    lines+=['','J1 versus R1: passage equalities did not move the measured wall: both solve0/4 plants and close0/8 plant cubes. Every UNKNOWN remains censored; no cap is called UNSAT. Fractions are root decision-space mass, not fractions of all legal keys. Per-case nodes, prefix depth, elapsed time and cube hashes are retained in PILOT.json.','',
    '| Rung | Closed cubes per serial hour | Forecast hours at2 workers,4 plants+4 nulls |','|---|---:|---:|']
    for rung in ('J1','R1','J2','J3'):
        r=f['rungs'][rung];h=r['forecast_2worker_hours_4plants4nulls'];lines.append(f"| {rung} | {r['cubes_closed_per_serial_hour']:.4f} | {'No finite forecast (zero closures)' if h is None else f'{h:.4f}, censored diagnostic'} |")
    lines+=['','J3 has zero observed cube closures, so the pilot supplies no finite forecast showing that the gate fits44 hours. Cheap null refutations in another rung cannot establish plant completion time. The frozen CLIMB thresholds also fail. No long-job code or REQUEST.json was written; the existing queue and accepted request were untouched. Long-job process kill/restart testing is skipped on this branch. The real pilot checkpoint replay passes on all four rung entry points with zero finished cubes repeated and all80 cube hashes unchanged.','',
    f"Controls:14 exact catalogue comparisons agree over{sum(r['literal_visited'] for r in c['tiny']):,} literal legal-key visits (N6-N8/A2-A3 scaled one-swap laws). Twelve full-size supplied-key membership checks pass under the three rung models. All three faults—dropped class, shifted passage, broken propagation—reach FAILED_CONTROL via the native input/final validator path. Membership and tiny controls earn no recovery-gate credit.",
    '',
    'BUILD_REPAIRS.json preserves the rejected compiler insertion, first throwaway timeout, an enumeration-only wrapper error (first SAT bank was counted as the whole catalogue), and the task-local TMPDIR restoration. The catalogue error was corrected without altering first-witness search or any scientific parameter, and every final comparison was repeated on fresh seeds. No wrong value persists. A post-seal audit regenerates all12 pilot packets, checks all80 output hashes and frozen pins, and independently matches917 readability features on four supplied-key controls.','',
    f"UTC start:2026-11-02T16:28:00+00:00. CLOCK.jsonl records stage boundaries; measured awake time uses UTC on this nonsleeping Mac. Conservative numerical charge through report:{machine:.3f}s ({machine/60:.3f} machine minutes), below60. One serial numerical child runs at a time, with numerical library thread limits1; no helper pool, other-process intervention, network download or system changes.",
    '',
    'Ignored bulk remains under this task’s generated/. Only task-owned sources and compact receipts are committed. Protected ledgers, maps, AGENTS.md, README.md and other pending files remain untouched. Step916’s exact pending receipt was not yet present when checked; this did not block the synthetic study.','',
    'NEXT: Reconcile this wall with step916’s known-plaintext ladder to select a different synthetic solver direction.','']
    lines[-2:-2]=['The four supplied-key membership texts also fail the frozen A27 readability predicate (0/4 accepted). These constrained Gibbs sources support mechanical solver measurements; they have not established a readable-plaintext gate population.','']
    prose='\n'.join(lines)
    for old,new in [('requested600','requested 600'),('frozen50','frozen 50'),('the867','the 867'),('the332','the 332'),('into910’s12','into 910’s 12'),('same363','same 363'),('with openings they leave666','with openings they leave 666'),('versus918','versus 918'),('alone:252','alone: 252'),('Two30','Two 30'),('are32','are 32'),('books are1400/1342','books are 1400/1342'),('and11940/13691','and 11940/13691'),('task:40','task: 40'),('at600','at 600'),('require400','require 400'),('is35','is 35'),('fixed50','fixed 50'),('two25','two 25'),('treating600','treating 600'),('not600','not 600'),('both solve0','both solve 0'),('close0','close 0'),('at2','at 2'),('workers,4','workers, 4'),('fits44','fits 44'),('all80','all 80'),('Controls:14','Controls: 14'),('over1,039,752','over 1,039,752'),('all12','all 12'),('matches917','matches 917'),('start:2026','start: 2026'),('report:2171','report: 2171'),('below60','below 60'),('limits1','limits 1'),('Step916','Step 916'),('step916','step 916')]:prose=prose.replace(old,new)
    prose=prose.replace('Reconcile this wall with step 916’s known-plaintext ladder to select a different synthetic solver direction.','Test whether readable A27 plants can satisfy the frozen joint-passage equality framing.')
    (ROOT/'notes/JOINT_PAIRS_20261102.md').write_text(prose)
    pending=ROOT/'notes/pending/step920_IDEAS_ROWS.md'
    pending.write_text('Step 920 tested a joint I_ARC repeated-passage solver on four synthetic plants and eight matched nulls, with the 600-second design INCOMPLETE because its 40 arms require 400 machine minutes against the hard 35-minute pilot budget. The predeclared balanced 50-second P pilot gave JOINT_WALL: no plant solved at J1/J2/J3, no J1 improvement against R1, and no supported J3 forecast or readable unknown-key plaintext.\n\n| Tier | Idea / scope | Result | Evidence |\n|---|---|---|---|\n| 1 | Joint repeated-passage I_ARC equality solver; P874, partial labels, exhaustive bank cubes; four plants + eight nulls, A27 | INCOMPLETE at requested 600s; frozen 50s pilot JOINT_WALL at depth 1. J1/J2/J3 each 0/4 plants, 0/8 plant cubes; R1 also 0/4. No gate credit or Eye fit. | notes/JOINT_PAIRS_20261102.md; results/joint_pairs_20261102/PILOT.json, CONTROLS.json, FORECAST.json |\n\nNEXT: Reconcile this wall with step 916’s known-plaintext ladder to select a different synthetic solver direction.\n')
    pending.write_text(pending.read_text().replace('Reconcile this wall with step 916’s known-plaintext ladder to select a different synthetic solver direction.','Test whether readable A27 plants can satisfy the frozen joint-passage equality framing.'))
    completion=dict(label='INCOMPLETE',pilot_label=f['label'],requested_case_seconds=600,measured_case_seconds=50,requested_worst_case_machine_minutes=400,pilot_machine_limit_minutes=35,blocker='Hard pilot machine-time budget conflicts with the requested40x600-second allocation; no full-budget engine exclusion is claimed.',all_balanced_arms_completed=True)
    atomic(D/'COMPLETION.json',completion)
    atomic(D/'SUMMARY.json',dict(label='INCOMPLETE',pilot_label=f['label'],rungs=summary,numerical_seconds=machine,readable=sum(r['readable'] for r in p['rows']),request_written=False))
    clock('report_complete')
def manifest():
    # J3 can reject hundreds of banks per cube. Keep the per-file manifest
    # ignored too; commit its ordered digest and compact directory totals.
    listing=G/'MANIFEST.jsonl';groups=collections.defaultdict(lambda:dict(files=0,bytes=0));h=hashlib.sha256();count=0;total=0
    with listing.open('w') as out:
        for path in sorted(G.rglob('*')):
            if not path.is_file() or path==listing:continue
            p=pin(path);p['path']=str(path.relative_to(G));line=json.dumps(p,sort_keys=True,separators=(',',':'))+'\n';out.write(line);h.update(line.encode());count+=1;total+=p['bytes']
            group=groups[p['path'].split('/')[0]];group['files']+=1;group['bytes']+=p['bytes']
    atomic(D/'GENERATED_MANIFEST.json',dict(files=count,bytes=total,ordered_manifest_sha256=h.hexdigest(),ignored_manifest=str(listing.relative_to(ROOT)),directories=dict(groups),bulk_ignored=True))
def apply_validity():
    validity=read(D/'VALIDITY.json')
    if validity['label']!='FAILED_CONTROL':return
    path=ROOT/'notes/JOINT_PAIRS_20261102.md';text=path.read_text();first=text.split('\n\n')[1]
    replacement='**FAILED_CONTROL: the synthetic source does not reproduce the required full ciphertext passage geometry.** The four plants preserve only **8/18, 9/18, 7/18 and 8/18** map isomorphs. Their plaintext equality classes pass, but the builder omitted the preceding three context letters required for guaranteed matching reader/action histories. This was missed before the pilot and detected by a late independent check after reading step 916’s source amendment. No source repair or fresh scientific run was attempted after seeing comparisons.\n\nAll tables below are **uncredited engineering measurements**. The frozen 50-second diagnostic computes JOINT_WALL, but that is not an accepted scientific wall or family exclusion. The requested 600-second matrix is also incomplete under its hard machine budget. No readable plaintext was recovered, and no Eye input was read, hashed or fitted.'
    text=text.replace(first,replacement)
    text=text.replace('J1 versus R1: passage equalities did not move the measured wall: both solve 0/4 plants and close 0/8 plant cubes.', 'Uncredited J1 versus R1: both solve 0/4 plants and close 0/8 plant cubes; the invalid source population prevents a conclusion about moving the Eye-framed wall.')
    text=text.replace('Long-job process kill/restart testing is skipped on this branch.', 'Long-job construction and process kill/restart testing are skipped after FAILED_CONTROL.')
    text=text.replace('The frozen CLIMB thresholds also fail.', 'The diagnostic CLIMB thresholds also fail, but source validity takes precedence over the computed diagnostic label.')
    text=text.replace('No wrong value persists.', 'The repaired enumeration counts agree; the separate full-source geometry check fails.')
    text=text.replace('Step 916’s exact pending receipt was not yet present when checked; this did not block the synthetic study.', 'The exact step 916 pending path was absent at the initial check. Its results/crib_rung_20261102/ directory was found during closeout and read only then; CONTEXT916.json pins those late context reads. Step 916 reports KP_WALL and documents the preceding-three-letter source repair. That late comparison exposed this run’s missed source check.')
    text=text.replace('NEXT: Test whether readable A27 plants can satisfy the frozen joint-passage equality framing.', 'NEXT: Validate readable A27 joint-passage plants with the preceding three context letters and all 18 ciphertext map relations before repeating the ladder.')
    ending='NEXT: Validate readable A27 joint-passage plants with the preceding three context letters and all 18 ciphertext map relations before repeating the ladder.'
    text=text.replace(ending,'CONTROLS.json now blocks further pilot launches with passed=false and final_label=FAILED_CONTROL. Its original primitive-pass receipt is preserved by hash under ignored generated/; the tiny counts, membership results, faults, output seals and raw diagnostic forecast remain intact. VALIDITY.json and CIPHERTEXT_FRAMING_AUDIT.json are the final source-validity receipts.\n\n'+ending)
    path.write_text(text)
    pending=ROOT/'notes/pending/step920_IDEAS_ROWS.md'
    pending.write_text('Step 920 built and exercised a checkpointed joint I_ARC solver, but its source-framing control failed: the four plants reproduce only 8, 9, 7 and 8 of 18 full ciphertext map relations because preceding three-letter contexts were omitted. The 40 capped engineering arms produced no witness or readable text, but earn no solver-wall, forecast, recovery-gate or Eye-run credit; no long job was requested.\n\n| Tier | Idea / scope | Result | Evidence |\n|---|---|---|---|\n| 1 | Joint repeated-passage I_ARC equality solver; P874 with partial labels and bank cubes | FAILED_CONTROL after late full ciphertext geometry audit; source had literal passage equalities but incomplete FIFO/read context. Uncredited 50s arms: J1/J2/J3 and R1 each 0/4 plants; all plant cubes 0/8. Requested 600s matrix also exceeds the 35-machine-minute pilot cap. | notes/JOINT_PAIRS_20261102.md; results/joint_pairs_20261102/VALIDITY.json, CONTROLS.json, CIPHERTEXT_FRAMING_AUDIT.json |\n\nNEXT: Validate readable A27 joint-passage plants with the preceding three context letters and all 18 ciphertext map relations before repeating the ladder.\n')
    for name in ('SUMMARY.json','COMPLETION.json'):
        x=read(D/name);x.update(label='FAILED_CONTROL',scientific_power_credit=False,pilot_label_uncredited='JOINT_WALL',full_ciphertext_map_counts=[8,9,7,8],requested_600s_scope='INCOMPLETE',no_postcomparison_source_repair=True);atomic(D/name,x)
    x=read(D/'REQUEST_RECEIPT.json');x['reason']='FAILED_CONTROL: full ciphertext source framing fails; capped engineering measurements earn no request credit. Queue untouched.';atomic(D/'REQUEST_RECEIPT.json',x)
    x=read(D/'RESUME_TEST.json');x['longjob_kill_resume']='SKIPPED_FAILED_CONTROL';x['scope']='Mechanical pilot checkpoint replay only; no scientific validity or long-job kill/restart claim.';atomic(D/'RESUME_TEST.json',x)
    (D/'resume-test.log').write_text('PASS: real pilot case_arm entry points replay finished durable cubes with a failure sentinel; zero native calls and zero repeated finished cubes; all80 cube hashes unchanged.\nLong-job kill/restart: SKIPPED_FAILED_CONTROL. Source geometry failure invalidates scientific pilot power.\n')
    clock('failed_control_closeout')
if __name__=='__main__':
    if sys.argv[1]=='audit':timed('postseal_audit',audit)
    elif sys.argv[1]=='report':report();apply_validity();manifest()
