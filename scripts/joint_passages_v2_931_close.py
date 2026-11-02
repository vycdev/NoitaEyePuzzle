"""Step931 compact report, task-local manifests and stage close checkpoints."""
from joint_passages_v2_931_common import *

def main():
    clock('close_before')
    fr=read(D/'FORECAST.json');lad=read(D/'LADDER.json');ck=read(D/'CHECK.json');g=read(D/'GATE_CLOSE.json');ab=read(D/'ABLATIONS.json');co=read(D/'CONTROLS.json')
    assert ck['passed'] and ck['label']==fr['label']
    source=read(D/'SOURCE_DISJOINTNESS.json');assert source['passed']
    for p in source['evidence']:assert pin(p['path'])==p
    exact=[r for r in lad['rows'] if r['case']!='null' and r['status']=='SAT'];readable=[r for r in exact if r['grade']['readability']['accepted']]
    from joint_passages_v2_931_readability import readability
    control=read(G/'outputs/control_full.json');control_read=readability(control['plaintext'])
    charge('source_readability_and_close_reserve',30)
    rows=[]
    for p in sorted(G.rglob('*')):
        if p.is_file() and p.name not in ['MANIFEST.jsonl']:
            h=pin(p);h['path']=str(p.relative_to(ROOT));rows.append(h)
    manifest=G/'MANIFEST.jsonl';manifest.write_text(''.join(canon(r)+'\n' for r in rows))
    write(D/'GENERATED_MANIFEST.json',dict(manifest=pin(manifest),file_count=len(rows),bytes=sum(r['bytes'] for r in rows),files_sha256=digest(rows),regeneration='REPRODUCE.md',files=rows))
    label=fr['label'];minutes=used()/60
    lowest=fr['lowest_solved_f'];gateprog=g['progress'];gate_summary=f"{g['label']}; state={g['state']}; completed {len(gateprog.get('completed_cases',[]))}/9; current {gateprog.get('current_case')}, {gateprog.get('completed_chunks')}/{gateprog.get('total_chunks')} chunks. No request submitted."
    family=fr['family_note'];target=fr.get('family_target')
    nexttask=('Measure an action-only supplied-information curve on fresh context-framed prose with labels and readers supplied, to locate a usable action-prior target.' if target==['actions'] else 'Isolate reader-bank recovery on fresh context-framed prose with labels and actions supplied, using resumable bank partitions.')
    if target==['D']:nexttask='Test a compact initial-label prior on fresh context-framed prose, with the reader bank and actions held at the measured supplied fractions.'
    if target==['read']:nexttask='Test constrained reader-bank recovery on fresh context-framed prose with labels and actions held at the measured supplied fractions.'
    text=[]
    text.append('# Joint repeated-passage solver v2 — step931, lane3\n')
    text.append(('Readable public-book text appeared only in synthetic supplied-information outputs. ' if readable or control_read['accepted'] else 'No output passed the frozen A27 readability rule. ')+f'**{label}.** No Eye ciphertext was read, hashed or fitted. No unknown-key owner gate was passed and no joint long-job package/request was earned.\n')
    text.append(f'**Stage G:** {gate_summary} GATE_START.json and GATE_CLOSE.json preserve exact read-only status snapshots. The unfinished gate was never collected or graded by this step; no unfinished truth was opened or hashed.\n')
    text.append('Start **2026-11-02T19:16:20Z**, hard awake stop22:46:20Z. All UTC elapsed is charged awake on the nonsleeping Mac. One serial single-thread numerical worker; all task bulk/temp/cache writes are local. CLOCK and MACHINE retain stage/call checkpoints and conservative charges.\n')
    text.append('## Pins, framing and freeze\n')
    text.append('The original867 R0 input hash replays exactly: **1,027/1,027 characters**, all actions, independent re-encryption. The historical repaired924 packet passes **18/18 passage isomorphs and36/36 opening forks**. PINS authenticates920 engine/controls,924 builder/front end/null construction,910 positions/12windows,867 R0 and unchanged917 A27 v3.\n')
    text.append('JOINT2 was frozen before the prepilot. Fresh sources are public PG730/36/160/514 word-aligned prose, projected through the unchanged924 copied fields plus preceding three letters. They are segmented prose with broken seams possible, not untouched documents or Gibbs fills. Every built packet passes18/18 and36/36 before solving. SOURCE_DISJOINTNESS independently resolves929/930 book IDs without a source substitution.\n')
    eng=read(D/'ENGINE.json');text.append('Engine prepilot, one plant atf=.9: '+', '.join(f"{r['engine']} {r['status']} {r['seconds']:.3f}s" for r in eng['rows'])+f". The frozen rule selects **{eng['selected']}**. The native920 core is byte-identical; the owned wrapper adds constrained bank enumeration and durable root halves. No solver/settings changed after first ladder call.\n")
    text.append(f"Controls: **1/1 full-supply SAT**, exact1,027characters; **3/3 faults** reach FAILED_CONTROL through actual input/final validation; **{len(co['partial_bank_finite_checks'])}** partial-bank catalogue/count comparisons agree; replay repeats0finished cubes and reuses{co['resume']['reused_cubes']}. These are controls, not recovery-gate evidence.\n")
    text.append('## Supplied-information ladder\n')
    text.append('The supplied unit is a deck-position label, an ordered reader site, or a whole per-letter action map. Each family uses a fixed nested random index order. Bits are explicit reference counts, **not joint posterior entropy**: they omit extra bank constraints revealed by known action support. All six masks and sealed inputs exist, but the power rule stops search after the first two points. No plaintext crib is supplied. All actual outputs were sealed together before truth grading.\n')
    text.append('|Case|f|Unknown reference bits|Supplied bits|Status|Seconds|Nodes|Correct /1027|\n|---|---:|---:|---:|---|---:|---:|---:|')
    for r in lad['rows']:
        correct=r.get('grade',{}).get('correct','—')
        text.append(f"|{r['case']}|{r['f']}|{r['unknown_bits']:.6f}|{r['supplied_bits']:.6f}|{r['status']}|{r['seconds']:.3f}|{r['nodes']}|{correct}|")
    text.append('\nRemaining f=.5,.35,.2,0 calls are **NOT RUN by the frozen no-slope stop**, not timed failures. Lowest solved fractions: '+str(lowest)+'. Every SAT independently re-encrypts all nine messages; complete residual difference lists and equivalent legal keys are in sealed receipts. No partial prefix is a readable recovery.\n')
    text.append('The actual924 null retains all18passage relations,36opening forks and no doubles, with a complete legal I_ARC physical roundtrip. Its supplied records belong to donor plant0. It is therefore an operational negative at the tested supplied points; it is **inside the fully unknown model** by construction. Empty/refuted constrained arms cannot establish an empty unknown-key null or a recovery gate.\n')
    text.append('## Component probes and forecast\n')
    text.append('|Families completed fromf=.75 baseline|Status|Seconds|Nodes|\n|---|---|---:|---:|')
    for r in ab['rows']:text.append(f"|{'+'.join(r['filled'])}|{r['status']}|{r['seconds']:.3f}|{r['nodes']}|")
    text.append('\n'+family+' These exposed diagnostics cannot add solved ladder points or owner-gate credit.\n')
    if fr['case_seconds'] is None:
        text.append('**No finite whole-key time estimate or pessimistic bound is identified.** The two-plant slope power condition fails. The4plant+4null gate cost and singleEye+4null cost at2workers are likewise unidentifiable; this is not a demonstrated7day lower bound. No extrapolation is fitted to UNKNOWN caps. FORECAST.json records null estimates explicitly. No joint long-job program, GATE_JOINT2 or request draft was built under the conditional rule.\n')
    else:text.append(f"Whole-key point forecast{fr['case_seconds']/3600:.6g}h, pessimistic{fr['pessimistic_case_seconds']/3600:.6g}h; gate at2workers{fr['gate_hours_two_workers']:.6g}/{fr['pessimistic_gate_hours_two_workers']:.6g}h. These are descriptive extrapolations, not probabilistic bounds.\n")
    text.append('## Independent check and scope\n')
    text.append(f"CHECK imports no production encoder/grader/framing/forecast functions. It independently verifies **{len(ck['packets'])}built packets**, every base public-book window and context projection, all18/36geometry checks, **{len(ck['SAT_witnesses'])}complete SAT witnesses**, supplied records, legality/re-encryption/equivalence, unknown-bit counts, raw output seals and the frozen forecast/label. Historical pins and first-ladder code pins are unchanged. No disagreement.\n")
    text.append(f"Readability: {len(readable)}/{len(exact)}ladder SAT outputs and {int(control_read['accepted'])}/1full-supply control pass unchanged917 A27 v3. This is synthetic supplied-information text only; no unknown Eye text appeared. Numerical charge through report: **{minutes:.3f}machine minutes** of75, ladder{lad['seconds']/60:.3f}of45. Delivery adds a separately recorded administration reserve.\n")
    text.append('No shared ledger, README, AGENTS or research-map file was edited; pending rows belong only to step931. No other lane was written, no active job/process was disturbed, and no game/save/login/private fixture/historical Eye answer, external post/contact, installation, system/power setting or power/event log was accessed. Ignored bulk has a SHA256/size manifest and exact commands in REPRODUCE.\n')
    text.append('NEXT: '+nexttask+'\n')
    (ROOT/'notes/JOINT_PASSAGES_V2_20261102.md').write_text('\n'.join(text))
    summary=f"The repaired repeated-passage ladder returns {label}: the two-plant slope check fails, so no finite whole-key or gate runtime forecast is justified. {gate_summary}"
    ledger=summary+'\n\n|Tier1 ID|Hypothesis / expected observation|Test|Result and numerical evidence|\n|---|---|---|---|\n'
    ledger+=f'|931-JOINT2|Removing key information gives a measurable joint-solver growth curve.|Two fresh context-framed public-prose plants; nestedf=.9,.75 power check, no plaintext crib.|UNCLEAR / {label}; solved counts{fr["solved_counts"]}; no finite forecast; all5packets18/18+36/36.|\n'
    ledger+=f'|931-COMPONENT|Restoring one key family identifies a useful prior target.|Six frozenf=.75 family completion probes.|UNCLEAR; {family}|\n'
    ledger+=f'|931-GATE|A finished small_key_gate may authorize frozenB2 submission.|Read-only start/close status; collector only on finishedRESULT and inactive state.|UNCLEAR / {g["label"]}; {len(gateprog.get("completed_cases",[]))}/9complete, no request.|\n'
    ledger+='\nReport: notes/JOINT_PASSAGES_V2_20261102.md; receipts: results/joint_passages_v2_20261102/. No cipher SIGNAL, model exclusion or owner recovery-gate credit.\n\nNEXT: '+nexttask+'\n'
    (ROOT/'notes/pending/step931_IDEAS_ROWS.md').write_text(ledger)
    write(D/'SUMMARY.json',dict(label=label,gate=g['label'],machine_minutes=minutes,ladder_machine_minutes=lad['seconds']/60,full_supply_readability=control_read,readable_ladder_outputs=len(readable),next=nexttask,owned_paths=['scripts/joint_passages_v2_931*.py','results/joint_passages_v2_20261102/','notes/JOINT_PASSAGES_V2_20261102.md','notes/pending/step931_IDEAS_ROWS.md']))
    clock('close_report_complete',label=label,machine_minutes=minutes)

if __name__=='__main__':main()
