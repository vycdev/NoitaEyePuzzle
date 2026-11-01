print('793_DELIVERY_ENTRY',flush=True); import faulthandler; faulthandler.enable()
from base793 import *

def run():
 clock('delivery_before',delivery=True)
 decision=read(D/'DECISION.json');assert decision['label']=='CONTROL_ORDER_MISSED'
 assert read(D/'VALIDATION.json')['status']=='PASS' and read(D/'LATE_INTEGRATED_REHEARSAL.json')['full_chain_pass']
 assert read(D/'ANCESTRY_CORES.json')['status']=='COMPLETE'
 validation=read(D/'VALIDATION.json')
 save('VALIDATION_NUMERICAL_CHECKPOINT.json',validation)
 validation.update(late_controls=True,overall_label=decision['label'],qualification='Numerical reconstruction/rebuild passed; complete rendered-table/parser/finalizer rehearsal was late and supplies no ordering credit.')
 save('VALIDATION.json',validation)
 # Preserve full diagnostic identities in ignored storage. Only projection of
 # verified-window hash lists changes; all scientific counts remain identical.
 if (D/'REFRAIN_PROGRESS.json').exists():(D/'REFRAIN_PROGRESS.json').rename(G/'REFRAIN_PROGRESS_FULL.json')
 b=read(D/'REFRAIN_CENSUS.json');save('REFRAIN_CENSUS_FULL.json',b,G)
 removed=[]
 for book in b['books']:
  hashes=book.pop('verified_window_hashes');name=f'book_{book["book"]}_verified_hashes.json';save(name,hashes,G)
  book['verified_hashes_path']='generated/'+name;book['verified_hashes_sha256']=sha(G/name);removed.append(dict(book=book['book'],count=len(hashes)))
 save('REFRAIN_CENSUS.json',b)
 save('ARTIFACT_COMPACTION.json',dict(numerical_values_changed=False,verified_hash_lists=removed,full_object_path='generated/REFRAIN_CENSUS_FULL.json',full_object_sha256=sha(G/'REFRAIN_CENSUS_FULL.json'),job_lists_relocated_without_byte_changes=['generated/CENSUS_REJECTION_JOBS.json','generated/REJECTION_JOBS.json'],scope='Paths and diagnostic-list placement only. All counts, original code/data receipts and failed helper outputs preserved.'))
 c=read(D/'CENSUS.json');a=read(D/'ANCESTRY.json');core=read(D/'ANCESTRY_CORES.json');v=read(D/'VALIDATION.json');pilot=read(D/'PILOT.json');late=read(D/'LATE_INTEGRATED_REHEARSAL.json');donor=read(D/'DONOR_BOUNDS.json')
 full={}
 for key,g in c['groups'].items():
  full[key]={}
  for s in ['s0','s3']:
   z=g[s];used=sum(int(k)*n for k,n in z['scalar']['R'].items());hist={'1':1027*g['n']-used,**z['histogram']}
   assert sum(int(k)*n for k,n in hist.items())==1027*g['n']
   assert sum(n for k,n in hist.items() if int(k)>1)==sum(int(k)*n for k,n in z['scalar']['J'].items())
   full[key][s]=hist
 save('FULL_CLASS_HISTOGRAMS.json',dict(scope='All component sizes, including singleton positions; aggregate per original source stratum. Machine-arm copies absent.',groups=full))
 period_lines=['book\tlanguage\tshortest_period\tstrings_ge2\toccurrences\tstrings_ge3\twith_overlap\twith_separated_occurrences']
 for book in b['books']:
  for p in range(1,25):
   x=book['periods'][str(p)];period_lines.append('\t'.join(map(str,[book['book'],book['language'],p,x['strings'],x['occurrences'],x['strings_at_least_three'],x['with_overlap'],x['with_separated_occurrences']])))
 (D/'PERIOD_COUNTS.tsv').write_text('\n'.join(period_lines)+'\n')
 strata=['law\tstratum\tn\tA0\tA3\tlargest_le5_s0\tlargest_le5_s3']
 for key,g in sorted(c['groups'].items()):strata.append('\t'.join(map(str,[*key.split('/'),g['n'],g['s0']['A'],g['s3']['A'],g['s0']['terms']['largest5'],g['s3']['terms']['largest5']])))
 (D/'SOURCE_STRATA.tsv').write_text('\n'.join(strata)+'\n')
 table=['|scope / law|rejected sources|forbidden maximal runs|runs with donor24 core|runs with filler24 core|mixed-only first sufficient core|','|---|---:|---:|---:|---:|---:|']
 for key,g in sorted(core['groups'].items()):
  if not key.endswith('/all'):continue
  table.append('|'+ '|'.join(map(str,[key[:-4],g['sources'],g['runs'],g['native24_core_multilabel'].get('donor',0),g['native24_core_multilabel'].get('filler',0),g['first_sufficient_core'].get('mixed-only',0)]))+'|')
 (D/'ANCESTRY_TABLE.md').write_text('\n'.join(table)+'\n')
 watch=[dict(tag=p.name,**read(p)) for p in sorted(G.glob('*.watch.json'))]
 assert all(w['collected'] and not w['cpu_error'] and not w['capped'] and not w['startup_stall'] for w in watch)
 save('WATCH_SUMMARY.json',dict(receipts=watch,collected=len(watch),startup_stalls=0,caps=0,failed_collected_launches=[w['tag'] for w in watch if w['status']!=0],scope='Completed own-child receipts before delivery entry; delivery itself is confirmed by its tool exit and generated/delivery_0.watch.json after this script returns. No inherited process inspection.'))
 ideas=[
  dict(id='793-Q1_MAIN_LEGAL_DISCARDS',minutes=10,plausibility=.9,nearest='781 whole-main joint filter;793 MAIN_SOURCE_COUNTS / ANCESTRY',task='Recount A on locally legal selected-law proposals discarded only because a companion source failed.',prerequisites='New direction to replay the recorded globally rejected main seeds for the locally legal laws; preserve original proposal pairing and all missing-source labels.'),
  dict(id='793-Q2_LITERAL_DONOR_COLLISIONS',minutes=20,plausibility=.85,nearest='781 NATURAL_CLASS_ANATOMY;793 DONOR_BOUNDS and native24 cores',task='Attribute every above-five accepted-source class to forced donor edges versus accidental cross-donor or cross-column literal matches.',prerequisites='Metadata-only donor-coordinate reconstruction for saved accepted selected-law seeds, full literal-class witnesses and no new source selection.'),
  dict(id='793-Q3_CLIPPING_DECOMPOSITION',minutes=15,plausibility=.6,nearest='793 clipped-column theorem and finite spans;781 clipped word plans',task='Decompose the saved source R/J/M loss into clipped donor columns, zero offsets and additional literal matches.',prerequisites='Verified surviving donor spans on the existing accepted sources; report all terms separately without changing the writing law.'),
  dict(id='793-Q4_PERIOD_OFFSET_JOINS',minutes=25,plausibility=.8,nearest='793 pinned-book period/chain census;781 one-string sufficiency anatomy',task='Join saved donor periods and literal offset cycles to explain which repeated book passages merge otherwise disjoint donor columns.',prerequisites='Exact public-book donor coordinates and direct equality witnesses; no quote selection, fitted threshold or new text law.'),
  dict(id='793-Q5_FINITE_RESIDUAL_COMPONENTS',minutes=30,plausibility=.65,nearest='793 two-state matched-structure null;771 finite residual-null exhaustion scope',task='Enumerate tiny residual-swap components while holding opening, donor blocks and per-body histograms fixed.',prerequisites='Freeze a tiny finite state space and symmetric moves; enumerate every state/rejection and make no full-size uniformity or mixing claim.')]
 for idea in ideas:idea['cheapness_times_plausibility']=60*idea['plausibility']/idea['minutes'];idea['status']='UNBUILT_UNTESTED';idea['empirical_credit']=0
 assert ideas==sorted(ideas,key=lambda x:-x['cheapness_times_plausibility']);save('FOLLOW_UP_IDEAS.json',dict(ranking='Subjective plausibility *60/minutes, no empirical probability.',ideas=ideas))
 facts=dict(label=decision['label'],census_sources=c['sources'],comparisons=c['field_comparisons'],reconciled=c['reconciled'],rejected_sources=a['rejected_sources'],forbidden_runs=a['forbidden_runs'],conditioning={k:v for k,v in a['conditioning'].items() if k.endswith('/all')},main_conditioning=a['main_conditioning'],core_summary={k:v for k,v in core['groups'].items() if k.endswith('/all')},books=[{k:x[k] for k in ['book','language','at_least_three','top_count','repeated_at_least_two','strings_with_overlap','strings_with_separated_occurrences','longest_overlap_chain']} for x in b['books']],period_totals={str(p):sum(x['periods'][str(p)]['strings'] for x in b['books']) for p in range(1,25)},total_repeated_strings=sum(x['repeated_at_least_two'] for x in b['books']),overlap_strings=sum(x['strings_with_overlap'] for x in b['books']),donor_span_checks=donor['finite_span_checks'],donor_literal_checks=donor['full_literal_checks'],validation=v)
 save('REPORT_FACTS.json',facts)
 circ=a['conditioning']['CIRCULATION_URN/all'];record=a['conditioning']['RECORD_LEMMA_FIELDS/all']
 note=f'''# Map-free source audit — step 793, lane 3

**No recovered readable text appeared or was sought. Overall label: CONTROL_ORDER_MISSED.**
An independently implemented source observer reproduces all {c['sources']:,} accepted sources and all {c['field_comparisons']:,} compared fields/windows. RECORD_LEMMA_FIELDS A0/A3 is **160/316**, CIRCULATION_URN **140/158**, and prose **0/0**, each out of 2,048. These are descriptive source facts. The initial pilot did not parse its rendered table back through the validator; the complete rehearsal was late. It passes now, without ordering credit. The historical 781 **FAILED_CONTROL** label stays unchanged.

Start **2026-11-01T03:32:14Z**; hard three-hour awake limit ends06:32:14Z, with25 minutes reserved for delivery. UTC elapsed is charged as awake on the supplied never-sleeping Mac. CHECKPOINTS.jsonl records before/after every stage and book. One serial computational worker used the unchanged754 bootstrap, absolute owner Python with -I -S -B, non-login pipes, one-thread library caps, task-local cache/temp and a task-local790 watcher. The watcher proved interruption forwarding and wait4 collection before numerical work. It uses nanosecond CPU resource values, not raw Mach ticks; startup under1CPU second after90wall would be STARTUP_STALL. Recorded stalls: **0**. All completed owned workers were collected; no inherited helpers were inspected or signalled.

## Scope and independent observer

The allowlist and source/book/language joins were declared before replay in [INPUT_ALLOWLIST.json](../results/map_free_source_audit_20261101/INPUT_ALLOWLIST.json). The accepted unit is (slot,law,ordinal,accepted trial,source hash); rejected units additionally carry drop index and rejected trial. Exact names come from781's manifest and the pinned source protocol. Only the two selected laws' already-recorded rejected seeds were regenerated. No retry sought a favourable source. The main source-only streams were hash-checked once per original source, without pooling their machine copies.

The new observer indexes literal24-substrings, extends maximal equal runs, and finds positional classes by adjacency flood fill. It imports no historical observer. For s0/s3, an original run needs24/27 characters and loses its first0/3 characters. Only nonzero relative offsets enter the shifted source graph; same-clock openings and all zero-offset returns are excluded from that graph. The separate no24 rule checks same-clock starts strictly after the first differing clock. J is the number of nontrivial positional classes, R their total positions, and M the number of strict-positive-overlap merged pair/offset intervals; M is not R-J. Histograms retain every class size, with singleton totals supplied separately in FULL_CLASS_HISTOGRAMS.json.

The frozen A event is M>=12, largest<=5, 327<=R+shiftR<=399 and100<=J+shiftJ<=122. Shifts are(20,5) at s0 and(22,7) at s3, inherited empirical proxies. They are neither theorems nor ciphertext predictions. No late-return statistic or cipher run was made.

Independence qualification: common781.py was read while locating the written definitions, before the new observer was coded. The new algorithm is separately written and frozen before numerical comparison; this is not a blind clean-room implementation. Every saved full source hash, source identity, length, opening tree and accepted no24 condition was checked. No raw Eye file, hash, reconstruction, key/answer artifact, solver, gate, fresh cipher cohort, source download or lane1 step788 note/results was accessed.

## Accepted census and filter cost

The full quota is13 laws including prose x2,048, half English/Finnish. Trial residue produces nonuniform book weights; SOURCE_STRATA.tsv and CENSUS.json retain each book and language. They are conditional on these saved sources and books. Zero prose A is a finite count, not a zero population probability.

{(D/'CENSUS.md').read_text()}

All termwise counts, joint-term patterns, scalar distributions and full size histograms were independently rebuilt, not just the three headline totals. No numerical discrepancy with781 was found. The historical2% failure cutoff is preserved as its old rule; it is not reinstated as a general validity limit on a writing law. Retained sources satisfy no24 even when their factory rejects many proposals.

Small classes are common even before asking for the full A conjunction: largest<=5 occurs in circulation2,037/2,048 at s0 and2,047/2,048 at s3; record fields2,020/2,048 and2,045/2,048; prose21/2,048 and395/2,048. The source laws therefore do make small literal groups in this saved census, while the required repeat-window and shifted R/J terms remain additional restrictions.

For circulation, acceptance is2,048/2,456={2048/2456:.6f}, requiring1.199219 proposals per retained source. For record fields, it is2,048/2,783={2048/2783:.6f}, requiring1.358887 proposals. The respective -log2(acceptance) values **0.262094845** and **0.442425193** are empirical distribution-conditioning costs per retained source only. They are not removed Eye key bits, seed entropy or a likelihood for hidden text.

These denominators count the recorded outer no24 proposals. The inherited TB3 opening-tree retries occur inside each proposal and are separate from these costs; their aggregate is not claimed here. Every recorded selected-law no24 rejection is preserved, and ancestry COMPLETE refers to that explicit scope.

|law / settling|A among proposals|A among accepted|A among rejected|accepted/proposal A-rate ratio|
|---|---:|---:|---:|---:|
|circulation / s0|176/2456|140/2048|36/408|{circ['values']['s0']['enrichment']:.9f}|
|circulation / s3|195/2456|158/2048|37/408|{circ['values']['s3']['enrichment']:.9f}|
|record fields / s0|204/2783|160/2048|44/735|{record['values']['s0']['enrichment']:.9f}|
|record fields / s3|396/2783|316/2048|80/735|{record['values']['s3']['enrichment']:.9f}|

For each law/settling/stratum, the exact empirical identity is count(A and F)/P = (N/P)*(count(A and F)/N), where F is acceptance, P proposals and N retained. Rejected A was counted, not imputed zero. Circulation's filter slightly lowers A frequency; record fields' filter increases it modestly. These are deterministic finite-census descriptions, without fresh significance or an independence claim.

The main study used a different, joint filter:9,652 whole-trial proposals yielded3,072 retained triples and6,580 rejected trials. Selected-law bad proposals were1,667 circulation and2,626 record fields. Their marginal no24 pass fractions are7,985/9,652 and7,026/9,652, with conditioning costs0.273535508 and0.458124339. Joint retention of baseline plus both laws costs1.651649699. Each retained main source file reports attempts=1 because outer trial rejection was recorded separately; interpreting that field as zero source cost would be wrong. The shapes of locally legal but globally discarded proposals are UNAVAILABLE here: the task authorized regeneration only of the already-recorded bad-law proposals. No new proxy cohort fills that gap.

## Rejected-run ancestry

All **5,436** selected-law rejected sources replay:408+735 census and1,667+2,626 main. They contain **{a['forbidden_runs']:,}** maximal forbidden runs. All1,143 census rejects match their historical full-source hash and exact bad-run list. Main rejected seeds and bad-law IDs were saved, but their original rejected-source hashes were not; source-only historical function extraction and separate Python reconstruction of every selected-law suffix/plan/donor coordinate supply the available check. All9,216 retained main source hashes and no24 conditions also pass. No rejected proposal was dropped or replaced.

Ancestry is positional: protected opening (including first fork), same declared donor coordinate, distinct donors sharing the same normalized book coordinate, private/fallback filler, or mixed cross-role/different-coordinate equality. Multilabel counts can overlap. First-cause in ANCESTRY.json means the leftmost position, not a causal intervention; a whole run is mixed if its positional labels differ. Unexplained positions: **0**. These conventions make all observed full runs literally mixed, usually because a copied word passage is extended by a shared boundary space. The separate native24-core table identifies sufficient uninterrupted ancestry subruns, so those runs are not misreported as filler-driven.

{(D/'ANCESTRY_TABLE.md').read_text()}

Opening-only and donor-overlap-only24 cores do not account for these selected-law rejections. The full multilabel, first-position, native-core, book and language receipts remain available; mixed-only cases are retained explicitly. The core decomposition is descriptive and uses the existing native24 rule, not a new fitted cutoff or a claim about the cipher.

## Donor bound and its limits

For disjoint donors of degree d in2..5, distinct start clocks and length ell>=24+s, each untrimmed donor contributes R=d*(ell-s), J=ell-s, M=choose(d,2), and ell-s classes of size d. Summing donors yields2J<=R<=5J and largest<=5 on the forced copy graph. At s3, original length27 is eligible, length26 is not.

With clipping, retain occurrences with ell_i>=24+s. At donor column u>=s, active occurrences are those with ell_i>u. They form one connected class iff at least two distinct start clocks survive; equal-start groups form the parts of a complete multipartite graph. This gives the exact clipped R/J/histogram, and M counts eligible unequal-start pairs. [DONOR_PROOF.md](../results/map_free_source_audit_20261101/DONOR_PROOF.md) gives the assumptions and proof. **{donor['finite_span_checks']:,}** supplied-span checks and **{donor['full_literal_checks']}** full literal controls pass.

This is not a bound on all literal matches. Overwritten/overlapping donors, accidentally equal public passages, periodic shifted runs and transitive cross-offset joins can connect donor columns or donors and exceed degree5. Isolated repeated letters alone make no edge. Coincident starts remove shifted pairs and can independently cause forbidden same-clock24. Clipping and unseparated adjacent copies change eligibility and M. No donor packing search, chosen quote or new writing law was attempted.

## Pinned-book refrain census

Every normalized24-string start0..N-24 inclusive was enumerated in all nine already-pinned books, with exact bytes compared after hashing. Repeated means at least2;781's capacity statistic means at least3. Every repeated string retains positions, multiplicity and shortest period1..24, including periods not dividing24. Overlap chains use gaps<24; separated occurrences mean at least two such components. The two labels may coexist.

{(D/'REFRAIN_TABLE.md').read_text()}

Kalevala EN **5,375/top69** and FI **7,407/top187** reproduce exactly. Omitting the last possible FI start gives7,406 because that final string occurs exactly three times; the complete-start-range convention remains7,407. PERIOD_COUNTS.tsv supplies all216 book/period rows, not a selected-period scan. There are **{facts['total_repeated_strings']:,}** repeated strings overall and **{facts['overlap_strings']}** with any overlapping occurrences. All EN Kalevala repeated strings are separated; FI Kalevala has only one with overlap. Large book multiplicities therefore need not be short-period overlapping chains. This does not by itself give probabilities under word-start donor sampling.

An independent find-every-occurrence routine checks every reported extreme and a fixed balanced selection by period/multiplicity; **{b['direct_checks']:,}** strings pass. The second period routine checks every saved repeated-string period. No book, phrase or source was selected for another experiment.

## Controls, validation and qualification

The initial on-time pilot passes30 observer/oracle cases, covering disjoint degrees2..5,23/24 and26/27 boundaries, repeated words, equal offsets, overlap/transitivity, fork and clipping. It also checks JSON serialization, arithmetic invariants and five corrupt numerical consumers. Its matched null retains the actual planned donor block, donor equality, body lengths, opening tree and per-body residual histograms. The finite operation is the fixed product T of eight eligible within-body transpositions; K(x,x)=K(x,T(x))=1/2. T is an involution. Exhausting its two states has0 rejections and1/2 no-move probability; no uniform-packet or mixing assertion is made. The initial large-size statement was a compressed deterministic multiplicity calculation, not a full rendered-table stream.

The missing rendered-table parser was recognized during validation, after the source/book census. The subsequent real source/ancestry/observer/JSON/renderer/parser/validator rehearsal processes26,624 effect rows and26,624 matched-null rows, separates them exactly and rejects all six rendered numeric-column corruptions. No numerical discrimination or significance rule was added, so there is no claimed power estimate. This full rehearsal and the finalizer are **late**; CONTROL_ORDER_MISSED takes precedence. Its success supplies no retroactive gate for either this run or781.

The independent exhaustive-start-pair oracle checks **{v['direct_source_checks']}** saved accepted sources (**{v['direct_observer_checks']}** s0/s3 evaluations), including all selected-law A3 hits and fixed balanced ordinals. Separate Python reconstructs all5,436 rejected suffixes, plans and donor traces. Full source tables/three renderers rebuild canonically in empty storage; every quoted total, conditioning identity, period row and donor witness is checked. All historical pins are hashed again and unchanged. The native24-core pass cross-checks every positional cause against the first ancestry implementation.

Numerical value-changing repairs:0. Two source-extraction startup failures (missing SEED, then tree) each produced0 rows; both were collected before the two permitted relaunches, and their code/log/empty outputs are preserved. A donor-helper reserved-keyword syntax failure also produced0 rows and was collected before one corrected launch. A single reporting correction applies the late-control label; no scientific count changes. These are not90-second STARTUP_STALL events. REPAIRS.json distinguishes them.

Artifacts are task-owned. Bulk, failed launches and full diagnostic identities are under ignored generated/ with SHA256 and size manifest. No shared IDEAS/README/AGENTS/map was edited. No power/settings/game/save/login/download/install/contact/external research post or unrelated-process action occurred. Formal fields: ancestry COMPLETE; donor bound DISJOINT_FORCED_COPY_GRAPH_ONLY; refrain census COMPLETE; source numerical fault absent. No family/card score, actual key bits, recovery permission or gate credit changes; discovery rests through793.

## Unstarted follow-ups, ranked

'''
 for rank,idea in enumerate(ideas,1):note+=f"{rank}. **{idea['id']}** — {idea['task']} Estimated{idea['minutes']}min, subjective plausibility{idea['plausibility']}, cheapness-times-plausibility{idea['cheapness_times_plausibility']:.2f}. Nearest tested predecessor: {idea['nearest']}. Prerequisite: {idea['prerequisites']}\n\n"
 note+='Exact commands and preservation requirements: [REPRODUCE.md](../results/map_free_source_audit_20261101/REPRODUCE.md). No follow-up was started.\n'
 (ROOT/'notes/MAP_FREE_SOURCE_AUDIT_20261101.md').write_text(note)
 pending='''# Step793 — lane3 Tier1 handoff

The independent observer reproduces all26,624 accepted source packets, confirming record-field A0/A3=160/316, circulation=140/158 and prose=0/0 per2,048, while every selected-law recorded rejection replays. The result is descriptive CONTROL_ORDER_MISSED because the complete rendered-table/parser/finalizer rehearsal was late; no readable unknown text, cipher/card/family/key-bit or recovery credit is earned.

|ID|Tier1 question|Result / scope|
|---|---|---|
|793-shape|Did the map-free writing laws make small repeat groups?|All319,488 fields/windows agree, every term and histogram retained by original source/book/language; conditional source A confirmed, no781 historical regrade.|
|793-filter|What did no24 rejection cost?|Census circle408/2456, record735/2783 rejected; costs0.262094845/0.442425193 distribution-conditioning bits/source only. Main selected rejects1667/2626 among9652 joint proposals,3072 retained triples; all5436 rejected sources replay.|
|793-ancestry|Are forbidden runs donor, filler or overlap effects?|6220 maximal runs, unexplained0; full runs usually span copied donor material plus word-boundary filler; exact native24 cores and all multilabel/leftmost causes retained.|
|793-bound|Does degree<=5 imply literal largest<=5?|Exact only for disjoint forced donor columns under stated no-accidental-match assumptions;23400 finite spans/120 literal controls. Clipping/equal starts/periodic and transitive joins explicit.|
|793-books|Are refrain multiplicities overlapping periodic chains?|All9 pinned books, complete start range; EN Kalevala5375/top69 and FI7407/top187, period1..24/positions retained. Thirty repeated strings have overlap across all books; no selected quote or new source.|
|793-control|Independent source chain and full-size stream?|On-time primitive/JSON pilot passes; rendered-table parser and finalizer complete only later. Late53248-row matched-structure rehearsal passes with6 faulty rendered consumers rejected; CONTROL_ORDER_MISSED, no retroactive credit.|

Report: notes/MAP_FREE_SOURCE_AUDIT_20261101.md. Receipts: results/map_free_source_audit_20261101/. Ancestry COMPLETE, disjoint forced-copy donor bound, refrain census COMPLETE; zero numerical value changes, zero STARTUP_STALLs, all own children collected. Discovery rests through793; no raw Eye read/hash/reconstruction, solver, new cipher cohort, download or external action.

NEXT: Audit A on locally legal main proposals discarded by the companion source filters, using only the saved rejected trial IDs.
'''
 pending=pending.replace('6220 maximal runs',str(a['forbidden_runs'])+' maximal runs')
 assert a['forbidden_runs']==sum(g['runs'] for key,g in a['groups'].items() if key.endswith('/all')) and c['field_comparisons']==319488 and facts['overlap_strings']==30
 (ROOT/'notes/pending/step793_IDEAS_ROWS.md').write_text(pending)
 preserve=[]
 for pin in read(D/'INPUT_ALLOWLIST.json')['files']+read(D/'SOURCE_REPLAY_FREEZE.json')['extra_input_pins']:
  if pin.get('available',True):assert sha(pin['path'])==pin['sha256'];preserve.append(pin['path'])
 # Hash immutable scientific bulk. Runtime logs/own-child collection receipts
 # remain live until the current watch exits and are explicitly outside this seal.
 manifest=[]
 for p in sorted(G.rglob('*')):
  if not p.is_file() or any(k in p.relative_to(G).parts for k in ['tmp','cache']) or p.suffix=='.log' or p.name.endswith('.watch.json') or p.name=='watch793':continue
  manifest.append(dict(path=str(p.relative_to(D)),bytes=p.stat().st_size,sha256=sha(p)))
 save('GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(x['bytes'] for x in manifest),scope='Task-owned immutable scientific bulk and failed source-core/empty outputs. Cache/temp, native watch binary and live runtime logs/watch receipts excluded. Historical inputs are read in place and not copied.'))
 save('DELIVERY_VALIDATION.json',dict(status='PASS',label=decision['label'],historical_pins_unchanged=len(preserve),quoted_facts_sha256=sha(D/'REPORT_FACTS.json'),report_sha256=sha(ROOT/'notes/MAP_FREE_SOURCE_AUDIT_20261101.md'),pending_sha256=sha(ROOT/'notes/pending/step793_IDEAS_ROWS.md'),compaction_counts_unchanged=True,source_only=True,clock=clock('delivery_after',delivery=True)))
 print(canon(dict(label=decision['label'],facts={k:facts[k] for k in ['rejected_sources','forbidden_runs','total_repeated_strings','overlap_strings','period_totals']},core=facts['core_summary'])),flush=True)

if __name__=='__main__':run()
