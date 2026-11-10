"""Compact research receipts and the lane-owned handoff; no new measurements."""
from el1287_common import *
def run():
    clock('closeout_before');s0=read(R/'STAGE0.json');s1=read(R/'STAGE1.json');s2=read(R/'STAGE2.json');s3=read(R/'STAGE3.json');p=read(R/'PROTOCOL.json');rows=read(G/'FRESH_INDEX.json')
    pp=[x for x in s2['power'] if x['arm']=='2' and x['statistic']=='links']
    ap=[x for x in s2['agreement_power'] if x['arm']=='2']
    settings=p['settings'];primary=settings['2'];secondary=settings['4']
    refs=[]
    for lang in ('en','fi'):
        rr=[r['arms']['2'] for r in rows if r['phase']=='reference' and r['language']==lang]
        refs.append(dict(language=lang,count=len(rr),**{k:dict(mean=sum(x[k] for x in rr)/len(rr),spread=spread([x[k] for x in rr])) for k in ('links','linked_direct_arrows','spurious','agreement_cards')}))
    dump('REFERENCE_SUMMARY',refs)
    table=[]
    for z in s2['summary']:
        if z['arm']!='2':continue
        a=z['statistics'];table.append(f"|{z['language'].upper()} {z['law']}|{a['baseline_found']['mean']:.2f} → {a['linked_found']['mean']:.2f}|{a['links']['mean']:.2f}|{a['spurious']['mean']:.2f}|{a['shuffle_links']['mean']:.2f} / {a['wrong_offset_links']['mean']:.2f}|")
    power_text='; '.join(f"{x['language'].upper()} {x['L1249_exceedances']}/10 above reference95={x['reference95']:g}" for x in pp)
    agreement_text='; '.join(f"{x['language'].upper()} target{x['target']}: {x['L1249_qualified']}/10 plants and {x['reference_valid']}/200 references qualify, {x['L1249_exceedances']}/10 exceed" for x in ap)
    wide=[x for x in s2['power'] if x['arm']=='4' and x['statistic']=='links']
    wide_text='; '.join(f"{x['language'].upper()} {x['L1249_exceedances']}/10 above {x['reference95']:g}" for x in wide)
    no_eye=s3['status']=='SKIPPED_UNPOWERED'
    lead='EDITLINK is implemented, but it fails the fresh power check. No Eye verdict or extension follows.' if no_eye else 'EDITLINK passes the fresh copied-run count check; the Eye measurement remains conditional on the declared source and move priors.'
    eye_text='Stage2 explicitly says to stop when unpowered. Stage3 therefore did not read, hash or measure the public Eye ciphertext. Eye link count and comparisons to Eye nulls are **not measured**; the optional S3/U extension contract contains **zero links and zero new arrows**. Neither source branch receives a new hard constraint.' if no_eye else f"The single frozen Eye measurement has {s3['arms']['2']['metrics']['links']} accepted primary links. The separate optional extension adds {s3['new_arrows']} state-qualified arrows. All links, gaps, offsets, scores, disagreements, null comparisons and branch conflicts are in STAGE3/LINKED_CONTRACT; none authenticates a copied plaintext."
    baseline=[]
    for z in s2['summary']:
        if z['arm']=='2' and z['law']=='L1249':
            st=z['statistics'];baseline.append(f"{z['language'].upper()} {st['baseline_spurious_windows']['mean']:.2f} false baseline windows and {st['baseline_extra_windows']['mean']:.2f} baseline extras per packet")
    report=f"""# EDITLINK — step1287, lane3

**{lead}** No readable Eye text, Eye decoder, key fit or recovery-gate credit appeared.

Stage0 replays the pinned1279 detector byte-for-byte on two dev packets: **11/18 EN and12/18 FI** parents found. **24 exhaustive tiny packets (decks11–13, {s0['tiny_candidates']:,} interval candidates)** match the native enumerator exactly. One hundred exhaustive four-card permutation-completion checks validate the minimum changed-card calculation. All **{s0['true_split_pairs']} true edit-split pairs on10 known-key L1249 plants** are enumerated at their true drift bounds;20 extra one/two-adjacent-edit witnesses also pass. This is structural linkability with short-side limits relaxed, not tuned detection success. [Checks](../results/editlink_1287_20261111/STAGE0.json), [adjacent edits](../results/editlink_1287_20261111/STAGE0_ADJACENT.json).

The detector tries all two-segment endpoints at one body-pair offset, with a1–2-position gap; a separate arm allows1–4. Each side is a partial bijection in a no-double packet. At least two common-card agreements and six positions on each side are required. Zero-drift splits are excluded. Score combines each side's permutation-repeat/no-double chance log likelihood ratio and a common-card Bernoulli agreement ratio (narrow agreement probability1-d/83). This **composite score is not an analytic p-value**. Greedy highest-score overlap suppression runs separately per alignment; packet references retain the resulting dependencies.

On60 dev plants (10 EN+10 FI per L1249/W8/C0nd) plus60 matched shuffles and same-plant wrong offsets, choose d/m/threshold to maximize L1249 parent recall subject to **at most1 spurious link in every negative packet**. Primary frozen settings: **d={primary['d']}, m={primary['m']} distinct direct arrows per side, score≥{primary['threshold']:.8f}**. The gap≤4 companion uses d={secondary['d']}, m={secondary['m']}, score≥{secondary['threshold']:.8f}. Thresholds/settings are sealed in [PROTOCOL](../results/editlink_1287_20261111/PROTOCOL.json) before fresh generation. Eight previously unused alias-checked public works provide separate dev/fresh books. Exact1279 T(q3/4) S3 geometry, A27/readers3a/reset/emit-then-update priors are retained; W16 is appended without changing old law seed indices.

Fresh means over10 packets per row; recall is out of18. Linked recall unions the old detector hits with linked segment cells, excluding gaps, under the same≥24-parent-cell rule. A false link has a noncopy side or no actual differing gap; false links and extra nominal windows are different units.

|Fresh arm|1279 → EDITLINK recall|Links|False links|Shuffle / wrong-offset links|
|---|---:|---:|---:|---:|
{chr(10).join(table)}

Baseline comparison: {'; '.join(baseline)}. All480 packets/492,960 characters pass independent physical re-encryption and supplied-key roundtrip checks. [Full compact metrics](../results/editlink_1287_20261111/FRESH_METRICS.csv), [summary](../results/editlink_1287_20261111/STAGE2.json).

**Primary power: {'PASS' if s2['primary_powered'] else 'FAIL'} — {power_text}; required8/10 in EACH language.** Each reference pool has200 new C0nd draws, with no replacement or discarded zeros. Linked-arrow power is also reported, never substituted for primary count. Gap≤4 count power: {wide_text}. This is an artificial copied-prose/source-key-prior test, not a universal move-family exclusion.

**1286 agreement power: S3(12 cards)={s2['agreement_powered']['12']}, U(27 cards)={s2['agreement_powered']['27']}.** {agreement_text}. Missing samples fail; the full200 usable references per language are mandatory. Selection on agreement is calibrated identically in the references. No additional drift/width rejection follows when this check fails, and U-faithful source power is not claimed from S3 plants.

{eye_text}

UTC start **{START.isoformat()}**; clocks before stages and checkpoint receipts are in CLOCK.jsonl. One compute worker, no helper survives; all bulk/caches are task-local. Historical inputs/scripts are unchanged; no private fixture, account, game, settings or other-process access. [Replay](../results/editlink_1287_20261111/REPLAY.json), [reproduction and hashes](../results/editlink_1287_20261111/REPRODUCE.md).

NEXT: Power-test forward and reverse short edit continuations conditioned on a frozen1279 long anchor, with matched packet nulls.
"""
    (ROOT/'notes/EDITLINK_20261111.md').write_text(report)
    fact=f"50. **Controlled measurement — EDITLINK1287: {'no verdict; detector power fails' if no_eye else 'conditional edit-link measurement'}.** The edit-tolerant detector enumerates all two-segment endpoints at a fixed body-pair offset;24 tiny exhaustive packets and100 small permutation-completion checks pass, as do{s0['true_split_pairs']} true split witnesses on10 known-key plants. Frozen gap≤2 settings d{primary['d']}/m{primary['m']}/score≥{primary['threshold']:.8f}; gap≤4 stays separate. Fresh80 balanced law plants plus400 C0nd references give {power_text};8/10 each is required. Agreement targets12/27 are powered={s2['agreement_powered']}. {'Under the explicit Stage2 stop rule there is no Eye read/measurement, no new link or arrow, and no move-width/source rejection.' if no_eye else 'Eye placements and individually guarded necessary-only extensions are recorded in the branch contract; no plaintext is authenticated.'} No readable Eye text, key fit, decoder or recovery-gate permission appears. [Report](EDITLINK_20261111.md), [freeze](../results/editlink_1287_20261111/PROTOCOL.json), [power](../results/editlink_1287_20261111/STAGE2.json), [optional contract](../results/editlink_1287_20261111/LINKED_CONTRACT.json).\n\n"
    fp=ROOT/'notes/EYE_FACTS.md';content=fp.read_text();marker='## Constraints for the solver lanes\n'
    assert marker in content and '50. **Controlled measurement — EDITLINK1287' not in content
    constraint='- **EDITLINK1287: no verdict.** The fresh edit-link count pilot fails; impose no drift/width or copied-text cut and add no arrows. The optional S3/U contract is empty under the explicit Stage2 stop rule; keep branches separate. See fact50.\n\n' if no_eye else '- **EDITLINK1287:** keep every link optional under ONE selected repaired S3/U branch and recompute full chart closure after choosing links jointly. No detected isomorph authenticates source text or a key. See fact50.\n\n'
    fp.write_text(content.replace(marker,fact+marker+'\n'+constraint,1))
    pending=f"""# Step1287 Tier1 rows — lane3

|Hypothesis|Expected observation|Test|Result|Numbers|
|---|---|---|---|---|
|EDITLINK can join edit-split copied runs with a small change of card names|Fresh L1249 link counts exceed free moves at controlled false-link rates|Frozen dev-selected detector;80 fresh law plants,400 C0nd references; frequency/no-double shuffles and wrong offsets|{'UNCLEAR' if no_eye else 'Controlled conditional measurement'}|{power_text}; required8/10 each; old dev recall11/18 and12/18;24 tiny enumerations and{s0['true_split_pairs']} known-key split witnesses pass|
|EDITLINK restores power to1286 direct common-card agreement|Enough samples at12 and27 cards and≥8/10 strict reference exceedances per language|Same frozen accepted-link selection in plants/references; missing samples fail|UNCLEAR|S3 target12 powered={s2['agreement_powered']['12']}; U target27 powered={s2['agreement_powered']['27']}; no extra width rejection|

The new detector passes its finite correctness checks but {'does not pass' if no_eye else 'passes'} the fresh copied-run count power test. No readable Eye text appeared; {'the mandatory stop rule leaves the Eye measurement unrun and the optional extension empty' if no_eye else 'the optional branch contract records the conditional geometry measurement'}.

Report: [EDITLINK](../EDITLINK_20261111.md). Compact receipts: results/editlink_1287_20261111/.
"""
    (ROOT/'notes/pending').mkdir(exist_ok=True)
    (ROOT/'notes/pending/step1287_IDEAS_ROWS.md').write_text(pending)
    repro='''# Reproduce EDITLINK1287

Use Python3.12, clang++, and only one compute worker (numpy/scipy/SAT packages are not required by this detector). All Python/native thread environment variables are forced to1. Run from this clone; all scripts/bulk writes stay task-local. Current raw/public prose captures and deterministic packet answers stay ignored.

```
/Users/vycdev/eyeloop/venv/bin/python -B scripts/el1287_stage0.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/el1287_stage0_extra.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/el1287_sources.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/el1287_run.py dev
/Users/vycdev/eyeloop/venv/bin/python -B scripts/el1287_run.py freeze
/Users/vycdev/eyeloop/venv/bin/python -B scripts/el1287_run.py fresh
# Only if STAGE2.primary_powered is true:
/Users/vycdev/eyeloop/venv/bin/python -B scripts/el1287_eye.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/el1287_replay.py
```

The historical start clock is intentional; independent reproduction must copy task files and establish a new start before freezing, without changing generator, metric, score or sample settings. Fresh source selection may differ as reservations grow. Exact packet reproduction uses SOURCES_DEV/FRESH body captures matching committed hashes, or reconstructs those bodies from their recorded public URLs (raw snapshots may change); never silently replace a frozen prose body. Sources are public narrative works, not a private fixture. Full book plaintext and supplied-key answers are never committed. DEV_PROTOCOL and PROTOCOL declare every seed range and the original1279 law-index key-seed offsets. Each phase uses two distinct books per language, alternating index0/1. PINS preserves old recipe/script/geometry hashes; PROTOCOL seals all el1287 implementation files before fresh plants.

FRESH_METRICS.csv has both arms for every fresh plant/reference; FRESH_INDEX.json points to the ignored detailed index. Every generated packet passes physical re-encryption and supplied-key roundtrip before detection. Candidate outputs are stored and hashed before truth-based false-link grading. These are practice measurements, not blinded unknown-key recovery or an Eye-run gate. Source and key seeds are not exposed to the detector function, which takes only ciphertext. BULK_MANIFEST lists every ignored task file's hash and size. STAGE0 records the twice-run development check; the second pass adds explicit full-size witness enumeration. No historical receipt is rewritten.
'''
    (R/'REPRODUCE.md').write_text(repro)
    dump('BULK_MANIFEST',dict(files=[pin(x) for x in sorted(G.rglob('*')) if x.is_file()],regeneration='Commands in REPRODUCE.md; bodies in SOURCES.json; seeds in PROTOCOL.json. No raw book or supplied-key answer committed.'))
    clock('closeout_checkpoint',primary_powered=s2['primary_powered'],eye_status=s3['status'],new_arrows=s3.get('new_arrows',s3.get('arrows_added',0)))
if __name__=='__main__':run()
