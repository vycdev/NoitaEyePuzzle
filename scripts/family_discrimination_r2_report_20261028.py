"""Render recorded results into the report and requested shared records."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import time

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/family_discrimination_r2_20261028'
GEN=OUT/'generated'
def read(n):return json.loads((OUT/n).read_text())
def write(n,x):(OUT/n).write_text(json.dumps(x,indent=2)+'\n')
def p(x):return f'{x:.6f}'

def polish(text):
    replacements={
        'Tier1':'Tier 1','Tier2':'Tier 2','Round1':'Round 1','Round2':'Round 2','round1':'round 1','round2':'round 2',
        'at least14/18':'at least 14/18','the45-minute':'the 45-minute','The18 timing':'The 18 timing',
        'projected1,027.03seconds':'projected 1,027.03 seconds','at18:03:46UTC':'at 18:03:46 UTC',
        'about**':'about **','seconds**':' seconds**','nominal.12':'nominal 0.12','exact36-pair':'exact 36-pair',
        'lengths98/':'lengths 98/','totaling1,027characters':'totaling 1,027 characters','Gutenberg1400/':'Gutenberg 1400/',
        'active98%':'active 98%','integer1..135':'integer 1..135','all36 aligned':'all 36 aligned',
        'equations`':'equations `','of83elements':'of 83 elements','uses256':'uses 256',',512 rank':', 512 rank',
        ',1,024 joint':', 1,024 joint','and256 independent':'and 256 independent','at1/1027and':'at 1/1027 and',
        'capped100':'capped at 100','independent1,024plants':'independent 1,024 plants','laws,`':'laws, `',
        'is<.05':'is <0.05','/18,929,664':'/ 18,929,664',',18,432matched':', 18,432 matched',
        ',18separate':', 18 separate','and18excluded':'and 18 excluded','are1EN/1FI':'are 1 EN/1 FI',
        'Frozen75%':'Frozen 75%','Joint:**':'Joint: **','required14/18':'required 14/18',
        'difference**':'difference **','/36,972characters':'/ 36,972 characters','direct88-column':'direct 88-column',
        'is**':'is **','nominal.05':'nominal 0.05','at**':'at **','explicitly`':'explicitly `',
        'rank1/1025=.000975610':'rank 1/1025 = 0.000975610','are[1,1,0,1]':'are [1,1,0,1]',
        'all2775same-component':'all 2,775 same-component','rank5/5':'rank 5/5','in32eligible':'in 32 eligible',
        'and9/9commutation':'and 9/9 commutation','cap100':'cap 100','p is.702439-.943415':'p is 0.702439–0.943415',
        'p is1':'p is 1','rejection of`':'rejection of `',"body's[":"body's [",'from`generic':'from `generic',
        'to`cycle83':'to `cycle83','becomes.105366':'becomes 0.105366','V8pool1':'V8 pool 1',
        'workers1':'workers 1','rejected`.git':'rejected `.git','remote`main`':'remote `main`',
        'laws,18432plants/18432matched':'laws, 18,432 plants / 18,432 matched',
        'power7/18':'power 7/18','successes11/18,8/18,11/18,11/18,9/18':'successes 11/18, 8/18, 11/18, 11/18, 9/18',
        'controlFAILED':'control FAILED','leaders8':'leaders 8','Bonferroni9joint':'Bonferroni 9 joint',
        'joint.702439-.943415':'joint 0.702439–0.943415','corrected1':'corrected 1','remains98%plus':'remains 98% plus',
        'uses18432plants and18432matched':'uses 18,432 plants and 18,432 matched','is7/18':'is 7/18',
        'controlfailed':'control failed','18432plants+18432matched':'18,432 plants + 18,432 matched',
        'nulls,18power':'nulls, 18 power','Independent16524feature':'Independent 16,524 feature',
        'and36972physical':'and 36,972 physical','256plants':'256 plants','2048plants':'2048 plants',
        'F1-F5,2048':'F1-F5, 2048','splits,ranks,Bonferroni9and':'splits, ranks, Bonferroni 9 and',
        'at least14/18':'at least 14/18',
    }
    for before,after in replacements.items():text=text.replace(before,after)
    return text

def main():
    result=read('RESULTS.json');power=read('POWER.json');protocol=read('PROTOCOL.json');nulls=read('NULLS.json');robust=read('ROBUSTNESS.json');aud=read('SELF_AUDIT.json');ind=read('INDEPENDENT_FEATURE_AUDIT.json');phys=read('PHYSICAL_AND_LINEAR_CONTROLS.json')
    rows=result['rows'];leaders=result['leaders'];control='passed' if result['control_behaved'] else 'FAILED';pw='passed' if power['joint_pass'] else 'FAILED'
    next_task='Build and validate a synthetic-only family discriminator that selects isomorph passages by the same rule used for A-E, with fresh keys and independent source books.'
    if not leaders:next_task='Test whether independent English/Finnish source priors explain the joint failure of the frozen nine-law comparison, using synthetic controls only.'
    # All manifest inputs are explicitly named task artifacts. Never traverse the publication clone.
    names=[]
    for law in protocol['laws']:
        names += [law+'_'+s+'.json' for s in ('features','nulls','checks')]
    names += ['simulate_'+str(i)+'.log' for i in range(1,9)] + ['seal.log','physical_controls.log','power.log','observe.log','results.log']
    manifest={}
    for name in names:
        f=GEN/name
        if f.exists():
            b=f.read_bytes();manifest[str(f.relative_to(ROOT))]=dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
    write('GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(x['bytes'] for x in manifest.values()),excluded='Repository-local publication clone/git objects and empty temporary directory; no traversal or historical-answer hashing. Regenerate named experiment artifacts with REPRODUCE.md.'))
    preserved={}
    for name,pin in protocol['pins'].items():
        b=(ROOT/name).read_bytes();new=dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest());assert new==pin,name;preserved[name]=new
    assert hashlib.sha256((OUT/'PROTOCOL.json').read_bytes()).hexdigest()==read('FREEZE.json')['protocol_sha256']
    write('PRESERVATION.json',dict(protocol_matches_freeze=True,pins=preserved,AGENTS_modified=False,private_fixture_or_historical_answer_access=False,eye_read_count=read('OBSERVED.json')['eye_read_count']))
    table='\n'.join('| '+r['law']+' | '+p(r['round1_joint'])+' | '+p(r['round2_joint'])+' | '+p(r['round2_corrected'])+' | '+r['decision']+' |' for r in rows)
    featuretable='\n'.join('| '+r['law']+' | '+' | '.join(p(x) for x in r['feature_p'])+' |' for r in rows)
    powertable='\n'.join(f"| F{i} | {power['features']['F'+str(i)]['successes']}/18 | {100*power['features']['F'+str(i)]['fraction']:.1f}% | {'passes' if power['features']['F'+str(i)]['pass75'] else 'does not pass'} |" for i in range(1,6))
    robusttable='\n'.join('| '+r['law']+' | '+' | '.join(p(robust[r['law']][k]['corrected']) for k in ['without_F1','without_F2','without_F3','without_F4','without_F5','opening_excluded'])+' |' for r in rows)
    nulltable='\n'.join(f"| {r['law']} | {nulls[r['law']]['raw_reject05']}/2048 | {nulls[r['law']]['corrected_reject05']}/2048 | {p(nulls[r['law']]['joint_p_quantiles'][2])} |" for r in rows)
    elapsed=time.time()-datetime(2026,10,28,17,56,35,tzinfo=timezone.utc).timestamp()
    pooled=sum(v['reject05'] for v in aud.values());pooln=sum(v['n'] for v in aud.values())
    note=f'''# Family discrimination, round 2 — October 28, 2026

**No readable Eye text appeared; no plaintext or key was fitted.** Nine laws received **2,048 fresh supplied-key nine-message plants each**, plus equally many matched nulls. The frozen joint discrimination power check **{pw}: {power['joint_successes']}/18 ({100*power['joint_fraction']:.1f}%)**, against a requirement of at least14/18. The known-disfavored generic-shuffle control **{control}** its frozen criterion. The formal corrected rule leaves **{len(leaders)} leaders**: {', '.join('`'+s+'`' for s in leaders) or 'none'}. “Leader” means only that this conditional predictive check did not reject the sampled law; it is not a probability that the law is the cipher. **The failed power/control checks and F3 selection mismatch do not support choosing a solver family from this ranking.**

## Freeze, clock and scope

Owner/orchestrator Tier1, conservative UTC start **2026-10-28T17:56:35Z**, hard limit **14,400 awake seconds including delivery**. The [protocol](../results/family_discrimination_r2_20261028/PROTOCOL.json) was hashed at **{read('FREEZE.json')['utc']}**, before generating any plant or reading a new Eye statistic: SHA-256 `{read('FREEZE.json')['protocol_sha256']}`. This is within the45-minute freeze cap. The18 timing plants were subsequently generated, excluded from all distributions and power counts, and projected1,027.03seconds for the fixed main sample. There was no resizing. See [pilot](../results/family_discrimination_r2_20261028/PILOT.json), [UTC checkpoints](../results/family_discrimination_r2_20261028/CLOCK.jsonl) and [monotonic checkpoints](../results/family_discrimination_r2_20261028/MONOTONIC_CLOCK.jsonl).

The initial UTC seconds were conservatively incorporated into a persistent monotonic baseline at18:03:46UTC; later launches/checkpoints and own-child timeouts use monotonic time. The Mac never sleeps. This is not a power/event-log measurement or a claim of reconstructing historical Windows awake clocks. Research/report checkpoint: **{datetime.now(timezone.utc).isoformat()}**, about**{elapsed:.1f}seconds** after the conservative start; checks and publication remain inside the same cap.

No interrupted round-2 draft was found in the targeted filename discovery; the round-1 generator, source functions, protocols and original rankings were reused. The first filename-only discovery across results was broader than the exact-path rule; it read no private fixture, raw/truth or historical-answer content. Subsequent input access was confined to the named allowlist. No broad scratch search occurred. [Scope](../results/family_discrimination_r2_20261028/SCOPE.json).

The same all-template nominal.12 character-edit source, exact36-pair opening tree and lengths98/102/117/101/136/123/118/119/113 were retained, totaling1,027characters per set. EN27/FI30 alternate, balanced in every split. Public normalized Gutenberg1400/11940 corpus objects are byte-pinned; four English and one Finnish natural roots limit the prior. Main source draws are shared across laws; eighteen power cases therefore contain two common source draws with independent family keys, not eighteen independent books. No source, parameter, framing or weight was selected after observing new target values. All nine messages and the A-E geometries were already exposed historically; this is not a held-out Eye test or a new cipher SIGNAL. The active98%-plus-proven-equivalence recovery gate is unchanged and receives zero credit.

## The five frozen measurements

1. **F1, complete repeat-gap shape.** The full same-label consecutive-gap empirical CDF at every integer1..135, plus repeat abundance. Its scalar discrepancy gives half the weight to mean standardized squared CDF error and half to repeat-count error. This uses the whole finite gap shape rather than selecting a peak after observation.
2. **F2, first rejoin and duration.** Across all36 aligned message pairs after their opening mismatch: normalized first-rejoin delay, first equality-run duration, fraction with no rejoin, and longest equality run. No rejoin is censored at the remaining horizon.
3. **F3, necessary common-rotation defects.** The fixed published A-E windows contribute equations`phi(y)-phi(x)=delta_map` over the field of83elements. Exact graph potentials and modular elimination measure forced equalities between distinct label coordinates, cycle-equation rank, within-map arrow conflicts, and commutator failures. No Eye arrow values were needed to define this feature, so it was retained. A zero obstruction does not certify a simultaneous all-different rotation embedding, and this calculation does not fit a cipher key.
4. **F4, successive gaps.** Within the same message and label: successive-gap correlation, normalized absolute difference, equal-gap fraction and abundance of gap pairs.
5. **F5, isolated-mismatch spacing.** A mismatch bracketed by literal equality on both sides is isolated. Measure its abundance and the mean, variation and short/long tails of spacings between such centers within each aligned message pair.

The exact coordinates, denominator/empty-case conventions, distances and opening-excluded variant are in the frozen protocol and source. Each law uses256 metric-training,512 rank-reference,1,024 joint-calibration and256 independent self-audit plants. Distances use population SD floored at1/1027and squared standardized terms capped100. Reference upper ranks are inclusive with add-one; the joint nonconformity is the largest negative log feature rank, calibrated on the independent1,024plants. Thus the five-feature dependence is calibrated jointly, not treated as five independent p-values. Across the nine laws,`corrected=min(1,9*raw_joint)`; a law is disfavored exactly when this is<.05. Per-feature p-values below are uncorrected diagnostics.

## Sealed simulation and controls

**18,432 main plants /18,929,664 encoded characters**,18,432matched nulls,18separate power plants and18excluded timing plants. Every main packet and null checks the opening tree and absence of adjacent doubles. All per-law feature distributions, nulls and sample controls were hashed in [Stage2 seal](../results/family_discrimination_r2_20261028/STAGE2_SEAL.json) **before** the sole Eye read. The automatic power evaluator and all supplied-key checks also finished before observation. The two power plants per law are1EN/1FI, generated separately from timing/main packets; their true law must rank strictly above the median of the other eight laws.

| Feature | Successful known plants | Fraction | Frozen75% criterion |
| --- | ---: | ---: | --- |
{powertable}

Joint:**{power['joint_successes']}/18**; required14/18. The features remain frozen regardless of this result. A feature failing the criterion has not demonstrated the requested discrimination power; no low-power feature was dropped or retuned. Eighteen source-coupled cases do not estimate population power precisely. [All per-law power ranks](../results/family_discrimination_r2_20261028/POWER.json).

Independent Python occurrence/run calculations and modular graph algebra agree with JavaScript on **{ind['feature_cells']:,} feature cells**, maximum absolute difference**{ind['max_abs_error']:.3g}**. A separate card-to-slot physical encoder verifies **36 packets /{phys['characters']:,}characters** against the production slot-to-card implementation. A direct88-column modular system independently verifies forced-coordinate collisions for one plant per law. Positive common-rotation packets have zero collision/map/commutation defects, arbitrary label renaming leaves the defects unchanged, and one changed arrow creates a detected obstruction. [Feature audit](../results/family_discrimination_r2_20261028/INDEPENDENT_FEATURE_AUDIT.json), [physical and linear controls](../results/family_discrimination_r2_20261028/PHYSICAL_AND_LINEAR_CONTROLS.json).

Self-audit raw joint rejection is**{pooled}/{pooln}={100*pooled/pooln:.2f}%** at nominal.05, without retuning. The per-law audit and ties are retained in [self-audit](../results/family_discrimination_r2_20261028/SELF_AUDIT.json). Finite inclusive-rank ties can make the procedure conservative.

## Eye observation and comparison with round 1

`data/derived/messages.json` was read exactly once, at**{read('OBSERVED.json')['utc']}**, after the sealed distributions and control evaluation. Both previously declared opening variants were computed in that one in-memory pass; later analyses use only [recorded feature vectors](../results/family_discrimination_r2_20261028/OBSERVED.json). No search, decoder, language score, fitted Eye model/key, readable candidate or recovery gate was run.

Round1 values below are its secondary fresh-validated raw joint ranks. Round2 uses five different features and an explicit nine-law multiplicity correction; these are not like-for-like improvements or additional independent evidence to multiply into round1.

| Law | Round1 joint | Round2 raw joint | Round2 corrected joint | Frozen decision |
| --- | ---: | ---: | ---: | --- |
{table}

| Law | F1 p | F2 p | F3 p | F4 p | F5 p |
| --- | ---: | ---: | ---: | ---: | ---: |
{featuretable}

The generic control is explicitly`generic_swap1_50`, the original near-class generic common-shuffle law with one swap and half-active letters; it is not an arbitrary newly chosen generic baseline. The criterion was disfavored after correction **or** tied for lowest raw joint rank. It **{control}**. The combined power criterion **{pw}**. Any failed validation limits whether these formal non-rejections can guide solver selection; no retrospective threshold, feature deletion, source change or control relabeling repairs that failure. [Ranking](../results/family_discrimination_r2_20261028/RANKING.csv), [results](../results/family_discrimination_r2_20261028/RESULTS.json).

**Why this round does not resolve the families.** F3 has the minimum per-feature rank1/1025=.000975610 for every law, while F1/F2/F4/F5 do not look unusual. The known Eye A-E windows were historically selected as isomorph passages; the frozen same-coordinate windows in unmodified synthetic sources were not selected or conditioned that way. Including map-validity conflicts in F3 therefore compares a selected target with unselected synthetic windows. Exact algebra verifies the obstruction calculation but cannot repair that selection mismatch. The Eye F3 values are[1,1,0,1]: all2775same-component label pairs are forced to collide in the common-rotation relaxation, rank5/5, zero map conflicts in32eligible column pairs, and9/9commutation failures. The already-sealed training vectors show that the zero map-conflict component reaches the squared-distance cap100 in every law. This is a post-observation interpretation of recorded vectors, not a new test or revised feature. [F3 diagnosis](../results/family_discrimination_r2_20261028/F3_POSTHOC_DIAGNOSIS.json).

With F3 omitted under the **predeclared** sensitivity analysis, raw joint p is.702439-.943415 and every corrected p is1. The primary formal rejection of`generic_swap2_50` therefore does not establish useful family discrimination. No posthoc F3 deletion is substituted for the frozen primary result.

## Matched nulls and robustness

Nulls shuffle only unprotected positions within each message, retaining the exact body multiset, openings including the first fork, all five A-E block positions and no adjacent doubles. They preserve whatever aligned block patterns the paired plant contains; the unchanged source is not modified to force five valid isomorphs into every synthetic packet. Because all F3 inputs are protected, **F3 is identical in each matched pair** and cannot distinguish that shuffle. Its nonzero null rejection rate, if present, is merely the paired plant's own baseline outlier rate. These are structural controls, not recovery-null plaintexts or readability tests.

| Paired null law | Raw joint rejects<.05 | Corrected rejects<.05 | Median raw joint p |
| --- | ---: | ---: | ---: |
{nulltable}

The predeclared leave-one-feature-out results recalibrate the joint score with the same training/reference/calibration splits. The opening-excluded variant removes each body's[0,opening_length) from repeat features and starts pair summaries after both body openings. Later A-E windows remain unchanged. Values below include the same nine-law correction; these are sensitivity diagnostics, with no extra discovery claim across the six analyses.

| Law | Without F1 | Without F2 | Without F3 | Without F4 | Without F5 | Openings excluded |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
{robusttable}

[Null receipt](../results/family_discrimination_r2_20261028/NULLS.json), [robustness](../results/family_discrimination_r2_20261028/ROBUSTNESS.json).

Excluding openings changes the formal single disfavoured law from`generic_swap2_50` to`cycle83_swap3_50` (corrected p=.043902); generic swap2 becomes.105366. This sensitivity reinforces the failed-validation conclusion rather than supplying a new family exclusion.

## Preservation and delivery

One executor, no subagents; one sequential Node process with V8pool1 or Python with numerical-library workers1, plus a waiting own-child controller. All helpers terminate on completion; no busy waiting, package installation or download was needed. All task outputs, temporary/cache locations and publication files stay repository-local. No private fixture/historical answer, game/saves/login/contact/external research post, other-process action, system/power settings or power/event logs were accessed. Historical source/corpus pins and frozen protocol hashes pass [preservation](../results/family_discrimination_r2_20261028/PRESERVATION.json).

No pending idea-row files remained: the preceding anchor-site run had already integrated/deleted them. This run updates the five-sentence daily summary, adds nine Tier1 rows and the expressly requested research-map entry without promoting Tier2. AGENTS.md is unchanged and receives no Completed section. The original index rejected`.git/index.lock` creation; publication uses a separate repository-local checkout based on remote`main`, where the preceding anchor closeout was already published. [Publication setup](../results/family_discrimination_r2_20261028/PUBLICATION_SETUP.json).

Compact receipts/code are retained; bulk distributions, nulls, supplied keys/text controls and logs remain ignored with a [size/hash manifest](../results/family_discrimination_r2_20261028/GENERATED_MANIFEST.json). [Exact commands and environment](../results/family_discrimination_r2_20261028/REPRODUCE.md). Map tests, artifact-budget checks and final commit/push are recorded in the delivery receipts under the same four-hour cap.

NEXT: {next_task}
'''
    (ROOT/'notes/FAMILY_DISCRIMINATION_R2_20261028.md').write_text(polish(note))
    summary=[
        "Earlier on October 28, long correct cribs recovered synthetic texts, while an opening-only attack remained impractical.",
        "We then compared nine proposed message-making rules using 18,432 artificial nine-message sets and equally many matched random controls.",
        f"The new combined test recognized the generating rule above the typical competing rule in {power['joint_successes']} of eighteen checks, {'meeting' if power['joint_pass'] else 'missing'} the required discrimination target.",
        f"After correction for nine comparisons, {len(leaders)} rules remain formal leaders, and the generic control {'behaved as required' if result['control_behaved'] else 'failed its validation check'}.",
        "No readable Eye text appeared, and the next proposed task is to validate a discriminator that selects artificial isomorph passages in the same way as the puzzle passages."
    ]
    ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();first=old.split('\n\n',1)[1]
    ledger_rows='\n'.join(f"| 2026-10-28 / Tier1 | {r['law']}: F1-F5 distinguish its frozen source/key prior. | 2048 plants +2048 matched nulls, 2 independent power cases; frozen training/reference/calibration. | {'UNCLEAR: formally disfavored, validation failed' if r['decision'].startswith('disfavored') else 'UNCLEAR: formal leader, not identification'}; raw joint={p(r['round2_joint'])}, nine-law corrected={p(r['round2_corrected'])}. | Round1={p(r['round1_joint'])}; power/control limits and full feature ranks in [report](FAMILY_DISCRIMINATION_R2_20261028.md). |" for r in rows)
    section=f'''## Family discrimination round 2 — October 28, 2026

Owner/orchestrator Tier1; no Eye fit or readable output, zero recovery-gate credit. Five frozen features, exact round1 source/framing, nine laws,18432plants/18432matched nulls; protocol hashed before plants, distributions sealed before the sole Eye-statistic read. Joint discrimination power{power['joint_successes']}/18 ({pw}); F1-F5 successes{','.join(str(power['features']['F'+str(i)]['successes'])+'/18' for i in range(1,6))}; generic control{control}. Formal leaders{len(leaders)}, using Bonferroni9joint p<.05 for disfavour. F3 alone is extreme for all laws; selected Eye isomorphs versus unselected fixed-coordinate plant windows create a selection mismatch. Leaving F3 out gives raw joint.702439-.943415, all corrected1; the opening-excluded formal rejection changes laws. No validated solver-family preference follows. All failures and powerless features retained. [Protocol](../results/family_discrimination_r2_20261028/PROTOCOL.json), [full report](FAMILY_DISCRIMINATION_R2_20261028.md), [ranking](../results/family_discrimination_r2_20261028/RANKING.csv).

| Date / tier | Hypothesis and expected observation | Test | Result and numerical receipt | Limits / comparison |
| --- | --- | --- | --- | --- |
{ledger_rows}

No interrupted round2 draft found; round1 generator/protocols reused. Pending idea rows were already integrated by the prior published task. Owner recovery rule remains98%plus certified equivalence; no AGENTS Completed section or Tier2promotion. Original index read-only; isolated publication checkout based on the preceding published anchor closeout. Initial overly broad filename-only discovery is disclosed; no private/answer content accessed. All task/temp/bulk writes local; no game/login/contact/external post/settings/power logs or unrelated-process action.

NEXT: {next_task} New owner/orchestrator direction required; not started here.

'''
    ledger.write_text('\n'.join(summary)+'\n\n'+polish(section)+first)
    mapfile=ROOT/'data/research-map.json';data=json.loads(mapfile.read_text());data['updated']='2026-10-28'
    data['scope']+=' The owner explicitly requested the October28 round2 family-discrimination entry; this is a conditional predictive screen with recorded power/control limits, not a Tier2 promotion.'
    node=dict(id='family-discrimination-round-two',parent='stateful',kind='test',status='inconclusive',title='Nine-law round-two discrimination has limited validated power',description='Five frozen key-free measurements compare nine supplied-key priors; expose the observed features only after simulation sealing.',entryCondition='Round1 six cycle83 leaders, generic reader-anchored and two-swap references, and the original near-class generic one-swap half-active control; same public all-template char/.12 source and common-reset framing.',rule='Before any plants or new Eye feature values, freeze F1-F5,2048plants/law,splits,ranks,Bonferroni9and controls; seal before the sole Eye-statistic computation. Disfavoured iff corrected joint p<.05. Known-law joint power needs at least14/18 above-median ranks.',observed=f"18432plants+18432matched nulls,18power cases; joint power{power['joint_successes']}/18 ({pw}); generic control{control}; formal leaders{len(leaders)}. Independent{ind['feature_cells']}feature cells and{phys['characters']}physical characters pass. No readable Eye text, key fit or recovery-gate credit.",limits='All-nine previously exposed target; A-E window geometry selected historically. Conditional priors from two public books/four EN and one FI roots. Non-rejection is not identification; failed power/control checks limit family selection. F3 contrasts selected Eye isomorph windows with unselected fixed-coordinate plant windows, a selection mismatch; all laws have minimum F3 rank. It is preserved in every matched null. No validated solver-family preference, universal family exclusion or Tier2 promotion.',next=next_task,revisitWhen='A materially stronger synthetic-only discriminator passes a frozen known-family power check across independent source books before any new target feature selection.',evidence=[dict(path='notes/FAMILY_DISCRIMINATION_R2_20261028.md',label='Frozen experiment, complete ranking, controls and limits'),dict(path='results/family_discrimination_r2_20261028/PROTOCOL.json',label='Pre-plant feature/source/null/rank freeze'),dict(path='results/family_discrimination_r2_20261028/RANKING.csv',label='All per-feature and joint ranks'),dict(path='results/family_discrimination_r2_20261028/POWER.json',label='Separate known-law discrimination power')])
    for key in ['title','description','entryCondition','rule','observed','limits','next','revisitWhen']:node[key]=polish(node[key])
    assert not any(n['id']==node['id'] for n in data['nodes']);data['nodes'].append(node)
    mapfile.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    readme=ROOT/'README.md';text=readme.read_text();brief=f"**Unsolved; round2 family discrimination leaves {len(leaders)} formal leaders and {'passes' if power['joint_pass'] else 'fails'} its power target.** The [October28 comparison](notes/FAMILY_DISCRIMINATION_R2_20261028.md) uses18432plants and18432matched nulls under five predeclared measurements. Joint known-law discrimination is{power['joint_successes']}/18; the generic control{control.lower()}. Ranks are conditional source-prior checks, not cipher probabilities. No readable Eye text, key fit or recovery-gate credit. The [earlier crib study](notes/ANCHOR_SITE_CRIB_FEASIBILITY_20261028.md) still needs long correct cribs; no opening-only attack is ready. F3 selection mismatch prevents a validated solver-family preference. Next: selection-matched synthetic discrimination."
    lines=text.split('\n\n');lines[1]=polish(brief);readme.write_text('\n\n'.join(lines))
    write('REPORT_CHECKPOINT.json',dict(utc=datetime.now(timezone.utc).isoformat(),elapsed_s=elapsed,remaining_s=14400-elapsed,python=platform.python_version(),node=subprocess.check_output(['node','--version'],text=True).strip(),next=next_task))
    print(json.dumps(dict(leaders=len(leaders),joint_power=power['joint_successes'],control=control,report='notes/FAMILY_DISCRIMINATION_R2_20261028.md')))

if __name__=='__main__':main()
