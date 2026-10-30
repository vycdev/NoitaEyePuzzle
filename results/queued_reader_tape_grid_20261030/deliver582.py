"""Render compact receipts/report and perform lane1 administrative ledger fold."""
from common582 import *
import study582 as T
NOTE=ROOT/'notes/QUEUED_READER_TAPE_GRID_20261030.md'
NEXT='Attribute the queued-reader triangle-floor losses to guard breaks and queue trimming on the saved step582 groups, without changing the source or reader.'
def f(x):return 'undefined' if x is None else f'{x:.6f}' if isinstance(x,float) else str(x)
def joined(xs):return ' / '.join(f(x) for x in xs)
def report():
    clock('stage5_delivery_before',True)
    z=json.loads((D/'MAIN_SUMMARY.json').read_text());p=json.loads((D/'PILOT_SUMMARY.json').read_text());gate=json.loads((D/'PILOT_GATE.json').read_text());v=json.loads((D/'VERDICT.json').read_text());toy=json.loads((D/'TOY_FIRST.json').read_text())
    full=['# Full main card;64 whole groups per row','', 'All scalar cells are medians of whole-group values, except pooled first-event H and explicitly pooled rise. Floor-hit order is passages/extras/max-offsets/closures/noncommutations/triangle support. Closure69 is a threshold certificate, not an exact count.','',T.table(z),'|Cell|Floor medians P/X/O/C/NC/T|Binding floor|Corner exact95%|','|---|---|---|---|']
    for c,r in z.items():full.append(f"|{c}|{joined([r['floor_medians'][s] for s in T.FLOORS])}|{','.join(r['binding_floors'])}|{joined(r['corner_exact95'])}|")
    full+=['','|Cell|All five occupancy bins|Rise median / pooled|First-event H|Shape median / mean|','|---|---|---|---:|---|']
    for c,r in z.items():full.append(f"|{c}|{joined([r['occupancy_'+s] for s in T.BINS])}|{joined([r['rise_ratio'],r['pooled_rise_ratio']])}|{f(r['first_event_H'])}|{joined([r['shape_distance'],r['shape_distance_mean']])}|")
    full+=['','|Cell|Flat all / b / bc|Guard bank / selected|13-run / E1W1|Distinct E1W1 masks|','|---|---|---|---|---:|']
    for c,r in z.items():full.append(f"|{c}|{joined([r['flatness'],r['b'],r['bc']])}|{joined([r['guard_rate'],r['selected_guard_rate']])}|{r['run13_count']}/64 / {r['E1W1_run13_count']}/64|{r['E1W1_distinct_masks']}|")
    full+=['','Guard bank rate counts any last-output replacement in the A-letter bank; selected guard rate counts a replacement actually emitted. Nulls have no encoder guard rate. Every original/null has0/64 lag1–64 runs of length>=13. Full synthetic98-bit E1/W1 masks are in MAIN_FEATURES.csv; per-position pooled equality counts and language/book breakdowns are in MAIN_SUMMARY.json. Undefined group rises are retained rather than replaced by infinities; pooled ratios are separate.']
    (D/'MAIN_FULL_CARD.md').write_text('\n'.join(full)+'\n')
    tape=json.loads((D/'PILOT_TAPE_EFFECT.json').read_text())['contrasts'];main_tape=json.loads((D/'MAIN_TAPE_EFFECT.json').read_text())['contrasts']
    tl=['|Stage / pair|n|Mean stronger−weaker9–64 occupancy, percentage points|Paired bootstrap95%, points|','|---|---:|---:|---|']
    for stage,items in (('pilot',tape),('main',main_tape)):
        for name,r in items.items():tl.append(f"|{stage}: {name}|{r['n']}|{100*r['mean_difference']:.6f}|{joined([100*x for x in r['bootstrap95']])}|")
    losses=['|Cell / delay|Mean detected-passage loss against K0|Paired95%|','|---|---:|---|']
    for c,r in v['cells'].items():
        a=r['passage_loss_vs_K0'];losses.append(f"|{c}|{f(a['mean_difference'])}|{joined(a['bootstrap95'])}|")
    best=z[v['best_cell']];note=f'''# Queued reader × tape strength grid — step582, October30,2026

**PARTIAL. No readable unknown text appeared or was sought.** Stronger nested tapes reduce late repeats under the frozen public-book source, but the selected queued readers lose too much triangle support to preserve K0's six-floor joint rate. Best cell **QT_TC6_3** has **16/64 joints and5/64 corners**, versus K0's35/64 and1/64. The frozen PARTIAL branch is only the nonsignificant corner increase; it does not certify floor preservation or a candidate cipher. Weights: **Context+1, Heavy−1**, as preregistered; no other weight change.

## Scope, timing and inputs

Owner/orchestrator Tier1, lane1, namespace582000000+. Start **2026-10-30T07:47:04Z**; conservative UTC elapsed is charged as awake time on the owner-described never-sleeping Mac. Cap10,800seconds, research cutoff10:22:04Z, final25minutes reserved for delivery. CLOCK records each stage boundary and delivery checks. Stage1 froze07:56:44Z, Stage2 complete serialized preparation08:01:49Z; both are far inside their40/30minute caps. Pilot and main finish in under a minute each. Delivery remains inside the same cap. No helper remains.

One active numerical worker and one numerical thread; Python is the absolute `/Users/vycdev/eyeloop/venv/bin/python`, Node is single-threaded, and inherited nice10 is checked. A redundant nice command initially warned; the verified inherited priority was used thereafter. No agents, downloads or installations were used. All temporary/cache/bulk writes are local ignored generated storage. The source is unchanged548 **TB3/A+BE3**, nine pinned public books, fresh582 seeds; no source change or new guard/reader repair. K0, TC6 and TC4 share deck/read/S and nested8/6/4-pair prefixes, independently checked in every cohort. RAIL retains548's public two-transposition parity action and modulo41 even reader with no guard. QT uses modulusA and the exact inherited nonpersistent spare-bank guard. LF4-TC6 has the inherited three-letter reader history and no commit lag.

INPUTS authenticates65 exact pipeline/source files. No Eye body, array, hash or fit; private fixture, historical answer, game/save/login, process inspection/intervention, settings/power/event log or external post/contact was accessed. No running-step research output547/552/554/555/573/581 was consulted. At delivery only, pending552/576 handoff prose was folded administratively after research results were sealed; it did not alter any design, source, result or verdict. The98%-plus-proven-equivalence recovery gate is unchanged and untested.

## Theory frozen before groups

[THEORY](../results/queued_reader_tape_grid_20261030/THEORY.md) proves zero returns at lags1..d after an isolated one-letter fork **without the guard**. The decks are still equal while queue shifts differ by a−b, so ordinary read sites differ. With the guard, equality occurs exactly when both selected guards substitute the same spare label. Therefore the unconditional guarded early-zero assertion is refuted.

After d common input letters, the queues agree and persistent decks have a fixed relabelling sigma=E D^-1 forever. With last-output locations p=D^-1(lastL),q=E^-1(lastR), guarded banks obey sigma exactly iff **p=q, or both p and q lie outside the read set**. A particular output needs only equality of its two effective sites. One such matching output synchronizes last locations and restores all future covariance. A reachable two-state toy cycle in GUARD_CYCLE shows no finite queue-only bound for following the deck covariance map in general. This does not exclude an accidental alternative output isomorphism along a particular word. Passage counts must be physically redetected; a d-letter trim alone supplies no unconditional guarded suffix certificate.

The corrected490 route retains queues and last locations in conditional position moments: H'_(i,j)=H(U_x(i),U_y(j)), with guarded readout E[H(f(rL,p),f(rR,q))]. The pre-group late functional averages this from lag9 through64. More tape pairs can spread a discrepancy faster, motivating TC4≥TC6≥core8 late occupancy at fixed d, but cancellation, class trapping and guard correlations prevent a monotonicity theorem. No numeric TB3 moment forecast is claimed. PREDICTIONS retains548's actual pilot medians and this directional prediction before fresh groups; the class-mixed background can be wFF/41+wNN/42 rather than1/83.

## Controls and preparation qualifications

Independent pull-deck JavaScript and inverse-location Python encoders agree on **49,104 exhaustive N7–N9 binary words of lengths0..9 /393,312 characters**, with146,278 bank guard firings and exact decode. Initial-label equivariance extends these equality checks to every initial label permutation. The exhaustive isolated-fork/common-word census has141,120 paths,602,112 early ticks, **0 unguarded early equalities**,30,144 guarded early equalities,564,480 post-flush ticks and44,565 output violations of the deck map. There are **0 guard-condition discrepancies and0 post-flush deck-map changes**. These are exhaustive toy counts, not estimates of natural-language probabilities.

One full1027-character carrier per16cells plus both references traverses both detectors, the full counters, physical re-encryption/decode and its actual protected-block null:18 originals+18nulls,18,486 independently replayed characters. Null constraints preserve opening/fork sites, each detected block under a common feasible label permutation, body histograms and no doubles. Mixing/uniformity of the2048-proposal null remains unverified. Null floor survival is not independent mechanism evidence.

Before the pilot,112 serialized operand fixtures and **112 complete192-group-row fixtures** cover all verdict branches for every actual cell name through validation, aggregate, paired tests, table, final verdict and weights; NONE_REAL_TAPE is also exercised. Arithmetic rows are explicitly not physical carriers or power evidence.

Two loader prechecks rejected omitted copied-module paths before generating any carrier. The exact input list was completed, with logs preserved in CONTROL_FIX/SETUP_COMPLETION. The first physical set then passed encoder/null/count comparisons but exposed an unhashable inherited book-metadata dictionary in table preparation. **One documented metadata-schema fix** counts book.id while preserving full metadata in group rows; the full controls and finalizer were rerun before any pilot. SCHEMA_FIX and preserved original code/carriers record this preparation error. There were0 scientific comparison mismatches; these preparation failures are disclosed rather than silently treated as first-attempt success. The completed FREEZE and MAIN_FREEZE, not the earlier superseded preparation hashes, bind both experimental cohorts.

## Frozen instrument and pilot

Group corner: six floors jointly, S2∈[45,95], occ1–4≤6/144 and occ5–8≥8/144. Floors remain **18/13/4/69/119/25**. Closure UNKNOWN fails that floor;69 means at least69 certificates. Shape is secondary: sum over all five bins (group−Eye)²/Eye, using published rates4/144,11/144,17/288,34/576,17/1152. Ranking adds outside-band S2 distance/50, early excess, late shortfall and median group shape; ties are lexical.

The16-group pilot is8EN/8FI per16cells and both references:288originals+288nulls. K0-minus-null noncommutation mean−349, exact two-sided paired sign-flip **p=0.000030517578125**. RAIL4-minus-K0 early mean−0.108507 has the same exactp. Both binding gates pass, and the safety-factored runtime forecast29.78seconds fits. No arm has doubles or FLOOR_KILL. The fixed ranking keeps **QT_TC6_3, QT_TC6_2, QT_K0_2**. A weak cell never stops another cell. Full16-cell rows, own nulls and rank distances are in PILOT_FEATURES/PILOT_TABLE/PILOT_GATE; they are selection data, not main estimates.

{T.table({c:p[c] for c in ['K0','LF4_TC6']+T.CELLS})}

## Fresh main and verdict

Each kept cell and both references has64 fresh whole groups,32EN/32FI; book counts differ by at most1 within language. There are320originals+320own nulls /328,640 independently re-encrypted/decrypted characters. No group is dropped; no post-main selection replaces the pilot survivors. Best-cell ordering is frozen: corners, joints, shape, cell name. It selectsQT_TC6_3.

{T.table(z)}

QT_TC6_3's floor medians P/X/O/C/NC/T are34/34/4/≥69/611.5/22, floor hits **54/58/57/54/56/17 of64**; triangle support binds. Its corner rate is **5/64=7.8125%, exact95%[2.5854%,17.2978%]**. K0 and its own null each have1/64; LF4-TC6 has5/64. Paired corner comparisons against K0 and own null each have5wins/1loss/58ties, one-sided exactp=.109375. The best cell fails the≥7/64 candidate count, significance and joint-floor condition:25% joints versus K0's54.6875%, below the permitted49.6875% minimum. Its lower shape distance has52improvements/12worsenings, exact paired signp=2.2833e−7, but that alone cannot rescue the joint-floor failure. All three cells receive PARTIAL solely through their higher yet nonsignificant corner counts. No kill or NULL_REACHES branch fires.

The [full card](../results/queued_reader_tape_grid_20261030/MAIN_FULL_CARD.md) reports every requested metric for all originals/nulls: all six floors and binding floor, exact corner intervals, S2/E8, all five occupancy bins, rise, first-event H, flatness all/b/bc, secondary shape and guard rates. BestQT_TC6_3 has five occupancy medians .024306/.055556/.083333/.038194/.020399, first-eventH1.428015, median individual-group rise2.5 and pooled rise1.756173. Its bank guard median is.651899, selected-emission guard median.022882. No original or null has a lag1–64 run≥13; the13-run and complete synthetic E1/W1 mask are report-only. MAIN_FEATURES contains all98-bit masks; MAIN_SUMMARY contains per-position equality counts. No Eye mask is read or matched.

{chr(10).join(losses)}

These are detected-passage losses, not claims that every missing passage is caused by a d-letter trim or guard firing. Every cell's triangle floor and copied-passage count is measured from its own ciphertext.

## Tape-strength answer

**Yes, stronger nested tapes lower occupancy9–64 at fixed d under this source/key prior.** All eight TC4→TC6 and TC6→core8 pilot contrasts are negative with pointwise paired whole-group95% intervals below0. The fresh selected delay2 main contrast confirms the6→8-pair step: **−1.025391 percentage points,95%[−1.249380,−.811477]**. The other dose steps have only16-group selection-cohort evidence, not64-group confirmation. All intervals are10000 fixed-seed whole-group paired percentile bootstrap intervals; the twelve pilot intervals are pointwise, not simultaneous. RAIL→TC4 also changes guard and reader modulus, so cannot isolate tape strength.

{chr(10).join(tl)}

The early suppression and rising onset can coexist with a lower late background, but this grid does **not** jointly keep the structural floors. Relative to Eye's published.027778/.076389/.059028 first-three-bin rates, bestQT_TC6_3's early rate is close, its5–8rate is at the minimal corner threshold and its9–16rate remains high. Its loss of triangle support is decisive for the stronger floor-preserving claim. This is a finite-source synthetic mechanism screen, not a family exclusion, plaintext discovery or cipher SIGNAL.

## Replay, delivery and limits

REPLAY regenerates all **1,216 pilot/main original/null carriers byte-for-byte**, independently replays624,416 supplied plaintext characters, and rebuilds scores, ranks, summaries, tables, tests and verdict. All65 input pins pass. REFERENCE_AUDIT compares the new driver with the exact inherited K0/LF4 codec on162reference groups/166,374characters, including guard counts and decode. Shared source/detector/graph/scalar dependencies remain qualifications; this is deterministic reconstruction, not external independent replication. GENERATED_MANIFEST authenticates ignored fixtures, controls, failed setup receipts, jobs and carriers; REPRODUCE gives exact commands.

Lane1 folds all pending handoffs present at delivery, preserving source qualifications and correcting only relative link depth. README and the five-sentence daily ledger summary are updated; the existing fingerprint research-map node is updated without a new calibration node. Research-map tests and staged artifact budget run before commit/push. No AGENTS.md section is added.

NEXT: {NEXT}
'''
    NOTE.write_text(note)
    save('REPORT_CHECKPOINT.json',dict(status='COMPLETE',report=pin(NOTE),verdict=v['verdict'],weights=v['weights']))
    clock('report_checkpoint',True)
def ledger():
    clock('ledger_fold_before',True);ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();rest=old.split('\n\n',1)[1]
    summary="\n".join([
        'On October 30, 2026, we tested sixteen ways to delay a moving reader’s updates using made-up messages from nine public books.',
        'The completed checks passed, and three selected designs each ran sixty-four fresh groups alongside matched shuffles and two reference designs.',
        'Stronger update tapes reduced later repeats, but the best design passed all six structure requirements in only sixteen of sixty-four groups, compared with thirty-five for the standard reference.',
        'Its five whole-card successes versus one for the reference gave the predeclared PARTIAL result, with no statistically clear improvement and no readable unknown text.',
        'The next task is to explain the missing triangle support from the saved groups before changing the reader or source.'
    ])
    gate=json.loads((D/'PILOT_GATE.json').read_text());p=json.loads((D/'PILOT_SUMMARY.json').read_text());m=json.loads((D/'MAIN_SUMMARY.json').read_text())
    section=['## Step582 queued reader × tape strength grid','', '|Date / Tier / ID|Hypothesis, expected observation and test|Result and limits|','|---|---|---|']
    section +=[
        '|2026-10-30 / Tier1 /582-theory|A delayed moving reader may suppress early isolated-fork returns and preserve fixed relabelling after its queue flushes.|NOTHING for unconditional guarded claim: unguarded zero1..d; guarded collision iff both selected spares fire. Deck settles afterd common letters; guarded bank needs equal last locations or both outside read. Reachable toy guard cycle defeats a queue-only deck-map guarantee. [Report](QUEUED_READER_TAPE_GRID_20261030.md).|',
        '|2026-10-30 / Tier1 /582-controls|Independent encoders, physical/full-null carriers and serialized finalizer must agree before fresh groups.|PASS after disclosed loader preparation and one book-metadata schema fix:49,104toy words/393,312characters,141,120fork paths;0unguarded early hits,30,144guarded hits,44,565post-flush output-map violations,0condition/deck-map discrepancies.18full carriers+18nulls and112full192-row finalizer fixtures pass. No scientific comparison mismatch.|',
        '|2026-10-30 / Tier1 /582-power|Fresh16whole groups/cell,8EN8FI; binding K0-nullNC and RAIL4-K0early exact sign-flip gates.|PASS bothp=.000030517578125; no kills; fixed top3TC6d3/TC6d2/core8d2. No single weak-cell stop; runtime fits.|'
    ]
    for c in T.CELLS:
        r=p[c];desc=f"pilot joints{r['joint_count']}/16,corners{r['corner_count']}/16,S2={f(r['S2'])}"
        if c in m:
            r=m[c];desc+=f"; fresh64 joints{r['joint_count']},corners{r['corner_count']},S2={f(r['S2'])},E8={f(r['E8'])}; PARTIAL via nonsignificant corner increase"
        else:desc+='; not kept by frozen rank, no main estimate'
        section.append(f'|2026-10-30 / Tier1 /582-{c}|Keep floors and rising onset while lowering late repeat background; fixed source, paired synthetic pilot then64fresh if selected.|UNCLEAR / {desc}. No Eye input or fitted key. [Tables](../results/queued_reader_tape_grid_20261030/PILOT_TABLE.md).|')
    section +=[
        '|2026-10-30 / Tier1 /582-main|Joint floor-preserving full-card improvement with own null and pairedK0/LF4-TC6.|UNCLEAR / PARTIAL: bestTC6d3 floors54/58/57/54/56/17of64, joints16versusK035,corners5versus1andownnull1, bothpairedp=.109375; S2=61.5,E8=.202564,occ1–4/5–8/9–16=.024306/.055556/.083333. Triangle binds; no candidate, readable unknown text or recovery credit. Frozen changesContext+1,Heavy−1.|',
        '|2026-10-30 / Tier1 /582-strength|At fixed delay, nested4→6→8pair tapes should lower9–64occupancy.|UNCLEAR / conditional directional lead: all8nested pilot contrasts negative with pointwise95%below0; freshd2six→eightpairs−1.025391percentage points, paired95%[−1.249380,−.811477]. Does not retain K0joint floors; other steps only16selection groups.1216carriers regenerate byte-for-byte,624416characters independently replay,65pins pass.|',
        '',f'NEXT: {NEXT}',''
    ]
    folded=[];imports=['## Incoming lane handoffs folded at step582','','Administrative imports after research completion; their claims and limits remain those of their authors. They did not change the frozen582 study.','']
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        b=p.read_text();folded.append(dict(**pin(p),original_text=b))
        # A pending file is one directory deeper than IDEAS.md.
        b=b.replace('(../../results/','(../results/').replace('(../notes/','(')
        import re
        b=re.sub(r'\(\.\./(?!results/)([^)]+\.md(?:#[^)]*)?)\)',r'(\1)',b)
        imports.extend([f'### Imported {p.stem}','',b.strip(),'']);p.unlink()
    ledger.write_text(summary+'\n\n'+'\n'.join(section)+'\n'+'\n'.join(imports)+'\n'+rest)
    save('LEDGER_FOLD.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),count=len(folded),files=folded,administrative_only=True))
    readme=f'''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** [Step582](notes/QUEUED_READER_TAPE_GRID_20261030.md) tested sixteen delayed moving-reader/tape combinations on synthetic public-book messages and completed64fresh groups for three selected cells.

Stronger tapes reduced late repeats, but the best cell retained only16/64joint structural-floor passes versus K0's35/64. Its5/64corners versus1/64for K0 and its own null were not significant, giving the frozen **PARTIAL** result and changesContext+1,Heavy−1. The last-output guard can break both early-zero and post-queue output-relabelling claims; the report states the exact conditions. No Eye input was read or fitted.

Lane1's [ledger](notes/IDEAS.md) includes incoming handoffs with their original limits. See the [research map](research-map.html) and unchanged [98% plus proven-equivalence gate](AGENTS.md).

Next: {NEXT}
'''
    (ROOT/'README.md').write_text(readme)
    mapfile=ROOT/'data/research-map.json';data=json.loads(mapfile.read_text());node=next(n for n in data['nodes'] if n['id']=='fingerprint-catalogue')
    node['observed']+=' Step582: frozen16-cell queued-reader/tape grid; exact guarded early-zero/settling qualifications and exhaustive controls pass after disclosed preparation fixes. Both16-group binding sign-flip powers p=.000030517578125; TC6d3/TC6d2/core8d2 selected. Fresh64/cell bestTC6d3 floors54/58/57/54/56/17,joints16versusK035,corners5versus1andownnull1,bothpairedp=.109375,S2=61.5,E8=.202564; PARTIAL only through nonsignificant corner increase. Six->eightpairs atd2 lowers9–64occupancy1.025391points,paired95%[.811477,1.249380]lower. Triangle floor loss prevents full floor-preserving claim. No Eye read/fit; frozenchangesContext+1,Heavy−1.'
    node['limits']+=' Step582 uses unchanged548 TB3/A+BE3 and9public books. Onlythree selected cells have fresh64-group main; all other dose contrasts use16selection groups and pointwise intervals. Guard cycle refutes the deck covariance map guarantee, not every possible accidental output isomorph. Loader/schema preparation fixes and complete pre-pilot rerun disclosed; no scientific mismatch or owner recovery credit.'
    node['next']=NEXT+' Preserve every historical stopped branch and recovery gate.'
    node.setdefault('evidence',[]).append(dict(path='notes/QUEUED_READER_TAPE_GRID_20261030.md',label='Step582 frozen queued-reader/tape grid: conditional late reduction, triangle-floor loss, PARTIAL'))
    mapfile.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    clock('ledger_fold_checkpoint',True)
def manifest():
    save('GENERATED_MANIFEST.json',dict(files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()],reproduction='REPRODUCE.md',scope='Only this task generated directory; no historical/private answer artifacts.'))
    save('START.json',dict(start_utc=START.isoformat(),clock_source='clock tool initial read2026-10-30 07:47:04UTC',hard_cap_awake_seconds=CAP,reserve_seconds=RESERVE,namespace=582000000,one_numerical_worker=True,python=PY))
if __name__=='__main__':report();ledger();manifest()
