"""Compact report, manifest and lane1 ledger fold; no research generation."""
from common548 import *
import re,subprocess
def loadj(name):return json.loads((D/name).read_text())
def f(x):return 'undefined' if x is None else f'{x:.6f}' if isinstance(x,float) else str(x)
def tables():
    z=loadj('PILOT_SUMMARY.json');floors=list(__import__('counters').FLOORS);rows=[]
    for name,v in z.items():
        e=v['occupancy_1_4'];l=v['occupancy_5_8'];p=v['pooled_lag_counts'];pe=sum(p[:4]);pl=sum(p[4:8])
        rows.append(dict(id=name,six_floor_medians={k:v[k] for k in floors},joint_count=v['joint_count'],corner_count=v['corner_count'],S2=v['S2'],E8=v['E8'],occupancy_median={k:v['occupancy_'+k] for k in ('1_4','5_8','9_16','17_32','33_64')},ratio_of_bin_medians=l/e if e else None,pooled_rise_ratio=pl/pe if pe else None,first_event_H=v['first_event_H'],b=v['b'],bc=v['bc'],flatness=v['flatness'],run13_count=v['run13_count'],E1W1_run13_count=v['E1W1_run13_count']))
    save('PILOT_FULL_CARD.json',dict(rows=rows,aggregation='Scalar/floor/occupancy cells are medians of8 whole groups. Rise ratios explicitly distinguish ratio of separate bin medians from pooled bin counts; zero early denominator stays undefined. First-event H pools events/risk. All main cells remain unmeasured.'))
    table=['|Arm|Floor hits P/X/O/C/NC/T|Joints|Corners|S2|E8|Occ1–4 /5–8|','|---|---|---:|---:|---:|---:|---|']
    for name,v in z.items():table.append(f"|{name}|{'/'.join(str(v['floor_hits'][k]) for k in floors)}|{v['joint_count']}/8|{v['corner_count']}/8|{f(v['S2'])}|{f(v['E8'])}|{f(v['occupancy_1_4'])} / {f(v['occupancy_5_8'])}|")
    detail=['|Arm|Floor medians P/X/O/C/NC/T|Occ9–16 /17–32 /33–64|Rise: median bins /pooled|First H|Flat /b /bc|13-run /E1W1|','|---|---|---|---|---:|---|---|']
    for r in rows:detail.append(f"|{r['id']}|{' / '.join(f(r['six_floor_medians'][k]) for k in floors)}|{' / '.join(f(r['occupancy_median'][k]) for k in ('9_16','17_32','33_64'))}|{f(r['ratio_of_bin_medians'])} / {f(r['pooled_rise_ratio'])}|{f(r['first_event_H'])}|{f(r['flatness'])} / {f(r['b'])} / {f(r['bc'])}|{r['run13_count']}/8 / {r['E1W1_run13_count']}/8|")
    return '\n'.join(table)+'\n','\n'.join(detail)+'\n'
def report():
    clock('delivery_report_before',delivery=True);table,detail=tables();pred=loadj('PREDICTIONS.json');menu=loadj('MENU.json');gate=loadj('PILOT_GATE.json');controls=loadj('ENCODER_CONTROLS.json')
    preds=['|Arm|Occ1–4|Occ5–8|Rise|Isolated E[S2]|Method|','|---|---:|---:|---:|---:|---|']
    for r in pred['rows']:preds.append(f"|{r['id']}|{f(r['occupancy_1_4'])}|{f(r['occupancy_5_8'])}|{f(r['rise_ratio'])}|{f(r['S2'])}|{'N² finite sums' if r['id'].startswith('WB') else 'explicit queue MC'}|")
    menus=['|ID / persona|Exact rule|Novelty / nearest rows|Settling / bits|','|---|---|---|---|']
    for r in menu['rows']:menus.append(f"|{r['id']} / {r['persona']}|{r['exact_rule']}|{'new scoped' if r['new_scoped'] else 'extension'}; {' / '.join(r['nearest_prior'])}. {r['novelty_reason']}|{r['settling']} common letters;413.899301 mechanical D /0 deduced|")
    powers=['|Arm|Mean early arm−K0|Exact bootstrap95%|Full width|Gate|Planning groups|','|---|---:|---|---:|---|---:|']
    for name,r in gate['early_contrasts'].items():powers.append(f"|{name}|{f(r['mean_difference'])}|[{f(r['interval95'][0])},{f(r['interval95'][1])}]|{f(r['interval_width'])}|{'PASS' if r['pass_gate'] else 'FAIL'}|{r['needed_groups_observed_width']}|")
    text=f'''# Marathon31: delayed commit and pipelined state — step548, October30,2026

**UNPOWERED. No readable unknown text appeared or was sought.** Plain commit lag does **not** prove zero early returns: equal resumed letters return with probability1 while the decks remain equal. A queued moving reader does prove zero at lags1..d after an isolated one-letter fork, and regains fixed relabelling after exactly d common letters in the worst case. The whole-card pilot passed baseline sensitivity but failed the required early-contrast width gate. No main cohort or family-weight update is authorized.

## Scope and clock

Owner/orchestrator Tier1, lane1, namespace548000000+. Start **2026-10-30T06:48:55Z**; hard awake cap14,400s, research deadline10:23:55Z, delivery reserve1,500s. Every UTC second is conservatively charged on the owner-described never-sleeping Mac, including the transient interruption. Complete Stage1 freeze07:18:25Z (1,770.73s), Stage2 checkpoint07:22:04Z, pilot checkpoint07:22:42Z (2,027.12s), deterministic delivery replay07:25:03Z. Stage1<60minutes, Stage2<40minutes, pilot<40minutes. CLOCK records before/checkpoint times; delivery stays inside the same cap.

One active numerical worker and one numerical thread; explicit `/Users/vycdev/eyeloop/venv/bin/python`, Node single-thread flags, inherited nice10 verified. All task/temp/cache/bulk writes stay in this clone. No helper remains. The transitive public-book/source closure is pinned in INPUTS and PIPELINE_INPUT_CLOSURE; copied 511/523 source, K0, 172 detectors/counters and461 null are local. No earlier ignored generated packet was required. Only nine pinned public books are used. No download/install was needed.

No Eye body/array/read/hash/fit, private fixture, historical answer, game/save/login, external research post/contact, other-process inspection/intervention, system/power setting or event-log access occurred. Only the published reference occupancy4/144→11/144, S2=66/1152, E8=.227, H=1.41 and inherited six-floor card were used. Copied modules contain older reference constants that were not used to rank or fit mechanisms. A root filename-only lookup for research-map/.gitignore yielded unrelated result filenames; no contents from those paths or forbidden inputs were opened. Other lanes' pending prose is handled only as the authorized administrative ledger fold after research stops. The98%-plus-proven-equivalence gate is unchanged and untested.

## Stage1a: theorem and floor cost

[THEORY](../results/marathon31_delayed_commit_20261030/THEORY.md) gives conventions, proofs and the exact delayed-clock490 moment recursion. Outputs precede commits; lag1 follows the first unequal letter. For ell<=d, both decks remain identical, so equality is **equivalent to current plaintext equality**. With unequal letters until K then permanently common text, o_ell=P(K<=ell) in this range. For K=1, every one of the first d outputs returns. This refutes the unrestricted premise; zero requires the source to remain unequal.

Queues flush after **d common input letters**: at output K+d both pending queues are identical, so identical future right updates preserve one fixed output relabelling E D^-1. The uniform deck-state bound is sharp when the last old unequal updates differ. Particular words, equal pending queues or degenerate keys may settle sooner. A common passage of length L guarantees only its suffix of length max(0,L-d). The detector requires length24, three repeated-label constraints and at most one-quarter literal equalities; every condition must be rechecked after trimming. The18/13 passage/extras floors remain18/13: subtracting d from those counts is invalid. Passage merging, splitting and accidental windows prevent an exact count loss from d alone.

The retained public action is S(i)=i+1 mod83 followed by one addressed transposition on each parity rail: T_a exchanges rail addresses a and a+1 mod41. WB reads2a and delays the update by d. PIPE additionally reads2((a+sum(pending letters+1)) mod41), blanks contributing0. All read sites are even and every delayed action sends them to odd sites, proving universal no doubles without LF reader repair. For a single fork a!=b followed by common text, the PIPE queue sums differ by a−b modulo41 for d ticks, giving exactly zero early equalities. More than one unequal pair can cancel this sum; no K>1 or whole-card zero guarantee is asserted.

## Catalogue, novelty and frozen settings

Twelve mechanisms from four unused roles, **eight scoped new** against the reviewed M1–30 notes, IDEAS and research map. Bell-ringing, cable knitting, tape-loop music, elevators, cache-coherence and optical delay-line roles were rejected as reused. These are reasoning perspectives of one executor; no agents or people were contacted. Novelty concerns concrete timing/reader rules, not new abstract families or worldwide invention. MENU gives exact cited ledger excerpts and key columns. All catalogue laws have a finite-context flushing proof; unselected rows have zero empirical coverage.

{chr(10).join(menus)}

The public rail rule applies to every row unless its rule explicitly changes release/read timing; all initial queues are public blanks. Only D has free formal key tuples, log2(83!)=413.899301bits, with zero extra secret action/queue bits and zero inferred bits. The experiment samples D from a32-bit seed, not uniformly from83!, and equality scores cannot identify D's naming bits. No optimized action/key is inferred.

Kept arms, ranked by frozen predicted corner distance: **PIPE6, PIPE4, PIPE2, WB1, WB4**. Exactly five eligible parameter arms are kept; there is no post-pilot selection or retuning. WB is an explicit IM16-BD/IM13-PD extension. PIPE combines that delayed commit with a moving rail reader; it is not the previous LF repair rule. Hosts are Letter-dependent for WB and Context for PIPE.

## Predictions before physical groups

Each book uses its490 NATURAL_K histogram and exact normalized order0 letter frequencies, independent unequal pairs until K and iid permanently common inputs thereafter. Books are equal within language, EN/FI each one-half. WB predictions are finite N² moment sums evaluated in Float64; PIPE forecasts explicitly carry both queues over8,192 independent forks/book/arm. They are isolated absorbed-episode surrogates, **not forecasts for TB3 natural prose, whole-card floors, or first-return hazards**. S2=36 times the expected lag1–32 count; E8 is a ratio of expectations. The much smaller observed PIPE6 S2 under TB3 is not a validation of this different surrogate.

{chr(10).join(preds)}

All pure delays requested in Stage1a are included, even WB2/3/6 that are not kept. Distance=abs(E[S2]−66)/50 plus normalized early excess over6/144 and late shortfall below8/144. PIPE MC errors are retained per book in PREDICTIONS; this ranking is a fixed predictive heuristic, not fitted evidence.

## Stage2 exact controls and complete rehearsal

The JS encoder pulls deck labels; the separately written Python encoder moves inverse label locations. They agree on **{controls['calls']:,} cases /{controls['characters']:,} characters**: every binary word length0..8 from every pending queue over{{blank,0,1}} at each N7/8/9. Exact output relabelling equivariance extends identity-deck agreement to all N! initial label permutations. There are{controls['queue_settling_cases']:,} exhaustive queue-flush cases and{controls['fixed_relabelling_transition_checks']:,} full-map transition checks. Controls confirm2,736 isolated PIPE zero ticks and396 WB equality ticks, plus every pending-action/even-reader no-double site pair. Native83 physical supplied-key replay runs on every real fixture and pilot packet.

A separately organized fixed-K decomposition matches2,880 full-size moment cells within7.78e−16; nine nonuniform rational N7/8/9 physical-path laws agree within2.50e−16. No encoder, covariance, moment or finalizer mismatch occurred.

**Before the pilot**,70 serialized fixtures,14 per actual arm name, traversed the real aggregate→JSON→table/prose finalizer. They cover all six verdict branches, kill precedence, both PARTIAL branches, full/partial null vetoes, zero/undefined E8, ties, S2 boundaries and exact occupancy boundaries. Exact bootstrap/sign-flip pass/fail arithmetic is rehearsed. These arithmetic rows do not feed a carrier null. Separately, five construction-backed1027-character carriers and five nulls traverse the actual461 sampler, both detectors, scalar masks, graph floors, returns, run/mask counters and validation. All5,135 characters independently re-encrypt/decode; the E1/W1 isolated fork confirms the WB-one/PIPE-zero claims. No fixture relies on a guaranteed count while skipping its null/normalisation. Passage-length/repeat boundary fixtures retain the trimming qualification above.

The preliminary prediction-preparation seal is preserved. The complete Stage1 seal at07:18:25 includes theory, mechanisms and finalizer before any physical controls; the Stage2/PILOT seal precedes all pilot groups. No setting or success-rule amendment followed any pilot observation.

## Frozen corner, null, power and verdict order

Group corner: **six floors jointly AND S2∈[45,95] AND occ1–4<=6/144 AND occ5–8>=8/144**. E8 is reported, never an alternative corner leg. UNKNOWN closure or triangle conflicts fail the relevant floor. Closures stop at69 certificates; a69 cell can be a lower bound, not an exact census.

The order is DOUBLES_KILL; FLOOR_KILL; NULL_REACHES; CANDIDATE; PARTIAL; NONE. Pilot floor kill is0/8 joints with K0>=2/8. Null reach is the inherited conservative partial-OR veto frozen before results: original has at least one joint; null joints>=K0; null median S2 in band OR null median rise leg. CANDIDATE requires corner rate above both K0 and own null and joints>=K0. PARTIAL requires joints>=K0 and S2 in band without the rise, or all six median floors and median return legs but no joint group corners.

Each own null preserves opening/fork sites, per-body histograms, detected block kernels under one feasible common relabelling, and no doubles. It uses2,048 feasibility-conditioned transpositions and capped residual shuffles. Mixing/uniformity is unverified; conditional floor preservation is not independent mechanistic evidence.

Power first requires K0 versus K0-null exact paired sign-flip p<=.05 on joint floors OR noncommutations. Every non-killed arm must also have abs(mean early arm−K0 contrast) greater than the **full width** of its exact empirical whole-group95% bootstrap interval. All8^8 ordered resamples are represented by6,435 multinomial count vectors. Any failure stops the whole campaign; no replacement arm or sample increase is allowed here. Planning n=ceil(8(width/abs(mean))²), at least6, is a conditional observed-effect estimate, not guaranteed power.

## Eight-group power pilot: binding stop

Eight whole groups per arm,4EN/4FI, with paired K0 and each own protected-block null: **48 originals +48 nulls /49,296 supplied plaintext characters**. No arm has doubles or hits FLOOR_KILL. K0 has5/8 joint floors; its null6/8. Joint-floor sign-flip p=1, but all eight K0-minus-null noncommutation contrasts are negative, giving exact two-sided p=**.0078125**, satisfying the first OR gate. Mean noncommutation contrast−990.375, SE342.720781; the observed-effect2SE planning count is6. Joint-floor planning count is32.

{chr(10).join(powers)}

The PIPE4/6 intervals exclude zero but still fail the deliberately stricter **contrast > full interval width** rule. PIPE4/6 first-four-bin contrasts coincide because both queues retain all post-fork letters over those four ticks; this is not independent replication. Needed group counts are29 for PIPE4/6 and52 for PIPE2. WB power passes, but the frozen any-arm stop prevents a WB-only main.

{table}

These are **pilot descriptions**, not main estimates or authorized arm verdicts. PILOT_SUMMARY's six-way labels are diagnostic outputs of the rehearsed arithmetic; the authoritative result is global UNPOWERED and overrides them.

{detail}

PIPE4 is the strongest descriptive floor-preserving pilot arm: floor medians34/34/4/≥69/521.5/26.5 and joints5/8, equal to K0; S2=106 exceeds95 and late occupancy.048611 is below8/144=.055556. Its E8=.059285 and early median0 do not establish the full corner. PIPE6, first in the pre-pilot rank, reaches S2=75.5 but loses median floors to3.5/3.5/1/1.5/10.5/12 and joints3/8; its late occupancy.017361 is also low. Both WB arms retain8/8 joints but have S2 medians325.5/352.5 and high early occupancies. These are observations from the fixed conditional source, not family exclusions.

Separate bin medians need not add to median S2. Zero median early occupancy makes the ratio of bin medians undefined; pooled ratios are separately labelled in PILOT_FULL_CARD. First-event H pools first-event/risk counts and differs from occupancy. Every arm/null has0/8 groups with a lag1–64 run>=13, including E1/W1; full98-bit synthetic E1/W1 masks are in PILOT_FEATURES.csv and per-position equality counts in PILOT_SUMMARY. No actual Eye mask is read or matched.

## Main status, delivery and limits

Stage4 is **NOT_RUN_RULE_STOP**, not0/32 and not an external blocker. No fresh main groups, larger replacement pilot or tuning ran after UNPOWERED. All requested main floors, joints, S2/E8, five occupancy bins, rise/H, flatness,13-runs and masks are therefore unmeasured; the complete pilot counterparts above do not substitute for them. Pre-registered UNPOWERED weights are **none**. No CANDIDATE, cipher SIGNAL, Tier2 promotion or recovery credit is claimed.

REPLAY reconstructs all96 pilot carriers byte-for-byte, recomputes every score/aggregate/table/prose, independently verifies49,296 characters and all96 first-event/run/mask rows, replays70 serialized finalizer cases and authenticates44 transitive input pins. The inherited source, discovery graph and null remain shared dependencies; reconstruction is not fresh replication. GENERATED_MANIFEST pins ignored control cases, forecasts, carriers, fixtures and the executable; REPRODUCE gives commands and exact seed namespaces. Lane1 folds every pending *_IDEAS_ROWS handoff present at delivery, correcting only path depth and retaining the authors' limits, then rebuilds/tests the research map and checks the staged artifact budget. No Completed section is added to AGENTS.

NEXT: Derive a source-conditioned bound linking PIPE4/PIPE6 queue settling, passage-floor survival and delayed return mass before a larger synthetic cohort.
'''
    (ROOT/'notes/MARATHON31_DELAYED_COMMIT_20261030.md').write_text(text)
    save('REPORT_CHECKPOINT.json',dict(status='WRITTEN',report=pin(ROOT/'notes/MARATHON31_DELAYED_COMMIT_20261030.md'),main='NOT_RUN_RULE_STOP',weight_change='none'))
    clock('delivery_report_checkpoint',delivery=True)
def fold():
    clock('delivery_ledger_before',delivery=True);ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();pending=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'));receipts=[];pieces=[]
    for p in pending:
        content=p.read_text()
        def move_link(m):
            target=m.group(1)
            if target.startswith('../../'):target='../'+target[6:]
            elif target.startswith('../'):target=target[3:]
            return ']('+target+')'
        converted=re.sub(r'\]\(([^)]*)\)',move_link,content)
        marker='### Imported '+p.stem
        if marker not in old:pieces.append(marker+'\n\n'+converted.strip()+'\n')
        receipts.append(dict(source=pin(p),converted_sha256=hashlib.sha256(converted.strip().encode()).hexdigest(),marker=marker))
    menu=loadj('MENU.json');own=['## Step548 Marathon31 — delayed commit and pipelined state','', '|Date / Tier / ID|Hypothesis / test|Result and limits|','|---|---|---|']
    for r in menu['rows']:
        scope='UNPOWERED pilot' if r['selected'] else 'CATALOGUE ONLY / NOT RUN'
        own.append(f"|2026-10-30 / Tier1 / IM31-{r['id']}|{r['exact_rule']} {'New scoped' if r['new_scoped'] else 'Extension'}; nearest {' / '.join(r['nearest_prior'])}.|{scope}. Finite-context covariance after{r['settling']} common letters;0 extra secret action bits,0 inferred bits. [Report](MARATHON31_DELAYED_COMMIT_20261030.md).|")
    own.extend(['|2026-10-30 / Tier1 /548-theory|Test early-zero and settling for delayed commits; exact490 moment clock.|Unconditional early-zero REFUTED: K=1 gives equality1 at lags1..d for WB. PIPE moving-reader queue gives0 under isolated K=1; fixed relabelling after d common letters. Passage suffix loses up to d letters;18/13 floors must be recounted.|','|2026-10-30 / Tier1 /548-controls|Independent encoders, exact moments, serialized finalizer and actual null fixtures before pilot.|PASS1,384,299 toy cases/9,714,474characters;295,740 fixed-map transitions;2,736 PIPE-zero and396 WB-one ticks;70 finalizer paths and5 originals+5 full null routes pass.|','|2026-10-30 / Tier1 /548-pilot|8whole groups/arm, paired K0 and own protected-block null; exact signs plus early-contrast width gate.|UNPOWERED: K0NC p=.0078125, but PIPE4/6 mean early contrast−.051215 has interval width.097222; planning29groups, PIPE2 planning52. PIPE4 joint5/8,K0=5/8,own-null5/8; S2=106,E8=.059285,occ0/.048611. No32-group main, retuning, weight change, Eye fit or readable unknown text.|','', 'NEXT: Derive a source-conditioned bound linking PIPE4/PIPE6 queue settling, passage-floor survival and delayed return mass before a larger synthetic cohort.',''])
    summary='\n'.join(['On October 30, 2026, we tested five delayed-update and queued-reader machines using made-up messages from public books.','Delaying updates alone makes equal resumed letters match during the delay, while a moving reader queue can prevent those early matches after a single changed letter.','The independent encoders and the complete counting and shuffle controls passed, but the eight-group pilot was too uncertain under its fixed power rule.','The main experiment stopped without changing family scores, reading any Eye input, or finding readable unknown text.','The next task is to explain the tradeoff between queue delay, copied-passage survival and later returns before running a larger comparison.'])
    if '## Step548 Marathon31 — delayed commit and pipelined state' not in old:
        new=summary+'\n\n'+'\n'.join(own)+'\n## Incoming lane handoffs folded at step548\n\nThe following are administrative imports; their original limits and historical NEXT statements remain scoped to their source tasks.\n\n'+'\n'.join(pieces)+'\n## Previous daily summary retained\n\n'+old
    else:new=old+'\n\n'+'\n'.join(pieces)
    ledger.write_text(new)
    for item,p in zip(receipts,pending):
        assert item['marker'] in new
        p.unlink()
    previous=loadj('LEDGER_FOLD.json') if (D/'LEDGER_FOLD.json').exists() else dict(files=[])
    records=previous['files']+receipts
    save('LEDGER_FOLD.json',dict(status='COMPLETE',files=records,count=len(records),receipt='Original handoff bytes remain in Git parent history; only relative Markdown path depth is adjusted when moving pending/ text into IDEAS. No scientific claims regraded.',ledger=pin(ledger)))
    (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** [Step548: Marathon31](notes/MARATHON31_DELAYED_COMMIT_20261030.md) stops **UNPOWERED** after its synthetic eight-group pilot.

Five delayed-update and queued-reader arms passed exact encoder and complete null controls. Plain update delay does not ensure zero early returns; the moving-reader variant proves it for an isolated one-letter fork. PIPE4 retained K0's5/8 joint-floor rate but had S2=106 and late occupancy7/144, while its early-effect uncertainty failed the fixed power rule. No main cohort, Eye access or family-score change followed.

Lane1 folded{len(records)} pending handoffs into the [research ledger](notes/IDEAS.md), preserving their control, source and timing qualifications. Earlier forced-repeat, solver and coset results and rest rules remain recorded there. See the [research map](research-map.html) and [98% plus proven-equivalence gate](AGENTS.md).

Next: derive a source-conditioned bound connecting queue settling, passage survival and delayed return mass before a larger synthetic comparison.
''')
    clock('delivery_ledger_checkpoint',delivery=True)
def manifest():
    paths=sorted(p for p in G.rglob('*') if p.is_file())
    save('GENERATED_MANIFEST.json',dict(files=[pin(p) for p in paths],total_bytes=sum(p.stat().st_size for p in paths),scope='Only this task owned generated/ subtree; no other results/private input traversal.'))
if __name__=='__main__':{'report':report,'fold':fold,'manifest':manifest}[__import__('sys').argv[1]]()
