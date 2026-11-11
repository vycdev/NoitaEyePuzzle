"""Compact TIETRIM receipts and owner-facing research note."""
from tt1311_run import *

def run():
    clock('documentation_before')
    s0=read(R/'STAGE0.json');s1=read(R/'STAGE1.json');s2=read(R/'STAGE2.json')
    causes=read(R/'CAUSES.json');safe=read(R/'SAFE_TIES.json')
    fresh=read(R/'STAGE3.json') if (R/'STAGE3.json').exists() else None
    with (R/'TRADEOFF.csv').open('w') as f:
        out=csv.DictWriter(f,fieldnames=['rule','dev_zero_wrong','dev_plants','mean_wrong_pairs','eye_independent_ties','eye_independent_copy_ties','eye_free_classes','eligible'])
        out.writeheader()
        for x in s2['curve']:
            out.writerow(dict(rule=x['rule']['name'],dev_zero_wrong=x['dev']['zero_wrong'],dev_plants=x['dev']['plants'],
                mean_wrong_pairs=x['dev']['mean_wrong_pairs'],eye_independent_ties=x['eye']['independent_ties'],
                eye_independent_copy_ties=x['eye']['independent_copy_ties'],eye_free_classes=x['eye']['free_classes'],eligible=x['eligible']))
    with (R/'CAUSES.csv').open('w') as f:
        out=csv.DictWriter(f,fieldnames=['rule','cause','pairs','share']);out.writeheader()
        for rule,counts in causes['pair_weighted'].items():
            for cause,n in sorted(counts.items()):out.writerow(dict(rule=rule,cause=cause,pairs=n,share=n/sum(counts.values())))
    def percent(x):return f'{100*x:.2f}%'
    lines=[]
    for rule in ('a_selected','b_intersection'):
        counts=causes['pair_weighted'][rule];total=sum(counts.values())
        vals=[counts.get(k,0) for k in ('i_spurious_or_alignment','ii_overextension','iii_unpunctured_edit')]
        lines.append(f"|{'Selected' if rule=='a_selected' else 'Intersection'}|"+'|'.join(f'{n} ({100*n/total:.2f}%)' for n in vals)+f'|{total}|')
    trade=[]
    for x in s2['curve']:
        trade.append(f"|{x['rule']['name']}|{x['dev']['zero_wrong']}/60|{x['dev']['mean_wrong_pairs']:.3f}|{x['eye']['independent_copy_ties']}|{x['eye']['free_classes']}|")
    if fresh:
        answer=f"**{'PASS' if fresh['passed'] else 'FAIL'}: frozen {safe['rule']['name']} gives {fresh['rates']['zero_wrong']}/120 fresh zero-wrong plants; use the hand-off {'as conditional hard ties' if fresh['passed'] else 'only as retractable preferences'}.**"
        freshline=f"Fresh test: **{fresh['rates']['zero_wrong']}/120** zero-wrong; per-arm exact marginal Clopper–Pearson95 intervals, conservative pooled bounds and each failure's wrong-pair count are in [STAGE3](../results/tietrim_1311_20261111/STAGE3.json)."
    else:
        answer='**No tested rule reaches 58/60 zero-wrong development plants while retaining 30 independent Eye copy ties. No trimming rule qualifies for the fresh test; lanes 1–2 must keep detected copy ties retractable.**'
        freshline='**Fresh 120: not run**, under the task’s mandatory Stage 2 stop. No qualifying rule was frozen and no fresh success rate is claimed.'
    note=f'''# TIETRIM — step1311, lane3

{answer} No readable Eye text appeared; no Eye key fit, decoder or owner recovery gate ran.

Wrong tied-pair causes, after tracing each transitive pair to the first wrong link on a deterministic shortest selected-branch path:

|Rule|Spurious/wrong alignment|Overextension|Unpunctured edit|Total|
|---|---:|---:|---:|---:|
{chr(10).join(lines)}

**100% are attributed to(i)–(iii); other=0.** Parent matching uses the frozen1279 same-body-pair/offset and≥24 overlap convention; [CAUSES](../results/tietrim_1311_20261111/CAUSES.json) also gives an any-positive-overlap sensitivity check. Edits in induced full-copy components take precedence over nominal-parent matching. Counts are path-dependent attributions, not independent events or unique causal assignments. Exterior-edge distances, anchored-map agreement versus new bijective arrows, distinct wrong links and arm counts are retained; every tied pair has blind window/end/puncture distances, support, class size and bodies in the [hashed bulk receipts](../results/tietrim_1311_20261111/BULK_MANIFEST.json).

The detector can extend a bijection when new glyphs appear on both sides even after the source letters differ. Of the overextension attributions, **2,496/2,709 selected and 1,309/1,376 intersection** introduce new bijective arrows; only **3 in each** agree with an already anchored copy arrow. Wrong roots extend **1–12 cells** beyond nominal edges. Thus most endpoint errors do not require a measured post-divergence agreement with a known arrow. The spurious/extension split depends on parent matching; counting any positive overlap instead gives selected469/3539 and intersection249/1781, with edit counts unchanged.

**Why the minimum exceeds two:** {s1['above_two']}/{s1['exact_historical']} proved minima exceed two; histogram {s1['minimum_histogram']}. The true two punctures fail chart closure on detected windows in{s1['planted_holes_reject']}/{s1['exact_historical']} cases, but pass on the nominal planted windows in all{s1['nominal_planted_holes_pass']}. Keeping only actually equal detected atoms also passes every case. Thus minimum physical chart repair counts repairs to false/extended detector claims, not planted source edits; even a minimum of two or less need not locate those edits. Example EN/P/L1249 index0 has minimum4 and44 wrong detected atoms. [Per-plant diagnostics](../results/tietrim_1311_20261111/STAGE1.json).

All eight rules use the1310 intersection, trim each detected window end before closure, and retain the frozen background. “Redundant” survives deletion of every body-pair/offset support group; nested hits count once. “Drop punctured” removes windows containing a blind selected puncture; “small2” retains only additional classes of size≤2. The floor is30 **copy** ties beyond background rank126, preventing an openings-only pass.

|Rule|Dev zero wrong|Mean wrong pairs|Eye copy ties|Free classes|
|---|---:|---:|---:|---:|
{chr(10).join(trade)}

Development is the60 frozen1310 plants: L1249/W8/C0nd×EN/FI×P/T(q1/2), five per full arm, four1279 works and two punctures. All59 available partitions replay bit-exactly before scoring; the one historically unresolved minimum counts as failure in /60. Original23 capped enumerations remain listed-only, never exhaustive cores. Complete-case error means use59 plants. Shared sources across laws and development selection prevent a fresh reliability claim; [STAGE2](../results/tietrim_1311_20261111/STAGE2.json) gives marginal exact arm intervals and conservative pooled bounds, without claiming the naive pooled interval is exact. {freshline}

The requested [SAFE_TIES](../results/tietrim_1311_20261111/SAFE_TIES.json) contains {'the eligible frozen rule' if s2['passed'] else 'the best nonqualifying preference rule'}, **{safe['rule']['name']}**: **{safe['independent_ties']} total independent ties ({safe['independent_copy_ties']} copy), {safe['free_classes']} free classes**, dev **{safe['dev_zero_wrong']['zero_wrong']}/60**. Its filename supplies no safety certificate. {'Use under the existing conditional source contract and owner gate.' if fresh and fresh['passed'] else 'Use only as retractable preferences; the untrimmed724-class core is also contaminated.'} No named letters or changed recovery permission follow.

The diagnostic has **13 scored development failures, with 2–10 wrong pairs each (55 total)**, plus the unresolved plant; no single-pair failure occurs in this set. Exact failure counts are in STAGE2 and SAFE_TIES, useful for testing clustered retractions.

Controls: six required pilot replays match blind hashes, edits and every rule score; all-law supplied-key round trips pass; all 940 Eye repairs reproduce 724 classes/641 pairs. Six hand cases, 528 independent BFS partition checks and 528 answer-field-invariance checks pass. A local tuple/JSON-list assertion and a later driver syntax typo were corrected before their successful runs; historical outputs were unchanged. An own verification launch was interrupted and rerun serially; its work began after the Stage 2 checkpoint. Start **08:29:28Z**, UTC seconds charged against 9000 s; [CLOCK](../results/tietrim_1311_20261111/CLOCK.jsonl) records stages and ≥6 GiB launch checks (initial 10.41 GiB). One compute worker; summaries rather than packets, all bulk/temp/cache local; historical inputs read-only, no private fixture, other job, game, account, external post, system setting or shared ledger/map write. [Verification](../results/tietrim_1311_20261111/VERIFICATION.json).

NEXT: Benchmark retractable copy ties with single-pair and whole-window retraction on fresh copies-only Eye-faithful plants.
'''
    (ROOT/'notes/TIETRIM_20261111.md').write_text(note)
    wrong_total=sum(sum(v.values()) for v in causes['pair_weighted'].values())
    pending=f'''# Step1311 — TIETRIM — pending lane1 integration

|Tier|Hypothesis / test|Result|Evidence|
|---|---|---|---|
|1|Replay1310 and attribute wrong transitive ties to the first wrong selected-branch link.|CONTROLLED ATTRIBUTION: all{wrong_total} wrong pairs fall in spurious/alignment, overextension or unpunctured-edit categories; no other root. Repair minima exceed2 in{s1['above_two']}/{s1['exact_historical']} cases.|notes/TIETRIM_20261111.md; results/tietrim_1311_20261111/CAUSES.json|
|1|Eight blind trimming rules; select≥58/60 zero-wrong and≥30 Eye copy ties beyond background.|{'PASS TO FRESH' if s2['passed'] else 'NO QUALIFYING RULE / MANDATORY FRESH STOP'}; diagnostic {safe['rule']['name']} {safe['dev_zero_wrong']['zero_wrong']}/60, Eye {safe['independent_copy_ties']} copy ties/{safe['free_classes']} classes; {'fresh '+str(fresh['rates']['zero_wrong'])+'/120' if fresh else 'fresh not run'}.|results/tietrim_1311_20261111/TRADEOFF.csv; results/tietrim_1311_20261111/SAFE_TIES.json|

Detected copy errors arise from window extensions, spurious alignments and unpunctured source edits, so the minimum chart-repair count need not equal the number of planted edits. {'The frozen rule was tested on120 new plants' if fresh else 'None of the eight rules qualifies for the fresh test'}, and no readable Eye text or Eye key fit appeared.
'''
    (ROOT/'notes/pending/step1311_IDEAS_ROWS.md').write_text(pending)
    clock('documentation_checkpoint',report_words=len(note.split()),pending_written=True)

if __name__=='__main__':run()
