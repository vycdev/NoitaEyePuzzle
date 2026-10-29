"""Render compact task-owned report and lane1 handoff from sealed receipts."""
import sys
sys.dont_write_bytecode=True
import run as R

def fmt(x):return f'{x:.6g}'
def span(z):return f"{fmt(z['median'])} [{fmt(z['central95'][0])}, {fmt(z['central95'][1])}]"
def cp(z):return f"{z['k']}/{z['n']} [{100*z['CP95'][0]:.4f}%, {100*z['CP95'][1]:.4f}%]"
def misses(z):
    bad=[]
    for name,d in [('b',z['scalars']['b']),('S2',z['S2']),('C6',z['C6'])]:
        if not d['inside']:bad.append(name+(' high' if d['central95'][0]>d['eye'] else ' low'))
    return ', '.join(bad) or 'joint-tail shortage only'

def main():
    R.verify_pins();R.clock('Report before');I=R.read('IDEAS.json');screen=R.read('SCREEN.json');confirm=R.read('CONFIRM.json');lo=R.read('LOBO.json');check=R.read('CHECKS.json');pilot=R.read('PILOT.json');bits=R.read('KEY_BITS.json');N=sum(sum(v['n'] for v in cell.values()) for cell in check['cohorts'].values())
    lines=[
    '# Idea marathon 10: the (b, C6, S2) corner — October 29, 2026','',
    '**No readable Eye plaintext appeared. Overall frozen reading: WEAK; no CORNER LEAD.** UR, a non-deck weighted output bank, reaches the triple corner frequently but fails S2 containment and every structure item. SR, an eight-site anchored deck, retains structure but overshoots flatness/C6 and has too many returns. This identifies a synthetic marginal-reinforcement route to the corner, not a compatible Eye cipher.','',
    'Owner/orchestrator step101, lane2, Tier1. Start **2026-10-29T12:01:26+00:00**, cap10,800 measured-awake seconds including closeout. The owner declares this Mac never sleeps; charge is max(UTC elapsed, monotonic elapsed plus setup). Stage1 sealed after574.196s, below its30-minute cap. Every stage is checked/checkpointed in [CLOCK.jsonl](../results/marathon10_20261029/CLOCK.jsonl).','',
    'The [protocol](../results/marathon10_20261029/PROTOCOL.json) was sealed **before any new plant**, SHA-256 **`2494b1587ce6607f0222e19d4e1303faf1641f14347e89286797c52332f420e4`**. Only historical key replay occurred before sealing. Namespace101010000 covers validation; pilot starts101011000, screen101100000, confirmation101200000, independent selection101290001. All draws are retained; there is no score-selected source, tuning or replacement.','',
    'One executor used four new personas: **packet-traffic modeller, industrial servo engineer, database replication engineer and statistical-mechanics modeller**. The10 prior marathon notes/catalogs and exact IDEAS/map scopes were reviewed; none contains these four persona names. **20 ideas,12 encoders,10 new scoped mechanisms,2 extensions;8 preflight rejections,0 validation kills.** “New” refers to the exact repository scope, not worldwide novelty. [IDEAS](../results/marathon10_20261029/IDEAS.json), [overlap receipts](../results/marathon10_20261029/OVERLAP.json).','',
    '## Frozen mechanics and reuse','',
    'The unchanged step90/92 arm-A sampler, key factory, iteration58 detector, S2 implementation and card-v2 scorer are imported, never rewritten. The step93 C6 `measure` function is imported directly from lane1, read-only, and called only for C6 on synthetic arrays. Card SHA is151a873abb487725e5c14b0fb7111d3be36359bb4823c98aa10bf64a5217faeb. Only stored card values and supplied b=110.9041095890411, C6=32.5091324, S2=66/1152 and drop48/1120 are accessed; zero raw/cached Eye reads or hashes.','',
    'All sources use the same9 pinned public books: EN1400/1342/5186, FI11940/13691/13920/36190/7000/45046. Every screen/confirm cohort is halfEN/halfFI and includes all9books, with paired identical source draws across encoders. No displaced-copy, continuation-removal or shared-book-window source study is run. No k-cycle action study is run.','',
    'Mechanical updates emit from an injective bank. The common guard, when needed, exchanges the previous output label out of the reader bank with the smallest non-read site. Fixed homophones use disjoint two-label pools and skip the previous label; UR explicitly excludes it. All guard/state operations are known to the supplied-key decoder. Message-specific changes begin at tick25, after every required fork. Every packet validates the entire36-relation opening tree.','',
    'Saved step94 metadata replayed512 m12/m16 keys, with all512 same-law hashes exact. Across14,592 per-letter actions per size, displacement means are21.0157621 for m12 and26.7428728 for m16. MB matches the latter in its stationary m4/m28 mixture, high probability0.5735053607123387. Equal m8/m24 mixture has mean25.6659814,4.03% below the m16 target; context occupancies and the deliberately altered anchored/fixed layers are not silently called exact displacement matches. [Calibration](../results/marathon10_20261029/CALIBRATION.json).','',
    '| ID | Block / exact law | New | Prior |',
    '| --- | --- | --- | --- |']
    for x in I['ideas']:
        if x['status']=='KEEP':lines.append(f"| {x['id']} | {x['block']}: {x['name']} | {'yes' if x['new_scoped'] else 'extension'} | {x['frozen_prior']} |")
    lines += ['', 'Each encoder has a full paragraph spec, corner rationale, overlap citation and frozen prior in IDEAS.json/PROTOCOL.json. The eight unexecuted rejections are X01 k-cycles and X02–X04 lane1 source studies (scope); X05 exact RG (duplicate); X06 unguarded arbitrary output action (doubles); X07 independent key at tick0 (opening violation); X08 naked fixed substitution (doubles/near-flatness failure). They receive zero new experimental coverage.','',
    'HF is the intended fixed plaintext-frequency leakage test, but its frozen one-quarter layer **fails empirical near-flatness**: full flatness central95 is[190.521908,389.657254], above the stored155.446933; b is also too high and S2 is124–257. It is CUT, not claimed to satisfy the near-flatness requirement. UR preserves scalar flatness compatibility through mild fixed label preferences, but its bias is label-weight reinforcement rather than recovered plaintext-frequency leakage.','',
    '## Validation and power','',
    '**96/96 validation packets pass**,8 per encoder,98,592 characters: exact supplied-key roundtrip,labels0..82,no adjacent doubles,exact Eye body lengths,all36 openings and S2 opportunities1152/1120. No encoder was repaired after seeing validation results.','',
    f"The binding pilot has64 each m8/m20/full: S2(m8>m20) U={fmt(pilot['S2_m8_gt_m20']['U'])}, p={pilot['S2_m8_gt_m20']['p']:.12g}; b(full<m8) U={fmt(pilot['b_full_lt_m8']['U'])}, p={pilot['b_full_lt_m8']['p']:.12g}. **PASS** bothp<.01. The frozen count gate corner>=6/128 has exact binomial P=.0444083737595 at true2% and.990699952815 at10%. This is a power calculation, not a family-wide or multiple-menu significance test. [VALIDATION](../results/marathon10_20261029/VALIDATION.json), [PILOT](../results/marathon10_20261029/PILOT.json).",'',
    '## Fresh screen:128 per encoder','',
    'Corner means b>=110.904109589 and S2<=66 in the **same** packet; triple adds C6>=32.5091324. PROMOTE is triple>=4/128 OR corner>=6/128, with zero doubles. Scalars use inclusive ranks4/125. No structure counts were computed for cut encoders. B-tail uses the exact stored b. All probability counts have two-sided exact Clopper–Pearson95 intervals in SCREEN.json, including the displayed b/corner/triple counts and marginal tail counts.','',
    '| ID | b tail/128 | b median | S2 median | C6 median | Corner/128 | Triple/128 | Opposite m12/m16 | Reading / marginal misses |',
    '| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |']
    for id,z in screen['cells'].items():
        opp='/'.join('yes' if z['opposite_direction'][m]['opposite'] else 'no' for m in ['m12','m16'])
        lines.append(f"| {id} | {z['b_tail']['k']} | {fmt(z['scalars']['b']['median'])} | {fmt(z['S2']['median'])} | {fmt(z['C6']['median'])} | {z['corner']['k']} | {z['triple']['k']} | {opp} | {z['reading']}; {misses(z)} |")
    lines += ['', 'Opposite compares the two median changes with the saved step94 arm-A m12 and m16 separately; opposite means their product<0. WP is opposite to m16 in the unhelpful b-down/S2-up direction. UR alone has the desired b-up/S2-down movement against **both** references. Individual descriptive changes are fixed in SCREEN.json; no direction was selected after the screen. SR qualifies through triple4, despite corner4<6. Only UR/SR promote, so no top-three cap or surplus is invoked. [SCREEN](../results/marathon10_20261029/SCREEN.json).','',
    '## Fresh confirmation:256 per promoted encoder','',
    'Full card-v2 uses scalar ranks7/250 and each structure frequency>=26/256, plus zero doubles. JOINT also requires66 inside S2 ranks7/250. CORNER LEAD requires corner>=13, triple>=5 and JOINT. NONE requires corner<=5; other complete outcomes are WEAK. Drop48 is descriptive and cannot rescue JOINT.','',
    '| Encoder | Corner / exact95 interval | Triple / exact95 interval | b median [central95] | C6 | S2 | Drop48 | JOINT | LOBO flips | Frozen reading |',
    '| --- | --- | --- | --- | --- | --- | --- | --- | ---: | --- |']
    for id,z in confirm['cells'].items():
        lines.append(f"| {id} | {cp(z['corner'])} | {cp(z['triple'])} | {span(z['scalars']['b'])} | {span(z['C6'])} | {span(z['S2'])} | {span(z['drop48'])} | {'PASS' if z['JOINT'] else 'FAIL'} | {lo[id]['flips']}/9 | {z['reading']} |")
    lines += ['', '**Overall WEAK.** Both confirmed encoders read WEAK; neither passes JOINT. UR demonstrates that the triple corner is possible without carried shared post-split deck state, but it under-returns (S2[5,33]), fails T_b and loses every structure item. SR keeps frequent passage/map structure but b/flatness/bc/EW_b fail, S2[69,325] lies above66 and C6[50.5114,1704.8265] is excessive. Neither is a full compatible mechanism or new cipher SIGNAL.','',
    '| Full-card item | Stored Eye / threshold | UR interval or hits/256 | SR interval or hits/256 |',
    '| --- | --- | --- | --- |']
    for k,v in R.C.SCALARS.items():
        lines.append('| '+k+' | '+fmt(v)+' | '+' | '.join(f"[{fmt(confirm['cells'][id]['scalars'][k]['central95'][0])}, {fmt(confirm['cells'][id]['scalars'][k]['central95'][1])}] {'PASS' if confirm['cells'][id]['scalars'][k]['inside'] else 'FAIL'}" for id in ['UR','SR'])+' |')
    for k,v in R.C.THRESHOLDS.items():
        lines.append('| '+k+' | '+str(v)+' | '+' | '.join(str(confirm['cells'][id]['card']['structure'][k]['hits'][0]) for id in ['UR','SR'])+' |')
    lines += ['', 'UR has0/256 joint structure packets; SR has'+str(confirm['cells']['SR']['card']['joint'][0])+'/256. Counts are certified lower-bound closure counts capped at69 for the threshold, with UNKNOWN status preserved. No timed closure cap occurred. CONFIRM.json supplies each structure-hit and joint-structure exact95 interval. Both cohorts have zero doubles.','',
    '| Encoder | English corner / triple of128 | Finnish corner / triple of128 |',
    '| --- | --- | --- |']
    for id,z in confirm['cells'].items():
        lines.append(f"| {id} | {z['language']['en']['corner']['k']} / {z['language']['en']['triple']['k']} | {z['language']['fi']['corner']['k']} / {z['language']['fi']['triple']['k']} |")
    lines += ['', 'All nine leave-one-book-out splits are retained in LOBO.json with b-tail intervals and central95 endpoints. UR contains stored b in every split; SR excludes it on the low side in every split. **0/9 flips each.** These overlapping splits are descriptive robustness checks, not nine independent binomial trials.','',
    '| Encoder | Fisher vs step94 m16(0/256) | step94 m20(1/256) | step98 m16(0/256) | step98 m20(3/256) |',
    '| --- | ---: | ---: | ---: | ---: |']
    for id,z in confirm['cells'].items():lines.append('| '+id+' | '+' | '.join(f"{z['Fisher_descriptive'][key]['two_sided_p']:.9g}" for key in ['step94_m16','step94_m20','step98_m16','step98_m20'])+' |')
    lines += ['', 'Fisher tests are two-sided and descriptive after selecting this menu and promotion. Saved step92 m16(0/256) gives the same p as the two saved m16 references. The reference rates were read unchanged from per-packet step92/94 receipts and step98 CELLS; none was redrawn. Statistical corner enrichment cannot substitute for failed full-card/S2 compatibility.','',
    '## Mechanical bits and interpretation','',
    'There is **no lead**, hence no compatible-model key-size inference. Every encoder has a mechanical parameter-support bound and per-letter action-alphabet bound in KEY_BITS.json. For m transpositions the exact unconditioned perturbation support is N_m=sum unsigned-Stirling(83,83-d) over d<=m,d=m mod2; the scoreboard convention uses log2(number of per-letter actions), not12m as if transposition sequences were distinct permutations. Legality rejection, shared factors, guards and PRNG support can lower or transform these bounds. No key was fitted and recovered restrictions are0bits.','',
    '| Confirmed encoder | Mechanical upper bits EN / FI | Per-letter action upper bits |',
    '| --- | --- | --- |']
    for id in ['UR','SR']:
        b=bits['encoders'][id]['cells'];lines.append(f"| {id} | {fmt(b['27']['mechanical_parameter_upper_bits'])} / {fmt(b['30']['mechanical_parameter_upper_bits'])} | {fmt(b['27']['per_letter_action_alphabet_upper_bits'])} |")
    lines += ['', 'UR’s action bound concerns the complete output-bank order, not an inferred small deck perturbation; its fixed favorite-label set is the mechanical reinforcement layer. Mechanical bounds are not entropy estimates or counts of distinct cipher functions.','',
    '## Independent validation, correction and delivery','',
    f"**{N:,} fresh supplied-key packets /{N*1027:,} characters** pass roundtrip/geometry/no-double checks. An independent physical scatter decoder re-decodes **{check['physical_packets']} packets /{check['physical_characters']:,} characters**,16 per confirmed encoder. Step98 fresh b/S2 code and an independent NumPy C6 cross-dot identity rescore32 seeded-random confirmation packets: maximum absolute error **{check['max_abs_error']:.12g}<1e-9**; all S2/drop counts and opportunities exact. Every scientific/code/source/card/historical pin is unchanged. [CHECKS](../results/marathon10_20261029/CHECKS.json).",'',
    'The sealed reporter initially assumed `book` was an integer; the unchanged source returns `{id,language,start}`. All512 confirmation packets and full-card scores were already complete when LOBO grouping raised TypeError. The frozen file and all data stay unchanged; a separate metadata adapter groups by `book.id` and finishes the same frozen summaries/audit. [IMPLEMENTATION_CORRECTION](../results/marathon10_20261029/IMPLEMENTATION_CORRECTION.json) pins the existing data and adapter. No plant, setting, threshold, output or verdict was replaced/regraded.','',
    'One Python controller and at most one awaited single-thread Node child ran, numerical/UV pools1; all helpers exited. No installation or download occurred. All new temp/cache/bulk outputs are task-local and ignored, with a committed size/SHA [manifest](../results/marathon10_20261029/GENERATED_MANIFEST.json) and exact [reproduction instructions](../results/marathon10_20261029/REPRODUCE.md). Stage clocks include preparation, waits and delivery.','',
    'No unknown-key recovery, actual-input fit, readable Eye text, recovery-gate credit, cipher SIGNAL or Tier2 promotion is claimed. The98%-plus-proven-equivalence gate is unchanged. No private fixture, scratch traversal, historical plaintext answer, game/save/login, contact/external research post, other-process intervention, system/power setting change or power/event-log access occurs. Lane1 supplies only read-only pinned public books/C6 code. IDEAS/README/AGENTS/maps and other pending files are untouched; no research-map build is run. [Step101 handoff](pending/step101_IDEAS_ROWS.md) contains the20 rows and two-sentence summary for lane1. Artifact-budget and Git checks are recorded in DELIVERY.json and Git history.','',
    'NEXT: Test weak label anchoring in an m20 deck for retained card-v2 structure and increased triple-corner frequency on paired synthetic plants.'
    ]
    (R.ROOT/'notes/MARATHON10_20261029.md').write_text('\n'.join(lines)+'\n')
    pending=['# Step101 lane2: Tier1 handoff','',
    'Twelve encoders from20 ideas produced two promotions; weighted-bank UR confirmed100/256 corners and77/256 triple corners, while anchored-deck SR confirmed6/256 of each. Both fail full card-v2 plusS2, so the frozen overall reading is WEAK; no readable Eye text, compatible lead, recovery credit or new cipher SIGNAL appeared.','',
    '| Tier1 row | Hypothesis / frozen prior | Expected observation / test | Result / numerical line |',
    '| --- | --- | --- | --- |']
    for x in I['ideas']:
        id=x['id']
        if x['status']=='KEEP':
            s=screen['cells'][id];r=f"screen128 b-tail{s['b_tail']['k']},S2median{fmt(s['S2']['median'])},C6median{fmt(s['C6']['median'])},corner{s['corner']['k']},triple{s['triple']['k']};{s['reading']}"
            if id in confirm['cells']:
                z=confirm['cells'][id];r+=f";confirm256 corner{z['corner']['k']},triple{z['triple']['k']},JOINT fail,LOBO0/9,{z['reading']}"
            pending.append(f"| 2026-10-29 / Tier1 / IM10-{id} | {x['name']};{x['frozen_prior']};{'new scoped' if x['new_scoped'] else 'extension'} | Reach corner and C6 threshold without doubles;8 validation,128 paired screen,256 fresh confirm only if promoted. | UNCLEAR / {r}. [report](../MARATHON10_20261029.md), [receipts](../../results/marathon10_20261029/SCREEN.json). |")
        else:pending.append(f"| 2026-10-29 / Tier1 / IM10-{id} | {x['name']} | Preflight scope/duplicate/mechanical check. | KILL preflight: {x['reason']};0 new execution/negative coverage. [catalog](../../results/marathon10_20261029/IDEAS.json). |")
    p=R.ROOT/'notes/pending/step101_IDEAS_ROWS.md';p.parent.mkdir(exist_ok=True);p.write_text('\n'.join(pending)+'\n')
    R.clock('Report checkpoint')
if __name__=='__main__':main()
