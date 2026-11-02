"""Independent audit, conditional-stop report, compact manifests and side-lane rows."""
from arc_tied_935_common import *
from arc_tied_935_gate import gate935
import subprocess

def finish():
    a=read(D/'ANCHOR.json');assert a['label']=='ACTIONS_NOT_ENOUGH','continue authorized template stages before closing'
    assert (D/'RESIDUAL.json').exists()
    clock('independent_before');gate935('before_check')
    tic=time.monotonic();p=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/arc_tied_935_check.py')],capture_output=True,text=True)
    wall=time.monotonic()-tic
    if p.returncode:
        write(D/'CHECK_FAILURE.json',dict(returncode=p.returncode,stdout=p.stdout[-6000:],stderr=p.stderr[-6000:]))
        raise RuntimeError('Independent checker failed; inspect discrepancy before closing: '+p.stderr[-3000:])
    c=read(D/'CHECK.json');charge('independent_launcher_overhead',max(0,wall-c['seconds']))
    clock('independent_complete',passed=c['passed']);gate935('after_check')
    from arc_tied_935_readability import readability
    r0=timed('R0_readability_report_only',lambda:readability(read(G/'R0_replay.json')['plaintext']))
    write(D/'R0_READABILITY.json',dict(diagnostic_only=True,supplied_key=True,**r0))
    write(D/'PILOT.json',dict(status='NOT_RUN',reason='Mandatory anchor stop: neither fresh plant solved with all action maps supplied.',templates_frozen=0,templates_generated=0,template_calls=0,owner_gate_run=False,Eye_read_hash_fit=False))
    charge('closeout_and_git_reserve',120.)
    clock('close_before');g=gate935('close')
    residual=read(D/'RESIDUAL.json');minutes=used()/60
    prep=sum(json.loads(line)['seconds'] for line in (D/'MACHINE.jsonl').read_text().splitlines() if json.loads(line)['stage']=='download_normalize_public_books' or json.loads(line)['stage'].startswith('build_anchor_'))
    anchor_seconds=a['seconds']+prep
    lines=[]
    for row in a['rows']+residual['rows']:
        lines.append(f"|{row['id']}|{row['status']}|{row['seconds']:.3f}|{row['nodes']}|{row.get('bank_tests')}|{row['grade'].get('correct','—')}|")
    sats=[x for x in c['SAT_witnesses'] if x['readable']]
    readout='Readable text appeared only in synthetic supplied-information controls.' if sats or r0['accepted'] else 'No readable complete text appeared in the unknown-key searches; the supplied-key R0 replay reproduced its synthetic text exactly.'
    banklines='\n'.join(f"- {x['id']}: {x['compatible_ordered_banks']} ordered banks ({x['remaining_bank_bits']:.6f} bits) after full action support." for x in c['packets'])
    resresult='Both reader-supplied diagnostics remain UNKNOWN. With actions, reader sites and cyclic origin supplied, the remaining search variables are initial face labels and the plaintext they determine. Thus initial-label/plaintext search is also a measured wall; the anchor is not merely losing time enumerating banks.' if all(x['status']=='UNKNOWN' for x in residual['rows']) else 'Reader-supplied diagnostic outcomes are listed below; only complete independently validated witnesses count as solved. These are exposed supplied-information diagnostics and earn no recovery-gate credit.'
    progress=g['progress']
    report=f'''# I_ARC tied-action prerequisite — step935, lane3

**ACTIONS_NOT_ENOUGH.** {readout} No Eye arrays were read, hashed, searched or fitted. The two fresh all-actions/no-crib plants both remain UNKNOWN, so the task's mandatory anchor stop prevents any tied-template or owner-gate campaign.

Stage G: **{g['label']}**, state={g['state']}, {len(progress.get('completed_cases',[]))}/9 complete; current {progress.get('current_case')}, {progress.get('completed_chunks')}/{progress.get('total_chunks')} chunks. RESULT exists={g['result_exists']}. No unfinished truth was opened/hashed, no collector was run on the unfinished gate, and no request was written. There are {progress.get('remaining_cases')} cases remaining including the current case, so the optional final-case waiting condition is not met. This supplies no B2 outcome beyond an unfinished gate.

Start **2026-11-02T19:55:59Z**; close checkpoint {datetime.datetime.now(datetime.timezone.utc).isoformat()}. UTC elapsed is charged awake on the nonsleeping Mac; hard limit3.5h. Numerical charge **{minutes:.3f} machine minutes of75**, including120seconds conservative administration/Git reserve. The anchor uses{anchor_seconds/60:.3f} of12machine minutes; reader diagnostics use{residual['seconds']/60:.3f} of10. Search calls are serial, each native worker and library uses one thread. A0.260s support-bank audit briefly overlaps one native worker; at most2numerical workers, both charged. No helper pool/subagents or other-process intervention.

## Pins and framing

STAGE0 reproduces867 R0's exact canonical input hash **3a74b91a4f5404532c95739624897e151d335804276963f60d6439523381ac48**, 1,027/1,027 characters and all27 action maps, with exact independent physical re-encryption. A historical931 plant independently passes18/18 passage isomorphs and36/36 opening forks. PINS hashes931's wrappers, byte-identical920/P874 native core,924's builder/null kernel,867 source/input recipe and unchanged917 A27v3 **cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69**. All pinned historical/source/search files remain unchanged through the independent audit.

Fresh public books PG1232 and1250 supply the two prose plants; PG2814 supplies the different-passage kernel null. PG408 was pinned/downloaded but unused. BOOKS records disjoint IDs against917–931 plant/H/null source receipts, raw/normalized SHA256 and URLs. Seeds935010000,935010001,935710000; key seeds add935000000000. The unchanged924 source recursion copies each passage plus its preceding3letters. These are word-aligned segmented prose with potentially broken seams, not untouched documents or Gibbs fills. Every packet passes18/18 and36/36 plus legal exact physical roundtrip before search. All equality classes are supplied, no plaintext crib.

## Anchor and residual wall

All27 true action maps are supplied to each plant; all83 face labels, all27 readers and cyclic origin remain unknown. The null is924's different-prose/random-action legal I_ARC kernel packet under donor plant0 action records. Its generating model has a complete key; it is an operational negative under the supplied donor records, not a model-exclusion null. No null yielded any complete readable output; UNKNOWN does not certify an empty search space.

The native920/P874 core is unchanged. The owned931 wrapper adds an exact support-aware bank generator before any anchor call: connected support components of sizes14/13 identify X/Y, because a14-site component cannot fit into13-siteY. Enumerate every remaining independent tail of13readers and every cyclic origin; check the first13complement exactly. No face naming or original bank value is supplied. Other support patterns fall back to931's full enumeration. SUPPORT_CONTROLS checks768distinct emitted ordered banks for all bank/action constraints. Completeness follows the component/pool argument; finite checks alone are not claimed exhaustive.

The independent cycle-DP counts the remaining banks:

{banklines}

ANCHOR_PROTOCOL precedes fresh packets; ANCHOR_FREEZE includes their input commitments and precedes all solver calls. Plant caps300s; null cap109.716s after conservative aggregate accounting; each native root half has120s maximum. Capped cubes stayUNKNOWN and are never called refuted. All3anchor outputs were sealed together before grading, as were both diagnostic outputs. Inputs and answers are separate files in one workspace; this is procedural separation, not OS-enforced blinding. Solver calls receive only the public packet and its explicit supply records.

|Call|Status|Seconds|Nodes|Banks tested|Correct /1027|
|---|---|---:|---:|---:|---:|
'''+'\n'.join(lines)+f'''

{resresult}

Static review of the pinned native core finds that paths() computes backward card-path support v[0] but does not feed it back into labeldom. Labeldom is initialized from the first four emissions; collision rejection acts on assigned labels. Stronger initial-label domains and all-different matching are a concrete next implementation target, not a measured speedup or a proved explanation of every cap.

The label is the required practical prerequisite failure under this engine/search order and budget. It is **not** a proof that known actions mathematically fail to identify the key, a tied-prior family exclusion, or a lower bound for another solver. No unknown-key recovery or new cipher SIGNAL/Tier2 credit.

## Conditional stages and independent check

Stages2–4 are **NOT RUN by the explicit anchor stop**, not blocked by a missing helper or external data. No ACTION_PRIOR was frozen; none of the proposed three-template pilot, four-plant gate, GATE_TIED or EYE_RUN_TIED was generated/run. PILOT records the zero template-call count. Lane1's six short rules were not retested. No whole-key/gate forecast is identified from UNKNOWN caps.

CHECK imports no production encoder, source builder, grader or framing function. It independently replays all3source/key seeds, verifies public window/context projection, physically re-encrypts all3generating keys and every complete searched witness, checks18/36 framing on every packet and the historical931 input, validates R0's1,027characters/actions, supply masks, all seals/residuals, frozen readability and preservation pins. It independently counts supported banks. CHECKER_FREEZE and CHECKER_AMENDMENT preserve the audit's pre-use addition of R0 coverage; CHECKER_BANK_COUNT_CORRECTION records counting the null's supplied donor maps; no production change. **{len(c['SAT_witnesses'])} complete searched witnesses**, {len(sats)} readable complete searched witnesses; R0's report-only v3 acceptance={r0['accepted']}. No discrepancy.

All task/tmp/cache/bulk writes are in this clone's ignored owned generated directory. GENERATED_MANIFEST commits every bulk SHA256/size. REPRODUCE gives commands and input/scope rules. No private fixture/scratch search, historical Eye answer, game/save/Steam/login, installation, external contact/post, settings/power/event-log access or other-process action. Shared ledgers/README/AGENTS/maps and other pending files are untouched. Side-lane rows go only to step935_IDEAS_ROWS.

NEXT: Add backward card-path cuts and all-different matching to P874 initial-label domains, then test fresh no-crib prose with actions and readers supplied.
'''
    # Audit duration comes from its receipt, avoiding a hard-coded overlap claim.
    support=read(D/'SUPPORT_CONTROLS.json')['seconds'];report=report.replace('A0.260s support-bank audit',f'A{support:.3f}s support-bank audit')
    (ROOT/'notes/ARC_TIED_ACTIONS_20261102.md').write_text(report)
    pending='''The joint solver recovered neither fresh prose plant when every action map was known and the labels and reader bank were hidden. The matched null produced no complete candidate; the tied-action pilot stopped at its required prerequisite and the separate B2 gate remained running.

|Tier|Hypothesis and expected observation|Test|Result|Numerical line|
|---|---|---|---|---|
|1|Known per-letter actions suffice for a no-crib whole key, enabling a tied-action prior.|Two fresh924-framed prose plants, all actions supplied; labels/readers/origin hidden; matched kernel null.|UNCLEAR — ACTIONS_NOT_ENOUGH; capped search is not exclusion.|Plants0/2 SAT at300.029/299.996s; nullUNKNOWN at109.693s;18/18+36/36 on all3packets.|
|1|Reader supply isolates the residual initial-label search wall.|Same two plants with true reader bank/origin also supplied, labels hidden.|UNCLEAR; exact rows and independent audit in task report.|REPLACE_RESIDUAL|

Report: notes/ARC_TIED_ACTIONS_20261102.md. Receipts: results/arc_tied_actions_20261102/. No recovery gate, Eye access or request submission.
'''
    summary='; '.join(f"{x['status']} {x['seconds']:.3f}s/{x['nodes']}nodes" for x in residual['rows'])
    pending=pending.replace('REPLACE_RESIDUAL',summary)
    (ROOT/'notes/pending/step935_IDEAS_ROWS.md').write_text(pending)
    pins=[]
    for path in sorted(G.rglob('*')):
        if path.is_file():pins.append(dict(path=str(path.relative_to(ROOT)),bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    write(D/'GENERATED_MANIFEST.json',dict(files=pins,count=len(pins),bytes=sum(x['bytes'] for x in pins),owned_generated_only=True))
    write(D/'CLOSE.json',dict(label='ACTIONS_NOT_ENOUGH',stage_G=g['label'],machine_minutes=minutes,residual_statuses=[x['status'] for x in residual['rows']],unknown_key_readable=len(sats),R0_readable=r0['accepted'],check_passed=c['passed'],utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
    clock('close_complete',label='ACTIONS_NOT_ENOUGH',machine_minutes=minutes)
    print(canon(read(D/'CLOSE.json')),flush=True)
if __name__=='__main__':finish()
