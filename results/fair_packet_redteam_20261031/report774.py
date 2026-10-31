print('774_REPORT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common774 import *
from consumers774 import *
import statistics
clock('delivery_report_before')
x=read('FINAL_LABEL.json');rows=read('GRADE_ROWS.json');census=read('CENSUS_ROWS.json');validation=read('VALIDATION.json');flatness=read('FLATNESS_LATE_DESCRIPTIVE.json');bits=read('BITS_LATE_DESCRIPTIVE.json');recount=read('RECOUNT.json');ledger=read('SHAPE_LEDGER_LATE_DESCRIPTIVE.json');k0=read('K0_AUDIT.json');stage=read('STAGE3_STATUS.json')
crows=[]
for cell in CELLS:
 rs=[r for r in census if r['cell']==cell and r['status']=='COMPLETE'];vals=[r['unique_classes'] for r in rs]
 crows.append(dict(cell=cell,completed=len(rs),draws=sum(r['evaluations'] for r in rs),full=sum(r['full_depth'] for r in rs),positive=sum(r['source_positive'] for r in rs),unique_per_packet=[r['unique_classes'] for r in sorted(rs,key=lambda r:r['tag'])],median_unique=statistics.median(vals) if vals else None,plant_among=sum(r['plant_among_classes'] for r in rs),binding_all_positive=sum(r['all_binding_64']['all_source_class_occurrences'] for r in rs),binding_first_positive=sum(r['all_binding_64']['first_source_positive'] for r in rs),binding_capped=sum(r['all_binding_64']['capped'] for r in rs),acceptance_median=statistics.median(r['conditional_acceptance'] for r in rs) if rs else None,evals_per_cpu_median=statistics.median(r['accepted_draws_per_CPU'] for r in rs) if rs else None))
save('CENSUS_SUMMARY.json',crows)
repairtext='\n'.join('- '+r['stage']+' / '+r['kind']+': '+r['issue']+' '+r['fix'] for r in read('REPAIRS.json')) or 'None.'
ctable='|Cell|Packets|Full depth / draws|Source-positive|Unique classes per packet|Median|Plant among|\n|---|---:|---:|---:|---|---:|---:|\n'+''.join(f"|{r['cell']}|{r['completed']}|{r['full']}/{r['draws']}|{r['positive']}|{r['unique_per_packet']}|{r['median_unique']}|{r['plant_among']}|\n" for r in crows)
firsttable=render(x)
censortext='\n'.join('- '+cell+': '+', '.join(method+' '+('≥' if 2*r['hits']<=r['ran'] else '')+str(r['median_censored_cpu'])+' CPU s' for method,r in methods.items() if r['ran']) for cell,methods in x['summary'].items())
shape_lines=[]
for n,a,m,f in [(6,3,1,3),(7,3,1,3),(9,3,2,4),(9,3,1,3),(9,4,2,4),(11,3,2,5),(11,4,2,5),(13,3,3,6)]:
 rs=[r for r in ledger if (r['n'],r['a'],r['m'],r['f'])==(n,a,m,f)]
 if rs:shape_lines.append(f"|{n}/{a}/{m}/{f}|{len(rs)}|{sum(r['shape']=='CLOSED' for r in rs)}|{sorted(set(r['labels'] for r in rs))}|{(1-.015673386)**(f+a*m):.8f}|")
shapetable='|N/A/m/f|Saved packets|CLOSED|Observed-label counts|No-crossing approximation|\n|---|---:|---:|---|---:|\n'+'\n'.join(shape_lines)+'\n'
flattext='\n'.join(f"- {name}: n={v['n']}, labels {v['labels_min']}–{v['labels_max']} (median {v['labels_median']}), median largest share {v['largest_share_median']:.6f} ({v['largest_vs_uniform_median']:.3f} times1/N), median smallest observed share {v['smallest_observed_share_median']:.6f} ({v['smallest_observed_vs_uniform_median']:.3f} times1/N); median label coverage {v['label_coverage_fraction_median']:.3f}." for name,v in flatness['groups'].items())
bittext='\n'.join(f"- {r['cell']} {r['tag']}, {r['observed_labels']} labels: representation upper count without labelling {r['without_labelling_support_upper_bits']:.6f} bits; plus observed unrestricted injection {r['observed_binding_bits']:.6f} gives {r['with_observed_labelling_upper_bits']:.6f}. Closed-bank-conditioned labelling {r['closed_bank_binding_bits']} bits, giving {r['with_closed_bank_labelling_upper_bits']}." for r in bits['packet_arithmetic'])
ratetext='\n'.join(f"- {r['cell']}: median accepted/raw draw fraction {r['acceptance_median']}, median evaluated keys per CPU second {r['evals_per_cpu_median']}; these are key throughput rates, not class-hit rates." for r in crows)
nexttask=('Run the frozen open-packet N13/N17/N23 density ladder, starting with shape controls, before any owner gate.' if x['label']=='OPEN_SOLVED' else 'Split the solved open packets by shape and sampler rate, then build only the first N13 rung.' if x['label']=='OPEN_PARTIAL' else 'Build and validate a synthetic open-packet law with near-flat label coverage, without solver discovery during the five-step rest.' if x['label']=='OPEN_WALL' else 'Resolve the named control or completion limitation on synthetic packets before another solver comparison.')
save('NEXT.json',dict(task=nexttask))
text=f'''# Fair packet red-team — step774, lane2

No readable text appeared. Frozen primary label **{x['label']}**; closed comparison **{x['toy']}**; **{x['cnf']}**. The shape-pooled A3/A4 ambiguity labels are {x['ambiguity']}; separately, CLOSED_A4 has median85.5 sampled classes and CLOSED_A3 has median1. All texts are anonymous synthetic symbols. This study moves no family weight, removes no Eye key bits, earns no owner98% plus proven-equivalence recovery-gate credit, and authorizes no Eye run.

Conservative UTC-as-awake start **2026-10-31T11:50:05Z** on the owner-described nonsleeping Mac. The loop restart retained this same deadline. Absolute owner Python ran with -I -S -B through unchanged boot754 and a task-owned adaptation of watch765, through non-login pipe launches. Every Python launcher/child prints a marker and enables faulthandler first. One single-thread CNF worker and one single-thread sampler worker were used; the idle scheduler and native watchdogs perform no numerical work. The numerical cap is **240 process CPU seconds**, including imports/build and physical checks, never wall seconds. A child-owned ITIMER_PROF terminates opaque CNF calls at that CPU budget; native-watch rusage receipts retain the actual consumed CPU and censored progress. Kissat conflict counts are unavailable, not zero. No ps or unrelated process was read or changed.

Research data came from the named synthetic studies and lane1's explicitly named bulk streams; local SDK headers were also read to check the CPU-counter interface. Initial note discovery searched referenced step numbers and returned only older named-study notes. No771/772 content was returned or used; all raw Eye/private-fixture/historical Eye-answer inputs were untouched. The only Eye facts used were the owner-stated all83 labels and qualitative near-flat output. Network activity is limited to authorized Git synchronization and push. No research fetch, package installation, login, game/save access, contact, external research post, persistent setting or power/event-log access occurred. Outputs, copied code and caches belong to this task. Initial clang invocations did not explicitly override the compiler temporary-directory environment; temporary placement for those invocations was not audited, and no claim of verified repository-only compiler scratch is made. Later task processes explicitly select repository-local temporary/cache directories. Shared ledgers/maps/README/AGENTS and all other pending files were untouched.

## Audit and historical shape

The independent decoder/sampler core was sealed in INDEPENDENT_CODE_SEAL.sha256 before opening 773's implementation. The later brute-force entry point only adds an exhaustive deck control. Production uses the independently expressed unchanged Python key law; 773's native key generator is used only for exact historical seed replay. The new decoder matches DL, nodes, cap flags, full bindings and full text on256 keys. Independent draw reconstruction matches unchanged model518 byte-for-byte on256 PRNG seeds. Exhaustive physical-deck maxima match64 N6 and64 N7 keys. All14 historical10000-draw rows reproduce **exactly**, including full-depth, source-positive and unique-class counts; the requested binomial comparisons therefore have p=1.

The owner-supplied named-packet counts are confirmed in RECOUNT.json: N11/A4 has seven closed five-label references and one eleven-label open reference; the five named N11/A3 references are closed; N13/A3 reference749300000 has six labels; the four N9/A3/m2 references split three four-label and one five-label. The saved historical set is not a probability sample. The complete late SHAPE_LEDGER.json groups all available saved solver packets and attaches their committed outcomes by receipt, including425 bulk streamed from lane1. The initial Stage0 ledger is preserved as generated/SHAPE_LEDGER_STAGE0_INITIAL.json, hash-pinned by SHAPE_LEDGER_STATUS; its broad outcome scrape includes redundant reporting/control representations. The final ledger's late completion is **LATE_DESCRIPTIVE**, with zero verdict weight.

{shapetable}
The approximation (1-C)^(f+A m) gives .814348 at11/4/2, .840488 at11/3/2, and the separately recorded N83 values for m16/m8. It counts nominal independent crossing trials before no-double rejection. Accepted actions are rejection-conditioned, crossings can cancel or be observationally dormant, and a finite CLOSED ciphertext does not prove the key preserves F. In particular f=A forces some crossing through universal no-double legality, contradicting use of the naive approximation as an exact closed-key probability.

With A=f-1, all2777 fully bank-closed keys among4096 draws satisfy U_j(h)=r_j and read the shared-root, no-adjacent-repeat test streams completely. The start condition matters: arbitrary independent reset roots can use allf labels at clock0, which A readers cannot cover. Our first malformed test fixture omitted this condition; its pre-cohort no-value crash and correction are retained. For A=f-2, ONE_HOLE_A3.json records explicit failures: two unreadable sites leave an additional next card unreadable, so no-double alone does not force continuation. This is an exact mechanical explanation of the one-hole tail, not a full-size recovery argument.

All64 K0 W1 blocks replay1027 characters independently. Eight **core_pairs** per letter reproduce every effective action and both physical replays; the nominal sixteen **pairs** do not. Across the additional five-dial audit, core recipes reproduce1818/1818 letter actions and nominal pairs reproduce0/1818. Minimal relative transposition distances are6 or8, so8 counts recipe slots. The actual recipe count is8, approximately {bits['K0_recipe_bits_per_letter_8']:.6f} mechanical bits per letter, versus12·8=96 in the scoreboard approximation and nominal12·16=192. These are recipe counts, not effective-action entropy; ordered recipes can collide.

{flattext}

OPEN is a coverage threshold, not a flatness condition. Rare crossings can introduce labels slowly. On these two extreme-share metrics, the fresh open cohort is more uniform than the supplied K0 controls: median largest share relative to1/N is2.128 versus2.748, and median smallest observed share is.241 versus.081 times1/N. K0 itself includes a41-label block. No numerical Eye flatness profile was read, so these numbers cannot establish which toy ensemble matches that profile. Neither the fresh open toys nor this audit establishes the eyes' full geometry; **nothing here is near N83**, and773's reach arithmetic stands.

## Frozen controls, pilots and first-class ladder

CONTROL_CHECKLIST, serialized LABEL_REHEARSAL and FAULTY_CONSUMERS precede the fresh cohort. Real wrong-code consumers cover truth-based shape classification, packet-F access, cap promotion, rival failure, noncanonical text counting, reference pooling, wall-as-CPU and zero-hit-as-rate. The actual finalizer reads the authenticated disk ledger and its counted repairs; it has no fixture-default control state. Every primary/toy/ambiguity branch is reachable through serialized finalizer/renderer/validator fixtures.

FIRST CLASS requires the unchanged753 tree, strictly positive exact source probability, legal key and two independent physical replays. Canonical anonymous text defines a class. Plant-equivalent and rival are both successes; evaluator grading happens only after output seals in a separate process. No unknown search receives supplied truth. Pilots and saved references never enter a fresh cell.

Eight distinct sampler classes on saved753500000 were asserted as full canonical-text and normalized-key assumptions on765 M1: all8 SAT (**CNF_ADMITS**). This is a witness admission test, not a universal proof of encoder completeness. The two fresh open pilots passed the Kissat two-action oracle; both all-action/reader sampler controls passed. The240CPU-second sampler reached a class on all6 saved closed references. Both methods therefore passed their own frozen instruments. Exact powers: P(≥6|.9)=.96190821; P(≥6|.5)=.14453125; P(≤1|.1)=.81310473; P(≤1|.5)=.03515625. Eight cannot reliably separate middle success rates; middle counts below retain that limitation.

A supplementary **LATE_DESCRIPTIVE** admission check supplies8 returned classes spread across all6 saved references; all8 are SAT again. Its receipt is CNF_REFS_ADMISSION_LATE_DESCRIPTIVE.json and it is not pooled into any fresh cell. K0_DIAL_AUDIT additionally covers64 blocks across K0_W1/W2/F1 and both LOW dials. COUNTER_AUDIT compares the watchdog's Mach conversion against child-owned process and self-rusage clocks: the conversion agrees within.03%; interpreting the raw ticks as nanoseconds would be wrong on this Mac. This diagnostic uses only its own PID.

Fresh packets follow consecutive unchanged-model plant tags774100000+ and774200000+, first come in each ciphertext-only shape cell, with two distinct open pilots removed first. DRAW_LEDGER records all discards. There are8 packets/cell, N11/m2/L137, A4 orA3. Sampler keys follow the unchanged law; on OPEN it rejects keys with no shuffle or recipe crossing. Generation/rejection CPU is charged, so conditioning raises the acceptance probability per evaluated key but does not make rejected draws free. Per-packet evaluations, raw draws, rejected crossings, CPU and grades are in GRADE_ROWS/CENSUS_ROWS. The deterministic cap is20000 decoder nodes; incomplete DL values remain lower bounds.

{firsttable}
Event medians use only observed first classes; censored medians in FINAL_LABEL use240 for non-events and are not exact event times. G/G_r, evaluations or available conflicts, plant/rival and first-class CPU are retained per packet. CaDiCaL is optional report-only on OPEN_A4 after the primary CNF ladder. Reference rows remain report-only. The union of the two primary methods determines the primary label; the maximum single-method count cannot incorrectly discard complementary successes.

All-packet median endpoints follow; ≥ marks a median that is itself right-censored:

{censortext}

The doubled conservative forecast did not fit the remaining global budget. The mandatory frozen jobs nevertheless ran in the declared order, and unused early-stage minutes were available to Stage3. Stage3 elapsed {stage.get('seconds')} seconds; its7500-second nominal limit is {'overrun using transferred early-stage minutes' if stage.get('seconds',0)>7500 else 'not exceeded'}. STAGE3_STATUS and NOT_RUN rows identify any end cut; no unstarted row is a zero.

The original census estimate priced the320000 first-binding draws but omitted a separate cost for2048 bounded all-binding calls and their output-array allocation. CENSUS_COST_LATE_DESCRIPTIVE preserves that forecasting omission and records actual CPU. All32 output hashes remain identical; the omission changed no method, cap, cohort or label. The sampler census was completed using the available budget.

## Class census and representation arithmetic

{ctable}

These are **lower bounds on compatible source-positive classes**, found by10000 independent abstract-key draws per packet. An observed zero gives a zero observed lower bound plus the conditional per-draw95% upper bound1-.05^(1/10000)≈.000299528, not zero population rate or proof of uniqueness. All observed unique classes have legal two-routine physical witnesses. This is the first frozen class census of these shape-split N11 nominal-density packets; it is not a count at N83.

Every planted packet already has at least one legal source class. A zero-hit sampler census supplies no additional positive class-count bound. CENSUS_ROWS also records a separate combined certified lower bound from the census, returned solver classes, independently checked plant and largest per-key all-binding source-class count; those grading witnesses are never added to the frozen census numerator or ambiguity labels. The two ambiguity labels pool the freshA3/A4 cells by shape as fixed in the pre-cohort finalizer; the table above also exposes each alphabet separately.

Census also enumerates all full bindings under20000 nodes on64 draws/packet. CENSUS_ROWS retains all-binding source-class occurrences beside first-binding positives and cap counts; uncapped enumerations are complete for that abstract key, capped counts are lower bounds. This diagnostic quantifies the first-binding undercount without regrading the frozen sampler. Class-count ambiguity labels follow the frozen median rule and carry zero evidence weight; FEW means few observed, never a complete population census.

On CLOSED_A4's512 diagnostic draws, complete binding enumeration finds1484 source-class occurrences versus16 first-binding positives, a92.75-fold occurrence ratio. These are per-key occurrences, not1484 globally distinct classes. None of the2048 diagnostic enumerations reaches its node cap. Both open cells have0 diagnostic positives; CLOSED_A3 also has0 among its512 diagnostic draws. These zeros are observed counts, not rates or exclusions.

{ratetext}

{bittext}

For a genuinely closed five-site bank, the relevant conditional label binding is log2(5!)=6.906891, not log2(11!)=25.250493. Unobserved labels need no factorial completion in the emitted plaintext witness. Without a closed-bank premise, five observed labels can be injected into11 sites in(11)_5 ways; that larger count is shown too. Support upper counts and existential labelling are not recovered key bits. Site conjugation and anonymous letter-name gauges remain.

## Validation, repairs and consequence

Validation separately recounts shape and DL and regenerates4 packets/cell by canonical object hash (16 total). Every returned primary/reference/census class is physically replayed in the evaluator through two independently written routines. Every original pin is unchanged. All verdict row counts are asserted before an empty-directory rebuild; canonical final JSON and rendered tables agree. Repairs:

{repairtext}

STARTUP_STALL count **{len(validation['startup_stalls'])}**; each event, if any, is retained and never scored zero. No post-cohort wrong measurement was silently replaced. Original output seals, no-value tracebacks and counted repair state remain authoritative.

The OPEN/CLOSED split, cell sizes and crossing conditioning were chosen after the historical packets were exposed, then frozen for this task. The source check remains753's exact check; no new language prior or annealer was used. Frozen consequences are for the lead to apply after review. OPEN_WALL retains the fair open fourth-letter wall and at least five Sol steps of discovery rest; TOY_WALL calls for relabelling closed historical rungs as below the eyes' shape and correcting765's broad solver-independence sentence. No label moves family weight, supports an Eye run or turns a first class among rivals into recovery.

Unbuilt ideas ranked by cheapness times plausibility:

1. Add a verified one-hole/closed-bank specialization to the finite encoder and prove class projection equality on tiny exhaustions. Estimated25minutes, subjective plausibility.7, score.028; this explains representation cost without changing the key/source law.
2. Build a separate toy encoder whose open packets use near-uniform global mixing, then validate all-label coverage and the physical/no-double rules without discovery. Estimated40minutes, plausibility.7, score.0175. This intentionally new future toy law would address the remaining open-but-non-flat mismatch; it was not substituted here.
3. Enumerate source-positive bindings before action search through a source-aware shared-injection join, preserving the unchanged source law. Estimated60minutes, plausibility.5, score.0083. It targets the first-binding loss while requiring new admission and timing controls.

Reproduction and preservation details: REPRODUCE.md; ignored bulk pins: GENERATED_MANIFEST.json. Lane1 handoff: notes/pending/step774_IDEAS_ROWS.md. No shared-map build ran.

NEXT: {nexttask}
'''
(REPO/'notes/FAIR_PACKET_REDTEAM_20261031.md').write_text(text)
summary=f"An independent decoder reproduced all fourteen old sampler tests and confirmed that the old eleven-symbol puzzles often emitted only five symbols. On fresh four-letter packets the sampler found compatible decodings in {x['summary']['CLOSED_A4']['sampler']['hits']} of eight closed cases, all differing from the planted texts, while Kissat and the sampler found {x['summary']['OPEN_A4']['kissat404']['hits']} and {x['summary']['OPEN_A4']['sampler']['hits']} in eight open cases; no readable text appeared and no Eye input was used."
pending='# Step774 Tier1 handoff — lane2\n\n'+summary+'\n\n|ID|Hypothesis / expected observation|Test|Result|Numbers / receipts|\n|---|---|---|---|---|\n'+f"|774-T1|Closed-bank toys can conceal a solver-specific wall; fair open packets may differ.|Fresh8/cell N11/A4,A3 OPEN/CLOSED;240CPU s Kissat and independent sampler.|UNCLEAR; {x['label']}; {x['toy']}; weight0.|CNF_ADMITS8/8; decoder256/256; K0 core swaps8; results/fair_packet_redteam_20261031/FINAL_LABEL.json; notes/FAIR_PACKET_REDTEAM_20261031.md|\n"+f"|774-T2|First-binding sampler counts understate class ambiguity.|10000 abstract keys/packet;64 bounded all-binding enumerations each.|DESCRIPTIVE; shape-pooled labels {x['ambiguity']}.|Median unique classes: CLOSED_A4=85.5, CLOSED_A3=1, both OPEN cells=0; CLOSED_A4 all-binding occurrences1484 versus16 first-binding positives. results/fair_packet_redteam_20261031/CENSUS_SUMMARY.json; no owner-gate credit.|\n"
(REPO/'notes/pending/step774_IDEAS_ROWS.md').write_text(pending)
save('REPORT_STATUS.json',dict(readable=False,next=nexttask,label=x['label'],toy=x['toy'],checkpoint=clock('delivery_report_checkpoint')))
