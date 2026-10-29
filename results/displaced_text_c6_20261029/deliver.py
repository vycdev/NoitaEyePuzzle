"""Post-stop verification, report and lane1 housekeeping. Never creates plants."""
import sys
sys.dont_write_bytecode=True
import hashlib,json,re,posixpath,subprocess
from pathlib import Path
import run as R
NEXT='Test delayed, position-aligned shared continuations beginning after all 32-position return windows on fresh m8 synthetic packets, with a binding power pilot.'
def f(x):return 'missing' if x is None else f'{x:.9g}'
def interval(d):return '['+', '.join(f(x) for x in d['central95'])+']'
def cell(d):return f(d['median'])+' '+interval(d)
def eye(d):return ('inside' if d['Eye']['inside'] else 'outside')+' / '+f(d['Eye']['rank'])
def audit():
    R.verify();R.clock('supplementary saved-score audit before');measured=R.load(R.GEN/'saved_references_packets.jsonl');auth=[];counts={}
    for m in (8,12,16,20):
        for a in 'BCDE':
            path=R.LANE2/f'results/b_s2_source_sweep_20261029/generated/main_m{m}_{a}_scores.jsonl';man=R.ROOT/'results/b_s2_source_sweep_20261029/GENERATED_MANIFEST.json';z=R.authenticated(path,man);assert z['status']=='PASS';auth.append(z)
            scored=R.load(path);got={r['trial']:r['values'] for r in measured if r['id']==f'97_m{m}_{a}'};assert len(scored)==len(got)==256
            for s in scored:
                for k in ('b','S2','drop_E1W1'):assert got[s['trial']][k]==s[k],(m,a,k)
            counts[f'm{m}_{a}']=len(scored)
    path=R.LANE2/'results/finite_m_refine_20261029/generated/main_scores.jsonl';man=R.ROOT/'results/finite_m_refine_20261029/GENERATED_MANIFEST.json';z=R.authenticated(path,man);assert z['status']=='PASS';auth.append(z)
    scored=[s for s in R.load(path) if s['law']=='m12'];got={r['trial']:r['values'] for r in measured if r['id']=='94_m12_A'};assert len(scored)==len(got)==256
    for s in scored:assert got[s['trial']]['b']==s['b']
    s90=R.raw('scripts/s2_full_rejection_20261029.py').decode();s88=R.raw('scripts/s2_robust_null_20261029.py').decode()
    assert 'import s2_robust_null_20261029 as B' in s90 and "'s2_robust_null_20261029.cjs'" in s90 and 's2_robust_null_20261029.cjs' in s88
    fresh=R.load(R.GEN/'pilot_m8_packets.jsonl');extra={}
    for arm in ('P2','P3','P4'):
        rows=[r for r in fresh if r['arm']==arm];assert len(rows)==64;assert sum(r['language']=='en' for r in rows)==32;assert len({r['book']['id'] for r in rows})==9
        extra[arm]=dict(n=len(rows),EN=32,FI=32,books=sorted({r['book']['id'] for r in rows}))
    for r in fresh:
        for key,name in [(r['key'],'key_hash'),(r['pt'],'source_hash')]:assert hashlib.sha256(json.dumps(key,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()==r[name]
        sets=[set() for _ in range(9)];base=[set() for _ in range(9)]
        for e in r['events']:sets[e['body']].update(range(e['at'],e['at']+len(e['tokens'])))
        for e in r['baseline_events']:base[e['body']].update(range(e['at'],e['at']+len(e['tokens'])))
        assert sum(map(len,sets))==r['copied_characters'];assert sum(map(len,base))==r['baseline_copied_characters']
        if r['arm']=='P2':assert r['events']==r['baseline_events']
        if r['arm']=='P3':assert sets and sum(map(len,sets))==sum(map(len,base))
    R.save('SAVED_SCORE_AUDIT.json',dict(verdict='PASS',step97_cells=counts,step97_b_S2_drop_exact_packets=4096,step94_m12_b_exact_packets=256,authenticated=auth,source_chain='Step90 controller imports step88 and invokes its unedited CJS source/packet worker; step97 imports the same source adapter. Static A/B identity proof is in ORACLES.',pilot_allocation=extra,recorded_hashes_and_independent_copy_union_counts_exact=True))
    main=R.read('MAIN.json');refs=R.read('SAVED_REFERENCE.json')['cells'];a0=refs['96_m8_A0']['C6']['median'];a2=refs['96_m8_A2']['C6']['median'];p1=refs['97_m8_B']['C6']['median'];threshold=a2+.5*(a0-a2)
    if main['status']=='NOT_RUN':
        main['cells']={f'm{m}_{a}':dict(status='NOT_RUN',reason='binding pilot futility') for m in (8,12) for a in ('P2','P3','P4')}
        main['attribution']=dict(reading='UNDEFINED (main skipped)',A0=a0,A2=a2,gap=a0-a2,threshold=threshold,P1=p1,P1_keeps=p1>=threshold,P2=None,P2_keeps=None,reason='P2 main median is required; pilot is not substituted.')
        R.save('MAIN.json',main)
    R.clock('supplementary saved-score audit checkpoint',exact_saved_b_packets=4352)
def report():
    R.verify();R.clock('Stage5 report before');p=R.read('PROTOCOL.json');refs=R.read('SAVED_REFERENCE.json');pil=R.read('PILOT.json');main=R.read('MAIN.json');v=R.read('VALIDATION.json');sha=R.raw(R.OUT/'PROTOCOL.sha256').decode().strip()
    text=f'''# Displaced shared text and C6 — October 29, 2026

**Frozen reading: NO DECOUPLER (pilot).** None of the three fixed source wrappers lifted C6 significantly above the independent-suffix reference. The saved positive control detects its planted effect, so the binding futility rule stops the study after 192 fresh m8 packets and skips all six main cells. No readable Eye plaintext appeared; no Eye input was read, hashed, recomputed or fitted.

Owner/orchestrator step99, lane1, Tier1. Start **{p['start_utc']}**, freeze **{p['frozen_utc']}**, cap 10,800 measured awake seconds including delivery. The owner declares this Mac never sleeps; [CLOCK.jsonl](../results/displaced_text_c6_20261029/CLOCK.jsonl) charges the greater of UTC elapsed and monotonic plus setup, with stage-before and stage-after checkpoints. [PROTOCOL.json](../results/displaced_text_c6_20261029/PROTOCOL.json) SHA-256 **`{sha}`** predates every new plant. New namespaces are 99,000,000/99,010,000/99,020,000 for pilot P2/P3/P4; unrun main namespaces start at 99,100,000. Each pilot cell has 32 English and 32 Finnish packets covering all nine pinned books.

## Preserved code and fixed interventions

The step96 arm wrapper, C6 implementation and mask remain byte-identical to their frozen files. C6 uses the unedited step93 loop, `{p['C6']}`, after discarding zero-based c1 body positions below 24,24,24,5,9,5,20,20,20; 876 characters remain. The unchanged b scalar is the card-v2 Pearson statistic on that same mask. The unchanged step90/88 S2 counts same-label returns in the 32 positions strictly after each eligible pair's first mismatch; drop-E1/W1 removes pair bodies0/1. All nine messages share one unchanged m-deck key and the exact opening tree. The step76 totalEye(trial,.6), SAMPLER.diff, step90/92 factory, public books and all inherited pins are unchanged and hash-checked. Only published Eye b=110.9041095890411, C6=32.5091324, S2=66 and drop=48 enter comparisons.

| Arm | Pre-plant wrapper definition |
| --- | --- |
| P2: copies without shared continuation | Use unedited step96 A2 independent post-fork suffixes with baseline 12% substitutions; reapply the sampler's exact original copy events, tokens, positions and rates. |
| P3: displaced copies | Start from the same A2 law. Match the same-trial A0 **union** of copied character positions exactly, splitting the integer quota across nine recipients. One copy per recipient has a uniformly drawn legal start at least 33 positions after its latest shared-prefix first mismatch, and absolute source/destination offset at least 8. Select another message's post-fork donor segment from positions not overwritten by that donor's receiving interval, so the source remains present in the final packet. |
| P4: shared window | Preserve A2's required prefix/fork and draw nine suffixes from offsets at least 50 apart within one common 3,000-character window of the trial book. Retain baseline 12% independent substitutions, with no copy events. A compressed uniform spaced-subset draw avoids geometry rejection. |

All insertions replace characters at fixed lengths, matching the original sampler's splice semantics. P3's conservative +33 rule leaves **all** 32 return-window positions unchanged relative to its underlying A2 packet; earlier split windows are also protected. Its one-copy-per-body allocation matches fraction, not A0's event count or single repeated motif multiplicity. P4 retains substitutions and permits overlapping natural suffix windows; it does not promise verbatim final overlap. These are conditional results about the precise frozen wrappers, not every displaced-text law.

No wrapper rejected a draw: **0 structural rejections** across 192 packets. The unchanged key factory used {v['factory_extra_no_double_proposals']} extra per-letter proposals to enforce its universal no-double rule; those are not source/score rejection. No C6, b or S2 outcome selected a draw. A geometry failure would have stopped without a replacement draw.

## Oracles and saved references

**PASS 8/8 exact unrounded C6**, four step96 m8 A0 and four A2 packets, after authenticating the complete saved file against its committed manifest. Any mismatch would have stopped new plants. [ORACLES.json](../results/displaced_text_c6_20261029/ORACLES.json).

**Arm B equals A with all copy events disabled** and is therefore P1. The step90 controller invokes the step88 adapter: B calls P.source(trial,0), whereas A calls totalEye(trial,.6), which starts from that identical P.source(trial,0) plaintext and changes only recorded copy intervals. Thus both keep the same 12% substitutions and shared continuation. Disabling only optional membership through totalEye(forceZero) would retain the four forced copies and would not equal B. This is a source-code identity, not a comparison selected from outcomes.

All 19 saved reference cells were available and authenticated; no fallback or regeneration was needed. All 4,096 step97 saved packets and 256 step94 m12 packets also match stored b exactly; all step97 S2/drop values match stored scores exactly. C6 was recomputed on 4,736 saved packets in total, including both 192-packet step96 references. [SAVED_REFERENCE.json](../results/displaced_text_c6_20261029/SAVED_REFERENCE.json), [SAVED_SCORE_AUDIT.json](../results/displaced_text_c6_20261029/SAVED_SCORE_AUDIT.json).

Central 95% endpoints are inclusive one-based ranks **7/250** for n=256 and **5/188** for n=192; medians average the middle pair. The published Eye two-sided rank is `min(1,2*min((1+#<=Eye)/(n+1),(1+#>=Eye)/(n+1)))`. Corner thresholds are the requested rounded **b>=110.904 and S2<=66**; triple corner additionally needs **C6>=32.509**. Ranks and interval containment use full published constants. Correlations are Spearman(C6,S2), descriptive within each source/key prior.

| Saved cell / n | C6 median [central 95%] | Eye C6 inside/outside / rank | rho | b-corner | Triple corner |
| --- | --- | --- | --- | --- | --- |
'''
    for key,c in refs['cells'].items():text+='| '+' | '.join([key+' /'+str(c['n']),cell(c['C6']),eye(c['C6']),f(c['Spearman_C6_S2']),str(c['b_corner']),str(c['triple_corner'])])+' |\n'
    text+=f'''
Arm B retains high C6 at m8, while every saved B–E b-corner has at most 5/256 and every triple corner at most 3/256. These historical cells are descriptive references; none supplies the fresh P3/P4 main-run decoupler verdict. The saved m12 A reference likewise has zero corners. Source changes can alter the tail without identifying the Eye encoder.

## Binding pilot and stop

Fresh 64 per arm, half English/half Finnish, compared against the **fixed step96 main A2 n=192**. Tests are one-sided asymptotic Mann–Whitney for higher C6, with tie/continuity correction and Holm over all three. The saved step96 pilot A0 versus A2 positive control, 64 each, passes at **p={f(pil['positive_control']['p'])}**. No new positive-control plants were generated.

| m8 arm | C6 median [95%] | b median [95%] | S2 median [95%] | Drop median [95%] | raw p | Holm p | b / triple corner |
| --- | --- | --- | --- | --- | --- | --- | --- |
'''
    for arm,c in pil['cohorts'].items():
        t=pil['tests'][arm];text+='| '+' | '.join([arm,cell(c['C6']),cell(c['b']),cell(c['S2']),cell(c['drop_E1W1']),f(t['p']),f(t['holm_p']),str(c['b_corner'])+' / '+str(c['triple_corner'])])+' |\n'
    text+='\nPilot intervals use inclusive ranks 2/63. In each pilot arm the published Eye b and C6 exceed the entire sample (two-sided rank 2/65=.0307692); S2=66 is inside all three central intervals. Drop=48 is outside P2 and inside P3/P4. All 192 pilot packets have zero b-corners and zero triple corners. The three C6–S2 correlations are '+', '.join(a+' '+f(c['Spearman_C6_S2']) for a,c in pil['cohorts'].items())+'.\n'
    a=main['attribution']
    text+=f'''
**NO DECOUPLER (pilot):** no adjusted p is below .01. All **six** planned m8/m12 × P2/P3/P4 main cells are **NOT_RUN**, so there are no main medians or 192-packet corner counts to report. The unrun DECOUPLER/NO DECOUPLER/WEAK main rule is preserved without regrading pilot or saved packets as main evidence.

**Attribution: UNDEFINED (main skipped).** The fixed m8 gap is {f(a['gap'])}, giving a keep threshold {f(a['threshold'])}. Saved P1's median {f(a['P1'])} clears it; P2's required fresh **main** median is absent. The pilot is not substituted to label the result CONTINUATION/COPIES/EITHER/JOINT. The saved P1 result and low P2 pilot are a follow-up lead only.

## Validation and preservation

**PASS all 192 packets / {v['characters']:,} characters:** exact recorded-key round-trip under both the unchanged JS codec and independent Python physical read-bank/deck loops, zero adjacent doubles, correct lengths and all 36 plaintext/ciphertext opening relationships. Every recorded key/source hash checks exactly. Language balance, all nine books, P2 original events, independent union-copy counts, P3 final surviving donor/receiver equality and placements, and P4 window/spacing constraints pass. P3's copied-character fraction equals same-trial A0 for all 64 packets: median **23.3690%**, central 95% **[14.0214%,29.2113%]**, aggregate ratio **1.000000**. P2 also exactly matches its own A0 fractions; P4 has zero copy events.

Twenty seeded-random packets independently reproduce NumPy C6/b with maximum absolute error **{f(v['maximum_C6_b_absolute_error'])}**, and S2/drop exactly. Sixteen complete packet lines replay byte-for-byte, **{v['byte_replay']['bytes']:,} bytes**, SHA **`{v['byte_replay']['sha256']}`**. [VALIDATION.json](../results/displaced_text_c6_20261029/VALIDATION.json). No scoring/plant code changed after freeze. All task writes, cache/temp and bulk are repository-local and ignored where appropriate, with [manifest](../results/displaced_text_c6_20261029/GENERATED_MANIFEST.json), [read hashes](../results/displaced_text_c6_20261029/PROVENANCE.json) and [recipe](../results/displaced_text_c6_20261029/REPRODUCE.md).

Lane1 fetched origin/main at start and before delivery. Present handoff fragments are integrated into IDEAS and the existing research-map node, then deleted; exact hashes/row counts are in [HOUSEKEEPING.json](../results/displaced_text_c6_20261029/HOUSEKEEPING.json). No Completed section is added to AGENTS.md. Required map and staged artifact checks are recorded in CHECKS.json. No other clone or step98/95 research directory is written, and no fresh m16/m20, action-shape variant or closure count is run. One Python controller and one awaited single-thread Node child at most; no helper remains.

This synthetic-only source intervention supplies no readable Eye text, cipher SIGNAL, Tier2 promotion, unknown-key fit or recovery-gate credit. The owner 98%-plus-proven-equivalence gate remains unchanged. No private fixture, scratch traversal, historical Eye answer, game/save/login, package install/download, contact/external research post, unrelated-process intervention, system/power setting or event-log access occurs.

NEXT: {NEXT}
'''
    (R.ROOT/'notes/DISPLACED_TEXT_C6_20261029.md').write_text(text)
    recipe=f'''# Reproduce step99

Use the delivered commit, Python3.12 with NumPy/SciPy and Node. Original protocol SHA `{sha}` must remain unchanged, as must every inherited pin. No package installation or download was needed. Source arrays are synthetic only; Eye arrays/maps and private/historical Eye answers are forbidden. Other clones are read-only.

Original stage commands from repository root, using `/Users/vycdev/eyeloop/venv/bin/python -B`:

```sh
python -B results/displaced_text_c6_20261029/run.py freeze
python -B results/displaced_text_c6_20261029/run.py references
python -B results/displaced_text_c6_20261029/run.py pilot
python -B results/displaced_text_c6_20261029/run.py main
python -B results/displaced_text_c6_20261029/run.py validate
python -B results/displaced_text_c6_20261029/deliver.py audit
python -B results/displaced_text_c6_20261029/deliver.py report
python -B results/displaced_text_c6_20261029/run.py manifest
```

Do not rerun freeze or overwrite delivered receipts. For full replay, use a separate checkout/task destination with empty generated storage, retain the sealed protocol/hash, explicitly record relocation of exact inherited input paths, and initialize a fresh clock anchor. A clock-only launcher may import run, set R.START to the new UTC start, save CLOCK_BASE.json with initial_seconds=0 and monotonic_ns=time.monotonic_ns(), and call the above stages beginning with references; all frozen research code and original protocol pins remain unchanged. The frozen run.py path pin requires the unedited file. The original historical timing origin must not be charged elapsed calendar days as new research.

Exact historical inputs: local step96 generated/main_m8_packets.jsonl and pilot_m8_packets.jsonl; lane2 step97 generated/main_m{{8,12,16,20}}_{{B,C,D,E}}_packets.jsonl and matching scores; lane2 step94 generated/main_packets.jsonl and main_scores.jsonl, selecting m12. Their committed manifests are pinned and all actual hashes are recorded. Never regenerate into another lane. This execution had no missing or bad-hash inputs. The 19 reference-cell results recompute4736 C6 values; score audit verifies4352 stored b values and4096 stored S2/drop values.

Original pilot namespaces: P2=99000000,P3=99010000,P4=99020000, increasing balanced trial IDs, interleaved32EN32FI per arm over9books. All three comparisons use fixed step96 A2main192. The saved A0/A2pilot64 positive control must pass. Main requires some Holm3 p<.01 and remains unrun in this delivery; never replace it with pilot/reference counts. Validation seed2026102999 selects20 independent checks then16 byte replays. Exclusive-create packet files prevent replacement. Each fresh packet records plaintext,key,events,donor/window provenance and scores.

Worker commands are logged as exact jobs in generated/. One Python controller awaits one `node --single-threaded --v8-pool-size=1` child; numerical and UV pools1; TMPDIR and cache live under task generated/. Read guard blocks Eye/private/step98/95 research paths. IO receipts hash actual imported code/source files. PROVENANCE consolidates all audited research reads, including initial exact-path inspections; GENERATED_MANIFEST records bulk bytes and SHA. Runtime logs/timing/audit append order can differ; packet lines must match bytes exactly. Historical source/solver/score files remain untouched.

`deliver.py ledger` is a delivery-only operation, not a plant replay: it folds present pending fragments once, updates the existing map node and five-sentence summary, then removes fragments. Delivery checks after staging compact owned files only:

```sh
python -B scripts/build_research_map.py
node tests/test_research_map.cjs
python -B scripts/check_artifact_budget.py
```

Fetch origin/main before delivery; if another lane advances main, pull with rebase and push again. No research publication/posting is authorized by Git delivery.
'''
    (R.OUT/'REPRODUCE.md').write_text(recipe)
    R.clock('Stage5 report checkpoint')
def ledger():
    R.clock('Stage5 ledger before');path=R.ROOT/'notes/IDEAS.md';old=R.raw(path).decode();fragments=[];texts=[]
    for p in sorted((R.ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        body=R.raw(p).decode();x=R.pin(p);x['rows']=sum(line.startswith('|') and not line.startswith(('| ---','| Date','| Tier')) for line in body.splitlines());fragments.append(x)
        # Relocate relative note links from notes/pending into notes.
        body=re.sub(r'\]\(([^)]+)\)',lambda m:']('+posixpath.relpath(posixpath.normpath(posixpath.join('pending',m[1])),'.')+')' if '://' not in m[1] and not m[1].startswith('/') else m[0],body)
        texts.append(body)
    daily='''On October 29, 2026, we tested whether shared text placed away from the first differences could reproduce the Eye messages' uneven symbol counts without adding many early returns.
None of the three fixed changes passed the small trial, so the required stopping rule prevented a larger experiment.
The saved comparison confirmed that a common continuation can retain shared symbol imbalances even after all deliberately inserted copies are removed.
Every artificial message decoded correctly, independent checks passed, and no readable Eye text appeared.
We incorporated the available research handoffs, and the next useful test is to delay a common continuation until after every short return-counting window.
'''
    rows='''## Displaced shared text — October 29, 2026

Owner/orchestrator step99/lane1, Tier1; synthetic only. [Report](DISPLACED_TEXT_C6_20261029.md); [frozen protocol](../results/displaced_text_c6_20261029/PROTOCOL.json). No Eye read/hash/computation/fit, readable Eye text, cipher SIGNAL, Tier2 or recovery credit.

| Date / tier / ID | Hypothesis and expected observation | Test | Result and numerical receipt | Limits |
| --- | --- | --- | --- | --- |
| 2026-10-29 / Tier1 / DT-oracles | Preserved C6 reproduces saved A0/A2 and B is copies-off. | Authenticate full files;4A0+4A2 exactC6; trace step90/88/86 source. | NOTHING / PASS8/8 exact; B=P1, same12% substitutions/shared continuation, all optional+forced copies off. | No new Eye computation or source/key edits. |
| 2026-10-29 / Tier1 / DT-references | Saved source laws can enter the high-b/high-C6/low-S2 corner. | Recompute4736C6 across19cells; verify4352storedb/4096S2+drop values. | UNCLEAR / 16B–E cells: b-corners0–5/256,triple0–3/256; m12A0/256; m8P1C6median19.0548. | Historical/source-conditional references; no main decoupler verdict. |
| 2026-10-29 / Tier1 / DT-pilot | Copies-only, displaced copies or shared-window text lift C6 above A2. |64m8/arm,32EN32FI; one-sided MW vs savedA2main192,Holm3; savedpositive64/64. | NOTHING / NO DECOUPLER(pilot): rawP2/P3/P4=.317515/.716052/.560425; Holm=.952544/1/1; positivep1.03182e-9; zero192 b/triple corners. | Binding futility stop; all6maincells unrun; attributionundefined, no pilot substitution. |
| 2026-10-29 / Tier1 / DT-validation | Recorded keys, copy provenance, offsets and statistics reproduce. |192physicalroundtrips,20NumPychecks,16byte replays; independentcopyunion/keyhash audit. | NOTHING / PASS197184chars,0doubles,0structuralrejections; max1.49214e-13;261397replaybytes; P3copy/A0ratio1.0,allP4spacing>=50. | P3onecopy/body fraction match,not baseline motif multiplicity; P4retains12%substitutions; scoped priors only. |

NEXT: '''+NEXT+'\n'
    addition='\n## Integrated lane handoffs for step99\n\n'+'\n\n'.join(texts) if texts else ''
    path.write_text(daily+'\n'+rows+addition+'\n\n## Previous daily summary and ledger\n\n'+old)
    mpath=R.ROOT/'data/research-map.json';m=json.loads(R.raw(mpath));n=next(n for n in m['nodes'] if n['id']=='fingerprint-catalogue')
    n['description']+=' Step99 tests copies-only, displaced copies and same-window offsets under unchanged m-deck/source/statistic code, with a binding synthetic C6 pilot and no new Eye computation.'
    n['observed']+=' Step99:8/8C6oracles;B exactlycopies-off/P1;19authenticatedsavedcells/4736C6;64m8eachP2/P3/P4Holm.952544/1/1,positivep1.03182e-9: NO DECOUPLER(pilot),all6maincellsNOT_RUN,attributionundefined.192physicalroundtrips/197184chars,0doubles,20NumPychecks,16byte replays;P3copyfractionratio1.0.'
    n['limits']+=' Step99 binding pilot futility is not a universal displaced-text exclusion. P3 matches copied-character fraction, not motif/event multiplicity; P4 retains12%substitutions. P1keepsC6 but P2main absent,so no frozen attribution reading; no Eye computation/keyfit/SIGNAL/Tier2/gatecredit.'
    n['next']=NEXT
    evidence=[('notes/DISPLACED_TEXT_C6_20261029.md','Step99 displaced-text pilot stop and all saved C6/corner references'),('results/displaced_text_c6_20261029/PROTOCOL.json','Step99 pre-plant wrappers, allocations and futility rule'),('results/displaced_text_c6_20261029/PILOT.json','Step99 all three C6 power tests and saved positive control')]
    for fragment in fragments:
        name=Path(fragment['path']).name
        if name=='step95_IDEAS_ROWS.md':
            n['description']+=' Step95 handoff integrates twelve action encoders and chosen-reset-query tiny solvers as documentation only.'
            n['observed']+=' Step95handoff:C3jointcandidate,S2median111[55,188];matchedactionshapesdiffer;chosen-resetoracleS1=24/24,S2=21/24tinykeys;noEyeprobe.'
            n['limits']+=' Step95 C3drop48outside[51,185];chosen-resetqueries are stronger than ciphertext/crib recovery and earn no owner-gate credit.'
            evidence.append(('notes/MARATHON9_20261029.md','Step95 folded action-shape and chosen-query solver handoff'))
        elif name=='step98_IDEAS_ROWS.md':
            # This fragment is documentation owned by lane1; the step98 research directory is never read/written here.
            n['observed']+=' Step98 handoff folded verbatim into notes/IDEAS.md during step99; its exact scope and counts remain in that ledger section.'
            evidence.append(('notes/IDEAS.md','Step98 folded finite-m red-team handoff, exact scope and counts'))
        else:n['observed']+=' Pending handoff '+name+' folded verbatim into notes/IDEAS.md during step99.'
    for path,label in evidence:
        if not any(e['path']==path for e in n['evidence']):n['evidence'].append(dict(path=path,label=label))
    mpath.write_text(json.dumps(m,ensure_ascii=True,indent=2)+'\n')
    for x in fragments:(R.ROOT/x['path']).unlink()
    R.save('HOUSEKEEPING.json',dict(fragments=fragments,total_folded_rows=sum(x['rows'] for x in fragments),own_Tier1_rows=4,daily_summary_sentences=5,map_node='fingerprint-catalogue',AGENTS_unchanged=True))
    R.clock('Stage5 ledger checkpoint',folded_rows=sum(x['rows'] for x in fragments))
def fold_late():
    R.clock('late handoff fold before');h=R.read('HOUSEKEEPING.json');path=R.ROOT/'notes/IDEAS.md';text=R.raw(path).decode();mpath=R.ROOT/'data/research-map.json';m=json.loads(R.raw(mpath));n=next(n for n in m['nodes'] if n['id']=='fingerprint-catalogue');added=[]
    for p in sorted((R.ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        body=R.raw(p).decode();x=R.pin(p)
        x['rows']=sum(line.startswith('|') and line.split('|')[1].strip() not in ('ID','Date / tier / ID','Tier') and not set(line.replace('|','').replace(' ',''))<={'-'} for line in body.splitlines())
        body=re.sub(r'\]\(([^)]+)\)',lambda m:']('+posixpath.relpath(posixpath.normpath(posixpath.join('pending',m[1])),'.')+')' if '://' not in m[1] and not m[1].startswith('/') else m[0],body)
        marker='\n\n## Previous daily summary and ledger\n\n';assert marker in text;text=text.replace(marker,'\n\n'+body+marker,1)
        if p.name=='step98_IDEAS_ROWS.md':
            n['observed']+=' Step98handoff:independentscorers1280/1280exact;freshm8/m12/m16/m20corners0/0/0/3of256,REPLICATED;sourceforkdifferenceaccompaniesS2shift;noencoder/scorerdisagreement.'
            n['limits']+=' Step98 integration is documentation only:lane1 reruns no Eye/scorer/finite-m/diagnostic work;historical and independent source laws differ at opening forks,not silently regraded.'
            ev=dict(path='notes/FINITE_M_REDTEAM_20261029.md',label='Step98 folded independent finite-m red-team and source-rule diagnostic handoff')
            if not any(e['path']==ev['path'] for e in n['evidence']):n['evidence'].append(ev)
        elif p.name=='step100_IDEAS_ROWS.md':
            n['observed']+=' Step100 handoff: C3-16 retains joint card/S2 compatibility but only 1/256 b-corners and 0/256 triple corners; C3-12 has zero of both, fails joint S2; both LIKE-m16 under their frozen rule.'
            n['limits']+=' Step100 is integrated documentation only; no C3 plant, Eye computation, action-shape variant or closure count was run by step99.'
            ev=dict(path='notes/C3_SHAPE_REPLICATION_20261029.md',label='Step100 folded C3 replication and low corner counts')
            if not any(e['path']==ev['path'] for e in n['evidence']):n['evidence'].append(ev)
        else:n['observed']+=' Late handoff '+p.name+' folded verbatim into notes/IDEAS.md during step99.'
        added.append(x);p.unlink()
    path.write_text(text);mpath.write_text(json.dumps(m,ensure_ascii=True,indent=2)+'\n');h['fragments']+=added;h['total_folded_rows']+=sum(x['rows'] for x in added);R.save('HOUSEKEEPING.json',h)
    note=R.ROOT/'notes/DISPLACED_TEXT_C6_20261029.md';t=R.raw(note).decode();t=re.sub(r'\nDelivery handoffs: [^\n]*\n','\n',t);t+='\nDelivery handoffs: '+', '.join(Path(x['path']).name+' ('+str(x['rows'])+' rows)' for x in h['fragments'])+'; **'+str(h['total_folded_rows'])+' total folded rows**, plus four step99 rows. Late handoffs were fetched and fast-forwarded before the final map checks; their research outputs were not used in this experiment.\n';note.write_text(t)
    R.clock('late handoff fold checkpoint',added_rows=sum(x['rows'] for x in added),total_folded_rows=h['total_folded_rows'])
def checks():
    R.clock('delivery checks before');results=[]
    for path in ['scripts/build_research_map.py','tests/test_research_map.cjs','scripts/check_artifact_budget.py','web/research-map.template.html','data/research-map.json','notes/IDEAS.md','results/displaced_text_c6_20261029/deliver.py']:
        R.pin(path)
    for cmd in [[sys.executable,'-B','scripts/build_research_map.py'],['node','tests/test_research_map.cjs']]:
        z=subprocess.run(cmd,cwd=R.ROOT,text=True,capture_output=True);results.append(dict(command=cmd,exit_code=z.returncode,output=z.stdout+z.stderr));assert z.returncode==0
    R.save('CHECKS.json',dict(verdict='PASS',checks=results,artifact_budget='Run after final staging; receipt added before final commit.'))
    R.clock('delivery checks checkpoint',map_tests=11)
if __name__=='__main__':globals()[sys.argv[1]]()
