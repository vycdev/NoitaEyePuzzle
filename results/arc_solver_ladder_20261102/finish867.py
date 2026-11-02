"""Compact result/report builder, used only after all searches have exited."""
from common867 import *
import platform,sys

def table(rows):
    out=['|Case|Result|Correct full text / traced prefix|Actions|Exact re-encryption|Seconds|Nodes|',
         '|---|---|---|---|---|---:|---:|']
    for r in rows:
        if r['null']:correct='null'
        elif r['complete']:correct=f"{r['correct_characters']}/{r['full_characters']}"
        else:correct=f"no full output; {r['traced_correct']}/{r['traced_characters']} traced"
        actions='—' if r['actions_recovered'] is None else f"{r['actions_recovered']}/{r['A']}"
        out.append(f"|{r['id']} ({r['language']})|{r['status']}|{correct}|{actions}|{'yes' if r['exact_reencryption'] else 'no completed witness'}|{r['seconds']:.6f}|{r['nodes']:,}|")
    return '\n'.join(out)

def finish():
    clock('report_before')
    repair=read(D/'REPAIRS.json')
    additions=[
      dict(id='progress',stage='after R0, before R1 plant generation',change='Counters-only progress receipt every30s; branch, source and success rules unchanged.',values_changed=False),
      dict(id='variant-path',stage='before any action-oracle probe',change='Give each action-oracle witness a distinct filename so later probes cannot overwrite earlier selected witnesses.',values_changed=False),
      dict(id='hash-envelope',stage='verification implementation, after R0 seals',change='Reconstruct the row hash envelope from sealed C++ output plus the separately stored launch_wall_s; sealed outputs and all measured values stay unchanged.',values_changed=False),
      dict(id='compiler-tmp',stage='initial compilation',change='Initial clang invocations inherited macOS TMPDIR rather than task-local TMPDIR. Compiler intermediates were not audited. Reproduction commands now pin the task-local directory.',values_changed=False,resource_rule_deviation=True),
      dict(id='oracle-baseline',stage='after R1 failure, before oracle probes',change='Add an all-actions-supplied replay on the same two pilot ciphertexts as an oracle-path control; original1/2/4/8 unknown-action sequence is unchanged.',values_changed=False,new_control_measurements=True),
      dict(id='editor-context',stage='delivery/control helper editing',change='One atomic patch failed context validation and changed no files; corrected and applied before any affected probe.',values_changed=False),
      dict(id='null-certificate',stage='after null runs',change='Add a letter-free forward reachable-position relaxation as an independent check of fast null refutations. It is not used by search. The original physical encoder bytes are unchanged, checked against FREEZE.',values_changed=False,new_control_measurements=True),
    ]
    replacements={r['id']:r for r in additions}
    repair['repairs']=[replacements.get(r.get('id'),r) for r in repair['repairs']]
    existing={r.get('id') for r in repair['repairs']}
    repair['repairs'] += [r for r in additions if r['id'] not in existing]
    write(D/'REPAIRS.json',repair)
    validation=read(D/'VALIDATION.json');regen=read(D/'REGENERATION.json')
    assert validation['passed'] and regen['passed']
    names=['r0pilot','r0fresh','r0null','r1pilot','r1fresh','r1null','scale23','scale41']
    cohorts={n:read(D/(n.upper()+'.json')) for n in names if (D/(n.upper()+'.json')).exists()}
    controls=read(D/'CONTROLS.json');info=read(D/'INFORMATION.json')
    if not controls['passed'] or cohorts['r0pilot']['passed']!=2 or cohorts['r0fresh']['passed']!=4:
        label='FAILED_CONTROL'
    elif cohorts['r1pilot']['passed']<2:label='WALL_AT_R1'
    else:raise RuntimeError('R1 passed: build/freeze the next rung before closing')
    oracles=[read(D/f'ORACLE{k}.json') for k in (0,1,2,4,8) if (D/f'ORACLE{k}.json').exists()]
    if any(o['unknown_actions']==0 and not all(r['pass'] for r in o['rows']) for o in oracles):label='FAILED_CONTROL'
    passing=[o for o in oracles if all(r['pass'] for r in o['rows'])]
    best=max(passing,key=lambda o:o['unknown_actions']) if passing else None
    unlock=(f"The smallest tested supplied-action set that unlocks exact plaintext on both original pilots is {27-best['unknown_actions']} of 27 actions, {best['supplied_action_bits']:.6f} nominal bits, leaving {best['unknown_actions']} unknown actions. This is a tested sufficiency bound, not an information-theoretic minimum."
            if best else 'No tested partial action oracle unlocked both pilots. All27 supplied actions (812.991702 nominal bits) do unlock them by the full-key control; no smaller sufficient set was established.')
    r1=cohorts['r1pilot']['rows']
    totals=dict(nodes=sum(r['nodes'] for r in r1),seconds=sum(r['seconds'] for r in r1),
                full_witnesses=sum(r['complete'] for r in r1),passing=sum(r['pass'] for r in r1))
    growth=[]
    for name in ('scale23','scale41','r1pilot'):
        if name not in cohorts:continue
        c=cohorts[name];rows=c['rows'];n=rows[0]['N'];a=rows[0]['A']
        growth.append(dict(N=n,A=a,unknown_action_bits=bits(n,a)['actions'],
            nodes=sum(r['nodes'] for r in rows),search_seconds=sum(r['seconds'] for r in rows),
            seconds_per_case_cap=c['cap_s'],complete=sum(r['complete'] for r in rows),
            prefix=[r['traced_characters'] for r in rows],constant_alphabet=False))
    nullrows=[r for n,c in cohorts.items() if n.endswith('null') for r in c['rows']]
    readable_unknown=any(r['complete'] for r in r1)
    science=dict(label=label,R0_passes=6,R1=totals,scaling=growth,unlock=unlock,information=info,
        all_actions_unknown_complete_output=readable_unknown,null_keys=sum(r['complete'] for r in nullrows),
        null_unknown=sum(r['status']=='UNKNOWN' for r in nullrows),
        later_rungs={f'R{k}':'NOT_RUN: first failing rung R1' for k in range(2,6)},
        gate='NOT_RUN',Eye_run=False,family_weight_change=0,
        environment=dict(python=sys.version,platform=platform.platform(),machine=platform.machine()),
        row_digest=digest(cohorts),validation_digest=digest(validation),regeneration_digest=digest(regen))
    write(D/'FINAL.json',science)
    report=[
      '# I_ARC full-size solver ladder — step867, lane2',
      '',
      f"Synthetic plaintext was recovered in the supplied-key R0 controls. No complete plaintext appeared at R1 with all actions unknown. The result is **{label}**. Supplied-action probes below are separate diagnostics. No Eye ciphertext was read, hashed, fitted or decoded; no family weights change and no recovery-gate credit is earned.",
      '',
      f"Start 2026-11-02T00:05:54+00:00; four-hour measured-awake limit. UTC elapsed is charged awake on this never-sleeping Mac. Theory and freeze completed in {read(D/'THEORY_COMPLETE_CHECKPOINT.json')['awake_s']:.3f}s, within 40 minutes. One serial C++ search child and an idle Python controller, no worker pool. Every stage has a UTC/awake checkpoint in CLOCK.jsonl. Per-case caps refer to C++ search time; generation, launch overhead, grading and delivery are charged to the overall limit. All retained generated data/binaries and Python runtime temporary/cache paths are in this lane's owned generated directory. The initial clang invocations inherited macOS's default temporary directory rather than explicitly pinning it; compiler intermediates there were not audited. The reproduction commands now pin TMPDIR to the task directory. No scientific value changed.",
      '',
      'The solver and its public action-domain rules were fixed before fresh R1 plants. It uses exact lazy physical card paths, reciprocal partial action images, exactly three disjoint transpositions on each side, deterministic propagation across nine reset bodies, and backtracking. It has no language score or source equality constraints at R1. It does not enumerate a generic full-deck CNF. See [THEORY](../results/arc_solver_ladder_20261102/THEORY.md) for the equations and [PROTOCOL](../results/arc_solver_ladder_20261102/PROTOCOL.md) for the frozen selection/cap rule.',
      '',
      'An output is emitted before the action commit. At transition t→t+1, each card moves p→p−1 then through the action of letter t−3; the first three transitions use rotation only. Thus the first four outputs per body can be read without action guesses. The observed face names a letter only after its complete current card path is determined. Sparse action syntax lowers storage, but does not remove that dependency.',
      '',
      'Nominal key descriptions, in bits: R0=0; R1/R2=812.991702; R3/R4=1226.891003; R5=1284.927083. These are legal-description counts, not recovered entropy. Per letter, choose(14,6)×15 times choose(13,6)×15 gives 30.110804 bits. The remaining components are 413.899301 deck-label bits, 53.281193 bank bits, and 4.754888 cyclic-origin bits. Language at R2/R4 changes a prior, not the ciphertext information count.',
      '',
      f"There are 1,027 outputs: raw ceiling {info['raw_output_upper']:.6f} bits, or {info['no_double_output_upper']:.6f} after no-doubles alone. Shared opening paths leave {info['prefix_distinct_observations']} distinct observation nodes, giving a separate {info['prefix_adjusted_raw_upper']:.6f}-bit raw ceiling. Unconstrained A27 plaintext carries up to {info['plaintext_raw']:.6f} bits. The naive bank-membership count is {info['bank_membership_heuristic']:.6f} bits before dependence; it is not an independence/identifiability proof. The source has 537 equality classes, used in generation but withheld from R1.",
      '',
      'Source framing follows step787’s exact SB3L class/inequality/no24 plan and the copied sample759 32-sweep order-three Gibbs generator with fresh seeds and public normalized books. A27 is required here. Historical Finnish used A30, so ä/å→a and ö→o are folded before building its A27 model; the English alphabet is unchanged. This explicit Finnish adapter changes that historical distribution. Both languages keep all nine lengths, 1,027 characters, shared-opening shape and map equalities. This experiment is conditional on that source law, not untouched natural prose.',
      '',
      'R0 used two pilots then four fresh plants and two matched nulls. R1 used two pilots and two diagnostic matched nulls at 600s/case. UNKNOWN means cap, not exhaustion. Outputs were selected without answer-dependent ranking and hash-sealed as a whole cohort before plaintext grading. Input and answer directories are separate, but this is procedural solver-input separation, not OS-enforced experimenter blinding. The Actions column counts full functional maps matching the plant, including any explicitly supplied maps; all 27 R0 maps are supplied and are not learned key bits.',
      '',
    ]
    for name,c in cohorts.items():
        report += [f'## {name}', '',table(c['rows']),'']
    report += [
      f"R1 totals: {totals['full_witnesses']}/2 complete witnesses, {totals['passing']}/2 exact texts; {totals['nodes']:,} nodes in {totals['seconds']:.6f}s. Partial traces are the largest consistent propagation fixed points encountered by this frozen search. Their retrospectively correct characters are shown only as diagnostics; no full key, full-text accuracy, recovered complete action or re-encryption certificate exists for a capped trace. Later rungs R2–R5 were not run because the ladder stops at R1. No R5 gate freeze was drafted, and no owner gate was run.",
      '',
      '## Scaling and action-oracle diagnostics', '',
      'N23 uses A11/support11+12 and 291.690072 unknown action bits; N41 uses A20/support14+13 and 602.216076 bits. A27 is illegal at both sizes for an independent bank. The same source recipe uses a modulo-A alphabet quotient; these are adapted size comparisons, not a fitted exponential growth rate at constant alphabet or density. Capped timings are right-censored. The tables give the actual node/propagation work and prefix reach.', '',
    ]
    report += ['|N/A|Unknown action bits|Pair nodes|Pair search seconds|Complete witnesses|Per-case cap|',
               '|---|---:|---:|---:|---:|---:|']
    for g in growth:
        report.append(f"|{g['N']}/{g['A']}|{g['unknown_action_bits']:.6f}|{g['nodes']:,}|{g['search_seconds']:.6f}|{g['complete']}/2|{g['seconds_per_case_cap']}s|")
    report += ['', 'The smallest tested analogue is N23; its failure is already a measured wall at 291.690072 nominal unknown action bits. No finite solve-time growth law can be fitted from these capped draws. At N23, the strict 14/13 supports do not fit; both support sizes are truncated as specified before drawing cases.', '']
    for o in oracles:
        unknown=o['unknown_actions'];learned=[None if r['actions_recovered'] is None else r['actions_recovered']-(27-unknown) for r in o['rows']]
        if unknown==0:caption='All 27 actions supplied: a full-key control on the original failed R1 packets.'
        else:
            matches='; '.join(f"{lang}: unavailable" if v is None else f"{lang}: {v}/{unknown}" for lang,v in zip(('EN','FI'),learned))
            caption=f"{unknown} {'action' if unknown==1 else 'actions'} unknown; {o['supplied_action_bits']:.6f} nominal action bits supplied. Exact functional matches among unknown actions: {matches}."
        report += [caption,'',table(o['rows']),'']
    report += [unlock,'',
      'These oracle probes reused the already exposed R1 pilot ciphertexts and explicitly supplied action values. They diagnose sufficiency, earn no blind recovery/gate credit, and did not tune or change the frozen solver. If a later probe fails, no higher-unknown probe is started.', '',
      f"Nulls: {sum(r['complete'] for r in nullrows)} complete legal keys among {len(nullrows)} null runs; {sum(r['status']=='UNKNOWN' for r in nullrows)} capped/unknown, {sum(r['status']=='UNSAT' for r in nullrows)} exhaustively rejected under the supplied components. No readable null output was produced. The null channel preserves lengths, literal openings, exact prefix-tree forks and no adjacent doubles; it does not preserve all repeat-map relations or per-body histograms. All four are independently refuted at zero-based index 5 (the sixth output) using a letter-free reachable-site relaxation, so these are easy framing nulls, not a strong language-discrimination test. A cap would supply no evidence of null rejection.", '',
      '## Verification and limits', '',
      'Twelve full-key random controls pass through the production solver; four one-unknown-action tiny controls independently enumerate all 1,575 legal actions each (three SAT, one UNSAT), agreeing with search; one deliberately corrupted full-key packet is UNSAT. These controls enter the same compact receipt/validation/report path. Six full-size source cases decode exactly at R0. Every completed selected witness is checked by physical867, a separately written card-position encoder that does not use the solver or U table, and by unchanged decoder788 using inverse label locations. All source/key/input packets are regenerated by seed and compared with their sealed hashes. VALIDATION and REGENERATION retain each row.', '',
      'REPAIRS preserves the preplant Python-path and corpus-case repairs, the theory decimal correction, counters-only progress addition, and pre-probe distinct witness-filename repair. These do not change a solver branch, source seed, selected value, cap or grade. The initial failed corpus adapter produced zero plants. All historical inputs/results are untouched. Shared ledger/map/AGENTS/README files are not edited. There was no private fixture, game/save/login access, external research post/contact, package installation, unrelated-process intervention, system/power setting change, or event-log inspection.', '',
      'At least three unbuilt ideas, in proposed priority order; none is started here:', '',
      '1. Intersect forward and backward card-path domains across every occurrence before choosing an action mate. Validate on complete tiny action catalogues, then fresh N83 supplied-label controls.',
      '2. Learn reusable action-domain nogoods from outside-bank conflicts, so different plaintext prefix branches share failed partial matchings.',
      '3. Represent confined actions by sparse edge variables with global matching propagation and time-shared routing constraints, avoiding a full generic permutation CNF.',
      '4. Use a separately frozen public language prior to rank candidate prefixes only after an authorized next-rung design; measure its gain against identical no-language search and nulls.', '',
      'The wall is a measured reach limit for this solver under this source/key prior. It says nothing about whether I_ARC is the true cipher. The owner’s 98% plus certified-equivalence gate remains unchanged, and no actual-input run is authorized by these results.', '',
      'NEXT: Build bidirectional card-path domain propagation for fresh I_ARC plants with labels, bank and origin supplied, validated first against tiny exhaustive catalogues.',
    ]
    (ROOT/'notes/ARC_SOLVER_LADDER_20261102.md').write_text('\n'.join(report)+'\n')
    pending=[
      '# Step867 Tier1 handoff — lane2', '',
      'The full-key I_ARC control recovered every character in six synthetic English/Finnish cases, but the first unknown-action rung did not complete at full size. This measures the solver’s wall, changes no family weights, and gives no Eye-run or recovery-gate credit.', '',
      '|Step|Tier|Idea / scope|Result|Evidence|', '|---|---|---|---|---|',
      '|867|1|I_ARC N83/A27 full-key R0, two pilots plus four fresh plants|6/6 exact texts, exact independent re-encryption; two full-key nulls rejected|[Report](../ARC_SOLVER_LADDER_20261102.md)|',
      f"|867|1|I_ARC supplied labels/bank/origin, unknown actions, no LM|{label}; {totals['full_witnesses']}/2 witnesses at 600s/case; no family-weight change|[Receipts](../../results/arc_solver_ladder_20261102/FINAL.json)|",
      '|867|1|Same R1 at adapted N23/A11 and N41/A20; supplied-action sufficiency probes|See explicit censored timings and bits; no recovery-gate credit|[Report](../ARC_SOLVER_LADDER_20261102.md)|', '',
      unlock, '',
      'NEXT: Build bidirectional card-path domain propagation for fresh I_ARC plants with labels, bank and origin supplied, validated first against tiny exhaustive catalogues.',
    ]
    (ROOT/'notes/pending/step867_IDEAS_ROWS.md').write_text('\n'.join(pending)+'\n')
    # All search/controller jobs have exited before this command is launched.
    files=[filepin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    write(D/'GENERATED_MANIFEST.json',dict(files=files,count=len(files),bytes=sum(p['bytes'] for p in files),
          regeneration='See REPRODUCE.md; every filename belongs to step867',all_searches_exited=True))
    checkpoint('science_complete',label=label,bulk_files=len(files))

if __name__=='__main__':finish()
