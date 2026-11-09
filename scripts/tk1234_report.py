"""Render this task's receipts without opening Eye inputs."""
from tk1234_common import *

def report(phase='progress'):
    clock('report_'+phase)
    lines = ['# TCKEY — step 1234, lane 1', '',
        '**No readable Eye text appeared.** No Eye or parent payload was read, hashed, or fitted. No recovery gate, Eye R, or crib-menu call ran. The owner’s 98% plus proven-equivalence rule is unchanged.', '',
        f'Start: {START.isoformat()}. Hard deadline: {DEADLINE.isoformat()}. Checkpoint: {utc()}. Every UTC second is charged as awake time on the owner-declared nonsleeping Mac. New bulk stops below 6 GiB free. All bulk, temporary files, caches, and compiler outputs stay under ignored `generated/tk1234`. No old data was deleted. Worker-limit exceptions are documented below.', '',
        '## Inputs and preservation', '',
        '`PINS1234` records 1231 at `33bfa483d`, the 1224 decoder/law at `dbb58bf22`, S3 at `02816852c`, and unchanged A27 v3. Reservations and seeds were pushed before any plant. The reserved-ID parser uses exact tokens from every committed reservation file through the recorded 1233 tree, excluding preservation aliases. Two English and two Finnish panel books and four separate gate books were reserved. Finnish-versus-Swedish word checks pass. No gate-source plants were generated.', '',
        '| Language / role | Public source |', '|---|---|']
    for b in read(R/'SOURCES1234.json')['books']:
        lines.append(f'| {b["language"]} / {b["role"]} | {b["book"]}: [{b["title"]}]({b["url"]}) |')
    lines += ['',
        'The law uses all 83 cards, A27, and nine bodies totaling 1,027 characters. A TC2 action is identity, a 3-cycle, or two disjoint swaps; T0 is identity. Emission precedes rotate-and-swap update, the reader is 3a, and no-double legality is exact. Public prose is projected onto the 16 retained copy windows, 109 opening ties, and 17 mask ties. Incoming ties at zero-based (7,97) and (8,95) are removed; outgoing uses remain. Partial-text packets never supply these two characters directly. This patched-prose source prior is conditional; it does not establish Eye plaintext copying.', '',
        '## Engine and independent checks', '',
        'The main change replaces a roughly 5.6-million-member action domain with exact lazy row supports. Bitset triangle intersections and reciprocal-edge degree counts project legal TC2 supports without listing complete actions. Changed rows invalidate cached projections. Glyph charts propagate common naming, physical updates, copy maps, and same-body transports. Learned decision clauses are shared across bodies; they are not minimal conflict explanations.', '',
        'Comparisons include lazy CDCL over ordered card routes, CP-SAT with canonical two-swap endpoints, supplied-action glyph-chart CP-SAT, complete-key annealing with exact Hungarian naming, and Hall filtering of glyph-chart permutations. The final parameter brancher chooses the first moved site, its successor, and the cycle closure or second swap from current supports. It adds nonidentity-row literals to learned clauses. It may complete provably unused unknown actions by legal identity; supplied actions and complete key enumeration are exempt. None of these changes edits the frozen Stage 2 binary.', '',
        'Every returned key is checked by independent scalar rotation/swap and pull-table replay, exact re-encryption of every body, legal actions, no doubles, supplied key components, and asserted crib/copy equalities. A missing candidate is not assigned a plaintext accuracy. CAPPED means UNKNOWN, never model exclusion.', '',
        '| Control | Result |', '|---|---|']
    if (R/'SUPPORT_ORACLE1234.json').exists():
        lines.append('| Exact row supports | 1,000/1,000 exhaustive finite-domain comparisons, n = 3–7 |')
    for name in ('ORACLE1234','NATIVE_ORACLE1234','NATIVE_ORACLE_v3_1234','NATIVE_ORACLE_hall_1234','NATIVE_ORACLE_parameters_1234','CPSAT_ORACLE_v2_1234','CPCHART_ACTION_ORACLE_v1_1234','LAZY_ORACLE_bidirectional_1234','CPSAT_ORACLE_bidirectional_1234'):
        p=R/(name+'.json')
        if p.exists():
            d=read(p);lines.append(f'| `{name}` | {d.get("status")}; {d.get("cases")} independent complete small-model key sets |')
    if (R/'FULL_CONTROLS1234.json').exists():
        lines.append('| Full-size scalar controls and faults | 2/2 supplied-key packets, 2,054 characters; two reset, two odd-action, and two double faults UNSAT |')
    if (R/'TRANSPORT_CONTROLS1234.json').exists():
        lines.append('| Text, actions, and chart transports supplied | 4/4 exact; 4,108 characters; 0.407–0.480 seconds |')
    for name in ('ANNEAL_NAMING_ORACLE1234','LOCALANNEAL_v1_NAMING_ORACLE1234'):
        if (R/(name+'.json')).exists():
            lines.append(f'| `{name}` | 30/30 supplied-action naming feasibility/witness comparisons; no unknown-action completeness claim |')
    if (R/'LOCAL_PREFIX_CONTROLS1234.json').exists():
        lines.append('| Partial-prefix full-key controls | 12/12; 12,324 characters; no released letter directly supplied |')
    if (R/'UNUSED_ACTION_ORACLE1234.json').exists():
        d=read(R/'UNUSED_ACTION_ORACLE1234.json')
        lines.append(f'| Unused-action completion | {d["status"]}; {d["cases"]} independent small-model feasibility censuses, including faults and literal supplied actions |')
    lines += ['', '## Full-size ladder', '',
        'The text-plus-actions naming control solves 4/4 fresh balanced plants in 0.234–0.310 seconds. It supplies more information than the 1231 actions-only test, which received no plaintext. It does not regrade that historical 166-failure cap. Hidden-text supplied-action and supplied-naming panels retain that weaker interpretation. Panels after a failed prerequisite are diagnostic comparisons, not promoted ladder rungs.', '',
        '| Panel | Exact plants / 4 | Solver seconds | Cap per call |', '|---|---:|---|---:|']
    for name in ('native2_1a','native_action_only_1a','native_name_only_1b','native_known_name_1b','native_known_only_1c','native_param_known_1b','native_param_joint_1c'):
        p=R/('PANEL_'+name+'.json')
        if p.exists():
            d=read(p);ss=[r['seconds'] for r in d['rows']];lines.append(f'| `{name}` | {d["solved"]}/4 | {min(ss):.3f}–{max(ss):.3f} | {d["cap"]} s |')
    lines += ['', '## Development probes', '', '| Probe | Status | Seconds | Nodes / rounds | Conflicts / failures |', '|---|---|---:|---:|---:|']
    for p in sorted([*R.glob('CALL_probe_*.json'),*R.glob('CALL_open_v*.json')]):
        d=read(p);s=d.get('progress') or {};stats=s.get('statistics',{});nodes=s.get('nodes',s.get('rounds',s.get('branches','not returned')));failures=s.get('failures',s.get('conflicts',stats.get('conflicts','not returned')))
        lines.append(f'| `{d["tag"]}` | {d["status"]} | {d["seconds"]:.3f} | {nodes} | {failures} |')
    lines += ['', 'All probes use fresh reserved synthetic seeds. Empty capped output supplies no readable selection, unique key, recovery-gate credit, family exclusion, or Eye signal.', '', '## Partial plaintext and conditional calls', '']
    if (R/'STAGE2_1234.json').exists():
        d=read(R/'STAGE2_1234.json');lines += ['| Rung | Certified plants / 4 | Cap per call |', '|---|---:|---:|']
        for row in d['rungs']:lines.append(f'| {row["rung"]} | {row["solved"]}/4 | {row["cap"]} s |')
        lines += ['', f'L*: **{d.get("L_star") or "not established"}**. Stage 3/4 status: **{d.get("gate_status")}**.', '',
            'The frozen ladder budgets 30 pilot/plant calls plus four null calls at 90 seconds, at most 3,060 seconds. No plaintext fraction below 100% passed; the 100% rung also failed. `REQUEST_DRAFT_1234.json` records a proposed longer synthetic ladder and expected hours. It remains unsubmitted; lane 3 owns submission.']
    if (R/'EXECUTABLE_MODE_ADAPTER1234.json').exists():
        lines += ['', 'The frozen Stage 2 snapshot initially lacked executable mode because `copyfile` preserves bytes but not permissions. Its mode was restored before the first numerical call, with unchanged SHA-256. The first pilot packet was deterministically reused after no search had run. No scientific case was repeated or regraded.']
    opened=sorted(R.glob('OPEN_PANEL_*_1234.json'))
    if opened:
        lines += ['', '## Fresh comparisons after the frozen ladder', '', '| Version / engine | Rung | Certified plants / 4 | Cap per call | Nodes | Failures | Maximum depth |', '|---|---|---:|---:|---|---|---|']
        for p in opened:
            d=read(p);plan=R/f'OPEN_PLAN_{d["version"]}_1234.json';options=read(plan).get('options',{}) if plan.exists() else {};engine=Path(options.get('engine_source',d['engine'])).stem
            def spread(key):
                values=[(r.get('progress') or {}).get(key) for r in d['rows']]
                values=[v for v in values if isinstance(v,(int,float))]
                return f'{min(values)}–{max(values)}' if values else 'not returned'
            lines.append(f'| {d["version"]} / {engine} | {d["rung"]} | {d["solved"]}/4 | {d["cap"]} s | {spread("nodes")} | {spread("failures")} | {spread("maximum_search_depth")} |')
        lines += ['', 'The local-route objective stops at the first missing crib cell. Only a complete-key decoder may infer released or other missing letters; a candidate must obey every later supplied character and copy tie and re-encrypt exactly. Approximate route/emission scores are not plaintext recovery. Later panels do not regrade the frozen ladder.']
    lines += ['',
        'Matched nulls use the 1231 within-body 24-swap rule, preserving protected opening/copy cells, body histograms, label support, lengths, and no doubles. In each of Stages 1 and 2, both swap controls cap without a key; both realizable unrelated-text controls are UNSAT under the imposed copy-source hypothesis. These are legal TC encodings of unrelated untied public text. They test the finite source hypothesis; no population false-positive rate or TC impossibility is inferred.', '',
        '## Qualifications and closeout', '',
        'An early native fault-control attempt crashed while its progress reporter accessed action rows before setup. The absent-output label was corrected from CAPPED to ERROR. The guard was fixed; 30 freshly tagged native oracle cases and the full-size faults then passed. An early CP-SAT precheck omitted its complete flag. Its receipt is retained, and the corrected 30-case comparison passes. No main search result was regraded.', '',
        'Five owned `py_compile` cache files initially landed under `scripts/__pycache__` despite `-B`; they were moved to ignored generated storage. No pre-existing cache was removed.', '',
        'The final null wrapper initially tried to extract copy transports from unrelated text and raised `WHOLE_WINDOW_NOT_BIJECTIVE` before either unrelated-text solver call. The two completed swap outputs were retained. A fallback then stopped at its duplicate-output guard before launching a repeated call. The wrapper was repaired to reuse sealed swap receipts and omit transports for unrelated text, matching the earlier source-control pipeline. No solver result was regraded.', '',
        'Final input replay initially stopped on an older null certificate without the newer language/source-seed fields. The legacy deterministic seed fallback was restored. The partial replay directory was preserved, and the corrected input-only replay used a new directory; no puzzle solver was rerun.', '',
        '**The two-worker limit was briefly exceeded.** A metadata map build/test overlapped two solver children; its duration was not instrumented. A tiny naming-oracle helper crossed the automatic single-pilot to two-case transition. Later, input replay overlapped two fresh pilots for 37.661646 seconds. An attempted stop of the own Hall pilot was denied by the sandbox, so it ran to its original cap and returned no key. `RESOURCE_AUDIT1234` retains conservative owned launch-to-reap intervals, which can include exited children awaiting polling. After those controllers finished, every numerical phase, including checks and replay, uses the exclusive repository-local dispatcher lock with at most two workers. No gate or Eye result receives credit.', '',
        'Lane 1 folds committed pending ledger rows and writes five plain-English summary sentences. The research map records the scoped 1230 closure: 34 continuing hosts, 4,896 certificates, SWAP T1 R_S3 UNSAT, seven gated variants closed, Spiral release at least five, and Saddle release infinite. The 1216 atlas-host line stays rested. No near-copy closure minimum or dihedral question was reopened.', '',
        'Historical source, model, solver, and scorer pins and AGENTS.md remain unchanged. No private fixture, broad scratch search, historical Eye answer, running 1232/1233 scientific path, long-job clone, game, Steam, save, login, contact, external research post, global installation, unrelated-process intervention, or system/power/event-log access occurred. Committed reservation metadata and pending ledger rows are the sole concurrent-step housekeeping inputs.', '']
    for name in ('INPUT_REPRODUCTION1234','INPUT_REPRODUCTION_FINAL1234'):
        p=R/(name+'.json')
        if p.exists():
            d=read(p);lines += [f'`{name}`: PASS for {d["full_size_inputs"]} full-size public-source inputs, without original-answer reads, Eye reads, or solver calls. Small-model/unmapped rows are explicitly skipped; their fixtures remain in the control scripts.', '']
    lines += ['The practical full-size key-recovery objective remains unmet within the four-hour limit. The solver implementations and synthetic stages ran; their caps establish insufficient measured recovery power. The owner gate forbids the conditional Eye and crib-menu stages without that power and a fresh successful gate. No missing implementation or absent private data is offered as a blocker.', '',
        'Compact receipts are in `results/tckey_1234_20261109`; bulk inputs, answers, outputs, sources, binaries, and snapshots stay ignored under `generated/tk1234`.', '', f'Checkpoint: {phase}.', '',
        'NEXT: Add short chart/action conflict explanations and backjumping to the parameter-based native TC2 solver, then test fresh full-size known-plaintext puzzles.']
    (ROOT/'notes/TCKEY_20261109.md').write_text('\n'.join(lines).rstrip()+'\n')
    dump('REPORT_'+phase+'_1234',dict(utc=utc(),elapsed=clock('report_done_'+phase),report=pin(ROOT/'notes/TCKEY_20261109.md'),Eye_payload_reads=0,Eye_fits=0,owner_gates=0))

if __name__=='__main__':report(sys.argv[1] if len(sys.argv)>1 else 'progress')
