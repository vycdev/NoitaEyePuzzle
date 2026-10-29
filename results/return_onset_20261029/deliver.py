"""Compact reporting and lane1 ledger integration; no new experiments."""
from common import *
import re

NEXT='Test sparse block edits that preserve the copied motifs on fresh m8 synthetic sources, with a frozen onset power gate and joint b/C6/S2 check.'

def fmt(v):
    if v is None:return 'missing'
    return f'{v:.6g}' if isinstance(v,float) else str(v)
def interval(z):return f"{fmt(z['median'])} [{fmt(z['central95'][0])}, {fmt(z['central95'][1])}]; {'in' if z['Eye']['inside'] else 'out'}"

def report():
    clock('Delivery before report')
    p=obj(OUT/'PROTOCOL.json');red=obj(OUT/'REDTEAM.json');eye=obj(OUT/'EYE_ONSET.json')['profile'];saved=obj(OUT/'SAVED_ONSET.json');rob=obj(OUT/'ROBUSTNESS.json');pilot=obj(OUT/'PILOT.json');screen=obj(OUT/'SCREEN.json');confirm=obj(OUT/'CONFIRM.json');val=obj(OUT/'VALIDATION.json')
    lines=['# Return onset — October 29, 2026','',f"**Frozen readings: {red['reading']} / {confirm['reading']}. No readable Eye plaintext appeared.** The independent recount agrees exactly, and the late onset survives all four cluster cuts. Block edits pass their onset power test and bring the Eye’s timing and return count inside two screen distributions, but no cell reaches the corner/triple promotion threshold. No confirmation or full structure-card run is authorized by those counts.",'',
      '## Freeze, scope and clock','',f"Owner/orchestrator step106, lane1, Tier1. Start **{START.isoformat()}**; protocol freeze **{p['frozen_utc']}**, SHA-256 `{(OUT/'PROTOCOL.sha256').read_text().strip()}`. The three-hour measured-awake cap includes setup, validation and delivery. CLOCK.jsonl checks before and checkpoints after stages; charge is the greater of UTC and monotonic elapsed on the owner-declared never-sleep Mac. Namespace base106000000 is disjoint from76–105. No new encoder/action law, fitted key, recovered Eye text, recovery-gate credit, cipher SIGNAL or Tier2 promotion.",'',
      'The sole raw Eye read was after protocol freeze. Only the frozen first-mismatch/diagonal-lag counts, onset ratios, pair onsets, cluster cuts and ranks are computed. Other Eye comparisons use already-published card/C6 constants. A cached copy supports independent verification; no other Eye statistic or detector is run. Step103’s direction was descriptive; this step now pre-registers **onset late**, without converting reused Eye data into a fresh independent discovery. The owner98%-plus-certified-equivalence recovery gate remains unchanged.','',
      'The fresh onset implementation imports no historical statistic code. Its outputs and ranks were sealed in FRESH_SEAL.json before reference outputs/code were opened. Historical source, key, codec, C6 mask/code, totalEye(trial,.6), SAMPLER.diff and lane2 card-v2 scorer are unedited and hash-pinned; IMPLEMENTATION_COMMITMENT.json seals the wrapper and loaded dependencies before new plants. The unchanged card-v2 structure rule is at least10% threshold hits; an implementation note clarifies the protocol’s compressed JOINT wording before plants.','',
      'One Python controller awaits one single-thread Node generation worker, with numerical/UV/V8 pools set to1. A brief read-only cut-summary Python process overlapped a waiting controller and its Node child; this created three task processes briefly, although only two were doing work. Subsequent computation was serialized. No helper is detached or left running. All task/temp/cache/bulk writes stay in this clone; other-clone reads are allowlisted. No step104/105 research directory is read or written.','',
      '## Independent red-team','',f"**Exact match: {red['checks']} comparisons, {red['packets']} saved packets, zero differences.** Required complete cohorts:92m8=256,98m16=256,96A0=192. All64 diagonal lag counts, opportunities, five bins, S2 and E8 agree with authenticated step103 profiles for every saved packet, exceeding the required three cohorts; all11 E8 distributions/ranks agree with SAVED_REFERENCE.json. All7 consumed saved packet files authenticate; none is missing, skipped, regenerated or substituted.",'',
      f"Eye lag bins1–4/5–8/9–16/17–32/33–64 are **{' / '.join(map(str,eye['bins']))}**. S2=66/1152; **E8=15/66={eye['E8']:.8f}**. Among29 eligible pairs with any primary return,9 start at or before8: **P8=9/29={eye['P8']:.8f}**, median onset **14**. All36 pairs are eligible. Pair collapse reduces repeated returns within a pair; it does not make pairs independent or deduplicate one event shared by several pairs.",'',
      'Ranks below are inclusive add-one **lower-tail** ranks; two-sided ranks and exact numerator counts are in SAVED_ONSET.json. Central95 intervals use inverse empirical ranks; being below an endpoint need not give an add-one rank below.025 in a small subset.','',
      '| Cohort | n | E8 median [central95] | Eye E8 lower rank | Eye P8 lower rank | S2≤100 subset n; E8 lower rank |',
      '| --- | ---: | --- | ---: | ---: | --- |']
    for name,z in saved['cohorts'].items():
        e=z['E8'];a=z['S2_matched_E8'];matched=f"{a['n']}; "+(fmt(a['Eye']['lower_add_one']) if 'Eye' in a else 'unavailable (<20)')
        lines.append(f"| {name} | {e['n']} | {fmt(e['median'])} [{fmt(e['central95'][0])}, {fmt(e['central95'][1])}] | {fmt(e['Eye']['lower_add_one'])} | {fmt(z['P8']['Eye']['lower_add_one'])} | {matched} |")
    lines+=['',f"**REPLICATED:9/9 arm-A cohorts have Eye E8 below their2.5th-percentile endpoints. ROBUST: {red['cluster_pass_count']}/4 cuts pass in both92m8 and92m16.** No FRAGILE qualification is needed. The wider96A2 source comparison contains Eye E8 after S2 matching, underscoring source dependence. These are prior-conditional ranks, not independent pair trials or a universal cipher-family exclusion.",'',
      '| Dropped cluster | Eye E8 / P8 / median onset / S2 | m8 E8 / P8 lower ranks | m16 E8 / P8 lower ranks |',
      '| --- | --- | --- | --- |']
    for i,name in enumerate(['E1/W1/E2','W2/W3','E3','E4/W4/E5']):
        e=rob['eye'][i];a=rob['cohorts']['92_A_m8'][i];b=rob['cohorts']['92_A_m16'][i]
        lines.append(f"| {name} | {' / '.join(fmt(e[k]) for k in ['E8','P8','median_onset','S2'])} | {fmt(a['E8']['Eye']['lower_add_one'])} / {fmt(a['P8']['Eye']['lower_add_one'])} | {fmt(b['E8']['Eye']['lower_add_one'])} / {fmt(b['P8']['Eye']['lower_add_one'])} |")
    lines+=['','ROBUSTNESS.json also retains every other requested cohort under the identical four cuts; no plant is selected by a cut.','',
      '## Frozen block-edit source and binding pilot','',
      'BE(L) begins with the exact step96 A0 plaintext and key. In increasing fork order2,5,9,20,24, choose one child uniformly and a uniform same-book fragment; replace precisely L letters immediately after the fork in that child group. Descendants inherit each edit; later descendant edits overwrite only their own block. Lengths and continuation alignment stay fixed. Baseline substitution/copy events are carried forward without redrawing or reinserting them; tokens inside a replaced block can be overwritten. The key/source baseline is never resampled by score. Whole edit plans are rejected only for opening-tree violations or doubles.','',
      f"Pilot64 m8 BE(4),32EN/32FI,all9books: one-sided asymptotic tie/continuity-corrected Mann–Whitney against fixed96A0n192 gives **U={fmt(pilot['U'])},p={pilot['p']:.12g}<.01**, power **PASS**. Pilot E8 median{fmt(pilot['summary']['scalars']['E8']['median'])} versus A0{fmt(pilot['baseline_E8']['median'])}; P8{fmt(pilot['summary']['scalars']['P8']['median'])}, S2{fmt(pilot['summary']['scalars']['S2']['median'])}, b{fmt(pilot['summary']['scalars']['b']['median'])}, C6{fmt(pilot['summary']['scalars']['C6']['median'])}. Corner1/64,triple0/64. Full pilot intervals/ranks are in PILOT.json.",'',
      'Rejections exceed50% because ancestor edits can erase a required later fork: the root fork2 block crosses fork5 at L≥3 when its selected child contains that fork; at L≥4 the fork5 block can also erase fork9. Later edits start after each fork and cannot restore its distinct symbol. Thus accepted root edits are restricted to E1/W1/E2, and longer-block fork5 edits to singleton children. This is a strongly structure-conditioned source prior, not an unconditioned uniform-child population. No score-based rejection is used.','',
      '## Six-cell screen','',
      'Each cell has128 new plants,64EN/64FI,all9books. Every entry below is the median; counts use b≥110.904 and S2≤66, with C6≥32.509 added for the triple.','',
      '| m | L | E8 | P8 | S2 | b | C6 | corner /128 | triple /128 | Eye E8/S2 inside95? |',
      '| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |']
    for name,z in screen['cells'].items():
        sc=z['scalars'];lines.append(f"| {z['m']} | {z['L']} | "+' | '.join(fmt(sc[k]['median']) for k in ['E8','P8','S2','b','C6'])+f" | {z['corner']} | {z['triple']} | {sc['E8']['Eye']['inside']} / {sc['S2']['Eye']['inside']} |")
    lines+=['', '**No cell qualifies for promotion.** The highest triple count is2/128 and highest corner count5/128, both at m12,L6; thresholds are4 and6 respectively. CONFIRM.json records NOT_RUN; confirmation counts, full-card structure/JOINT and LOBO b tails are unavailable, not zero.','',
      '**Frozen source reading: ONSET ONLY.** Eye E8 is inside5/6 screen intervals (all exceptm8,L6); both E8 and S2 are inside atm8,L3 andm12,L3. No ONSET LEAD is established. E8 medians remain.412–.487, above the Eye.227; containment is a finite-distribution comparison, not recovery of its source.','',
      'All scalar cells below use the exact published Eye constants and inclusive one-based ranks4/125. Format: median [central95]; Eye in/out. Flatness is all-body, b excludes the fixed opening mask, bc additionally excludes detector-repeat positions; transition masks do not bridge gaps or bodies.','',
      '| Cell | flatness all | b | bc | T_b | T_bc | EW_b |',
      '| --- | --- | --- | --- | --- | --- | --- |']
    for name,z in screen['cells'].items():lines.append('| '+name+' | '+' | '.join(interval(z['scalars'][k]) for k in ['flatness','b','bc','T_b','T_bc','EW_b'])+' |')
    lines+=['','| Cell | S2 | drop E1/W1 pair | C6 | E8 | P8 |','| --- | --- | --- | --- | --- | --- |']
    for name,z in screen['cells'].items():lines.append('| '+name+' | '+' | '.join(interval(z['scalars'][k]) for k in ['S2','drop_E1W1','C6','E8','P8'])+' |')
    lines+=['','**BE lowers S2 in every matching-m comparison:** relative to historical arm-A medians, falls are156.5/178 at m8 L3/L6,108.5/120 at m12, and70–71/78–79 at m16 (the two historical m16 cohorts remain separate). Relative to fresh-source98, falls are183/204.5,124/135.5,and79.5/87.5 respectively. New b medians78.5–84.4 and C6 medians−.748–3.516 remain far below the Eye values; the joint corner tension is not resolved. SCREEN.json gives each exact comparison.','',
      '| Cell | Plans | opening-tree rejects | double rejects | Rejected |','| --- | ---: | ---: | ---: | ---: |']
    for name,z in [('pilot_m8_L4',pilot['summary'])]+list(screen['cells'].items()):lines.append(f"| {name} | {z['structural_attempts']} | {z['rejections']['opening_tree']} | {z['rejections']['doubles']} | {100*z['rejection_fraction']:.3f}% |")
    lines+=['','## Validation, preservation and handoff','',f"**PASS:** independent NumPy lag/E8/P8/pair-onset recount on16 random saved packets plus16 random new packets and cached Eye,33 packets total. Independent physical forward/inverse replay covers all{val['all_new_roundtrip_packets']} new packets/**{val['all_new_roundtrip_characters']:,} characters**. All lengths,ranges and36-pair opening trees pass; **0 doubles**. Sixteen complete same-seed packets replay exactly, including accepted edit plans and rejection counts. All outputs are supplied-key synthetic controls, never unknown-key recovery.",'',
      'PROVENANCE.json records research/code/source/documentation read hashes; GENERATED_MANIFEST.json records ignored packet/job/cache/log bulk. REPRODUCE.md specifies commands and seed allocation. Imported historical bytes and frozen task pins are preserved. No private fixture,scratch traversal,historical plaintext answer,game/save/login,download/install,contact,external posting,other-process intervention,system/power change or event-log access occurs.','',
      'Housekeeping, map/test/artifact checks and Git delivery are recorded in HOUSEKEEPING.json and CHECKS.json. AGENTS.md receives no new Completed section.','', 'NEXT: '+NEXT,'']
    (ROOT/'notes/RETURN_ONSET_20261029.md').write_text('\n'.join(lines))

def housekeeping():
    clock('Delivery before pending ledger fold')
    fragments=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'))
    folded=[];texts=[]
    for path in fragments:
        text=read(path).decode();count=sum(line.startswith('| 2026-') for line in text.splitlines())
        texts.append(text);folded.append(dict(path=str(path.relative_to(ROOT)),rows=count,sha256=hashlib.sha256(text.encode()).hexdigest()))
    own='''## Late return onset and block-edit source — October 29, 2026

Owner/orchestrator step106/lane1,Tier1. [Report](RETURN_ONSET_20261029.md); [protocol](../results/return_onset_20261029/PROTOCOL.json). Step103’s descriptive lag pattern is now pre-registered as **onset late**; only frozen deterministic Eye return computations, no key/plaintext fit.

| Date / tier / ID | Hypothesis and expected observation | Test | Result and numerical receipt | Limits |
| --- | --- | --- | --- | --- |
| 2026-10-29 / Tier1 / RO-recount | Step103 late returns survive a fresh independent definition. | Seal all outputs before references; authenticate saved packets. | NOTHING / exact match13511checks,2688packets; Eye bins4/11/17/34/17,E8=15/66. | No fresh held-out Eye discovery or recovery credit. |
| 2026-10-29 / Tier1 / RO-collapse | Late onset is not only one repeatedly returning pair. | Pair onset P8 and median,all9armA cohorts. | UNCLEAR / P8=9/29=.310345,median14; E8below2.5th in9/9A. | Pair collapse does not make cross-pair events independent. |
| 2026-10-29 / Tier1 / RO-robust | Late onset survives each frozen cluster removal and low-S2 conditioning. | Identical cuts onEye/allunselectedsavedplants;S2<=100 subsets. | UNCLEAR / ROBUST4/4cuts in92m8/m16; S2matchedm16 lower ranks.015748/.008621/.010638. | m8 subsets0/1 unavailable; source-dependent96A2 matchedrank.048611. |
| 2026-10-29 / Tier1 / RO-pilot | Four-letter source blocks reduce early returns. | Fresh64m8,32EN32FI; MWagainst96A0n192. | NOTHING / powerPASS p=.001771649; E8median.420313,S2=71,corner1/64,triple0. | 143tree rejects/207plans; conditioned child choices. |
| 2026-10-29 / Tier1 / RO-screen | Short source blocks repair onset and joint b/C6/S2 corner. | Six128plant cells,m8/12/16xL3/6;fixedpromotion. | NOTHING / ONSET ONLY; corners1/0/3/5/2/2,triple0/0/1/2/0/0;no promotion. | BothE8/S2insideatm8L3,m12L3;no confirmation/fullstructure/LOBO;covariance collapses. |
| 2026-10-29 / Tier1 / RO-validation | Counts and new source/key packets independently replay. | 16saved+16new+Eye recount;allnewphysicalroundtrip;16seedreplays. | NOTHING / PASS832packets,854464characters,0doubles;16exactseedreplays. | No readable Eye text,SIGNAL,Tier2 or owner-gate credit. |

NEXT: '''+NEXT+'\n'
    summary='\n'.join([
      'On October 29, 2026, an independent count confirmed that shared symbols return unusually late after the Eye messages first differ.',
      'The timing pattern survived removing each major message group and counting each pair only by its first return.',
      'Replacing short blocks in artificial source texts reduced early returns and brought two timing and return-count comparisons into range.',
      'No tested setting met the rule for a larger confirmation, and no readable Eye text appeared.',
      'The next useful test is to preserve copied passages while applying sparse block edits to artificial source texts.'
    ])
    old=read(ROOT/'notes/IDEAS.md').decode()
    (ROOT/'notes/IDEAS.md').write_text(summary+'\n\n'+own+'\n\n'+('\n\n'.join(texts)+'\n\n' if texts else '')+old)
    for path in fragments:path.unlink()
    data=obj(ROOT/'data/research-map.json');node=next(n for n in data['nodes'] if n['id']=='fingerprint-catalogue')
    node['description']+=' Step106 pre-registers the step103 lag profile as onset late, independently recounts it, freezes pair/cluster/S2-matched robustness and screens source-only block edits.'
    node['rule']+=' Step106: exact recount mismatch STOP; lateE8below2.5th>=3A and>=3/4m8/m16cuts forROBUST;pilotMWp<.01;promoteonecellifftriple>=4/128orcorner>=6/128;ONSETLEADrequiresconfirmed5triple/13corner,fullcardv2+S2passandE8inside.'
    node['observed']+=' Step106: onset late is now pre-registered;13511exactchecks/2688saved,EyeE8=15/66,P8=9/29,medianonset14,9/9Abelow2.5th,ROBUST4/4cuts. BE4pilot64p=.001771649;6x128screen corners1/0/3/5/2/2,triple0/0/1/2/0/0;ONSET ONLY,no promotion/confirmation;832roundtrips/854464chars,0doubles.'
    node['limits']+=' Step106 preserves source conditioning and prior Eye exposure;root/descendant edits can erase required forks,causing45–69%tree-plan rejection. Pair collapse does not give independent events. No readable Eye text,keyfit,SIGNAL,Tier2 or recovery credit.'
    node['next']=NEXT
    evidence=[('notes/RETURN_ONSET_20261029.md','Step106 onset-late red-team and source-only block screen'),('results/return_onset_20261029/PROTOCOL.json','Step106 pre-Eye/source protocol and direction'),('results/return_onset_20261029/REDTEAM.json','Exact fresh recount and ROBUST four-cut reading'),('results/return_onset_20261029/SCREEN.json','Six fresh block-edit cells and no-promotion result')]
    for path,label in evidence:
        if not any(e['path']==path for e in node['evidence']):node['evidence'].append(dict(path=path,label=label))
    for text in texts:
        for path in re.findall(r'notes/[A-Z0-9_]+\.md',text):
            if (ROOT/path).exists() and not any(e['path']==path for e in node['evidence']):node['evidence'].append(dict(path=path,label='Folded lane handoff; documentation only'))
    if folded:node['limits']+=' Pending lane handoffs are integrated as documentation only; no step104/105 research directory was accessed.'
    (ROOT/'data/research-map.json').write_text(json.dumps(data,ensure_ascii=True,indent=2)+'\n')
    save('HOUSEKEEPING.json',dict(fetched_origin_before_fold=True,folded=folded,folded_rows=sum(x['rows'] for x in folded),own_rows=6,step104_present=any('step104_' in x['path'] for x in folded),step105_present=any('step105_' in x['path'] for x in folded),neither_requested_handoff_present=not any('step104_' in x['path'] or 'step105_' in x['path'] for x in folded),AGENTS_unchanged=True))
    clock('Delivery ledger/report checkpoint')

if __name__=='__main__':
    report();housekeeping()
