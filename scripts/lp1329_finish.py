"""Compact LAWPLACE closeout, fact64, and side-lane hand-off."""
from lp1329_common import *

def run():
    clock('closeout_before')
    protocol = verify()
    pilot = read(R/'STAGE1.json')
    audit = read(R/'AUDIT.json')
    assert audit['status']=='PASS'
    eye = read(R/'EYE.json') if pilot['coverage_pass'] else None
    misses = []
    for row in pilot['rows']:
        law = row['law']
        if row['accepted'][law]['compatible']:
            continue
        misses.append(dict(law=law,language=row['language'],index=row['index'],
            seed=row['seed'],book=row['book'],values={s:row[s] for s in STATS},
            failed_statistics_by_reference_language={lang:[s for s in STATS
                if not protocol['intervals'][law][lang][s][0]<=row[s]<=protocol['intervals'][law][lang][s][1]]
                for lang in LANGS}))
    dump('COVERAGE_FAILURES',dict(synthetic_only=True,misses=misses,
        compatible=120-len(misses),total=120,rule_changed=False))
    files = [pin(p) for p in sorted(G.rglob('*')) if p.is_file() and p.name!='PER_FILE_MANIFEST.json']
    write(G/'PER_FILE_MANIFEST.json',dict(files=files))
    dump('BULK_MANIFEST',dict(root='generated/lp1329/',files=len(files),
        total_bytes=sum(p['bytes'] for p in files),per_file_manifest=pin(G/'PER_FILE_MANIFEST.json'),
        groups={name:dict(files=sum('/'+name+'/' in p['path'] for p in files),
            bytes=sum(p['bytes'] for p in files if '/'+name+'/' in p['path'])) for name in ('packets','metrics')},
        dependencies=dict(python=sys.version,numpy=np.__version__),
        regeneration='On an isolated checkout with fresh task output directories: /Users/vycdev/eyeloop/venv/bin/python -B scripts/lp1329_run.py stage0; then calibration; then pilot; then eye ONLY if the saved pilot permits it; then scripts/lp1329_audit.py. START is the historical run clock and must be advanced for a later replay, with that clock-only change disclosed. Plant seeds, books and pure source/sampler definitions are frozen in PREPLAN/PROTOCOL. Rebuild a single saved synthetic packet with lp1329_common.plant(language,law,seed,index,phase).',
        no_bulk_committed=True))
    coverage = {law:{lang:next(r['accepted'] for r in pilot['own_law_coverage'] if r['law']==law and r['language']==lang) for lang in LANGS} for law in LAWS}
    cov = ', '.join(f'{law} {coverage[law]["en"]}/{coverage[law]["fi"]}' for law in LAWS)
    confusion = '|Generated \\ accepted|L1249|W4|W8|GEN-N|GEN-W4|C0nd|\n|---|---:|---:|---:|---:|---:|---:|\n'
    for law in LAWS:
        confusion += '|'+law+'|'+'|'.join(f'{pilot["confusion"]["en"][law][target]}/{pilot["confusion"]["fi"][law][target]}' for target in LAWS)+'|\n'
    separation = '; '.join(f'{r["generated"]} accepted by {r["judge"]}: EN {r["counts"]["en"]}/10, FI {r["counts"]["fi"]}/10 (limit {r["max_compatible"]}/10; '+('pass)' if r['passed'] else 'failed, comparison dropped before Stage 2)') for r in pilot['separation'])
    prefix = '# LAWPLACE — step 1329, lane 3\n\n'
    if eye:
        values = ', '.join(f'{s}={eye["values"][s]}' for s in STATS)
        accepted = ', '.join(eye['compatible_laws']) or 'none'
        answer = f'**Verdict {eye["verdict"]}: compatible laws are {accepted}.** The single Eye measurement gives **{values}**. This is placement under the frozen source/key priors, not a cipher-family exclusion or a recovered reader layout. No readable Eye text appeared; no key or plaintext was fitted.\n\n'
        placements = '|Law|Compatible (EN/FI)|EN percentiles (F,G2,G3,R)|FI percentiles (F,G2,G3,R)|\n|---|---|---|---|\n'
        for p in eye['placements']:
            pp = {lang:', '.join(f'{p["placements"][lang][s]["percentile"]:.2f}' for s in STATS) for lang in LANGS}
            placements += f'|{p["law"]}|'+('/'.join('yes' if p['by_language'][lang] else 'no' for lang in LANGS))+f'|{pp["en"]}|{pp["fi"]}|\n'
        placements += '\nPercentiles are empirical midranks among 300 calibration packets per law/language; 0/100 means an observed finite-sample extreme. Exact central99% endpoints, tie counts and per-statistic inclusion are in [EYE](../results/lawplace_1329_20261116/EYE.json).\n\n'
        if eye['verdict']=='A':
            implication = f'Some 3j practice prior survives these four counts ({accepted}); the result does not select that prior uniquely or establish the true layout. Lanes 1–2 may retain the compatible prior as a practice candidate, with the separate synthetic recovery/null gate still required before any frozen Eye recovery run.'
            next_task = 'Validate source/key-prior robustness of the surviving 3j practice law on disjoint synthetic books before choosing a recovery-gate plant law.'
        elif eye['verdict']=='B':
            implication = 'None of the tested 3j L1249/W4/W8 practice priors fits all four counts. Widening only to these W4/W8 moves does not repair that placement. Lanes 1–2 should resolve the practice-prior mismatch synthetically before a frozen Eye recovery run; random-reader/free-move compatibility is not proof of the true layout.'
            next_task = 'Benchmark the solver with supplied generic readers under the compatible practice prior on fresh synthetic plants, preserving the owner recovery gate.'
        else:
            implication = 'None of the six tested source/key priors fits all four counts. Do not choose a replacement reader layout or move width from this run. Lanes 1–2 should resolve the source/key-prior mismatch synthetically before a frozen Eye recovery run.'
            next_task = 'Separate source-prior and move-prior effects on the four return counts using fresh synthetic controls with supplied readers.'
        fact_summary = f'One Eye read gives **{values}**; compatible laws **{accepted}**, verdict **{eye["verdict"]}**.'
        tier_result = f'UNCLEAR / conditional verdict {eye["verdict"]}; {values}; accepted {accepted}'
        summary = f'LAWPLACE calibrated 3,600 synthetic packets and tested 120 fresh packets, then measured the Eye return counts once: {values}. Verdict {eye["verdict"]} accepts {accepted} under the frozen source/key priors; no readable Eye text or recovery authorization resulted.'
    else:
        failures = ', '.join(f'{r["law"]}/{r["language"]} {r["accepted"]}/10' for r in pilot['own_law_coverage'] if r['accepted']<9)
        answer = f'**No Eye compatibility verdict: the mandatory own-law coverage gate failed ({failures}; required ≥9/10 in every law/language).** Stage 2 stopped with **zero raw Eye reads**. Historical F=138 is reproduced from the committed1319 receipt; G2, G3, R, new Eye percentiles and A/B/C are unmeasured. No readable Eye text appeared; no key or plaintext was fitted.\n\n'
        placements = ''
        implication = 'This failed calibration does not establish that any 3j law, random-reader law or free-move prior fits or fails the Eyes. Lanes 1–2 retain their existing laws only as practice baselines; no replacement plant law, layout/width cut or frozen Eye recovery permission follows.'
        next_task = 'Diagnose cross-book own-law coverage of the failed return-count calibration on fresh synthetic plants before any Eye placement rerun.'
        fact_summary = f'Own-law coverage fails in **{failures}**; mandatory Stage2 stop gives **zero Eye reads**, no new Eye percentiles or A/B/C. HistoricalF138 is receipt-only.'
        tier_result = f'UNCLEAR / FAIL_OWN_LAW_COVERAGE; {failures}; zero Eye reads'
        summary = f'LAWPLACE calibrated 3,600 synthetic packets and tested 120 fresh packets, but own-law coverage failed in {failures}. The required stop left Eye placement and A/B/C unmeasured, with zero Eye reads and no readable Eye text.'
    body = f'''**Correctness and design.** PASS: archived1319 packet F=57 and all per-gap counts replay exactly; committed Eye F=138 is receipt-only in Stage0. Twelve known-key EN/FI controls cover all six samplers; independent history counters, physical re-encryption and glyph relabelling agree. Four pure+1/3j controls have F=0 (16,432 physical characters total). F is the unchanged1319 counter in `ip1319_power.py`; G2/G3 count gap2/3, R gaps2..40, using the same reset-prefix cuts. No spacing search is repeated.

**Calibration and freeze.** 300 packets/law/language =3,600 on four1264 development books; unchanged1279 repaired-S3/T(q=.75), original lengths/openings. Fixed central99% marginal intervals use linear .005/.995 quantiles, inclusive endpoints. Compatibility requires all four counts in one language's rectangle, then EN/FI union; empirical coverage is checked separately. The four1279 pilot books are unused by this calibration, alias/body-hash/distributed-text checked against development; they have appeared in earlier research. Generic ordered27-reader subsets retain1328's `(r0−1) absent` conditioning for legal pinned identity row0; GEN-N uses narrow perturbations, GEN-W4 exact width4. C0nd uses3j with no-double-conditioned full moves. Freeze UTC {protocol['frozen_utc']}; [protocol](../results/lawplace_1329_20261116/PROTOCOL.json) SHA-256 `{pin(R/'PROTOCOL.json')['sha256']}`.

**Fresh pilot.** 10/law/language =120 packets, {120-len(misses)}/120 own-law acceptances overall. Own-law EN/FI acceptances out of10: **{cov}**. Separation: {separation}. No comparison was dropped; intervals and rule stayed fixed. Full six-by-six confusion table below: every cell is **EN/FI out of10**, rows generated, columns accepted; acceptance is multi-label.

{confusion}
{placements}**Constraints for the solver lanes.** {implication} The already exposed all-nine geometry/F138 are not held-out evidence. This source/key-prior screen supplies no authenticated text, hard family cut, Tier2 promotion or recovery-gate credit; 98% plus proven equivalence remains unchanged.

**Audit and scope.** All3,720 calibration/pilot vectors, interval endpoints and pilot grades replay;24 fixed packets pass independent reset-history/physical/glyph/seed replay (24,648 characters). Start2026-11-16T17:00:31Z; all stage clocks/checkpoints and one-worker thread limits are retained. All bulk/temp/cache stays in `generated/lp1329`; compact receipts, seeds and manifest are under `results/lawplace_1329_20261116`. No downloads/installs, private fixture/historical Eye answer, other-job/clone/process intervention, accounts/game/contact/post, settings or power/event logs; shared ledger/map untouched.

NEXT: {next_task}
'''
    report = prefix+answer+body
    (ROOT/'notes/LAWPLACE_20261116.md').write_text(report)
    fact = f'64. **Controlled measurement — LAWPLACE1329: '+(f'conditional verdict {eye["verdict"]}' if eye else 'coverage gate failed; no Eye verdict')+f'.** Frozen four-count F/G2/G3/R placement, unchanged1279 repaired-S3/T(q=.75),300 calibration packets/law/language on1264 books, then10 fresh/law/language on alias-checked1279 books. Own-law EN/FI acceptances out of10: **{cov}**; required≥9/10 each. {separation}. {fact_summary} ArchivedF57, twelve sampler round trips, four pure-rotation F0 controls and glyph invariance pass;3,720 vectors/grades and24 independent physical/history/seed packets replay. Conditional source/key-prior placement only; no spacing identification, family exclusion, readable Eye text, fitted key, Tier2 or recovery credit. [Report](LAWPLACE_20261116.md), [freeze](../results/lawplace_1329_20261116/PROTOCOL.json), [pilot](../results/lawplace_1329_20261116/STAGE1.json), [audit](../results/lawplace_1329_20261116/AUDIT.json).\n\n'
    facts_path = ROOT/'notes/EYE_FACTS.md'
    facts = facts_path.read_text()
    assert '\n64. ' not in facts, 'DO_NOT_REPLACE_EXISTING_FACT64'
    marker = '## Constraints for the solver lanes\n'
    assert facts.count(marker)==1
    facts = facts.replace(marker,fact+marker,1)
    bullet = '\n- **LAWPLACE1329, lanes1–2:** '+implication+' Keep all source/key-prior qualifications and the98%+proven-equivalence gate; no new hard constraint or Eye-run authorization. See fact64.\n'
    facts = facts.replace(marker,marker+bullet,1)
    facts_path.write_text(facts)
    pending = f'''# Step1329 — LAWPLACE, lane3

{summary}

|Tier1 row|Hypothesis|Test / numerical line|Result|
|---|---|---|---|
|LAWPLACE1329-correctness|The fixed forbidden-gap counter and supplied-key samplers preserve reset histories and glyph invariance.|ArchivedF57; committedEyeF138 receipt-only;12 sampler round trips,4 pure-rotationF0,16,432 physical chars.|PASS; no Eye decode.|
|LAWPLACE1329-calibration|A four-count rectangle transfers between disjoint books before Eye placement.|3,600 dev +120 fresh; own EN/FI /10: {cov}; {separation}.|{tier_result}.|
|LAWPLACE1329-hand-off|Compatible practice priors guide synthetic solver tests.|{implication}|No family exclusion, spacing identification, Tier2 or recovery-gate credit.|

[Report](../LAWPLACE_20261116.md); [pilot](../../results/lawplace_1329_20261116/STAGE1.json); [audit](../../results/lawplace_1329_20261116/AUDIT.json). Shared ledgers/maps untouched.

NEXT: {next_task}
'''
    (ROOT/'notes/pending/step1329_IDEAS_ROWS.md').write_text(pending)
    end = clock('closeout_checkpoint',status='PASS',raw_eye_reads=1 if eye else 0)
    dump('CLOSE',dict(**end,report_words=len(report.split()),workers=1,
        stages_complete=['stage0','calibration','pilot','audit'],
        stage2='measured_once' if eye else 'stopped_by_required_coverage_gate',
        no_readable_eye_text=True,no_key_fit_or_unknown_decode=True,
        code=[pin(ROOT/f'scripts/lp1329_{name}.py') for name in ('common','run','audit','finish')],
        outputs=[pin(ROOT/p) for p in ('notes/LAWPLACE_20261116.md','notes/pending/step1329_IDEAS_ROWS.md')]))
    print(json.dumps(dict(report_words=len(report.split()),coverage=coverage,separation=pilot['separation'],
        eye=None if eye is None else dict(values={s:eye['values'][s] for s in STATS},verdict=eye['verdict'],compatible=eye['compatible_laws']))))

if __name__=='__main__':
    run()
