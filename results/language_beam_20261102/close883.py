"""Compact report, five-sentence ledger and immutable-input/bulk manifests."""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common883 import *
import statistics,collections,subprocess

def run():
 clock('close_before');rows=read(D/'PILOT.json')['rows'];dec=read(D/'PILOT_DECISION.json');verify=read(D/'PHYSICAL_VERIFY.json');recount=read(D/'RECOUNT.json');mem=read(D/'MEMORY_REPLAY.json')
 assert dec['candidate_label']=='BLIND' and verify['passed'] and recount['passed'] and mem['passed']
 summaries=[]
 for k in (8,12,16,27):
  for kind in ('GIBBS','PLAIN'):
   rr=[r for r in rows if r['k']==k and r['kind']==kind];curves=[read(ROOT/r['curve_pin']['path'])['curve'] for r in rr]
   net={}
   for pos in (64,128,256,512,768,1027):
    v=[c[pos]['net_bits'] for c in curves if c[pos]['live_samples']]
    net[str(pos)]=dict(cases=len(v),median_bits=statistics.median(v) if v else None,live_samples=sum(c[pos]['live_samples'] for c in curves))
   summaries.append(dict(k=k,kind=kind,stays_positive=sum(r['stays_positive'] for r in rr),branch_bits_min=min(r['branch_bits'] for r in rr),branch_bits_max=max(r['branch_bits'] for r in rr),net_knots=net))
 write(D/'SUMMARY.json',dict(candidate_label='BLIND',drift=summaries,main_started=False,rung_started=False))
 inp=[ROOT/'AGENTS.md',ROOT/'results/solver_learning_20261102/PI.cpp',ROOT/'results/solver_learning_20261102/P.cpp',ROOT/'results/solver_learning_20261102/source880.py',ROOT/'results/solver_learning_20261102/language880.py',ROOT/'results/solver_learning_20261102/common880.py',ROOT/'results/solver_learning_20261102/study880.py',ROOT/'results/solver_learning_20261102/tiny880.py',ROOT/'results/solver_learning_20261102/controls880.py',ROOT/'results/solver_learning_20261102/generated/source_plan.json',ROOT/'results/solver_learning_20261102/generated/source_sampler867.dylib',ROOT/'results/arc_solver_ladder_20261102/physical867.py',ROOT/'results/arc_solver_ladder_20261102/verify867.py',ROOT/'results/eye_map_source_20261030/generated/books.json',ROOT/'results/solver_r2_20261102/source874.py',ROOT/'results/solver_r2_20261102/common874.py']
 write(D/'INPUT_PINS.json',dict(files=[pin(p) for p in inp],historical_sources_read_only=True,excluded_paths='No Eye inputs, scratch/private fixture,881/882results or870generated opened/hashed.'))
 repairs=[dict(issue='Initial boot754 invocation supplied -c as a filename and initial build lacked its task-directory sys.path.',effect='Startup only, before plants; no scientific values existed.',fix='Use a real script path and explicit local import directory.'),dict(issue='macOS /usr/bin/time -l cannot read kern.clockrate inside the sandbox.',effect='Ancillary memory replay exited after producing its first trace; no pilot row changed.',fix='Use os.wait4 on the own serial child for ru_maxrss and compare all32 replay traces exactly.'),dict(issue='One optional filename glob had no matching notes/map names.',effect='No content read and no numerical change.',fix='Use the exact documented data/research-map.json path.')]
 write(D/'REPAIRS.json',dict(value_errors=0,fresh_replacement_draws=0,repairs=repairs))
 checkpoint('science_complete',candidate_label='BLIND',pilot_awake_s=read(D/'PILOT_COMPLETE_CHECKPOINT.json')['awake_s'],main_started=False,rung_started=False)
 note=[]
 note.append('# Language as a hard beam filter — step883, November2,2026\n')
 note.append('The executor’s row-derived candidate label is **BLIND**, for planner review. No readable text appeared on anything other than the planted messages; no unknown plaintext was recovered. The no-search drift pilot failed its predeclared continuation gate, so BM, PIL, calibration, the main unlock curve, wrong-language runs and the fresh/null rung did not start. Their UNLOCK values are **not measured** for both GIBBS and PLAIN, not zero. This result does not measure whether a beam can move the four-unknown-action wall.\n')
 note.append(f'Start **{START.isoformat()}**, deadline **2026-11-02T09:57:03Z**. The pilot checkpoint is **{read(D/"PILOT_COMPLETE_CHECKPOINT.json")["utc"]}**, charging **{read(D/"PILOT_COMPLETE_CHECKPOINT.json")["awake_s"]:.3f}s** from task start, within its40-minute cap. UTC elapsed is conservatively charged as awake on the never-sleeping Mac. All32 true-path child traces were serial, deterministic on replay, and peaked at **{mem["max_child_rss_bytes"]:,} bytes ({mem["max_child_rss_bytes"]/1024**2:.2f}MiB)** resident memory. One controller plus one single-thread child at most; no helper remains running after closeout.\n')
 note.append('## What was measured\n')
 note.append('Eight fresh synthetic plants: two English and two Finnish of each source kind. GIBBS reuses880’s equality-conditioned generator. PLAIN uses consecutive literal public-book text, split into the nine body lengths, with no generated equality structure. Finnish ä/å→a and ö→o, alphabet a–z plus space, A27. Each plant’s source book is excluded from its order-three scoring model. These are procedurally separate generator/scorer roles, not an experimenter-blind pilot. Seeds, books, model provenance and hashes are in `PILOT_INPUTS.json`; all source/input files stayed read-only.\n')
 note.append('At k8/12/16/27 the unmodified PI propagation methods are instrumented to follow truth and emit actual decision queries, domains, prefix lengths and decode-event order. Branch bits are log2of the local PI domain size, summed on that true path. They are not independent entropy or a joint key-space estimate. Per cell,200 nontrue (query,value) choices are sampled with replacement. The chosen action’s affected side is completed uniformly among full legal matchings consistent with the traced commitments and reciprocal domains; all other actions remain true. One wrong local decision can require several entries of its action to differ. This is an optimistic single-fault continuation probe, not an all-unknown solver or a forecast of beam survival. A local choice with no full matching is immediate legality death, without replacement.\n')
 note.append('The separately written full-deck decoder advances each complete counterfactual machine. Lag counts subsequent decoded characters, in round-robin body order from the traced prefixes, until the first illegal read or a floor failure. Language log probabilities reset their three-letter context at each body; first-three scores are uniform. Rolling windows run over the scored decode-event stream and may cross a body boundary without crossing language context. Each tested plant uses the lower1% empirical window-score quantile from the other three same-language plants at the same k, each scored with its own excluded-book model. This is leave-one-plant-out calibration. The observed training tail is about0.96–0.97%, not a population false-rejection guarantee. A true path must pass every window. The 1% criterion is per window, and does not imply99% whole-message survival.\n')
 note.append('## Stage1 gate and lag\n')
 note.append('At k8 all eight plants meet both wrong-branch lag conditions for every window. The gate fails because the true text fails the floor too often: **1/8**, **3/8**, and **4/8** plants pass all conditions for windows32/64/128; a common window needed **6/8**. No window was selected. Censored endings count as surviving; they never count toward dying within200characters.\n')
 note.append('|Plant|Source/language|Unknown letters occurring at k8|Window32: median lag / die≤200 / true pass|Window64|Window128|\n|---|---|---:|---|---|---|')
 for r in rows:
  if r['k']!=8:continue
  cells=[]
  for w in (32,64,128):
   z=r['windows'][str(w)];cells.append(f'{z["median_lag"]:g} / {100*z["died_by200_fraction"]:.1f}% / {"yes" if z["true_pass"] else "no"}')
  note.append(f'|{r["id"]}|{r["kind"]}/{r["language"]}|{r["unknown_occurring"]}|'+ '|'.join(cells)+'|')
 note.append('\nFor every plant/k/window, `PILOT.json` records the exact floor, true-path minimum, number of true windows below it, censored count and separate language/legality deaths. Wrong-branch survival alone did not open the gate. Stage2build, stage3full-path beam fault controls, stage4calibration, stage5main/wrong-language and stage6rung/nulls are **NOT STARTED due to the explicit Stage1 gate**, not incomplete and not null rejections.\n')
 note.append('## Drift curves and occurring unknowns\n')
 note.append('**No tested k stays positive**:0/8plants at each of8,12,16,27. The net curve is observed cumulative language margin minus cumulative PI branch bits. Values can change sign locally. The table below gives median net bits among plants with observable wrong replays at that position; parenthesized counts are supported plants out of four. No margin is imputed after legality death. Late samples are survival-conditioned, may be sparse, and start at different decisions. Thus these are descriptive supported curves, not a positive/negative entropy proof or an early-error search cost estimate. Full1028-position curves and live sample counts are in ignored `generated/curves/`; compact knots are committed in `DRIFT_KNOTS.csv`.\n')
 note.append('|k|Source|True-path branch-bit range|Net at64|Net at128|Net at256|Net at512|Net at768|Net at1027|\n|---:|---|---:|---:|---:|---:|---:|---:|---:|')
 for s in summaries:
  vals=[]
  for pos in (64,128,256,512,768,1027):
   z=s['net_knots'][str(pos)];vals.append('—' if z['median_bits'] is None else f'{z["median_bits"]:.1f} ({z["cases"]})')
  note.append(f'|{s["k"]}|{s["kind"]}|{s["branch_bits_min"]:.1f}–{s["branch_bits_max"]:.1f}|'+ '|'.join(vals)+'|')
 note.append('\n|Plant/source/language|k|Unknown letters occurring|Decisions|Branch bits|Minimum supported net bits|Last supported position / net bits|\n|---|---:|---:|---:|---:|---:|---:|')
 for r in rows:note.append(f'|{r["id"]}/{r["kind"]}/{r["language"]}|{r["k"]}|{r["unknown_occurring"]}|{r["decisions"]}|{r["branch_bits"]:.3f}|{r["net_min"]:.3f}|{r["live_max"]} / {r["net_last"]:.3f}|')
 note.append('\nThe sum is **6,400 sampled wrong decisions** across32cells, plus8,216 planted characters. There is no first failing search k, deepest beam position, characters-right search tally, first/second witness time or true-path beam departure to report: no beam/search arm ran. Every true trace reaches1,027/1,027correct as a supplied-truth pilot check; it is not a recovery result. The wrong-language comparison did not run. All-action nullB runs did not run, and no rejection/readability conclusion is assigned to them.\n')
 note.append('## Independent checks and label rebuild\n')
 note.append('`PHYSICAL_VERIFY.json` checks all eight true texts and their exact physical867re-encryption. A second, independently written decoder using card-position dictionaries, without importing the pilot decoder, replays one sampled wrong machine per plant/k (32cases), verifies every decoded prefix physically re-encrypts, and independently recounts its continuation and legality lag. `RECOUNT.json` rebuilds every pilot row: occurring-letter counts, true-path branch totals, floors via convolution rather than cumulative subtraction, and lag medians by sorting all200saved samples. It rebuilds BLIND once from the serialized rows. There are no BM/PIL cases for the requested per-k/per-arm output recount.\n')
 note.append('Nine saved label-function fixtures exercise all eight final-label branches plus the empty-required-fresh-stage branch. These are final-label function tests only, **not** the nine full scientific beam fault controls from stage3; those remain gated off. The current result is the executor’s candidate; the planner applies the rule after review. No family weights change. The owner98% plus proven-equivalence recovery gate is unchanged and was not run.\n')
 note.append('`REPAIRS.json` records two harmless launcher/import corrections before plants and a blocked ancillary `/usr/bin/time` clockrate read, replaced by `os.wait4` on the own child for memory accounting. All32 replay traces are identical except elapsed seconds. No wrong scientific value was repaired, so no replacement draws were needed.\n')
 note.append('## Choices, remaining distance and unbuilt follow-ups\n')
 note.append('The k ladder,98%and3-of4success standards, and pilot gate thresholds were written after874and880were exposed. The absent-letter tally is post hoc to880. This step’s window-stream convention, conditional wrong-action completion, cross-fit quantile,200draws with replacement and survivor-only margin reporting were explicit operational choices in `PROTOCOL.md` before pilot results; they do not provide a general search theorem. No thresholds were relaxed after grading.\n')
 note.append('**Labels, read bank and cyclic origin remain supplied:471.94nominal bits sit outside this test.** Any successful language filter would also assume ordinary language in a known alphabet, which the eyes do not establish. This synthetic-only pilot supplies no Eye key bits, actual-input run, readable Eye plaintext, cipher-family exclusion, SIGNAL/Tier2promotion or recovery credit. No Eye input was read, hashed or fitted; no private fixture,881/882artifacts,870generated, game/save/login/contact, external post, installation, unrelated-process intervention, power/settings/event logs were accessed. All writes are repository-local.\n')
 note.append('At least three unbuilt follow-ups; none started:\n\n1. Construct and measure a public-source, finite literal key schedule that couples many per-letter actions and reduces independent unknown rules before any renewed solver campaign.\n2. Derive a mechanically testable relation among action rows from the stated encoder law and check it on fresh synthetic plants, without a language beam.\n3. Enumerate joint equivalence classes of several absent/rare-letter actions to distinguish interchangeable key entries from unknown text.\n4. Calibrate whole-path versus per-window language rejection on separate public-book samples as a standalone source-model diagnostic; it does not authorize another solver arm.\n')
 note.append('Per owner direction the current solver line **rests until something shrinks the key**; no further beam/filter arm of this kind starts.\n\nNEXT: Construct a finite public-source key schedule that couples per-letter shuffle rules, and measure how many independent unknown actions it removes on fresh synthetic plants.\n')
 (ROOT/'notes/LANGUAGE_BEAM_20261102.md').write_text('\n'.join(note)+'\n')
 # Lane1fold any pending idea rows, preserving their text and recording pins before deletion.
 pending=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'));fold=[];ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text()
 for p in pending:fold.append(dict(pin=pin(p),text=p.read_text()));old+='\n\n'+p.read_text();p.unlink()
 write(D/'PENDING_FOLD.json',dict(count=len(fold),files=fold))
 lagrows=[r for r in rows if r['k']==8]
 lo=min(r['windows'][str(w)]['median_lag'] for r in lagrows for w in (32,64,128));hi=max(r['windows'][str(w)]['median_lag'] for r in lagrows for w in (32,64,128));die=min(r['windows'][str(w)]['died_by200_fraction'] for r in lagrows for w in (32,64,128))
 summary=f'''## Daily summary — November 2, 2026 (UTC), step883

We tested a language filter on eight artificial messages, using both generated text and literal public-book passages in English and Finnish.
Across 6,400 sampled wrong decisions, the wrong paths usually failed quickly, but short-window language thresholds also discarded too many correct full messages.
At eight unknown rules, only one, three and four of eight plants passed all conditions for windows of 32, 64 and 128 characters, below the required six.
The drift curves never stayed positive at any tested unknown-rule count, so the beam search, comparison arm, wrong-language tests and null rung did not start.
No Eye message was read or fitted, no unknown readable text appeared, and the solver line now rests until a new constraint reduces the key.

<!-- step883 language-beam -->
## Step883 — Hard language filter drift pilot

|Date / Tier / ID|Question and test|Result and evidence|Scope|
|---|---|---|---|
|2026-11-02 / Tier1 /883-drift|Can excluded-book order-three language outpace PI branch bits at k8/12/16/27 on GIBBS and PLAIN?|UNCLEAR for cipher evidence; candidate BLIND;0/8sustained-positive curves at each k;6,400single-wrong-query probes. [Report](LANGUAGE_BEAM_20261102.md).|Synthetic only; true-path decision/one-fault oracle;471.94nominal supplied-frame bits outside test.|
|2026-11-02 / Tier1 /883-lag|Wrong-path delay and1%per-window floors on other same-language plants.|k8median lag{lo:g}–{hi:g}characters, at least{100*die:.1f}%die by200; full gate32/64/128=1/3/4of8<6.|True-text floor survival is the blocker; no threshold relaxed.|
|2026-11-02 / Tier1 /883-verification|Separate decoder, physical re-encryption, serialized numerical/label recount.|8,216true characters plus32wrong-prefix replays;32rows/6,400samples recounted; all32memory traces deterministic.|No BM/PILsearch, unlock, true-beam departure, wrong-language or null stage; those are not rejections.|
|883-U1 / unstarted|Finite public-source key schedule coupling per-letter actions.|UNBUILT; not started.|Single best next agent-only task; key shrink required before another solver arm.|
|883-U2 / unstarted|Mechanical relations among action rows from an explicit encoder.|UNBUILT; not started.|No language beam.|
|883-U3 / unstarted|Joint action-equivalence classes for absent/rare letters.|UNBUILT; not started.|Descriptive identifiability only.|

The ladder,98%/3-of4and gate thresholds are post hoc to exposed874/880; the absent-letter tally is post hoc880. [Compact receipts](../results/language_beam_20261102/REPRODUCE.md). No family weight, Eye fit or owner-gate credit.

'''
 ledger.write_text(summary+old)
 (D/'REPRODUCE.md').write_text('''# Reproduce step883

Use macOS Apple Silicon, clang++, Python3.12 and NumPy. No packages installed. Set numerical library thread counts to1 as `common883.py` does. Absolute interpreter `/Users/vycdev/eyeloop/venv/bin/python`; task-local tmp/cache/generated output. Historical880/874/867files read-only; pins in `INPUT_PINS.json`, public book/model provenance in `PILOT_INPUTS.json`. Do not read Eye inputs or881/882results; do not touch870generated.

From repository root run serially:

```sh
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/key_selected_return_20261031/boot754.py results/language_beam_20261102/build883.py
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/key_selected_return_20261031/boot754.py results/language_beam_20261102/pilot883.py
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/key_selected_return_20261031/boot754.py results/language_beam_20261102/verify883.py
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/key_selected_return_20261031/boot754.py results/language_beam_20261102/recount883.py
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/key_selected_return_20261031/boot754.py results/language_beam_20261102/memory883.py
```

The original absolute start/deadline is retained; a future authorized regeneration needs a fresh time budget. The close script updates the ledger/report and must not be replayed as a numerical regeneration command. Tracer source is derived from unchanged880PI by `build883.py`; binary/source in ignored generated. No BM/PILbinary was built because the pilot gate fails. Decoder and numerical recount are separate scripts. Bulk includes complete source packets, decision traces, counterfactual keys and score arrays, curves and logs. `GENERATED_MANIFEST.json` gives exact hashes/sizes of own generated files; no archives or executables are committed.
''')
 checkpoint('ledger_complete',pending_folded=len(fold),candidate_label='BLIND')
 # Enumerate only this task's owned generated directory, never broad results or scratch.
 files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and p.name not in ('close.log',) and 'manifests' not in p.relative_to(G).parts]
 groups={}
 for item in files:
  group=pathlib.Path(item['path']).relative_to(G.relative_to(ROOT)).parts[0]
  groups.setdefault(group,[]).append(item)
 compact=[]
 for group,items in sorted(groups.items()):
  mp=G/'manifests'/(group+'.json');write(mp,dict(files=items));compact.append(dict(group=group,count=len(items),total_bytes=sum(x['bytes'] for x in items),manifest=pin(mp)))
 write(D/'GENERATED_MANIFEST.json',dict(groups=compact,count=len(files),total_bytes=sum(x['bytes'] for x in files),regeneration='REPRODUCE.md'))
 write(D/'FINAL.json',dict(candidate_label='BLIND',planner_review_required=True,pilot_gate=False,gate_counts=dec['plant_pass_counts_k8'],wrong_samples=6400,true_characters=8216,unknown_readable_outputs=0,BM_unlock=dict(GIBBS=None,PLAIN=None),PIL_unlock=dict(GIBBS=None,PLAIN=None),main_started=False,wrong_language_started=False,null_stage_started=False,owner_recovery_gate_run=False,actual_input_reads=0,post_hoc='k ladder,98%,3/4and pilot thresholds after874/880; absent-letter tally posthoc880; operational pilot choices prospective',max_child_rss_bytes=mem['max_child_rss_bytes']))
 print(canonical(dict(k8_median_lag_range=[lo,hi],k8_min_die200_fraction=die,peak_rss=mem['max_child_rss_bytes'])),flush=True)
if __name__=='__main__':run()
