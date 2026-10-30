"""Task-owned narrative and lane1 handoff, reconstructed from frozen receipts."""
from common725 import *
import statistics,sys
def delivery(pending=False):
    z=read(D/'SUMMARY.json');gate=z['gate'];null=read(D/'NULL_ROWS.json');cov=read(D/'COVERAGE.json');th=read(D/'THEORY.json');val=read(D/'VALIDATION.json');pilot=read(D/'TIMING_PILOT.json')['row']
    verdict=z['verdict'];s5=read(D/'STAGE5.json') if (D/'STAGE5.json').exists() else None
    lines=[
      '# Public-geometry WF exhaustive affine-key solver — step725, lane3',
      '',
      f"**{verdict}.** Readable planted source messages were recovered and independently re-encrypted; no unknown or Eye plaintext was sought. The Eye arrays were not read. This is a solver result with zero scoreboard weight and zero bits removed from the eyes.",
      '',
      'Start **2026-10-30 13:39:26 UTC**; three-hour measured-awake cap, conservatively charging wall time on the owner-described nonsleeping Mac. The last20minutes are reserved for delivery. Exact UTC stage checkpoints are in[CLOCK.jsonl](../results/wf_public_geometry_exhaustive_20261030/CLOCK.jsonl).',
      '',
      '## Frozen catalogue, machine and theory',
      '',
      'The40cells are BG, DG, SF, SL, WF, CG, RF, AP, NT and SP, each at dials00/01/10/11. All40 are nonempty. The actual constructor permits alphabet sizes**1–41**; the three-anchor family in545 has scope**3–41**. At42, anchor0 sends reader82 to reader0 and violates no-double; above42 readers are also out of range. RF uses identity/generator selectors and identity/generator/identity anchors. Every other cell uses generator/inverse later selectors. No model outside these40 is in the frozen main search.',
      '',
      'The unchanged constructor emits D(r_a), then updates Dprime=D o S o T_a, with S(x)=x+1 mod83 and r_a=2a. Every body resets to the original key state. The solver enumerates all6806 affine decks and makes a depth-first first-use selector search. Exact fixed-selector propagation checks all available reset frontiers before another guess; original body DFS order breaks branching ties. Alphabet size is inferred as1+the largest decoded index. Absent selectors below that maximum are independent free bits; unobserved larger-alphabet extensions are represented by the stated extension rule, not enumerated.',
      '',
      f"The published reset-prefix tree has**{th['opening_tree_edges']} unique edges**. A union bound over{th['nominal_tuple_upper_bound_all_sizes']:,} nominal tuples gives a uniform no-double tree-null expectation below**2^({th['uniform_tree_null_log2_expected_keys_upper_bound']:.3f})**; independent-body uniform nulls have the still smaller bound2^({th['independent_bodies_log2_bound']:.3f}). This bound is not transferred to structured K0 or protected-block nulls. The deliberately conservative accepted-null margin is zero. The independence-based forecast was{th['forecast_nodes']:,.0f} visits; the pilot actually took{pilot['nodes']:,}, about{pilot['nodes']/th['forecast_nodes']:.1f}times as many. Wrong-key reader events are strongly dependent in these public geometries; the forecast is not a runtime theorem.",
      '',
      'Completeness and soundness are proved in[THEORY.md](../results/wf_public_geometry_exhaustive_20261030/THEORY.md). For any consistent legal key, its affine root is enumerated and every true first-use selector child remains on the DFS; deterministic decoding and exact state updates therefore return it. Conversely each returned cube physically decodes all bodies. Free selectors were never used and cannot affect those states. Across cells, duplicate keys/maps are retained with their geometry labels. Within a cell, reset outputs identify the affine deck and83 anchor0 follow-ups expose every action, extending545’s distinguishability argument to this catalogue.',
      '',
      '## Controls before the pilot and gate',
      '',
      '**72 full accepted-key-set comparisons /5,145,336 enumerated tuples** pass: alphabets3–8 on WF11, BG00, RF11 and NT01, for planted, one-character-altered and uniform no-double packets. The independent brute consumer copies physical decks, scans readers and enumerates every selector tuple, without a trie or lazy selector inference. Independent Python geometry matches all3,280 serialized actions and checks all choices’ legality. Every returned control cube physically re-encrypts. Plants atA3/27/30/41 are found, with0/23/26/37 unvisited selectors free in the supplied short fixtures.',
      '',
      'Actual wrong-composition, reader+1, selector-fixed-early and no-reset consumers lose the planted key; the dropped-body consumer is rejected by the independent physical adapter. The real serialized finalizer and Markdown renderer pass all64 fault combinations covering the six ordered verdicts, and reject corrupted affine parameter, plaintext, selector, body count and output seal. The seal fixture initially expected a byte-identical renamed file to fail a content-addressed seal; that expectation was wrong. One logged logic fix mutates bytes before expecting rejection. No solver wrong-value or soundness fault occurred, and the repair allowance was not exhausted.',
      '',
      'Three excluded120-second development timing caps were preserved: body-first2,659,663,872nodes, level-first2,706,784,256nodes, and exact frontier propagation2,965,684,224nodes. Each correctly reported incomplete, with no gate credit. The final full-pipeline positive fixture supplies WF11 geometry and completes in about2seconds; it is a consumer control, not the blind gate. The fully blind frozen pilot below then measures the whole catalogue. The written Stage1 proof was finalized after initial Stage2 synthetic controls had begun; all proof, controls, sources, solver, adapters and protocol were committed before the excluded pilot or any fresh gate draw.',
      '',
      '## Frozen recovery gate',
      '',
      '[PROTOCOL.json](../results/wf_public_geometry_exhaustive_20261030/PROTOCOL.json) was committed before the timing pilot and every gate/coverage/null draw. The pilot is excluded: '+f"{pilot['correct_share']:.6%} minimum correctness over{pilot['key_cubes']}candidate cubes/{pilot['legal_keys']}legal completions,{pilot['process_seconds']:.6f}seconds,{pilot['nodes']:,}visits.",
      '',
      'The four fresh cases use unchanged WF11 key sampling and the completed632/644/661 TB3 over A+BE3 source used by703, with two English/two Finnish cases, nine pinned public books and the published1027-character framing. The solver receives only ciphertext and the40-cell catalogue; geometry, language and alphabet are not supplied. Each case has300seconds on one worker. All four outputs were serialized and SHA256-sealed before the evaluator opened answers. Every candidate is listed and independently certified; the success share is the **minimum over all candidates**, not a choice made using the answer. Thus this gate rule is at least as strict as selecting one recovered plaintext.',
      '',
      'The table gives compiled search seconds. Inclusive process times, used for the budget check, are 41.046698, 150.757153, 163.737121 and 77.750494 seconds, respectively.',
      '',
      (D/'TABLE.md').read_text().strip(),
      '',
      'Each nonidentical candidate belongs to the ciphertext-equivalence class by an explicit legal-key physical re-encryption of every body. Unused selectors are reported as free, so legal-completion counts can exceed candidate-cube counts. Explicit candidate key cubes and hashed references to decoded indices are in[ACCEPTED_KEYS.json](../results/wf_public_geometry_exhaustive_20261030/ACCEPTED_KEYS.json); the complete index texts remain in ignored generated storage. These are anonymous reader indices; the later Eye output could still require a monoalphabetic reading.',
      '',
      '## Nulls and blind coverage',
      '',
      '|Null type|Groups complete|Accepted key cubes|Readable|Process seconds total /median|Visited nodes|',
      '|---|---:|---:|---:|---:|---:|'
    ]
    for kind in ('K0','protected','uniform'):
        r=[q for q in null if q['kind']==kind]
        lines.append(f"|{kind}|{sum(q['complete'] for q in r)}/{len(r)}|{sum(q['key_cubes'] for q in r)}|{sum(q['readable'] for q in r)}|{sum(q['process_seconds'] for q in r):.6f} /{statistics.median(q['process_seconds'] for q in r):.6f}|{sum(q['nodes'] for q in r):,}|")
    lines += ['', 'K0 and protected-WF11 nulls share the same16 TB3 source trials, balanced8EN/8FI. Protected nulls use the inherited opening/block/histogram/no-double sampler, without a mixing claim. Uniform nulls have independent no-double bodies at the same lengths. The frozen simple pair score is only a report consumer; any accepted null would trigger NULL_ACCEPTS under the zero margin even below that score. No uniform bound is asserted for the structured null distributions.', '',
      f"Coverage is separate from the gate:39fresh other geometry cells, each searched blind over the complete40-cell menu with a precommitted10-second diagnostic cap. **{sum(q['complete'] for q in cov)}/39 complete,{sum(q['success'] for q in cov)}/39 meet the same recovery rule.** A coverage cap is UNKNOWN, not an exclusion or a soundness failure. The short coverage budget is explicit and earns no additional gate credit.", '',
      '|Planted geometry|Complete|Minimum correct share|Cubes|Seconds|Nodes|', '|---|---|---:|---:|---:|---:|']
    for q in cov:lines.append(f"|{q['geometry']}|{q['complete']}|{q['correct_share']:.4%}|{q['key_cubes']}|{q['process_seconds']:.6f}|{q['nodes']:,}|")
    lines += ['', '## Validation and later Eye protocol', '',
      'Every plant, including all K0/protected-null source parents, physically re-encrypts and decodes through the independent routine. All4gate and4coverage cases are truly regenerated from seeds and compare canonically with their original serialized packets. The gate JSON and Markdown are rebuilt in an empty directory. A separate-O1 build exactly recounts both total and per-cell visits, selector branches and accepted keys on two uniform null groups. [VALIDATION.json](../results/wf_public_geometry_exhaustive_20261030/VALIDATION.json) records these checks. The separation is by consumer process and input interface, not a claim of operating-system permissions preventing the owner account from opening answers.', '']
    if verdict=='GATE_PASS':lines.append('The gate authorizes one later actual-input run under the frozen settings; **no such run occurred here**. [FROZEN_EYE_PROTOCOL.json](../results/wf_public_geometry_exhaustive_20261030/FROZEN_EYE_PROTOCOL.json) specifies the standard messages.values.slice(1) loader, body order, published base5 reading and catalogue-domain digit convention audit. All720 position/global-digit conventions are audited; identity alone preserves the entire public domain0..82. The marginal-count proof and public documentation reference are in[PUBLIC_READING_PROOF.md](../results/wf_public_geometry_exhaustive_20261030/PUBLIC_READING_PROOF.md). NO_KEY would exclude only these public geometries with affine decks and common resets; it would not exclude arbitrary decks, wider dials or other cipher families.')
    else:lines.append('Stage4’s later Eye protocol is not authorized because the gate did not pass. No Eye run was performed or prepared as authorized.')
    lines += ['', '## Report-only Stage5', '']
    if s5:lines.append(s5['narrative'])
    else:lines.append('Not yet executed at this primary-result checkpoint. It is report-only and supplies no gate or Eye weight.')
    lines += ['', '## Scope and delivery receipts', '',
      'No Eye array, Eye-label receipt, target hash file, private fixture, historical answer, game/save/login, external post/contact, global install, power/event log, system setting or other-process intervention was used. A targeted dependency-code search incidentally displayed a hardcoded historical Eye digest; it was not used and no target was opened or hashed. This source-code exposure is recorded explicitly, rather than claiming that no digest was ever displayed. No running710/714/715/716/718/719/720 note or result was read.', '',
      'The sandbox rejected nice/setpriority, so the process could not lower its priority. One0.27-second compile briefly overlapped an owned development search; later computational builds/runs were serial. Development Python bytecode caches were task-owned and are moved beneath generated at closeout. The first artifact check caught a1,321,940-byte control log, but that freeze commit was made before its failure was inspected; a follow-up commit compacted it to9,058bytes and retained the original ignored bulk. History was preserved. These execution deviations do not change the sealed gate outputs or the conservative wall-time budgets.', '',
      'All new artifacts are task-owned. Bulk, copied public books, binaries, timing first attempts and caches are under ignored generated storage; compact hashes and exact commands are retained. Shared ledgers, map builders, AGENTS and other pending files were not edited. [REPRODUCE.md](../results/wf_public_geometry_exhaustive_20261030/REPRODUCE.md) supplies the regeneration route.', '',
      'NEXT: '+('Run the single frozen Eye catalogue search specified by FROZEN_EYE_PROTOCOL.json in a new lane 3 task.' if verdict=='GATE_PASS' else 'Develop an exact NT01 selector constraint solver on fresh synthetic packets to remove the dominant exhaustive-search bottleneck.'), '']
    (ROOT/'notes/WF_PUBLIC_GEOMETRY_EXHAUSTIVE_20261030.md').write_text('\n'.join(lines))
    if pending:
        nxt=lines[-2]
        text=f"The public-geometry exhaustive solver returned {verdict}, with {z['successes']}/4 planted recovery successes and {z['nulls']['accepted_keys']} accepted null keys across 48 groups. The Eye arrays were not read; this is a zero-weight solver result and all coverage caps remain UNKNOWN.\n\n"
        text+='|Tier|Step|Idea /test|Result|Evidence|\n|---|---|---|---|---|\n'
        text+=f"|1|725|Exhaustive affine-deck / first-use selector search over 40 public WF geometries, alphabets 1–41|{verdict}; 72 complete brute comparisons / 5,145,336 tuples; {z['successes']}/4 gate; 0 Eye bits|[report](../WF_PUBLIC_GEOMETRY_EXHAUSTIVE_20261030.md)|\n"
        if s5:text+='|1|725-R|Wider WF dials and arbitrary-deck lazy search|Report-only; no gate or Eye weight|Same report, Stage5 receipts|\n'
        text+='\n'+nxt+'\n';p=ROOT/'notes/pending/step725_IDEAS_ROWS.md';p.parent.mkdir(exist_ok=True);p.write_text(text)
if __name__=='__main__':delivery('--pending' in sys.argv)
