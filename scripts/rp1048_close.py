from rp1048_common import *
import statistics
clock('closeout_report_start')
power=read(R/'PILOT_RANKS1048.json');fit=read(R/'FIT1048.json');overlap=read(R/'OVERLAP1048.json');ladder=read(R/'LADDER1048.json');recount=read(R/'RECOUNT1048.json');root=read(R/'ROOTPRIOR1048.json');null=read(R/'NULL_SEAL1048.json');models=read(R/'LETTER_MODELS1048.json');reserv=read(R/'RESERVATIONS1048.json')
reserv['used_ids']=[b['book']for b in reserv['selected']];write(R/'RESERVATIONS1048.json',reserv)
cl=[r for r in power['verdicts']if r['model']=='CL'];a27=next(r for r in cl if r['A']==27);a30=next(r for r in cl if r['A']==30);cut=a27['chosen_k'];ov=next(r for r in overlap['summary']if r['fraction']==cut)
nexttask=('Power-test a joint consecutive-return-gap root prior on fresh synthetic CL messages, with the source and ranking frozen before a new pilot.'if not power['stage4_admitted']else'Combine the powered root prior with an independently gated naming sampler on fresh short-crib plants before any Eye decode.')
now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()/60
account=dict(start_utc=START.isoformat(),report_utc=now.isoformat(),awake_minutes=elapsed,elapsed_machine_charge=elapsed,extra_overlap_charge_minutes=1,final_git_allowance_minutes=3,total_machine_upper_minutes=elapsed+4,machine_limit_minutes=200,awake_limit_minutes=210,reserved_closeout_minutes=20,workers_max=2,numerical_library_threads=1,active_helpers=0,charge='Every elapsed second charged once;oneextra machine minute covers brieftwo-worker benchmark/control overlap;threefurtherminutesreservedforfinalGit.')
write(R/'ACCOUNTING1048.json',account)
def line(v):return f"{v['model']} | A{v['A']} | {v['in_top5']}/{v['plants']} | {v['in_top20']}/{v['plants']} | {v['median_bits_saved']:.3f} / {v['mean_bits_saved']:.3f} | {v['status']}"
ptable='\n'.join('| '+line(v)+' |'for v in power['verdicts'])
planttable='\n'.join(f"| {r['name']} | {r['rank']:,}/{r['domain']:,} | {100*r['percentile']:.3f}% | {r['bits_saved']:.3f} |"for r in power['rows'])
otable='\n'.join(f"| {100*r['fraction']:.0f}% | {r['entries_kept']}/218 | {r['total_roots_before']:,} | {r['total_roots_after']:,} |"for r in overlap['summary'])
etable=[]
for er in root['rankings']:
 ns=[next(z for z in n['rankings']if z['A']==er['A']and z['model']==er['model'])['entropy_bits']for n in null['nulls']]
 etable.append(f"| {er['model']} A{er['A']} | {er['entropy_bits']:.3f} | {min(ns):.3f}–{max(ns):.3f} |")
ftable='\n'.join(f"| {r['model']} A{r['A']} | {sum(x['central98']for x in r['eye'])}/20 | {sum(x['central98']for x in r['pilots'])}/{len(r['pilots'])} | {r['unique_roots']*500:,} |"for r in fit['rows'])
replay=(f"{ladder['recovered']}/6 owner-rule recoveries, versus the historical 0/6; two structural negatives emitted nothing."if ladder['status']=='COMPLETE'else'NOT RUN: A27 did not pass the frozen root-prior power rule. Historical baseline remains 0/6.')
report=f'''# Crib-free card-return root prior — step 1048

No readable Eye text appeared. **{power['power_label']}**; A27 CL median/mean rank savings are **{a27['median_bits_saved']:.3f}/{a27['mean_bits_saved']:.3f} bits**, A30 CL **{a30['median_bits_saved']:.3f}/{a30['mean_bits_saved']:.3f} bits**. FIT label **{fit['label']}**. At the selected diagnostic top {100*cut:.0f}%, **{ov['entries_kept']}/218** short48 entries retain roots: **{ov['total_roots_before']:,} → {ov['total_roots_after']:,}** entry/root incidences. Ladder replay: **{replay}** No Eye key, naming or text was fitted; no Eye decode ran.

The exact returned-card Markov calculation visits every **531,441 A27 CL keyword, 810,000 A30 CL keyword, 729 A27 A4 root and 900 A30 A4 root**: **1,343,070 root predictions**. The separate A27 A4 arm passes with 3/4 true roots in the top 5%, with median/mean 6.153/5.606 bits; it does not admit the CL consumer. This is a statistical allocation experiment, not a recovery gate or a family exclusion. A weak power result does not authorize discarding lower-ranked roots, even when the nominal pile becomes smaller.

Start **{START.isoformat()}**, lane 2. At report generation: **{elapsed:.3f} awake minutes**, conservative machine upper charge including overlap and final Git allowance **{elapsed+4:.3f}/200 minutes**, within 210 awake minutes. The never-sleeping Mac is charged for all elapsed time. At most two numerical workers, one thread each, were used; normal predictions and simulations run serially. The owner long-job status interface was checked at each stage; its tree and process were untouched. No task helper remains.

## Frozen model and controls

CL readers, emit-before-action convention, four keyword entries selected by letter mod four, A27/A30 action generators, A4 chart/action law, 933/959 body framing, historical 1031 portfolio and 1035/1041 synthetic packets are pinned in PINS1048 and ROOTSET_PINS1048. Per-body reset lengths are 98/102/117/101/136/123/118/119/113; the shared opening cuts are 24/24/24/5/9/5/20/20/20. A4 has 729/900 roots; no four-keyword expansion is credited there.

STAT_SPEC1048 was pushed before Eye access. S contains full and post-opening successive same-label gap histograms, bins 1–64 and >64. Both endpoints must be after the cut for the primary histogram. The score is the frozen composite multinomial log likelihood of the post-opening histogram. First returns are computed through gap 135, weighted by exact per-body opportunities before collapsing the tail. Naming invariance follows from label equality and is checked exactly under a random 83-label permutation. Full-body S is diagnostic only; no extra equality pattern was selected.

For this frozen first-return definition and the authenticated 959 frame, full-gap counts for gaps 2–12 are **5/9/26/11/11/12/10/17/8/10/7**. These differ in several bins from the prompt's supplied spectrum. No statistic definition or framing changed after Eye access; the exact packet SHA matches. The other spectrum was not recomputed or used to tune this run.

The initial unigram model failed one calibration control: maximum bin error **0.016969883882422557**, above the unchanged **0.015** tolerance. Its failure log is preserved. A calibration-only repair tried previous-letter class counts 2, 3, 4, then the full alphabet, keeping every attempted error. A27 requires the full 27-state first-order letter model; A30 passes with two row-tied classes, SPACE versus other. The repaired stationary model tracks the preceding letter class and the just-read card's site. All repair choices were frozen before any pilot generation or Eye access; no tolerance was widened.

Controls PASS: **six 200,000-letter natural-prose comparisons**, maximum allowed per-bin error .015 and total variation .12; exact random relabelling invariance in both alphabets; all three brute-selected faults (wrong action, wrong letter model, off-by-one gap) caught; **80 independent slow-vector checks and 80 scalar-score checks**, 20 per full domain, each below 1e-10. The scorer uses no guessed letters, crib, naming or plaintext hint. C++ pull/gather transitions are compared with a Python absorbing-chain/scatter implementation. Calibration fit and these finite controls do not prove all natural prose follows a first-order model.

Calibration books: {', '.join('A'+str(b['A'])+' PG'+str(b['book'])for b in reserv['selected']if b['role']=='calibration')}. Pilot/envelope books: {', '.join('A'+str(b['A'])+' PG'+str(b['book'])for b in reserv['selected']if b['role']=='pilot')}. Calibration books are disjoint from every fresh and historical plant book used here. Sources use normalized public prose, repeated adjacent letters collapsed as recorded in the frozen source receipt, verbatim sampled windows over the 36-fork/18-copy construction, and disclosed joins. These are conditioned synthetic prose packets, not uninterrupted documents. CL and A4 fresh arms share source draws to permit paired comparison.

## Sealed power pilot

Every complete score vector was sealed before evaluator answer files were opened. The scorer received ciphertext only. Same-executor, shared-filesystem procedural separation is claimed; no OS or independent-human blindness and no owner-gate credit are claimed. There are 8 fresh A27 CL, 4 fresh A30 CL, six exposed 1035 English CL, four exposed 1041 Finnish CL, and four fresh A4 plants per alphabet. Historical book prose is not reused for calibration or simulation; the explicitly requested old ciphertexts and evaluator answers are the only historical Finnish scientific inputs.

PASS uses all CL plants for the alphabet: top 5% in at least 75%, otherwise top 20% in every plant. Fresh-only totals are also in PILOT_RANKS1048. A4 is graded separately by the same fractional rule. Conservative tie rank counts every score within 1e-10 of the true score as ahead. Bits saved are log2(domain/conservative rank), distinct from the composite-softmax concentration below.

| Model | Alphabet | True root top 5% | True root top 20% | Median / mean bits | Verdict |
|---|---|---:|---:|---:|---|
{ptable}

| Plant | True-root rank | Fraction of domain | Bits saved |
|---|---:|---:|---:|
{planttable}

PILOT_ROOT_FRACTIONS1048 records the surviving-root count and fraction inside each 1%, 5%, 20% cut for all six historical short48 plants, using their own sealed ciphertext ranking. A survivor is a necessary-condition root, not a complete key.

## One frozen Eye ranking and four certified parent nulls

The scorer, statistic, selected k, simulation rule and implementations were pushed before Eye access. The null builder authenticates the public parent packet once at SHA **92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f** solely to construct four 959/947 parent nulls, seeds **1048900000–1048900003** (j=0). Native and independent isomorph detectors agree. All four certify histograms, labels, no doubles, openings, protected blocks/borders and required changes. All null statistics/rankings were sealed and pushed before the Eye statistic was computed. S was evaluated once on the Eye parent, then the same frozen ranking procedure was applied in the four declared domains. No cipher decoder or naming search received Eye data.

ROOTPRIOR1048 includes the full frozen order, top 1/5/20 cut sizes and masses, top20 roots and scores, and compressed ranked CSV exports for the top 20% (with 1%/5% flags). The same concentration is reported for all four nulls. Entropy is from normalized exp(composite score), **not a calibrated key posterior or a recovery probability**.

| Domain | Eye composite entropy, bits | Four-null entropy range, bits |
|---|---:|---:|
{chr(10).join(etable)}

## Conditional fit envelopes

FIT1048 label **{fit['label']}**. For each domain, the 20 Eye-selected best roots receive 500 fresh copied-window public-prose simulations each; each pilot true root is also simulated. Shared simulated packets make root comparisons paired. Every selected root's first simulation is independently physically re-encrypted and its histogram checked against the C++ simulator. Central98% uses the frozen smoothed empirical percentile.

| Domain | Eye central 98% roots | Pilot true roots central 98% | Simulated packets across unique roots |
|---|---:|---:|---:|
{ftable}

LEADING_FITS means at least one selected root fits this scalar composite score. Selection among 80 candidate roots and source conditioning limit its interpretation; it is not independent evidence for a particular keyword or design. With only 500 simulations, the tail resolution is about 1/501, too coarse for a 99.9% envelope. Testing the best 20 also does not cover every root. Accordingly LEADING_MISFIT cannot be certified here; if no selected root fits, the correct label is FIT_UNCLEAR. No family is excluded by this study.

## Short48 overlap and decode consumer

All 949 historical entry/root census outputs are authenticated against the old generated manifest; exactly218 have surviving roots. The following counts are entry/root incidences, so a keyword shared by two entries is counted twice.

| Prior cut | Entries retaining roots | Roots before | Roots after |
|---|---:|---:|---:|
{otable}

Ladder consumer: **{replay}** The prepared consumer admits and orders roots by the frozen prior, retaining the 1031 naming policy, RNG, cooling and cyclic slices. If admitted, all six positive and two structural-negative outputs are sealed before owner-rule grading. The owner rule remains at least 98% correct characters, exact full-message re-encryption and constructive ciphertext equivalence for every residual difference. No Eye decode is authorized by this pilot. REQUEST_DRAFT_1048 exists only if at least 3/6 replay plants recover; no external job is submitted.

## Preservation, scope and reproduction

Freshness audit starts from the corrected1035 protected-path filter and scans allowed committed reservation/source/model metadata across clones. Coverage and exact allowlists are in RESERVATIONS1048 and the ignored inventory. The explicit forbidden English IDs,1034 Finnish,1041 Finnish and1042 reservations are excluded as new sources. **Steps1045 and1047 cannot be audited because this task expressly forbids reading their paths.** This is the precise reservation-certification gap; no fresh owner-gate eligibility is claimed. The source-only 1009 provenance was separately checked at 36.086 minutes, before any new pilot; SOURCE_SUPPLEMENT1048 closes that gap. No protected job alias was opened. An initial filename-only rg inventory included results before exact-path discipline; SCOPE_AUDIT1048 records it. No private fixture, historical Eye answer, scratch contents or forbidden task content was opened or hashed.

All task files, compiler temporary storage, caches and bulk outputs are repository-local. Shared IDEAS/README/AGENTS/maps and other pending files are not edited. No game, save, Steam/login, unrelated process, settings, power/event log, global installation, contact or external research post was accessed. Requested repository checkpoint pushes are the only external publication. No cipher SIGNAL or Tier2 promotion is claimed.

A focused ledger/map text query for return-gap root priors and crib-free roots found no matching entry. It was performed at closeout rather than before the controls; no novelty credit is claimed from that late check.

RECOUNT1048 verifies **{recount['plants']} plants / {recount['independent_physical_characters']:,} independently re-encrypted characters**, all historical pins, score seals, true-root ranks and the saved Eye order without recomputing S. Generated bulk is authenticated by GENERATED_MANIFEST1048; no binaries, corpus text or large root lists are committed. Final scripts pass AST syntax, whitespace and the staged artifact budget.

The first recount expected a top-level answer text; four historical 1035 cases instead store source.plaintext. The adapter was corrected on unchanged sealed data, and the failure log is preserved. No prediction, ranking, simulation or Eye-statistic run was repeated for that correction.

Reproduction uses /Users/vycdev/eyeloop/venv/bin/python and one numerical thread. Preserve the selected public source IDs/hashes and frozen models: rp1048_stage0.py (pins/audit); rp1048_sources.py (state-dependent source selection; replay frozen selected sources for an exact numerical repeat); rp1048_build.py; rp1048_markov_repair.py; rp1048_adopt_markov.py; rp1048_controls.py; rp1048_full.py; rp1048_source_supplement.py; rp1048_verify.py scalar_controls; rp1048_pilot.py generate, rankall, grade; rp1048_stage3.py freeze (push), nulls (seal/push), eyes, fit, overlap; rp1048_consumer.py; rp1048_verify.py recount and book_disjoint; rp1048_close.py. Initial failed-unigram evidence is preserved in its log and Git checkpoint. Timestamps and compressed-export headers are historical receipts, not deterministic numerical outputs. Do not rerun the Eye stage as a fresh test: this note describes one already-exposed frozen execution.

NEXT: {nexttask}
'''
(ROOT/'notes/ROOT_PRIOR_20261105.md').write_text(report)
pending=f'''# Step1048 pending Tier1 rows

The crib-free card-return prior tested every CL keyword and every A4 root, with sealed synthetic ranks and one frozen naming-invariant Eye ranking. CL savings were A27 median/mean {a27['median_bits_saved']:.3f}/{a27['mean_bits_saved']:.3f}bits and A30 {a30['median_bits_saved']:.3f}/{a30['mean_bits_saved']:.3f}bits; fit {fit['label']}, short48 top{100*cut:.0f}% overlap {ov['entries_kept']}/218 ({ov['total_roots_before']:,}→{ov['total_roots_after']:,} incidences), replay {ladder['status']}; no readable Eye text.

| Hypothesis | Expected observation | Test | Tier1 result | Numerical scope |
|---|---|---|---|---|
| Naming-free CL return gaps prioritize physical keywords | True keyword ranks high without guessed letters | Exact stationary first-return model; sealed8EN4FI fresh plus6EN4FI exposed ranks | UNCLEAR; allocation-only pilot, no cipher SIGNAL | A27top5 {a27['in_top5']}/{a27['plants']},top20 {a27['in_top20']}/{a27['plants']}; A30top5 {a30['in_top5']}/{a30['plants']},top20 {a30['in_top20']}/{a30['plants']} |
| A4 roots have a useful return-gap prior | True roots retain under a small cut | Four fresh plants per alphabet, all729/900roots | UNCLEAR; see separate power rows | {[(v['A'],v['in_top5'],v['in_top20'])for v in power['verdicts']if v['model']=='A4']} |
| Leading physical roots reproduce the frozen Eye score | A selected root gives a central 98% Eye score | 20 best per domain,500public-prose simulations/root, four certified parent nulls first | UNCLEAR; {fit['label']} is conditional scalar fit | 1,343,070rootpredictions;4certifiednulls;oneEyeS;99.9%exclusion unresolved |
| Prior cuts reduce the218short48 queues | Many entries retain fewer necessary roots | Intersect one sealed Eye order with authenticated1035root sets | UNCLEAR; count reduction needs power before use | top{100*cut:.0f}%: {ov['entries_kept']}/218;{ov['total_roots_before']:,}→{ov['total_roots_after']:,} incidences |
| Root-prior order improves short-crib naming | More recoveries than0/6 | Conditional unchanged1031consumer at240s/plant,two structural nulls | {ladder['status']} | {replay} |

Report: notes/ROOT_PRIOR_20261105.md. Compact receipts: results/root_prior_1048_20261105/. No owner-gate credit, Eye decoding, cipher SIGNAL or Tier2 promotion. 1045/1047 reservation audit is forbidden, so freshness certification has that explicit gap. Initial filename-only results inventory is disclosed; no forbidden content read.

NEXT: {nexttask}
'''
(ROOT/'notes/pending/step1048_IDEAS_ROWS.md').write_text(pending)
# Close clock/status before sealing bulk; no more generated writes after manifest.
clock('closeout_complete')
files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and p.name!='GENERATED_FILES1048.json']
write(G/'GENERATED_FILES1048.json',files);write(R/'GENERATED_MANIFEST1048.json',dict(files=len(files),bytes=sum(p['bytes']for p in files),manifest=pin(G/'GENERATED_FILES1048.json'),active_helpers=0,reproduction='notes/ROOT_PRIOR_20261105.md',excluded_self='Generated manifest excludes its own bytes; this committed receipt authenticates it.'))
print(dict(report=str(ROOT/'notes/ROOT_PRIOR_20261105.md'),label=power['power_label'],fit=fit['label'],replay=ladder['status']),flush=True)
