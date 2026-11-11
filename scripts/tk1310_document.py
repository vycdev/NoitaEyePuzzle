"""Write the task-owned report, fact57 and pending Tier1 rows."""
from tk1310_common import *
import csv

def prose_spaces(text):
    saved=[]
    def protect(m):
        saved.append(m.group());return chr(0xE000+len(saved)-1)
    text=re.sub(r'\[[^\]]*\]\([^\n]*?\)|`[^`]*`|(?:generated|results|scripts|notes)/[^\s;,]+',protect,text)
    text=re.sub(r'(?<=[a-z])(?=[0-9±])|(?<=[0-9])(?=[a-z])|(?<=[0-9])(?=[A-Z][a-z])',' ',text)
    for i,value in enumerate(saved):text=text.replace(chr(0xE000+i),value)
    return text

def run():
    clock('documentation_before')
    hand=read(R/'TIE_CORE.json');stage=hand['calibration_stage'];cal=read(R/('MAIN.json' if stage=='main' else 'PILOT.json'))
    pilot=read(R/'PILOT.json');s3=read(R/'EYE_S3.json');u=read(R/'EYE_U.json');common=read(R/'EYE_COMMON.json')
    rows=[json.loads(s) for s in (G/f'{stage}.jsonl').read_text().splitlines()]
    caps=sum(r['pipeline'].get('enumeration_capped',False) for r in rows)
    valid=sum(r['pipeline']['status']=='EXACT_MINIMUM' for r in rows)
    uncapped=read(R/'UNCAPPED.json')
    uv=uncapped['pooled'].get('b_intersection')
    uncapped_text=f"On the{uv['n']} uncapped cases the exact all-repair intersection has{uv['zero_wrong']} zero-wrong plants; this subset is conditional on runtime completion." if uv else 'No uncapped cases support an exact all-repair calibration.'
    short={'a_selected':'(a) selected','b_intersection':'(b) intersection','c_random':'(c) random'}
    table=[]
    for rule,v in hand['per_rule_rates'].items():
        ci=v['zero_wrong95']
        table.append(f"|{short[rule]}|{v['zero_wrong']}/{v['n']} ({100*ci[0]:.2f}–{100*ci[1]:.2f}%)|{v['mean_wrong_pairs']:.3f}|{v['mean_free_classes']:.3f}|")
    maxhalf=max(v['mean_pair_fraction_projected_halfwidth'] for v in pilot['precision'])
    if stage=='main':
        stage_text=f"Pilot60 passes; main{len(rows)} plants is sized to the measured clock ({pilot['planned_main_per_source']} per law/language/source; target100). Main uses fresh seeds and excludes the pilot."
    else:
        failed=[v for v in pilot['precision'] if v['mean_pair_fraction_projected_halfwidth']>.02]
        stage_text=f"Mandatory pilot stop: main0. {len(failed)}/36 rule/arm precision forecasts exceed±.02 at the clock-sized main ({pilot['planned_main_per_source']} plants per source arm); maximum projected halfwidth{maxhalf:.4f}." if failed else 'Mandatory pilot stop: main0 because fewer than90% of plants obtained an exact repair minimum.'
    feature=read(R/'FEATURES.json')['rows']
    distances=[v for v in feature if v['rule']=='b_intersection' and v['feature']=='distance']
    feature_text='No Stage3 feature claim: the pilot stop prevents main calibration.'
    if distances:
        feature_text='Descriptive intersection pair-error fractions by true-puncture distance: '+', '.join(f"{v['bin']}:{v['wrong_fraction']:.3%}" for v in distances)+'. Pair observations are dependent; this is not a validated predictor.'
    note=f"""# TIECORE — step1310, lane3

**Use the {hand['free_classes']}-class S3 intersection as a conditional copies-only hypothesis, with its measured contamination attached. No rule passes the95%-zero-wrong requirement.** No readable Eye text appeared; no Eye key fit, decoder or recovery-gate run occurred.

|Eye repair family|Core classes / pairs|Union classes / pairs|Branch-dependent positions|
|---|---:|---:|---:|
|S3, all940|724 /641|649 /798|111|
|U, capped5000|611 /1081|537 /1260|95|
|Every S3 and every listed U|724 /641|—|—|

S3 membership changes in body4(E3):27 and bodies6/7/8(E4/W4/E5):28 each; U in body4:20, body5:15 and bodies6/7/8:20 each. Repairs themselves remain in their1267 domains. Every S3 branch has651 classes: selected rank1–940, tied throughout; every listed U has540. The unions happen to be transitive but are alternative-branch diagnostics, never joint assertions. All three cores pass exact chart closure and shared-state/fork disequalities. The S3 core retains177 independent copy ties over background rank126; its303 total independent ties leave724 classes, **73 more than1279**. [Exact partitions and branches](../results/tiecore_1310_20261111/STAGE1.json).

The requested duplicate search finds no exact predecessor measurement. Replay reproduces18 ciphertext windows, all940 optima and canonical hash,651/153/529 selected counts, two1279 seeds bit-exactly and all-law supplied-key round trips. The faster equivalent chart test passes360 tiny three-way and6016 full-size checks. Frozen public inputs, code hashes and controls are in [STAGE0](../results/tiecore_1310_20261111/STAGE0.json) and [FAST_CORRECTNESS](../results/tiecore_1310_20261111/FAST_CORRECTNESS.json).

**Blind practice calibration ({stage}, {len(rows)} plants).** Exact1279 A27/83-card L1249, W8 and C0nd; EN/FI; P and1274 T(q1/2); the same two different-letter punctures after simultaneous full-copy projection. This is a fixed synthetic rate anchor, not an estimated Eye edit process. Reuse the four1279 public works, excluding1298 reservations; fresh seeds, alternate books. Detector, minimum physical punctures, branch ranking and core rules are frozen; no planted upper bound or true window enters repair. All unordered tied pairs are scored after the blind partition hash is sealed. [Protocol](../results/tiecore_1310_20261111/PROTOCOL.json).

{stage_text} Exact minima finish in{valid}/{len(rows)}; alternative enumeration caps in{caps}/{len(rows)} (5000 count or20s time). Capped intersections are listed-only and earn no all-minimum or success credit. {uncapped_text} Unresolved minima are excluded from tie scoring. Precision forecasts concern the **mean per-plant wrong-pair fraction**, not any-error incidence.

|Rule|Zero wrong plants (conservative pooled95)|Mean wrong pairs|Mean free classes|
|---|---:|---:|---:|
{chr(10).join(table)}

Every law/language/source row, imposed pair counts, class costs and marginal exact95 intervals are in [CALIBRATION.csv](../results/tiecore_1310_20261111/CALIBRATION.csv). Pooled intervals above average Bonferroni arm bounds, allowing paired sources across laws; original naive pooled-binomial fields are working summaries only. {feature_text} No source/key-prior result authenticates actual Eye letters.

**Hand-off:** [TIE_CORE.json](../results/tiecore_1310_20261111/TIE_CORE.json) contains the explicit724 classes and303 spanning ties (641 transitive pairs), per-rule/per-arm error rates and new coordinate-based class indices. Lanes1–2 should use it instead of one selected651-class branch for the conditional copies-only comparison; it is a measured, contaminated hypothesis, not a safe hard certificate. A frozen Eye decode still requires the standing98%+proven-equivalence gate. No named letters or new solver permission follow.

Start07:45:24Z; UTC seconds charged against9000s, one worker; initial disk10.76GiB, launch floor6GiB. Per-plant summaries only under ignored generated/tk1310; no other lane/job outputs, private fixture, game, account or system settings accessed. Source-scoring replays and seals pass [VERIFICATION](../results/tiecore_1310_20261111/VERIFICATION.json); historical pins remain unchanged.

NEXT: Benchmark retractable copy constraints in the detected-ties solver arm on fresh Eye-faithful plants.
"""
    note=prose_spaces(note)
    (ROOT/'notes/TIECORE_20261111.md').write_text(note)
    keys=['law','language','source','rule','n','zero_wrong','zero_wrong_share','zero_wrong95_low','zero_wrong95_high','mean_wrong_pairs','mean_wrong_pair_fraction','mean_free_classes','mean_pairs','mean_independent_ties','enumeration_caps']
    with (R/'CALIBRATION.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=keys,lineterminator='\n');w.writeheader()
        for arm in cal['arms']:
            for rule,v in arm['rules'].items():
                row={k:arm[k] for k in ('law','language','source')};row.update(v);ci=row.pop('zero_wrong95');row.update(rule=rule,zero_wrong95_low=ci[0],zero_wrong95_high=ci[1]);w.writerow(row)
    means='; '.join(f"{short[k]} {v['zero_wrong']}/{v['n']} zero-wrong, {v['mean_free_classes']:.2f} mean classes" for k,v in cal['pooled'].items())
    fact=f"""57. **Exact conditional core and controlled contamination — TIECORE1310:** all940 minimum S3 repairs intersect to **724 classes/641 tied pairs**, compared with each branch's651 classes; union649 classes/798 pairs. Class membership depends on the branch at111 positions (body4:27; bodies6/7/8:28 each). The capped5000 U list gives core611/1081, union537/1260,95 varying positions; S3-and-listed-U common core is exactly S3's724/641. All cores pass shared-state/fork disequalities and exact chart closure; alternative unions are never imposed jointly. Control:18 windows/all940 hash and651/153/529 selected geometry replay; two1279 plants bit-exact, all-law round trips,360 tiny three-way and6016 full-size fast/original checks. Blind L1249/W8/C0nd × EN/FI × P/T(q1/2), two1279 punctures, {stage}{len(rows)}: {means}; {caps} enumeration caps, listed-only intersections explicitly marked. {stage_text} No rule earns95%-zero-wrong success, readable Eye text, key fit, decoder or gate credit. Use the **conditional724-class S3 core**, costing73 classes versus1279, with measured contamination attached. [Report](TIECORE_20261111.md), [machine hand-off](../results/tiecore_1310_20261111/TIE_CORE.json), [calibration](../results/tiecore_1310_20261111/CALIBRATION.csv).

"""
    fp=ROOT/'notes/EYE_FACTS.md';text=fp.read_text();header='## Constraints for the solver lanes\n'
    assert '\n57. ' not in text and text.count(header)==1,'FACT57_ALREADY_EXISTS'
    constraint='\n- **TIECORE1310, lanes1–2:** use the724-class S3 intersection in [TIE_CORE.json](../results/tiecore_1310_20261111/TIE_CORE.json) for the conditional copies-only rung and an otherwise-authorized frozen Eye run. Remap all other ties by position coordinates:1279 class indices no longer apply. No calibrated rule achieves95% zero-wrong plants; even this core has measured contamination, so retain source-premise guards and do not infer authentication or Eye-run authorization. Never union repairs. See fact57.\n'
    fp.write_text(text.replace(header,prose_spaces(fact)+header+prose_spaces(constraint)))
    pending=f"""# Step1310 — Tier1 rows for lane1

|Step|Tier|Idea|Result|Evidence|
|---|---|---|---|---|
|1310|1|Intersect every minimum physical-cell repair before forming Eye copy classes|S3 core724/641pairs; union649/798;111 branch-dependent positions. Capped U core611/1081; union537/1260;95 varying. Common core724/641. All cores pass necessary closure.|notes/TIECORE_20261111.md; results/tiecore_1310_20261111/STAGE1.json|
|1310|1|Measure blind detector/repair position-pair contamination on Eye-faithful practice puzzles|{stage}{len(rows)}; {means}. No95%-zero-wrong rule; caps{caps}; main{'0, mandatory pilot stop' if not read(R/'PILOT.json')['gate_passed'] else str(len(rows))}. No readable Eye text or gate credit.|results/tiecore_1310_20261111/TIE_CORE.json; results/tiecore_1310_20261111/CALIBRATION.csv|

We found which copy-based letter ties survive every equally small repair, leaving724 conditional letter classes instead of651. Fresh practice messages show that selecting or intersecting minimal repairs can still impose wrong letter ties, so the exact solver must keep this source premise conditional.
"""
    (ROOT/'notes/pending/step1310_IDEAS_ROWS.md').write_text(prose_spaces(pending))
    write(R/'BULK_MANIFEST.json',dict(files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and not any(k in p.parts for k in ('tmp','cache'))],packets_stored=False))
    dump('REPRODUCE',dict(commands=['/Users/vycdev/eyeloop/venv/bin/python -B scripts/tk1310_run.py stage0','/Users/vycdev/eyeloop/venv/bin/python -B scripts/tk1310_run.py stage1','/Users/vycdev/eyeloop/venv/bin/python -B scripts/tk1310_verify.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/tk1310_calibrate.py freeze','/Users/vycdev/eyeloop/venv/bin/python -B scripts/tk1310_calibrate.py pilot','Only if PILOT gate passes: /Users/vycdev/eyeloop/venv/bin/python -B scripts/tk1310_main.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/tk1310_finish.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/tk1310_document.py'],notes='For a later rerun set a new START in a task copy. Keep the captured protocol/code pins and original timed receipts. Timed alternative lists replay by recorded firstK with a larger verification-only budget. Main/feature stages are mandatory stops if pilot fails. The unused original main seed namespace overlaps pilotT; the prospective main wrapper corrects it before sampling. Document writer is single-use against fact57.'))
    clock('documentation_checkpoint',note_words=len(note.split()),calibration_stage=stage,plants=len(rows))

if __name__=='__main__':run()
