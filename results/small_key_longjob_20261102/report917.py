from common917 import *
checkpoint('closeout_before');t=time.monotonic();h=read(R/'HELDOUT.json');assert h['label']=='READABILITY_FAILS';c=read(R/'CALIBRATION.json');control=read(R/'CONTROL.json');check=read(R/'RECHECK.json');freeze=read(R/'READABILITY_FREEZE.json');assert check['pass_recheck']
write(R/'RESUME_TEST.json',dict(status='NOT_RUN_REQUIRED_STOP',reason='Stage1 frozen readability criteria failed; user explicitly forbids building the job in this case.',checkpoint_kill_resume_test=False,pilot_through_longjob_code=False,request_written=False))
(R/'GATE.md').write_text('# Stage1 stop receipt — no gate protocol\n\nREADABILITY_FAILS. The frozen rule fails the mandatory held-out/validation criteria in HELDOUT.json. Per the task, do not build or run the long-job program, generate a fresh gate cohort, run a resume/pilot test, or write REQUEST.json. No GATE is frozen or generated. The owner 98% plus proven-equivalence gate remains unchanged. No Eye run is authorized.\n\nForecast: not computed because Stage 2 was not entered. The prior904 packet-conditional plant estimates of1.316h(A27)/3.164h(A30) at two workers are historical inputs, not a total-job forecast and not completed full-key null evidence.\n')
summary=[]
for A in [27,30]:
 s=h['summaries'][str(A)];a=s['accepted'];summary.append(f"|A{A}|{s['natural_rejected']}/512 ({100*s['natural_rejection_rate']:.4f}%)|{a['WORD_SALAD']}/512|{a['NONE']}/512|{a['DICTIONARY']}/512|{a['REFRAIN']}/512|{a['NUMBERS']}/512|{a['MARKOV']}/512|")
used=sum(json.loads(x)['seconds'] for x in (R/'MACHINE.jsonl').read_text().splitlines());elapsed=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
text=f'''# Small-key long-job readability preparation — step917, lane3

**READABILITY_FAILS. Only the known synthetic 904 replay recovered readable public-book text; no unknown message was sought or recovered.** The frozen v3 rule does not meet the mandatory readability/retention gate, so no long-job program, fresh recovery cohort or job request was built. No raw Eye input was opened, read, hashed or fitted; data/derived/messages.json was not accessed. The owner 98% plus proven-equivalence recovery gate is unchanged; no Eye run is authorized and no family weights move.

Start **2026-11-02T15:36:22Z**. This nonsleeping Mac charges all UTC elapsed as awake. Report checkpoint:{elapsed:.3f}s awake of 14,400; conservative numerical accounting:{used:.3f}s ({used/60:.3f} machine minutes) of 3,000. CLOCK.jsonl checks each entered stage and checkpoint; MACHINE.jsonl includes compilation, the discarded pre-freeze C build and independent recount. All numerical pools are 1; execution is serial with no subagents or persistent helpers.

## Pins and control

PINS.json records 83 dependency copies and SHA256s: 898 encoder, exact four-emission/keyword solver and independent physical checker; 904 search904.cpp, plan/filler, frozen rule and known synthetic pilot;902's 18 books in disjoint T2/C3/H2/P2 splits for each alphabet, models and lexicons. Copies and native libraries are under ignored generated/. LONGJOB.md was read and hash-pinned; it requires build/resume tests and commit/push before a request, and this task additionally forbids building after a readability failure.

The 904 pilot_0_PLANT replay reproduces the generated source windows, key and ciphertext exactly. Native output matches all 10 deterministic fields, including **{control['tested_words']:,} keyword completions**, exact plaintext/key, score, prune/token counts and uncapped result. Independent physical encryption/decryption agrees on all 9 bodies and 1,027 characters. This is a correctness replay with two supplied keyword symbols, not fresh full-unknown-key recovery evidence.

## Frozen v3 test

DESIGN_V3.md fixed the feature family before new calibration. Keep 904's four-gram floor and unigram+2*OOV ceiling; add a T-only smoothed word-bigram/unigram log-likelihood ratio per adjacent complete-word pair, plus upper bounds on within-body repeated-word-trigram fraction and dictionary-order pair fraction. Body context resets and edge fragments are handled exactly as 904. Candidate smoothing masses 1/10/100 and safety margins 0/.1/.25/.5 are declared before C. C selects the smallest aggregate mandatory-adversary acceptance, then natural rejection, then widest margin and fixed alpha order. This is the closest rule within that finite calibration family; H never changes it.

C uses 384 packets per mandatory class per alphabet. The selected A27 rule accepts all 384 natural C and 0 of every adversary. The selected A30 rule accepts 376/384 natural C, 14/384 salads and 331/384 numeric lists; all other mandatory C adversaries are rejected. Full candidate tables remain in CALIBRATION.json; bulk feature/packet rows are in generated/calibration.jsonl. A pre-freeze framing assertion caught the initial structured generator overwriting sibling-fork initials; BUILD_REPAIRS.json preserves the failure and repair. The repaired top-down builder respects exclusions, and 512 framing preflights pass. The same C seeds were rerun before threshold selection; no H/P result was exposed during this repair.

READABILITY_V3.md was frozen before any H or P scoring at SHA256 **{freeze['rule_sha256']}**. Calibration row storage was compacted before H; the first freeze/full table are preserved in generated/, with identical selected rules and rule-document bytes. READABILITY_FREEZE.json contains the final dependency pins and UTC. No rule changed after H.

Each H class has 512 packets per alphabet on the identical OPENINGS_ONLY tree and lengths. Natural prose alternates two held-out books. Gibbs and word salad are unchanged 904 generators. Structured packets use natural T short shared headings and replace all long terminal windows with exact-length sorted-T-lexicon windows, one short T sentence repeated with word-cycle rotations and a small lexical tail, or spelled-out numbers with a small exact-length tail. All equalities and first-fork inequalities are checked. These adversaries are explicitly segmented controls, not claims of continuous message semantics. Report-only Markov uses empirical T word transitions with unigram/exact-length fallback.

|Alphabet|Natural rejected|Salad accepted|Gibbs accepted|Dictionary accepted|Refrain accepted|Numbers accepted|Markov accepted (report only)|
|---|---:|---:|---:|---:|---:|---:|---:|
'''+ '\n'.join(summary)+f'''

Mandatory limits are <=10/512 natural rejections (<=2%), <=1/512 salads, exactly 0/512 Gibbs, <=1/512 in each structured class, and >=63/64 retained 904 validation plants. **V3 retains {h['validation_retained']}/64**, compared with 63/64 for 904's inherited rule. H overlaps within only two books per alphabet, so no independent population-error bound is claimed. Numeric-list and salad acceptance are false positives, not readable prose or cipher evidence.

## Stop and verification

GATE.md is a stop receipt, not a runnable/frozen gate. Stage 2 was not entered: no new total-job forecast, 48-hour program, gate cases, seal/grading, checkpoint/resume test, end-to-end pilot or REQUEST.json. Historical 904 forecasts are 1.316h(A27)/3.164h(A30) for its largest plants at ideal two-worker scaling; they are not this job's total forecast. RESUME_TEST.json records the required stop, rather than marking unattempted stages as external build blockers. The stop is the task's explicit rule after failed readability.

checker917.py independently reconstructs T counts/pairs, all feature formulas, framing and acceptance from serialized packets, without importing the production scorer or generators. **{check['rows']:,} rows** independently agree, maximum numerical difference **{check['max_feature_difference']:.3g}**, with 1e-7 audit tolerance; held-out decisions/counts and all pinned-copy hashes match. The tolerance is for verification only; no production threshold moved. RECHECK.json preserves the receipt. All task files are new; all historical dependencies and shared owner/ledger/map/README files remain untouched. No downloads, installations, external posts, contacts, game/login/save access, system/power/event-log access, other-clone writes or unrelated-process intervention occurred.

Reproduction and bulk manifests are in REPRODUCE.md and GENERATED_MANIFEST.json. Side-lane Tier1 handoff: notes/pending/step917_IDEAS_ROWS.md. Artifact-budget check, own-files commit and push complete the task; no research-map build.

NEXT: Develop a Finnish word-sequence readability rule with explicit numeric-list rejection, then calibrate and freeze a fresh disjoint-book test before another B2 gate request.
'''
(ROOT/'notes/SMALL_KEY_LONGJOB_20261102.md').write_text(text)
a27=h['summaries']['27'];a30=h['summaries']['30'];pending=f'''# Step917 Tier1 handoff — lane3

The pinned B2 pilot replay recovered its known synthetic book text exactly, but the frozen word-order readability rule failed the required held-out/validation checks. No long-job program or request was built, no Eye data was accessed, no gate credit is earned, and no weights move.

|Step|Tier|Idea/model|Outcome|Compact evidence|Scope/next|
|---|---|---|---|---|---|
|917|1|B2 readability v3: fixed904 lexical rule plus T-only word-bigram likelihood ratio, repetition and dictionary-order terms|READABILITY_FAILS|A27 natural rejected {a27['natural_rejected']}/512, salad {a27['accepted']['WORD_SALAD']}/512; A30 natural rejected {a30['natural_rejected']}/512, salad {a30['accepted']['WORD_SALAD']}/512; validation {h['validation_retained']}/64;[report](../SMALL_KEY_LONGJOB_20261102.md)|Synthetic OPENINGS_ONLY; frozen before H/P; no full-key gate, job request, Eye access, new cipher SIGNAL or weight change. Next: Finnish sequence readability with numeric-list controls, then a fresh disjoint-book freeze.|
'''
(ROOT/'notes/pending/step917_IDEAS_ROWS.md').write_text(pending)
charge('closeout_report',time.monotonic()-t);checkpoint('closeout_report_complete',label=h['label'],request_written=False)
