"""Render compact LAWPLACE2 receipts and the authorized fact65 hand-off."""
from lp1331_common import *
import csv
import io

def tsv(name,fields,rows):
    out = io.StringIO()
    w = csv.DictWriter(out,fields,delimiter='\t',lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    (R/name).write_text(out.getvalue())

def run():
    clock('documentation_before')
    assert read(R/'AUDIT.json')['status']=='PASS'
    verify()
    d,s2 = read(R/'DIAGNOSIS.json'),read(R/'STAGE2.json')
    misses = []
    for r in d['misses']:
        q = {k:r[k] for k in ('law','language','index','book')}
        for lang in LANGS:
            q[lang+'_outside'] = '; '.join(f'{s} {v["direction"]} by {v["distance"]:.6g} (value{v["value"]}; [{v["interval"][0]:.6g},{v["interval"][1]:.6g}])'
                for s,v in r['outside'][lang].items())
        misses.append(q)
    tsv('PILOT1329_MISSES.tsv',['law','language','index','book','en_outside','fi_outside'],misses)
    tsv('LOBO.tsv',['law','language','book','total','own_language_accepted','union_accepted','F','G2','G3','R'],
        [{k:r[k] for k in ('law','language','book','total','own_language_accepted','union_accepted')}|r['marginal_accepted']
         for r in d['leave_one_book_out']])
    tsv('BOOK_SPREAD.tsv',['law','language','statistic','medians','within_book_IQR','median_range','mean_within_IQR','median_range_over_mean_IQR'],
        [{k:json.dumps(v,sort_keys=True) if isinstance(v,dict) else v for k,v in r.items()} for r in d['spreads']])
    coverage = ', '.join(f'{law} {s2["confusion"]["en"][law][law]}/{s2["confusion"]["fi"][law][law]}' for law in LAWS)
    sep = s2['separation']
    separation = '; '.join(f'{r["generated"]} accepted by {r["accepted_by"]}: {r["counts"]["en"]}/{r["counts"]["fi"]} (limit {r["limit"]}/10)' for r in sep)
    total = sum(r['accepted'] for r in s2['coverage'])
    failed_checks = [f'{r["law"]}/{r["language"]} own-law {r["accepted"]}/10 (needs 9/10)' for r in s2['coverage'] if r['accepted']<9]
    failed_checks.extend(f'{r["generated"]}→{r["accepted_by"]}/{lang} {count}/10 (maximum {r["limit"]}/10)'
        for r in sep for lang,count in r['counts'].items() if count>r['limit'])
    failed_text = '; '.join(failed_checks)
    conf = ['|Generated \\ accepted|L1249|W4|W8|GEN-N|GEN-W4|C0nd|',
            '|---|---:|---:|---:|---:|---:|---:|']
    conf.extend('|'+law+'|'+'|'.join(f'{s2["confusion"]["en"][law][target]}/{s2["confusion"]["fi"][law][target]}' for target in LAWS)+'|' for law in LAWS)
    eye = read(R/'EYE.json') if s2['gate_pass'] else None
    if eye:
        counts = ', '.join(f'{s}={eye["values"][s]}' for s in STATS)
        answer = f'**Fresh coverage and separation gates PASS ({total}/120 own-law acceptances). Eye verdict {eye["verdict"]}: '+(', '.join(eye['accepted_laws'])+' accept.' if eye['accepted_laws'] else 'no tested law accepts.')+f'** One Eye computation gives **{counts}**. No readable Eye text appeared; no key or plaintext was fitted.'
        ep = ['|Law|Accept EN/FI|F percentile EN/FI|G2 EN/FI|G3 EN/FI|R EN/FI|',
              '|---|---|---:|---:|---:|---:|']
        for item in eye['placements']:
            ep.append('|'+item['law']+'|'+'/'.join('yes' if item['by_language'][lang] else 'no' for lang in LANGS)+'|'+'|'.join('/'.join(f'{item["placements"][lang][s]["percentile"]:.2f}' for lang in LANGS) for s in STATS)+'|')
        eye_section = '\n\n**One Eye measurement.** '+counts+'. Percentiles are empirical midranks among600/law/language; endpoints and less/equal counts are in [EYE](../results/lawplace2_1331_20261116/EYE.json). A through W8 alone is weak:1329 W8 was accepted by GEN-N5/10 in both languages. These finite prior placements give no universal family exclusion.\n\n'+'\n'.join(ep)
        if eye['verdict']=='B':
            constraint = 'The return counts accept only random-reader/free-move practice laws; the frozen Eye solver run must not assume readers3j on this evidence.'
            nxt = 'Validate the solver on fresh random-reader practice packets under the accepted move laws before using that layout in any otherwise-authorized Eye run.'
        elif eye['verdict']=='A':
            constraint = 'At least one3j practice law accepts the return counts; this is conditional compatibility, with W8-only acceptance weak because random-reader laws overlap.'
            nxt = 'Validate the solver on fresh packets from the accepted practice laws, retaining reader-layout alternatives where W8 overlaps random readers.'
        else:
            constraint = 'None of the six tested practice laws accepts the Eye return counts under this validated source prior; this supplies no hard family cut or reader-layout selection.'
            nxt = 'Test a source hypothesis independent of the repaired-S3/T template on fresh solver practice packets, without reopening return-count calibration.'
        fact_outcome = f'Gate PASS; one Eye read/computation gives **{counts}; verdict{eye["verdict"]}**, accepted laws '+(', '.join(eye['accepted_laws']) or 'none')+'.'
    else:
        answer = f'**The fresh gate fails; the return-count line is closed.** Own-law coverage is {total}/120 overall. Failed checks: **{failed_text}**. Stage 3 is skipped: **zero Eye reads**, no new Eye counts/percentiles or A/B/C verdict. No readable Eye text appeared; no key or plaintext was fitted.'
        eye_section = ''
        constraint = 'The final return-count coverage/separation gate failed and the line is closed; no3j, random-reader or free-move compatibility verdict is validated for the Eyes.'
        nxt = 'Validate solver recovery on fresh random-reader practice packets as a reader-layout sensitivity check, without reopening the closed return-count line.'
        fact_outcome = '**Fresh gate FAIL; return-count line closed. Zero Eye reads; no new Eye counts, percentiles or A/B/C verdict.**'
    rulehash = pin(R/'RULE.json')['sha256']
    phash = pin(R/'PROTOCOL.json')['sha256']
    note = f'''# LAWPLACE2 — step1331, lane3

{answer}

**Diagnosis, existing data only.** The nine 1329 union misses are five G2, two F and two R; exact values, both rectangles and exceedance distances are in [misses](../results/lawplace2_1331_20261116/PILOT1329_MISSES.tsv). Median book shifts are generally small: the median ratio of book-median shift to within-book IQR is 0.0923, range 0–1.0 (maximum is discrete L1249/FI/G2); they do not establish systematic book shift.
Four 99% marginals do not promise 99% joint coverage; finite 300-packet tails and a three-miss PG74793 cluster remain plausible. [LOBO](../results/lawplace2_1331_20261116/LOBO.tsv) on all 3,600 packets gives union coverage 135–149/150 and same-language coverage 132–147/150 across 24 folds. There are four books total, two per language: each fold trains on the other three books as separate EN/FI rectangles, then evaluates the fourth. [All 48 median/IQR comparisons](../results/lawplace2_1331_20261116/BOOK_SPREAD.tsv) retain each statistic/law/language; no new diagnosis packets or Eye input.

**Frozen fix.** Balanced eight-book calibration: 150 new packets/book/law/language, 600/law/language, 7,200 total; central 99.5% linear marginal quantiles (.0025,.9975), inclusive endpoints, same-language four-count rectangle then EN/FI union. No extra padding. Unchanged 1329 counters, key samplers and 1279 repaired-S3/T(q=.75) construction; only book routing changes. [Rule](../results/lawplace2_1331_20261116/RULE.json) sealed before all new packets, SHA256 `{rulehash}`; [protocol](../results/lawplace2_1331_20261116/PROTOCOL.json) sealed before pilot, `{phash}`. No retuning or dropped comparisons.

**Fresh pilot.** Two unused books/language, five packets/book/law: EN *The Beast in the Cave*, *The Nameless City*; FI *Kana, joka hautoi ankanpoikia*, *Kapteeni John Adams kadonnut*. [Source receipt](../results/lawplace2_1331_20261116/SOURCES.json) records the historical/title/provider/body/distributed-text alias checks against the spent books. Both English works share an author; no author independence or population-wide book robustness is claimed. Gutenberg HTTP503 forced public Wikisource fallback before plants/freeze. Own-law EN/FI acceptances out of10: **{coverage}**. Separation EN/FI out of10: **{separation}**. Full multi-label confusion table, every cell EN/FI out of10:

{chr(10).join(conf)}{eye_section}

**Solver hand-off.** {constraint} All conclusions depend on the specified source/key priors. No authenticated text, hard law/width cut, Tier2 promotion or recovery permission; the98%+proven-equivalence gate stays unchanged.

**Verification and scope.** The unchanged 1329 protocol hash, all 3,600 calibration vectors and 120 pilot grades replay exactly; four new pure +1/3j plants give F=0 and glyph relabelling preserves all four counts. The new 7,320 vectors/grades and 24 independent physical/history/glyph/seed controls pass. An [additive audit wrapper](../results/lawplace2_1331_20261116/AUDIT_CORRECTION.json) fixes only tuple-versus-JSON-list comparison; frozen code and grades stay unchanged. Start 2026-11-16T17:22:00Z; [clocks](../results/lawplace2_1331_20261116/CLOCK.jsonl) charge UTC elapsed conservatively under the two-hour cap, one worker/thread. [Manifest](../results/lawplace2_1331_20261116/MANIFEST.json) seals ignored bulk in generated/lp1331. No private/historical-answer access, other job/clone/process intervention, login/game/contact/post/install/settings/power/event-log access; old bulk and shared ledger/map untouched.

NEXT: {nxt}
'''
    (ROOT/'notes/LAWPLACE2_20261116.md').write_text(note)
    fact = f'''65. **Controlled measurement — LAWPLACE2_1331.** {fact_outcome} Exact1329 protocol,3,600 vectors/120 grades, four pure+1/3j F0 controls and glyph invariance pass. Existing-data LOBO union135–149/150; median book-shift/within-book-IQR0.0923, max1.0; fiveG2/twoF/twoR pilot misses do not establish systematic book shift. Frozen balanced eight-book central99.5% calibration:150/book/law/language,7,200 packets, unchanged repaired-S3/T(q=.75), then120 packets on two unused alias-checked Wikisource books/language. Own-law EN/FI out of10: **{coverage}**. Separation EN/FI: **{separation}**. Every required coverage/separation check is mandatory; no retuning. New7,320 vectors/grades plus24 independent physical/history/glyph/seed controls pass. Conditional source/key-prior result only; W8 overlaps random-reader laws, so W8-only A would be weak. No readable Eye text, fitted key, Tier2 or recovery credit; owner98%+proven-equivalence gate unchanged. [Report](LAWPLACE2_20261116.md), [freeze](../results/lawplace2_1331_20261116/PROTOCOL.json), [pilot](../results/lawplace2_1331_20261116/STAGE2.json), [audit](../results/lawplace2_1331_20261116/AUDIT.json).

'''
    facts_path = ROOT/'notes/EYE_FACTS.md'
    facts = facts_path.read_text()
    assert '\n65. ' not in facts, 'FACT65_ALREADY_EXISTS'
    marker = '## Constraints for the solver lanes\n'
    assert facts.count(marker)==1
    constraint_lines = f'\n- **LAWPLACE2_1331, lanes1–2:** {constraint}\n  Keep all source/key-prior qualifications and the98%+proven-equivalence gate; this count screen supplies no new hard constraint or Eye-run authorization. See fact65.\n'
    facts = facts.replace(marker,fact+marker+constraint_lines)
    facts_path.write_text(facts)
    summary_outcome = (f'The fresh gate passed with {total}/120 own-law acceptances and Eye verdict {eye["verdict"]}; no readable Eye text appeared.'
                       if eye else f'The fresh gate failed with {total}/120 own-law acceptances, closing the return-count line with zero Eye reads; no readable Eye text appeared.')
    pending = f'''# Step1331 — pending Tier1 rows for lane1

LAWPLACE2 replayed the prior protocol, diagnosed weak tail and joint coverage, and froze a balanced eight-book calibration with central 99.5% marginal intervals before a 120-packet fresh pilot. {summary_outcome}

|Tier|ID|Idea and result|Control and limit|Receipt|
|---|---|---|---|---|
|1|LAWPLACE2-DIAG1331|Nine prior misses: fiveG2/twoF/twoR; median book shift0.0923 IQR; systematic book shift unproved.|3,600 existing packets,24 LOBO folds, union135–149/150; two books/language.|[Diagnosis](../LAWPLACE2_20261116.md)|
|1|LAWPLACE2-GATE1331|{fact_outcome} Own-law EN/FI: {coverage}.|7,200 balanced calibration packets; frozen99.5% marginals; fresh120 on four alias-checked books; {separation}.|[Pilot](../../results/lawplace2_1331_20261116/STAGE2.json)|

NEXT: {nxt}
'''
    pending_path = ROOT/'notes/pending/step1331_IDEAS_ROWS.md'
    pending_path.parent.mkdir(parents=True,exist_ok=True)
    assert not pending_path.exists()
    pending_path.write_text(pending)
    clock('documentation_checkpoint',report_words=len(note.split()),fact=65,readable_eye_text=False)

if __name__=='__main__':
    run()
