"""Owned-path delivery only; no ledger/map edits and no research input reads."""
from run652 import *

def main(destination=None):
    clock('delivery_before',True);assert read(D/'VALIDATION.json')['status']=='PASS';design=read(D/'DESIGN.json');pilot=read(D/'PILOT.json');validation=read(D/'VALIDATION.json');census=read(D/'CENSUS.json')
    output_root=P.Path(destination) if destination else ROOT
    output_d=output_root/'results/disjoint_lower_tail_census_20261030' if destination else D
    (output_root/'notes/pending').mkdir(parents=True,exist_ok=True)
    # Delivery packaging only: the1024row632 receipt exceeds the blob budget.
    # Split by original/null arm and prove the original ordering reconstructs.
    oversized=D/'ROWS_632.json'
    if oversized.exists():
        rs=read(oversized);parts={a:[r for r in rs if r['id']==a] for a in design['632']['arms']}
        for a,rr in parts.items():save('ROWS_632_'+a+'.json',rr)
        rebuilt={(r['trial'],r['id']):r for rr in parts.values() for r in rr};assert [rebuilt[r['trial'],r['id']] for r in rs]==rs
        save('ROW_PACKAGING.json',dict(original=pin(oversized),parts=[pin(D/('ROWS_632_'+a+'.json')) for a in parts],canonical_order_reconstruction='PASS',order='original trial order, then R_6_3 followed by R_6_3_NULL'))
        shutil.move(oversized,G/'ROWS_632_unsplit.json')
    tables={s:read(D/f'TABLES_{s}.json') for s in design}
    pattern=C.Counter({2:18,5:9,9:3,20:3,24:3});joint_anatomy={}
    for s,d in design.items():
        rs=read(G/f'rows_{s}.json');assert all(C.Counter(r['geometry']['opening_lengths'])==pattern for r in rs)
        joint_anatomy[s]={a:anatomy([r for r in rs if r['id']==a and r['floors']['J5']]) for a in d['arms']}
        save('ANATOMY_JOINT_'+s+'.json',joint_anatomy[s],output_d)
    lines=['# Disjoint-support lower-tail census — step 652, lane 4','',
    '**COMPLETE, descriptive and explicitly post hoc. No unknown readable text appeared or was sought.** Synthetic packets only; no Eye file, saved Eye maps, plaintext fit, family test, recovery-gate run or new family weight/bits/card claim.','',
    f'Start: **{START.isoformat()}**. The owner-described never-sleeping Mac is charged UTC elapsed time as awake, under a 10,800-second hard cap with 1,200 seconds reserved for delivery. [Clock](../results/disjoint_lower_tail_census_20261030/CLOCK.jsonl) records stage starts/checkpoints. Numerical pools and Node V8/UV pools are one, with below-normal priority.','',
    '## Population and independent definitions','',
    'The exact four original MAIN/confirmation jobs, packet files and score files were authenticated by size and SHA-256 against their committed manifests. Compact manifests/checkpoints/reproduction receipts were byte-compared against the source clone HEAD. Every trial, role, language, book ID, source hash and arm pairing agrees; no missing or FAIL identity occurred. Fixed denominators are retained throughout. [Inputs](../results/disjoint_lower_tail_census_20261030/INPUTS.json) and [design](../results/disjoint_lower_tail_census_20261030/DESIGN.json) retain archive commits and book allocations. Only step632 confirmation R_6_3 and its own null enter; all other arms, pilots and selection rows are excluded, and no step621 pilot was opened. Studies are never pooled.','',
    'The step638 note and its exact pinned593 definition closure were authenticated. Step638 synthetic controls are definition inputs, not a fifth population. Targeted IDEAS/map queries found the prior component/filter work but no exact four-population lower-tail census. No running613/644–650 or new651/653–655 result was read.','',
    'A uses every unordered arrow. B requires support in two distinct canonical windows; reversal/duplicate records do not create new windows. F additionally requires disjoint half-open intervals in every shared body, with endpoint contact permitted. All83 labels, loops and isolates are retained. A fresh support-index/union-find implementation is checked against a literal canonical-window-pair/BFS implementation on every graph. No producer A/B/F or floor reducer is imported. The five-floor joint is independently recomputed from arrays/maps: passages≥18, extras≥13, closures≥69 with known status, noncommutation≥119, triangle support≥25 and zero conflicts. Offset is report-only. Closure counting stops at70; this differs from the archived69 cap without changing the joint predicate.','',
    '## Controls and runtime pilot','',
    'Prewritten tiny expectations cover overlap, endpoint contact, all shared bodies, different bodies, reversals, duplicate records, loops, isolates and label permutations. The three physical-definition carriers reproduce4/4/1,42/42/42 and48/48/48, including independently checked connected vertex sets. Eight balanced archived638 blocks/16carriers match every A/B/F component and five-floor field. Actual overlap, duplicate-as-independent and isolate-removal mutants are caught. Full nine-body discovery responds to an intervention in body8. The real JSON, Markdown and bootstrap writers rehearse2,176-carrier-shaped inputs, empty joints, missing/FAIL and all six status branches; a deterministic low-F packet survives the complete discovery/measurement/report path.','',
    'Preparation failures are preserved, not counted as first-attempt success. One fixture was mistakenly pretty-printed into a JSONL stream; the writer was corrected once and rerun. The all-periodic nine-body fixture both ran too slowly and failed its intended low-F condition; it was replaced once by a fixed-seed bounded fixture with the same deliberate hand motif. The oversized helper retained an open task log; an attempted signal to this own helper was rejected by the sandbox. The bounded rerun overlapped that helper for about4seconds before the issue was recognized; further numerical work was held until it exited. No unrelated process was inspected or changed. The exact failure receipts and final helper-close check are in [preparation audit](../results/disjoint_lower_tail_census_20261030/PREPARATION_AUDIT.json).','',
    f'The predetermined exposed pilot uses the first four balanced blocks per study, every included arm, and stays in the final census. Both graph engines, independent physical originals/null constraints, slow discovery/floors, actual summaries and genuine seed regeneration pass. Its doubled entire-pipeline forecast, including two complete measurement passes, slow discovery, eight-block regeneration, report/rebuild costs and the20-minute reserve, is **{pilot["doubled_entire_forecast_including_reserve_seconds"]:.2f}seconds**, below90minutes and the remaining hard cap. No observed-tail prevalence or family-separation gate was used. [Pilot timings](../results/disjoint_lower_tail_census_20261030/PILOT.json).','',
    '## Synthetic census','',
    'Counts below are exact finite-census counts. Each J5 denominator contains only that arm’s independently recomputed five-floor joint; it is not an intersection of both paired arms. Missing and FAIL rows remain in fixed population denominators and are never imputed as passes.','',
    markdown('COMPLETE',tables).split('\n',4)[4].rstrip(),'']
    lines+=['Full integer A/B/F histograms, summaries and all within-joint distributions are in the per-study TABLES files. Language and every allocated book retain ALL/J5 counts, including empty/undefined strata. Per-study CONTRASTS files give arm-minus-first-arm mean/rate differences and2,000 paired whole-block percentile bootstrap intervals, resampling independently within each fixed language/book allocation (seed652000001). J5 denominators are recomputed in every draw, with undefined draws explicitly counted. These are pointwise conditional intervals, not independent-book uncertainty or family tests.','',
    '## Low-F anatomy','',
    '| Study | Arm | Low-F n | Passage median low/full | Canonical-window median low/full | Shared overlapping-pair median low/full | Disjoint-pair median low/full | Low-F book counts |',
    '|---|---|---:|---:|---:|---:|---:|---|']
    for s,arms in tables.items():
        for a,z in arms.items():
            lo=z['anatomy']['low_F'];hi=z['anatomy']['full']
            pair=lambda k:f'{lo[k]["median"]}/{hi[k]["median"]}'
            lines.append(f'| {s} | {a} | {lo["n"]} | {pair("passages")} | {pair("canonical_windows")} | {pair("shared_body_overlapping")} | {pair("disjoint_pairs")} | {json.dumps(lo["books"],sort_keys=True)} |')
    lines+=['',
    'Low-F groups have fewer canonical passages in every arm’s median. The632R_6_3 and own-null low-F medians are both2 passages, versus28 and34 in their full cohorts; median disjoint window-pair opportunities are zero, versus183 and262.5. This is descriptive anatomy, with no fitted filter or causal attribution. The ANATOMY_JOINT files separately compare low-F joint groups with all joint groups.','',
    'Every included carrier has the same actual observed opening-length histogram across its36 unordered body pairs: length2 in18pairs,5 in9pairs,9 in3pairs,20 in3pairs and24 in3pairs. Thus opening-length variation does not distinguish low-F from full groups inside this source prior; the observed lengths are not assumed to be all24.','',
    'The anatomy files retain actual observed pairwise opening lengths (all36 body pairs), per-body maximum openings, canonical-window lengths, duplicate counts, total/shared/overlapping/disjoint window-pair geometry and book IDs, both for low-F groups and the full cohort. No new geometry, source, book or opening filter/threshold was fitted or selected. Complete per-group arrays/graphs/anatomy remain in hash-manifested bulk.','',
    '## Published-coordinate description, after the synthetic summaries','',
    'The already published point is A=81,B=47,F=3. This task made no Eye read. The chosen lower-tail direction and the intersection **A≥81,B≤47,F≤3 are explicitly post hoc**. The following counts are descriptive below/equal/above each coordinate; no marginal ranks are multiplied and no Eye-origin p-value or likelihood ratio is computed.','',
    '| Study | Arm | A < / = / >81 | B < / = / >47 | F < / = / >3 | Post-hoc intersection all / J5 |',
    '|---|---|---:|---:|---:|---:|']
    for s,arms in tables.items():
        for a,z in arms.items():
            r=z['ALL'];j=z['J5'];fmt=lambda t:'/'.join(str(r['published_coordinates'][t][k]) for k in ('below','equal','above'))
            lines.append(f'| {s} | {a} | {fmt("A")} | {fmt("B")} | {fmt("F")} | {r["posthoc_intersection"]}/{r["valid"]} ; {j["posthoc_intersection"]}/{j["valid"]} |')
    lines+=['',
    'The same below/equal/above and intersection counts are retained within each five-floor joint and every language/book stratum. Zero and undefined denominators remain explicit.','',
    '## Independent validation and limits','',
    f'Every one of2,176 saved component graphs and raw arrays was independently recounted twice. Every included original was independently encoded/decoded ({sum(x["physical_characters"] for x in census["checks"].values()):,}characters); every included632null passed histogram, opening, protected-block and no-double constraints. Nulls are randomized controls, not alleged legal ciphertexts under the parent key.','',
    'Slow literal discovery and an alternative floor implementation cover16 distinct balanced blocks per study, all included arms (224carriers total). Eight balanced blocks per study were genuinely regenerated from the original source/key/null laws in new owned mirrors (112packets), then complete packets, keys, sources, arrays, maps and own rows matched. These are shared-source deterministic seed replays, not independent source generation. Empty storage rebuilds the actual tables, all bootstrap outputs, status JSON and Markdown byte for byte. [Validation](../results/disjoint_lower_tail_census_20261030/VALIDATION.json). Any mismatch would override completion; none remains.','',
    'The canonical discovery definition and public source priors remain shared. Repeated books are not new independent source samples; edited templates/opening constraints and finite book allocations may determine lower-tail geometry. The632protected-block sampler uses2,048 feasible transposition proposals and has no mixing/stationarity certificate, so its empirical lower tail cannot identify a general null distribution. All comparisons are conditional on these completed cohorts. There is no causal interpretation, new family weighting, key-bit change, card change, family exclusion, cipher SIGNAL, readable recovery or recovery-gate credit.','',
    'Inherited qualifications remain:598 is FAILED_CONTROL for late pre-main authentication and an unrehearsed Markdown renderer, so its original numerical result remains exploratory;582 retains its disclosed loader and metadata-schema preparation fixes and shared-dependency limitations;597 retains its preparation fixes and omitted explicit slow-recount forecast charge;632 retains its delivery filename-inventory scope qualification and spent selection status. This independent census repairs none of those historical chronology/audit qualifications and does not rerun their family verdicts.','',
    'All writes, temp, caches, mirrors and bulk are inside the assigned result path; the two assigned notes are the only other writes. Shared IDEAS, README, AGENTS and research maps were not edited. No private fixture/scratch search, game/save/login, external research post/contact, install, unrelated-process intervention, system/power setting or event log was used. Public material was read only from named authenticated dependencies. The owner’s98%-plus-proven-equivalence gate is unchanged. [Commands](../results/disjoint_lower_tail_census_20261030/REPRODUCE.md), generated size/hash manifest and staged artifact-budget/whitespace receipts accompany delivery.','',
    'NEXT: Independently generate matched cohorts from new public books under the same frozen source/key laws and describe the same F≤3 tail without an Eye reading.']
    (output_root/'notes/DISJOINT_LOWER_TAIL_CENSUS_20261030.md').write_text('\n'.join(lines)+'\n')
    pending=['# Step652 Tier1 handoff','',
    'This synthetic-only census independently recounted2,176 completed carriers across four separate studies and described the explicitly post-hoc disjoint-support lower tail. All graphs/raw arrays,16balanced-block slow audits per study,8balanced-block full seed regenerations per study and canonical report/bootstrap rebuilds passed; no readable unknown text, Eye read, family-weight change or recovery credit occurred.','',
    '| Date / Tier | Study / arm | F≤3 all | F≤3 within J5 | B≤47 all | B≤47 within J5 | Scope |','|---|---|---:|---:|---:|---:|---|']
    for s,arms in tables.items():
        for a,z in arms.items():
            r=z['ALL'];j=z['J5'];pending.append(f'|2026-10-30 / Tier1 /652|{s} {a}|{r["F_le3"]}/{r["denominator"]}|{j["F_le3"]}/{j["denominator"]}|{r["B_le47"]}/{r["denominator"]}|{j["B_le47"]}/{j["denominator"]}|Descriptive, post hoc; fixed books/source/null law; inherited chronology/audit limits retained; [report](../DISJOINT_LOWER_TAIL_CENSUS_20261030.md).|')
    pending+=['','NEXT: Independently generate matched cohorts from new public books under the same frozen source/key laws and describe the same F≤3 tail without an Eye reading.']
    (output_root/'notes/pending/step652_IDEAS_ROWS.md').write_text('\n'.join(pending)+'\n')
    if not destination:
        manifest=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
        save('GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(x['bytes'] for x in manifest),note='task-owned ignored bulk only; no target file',relative_root=str(ROOT)))
    clock('delivery_checkpoint',True)
if __name__=='__main__':main()
