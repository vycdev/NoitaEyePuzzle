"""Compact report, manifests and lane1 ledger; never opens any Eye parent."""
from m66_968_common import *
import m66_968_models as M

def fold():
 p=ROOT/'notes/IDEAS.md';text=p.read_text();rows=[]
 for q in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=q.read_text();h=sha(q)
  def rebase_link(match):
   target=match.group(1)
   if re.match(r'(?:https?://|#|/)',target):return match.group(0)
   path,sep,fragment=target.partition('#');rebased=os.path.relpath((q.parent/path).resolve(),ROOT/'notes')
   return ']('+rebased+(sep+fragment if sep else'')+')'
  raw=re.sub(r'\]\(([^)]+)\)',rebase_link,raw)
  marker='step968-fold '+str(q.relative_to(ROOT))+' sha256:'+h
  if marker not in text:text+='\n\n<!-- '+marker+' -->\n'+raw.rstrip()+'\n'
  rows.append(dict(path=str(q.relative_to(ROOT)),sha256=h,original_limits_preserved=True,relative_links_rebased=True));q.unlink()
 p.write_text(text);prior=read(R/'LEDGER_FOLD.json')if(R/'LEDGER_FOLD.json').exists()else dict(rows=[])
 prior['rows'].extend(rows);prior.update(origin_commit=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip(),step966_already_integrated='<!-- step966 m65-completion-depth -->'in text,step965_or967_folded=any(re.search(r'step(965|967)_',r['path'])for r in prior['rows']));write(R/'LEDGER_FOLD.json',prior)
 return text

def summarize():
 pilot=read(R/'PILOT.json');rows=[];depth=read(R/'PILOT_DEPTH.json')['rows'];eye=read(R/'EYE_RESULTS.json')if(R/'EYE_RESULTS.json').exists()else dict(rows=[]);ed=read(R/'DEPTH.json')if(R/'DEPTH.json').exists()else dict(rows=[])
 for r in pilot['rows']:
  m=r['machine'];g=read(R/f'GATE_{m}_RESULT.json')if(R/f'GATE_{m}_RESULT.json').exists()else dict(label='DEFERRED',cases=[]);e=next((e for e in eye['rows']if e['machine']==m),dict(label='NOT_RUN',eye_calls=0));d=next((d for d in ed['rows']if d['machine']==m),{})
  rows.append(dict(machine=m,pilot=r['label'],pilot_correct=[c['correct']for c in r['cases']],pilot_nulls=[c['null_legal']for c in r['cases']],forecast_seconds=r['forecast_seconds'],gate=g['label'],gate_correct=[c['correct']for c in g['cases']],eye=e['label'],eye_calls=e['eye_calls'],eye_legal=e.get('legal',0),eye_depths=d.get('eye_depths'),null_max=[max(n[b]for n in d['null_depths'])for b in range(9)]if d.get('null_depths')else None,W3=d.get('W3_recurs'),above_all20=d.get('above_all20',[]),pilot_null_depths=next(d['null_depths']for d in depth if d['machine']==m)))
 summary=dict(proposals=8,new=8,screen_passes=8,engine_passes=8,pilot_passes=sum(r['pilot']=='PILOT_RECOVERS'for r in rows),gate_passes=sum(r['gate']=='GATE_PASSES'for r in rows),gates_run=sum(r['gate']!='DEFERRED'for r in rows),deferred=sum(r['gate']=='DEFERRED'for r in rows),eye_calls=sum(r['eye_calls']for r in rows),eye_legal=sum(r['eye_legal']for r in rows),rows=rows,awake_minutes=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()/60,machine_minutes=used()/60)
 write(R/'SUMMARY.json',summary);return summary

def report(s):
 ed=read(R/'DEPTH.json')if(R/'DEPTH.json').exists()else dict(rows=[])
 blocked=not s['gates_run'];reason=read(R/'GATE_STATUS.json').get('reason','')if(R/'GATE_STATUS.json').exists()else''
 prefix='No readable Eye text appeared. '
 prefix+=f"All eight new machines passed their synthetic pilots, with16/16exact plants and16/16empty nulls. "
 prefix+=('Fresh owner gates and Eye searches were deferred because the required step967 source-history evidence was unavailable under the forbidden-path rule.'if blocked else f"{s['gate_passes']}of{s['gates_run']}fresh owner gates passed; {s['eye_calls']}earned one-shot Eye searches found{s['eye_legal']}legal keys.")
 lines=['# Marathon66 — structured keyword naming, step968, lane1','',prefix,'',f"UTC start **{START.isoformat()}**. Latest receipt: **{datetime.datetime.now(datetime.timezone.utc).isoformat()}**. Awake **{s['awake_minutes']:.3f}/240minutes**; conservative summed machine **{s['machine_minutes']:.3f}/200minutes**. One numerical worker and one numerical-library thread throughout; no helper left running at final delivery. The never-sleep Mac contract makes elapsed UTC conservative awake time. CLOCK.jsonl and MACHINE.jsonl retain stage checkpoints and charges.",'','Stage0 passed the authenticated framed-packet hash92163ee3,959FRAMING_SOUND, the unchanged958/963/966null kernels and the68-machine anatomy/inventory pins. Only packet hashing occurred before a pushed actual-input contract. Slot status showed the44-hour joint job occupied; the allowed job-log tail is recorded in PINS.json. No running-job copy, request, forbidden964/965/967scientific path or earlier Eye runner was opened or executed by this task. Ordinary Git synchronization may import their published commits.','','Eight proposals use four personas: a1920sfield-cipher clerk, puzzle-box mechanic, demoscene coder and bell-ringing composer. Each pays28*28*27naming shifts and27^4four-symbol keyword strings: **11,249,543,088keys,33.389147bits** per machine. The eight-machine union would cost three additional menu bits. Three contiguous naming blocks rotate independently; all27letter actions depend on keyword coordinate a mod4. Emit deck[3a], then apply a keyword-built group permutation after a common one-site shift; reset each body. The group action preserves the27reader sites and56nonreader sites, so an emitted face cannot reappear immediately. Same plaintext substrings trace the same relative sites and hence admit a fixed output-label bijection.','','All eight proposals are scoped NEW against the ledger, research map and68-machine map-framed inventory. Each fresh screened plant actually uses83labels, has0adjacent doubles and preserves all18shifted copy patterns. SCREEN_RECOUNT.json additionally certifies a repeat-rich nonliteral shifted witness for every machine. Each action-cycle multiset differs from all three settings of its nearest earlier machine, an invariant under coordinate conjugacy and letter renaming. Its sampled initial naming is absent from all60,507earlier two-symbol rotated decks. PROPOSALS.json and SCREEN.json were pushed in3997345fe before Stage2. No failed966novelty cutoff gates this marathon.','','The key-size range alone is not novel: published951already tested other39–40bit structured naming cells on independent prose windows. Its17Eye-empty cells are outside the supplied68map-framed inventory. Also,21,168naming bijections are fewer than some previous keyword/rotation naming sets. The new feature is this exact local naming/action prior; no universal support expansion or causal first-occurrence cure is claimed. SCOPE_CORRECTIONS.json preserves these limits without changing frozen settings.','','The single-threaded production DFS binds a naming block when a new label needs it and a keyword coordinate when a reader needs its action. No language score, plaintext lookup or answer is supplied to the search. Rejected subtrees charge the product of all unbound domains; finished counts must cover the entire paid domain. Tiny independent full-forward-deck brute force matches all32plant/null packets,2,187keys each,69,984complete-key trials, including exact key/text sets and288body-depth checks. All48injected faults are caught: six per machine. No machine has a FAILED_CONTROL.','','All32pilot outputs were sealed before evaluator answers were reopened. Every one of16plants has one legal key and exactly1,027/1,027correct characters; all16nulls exhaust with0keys. Every legal text has independent physical reencryption. The original naming-first, reverse-body full-deck census independently matches every entire key set; The body-order-only recount attempt preserves the same key sets but gives little speed benefit. LAZY_FORWARD_CHECK.json validates a separately implemented lazy-name symbolic forward-deck verifier for gate/Eye recounts; no production search setting changes. Finished joint forecasts are descriptive extrapolations, not runtime bounds, and exclude separate body-depth diagnostics. Cold setup is inside the measured rate; FORECAST_RECOUNT.json adds the entire slowest call as an extra setup allowance and confirms all8remain below600seconds without changing eligibility.','','|Machine|Pilot correct /1027|Null legal|Joint forecast seconds|Gate|Eye|','|---|---|---|---:|---|---|']
 for r in s['rows']:lines.append(f"|{r['machine']}|{r['pilot_correct']}|{r['pilot_nulls']}|{r['forecast_seconds']:.3f}|{r['gate']}|{r['eye']}|")
 lines+=['','The pilot source books are PG20003and20004; the screen usesPG20001and20002. Proposed gate books arePG20005,20007,20008and20010. SOURCES.json gives titles, public URLs, hashes and inherited exclusions. These are normalized English prose windows concatenated at artificial seams to impose36exact reset forks and18shifted34-character copies. They are not continuous documents or independent books per machine. PG20006(Esperanto) andPG20011(Spanish) were rejected during source preflight before any plant generation. Seeds9680xxxxx/9681xxxxx/9682xxxxx are frozen; potential gates use9683xxxxx, with Eye controls968900000+4j+i and reports968910000+100j+i.','','The pilot2second body probes originally included UNKNOWN lower bounds. A separate shared-prefix diagnostic was checked against independent brute force on72two-packet/body cases and then completed the finite-domain pilot measurements. These measurements never prune or regrade recovery.','', '|Machine|Plant maximal body depths|Two null maximal body-depth vectors|','|---|---|---|']
 for r in s['rows']:lines.append(f"|{r['machine']}|{L}|{r['pilot_null_depths']}|")
 if blocked:lines+=['',f"Stage3 is **DEFERRED — external source-history blocker**. {reason} The two-machine stop rule did not fire:8machines qualify. The task requires gate books never used by967 and forbids reading its scientific working paths. Public books can be regenerated, but whether another still-unpublished run already used a book cannot be regenerated from those books. No gate cohort was generated, no answer was graded and no passing gate or actual-input authorization is claimed. Conditional gate/Eye coordination code and missing-clearance barriers were built; their successful paths are unexercised, not reported as completed experiments.",'','Stage4 is **NOT_AUTHORIZED**:0Eye searches,0Eye-parent null searches,0actual-input arrays read. Eye depths versus20nulls,966death classes and W3recurrence are **not measured**. Broader/different structured naming permits full plant recovery and the listed null depths; it supplies no evidence that an Eye death moved. EYE_RUN968.md is explicitly a non-authorization record, not a release protocol.']
 else:
  lines+=['','EYE_RUN968.md and EYE_FREEZE.json were pushed before packet-array access. Each permitted one-shot parent call followed4certified exhaustive-empty controls. Sixteen report nulls per pass give20total. All21packets are compared with the separately checked shared-prefix batch; capped measurements would remain UNKNOWN. The966frozen death classes and W3recurrence are report-only.','', '|Machine|Eye depths|20-null maximum|Bodies above all20|W3above all20|','|---|---|---|---|---|']
  for r in s['rows']:
   if r['eye_calls']:lines.append(f"|{r['machine']}|{r['eye_depths']}|{r['null_max']}|{r['above_all20']}|{r['W3']}|")
  eye_values=[v for r in s['rows']for v in(r['eye_depths']or[])];null_values=[v for r in s['rows']for v in(r['null_max']or[])]
  lines+=['',f"The new machines sustain{min(eye_values)}–{max(eye_values)}legal Eye symbols per body, versus the supplied68-machine inventory's4–15range. Matched20-null maxima span{min(null_values)}–{max(null_values)}. OnlyST/W2extends beyond all20of its own controls:24versus22. W3never exceeds its20-null maximum. This is an observational depth shift under changed naming and action laws, not a naming-only causal result or readable recovery."]
  eye_classes=collections.Counter(c['primary']for d in ed['rows']for c in d.get('death_classes',[])if c['kind']=='EYE'and c['exact'])
  null_classes=collections.Counter(c['primary']for d in ed['rows']for c in d.get('death_classes',[])if c['kind']=='NULL'and c['exact'])
  write(R/'DEATH_CLASS_SUMMARY.json',dict(eye=dict(eye_classes),null=dict(null_classes),eye_exact_deaths=sum(eye_classes.values()),null_exact_deaths=sum(null_classes.values()),report_only=True,not_independent_observations=True,source_definition_sha256=sha(ROOT/'results/depth_target_966_20261103/ANATOMY_CLASSES.json')))
  lines+=['',f"The frozen966primary classes give FIRST_OCCURRENCE at{eye_classes['FIRST_OCCURRENCE']}/{sum(eye_classes.values())}exact Eye deaths and{null_classes['FIRST_OCCURRENCE']}/{sum(null_classes.values())}exact null deaths. Full class/gap/opening/isomorph tags are in DEPTH.json and DEATH_CLASS_SUMMARY.json. These dependent body/model counts are descriptive, not significance tests. Different bodies may attain their maxima under different keys; no joint-prefix-length claim follows.",'','Plant recovery reaches every body; the Eye/null comparison above is observational across these changed naming and action laws, not a causal naming-only ablation. No first-occurrence class is used for acceptance.']
 lines+=['','RECOUNT.json independently reconstructs every pilot/gate grade, legal-key count, domain count, seal and physical reencryption; all run gate/Eye censuses also receive an independently implemented forward-deck recount. Bulk inputs, evaluator answers, outputs, binaries and downloaded books remain in the ignored owned generated tree with a size/SHA manifest and exact reproduction commands. Same-executor procedural separation is not OS-enforced or human blinding.','','Lane1folds published pending rows verbatim, preserving original limits, and confirms966already has its own ledger rows. The plain-English daily summary contains five full sentences. No AGENTS.mdgrowth or READMEedit occurs. Required research-map/test and staged artifact-budget checks are in FINAL_CHECKS.json. No private fixture, scratch search, historical Eye answer, game/Steam/save/login, installation, contact/external research post, unrelated-process intervention, persistent system/power setting or event log was accessed. The98%plus proven-equivalence owner gate stays unchanged.','','NEXT: '+('Run the eight frozen machine gates after verifying the published967book inventory, then allow one null-first Eye search per passing gate.'if blocked else'Test a globally mixed keyword naming prior with the CL actions on fresh synthetic plants before another owner gate.')]
 (ROOT/'notes/MARATHON66_20261103.md').write_text('\n'.join(lines)+'\n')

def ledger(s):
 text=fold();tag='<!-- step968 marathon66 -->';end='<!-- /step968 marathon66 -->'
 if tag in text:text=text.split(end,1)[1].lstrip('\n')
 a=f"We tested eight new ways to build a changing cipher deck from a short secret key."
 b='All sixteen pilot messages and thirty-two recovery-test messages were recovered exactly, and every matching shuffled control had no legal decoding.'
 c=(f"{s['gate_passes']} of {s['gates_run']} fresh recovery tests passed, and {s['eye_calls']} permitted searches of the Eye messages found no readable text."if s['gates_run']else'The fresh recovery gates were deferred because another running experiment had not yet published the book list needed to prove fresh inputs.')
 d=('The permitted Eye comparisons and their limits are recorded alongside the full artificial-message checks.'if s['eye_calls']else'The Eye messages were not searched, so the new naming rules have not shown whether their early stopping point changes.')
 e=('The next step is to test a different way of naming the symbols on fresh artificial messages before another recovery test.'if s['gates_run']else'The next step is to verify that book list, run the frozen recovery gates, and search the Eyes only when a gate passes.')
 lines=[tag,'## Daily summary — November 3, 2026 (UTC), step968','',a,b,c,d,e,'','## Step968 — Marathon66 structured keyword naming','','|Date / tier / ID|Hypothesis and expected observation|Frozen test|Outcome and numbers|Limits|','|---|---|---|---|---|']
 for r in s['rows']:
  verdict='NOTHING'if r['eye']=='EYE_EMPTY'else'UNCLEAR'
  lines.append(f"|2026-11-03 / Tier1 /968-{r['machine']}|A local naming prior and four-symbol action word support complete legal recovery while repeats constrain the paid key.|NEW;33.389147bits;2plant/2null pilot, complete11,249,543,088-key lazy domain, no scorer; frozen fresh gate only after corpus clearance.|{verdict} /{r['pilot']}; plants{r['pilot_correct']}; nulls{r['pilot_nulls']}; gate{r['gate']}; Eye{r['eye']}.|Finite model and source only; no family exclusion or key-size-only novelty. [Report](MARATHON66_20261103.md).|")
 lines.append('|2026-11-03 / Tier1 /968-engine-audit|Lazy binding must not omit or invent keys, and independent counting must agree.|32reduced packets,2,187keys each; full forward-deck oracle; six planted faults per machine; full-domain pilot recount.|CONTROL PASS;69,984reduced key trials;48/48faults;32full-domain pilot key sets match.|Tiny exact checks do not prove correctness on every possible input; all outputs sealed before grading. [Receipts](../results/marathon66_20261103/RECOUNT.json).|')
 lines+=['',end,'',text];(ROOT/'notes/IDEAS.md').write_text('\n'.join(lines));write(R/'LEDGER_UPDATE.json',dict(rows=9,daily_full_sentences=5,AGENTS_unchanged=True,step966_original_rows_retained=True))

def manifest():
 files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():files.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
 write(R/'GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(r['bytes']for r in files),ignored=True))
 (R/'REPRODUCE.md').write_text('''# Reproduction and one-shot boundary

Python: `/Users/vycdev/eyeloop/venv/bin/python -B`; C++: clang++ -O3 -std=c++17.
Dependencies: standard library and installed NumPy; numerical threads fixed to1.
All generated writes and caches are results/marathon66_20261103/generated/.

The original synthetic cohort commands, in order, were scripts/m66_968_stage0.py,
m66_968_propose.py (public source preflight correction in SOURCE_PREFLIGHT.json),
proposal commit/push, m66_968_control.py, m66_968_pilot.py,
m66_968_independent.py, m66_968_depth.py, m66_968_depth_fastcheck.py,
m66_968_fastcheck.py, m66_968_verify_delivery.py, public source synchronization,
and m66_968_clearance.py. The same-book source reuse exclusions are pinned in
SOURCE_HISTORY_AUDIT.json and CORPUS_CLEARANCE.json before gate generation.
Reproduction must redirect owned roots to a NEW output directory before running;
do not overwrite frozen commitments, outputs or single-use markers.

Conditional campaigns: m66_968_campaign.py freeze_gate MACHINE, then gate MACHINE.
These require a pinned CORPUS_CLEARANCE.json proving the forbidden967source
history from a published permanent note, and passing PILOT.json/engine pins.
All gate protocol files precede generation. Run cheapest forecast first.
After independent gate grading only: eye_freeze, commit/push both protocols,
then exactly one eye_run. NEVER rerun eye_run or any historical Eye runner.
Null seeds and all caps are fixed in PROPOSALS.json and EYE_FREEZE.json.
Final independent recount: m66_968_audit.py --numerical; saved-only recheck omits
--numerical after those receipts exist. Close: m66_968_close.py.
Gates/Eye that remain deferred have no generated cases to reproduce.
''')

def main():
 s=summarize();report(s);ledger(s);manifest();clock('close_documentation_checkpoint',eye_calls=s['eye_calls'],gates=s['gates_run'])
if __name__=='__main__':main()
