"""Post-analysis documentation and ledger integration; no new statistical selection."""
import sys
sys.dont_write_bytecode=True
import json, hashlib, re
from pathlib import Path
import run as B
NEXT='Separate shared continuation text from inserted-copy effects on C6 using fresh m8/m16 ablations.'
def f(x):return 'missing' if x is None else f'{x:.9g}'
def interval(d):return '['+', '.join(f(x) for x in d['central95'])+']' if d['central95'] else 'missing'
def cell(d):return f(d['median'])+' '+interval(d)
def eye(d):return ('inside' if d['Eye']['inside'] else 'outside')+'; rank '+f(d['Eye']['add_one_two_sided'])
def checks():
    p=B.verify();B.clock('Stage4 supplementary recorded-key audit before')
    rows=B.load(B.GEN/'pilot_m8_packets.jsonl')+B.load(B.GEN/'main_m8_packets.jsonl')+B.load(B.GEN/'main_m16_packets.jsonl')
    paired={};characters=0;source_pairs=0;arm1_trees=0;S2missing={}
    for r in rows:
        for k,h in zip(r['keys'],r['key_hashes']):
            assert hashlib.sha256(json.dumps(k,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()==h
        for i,(pt,ct) in enumerate(zip(r['pt'],r['S'])):
            key=r['keys'][i if r['arm']=='A1' else 0];deck=list(key['deck']);out=[];decoded=[]
            assert key['family']=='near_class'
            for t,(a,y) in enumerate(zip(pt,ct)):
                if r['arm']=='A3' and t==p['open'][i]:deck=list(r['reset_decks'][i])
                bank=[deck[s] for s in key['read']];assert len(set(bank))==len(bank)
                out.append(bank[a]);decoded.append(bank.index(y))
                deck=[deck[u] for u in key['actions'][a]]
            assert out==ct and decoded==pt;characters+=len(pt)
        paired.setdefault((r['stage'],r['m'],r['trial']),{})[r['arm']]=r
        if r['arm']=='A1':arm1_trees+=r['opening_tree_exact']
        if r['values']['S2'] is None:S2missing[r['stage']+'_A1']=S2missing.get(r['stage']+'_A1',0)+1
    for arms in paired.values():
        if 'A0' not in arms:continue
        a0=arms['A0']
        for a in ['A1','A3']:assert arms[a]['pt']==a0['pt']
        for a in ['A2','A3']:assert arms[a]['keys']==a0['keys']
        for i,o in enumerate(p['open']):assert arms['A2']['pt'][i][:o+1]==a0['pt'][i][:o+1]
        source_pairs+=1
    files=set()
    for q in B.GEN.glob('*.IO.json'):files.update(json.loads(q.read_text())['files'])
    external=[B.pin(x) for x in sorted(files) if not Path(x).is_relative_to(B.GEN)]
    B.save('PROVENANCE.json',dict(actual_worker_inputs=external,read_only_lane2_inputs=[x for x in p['pins'] if x['path'].startswith(str(B.LANE2))],Eye_arrays_or_maps_read=False,
      initial_discovery_exception='The initial rg --files used narrow filename globs over notes/scripts/results before switching to exact paths. That filename-only inventory was broader than the exact-path rule; no result contents, raw/truth/scratch files or private fixture were searched by it. Every later research read was exact-path allowlisted.',
      scope='Runtime worker inputs come only from exact task-owned IO receipts and frozen allowlists; initial filename-only discovery exception is explicit above.'))
    B.save('RECORDED_KEY_AUDIT.json',dict(verdict='PASS',independent_python_physical_roundtrip_packets=len(rows),characters=characters,same_A0_A1_A3_plaintext_trials=source_pairs,same_A0_A2_A3_key_trials=source_pairs,A2_prefix_through_fork_exact=True,A1_ciphertext_exact_trees=arm1_trees,A1_missing_S2=S2missing,key_hashes_exact=True,definition='Independent direct read-bank and pullback-deck loops, including replacement exactly at recorded divergence; uses no JS codec. This is a verification audit, not a new cohort or endpoint.'))
    B.clock('Stage4 supplementary recorded-key audit checkpoint')
def report():
    B.verify();B.clock('Stage5 report before')
    p=B.read('PROTOCOL.json');ref=B.read('M_REFERENCE.json');pilot=B.read('PILOT.json');main=B.read('MAIN.json');v=B.read('VALIDATION.json');a=B.read('RECORDED_KEY_AUDIT.json')
    text=f'''# C6 cause and finite-m check — October 29, 2026

The predeclared synthetic reading is **BOTH**: replacing shared continuation text/copies and replacing carried deck states each collapse m8 cross-message label-count reinforcement. The m16 descriptive comparison agrees. The published Eye C6, **32.5091324**, is above the m16/m24/m32 central95% intervals, although its published S2=66 is inside all three. No readable Eye text appeared, and no Eye array was read, hashed, fitted or recomputed.

## Freeze, scope and wrappers

Owner/orchestrator step96, lane1, Tier1. Start **{p['start_utc']}**, frozen **{p['frozen_utc']}**, hard cap10,800 measured awake seconds including closeout. [Protocol](../results/c6_cause_20261029/PROTOCOL.json) SHA-256 **`{(B.OUT/'PROTOCOL.sha256').read_text().strip()}`** was sealed before new plants. [Clock](../results/c6_cause_20261029/CLOCK.jsonl) uses the greater of elapsed UTC and monotonic elapsed plus setup on the owner-declared never-sleep Mac, checking before/checkpointing after each stage. One Python controller and one awaited single-thread Node child at most; all numerical/UV pools1, no subagents or remaining helpers.

The C6 definition and mask are byte-identical to step93: `{p['C6']}`. The imported step93 floating-point loop is unedited. Zero-based c1 bodies discard t<24,24,24,5,9,5,20,20,20, retaining876 positions, including the first fork. b is the unchanged card-v2 Pearson statistic. S2 imports the unchanged step90/88 code: same-label returns in32 positions strictly after the first mismatch, only pairs with a nonempty shared prefix. Only the supplied published Eye C6 and S2 constants enter comparisons; no new Eye statistic is authorized or calculated.

| Arm | Frozen intervention |
| --- | --- |
| A0 | One m-deck key shared across all nine normal sampler messages. |
| A1 | Identical A0 plaintext; nine independently seeded keys. Ciphertext openings cease to be identical. Only ciphertext opening-tree validation is relaxed. |
| A2 | Shared A0 key and exact shared-opening plaintext, retaining each required distinct fork character. After it, independent distinct offsets in the same trial book supply each suffix with the baseline12% substitutions. No inserted copies. |
| A3 | Identical A0 plaintext/key. Before emitting zero-based open[i], replace that message's deck by a recorded independent uniform random permutation. Both segments use the unchanged codec. |

Raw random resets can create a double across the boundary or accidentally equal fork labels. A3 therefore proposes nine independent decks and rejects only these structural violations, never C6/b/S2 outcomes. Accepted deck independence is conditional on these structural requirements; this limitation was frozen. Across384 A3 packets, {v['reset_proposal_counts']['total']} whole-deck proposals were needed, maximum{v['reset_proposal_counts']['maximum']}. The opening tree stays exact in A0/A2/A3, and every arm has zero adjacent doubles. These wrappers do not edit any frozen sampler, key factory or codec.

All new trials/key namespaces are rooted at96,000,000, disjoint from steps76–95; saved step92/93 packets remain historical references. Each fresh cell is independently balanced half EN/half FI over all nine books. A0/A2/A3 share key and baseline source within a trial; A1 uses distinct per-message key seeds. Pilot/main are disjoint; no score-selected replacement. [Provenance](../results/c6_cause_20261029/PROVENANCE.json) lists exact inputs and read-only lane2 paths. No m12/m20, nonuniform-m cohort, closure count or step94/95 research input is run.

## Oracles and saved references

**PASS8/8 exact unrounded C6**: four step93 m8 and four full packets, after the complete main file authenticates against its manifest (2,252,820 bytes, SHA `2d322173ec78975fa000018b6df8f5c864f52bd8346c17607bad1e6e62466b7d`). Any mismatch would have stopped the run. [Oracles](../results/c6_cause_20261029/ORACLES.json).

Step92's default source **equals step93**: Q.source(A) calls totalEye(trial,.6), the duplicate sampler functions match after comments/whitespace, and complete arrays agree on all1,024 saved packets. Key/source hashes and ciphertext replay are exact. The lane2 packet file authenticates at20,623,953 bytes, SHA `3b657c2538b05c2bc92653a359d8cfa67afd27883b0e269c55128b9b2a6f5edf`. Its recipe and manifests are read-only and pinned. No missing-input regeneration, fallback or extra128 m16 cohort is needed.

All medians average the middle pair. Central95% is inclusive one-based ranks7/250 for256,5/188 for192,4/125 for128 and2/63 for64. The Eye rank is min(1,2min((1+#≤Eye)/(n+1),(1+#≥Eye)/(n+1))); containment is a separate descriptive comparison.

| Saved law / n | C6 median [central95%] | Published Eye C6 | C6 two-sided rank | S2 median [central95%] | Published S2 | Spearman(C6,S2) |
| --- | --- | --- | --- | --- | --- | --- |
'''
    for m,c in ref['cohorts'].items():
        text+='| '+' | '.join([m+' /256',cell(c['C6']),'inside' if c['C6']['Eye']['inside'] else 'outside',f(c['C6']['Eye']['add_one_two_sided']),cell(c['S2']),'inside' if c['S2']['Eye']['inside'] else 'outside',f(c['Spearman_C6_S2'])])+' |\n'
    text+='''
None of these correlations exceeds the frozen |rho|>.6 redundancy threshold. C6 does not largely repeat S2 under these source/key priors; this does not prove statistical independence or furnish new held-out Eye evidence. The m16 whole-card/S2 fit from step92 thus does not imply C6 containment. Historical card verdicts are preserved. [M_REFERENCE.json](../results/c6_cause_20261029/M_REFERENCE.json).

## Binding pilot

64 m8 packets per arm,32EN/32FI. Tests use one-sided asymptotic Mann–Whitney for lower C6 than A0, with continuity/tie correction and Holm over all three contrasts. The positive control is the fixed saved step93 pilot full64, not a selected subsample of full256.

| Arm | C6 median [central95%] | raw lower-tail p | Holm p |
| --- | --- | --- | --- |
'''
    for arm,c in pilot['cohorts'].items():
        z=pilot['contrasts'].get(arm);text+='| '+' | '.join([arm,cell(c['C6']),f(z['p']) if z else '—',f(z['holm_p']) if z else '—'])+' |\n'
    text+=f"\n**PROCEED**: at least one adjusted p<.01, and full64 versus A0 positive-control p={f(pilot['positive_control']['p'])}<.01. No gate condition was relaxed. [Pilot](../results/c6_cause_20261029/PILOT.json).\n\n## Fresh main: m8\n\n192 per arm,96EN/96FI. Each table cell gives median [inclusive central95%].\n\n| Arm | C6 | Published C6 verdict / rank | b | S2 | Published S2 verdict / rank |\n| --- | --- | --- | --- | --- | --- |\n"
    for arm,c in main['m8']['cohorts'].items():text+='| '+' | '.join([arm,cell(c['C6']),eye(c['C6']),cell(c['b']),cell(c['S2']),eye(c['S2'])])+' |\n'
    x=main['m8']['interpretation']
    text+=f'''
A1 S2 is missing in{a['A1_missing_S2']['main_A1']}/192 packets because no pair has a nonempty ciphertext prefix; the displayed S2 distribution uses only72 eligible packets, with its own endpoint ranks. No missing value is treated as zero. A1 is descriptive and its S2 is not directly comparable to the full-opening arms.

The frozen baseline-to-full C6 gap is{f(x['gap'])}, from A0{f(x['baseline_median'])} minus the fixed step93 main full256 median{f(x['fixed_full_median'])}. Collapse needs a fall of at least{f(x['required_fall'])} and Holm p<.01. Main Holm conservatively covers all three m8 contrasts, including descriptive A1; A1 never selects the reading.

| Contrast vs A0 | C6 median fall | raw p | Holm p | Collapse used in reading |
| --- | --- | --- | --- | --- |
'''
    for arm,z in main['m8']['contrasts'].items():text+='| '+' | '.join([arm,f(x['falls'][arm]),f(z['p']),f(z['holm_p']),'descriptive only' if arm=='A1' else str(x['collapses'][arm])])+' |\n'
    text+='\n**Predeclared reading: BOTH.** Shared continuation/copy structure and a common carried deck each matter under these interventions. This is a result about the frozen synthetic model; it does not establish the Eye’s generating mechanism, partition the effect additively, or distinguish shared background text from explicit inserted copies. A3 also disrupts cross-message label alignment, so its result alone would not identify slow mixing as the unique cause.\n\n## m16 descriptive main\n\nA0 is the authenticated step92 reference256; A2/A3 are fresh128 each,64EN/64FI. A0 and interventions are unpaired, using the same proven source setting.\n\n| Arm | C6 | Published C6 verdict / rank | b | S2 | Published S2 verdict / rank |\n| --- | --- | --- | --- | --- | --- |\n'
    for arm,c in main['m16']['cohorts'].items():text+='| '+' | '.join([arm,cell(c['C6']),eye(c['C6']),cell(c['b']),cell(c['S2']),eye(c['S2'])])+' |\n'
    x=main['m16']['interpretation']
    text+=f"\nThe m16 gap versus the same fixed full comparator is{f(x['gap'])}; its50% threshold is{f(x['required_fall'])}. A2 falls{f(x['falls']['A2'])}, Holm p={f(main['m16']['contrasts']['A2']['holm_p'])}; A3 falls{f(x['falls']['A3'])}, Holm p={f(main['m16']['contrasts']['A3']['holm_p'])}. Both collapse, so the descriptive **BOTH** reading agrees with m8. The m16 correction family is its two descriptive contrasts. [Main](../results/c6_cause_20261029/MAIN.json) includes all scalars, ranks, correlations and tests.\n"
    text+=f'''
## Validation, preservation and delivery

**PASS**: all1,280 fresh packets /1,314,560 characters round-trip under their recorded keys/reset decks; all1,024 saved finite-m references /1,051,648 characters also replay exactly. Every packet has zero adjacent doubles; all plaintext trees and all required ciphertext trees are exact. All cells balance languages and contain all nine books. A0/A1/A3 plaintext identity, A0/A2/A3 key identity, distinct A1 keys, A2 fork-prefix preservation and distinct offsets, and all recorded reset permutations are checked. A separate Python physical read-bank/deck implementation independently encrypts and decodes every fresh packet, including reset boundaries. [Recorded-key audit](../results/c6_cause_20261029/RECORDED_KEY_AUDIT.json).

Twenty seeded-random fresh packets reproduce C6/b with maximum absolute error{f(v['independent_C6_b_max_absolute_error'])}; S2 and its opportunities agree exactly. Sixteen whole packets regenerate byte-for-byte ({v['byte_replay']['bytes']:,} bytes; SHA `{v['byte_replay']['sha256']}`). [Validation](../results/c6_cause_20261029/VALIDATION.json). All frozen code/source/card/sampler/historical pins remain unchanged. All fresh data, temp and caches stay in this repository's ignored generated directory, with a compact [manifest](../results/c6_cause_20261029/GENERATED_MANIFEST.json) and [reproduction recipe](../results/c6_cause_20261029/REPRODUCE.md).

Lane1 fetched origin/main at start and before delivery. Handoffs present at delivery are folded into IDEAS and the existing research-map node, then deleted; [housekeeping](../results/c6_cause_20261029/HOUSEKEEPING.json) lists exact fragments, hashes and row counts. No Completed section is added to AGENTS.md. Map build/tests and the staged artifact-budget check are recorded in CHECKS.json.

The initial filename-only `rg --files` discovery included narrow globs over results, broader than the exact-path input rule. It did not search result contents, raw/truth/scratch files, private fixtures or Eye arrays. All later research reads used exact allowlisted paths; the exception is retained in provenance and does not affect the synthetic cohorts.

No unknown-key recovery or new Eye computation, readable Eye text, cipher SIGNAL, Tier2 promotion or recovery-gate credit is claimed. The98%-plus-proven-equivalence gate is unchanged. No private fixture/historical plaintext answer, scratch search, game/save/login, package install/global software, contact, external research post, other-process intervention, system/power setting or event-log access occurs. Other clones are read-only, and neither step94 nor step95 research directory is touched.

NEXT: {NEXT}
'''
    # Keep compact numeric receipts readable in the prose report.
    for old,new in {
      'cap10,800':'cap 10,800','retaining876':'retaining 876','in32 positions':'in 32 positions',
      'baseline12%':'baseline 12%','Across384':'Across 384','maximum4':'maximum 4',
      'at96,000,000':'at 96,000,000','all1,024':'all 1,024','at20,623,953':'at 20,623,953',
      'extra128':'extra 128','for256':'for 256','for192':'for 192','for128':'for 128','for64':'for 64',
      '32EN/32FI':'32 EN/32 FI','full64':'full 64','full256':'full 256','over all three':'over all three',
      '96EN/96FI':'96 EN/96 FI','in120/192':'in 120/192','only72':'only 72',
      'is13.6438356':'is 13.6438356','A012.706621':'A0 12.706621','median-0.937214612':'median −0.937214612',
      'least6.82191781':'least 6.82191781','reference256':'reference 256','fresh128':'fresh 128',
      '64EN/64FI':'64 EN/64 FI','is3.31621005':'is 3.31621005','its50%':'its 50%',
      'is1.65810502':'is 1.65810502','falls4.45319635':'falls 4.45319635','falls3.22146119':'falls 3.22146119',
      'all1,280':'all 1,280','error1.29674049e-13':'error 1.29674049e-13',
      'The98%':'The 98%','central95%':'central 95%','steps76–95':'steps 76–95',
      'PASS8/8':'PASS 8/8',
    }.items():text=text.replace(old,new)
    (B.ROOT/'notes/C6_CAUSE_20261029.md').write_text(text)
    recipe=f'''# Reproduce step96 C6 cause and finite-m check

Use a separate checkout of the delivered commit and preserve the protocol SHA `{(B.OUT/'PROTOCOL.sha256').read_text().strip()}` and every historical pin. Python3.12 with NumPy/SciPy and Node are sufficient; no install/download occurred. `run.py freeze` is the original pre-plant freeze and is not rerun over delivered receipts. For replay in another checkout, explicitly document root relocation and retain the same code/source/recipe hashes; do not overwrite delivered packets or receipts. Timing constants identify the original run, not portable future wall times.

Inputs are exact allowlisted paths in PROTOCOL. The historical main/pilot step93 files are in lane1, and step92 main_packets.jsonl is read from `/Users/vycdev/code/NoitaEyePuzzle-lane2/results/finite_m_card_s2_20261029/generated/` read-only; hash and size must match the committed manifests. The9 public source books must match pins. No Eye array/map or private/historical plaintext answer is needed or permitted. Missing old packets must follow the frozen fallback recipe; this run required no fallback.

Starting with empty task-owned generated storage, retain only the protocol/hash and fresh clock anchor, then run sequentially from repository root (original Mac commands):

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/c6_cause_20261029/run.py oracles
/Users/vycdev/eyeloop/venv/bin/python -B results/c6_cause_20261029/run.py references
/Users/vycdev/eyeloop/venv/bin/python -B results/c6_cause_20261029/run.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B results/c6_cause_20261029/run.py main
/Users/vycdev/eyeloop/venv/bin/python -B results/c6_cause_20261029/run.py validate
/Users/vycdev/eyeloop/venv/bin/python -B results/c6_cause_20261029/deliver.py checks
/Users/vycdev/eyeloop/venv/bin/python -B results/c6_cause_20261029/deliver.py report
/Users/vycdev/eyeloop/venv/bin/python -B results/c6_cause_20261029/run.py manifest
```

Oracle mismatch stops everything. Main runs only when PILOT.pass_gate is true; otherwise report `too weak to tell` and skip main. Node packet files use exclusive-create and never replace previous packets. Generator/codec/source code and the step93 C6 implementation remain unedited. The pilot256 packets, main m8 768 and main m16 256 are fresh and disjoint; saved m16 A0 is historical256. `balanced()` independently selects half EN and half FI for each cell, interleaving them, over all9books. A1 uses nine seeds per trial. A3 records accepted uniform reset decks and structural-only rejection counts. A2 uses distinct same-book offsets and independent12% substitutions after the required fork character.

Twenty independent checks and16 byte replays use seed2026102996. Median, endpoint ranks, published constants, add-one ranks, pilot Holm3 gate, fixed full64 positive control, m8 Holm3 collapse reading and descriptive m16 Holm2 reading are frozen. A1 S2 may be missing under the unchanged nonempty-prefix eligibility rule; it is never imputed. No closure/detector fit or additional Eye computation is called. `worker.cjs` has a read guard and writes exact IO receipts; PROVENANCE lists those names and hashes.

One Python controller plus one awaited `node --single-threaded --v8-pool-size=1`; numeric/UV pools1. TMPDIR, cache and bulk all live under this task's generated subtree. No writes to another clone, no step94/95 cohorts. The manifest commits exact SHA/size values for bulk jobs/packets/logs; runtime logs/timings may vary. Preserve frozen settings and every output field for byte replay.

`deliver.py ledger` is a lane1 delivery operation, not a research replay command: it folds only present pending fragments, deletes them after embedding, and updates the existing fingerprint-catalogue map node. Do not rerun it into a historical ledger. Required delivery checks:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/build_research_map.py
node tests/test_research_map.cjs
/Users/vycdev/eyeloop/venv/bin/python -B scripts/check_artifact_budget.py
```

For a later-date replay, run the stages through this clock-only launcher in the separate checkout, so the historical constant in frozen run.py does not charge elapsed days. Preserve original compact receipts elsewhere in that checkout for comparison, start with empty task-owned generated storage, and create tmp/cache/logs there. The launcher changes only the in-memory timing origin and that replay copy's clock receipt; all research code and protocol pins stay byte-identical:

```python
import sys, time, datetime as dt
sys.path.insert(0, 'results/c6_cause_20261029')
import run as R
R.START = dt.datetime.now(dt.timezone.utc)
for name in ('tmp', 'cache', 'logs'):
    (R.GEN / name).mkdir(parents=True, exist_ok=True)
R.save('CLOCK_BASE.json', dict(start_utc=R.START.isoformat(), initial_seconds=0,
                             monotonic_ns=time.monotonic_ns(), rule='fresh replay clock'))
(R.OUT / 'CLOCK.jsonl').write_text('')
R.oracles()
R.references()
R.pilot()
if R.read('PILOT.json')['pass_gate']:
    R.main()
R.validate()
R.manifest()
```

The artifact check must follow staging; stage only compact owned receipts/scripts/report/ledger/map and pending deletions, never ignored generated data. Fetch origin/main at start and again before delivery; push origin main, pulling with rebase on rejection. Keep all git work charged to the same cap.
'''
    (B.OUT/'REPRODUCE.md').write_text(recipe);B.clock('Stage5 report checkpoint')
def ledger():
    B.verify();B.clock('Stage5 ledger before');h=B.read('HOUSEKEEPING.json') if (B.OUT/'HOUSEKEEPING.json').exists() else dict(folded=[],folded_rows=0)
    blocks=[];deletions=[]
    for path in sorted((B.ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        content=path.read_text();rows=[x for x in content.splitlines() if x.startswith('|')];count=max(0,len(rows)-2)
        h['folded'].append(dict(**B.pin(path),table_rows=count));h['folded_rows']+=count
        content=content.replace('../../results/','../results/');content=re.sub(r'\]\(\.\./([A-Z][A-Z0-9_]+\.md)\)',r'](\1)',content)
        blocks.append(content);deletions.append(path)
    h.update(owner='lane1',origin_start='bc14cbde',origin_integrated_before_delivery=B.subprocess.check_output(['git','rev-parse','origin/main'],cwd=B.ROOT,text=True).strip(),AGENTS_unchanged=True,new_Tier1_rows=6)
    B.save('HOUSEKEEPING.json',h)
    path=B.ROOT/'notes/IDEAS.md';old=path.read_text()
    if '## C6 cause and finite-m check — October 29, 2026' not in old:
        summary='''On October 29, 2026, we tested why artificial messages can reinforce one another’s symbol counts after their shared beginnings.
Both independent continuation text and independently reset card decks removed most of that reinforcement, and the same reading held for two shuffle strengths.
The published Eye count measure fell outside all three saved references with stronger shuffling, even though its short-range return count fit them.
All replay and decoding checks passed, no new calculation was made on the Eye messages, and no readable Eye text appeared.
We incorporated the available lane handoffs, and the next useful test is to separate shared background text from deliberately inserted copies.
'''
        section='''## C6 cause and finite-m check — October 29, 2026

Owner/orchestrator Tier1, step96/lane1. [Report](C6_CAUSE_20261029.md); [protocol](../results/c6_cause_20261029/PROTOCOL.json). Synthetic-only ablations, published Eye C6/S2 constants only; no Eye read/hash/computation, fitted key, readable Eye text, SIGNAL, Tier2 or recovery credit.

| Date / tier / ID | Hypothesis and expected observation | Test | Result and numerical receipt | Limits |
| --- | --- | --- | --- | --- |
| 2026-10-29 / Tier1 / C6-oracles | Frozen C6 reproduces saved controls and both sources agree. | Authenticate complete step93/92 files;8 exact C6 checks;1024 full source/key/cipher replays. | NOTHING / PASS8/8 exact unrounded C6; step92 default equals step93; no extra m16 baseline needed. | Other clone read-only; no new Eye computation. |
| 2026-10-29 / Tier1 / C6-m-reference | Finite-m references contain published Eye C6 and add information beyond S2. | Saved256 per m, inclusive7/250 and add-one two-sided ranks. | UNCLEAR / m16[-19.4132,28.5297],rank.0389105; m24[-18.4658,25.1187],.0155642; m32[-21.4977,25.8767],.0466926: C6 outside all3; S2 inside all3. | Spearman C6–S2 .002067/.098621/.007556; source-conditional, historical card verdict unchanged. |
| 2026-10-29 / Tier1 / C6-pilot | Ablations have enough power to distinguish lower C6. |64 m8/arm,32EN32FI,one-sided MW Holm3; fixed full64 positive control. | NOTHING / PASS: Holm A1=1.98331e-8,A2=2.06363e-9,A3=2.78093e-11; full p4.72987e-9. | Binding gate, no relaxed threshold or outcome-selected replacement. |
| 2026-10-29 / Tier1 / C6-m8-cause | Shared text and carried deck state cause the synthetic covariance excess. | Fresh192/arm; collapse≥half13.6438 baseline/full gap plus Holm p<.01. | UNCLEAR / BOTH: A0/A1/A2/A3 medians12.7066/-.368721/-1.60046/-1.41096; A2/A3 Holm3.54750e-21/1.12154e-20. | Wrapper-conditional mechanism; A2 changes continuation plus copies; A3 disrupts label alignment. A1 descriptive only,120/192 S2 missing. |
| 2026-10-29 / Tier1 / C6-m16-cause | m16 shows the same descriptive causal reading. | Saved256 A0 versus fresh128 A2/128 A3,halfEN/FI. | UNCLEAR / BOTH agrees: C6 medians2.379/-2.07420/-.842466; Holm.00104921/.00213751; S2 medians102/48/47,66 inside all3. | Unpaired historical A0,descriptive; Eye C6 outside all3. |
| 2026-10-29 / Tier1 / C6-validation | Recorded keys/reset decks and statistics reproduce exactly. |1280 fresh supplied-key packets,1024 saved replays,20 NumPy checks,16 complete byte replays; independent Python physical audit of all fresh. | NOTHING / PASS1,314,560 fresh chars,zero doubles; max1.29674e-13;500084 replay bytes exact;478 proposals/384 reset packets,max4. | A1 ciphertext-tree exception only; conditional structural reset rejection frozen. |

NEXT: '''+NEXT+'\n'
        path.write_text(summary+'\n'+section+'\n## Integrated lane handoffs for step96\n\n'+'\n\n'.join(blocks)+'\n\n## Previous daily summary and ledger\n\n'+old)
    elif blocks:
        marker='\n\n## Previous daily summary and ledger\n\n'
        path.write_text(old.replace(marker,'\n\n'+'\n\n'.join(blocks)+marker,1))
    mp=B.ROOT/'data/research-map.json';data=json.loads(mp.read_text());node=next(n for n in data['nodes'] if n['id']=='fingerprint-catalogue')
    if not any(e['path']=='notes/C6_CAUSE_20261029.md' for e in node['evidence']):
        node['description']+=' Step96 freezes C6 source/key/state wrappers and replays finite-m references, with no new Eye computation.'
        node['observed']+=' Step96:8exactC6oracles;step92/93sources identical. Saved256/m C6 intervals m16[-19.4132,28.5297],m24[-18.4658,25.1187],m32[-21.4977,25.8767] exclude published32.5091324, ranks.0389105/.0155642/.0466926;Spearman(C6,S2).002067/.098621/.007556. Powered64/arm pilot;fresh192/arm m8 C6 medians12.7066/-.368721/-1.60046/-1.41096 forA0/A1/A2/A3;BOTH collapse. m16 saved256/fresh128+128 medians2.379/-2.0742/-.842466 alsoBOTH. All1280fresh/1024saved replay;20independentstats,16byte replays pass.'
        node['limits']+=' Step96 BOTH is conditional on wrappers and source/key priors, not the Eye mechanism: A2 removes common continuation and inserted copies together; A3 changes cross-message label alignment and is conditioned on exact tree/no doubles. A1S2missing120/192,not imputed. C6 is algebraically coupled to b, correlations do not establish independence;no newEye/readabletext/keyfit/gatecredit/SIGNAL/Tier2.'
        node['next']=NEXT
        node['evidence'].append(dict(path='notes/C6_CAUSE_20261029.md',label='Step96 synthetic C6 cause and finite-m reference check'))
    # Integrate completed handoff scope into the existing node; no new calibration node.
    for item in h['folded']:
        if 'step94_' in item['path'] and not any(e['path']=='notes/FINITE_M_REFINE_20261029.md' for e in node['evidence']):
            node['observed']+=' Step94 handoff:uniform m12/m16/m20 fitting band empty;frequency variantsN1/N2fit but do not beatm16 under frozen rule. S2medians152/103/81/96/126;b tails15/6/3/10/9of256;no newEye.'
            node['limits']+=' Step94 source/book-sensitive compatibility:four leave-book-out m16 flips;nonuniform fits are not parameter/cipher identification.'
            node['evidence'].append(dict(path='notes/FINITE_M_REFINE_20261029.md',label='Step94 folded finite-m refinement handoff'))
        if 'step95_' in item['path'] and not any(e['path']=='notes/MARATHON9_20261029.md' for e in node['evidence']):
            # Only link a report that actually exists; preserve the exact handoff in IDEAS.
            report=B.ROOT/'notes/MARATHON9_20261029.md'
            if report.exists():node['evidence'].append(dict(path='notes/MARATHON9_20261029.md',label='Step95 folded marathon handoff'))
        if 'step97_' in item['path'] and not any(e['path']=='notes/B_S2_SOURCE_SWEEP_20261029.md' for e in node['evidence']):
            node['observed']+=' Step97 handoff:4672synthetic packets,20independentaudits,8freshbyte replays pass;TENSION ROBUST source-law reading. No tested B/C/D/E cell fully fits the frozen card/S2 rule;independent-continuation C lowersS2 to14-16,while maximum-agreement E raises it to193-491 across the four handed-off strengths.'
            node['limits']+=' Step97 results are integrated documentation only in step96: no new m12/m20 cohort or Eye computation is run by lane1;source-conditional tension is not a universal exclusion or parameter estimate.'
            node['evidence'].append(dict(path='notes/B_S2_SOURCE_SWEEP_20261029.md',label='Step97 source-law sweep handoff received at delivery'))
    mp.write_text(json.dumps(data,indent=2)+'\n')
    for path in deletions:path.unlink()
    B.clock('Stage5 ledger checkpoint',folded_rows=h['folded_rows'],fragments=len(h['folded']))
if __name__=='__main__':{'checks':checks,'report':report,'ledger':ledger}[sys.argv[1]]()
