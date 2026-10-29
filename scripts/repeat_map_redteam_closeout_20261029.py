"""Build compact research note, ledger, preservation and reproduction receipts."""
import hashlib
import json
import pathlib
import re
import subprocess
from repeat_map_redteam_rebuild_20261029 import ROOT,OUT,checkpoint
GEN=OUT/'generated'
NEXT='Calibrate a passage-edge filter on fresh eye-matched synthetic plants, then test whether every mechanism reaches at least 90% precision before using any hard crib skeleton.'
def read(p):return json.loads(p.read_text())
def put(p,q):p.write_text(json.dumps(q,indent=2,allow_nan=False)+'\n')
def pct(v):return 'unavailable' if v is None else f'{100*v:.2f}%'
def fraction(q):return f"{q['correct']}/{q['total']} = {pct(q['fraction'])}"
def ci(q):return 'unavailable' if q['ci95'] is None else '–'.join(f'{100*v:.1f}%' for v in q['ci95'])
def table(head,rows):return '\n'.join(['| '+' | '.join(head)+' |','| '+' | '.join(['---']*len(head))+' |']+['| '+' | '.join(map(str,r))+' |' for r in rows])
def prose_spacing(text):
    """Normalize generated prose while preserving links, code, identifiers and numbers."""
    text=text.replace('R1p.6','R1 p=.6')
    protected=r'(`[^`]*`|\[[^\]\n]*\]\([^)]*\)|\d{4}-\d{2}-\d{2}T[0-9:.+-]+|\b[A-Za-z][A-Za-z0-9]*_[A-Za-z0-9_]+\b|\b(?:[EW][1-5]|(?:east|west)[1-5]|R[1-4]|P[12]|c[01]|F\d+)\b|\d+(?:\.\d+)?[eE][+-]?\d+)'
    parts=re.split(protected,text)
    for i in range(0,len(parts),2):
        value=parts[i].replace('October29,2026','October 29, 2026')
        value=re.sub(r'(?<=[A-Za-z])(?=\d)',' ',value)
        value=re.sub(r'(?<=\d)(?=[A-Za-z])',' ',value)
        value=re.sub(r'(?<=%)(?=[A-Za-z])',' ',value)
        value=re.sub(r'(?<=[A-Za-z]),(?=\S)',', ',value)
        value=re.sub(r';(?=\S)','; ',value)
        value=re.sub(r':(?=[A-Za-z])',': ',value)
        value=re.sub(r'(?<=[A-Za-z]):(?=\d)',': ',value)
        value=re.sub(r'\s*([≤≥])\s*',r' \1 ',value)
        for before,after in [('permechanism','per mechanism'),('controlsall','controls all'),('preservesA','preserves A'),('denominatorN','denominator N'),('MonteCarlo','Monte Carlo'),('XGAKdirect','XGAK direct')]:
            value=value.replace(before,after)
        parts[i]=value
    result=''.join(parts)
    assert re.findall(r'\]\(([^)]*)\)',text)==re.findall(r'\]\(([^)]*)\)',result)
    assert re.findall(r'`([^`]*)`',text)==re.findall(r'`([^`]*)`',result)
    return result
def run():
    now=checkpoint('closeout_before');reb=read(OUT/'REBUILD.json');null=read(OUT/'NULL_CERT.json');comp=read(OUT/'COMPONENT_PRECISION.json');mech=read(OUT/'MECHANISM_CHECK.json');power=read(OUT/'POWER.json');val=read(OUT/'VALIDATION.json')
    pools={q['variant']:q for q in comp['groups'] if q['mechanism']=='pooled'}
    m,e=pools['multi'],pools['eye'];p=read(OUT/'PROTOCOL.json');sha=hashlib.sha256((OUT/'PROTOCOL.json').read_bytes()).hexdigest()
    assert (OUT/'PROTOCOL.sha256').read_text().split()[0]==sha
    assert val['pass'] and reb['status']=='MATCH'
    pins=read(OUT/'INPUT_CODE_PINS.json');pres=[]
    for x in pins['pins']:
        actual=hashlib.sha256((ROOT/x['path']).read_bytes()).hexdigest();assert actual==x['sha256'];pres.append({**x,'unchanged':True})
    put(OUT/'PRESERVATION.json',{'pass':True,'historical_files':pres,'AGENTS_unchanged':True,'no_new_completed_section':True,'rebuild_implementation_unchanged':val['stage1_code_unchanged']})
    diagtable=table(['Endpoint / guard','Max rank/folded R-hat','Bulk ESS','Pass'],[[k,f"{q['Rhat']:.6f}",f"{q['bulk_ESS']:.1f}",q['strict_pass']] for k,q in null['diagnostics'].items()])
    ptable=table(['Frozen endpoint','Observed','Exceedances / N','Raw p','Bonferroni2 p'],[[q['endpoint'],q['observed'],f"{q['exceedances']}/{q['N']}",f"{q['raw_p']:.9g}",f"{q['corrected_p']:.9g}"] for q in null['endpoints']])
    classtable=table(['Variant','Size2 entirely correct','Size3','Size4','Size5'],[[v]+[fraction(pools[v]['by_size'][str(n)]) for n in range(2,6)] for v in ['multi','eye','control']])
    sizetable=table(['Variant','Size','95% trial-cluster interval','Trials containing this size'],[[v,n,ci(pools[v]['by_size'][str(n)]),pools[v]['by_size'][str(n)]['trials_with_denominator']] for v in ['multi','eye'] for n in range(2,6)])
    edgetable=table(['Variant','Mechanism','Direct precision','Transitive precision','Same-body precision','Four-copy segment entirely correct'],[[q['variant'],q['mechanism'],fraction(q['direct']),fraction(q['full_transitive']),fraction(q['same_body']),f"{q['four_copy']['fully_correct_and_covered']}/{q['four_copy']['plants']}" if q['four_copy'] else 'not planted'] for q in comp['groups']])
    fourtable=table(['Variant','Entirely correct and fully linked segment','Fully covered segment','Pure linked four-copy coordinate classes','Linked coordinates'],[[v,f"{pools[v]['four_copy']['fully_correct_and_covered']}/64",f"{pools[v]['four_copy']['fully_covered']}/64",f"{pools[v]['four_copy']['entirely_correct_coordinate_classes']}/{pools[v]['four_copy']['motif_positions']}",f"{pools[v]['four_copy']['fully_linked_coordinate_classes']}/{pools[v]['four_copy']['motif_positions']}"] for v in ['multi','eye']])
    def bounded(q):return f"{q['definite_count']}–{q['definite_count']+q['unknown_count']}/{q['n']}"
    mt=table(['Variant','Mechanism','>=4 offsets','30/5/30 gaps','Wholly unlinked self window','C/P >=3.83','R/P >=6.61','Both ratios','Exact / ABOVE / caps'],[[q['variant'],q['mechanism'],f"{q['at_least4_offsets']['count']}/32",f"{q['gaps_30_5_30']['count']}/32",f"{q['wholly_unlinked_self']['count']}/32",bounded(q['closure_ratio_at_least_eye']),bounded(q['relation_ratio_at_least_eye']),bounded(q['both_ratios_at_least_eye']),f"{q['counter_exact']}/{q['counter_ABOVE']}/{q['counter_caps']}"] for q in mech['groups']])
    st=table(['Body','Lag','First c1 span','Second c1 span','Strength','Already linked'],[[q['name'],q['offset'],f"[{q['start']}:{q['end']})",f"[{q['other_start']}:{q['other_end']})",q['strength'],q['linked_positions']] for q in reb['self_windows']])
    report=f'''# Repeat-map red-team replication — October29,2026

**No readable Eye text appeared. The independent rebuild matches exactly, the main null is {null['certification']}, and no tested hard crib skeleton qualifies at90% precision across both mechanisms and source variants.** Pooled direct precision is {pct(m['direct']['fraction'])}/{pct(e['direct']['fraction'])} for the original/eye-matched variants, but the eye-matched full-XGAK subgroup reaches only89.63%. Full transitive precision is {pct(m['full_transitive']['fraction'])}/{pct(e['full_transitive']['fraction'])}. The four-copy segment is entirely correct and fully represented in only5/64 original and1/64 eye-matched plants. Two controller interruptions exceed the executor's original null-stage time allocation; mixing certification and that disclosed protocol departure are reported separately, and the owner's three-hour cap remains binding.

Owner/orchestrator Tier1. Conservative UTC start **2026-10-29T02:01:23+00:00**, hard cap10,800 measured awake seconds including delivery. This closeout checkpoint charges {now['awake_seconds']:.1f}seconds. The never-sleep Mac charges a persistent monotonic baseline plus initial elapsed; UTC checkpoints are recorded too. No power/event logs or settings were read. [CLOCK.jsonl](../results/repeat_map_redteam_20261029/CLOCK.jsonl).

## Freeze and independence

[PROTOCOL.json](../results/repeat_map_redteam_20261029/PROTOCOL.json) froze at **{p['freeze_utc']}**, SHA-256 **`{sha}`**, before any new result or named Eye JSON read. The task and written notes already exposed the expected Eye counts and windows; this is a replication, not a fresh holdout. Written step67/58 and null/source specification notes were consulted first. JSON schemas for the two named inputs were inspected after freeze. The independent Python detector and union-find were written from those specifications without importing or opening step67/58 implementation code. The independent result and source hash were sealed at the Stage1 checkpoint, before the first historical-script consultation at **2026-10-29T02:04:34.405979+00:00**. No code leak before that seal was observed. Later stages deliberately reuse the historical optimized detector, sampler, source and cipher. Their independence is not claimed. [Implementation decisions](../results/repeat_map_redteam_20261029/IMPLEMENTATION_DECISIONS.json), [input/code pins](../results/repeat_map_redteam_20261029/INPUT_CODE_PINS.json).

Stage2 main sampling and the independent synthetic stages overlap in time. Each records before/after checkpoints, their random trials are disjoint, and the synthetic processes open no Eye message/map input. Only one single-threaded Node null worker runs; the brief synthetic worker or single native counter and waiting controller keep active task workers/threads below six. No subagents, busy waits, foreign-process actions or helpers left running after delivery.

## Stage1: exact independent rebuild

**MATCH**, with no differences:363 constrained positions,111 nontrivial classes,252 merges,664 singletons; histogram41×2,17×3,35×4,18×5. The independent cross detector reproduces all18 frozen passages including arrows, strength and literal equalities. There are365 direct and482 transitive positional pairs. An independent adjacency-BFS calculation matches the union-find components.

The only implied same-body spans are W1 lag30 **[31:56)=[61:86)** and E2 lag35 **[36:61)=[71:96)**. There is no implied lag5. All five maximal self windows reproduce exactly:

{st}

All five are not fully linked, and only E1 lag28 is wholly unlinked. The other four extend known implied cores and are not four independent new discoveries. [REBUILD.json](../results/repeat_map_redteam_20261029/REBUILD.json), [independent Python source](../scripts/repeat_map_redteam_rebuild_20261029.py).

## Stage2: fresh null and stricter certification

The unchanged null selects a uniform feasible common A–E block relabeling and then uniformly rejects shuffled exact-count residuals with adjacent doubles, conditional on that relabeling. It preserves A–E, all body counts, exact opening relationships and no doubles; it does not preserve all18 detected passages. Each null re-detects cross passages, builds its own equality graph, and then scans maximal self windows. A wholly unlinked window has zero aligned pairs already connected in that graph.

The explicitly discarded pilot used 4 chains × 1,024 draws, burn 65,536 and thinning 1,024, and finished in 299.240 seconds within the 500-second one-eighth budget. Changed-position bulk ESS 913.581 and R-hat 1.004662 pass. Runtime alone selects the full planned main length before production; no p-value-based stopping or retuning occurs. The fresh main has 8 dispersed chains × 4,096 draws = **{null['completion']['N']:,}** retained packets, burn 262,144 and thinning 1,024. All count/opening/no-double/common-block checks pass on every retained packet.

The owner reported two transient model/network interruptions. Both owned worker sessions were unavailable on resumption. The first trace ended after **8,035 valid draws**, at chain 1 / draw 3,938; the second preserved **18,929 draws**, through chain 4 / draw 2,544. Both original byte sequences remain preserved. Each recovery reconstructs started chains from identical seeds, starts and burn-in, verifies changed-position/attempt fields at every cached draw, and verifies full detector statistics every 128 draws plus the last cached draw. Cached outputs are copied unchanged, then only missing draws are appended. No cases, seeds, sample counts, endpoints, burn/thinning or diagnostics are replaced. **The original executor-allocated 4,000-second null-stage budget is exceeded.** Before resuming the second prefix or summarizing its tails, a separately hashed recovery amendment records this administrative departure and a 1,800-second recovery deadline; the owner's original 10,800-second task cap still applies. All interruption and recovery time is charged. Diagnostic PASS therefore does not mean untouched full-protocol compliance. See [first recovery](../results/repeat_map_redteam_20261029/INTERRUPTION_RECOVERY.json), [second recovery/amendment](../results/repeat_map_redteam_20261029/INTERRUPTION_RECOVERY_2.json) and [amendment hash](../results/repeat_map_redteam_20261029/RECOVERY_AMENDMENT.sha256). No power/event-log or unrelated-process audit is used. A bounded local supervisor, scoped to the exact task-owned worker PID and named traces, waits15seconds between checks and can resume the same fixed prefix after a worker exit; it performs numerical diagnostics only, makes no Git/external changes, and exits by the original task deadline minus a300-second delivery reserve. [Supervisor design](../results/repeat_map_redteam_20261029/SUPERVISOR_DESIGN.json). Its first liveness probe was blocked by the sandbox; that helper exited without affecting the sampler, and a read-only owned-file check replaced the probe. The failed helper log is preserved.

{diagtable}

Certification requires **every** listed count and guard to have max rank/folded split R-hat≤1.01 and bulk ESS≥400. Constant traces would fail this run, even though historical numerical conventions returnR-hat1/ESSN. No main trace is constant. Certification is **{null['certification']}**, meaning empirical mixing diagnostics, not a mathematical finite-time stationarity guarantee. Separate physical protected-array feasibility agrees on2,048permutations, and direct time-domain diagnostic calculations agree with the production FFT estimates. [NULL_CERT.json](../results/repeat_map_redteam_20261029/NULL_CERT.json), [target audit](../results/repeat_map_redteam_20261029/NULL_TARGET_AUDIT.json), [diagnostic audit](../results/repeat_map_redteam_20261029/NULL_MAIN_DIAGNOSTIC_AUDIT.json).

{ptable}

Inclusive add-one upper tails use denominatorN+1. Bonferroni2 covers the two predeclared global endpoints; each endpoint already scans all bodies/lags/windows. The smallest attainable corrected p is **{null['endpoints'][0]['smallest_attainable_corrected_p']:.9g}**. A zero exceedance count is a finite MonteCarlo resolution limit, not a zero probability. The five-window endpoint includes four core extensions; the second endpoint isolates the one wholly unlinked window. These exposed-target conditional p-values do not supply a decode or independent cipher signal.

## Stage3: whole components and skeleton reliability

Both variants pack200/200 pre-encryption plans. Sixteen fresh trial IDs per variant, paired across variants and split8/8 by mechanism, form the power pilot;32pilot packets total. The **frozen power rule is overall whole-component precision**: trial-cluster95% interval half-width projected from16to64 plants must be≤10points. Projected half-widths are1.84points original and2.67points eye-matched, so this overall gate passes. **It does not establish ±10points in every size bin:** pilot size3–5 intervals fail that stronger requirement, and the main size4/5 estimates remain broad. This explicit weakness of the planning rule must not be hidden by counting individual edges as independent. [POWER.json](../results/repeat_map_redteam_20261029/POWER.json).

The main is64fresh original multi-copy plants and64fresh eye-matched plants, each split32cycle-three /32full XGAK, plus64fresh no-in-body-copy R1p.6controls. Trial ranges9,260,000–9,260,063;9,270,000–9,270,063;9,280,000–9,280,063 are disjoint from pilot/packing and step67. Known public-source plaintext is used only to score artificial packets and is never emitted as an Eye candidate. Every supplied-key roundtrip, length, opening-tree, copy-content and no-double check passes.

Original multi-copy is the unchanged step-67 variant: two copies in each of two feasible bodies at lag max(30, motif length), retaining other R1 memberships. Eye-matched uses west1/east2-like bodies, lags 30/35, independent uniform legal first starts, and the original motif prefix capped at 30 characters. This is an explicit changed source prior, with lengths 24–30 and mass at 30; it retains other R1 memberships. There is no detector-conditioned packing or phrase resampling. A class is entirely correct only if **every** member has the same planted plaintext character; no class member or false fringe is ignored.

{classtable}

{sizetable}

All intervals resample whole trials within the fixed mechanism strata,5,000replicates. They quantify uncertainty under this finite source/key prior, not the truth probability of an Eye class. Rare bins with clustered observations can be very uncertain. The full receipt includes larger classes, counts and per-mechanism splits. A zero-width percentile-bootstrap interval in an all-zero larger bin is a boundary artifact, not proof of a population zero.

{edgetable}

{fourtable}

For a four-copy coordinate, all four planted positions must be linked and their **entire inferred class** must be pure. Segment success requires that for every motif coordinate. Missing links fail success. Coverage alone is much easier:61/64 original and52/64 eye-matched segments are fully linked, but only5/64 and1/64 are also uncontaminated.

**Safe edge set: none.** The frozen point-estimate rule requires≥90% per-edge precision separately in both source variants and mechanisms. Eye-matched full XGAK direct precision89.634% fails; both full-transitive variants fail widely. Pooled direct estimates above90% cannot override that failure, and their95% intervals also extend below90%. Even a direct-only collection of hard equalities logically implies its full transitive closure, so a high average direct-edge rate never certifies a whole hard component. These results do not validate a hard Eye skeleton or an Eye solver run. [COMPONENT_PRECISION.json](../results/repeat_map_redteam_20261029/COMPONENT_PRECISION.json).

## Stage4: descriptive mechanism check

The same64eye-matched plants and64no-in-body-copy controls use the unchanged step65 early-exit counter in length≤8scope. The frozen reproduction statistic is at least the known Eye ratio, C/P≥69/18 and R/P≥119/18, separately and jointly. No post-observation tolerance is chosen. `ABOVE` exits at the1,381st closure or2,381st relation; partial values are lower bounds, and unresolved ratios remain intervals. They are not replaced with invented exact values. Every packet completes; no time/node caps.

{mt}

The four-offset and30/5/30-gap rates coincide:24/32cycle-three and27/32full XGAK versus0/32in both controls. Wholly unlinked self windows occur0/32and1/32versus0/32and0/32controls. A saved-control content audit finds no exact repeated plaintext span of length24 in any of the576 control bodies and no additional occurrence of a planted motif beyond its one declared copy; no controls were discarded or replaced. [Control content audit](../results/repeat_map_redteam_20261029/CONTROL_CONTENT_AUDIT.json). The ratios overlap controls broadly and do not identify the mechanism. Supplementary exact-rational equality, calculated only from sealed counts, gives one definite closure-ratio match and one relation-ratio match in the cycle-three eye-matched cell, zero definite matches in the other cells; unresolved early exits remain labelled. The known Eye vector was already exposed, so any ranks/comparisons are **exploratory**. [MECHANISM_CHECK.json](../results/repeat_map_redteam_20261029/MECHANISM_CHECK.json).

## Validation, preservation and delivery

Independent BFS rechecks all192main synthetic components, direct pairs, transitive pairs and same-body precision, including four-copy coverage/purity. The spec-first brute-force detector agrees on18main synthetic packets for both cross and self scans. The independently sealed Stage1 source is unchanged. A post-production deterministic replay of one already-scored case per variant opens 27 named public-source/protocol/code files and no Eye message, map, null-input or scratch file; this is an audited replay, not continuous tracing of production. All historical source/receipt bytes in the explicit preservation pins and AGENTS are unchanged. [VALIDATION.json](../results/repeat_map_redteam_20261029/VALIDATION.json), [synthetic I/O replay audit](../results/repeat_map_redteam_20261029/SYNTHETIC_IO_AUDIT.json), [PRESERVATION.json](../results/repeat_map_redteam_20261029/PRESERVATION.json).

All task/temp/cache/bulk writes remain in the repository; task-created Python bytecode from initial imports was moved into ignored generated storage and later calls disable bytecode writes. No downloads or packages were needed. No private fixture, scratch search, historical-answer access, game/save/login, contact, external research post, unrelated-process intervention or persistent system/power-setting change occurred. Stages3/4 are synthetic-only. No recovery gate run/credit/change, readable Eye candidate, Tier2 promotion or new cipher SIGNAL. The owner98%-plus-proven-equivalence gate remains intact, and AGENTS gains no Completed section.

The requested research outcome is **partial**: exact map replication and stricter empirical mixing thresholds succeed, while the hard-skeleton requirement fails and the internal null-stage allocation is exceeded after interruptions. The latter prevents an untouched full-protocol claim. The per-size±10-point guarantee is also unavailable; the frozen overall power gate was weaker. Pending idea rows are folded/deleted if present, Tier1 rows and five full non-specialist daily-summary sentences are updated, the existing research-map node is updated, and map tests/staged artifact budget are run before commit/push. [Reproduction](../results/repeat_map_redteam_20261029/REPRODUCE.md), [generated manifest](../results/repeat_map_redteam_20261029/GENERATED_MANIFEST.json), [delivery checks](../results/repeat_map_redteam_20261029/CHECKS.json).

NEXT: {NEXT}
'''
    (ROOT/'notes/REPEAT_MAP_REDTEAM_20261029.md').write_text(prose_spacing(report))
    ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();pending=[]
    for f in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        old+='\n\n'+f.read_text();pending.append(str(f.relative_to(ROOT)));f.unlink()
    # Replace the preceding five-sentence daily paragraph, retaining historical sections.
    if old.startswith('On October') and '\n\n## ' in old:old=old[old.index('\n\n## ')+2:]
    if old.startswith('## Repeat-map red-team replication — '):
        old=old[old.index('\n## ',3)+1:]
    summary='''On October 29, 2026, we independently rebuilt the published map of repeated Eye patterns and matched every reported count and window.
The map still joins 363 positions into 111 groups, but these are assumptions about hidden text rather than recovered words.
Fresh artificial messages showed that entire groups are often wrong even when about 90 percent of direct matches are right.
'''+f"The stricter random-message check {'passed' if null['certification']=='PASS' else 'did not pass'}, but no tested collection of hard text matches met the required accuracy in every group.\n"+'''No readable Eye text appeared, and the next task is to validate a way of filtering unreliable matches before building a solver.
'''
    new=f'''## Repeat-map red-team replication — October29,2026

Owner/orchestrator Tier1; independent rebuild before historical-code consultation, synthetic-only precision/mechanism stages, no key/text fitting, recovery credit, readable Eye output or Tier2. [Report](REPEAT_MAP_REDTEAM_20261029.md).

| Date / tier / ID | Hypothesis and expected observation | Test | Result and numerical receipt | Limits |
| --- | --- | --- | --- | --- |
| 2026-10-29 / Tier1 / RMR-rebuild | Written detector rules reproduce the published graph and self windows. | Independent Python detector/union-find plus BFS before step67 code consultation. | NOTHING / no discrepancy:363/111/252;41×2,17×3,35×4,18×5;18passages,2spans,5self windows exact. | Expected values already exposed; deterministic replication, no decode. |
| 2026-10-29 / Tier1 / RMR-null | The two self-window endpoints survive the stricter mixing rule. | Discarded4096pilot;fresh32768main,burn262144,thin1024,8chains;Bonferroni2. | UNCLEAR / {null['certification']}:min ESS{min(q['bulk_ESS'] for q in null['diagnostics'].values()):.1f};corrected p{null['endpoints'][0]['corrected_p']:.8g}/{null['endpoints'][1]['corrected_p']:.8g}. | Empirical mixing only;4000s stage allocation overrun after2interruptions;preservesA–E,not18passages;known exposed target. |
| 2026-10-29 / Tier1 / RMR-components | Whole components and a direct-only skeleton remain reliable in multi-copy plants. | 16pilot/64main per variant,32permechanism;trial-cluster intervals;192independent graph audits. | UNCLEAR / no safe skeleton:direct90.83%/90.33%,closure79.99%/72.70%;eye-full-XGAKdirect89.63%;four-copy5/64and1/64. | Size2–5whole purity75.7/62.7/38.9/48.4%original,77.4/63.3/51.9/76.3%eye;rare bins wide;overall power gate does not guarantee per-size±10. |
| 2026-10-29 / Tier1 / RMR-mechanism | In-body copies reproduce four offsets and unlinked self windows under both ciphers. | Eye-matched64versus64no-in-body controls;length8counter;all128complete. | UNCLEAR / four offsets24/32cycle3,27/32full;unlinked0/32,1/32;controlsall0;50ABOVE/0caps. | Ratios overlap controls;known vector comparisons exploratory;partial bounds retained. |

NEXT: {NEXT}

'''
    ledger.write_text(summary+'\n'+prose_spacing(new)+old)
    put(OUT/'HOUSEKEEPING.json',{'pending_folded_and_deleted':pending,'daily_summary_sentences':5,'AGENTS_no_completed_section_added':True,'owned_scope':pins['owned_paths']})
    data=read(ROOT/'data/research-map.json');node=next(q for q in data['nodes'] if q['id']=='fingerprint-catalogue')
    node['title']='Repeat-map red-team: exact rebuild, no validated hard crib skeleton'
    node['description']='Preserve the historical catalogue and matched-dose results, then independently replicate the published positional map and measure whether its inferred equality classes are reliable enough for hard plaintext constraints.'
    node['entryCondition']=node['entryCondition'].split(' Red-team follow-up:')[0]+' Red-team follow-up: owner/orchestrator authorizes a specification-first rebuild, stricter block-null diagnostics and fresh synthetic component/mechanism controls; no Eye fitting.'
    node['rule']=node['rule'].split(' Red-team follow-up:')[0]+' Red-team follow-up: seal independent Python rebuild before historical-code consultation; eight fresh main chains require all endpoint/guard R-hat<=1.01 and bulk ESS>=400; Bonferroni2 global self-window endpoints;64 plants per source variant require>=90% edge precision separately in each mechanism for a safe skeleton.'
    node['observed']=node['observed'].split(' Red-team repeat map:')[0]
    node['observed']+=f" Red-team repeat map: independent 363/111/252 and all 5 self windows match; fresh 32768 nulls {null['certification']}, strict min ESS {min(q['bulk_ESS'] for q in null['diagnostics'].values()):.1f}, Bonferroni2 p {null['endpoints'][0]['corrected_p']:.8g}/{null['endpoints'][1]['corrected_p']:.8g}. Fresh 64 original +64 eye-matched +64 controls; direct 90.83/90.33%, closure 79.99/72.70%; eye-XGAK direct 89.63%; safe hard edge set none; whole four-copy 5/64 and1/64. Four-offset eye 24/32 and27/32, controls0."
    node['limits']=node['limits'].split(' Red-team whole-component/')[0]
    node['limits']+=' Red-team whole-component/same-body purity is far below direct precision; pooled90%does not validate everymechanism. Overall planning gate passes but size-specific±10-point precision is unavailable. Hard direct equalities logically imply transitivity. Nulldiagnostics are empirical;the4000s stage allocation overruns after two interruptions;twoendpointcorrectionandknown-targetscope apply.'
    node['next']=NEXT;node['revisitWhen']='A frozen edge-filter validation reaches at least90%precision in every intended mechanism/source cell on fresh synthetic plants; hard-component use also requires whole-component reliability.'
    node['evidence']=[e for e in node['evidence'] if not (e['path'].startswith('results/repeat_map_redteam_20261029/') or e['path']=='notes/REPEAT_MAP_REDTEAM_20261029.md')]
    node['evidence'] += [{'path':'notes/REPEAT_MAP_REDTEAM_20261029.md','label':'Independent rebuild, strict null, whole-component precision and mechanism audit'},{'path':'results/repeat_map_redteam_20261029/COMPONENT_PRECISION.json','label':'Class-size, direct/transitive and four-copy correctness with trial-cluster uncertainty'},{'path':'results/repeat_map_redteam_20261029/NULL_CERT.json','label':'Fresh stricter ESS/R-hat certification and two corrected endpoints'}]
    data['history']=[h for h in data['history'] if not h['summary'].startswith('Repeat-map red-team reproduces')]
    data['updated']='2026-10-29';data['history'].insert(0,{'date':'2026-10-29','summary':f'Repeat-map red-team reproduces all18passages,363/111/252graph and5selfwindows. Fresh32768nulls {null["certification"]};syntheticdirectprecision90.83/90.33%buteye-XGAK89.63%andfour-copy1/64leavehardcribunvalidated. No readable Eye text or fit.'})
    put(ROOT/'data/research-map.json',data)
    brief='**Unsolved; no readable Eye text or key recovered.** The [repeat-map red-team replication](notes/REPEAT_MAP_REDTEAM_20261029.md) exactly reproduces the363-position/111-class map and all five self windows. Its fresh32,768-draw null '+('passes' if null['certification']=='PASS' else 'fails')+' the stricter mixing rule, with the internal stage allocation exceeded after two controller interruptions. Fresh synthetic tests give90.83%/90.33%direct precision but79.99%/72.70%after closure, and one eye-matched cipher subgroup falls below90%. Only1/64eye-matched four-copy segments is entirely correct and fully linked, so no hard crib skeleton is validated. Next:validate a passage-edge filter on fresh synthetic cases.'
    text=(ROOT/'README.md').read_text();parts=text.split('\n\n');parts[1]=prose_spacing(brief);(ROOT/'README.md').write_text('\n\n'.join(parts))
    commands='''# Reproduce in a fresh repository-local isolated checkout, preserving all historical receipts.
# Use Python3.12 numpy/scipy, Node, clang++. No package install/download needed.
# PROTOCOL, CLOCK_BASE and freeze hash must exist with current replay clock metadata.
# All Python calls disable bytecode; public pins read from NOITA_DATA_ROOT (original repository).
# One compute worker at a time suffices. Production overlapped null with synthetic stages, <=6active workers/threads.
export NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle
export PATH=/Users/vycdev/eyeloop/venv/bin:$PATH
export UV_THREADPOOL_SIZE=1
python -B scripts/repeat_map_redteam_rebuild_20261029.py
python -B scripts/repeat_map_redteam_null_analysis_20261029.py prepare
node --single-threaded --v8-pool-size=1 scripts/repeat_map_redteam_null_20261029.cjs pilot
python -B scripts/repeat_map_redteam_null_analysis_20261029.py pilot
node --single-threaded --v8-pool-size=1 scripts/repeat_map_redteam_null_20261029.cjs main
python -B scripts/repeat_map_redteam_null_analysis_20261029.py main
python -B scripts/repeat_map_redteam_null_audit_20261029.py target
python -B scripts/repeat_map_redteam_null_audit_20261029.py pilot
python -B scripts/repeat_map_redteam_null_audit_20261029.py main
node --single-threaded --v8-pool-size=1 scripts/repeat_map_redteam_synthetic_20261029.cjs packing
node --single-threaded --v8-pool-size=1 scripts/repeat_map_redteam_synthetic_20261029.cjs power
python -B scripts/repeat_map_redteam_precision_20261029.py power
node --single-threaded --v8-pool-size=1 scripts/repeat_map_redteam_synthetic_20261029.cjs main
python -B scripts/repeat_map_redteam_precision_20261029.py main
python -B scripts/repeat_map_redteam_precision_20261029.py verify
python -B scripts/repeat_map_redteam_control_audit_20261029.py
TMPDIR="$PWD/results/repeat_map_redteam_20261029/generated" clang++ -O3 -std=c++17 scripts/repetition_fingerprint_20261029.cpp -o results/repeat_map_redteam_20261029/generated/fingerprint
python -B scripts/repeat_map_redteam_mechanism_20261029.py
node --single-threaded --v8-pool-size=1 scripts/repeat_map_redteam_io_audit_20261029.cjs
python -B scripts/repeat_map_redteam_closeout_20261029.py
python -B scripts/build_research_map.py
node tests/test_research_map.cjs
python -B scripts/check_artifact_budget.py

# Production Node also disabled concurrent recompilation, marking and sweeping.
# The interrupted production main used repeat_map_redteam_null_resume_20261029.cjs,
# then repeat_map_redteam_null_resume2_20261029.cjs after a second interruption.
# The original4000s stage allocation is exceeded; its separately hashed amendment
# preserves the owner10800s task cap and all statistical draw settings.
# It requires the preserved main_trace_interrupted.jsonl and INTERRUPTION_RECOVERY.json,
# replays the existing prefix under identical seeds, and appends only missing draws.
# See the recovery receipt for the original trace hash and exact checks.
# All interruption/replay time remains charged to the original task clock.
# Do not overwrite published frozen outputs; use fresh result storage for replay.
# Source/key seeds, fresh trial ranges, pilot/main chain settings and source pins are committed.
'''
    (OUT/'REPRODUCE.md').write_text(commands)
    generated=[]
    for f in sorted(GEN.rglob('*')):
        if f.is_file():generated.append({'path':str(f.relative_to(ROOT)),'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
    put(OUT/'GENERATED_MANIFEST.json',{'files':generated,'regeneration':'REPRODUCE.md','bulk_plaintext_and_Eye_duplicates_ignored':True})
    code=[{'path':str(f.relative_to(ROOT)),'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()} for f in sorted((ROOT/'scripts').glob('repeat_map_redteam_*_20261029.*'))]
    put(OUT/'CODE_MANIFEST.json',{'files':code})
    checkpoint('closeout_after_report_ledger_map_edits')
    print(json.dumps({'note':'notes/REPEAT_MAP_REDTEAM_20261029.md','safe':comp['safe_edge_set'],'null':null['certification'],'pending_folded':pending}))
if __name__=='__main__':run()
