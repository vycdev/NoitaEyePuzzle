"""Compact report/ledger/map delivery; no input solving or Eye loader."""
from a30_legal4_939_common import *
from a30_legal4_939_setup import fold

def deliver():
 clock('delivery_before');pilot=read(R/'PILOT.json');fc=read(R/'FORECAST.json')['forecasts'];recount=read(R/'RECOUNT.json');queue=read(R/'QUEUE.json');freeze=read(R/'PILOT_FREEZE.json');folds=read(R/'LEDGER_FOLD.json');ready=[r for r in RULES if pilot['labels'][r]=='LEGAL_GATE_READY'];best=min(ready,key=lambda r:fc[r]['gate8_two_worker_hours'])if ready else None
 table=['|Rule|Label|Shapes|Eight-case hours|Plants: keys/texts|Structural keys/texts|Wrong-rule keys/texts|Draft|','|---|---|---|---:|---|---|---|---|']
 for rule in RULES:
  rr=[r for r in pilot['rows']if r['rule']==rule];plants=[r for r in rr if r['kind']=='PLANT'];nulls={r['kind']:r for r in rr if r['kind']!='PLANT'}
  nums=lambda r:f"{r['accepted_keys']}/{r['distinct_texts']}"
  table.append(f"|{rule}|{pilot['labels'][rule]}|Both923crib shapes, no crib|{fc[rule]['gate8_two_worker_hours']:.6f}|{', '.join(map(nums,plants))}|{nums(nulls['STRUCTURAL'])}|{nums(nulls['WRONG_RULE'])}|{'Yes'if rule in ready else'No'}|")
 growth=[]
 for r in pilot['rows']:
  if r['kind']=='PLANT':growth.append(f"{r['case']}: one-symbol {r.get('one_symbol_accepted_keys')}keys/{r.get('one_symbol_distinct_texts')}texts, two-symbol subset {r['two_symbol_accepted_keys']}keys/{r['two_symbol_distinct_texts']}texts; ratio {r.get('one_to_two_key_ratio')}")
 totalfolds=sum(len(x['rows'])for x in folds);closed=dict(awake_checkpoint_seconds=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds(),numerical_machine_minutes=used()/60,ready_rules=ready,labels=pilot['labels'],folded_files=totalfolds,queue_planning_hours=queue['total_planning_hours'],no_eye_read=True);write(R/'CLOSE.json',closed)
 exactplants=sum(r['exact_plaintext']for r in pilot['rows']if r['kind']=='PLANT');nullkeys=sum(r['accepted_keys']for r in pilot['rows']if r['kind']!='PLANT')
 report=f'''# Finnish A30 full-key legality for T1/H2/B3/L1 — step939

**{exactplants}/8 fresh synthetic plants recover exactly; eight primary nulls accept {nullkeys}keys. {len(ready)} rules earn LEGAL_GATE_READY engineering packages. No Eye ciphertext was read, hashed or fitted, and no readable Eye text appeared.**

Start2026-11-02T20:46:35Z; initial commit`7db7a3aaf1a4930099b1c3a12d833fad3db34868`; lane1. Hard limits3.5hours measured awake and100numerical machine minutes, one numerical worker. This Mac never sleeps, so UTC elapsed is charged as awake. CLOCK.jsonl checks every stage; MACHINE.jsonl charges every build, control, discarded precheck/timing, pilot, supplement and verification, plus a conservative delivery allowance. CLOSE.json records {closed['numerical_machine_minutes']:.3f}machine minutes at a {closed['awake_checkpoint_seconds']/60:.3f}minute awake checkpoint. Final map/artifact/Git closeout stays under the same limits.

'''+ '\n'.join(table)+f'''

The primary pilot supplies ONE keyword symbol for T1/B3/L1 and TWO for H2, the costliest rule. All labels remain unknown; no opening guess, language score or EQ filter is used. Both923“shapes” are OPEN_6 and OPEN_SHARED_6 predicates on the same encoder. A complete no-crib search covers their superset, so both are covered and no action shape is omitted. Pilot results do not establish full-width uniqueness or pass the owner's four-plant gate.

## Frozen method, controls and exact speed work

PINS.json pins923/932A30 encoder/shape sources and936LEGAL.md, engine and forecast. Stage0replays one stored923A30encryption per rule byte-exactly, decoding all1027characters with the known key. No other historical answer input was used. All four roundtrips pass. Final ENGINE_FREEZE_AUDIT.json explains two intermediate receipt drifts: common.py's docstring/cache location and run.py's list of files to hash. Exact inverse edits reproduce the original hashes. Solver/input-generation code and the pilot's checked engine hash remain unchanged; the receipt discrepancy is preserved, not called an unchanged all-file freeze. The copied native engine preserves936's stable-order ties, route/multiplier/offset order, exact counted half-open ranks, first-four-output bank filter and body order4,0,1,2,3,5,6,7,8. A key is accepted iff all nine bodies complete with legal readers. Every accepted key/text is retained. Domain30^6*82*83=4,961,574,000,000nominal tuples remains whole.

Six exhaustive384-key catalogues (T1,H2,H3,B3,L1,B2) agree with brute-force physical reference and a separately written physical C++counter; disjoint rank partitions agree. Wrong-reader, dropped-completion and off-by-one-naming faults are caught. Sixteen random full-width expansions per rule agree among native/reference/independent rebuild. B2/H3 also return the identical reduced-domain sets through an unchanged owned copy of936's engine. These controls ran twice, before/after speed changes:4608finite tuples and192sampled expansion checks total. B2/H3 use936's exact finite key catalogue domain on fresh939seeded packets, avoiding out-of-range new seeds; this is engine equivalence, not another owner-gate attempt.

Initial B3 timing forecast49.976461h needed1.13739xspeed. Exact period12H2 and period13B3 action tables plus lazy action-pointer construction preserve every keyword and physical update. The same-packet final-engine B3 forecast falls to39.506575h; all controls repeat. Source-preflight timings are retained as engineering work, not independent-source evidence. Final16shards per rule on the replacement source cover one plant and one null of each type,6/5/5ranges of131072words. Across three timing sets,192shards/25,165,824words are charged; only the final disjoint set supplies the current rate denominator. SHARDS.json includes rejection-depth counts; full decoding of warmup-surviving keywords is the dominant search cost. SPEED_REPAIR.json preserves original/final source hashes and timing comparisons.

Final forecasts use exactly936's formula `(4max plant+4max null)/(slowest rate/1.5)/7200+0.5h`. Maxima include timing/pilot packets and, conservatively, discarded source-precheck workloads as a planning guard only. FORECAST.json gives all denominators, needed speedups and rates. These are ideal future two-worker extrapolations, never runtime bounds or measured Eye costs. No full-width gate has run.

## Source correction, framing and sealed pilot

LEGAL4.md froze936acceptance before new builds/runs. A source preflight then caught that proposedPG13173/10492/13140/13593 overlap918's inherited Finnish T/C/H/Pbooks. No pilot had been solved or graded. All affected setup packets/timings remain under ignored generated/source_precheck_discarded, speed_v1 and pilot_pre_speed_unsearched, with their numerical time charged. SOURCE_PREFLIGHT_ADDENDUM.md replaces sources before replacement generation and records no regrading. The earlier speed addendum replaces only unused pilot seeds; original declarations stay preserved with explicit corrections.

The valid timing/pilot source is public [PG13779, Minkä mitäkin Tyrolista](https://www.gutenberg.org/ebooks/13779). Future gates use [PG13165](https://www.gutenberg.org/ebooks/13165), [PG13174](https://www.gutenberg.org/ebooks/13174), and [PG9082](https://www.gutenberg.org/ebooks/9082). BOOKS.json/GATE_BOOKS.json pin raw/normalized bytes; SOURCE_DISJOINT.json independently checks all four IDs against918(including inheritedT/C/H/P/H31),923,926,932,936pilot and936futurebooks13976/8494/13564. No future gate cases are generated. Texts are edited book windows with copied context, not an unedited natural-document prior or readability calibration.

The copied932builder verifies18discovered target overlaps,36opening/fork facts,sixMAPW clauses,no doubles BEFORE solving. Structural nulls preserve body histograms,protected blocks/maximal charts/boundaries/openings/forks/MAPW and change>=30unprotected positions. Wrong-rule nulls use exactly T1<-H2,H2<-B3,B3<-L1,L1<-B2 atA30. No search-result redraw. All new draws use939000000..939999999; source attempts and structural trial seeds remain within this range.

The frozen timing estimate for all one-symbol cases is3175.001s, just above3000s. H2therefore uses two primary symbols, reducing the primary estimate to2104.983s. PAIRED_GROWTH_FREEZE.md, written before the first solve, adds one-symbol H2plant supersets for exact paired counts; predicted primary plus supplement2658.472s fits the SAME3000s cap. Primary nulls retain their frozen widths. Every primary and companion output is sealed in PILOT_SEAL.json before the independent collector opens any answer. This is same-executor procedural separation, not OS-enforced blindness.

'''+ '\n\n'.join(growth)+f'''

The H2superset's exact second-symbol subset must equal its primary set byte-for-byte; any new wrong text would make H2LEGALITY_LOOSE. All admitted keys re-encrypt exactly. One-symbol H2NULL counts are unmeasured; their recorded zero sets are two-symbol primary controls. No count is projected to full width. PILOT.json gives every primary key/text count, subset growth, coverage, completion denominator and time. Engineering pilots earn zero owner-gate credit.

## Independent check and future packages

A separately written physical face-location decoder/encoder imports no production expander/solver. It recounts every accepted Stage0and3key/text group, independently recomputes stable-route coverage, and re-encrypts each of1027characters. RECOUNT.json records {recount['total_accepted']}accepted-key verification records/{recount['characters_reencrypted']}characters, with zero disagreement; primary/superset repeats are separate checked records, not distinct recovered keys. Exhaustive empty null claims rely on the controlled frozen engine, not a second full-domain absence search. Missing true keys, duplicate keys, wrong text, rank disagreement or failed re-encryption are FAILED_CONTROL.

Each ready rule has GATE_A30_LEGAL_RULE.md,GATE_CONFIG_RULE.json,PACKAGE_FREEZE_RULE.json and REQUEST_DRAFT_RULE.json. They freeze four fresh plants,two structural/two wrong-rule nulls,no supplied symbols,44h total awake cap,seeds/books/hashes,all-eight sealing before reveal,and the unchanged owner98% plus proven-equivalence rule (>=3of4plants and all4empty nulls). Caps mean INCOMPLETE, never rejection. Drafts remain local and unsubmitted; no live REQUEST.json or long-job clone was written.

The shared a30_legal4_939_longjob.py uses a frozen rule argument; independent jobcollect.py audits rank coverage and every accepted key. Reduced-domain own-child SIGTERM/resume tests preserve completed chunk bytes and match uninterrupted384-key catalogues for every ready rule. Tests use ONE numerical worker and are TEST_ONLY, not future gate cases. The conditional EYE_RUN_A30_LEGAL4.md/eye.py first recomputes the independently passed gate, certifies four904/759Eye-parent nulls, and requires exhaustive zero-key sets BEFORE the parent enters the engine. Every parent key/full text is kept and enters Tier2 checks; complete zero settles only the exact rule/A30/naming/framing. Synthetic stand-ins certify the null contract and failed-gate read barriers; no actual Eye input or full-width stand-in solve occurred. The whole future Eye pipeline shares a persistent44h ledger across nulls,parent,sealing/audits and resumed sessions.

## Queue, ledger and preservation

QUEUE.md/QUEUE.json include the finishing small_key_gate,conditional b2_eye_a27,h3_key_gate,936A30H3/B2,these ready gates and their conditional Eye runs. Total serial planning allowance **{queue['total_planning_hours']:.3f}hours ({queue['total_planning_hours']/24:.2f}days)**; active remaining time is UNKNOWN and its full historical7.559682h is charged as an allowance. All individual caps total{queue['total_cap_hours']:.0f}h. {'The queue exceeds about a week.'if queue['exceeds_week']else'The planning queue is under a week; cap allowances are longer.'} Eye costs are five-case proxies from synthetic workloads, not inspected Eye key counts. Failed gates remove conditional Eye rows. Folded937 holds b2_eye_a27 under PRUNE_UNSOUND even if its gate passes: one final-rule-accepted B2candidate is lost at a4.55e-13floating-point boundary. The4.994h Eye row is only conditional planning, not authorization. Keep the current job; repair and independently validate that boundary before its Eye release, then prioritize the cheapest Finnish legality gate to expand language coverage; schedule each passing rule's null-first Eye run immediately afterward. Lane3 decides scheduling; no queue mutation/submission here.

Lane1folded {totalfolds}pending handoff file(s), retaining original wording/numbers/limits; exact names/hashes/stages are LEDGER_FOLD.json. Step937's original PRUNE_UNSOUND/GATE_STILL_RUNNING handoff is retained:23/23legal sets and729partitions agree, but its language-prune counterexample holds the A27Eye request;6/9graded cases,3exact plants/3rejected nulls are a historical checkpoint, not a gate pass. This does not change939's score-free acceptance. Step938's ten finite EYE_EMPTY outcomes are administrative handoffs, not replayed here: ten parents and40certified nulls,zero legal/v3keys,zero caps; nine new gates plus prior E1passed4/4,all45pairwise equivalences refuted by synthetic witnesses. The named finite A27scope and non-novelty/shared-difference limits remain. This supplies no new independent Eye evidence or broad-family exclusion from939. README,IDEAS five-sentence daily summary and existing research-map nodes are updated; AGENTS.md receives no new section.

All task/temp/cache/bulk writes are repository-local. Prior936/932/926/923scripts/results remain byte-identical. No private fixture,raw/cached Eye ciphertext,game/save/login,installation,external research post/contact,other-process intervention,system/power setting or event-log access occurred. No lane3clone was touched;937/938scripts/results were not inspected or manually edited. Normal Git synchronization may bring their committed files. No weights,cipher SIGNAL,Tier2promotion,owner-gate pass or actual-input authorization is claimed. Reproduction commands/dependencies and compact generated hashes are REPRODUCE.md/GENERATED_MANIFEST.json.

NEXT: Repair and independently validate the B2 A27floating-point prune boundary before releasing its Eye request.
'''
 (ROOT/'notes/A30_LEGAL_RULES4_20261102.md').write_text(report)
 # Five full sentences for non-specialists, with historical records preserved below.
 summary=f'''<!-- step939 a30-legal-rules4 -->
## Daily summary — November 2, 2026 (UTC), step939

We built Finnish decoders for four more card rules using complete legal keys as the only acceptance test.
All {exactplants} fresh practice texts were recovered exactly, and the eight main controls produced {nullkeys} legal keys.
The source check caught reused books before grading, so we replaced them and preserved the discarded setup work.
The earned full recovery tests have frozen drafts, and the complete conditional job queue is estimated at {queue['total_planning_hours']:.1f} hours.
No Eye message was read in this run, and other-lane reports were folded with their original limits.

## Step939 — Finnish legality gates for four short rules

|Date / Tier / ID|Hypothesis and test|Result|Scope|
|---|---|---|---|
|2026-11-02 / Tier1 /939-engine|Generalize936 exact legality search to T1/H2/B3/L1;384-key catalogues, physical counter, partitions, three faults, B2/H3 baseline.|PASS:4608finite tuples across two control passes,192sampled expansions; all four stored923A30roundtrips exact.|No language/EQ pruning or keyword shrink; [report](A30_LEGAL_RULES4_20261102.md).|
'''
 for rule in RULES:
  rr=[r for r in pilot['rows']if r['rule']==rule];ps=[r for r in rr if r['kind']=='PLANT'];ns=[r for r in rr if r['kind']!='PLANT'];summary+=f"|2026-11-02 / Tier1 /939-{rule}|2fresh map-framed plants+structural/{WRONG[rule]}wrong-rule nulls;{freeze['supplied_symbols'][rule]}primary symbols supplied; all outputs sealed before grade.|{pilot['labels'][rule]}; plants{','.join(str(r['accepted_keys'])for r in ps)}keys/{','.join(str(r['distinct_texts'])for r in ps)}texts; nulls{','.join(str(r['accepted_keys'])for r in ns)}keys; eight-case forecast{fc[rule]['gate8_two_worker_hours']:.6f}h.|Both923crib shapes covered by no-crib superset; draft{'ready'if rule in ready else'absent'}, no full gate/Eye run or owner-gate credit.|\n"
 summary+=f"|2026-11-02 / Tier1 /939-checks|Independent physical recount, paired subset counts, own-child resume, synthetic904/759certificates and failed-gate read barrier.|PASS:{recount['total_accepted']}checked key records/{recount['characters_reencrypted']}characters; all ready-rule resume sets match.|No second full-domain absence search; queue{queue['total_planning_hours']:.3f}h is extrapolation including conditional Eye proxies.|\n|939-U1 / unstarted|Repair/independently validate the B2 A27floating-point prune boundary before its Eye request.|UNSTARTED; new direction required.|Single next agent-only task; do not start here.|\n\n<!-- /step939 a30-legal-rules4 -->\n\n"
 ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();old=re.sub(r'<!-- step939 a30-legal-rules4 -->.*?<!-- /step939 a30-legal-rules4 -->\s*','',old,flags=re.S);ledger.write_text(summary+old)
 (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** Step939 gives {len(ready)} more Finnish A30 rules legality-only engineering packages: {', '.join(ready)}.

All eight fresh public-book plants recover exactly; eight main controls yield zero legal keys. T1/B3/L1 supply one keyword symbol; H2 supplies two, with separate one-symbol plant supersets. Both923opening shapes share one encoder and are covered by the full no-crib domain. Every accepted key independently re-encrypts all1027characters. No full gate or Eye run occurred; drafts are unsubmitted.

Full eight-case forecasts: '''+', '.join(f"{r} {fc[r]['gate8_two_worker_hours']:.2f}h"for r in RULES)+f'''. With the existing jobs and conditional Eye runs, the serial planning allowance is{queue['total_planning_hours']:.1f}h; active remaining time is unknown. These are extrapolations, not bounds. [Report](notes/A30_LEGAL_RULES4_20261102.md), [queue](results/a30_legal_rules4_20261102/QUEUE.md), [ledger](notes/IDEAS.md), [research map](research-map.html).

Folded937 holds the B2 A27Eye request under PRUNE_UNSOUND even if its gate passes. Folded938 separately reports ten finite A27Eye searches and40nulls all empty after their gates; this administrative handoff was not replayed here and excludes only those exact finite models.

NEXT: Repair and independently validate B2 A27floating-point pruning before its Eye request.
''')
 data=read(ROOT/'data/research-map.json');node=next(n for n in data['nodes']if n['id']=='short-rule-map-screen');node['title']='Short-rule repeats survive; six A30 legality gates are prepared';node['observed']=node['observed'].split(' Step939:')[0];node['observed']+=f" Step939: T1/H2/B3/L1 labels{canon(pilot['labels'])};8/8exact primary plants,8zero-key nulls; one symbol except H2two plus exact paired plant supersets. Forecasts"+', '.join(f"{r}{fc[r]['gate8_two_worker_hours']:.3f}h"for r in RULES)+'.';node['limits']=node['limits'].split(' Step939is')[0];node['limits']+=' Step939is engineering only: no future gate cases, submission or Eye access; source-preflight overlap corrected before any solve, all setup retained/charged. H2one-symbol null counts are unmeasured.';node['next']=f'Lane3 verifies/runs frozen {best} A30gate after active/earned short release; full queue including conditional Eye proxies exceeds a week. All owner gates remain separate.'
 for path,label in [('notes/A30_LEGAL_RULES4_20261102.md','Step939 full-key legality build and limits'),('results/a30_legal_rules4_20261102/PILOT.json','Sealed synthetic pilot and paired counts'),('results/a30_legal_rules4_20261102/FORECAST.json','Final conservative extrapolations'),('results/a30_legal_rules4_20261102/QUEUE.md','Full serial planning queue')]:node['evidence']=[e for e in node['evidence']if e['path']!=path];node['evidence'].append(dict(path=path,label=label))
 method=next(n for n in data['nodes']if n['id']=='small-key-recovery-gate-controls');method['observed']=method['observed'].split(' Folded938:')[0];method['observed']+=' Folded938:10finite A27parent/40certified-null searches all0legal/0v3,0caps after four-plant gates;9new gates plus934E1pass. Step939adds four separate A30legality gate drafts, not gate passes.';method['limits']=method['limits'].split(' Folded938is')[0];method['limits']+=' Folded938is an administrative handoff, not independently replayed by939; finite encoder/naming/framing scopes only. All45pair equivalences refuted synthetically, no cipher SIGNAL or blanket family exclusion.';method['evidence']=[e for e in method['evidence']if e['path']not in ['notes/M60_EYE_RUN_20261102.md','notes/B2_ENGINE_REDTEAM_20261102.md']];method['evidence'].append(dict(path='notes/M60_EYE_RUN_20261102.md',label='Folded938 finite Eye-empty handoff; no replay by939'))
 method['observed']+=' Folded937:23/23B2legal sets and729partitions agree, but PRUNE_UNSOUND drops one final-rule-accepted candidate at4.55e-13; historical gate6/9(3exact plants/3rejected nulls).';method['limits']+=' B2 A27Eye request remains HELD even if the gate passes until a separately directed repair/revalidation; no active-job change or independent937replay by939.';method['next']='Repair and independently validate the B2 A27floating-point pruning boundary before its held Eye request; keep all separate A30gates mandatory.';method['evidence'].append(dict(path='notes/B2_ENGINE_REDTEAM_20261102.md',label='Folded937 PRUNE_UNSOUND hold and exact legal-set scope'))
 write(ROOT/'data/research-map.json',data);clock('delivery_checkpoint',machine_minutes=used()/60)

def manifest():
 rows=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():rows.append([str(p.relative_to(G)),p.stat().st_size,sha(p)])
 (R/'GENERATED_MANIFEST.json').write_text(canon(dict(root=str(G.relative_to(ROOT)),columns=['path','bytes','sha256'],files=rows,total_bytes=sum(x[1]for x in rows),regenerate='REPRODUCE.md',dependencies='Python3.12 stdlib; Apple clang++ C++17; no extra packages'))+'\n')
if __name__=='__main__':{'deliver':deliver,'manifest':manifest}[sys.argv[1]]()
