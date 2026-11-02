"""Compact report, lane1 ledger fold, and owned generated-data manifest."""
from a30_speed942_common import *

def fold():
 path=R/'LEDGER_FOLD.json';rows=read(path)
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  content=p.read_text();rows.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),text=content,folded_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
  ledger=ROOT/'notes/IDEAS.md';ledger.write_text(content.replace('../../results/','../results/').replace('../MARATHON','MARATHON')+'\n\n'+ledger.read_text());p.unlink()
 write(path,rows)

def manifests():
 groups=collections.defaultdict(list)
 for p in sorted(G.rglob('*')):
  if not p.is_file():continue
  rel=p.relative_to(G)
  if rel.parts[0]in ['cache','tmp']:continue
  group='resume_'+rel.parts[1]if rel.parts[0]=='resume_test_final'else'main'
  groups[group].append(dict(path=str(rel),bytes=p.stat().st_size,sha256=sha(p)))
 parts=[]
 for name,files in sorted(groups.items()):
  p=R/f'GENERATED_MANIFEST_{name.upper()}.json';write(p,dict(files=files,files_count=len(files),bytes=sum(x['bytes']for x in files)));parts.append(dict(manifest=p.name,sha256=sha(p),files=len(files),bytes=sum(x['bytes']for x in files)))
 write(R/'GENERATED_MANIFEST.json',dict(root=str(G.relative_to(ROOT)),parts=parts,total_files=sum(x['files']for x in parts),total_bytes=sum(x['bytes']for x in parts),cache_and_tmp_excluded=True))

def report():
 clock('stage5_report_before');fold();a=read(R/'RECOUNT.json');q=read(R/'QUEUE_R2.json');fc=read(R/'FORECAST.json')['forecasts'];pk=read(R/'PACKAGES.json')
 if not any(json.loads(x)['stage']=='delivery_and_metadata_allowance'for x in(R/'MACHINE.jsonl').read_text().splitlines()):charge('delivery_and_metadata_allowance',60,scope='Conservative allowance covers stage0 setup/port metadata, final manifest/recount prose, ledger/map/artifact checks and delivery helpers; no uncharged numerical search')
 clock('stage5_recount_checkpoint',machine_seconds=used());write(R/'CLOSE.json',dict(label=q['label'],awake_seconds=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds(),numerical_machine_seconds=used(),numerical_machine_minutes=used()/60,numerical_workers=1,includes60second_delivery_allowance=True,gate_cases_generated=False,gate_cases_graded=False,eye_inputs_read=False,old_pins_preserved=a['old_pins_preserved']))
 # Correct both meanings of surviving-depth work, using only frozen old histograms.
 survivors=[]
 for x in read(R/'PROFILE.json')['rows']:
  hist={int(k):v for k,v in x['depth_histogram'].items()};work=sum((d+1)*n for d,n in hist.items())
  survivors.append(dict(rule=x['rule'],operation_proxy_on_keys_surviving_depth={str(t):sum((d+1)*n for d,n in hist.items()if d>=t)/work for t in [4,5,6,8,12,20,40,136]},scope='emission/probe operation proxy; not measured CPU attribution'))
 write(R/'PROFILE_SURVIVORS.json',dict(rows=survivors))
 with(R/'PROFILE_SUPPLEMENT.md').open('a')as f:f.write('\nPROFILE_SURVIVORS.json gives the fraction of all emission/probe work spent on keys surviving each cutoff. Frozen PROFILE.json separately gives work occurring after each cutoff. Every historical timed rejection is in body4; no second-body decoding cost occurs in those shards.\n')
 table=['|Rule|Rate speedup|Old gate h|R2 gate h|R2 Eye proxy h|Package|','|---|---:|---:|---:|---:|---|']
 for r in a['rows']:table.append(f"|{r['rule']}|{r['rate_speedup']:.3f}×|{r['old_gate_hours']:.6f}|{r['new_gate_hours']:.6f}|{r['new_eye_hours']:.6f}|{r['package']}|")
 note=f'''# Faster exact A30 legality engine — step942

**{q['label']}. No readable Eye text appeared: no Eye/raw ciphertext was read, searched, hashed or fitted. Only already-graded synthetic Finnish texts were reproduced.**

Start2026-11-02T21:25:08UTC, lane1, initial commit`{read(R/'START.json')['initial_commit']}`.
Hard limits3.5h awake/100numerical machine minutes, one numerical worker.
This Mac never sleeps; elapsed UTC is charged awake. CLOCK.jsonl checks stages,
MACHINE.jsonl charges every build, all prototypes (including discarded versions),
controls, replays, timing and verification. CLOSE.json records{used()/60:.3f}machine
minutes including60seconds of conservative delivery/metadata allowance; closeout
remains inside both caps. All writes/temp/cache/bulk stay in this repository.
No other clone, running940/941paths, live request, other process or settings was touched.

{chr(10).join(table)}

Rate ratios compare final slowest16-shard rates with pinned936/939slowest rates.
Paired original/new engines using the same packet cache independently give
''' + ', '.join(f"{r['rule']}={r['paired_engine_speedup']:.3f}×"for r in a['rows']) + f'''.
Every old workload maximum is unchanged. Gate formula is exactly
`(4 max plant+4 max null)/(slowest rate/1.5)/7200+0.5h`; Eye proxy is939's
`(P+4N)/(slowest rate/1.5)/7200+0.5h`. These are extrapolations, with ideal
future two-worker scaling, not bounds. Initialization and one-time packet
marshalling are separately charged; each search sample includes cache equality
checks and any cold native prefix-index construction. The same cache is used
for the paired old engine. Future rates, label counts and rejection mix can differ.

The six remaining A30 gates fall{a['A30_gate_factor']:.6f}× from
{a['old_A30_gate_hours']:.6f}h to{a['new_A30_gate_hours']:.6f}h. Full original serial
planning allowance, including all six conditional Eye proxies and unchanged
other jobs, falls{a['old_queue_hours']:.6f}h/{a['old_queue_days']:.6f}days to
{a['new_queue_hours']:.6f}h/{a['new_queue_days']:.6f}days. This preserves939's whole
active-job allowance; actual remaining active time is UNKNOWN. The held A27
B2Eye proxy stays held. No other lane's gate, repair or Eye result is regraded.
[QUEUE_R2.md](../results/a30_speed_20261102/QUEUE_R2.md) recommends cheapest A30
gates first after the active job: {', '.join(q['recommended_A30_gate_order'])}.

## Frozen profiling and the exact speed ideas

PROFILE.md/PROFILE.json were frozen before new-engine timings. All historical
sampled failures occur in the first body (body4), averaging4.27–6.13successful
emissions. Detailed rejection depths, surviving-key fractions and operation
fractions are retained; PROFILE_MEASURED.json separates initialization, label
enumeration and enumeration-only/combined wall times. Diagnostic subtraction
is not exact CPU attribution. PROFILE_SURVIVORS.json distinguishes work on keys
surviving a depth from operations after that depth. No sampling profiler or
unmeasured per-body CPU claim is made.

SPEED_PLAN.md freezes four prototypes: lazy prefix pruning, pruning across
all nine bodies, failed-dependency memoization, and predecessor/first-four
caching. Two paired B3 ranges per candidate are retained. Round1's fastest
candidate is2.424×; with an exact packet-array cache, round2 is4.613×.
FAST_LEAF_PROTOTYPE.json explicitly completes first-four caching omitted from
the initial fourth prototype and measures4.104×. That omission and its cost are
preserved, not silently reinterpreted. Alias groups, bitslicing and CDCL/CP
were considered but not used or claimed as timed implementations.

V1 combines partial-decode pruning, cumulative label-count caches and H3 action
signature memoization. Its complete controls pass, but its worst shards bind
useful keyword coordinates too late; only three rules meet1.5×. Keeping old
packages for the other three reduces gates just1.284×. V1_*receipts,
SPEED_PLAN_V1.md, engine_v1.cpp and generated/v1 preserve this completed attempt.
A second plan was frozen BEFORE the second engine's timing or controls.

The final engine decomposes each original half-open rank interval into exact,
disjoint complete nodes of the old stable-keyword trie. Within each node it
binds a keyword coordinate only when a reader needs it; all compatible values
are enumerated. Strict increases at column-ID descents are included, so tied
words and all original keys remain. An illegal reader rejects only when all
consulted action entries are bound; UNKNOWN never rejects. Nine reset bodies
are a conjunction. Entire completed nodes receive their original exact DP
coverage; partly explored nodes cannot count as complete after a cap. The
partition by unbound coordinate values is disjoint and exhaustive, proving
accepted-key/text set identity; output order and internal counters may differ.
New depth histograms count actual partial-decoder calls, not one rejection
per nominal skipped key; logical coverage is reported separately.

H3 actions factor through six residues (mod3,3,3,4,4,4), exactly1728signatures
at a fixed route/affine label. The engine memoizes deterministic decoding for
these signatures, then enumerates EVERY original stable-order keyword in each
legal preimage, emitting its unchanged text. This is function memoization,
not an asserted group action or alias-orbit quotient. No alias is dropped.
Label-count caches invalidate on every fixed-symbol/domain/label change;
the Python packet cache retains an equality snapshot and invalidates on mutation.

## Exact controls and engineering replays

ENGINE_EQUIVALENCE.json is PASS for all six rules. Final controls compare
{a['finite_tuples']}exhaustive reduced tuples (384/rule) with BOTH the old engine
and a brute physical decoder; all18planted faults are caught (wrong reader,
dropped completion, off-by-one naming). Three rank partitions agree. The
{a['random_expansions']}random full-width expansions match independently authored
physical actions, encryption and decoding of all1027characters each. All new
random seeds lie in942000000..942999999.

The final engine repeats all{a['pilot_replays']}already-graded936/939primary/growth
engineering cases: {a['pilot_keys']}accepted key records, including H3's129and60
plant aliases, identical keys AND full texts, zero null keys, with
{a['pilot_characters_reencrypted']}characters independently re-encrypted. It covers
{a['pilot_logical_words']:,}logical candidate words. No new scientific result,
blindness claim or owner-gate credit is assigned. A metadata adapter initially
assumed936's scalar supplied-symbol count was a939dictionary; it stopped
before any936solve. HARNESS_CORRECTIONS.json records the fix; all prior work
and time were retained. No exactness argument was contradicted.

RANK_WINDOWS.json adds96full-width windows around random planted keys, including
arbitrary strict descents and interval boundaries. An independent stars-and-bars
formula locates the ranks; old/new accepted sets and planted-key presence agree.
The final{a['total_shards']}original full-width timing shards cover
{a['timed_words']:,}words at one worker, same packets/hashes/ranges as936/939;
paired old/new accepted sets also agree. RECOUNT.json independently reconstructs
every summary-table value, queue totals and retained pins without importing
the search engine. All{a['old_pins_preserved']}original source/result pins remain exact.

## R2 handoff and limits

All six rules are R2_READY; none keeps its old package. GATE_CONFIG_<RULE>.json
is byte-identical to its original936/939configuration: acceptance, framing,
books/hashes, frozen seeds, null types, eight-output seal,44hcap and owner
98%plus certified-equivalence rule are unchanged. Preserving those old future
seed values is metadata copying; no case was generated with them here.
Copied framing/source functions are AST-identical, and BOTH historical
structural-null trial schedules are retained. Only engine/runtime paths and pins
change. Each GATE_A30_LEGAL_<RULE>_R2.md and EYE_RUN_A30_LEGAL_<RULE>_R2.md cites
the exactness receipt. The future long-job program and independent collector
are a30_speed942_longjob.py and a30_speed942_jobcollect.py; REQUEST_DRAFT_*_R2.json
exists only in this results directory and is NOT submitted. Runtime package
aliases retain the old checkpoint filename contract without editing old packages.

Six own-child SIGTERM/resume tests preserve one durable chunk/rule, finish all
384chunks/rule, and match uninterrupted accepted sets and independent collection.
Future helper binaries build and all six known-key counter encodings agree.
Failed-gate barriers stop before opening even a synthetic parent marker. These
are TEST_ONLY controls, not gate generation or grading. A completed independent
passing gate remains necessary before its single conditional null-first Eye run.

Allowed long-job status/log reads show only `small_key_gate` running and no A30
H3 request/run at both checks. H3 is therefore eligible for this unsubmitted R2
handoff. The allowed status interface exposes no separate queued-request audit;
no live request file or other clone was inspected or written. Lane3 must retain
936if a request was independently submitted before it adopts this handoff.

Stage0folded940's pending report with its original SCREEN_TOO_WEAK/owner-stop
limits; final pending folds, if any, are in LEDGER_FOLD.json. No940/941owned
script/result was read or modified. AGENTS.md receives no new section. Original
historical and frozen receipts remain untouched. No private fixture/historical
Eye answer, game/save/login, download/install, contact/external research post,
other-process intervention or system/power/event-log change occurred. Bulk,
temp and cache writes are repository-local. No readable Eye text, new cipher
SIGNAL, actual-input fit or Tier2 promotion occurred.

NEXT: Lane3 runs the frozen A30 H3 R2 gate after the active long job, then follows the cheapest-first R2 gate queue.
'''
 (ROOT/'notes/A30_SPEED_20261102.md').write_text(note)
 summary=f'''<!-- step942 a30-speed -->
## Daily summary — November 2, 2026 (UTC), step942

We built a faster Finnish decoder that keeps exactly the same legal keys and texts as the earlier programs.
All six rules passed the physical checks and repeated all 26 already graded practice cases without a changed answer.
The six planned recovery tests now total {a['new_A30_gate_hours']:.2f} hours instead of {a['old_A30_gate_hours']:.2f} hours, and the full conditional queue falls from {a['old_queue_hours']:.2f} to {a['new_queue_hours']:.2f} hours.
All six replacement packages are frozen drafts, and no recovery test or Eye search was started.
No Eye text was read or recovered, and the other lane's pending report was folded with its original limits.

## Step942 — faster exact A30 legality engine

|Date / Tier / ID|Hypothesis and test|Result|Scope|
|---|---|---|---|
|2026-11-02 / Tier1 /942-engine|Reader-driven binding inside original exact rank subtrees; H3 action-signature memo; no language or EQ pruning.|PASS:{a['finite_tuples']}finite tuples,{a['random_expansions']}full-width expansions,96independent-rank windows,18caught faults;{a['pilot_replays']}old pilot replays/{a['pilot_keys']}identical key records.|[Report](A30_SPEED_20261102.md); no new gate cases or owner-gate credit.|
'''
 for r in a['rows']:summary+=f"|2026-11-02 / Tier1 /942-{r['rule']}|Same16full-width shards, packets and rank ranges as936/939, one worker.|R2_READY;{r['rate_speedup']:.3f}×slowest-rate speedup;gate{r['old_gate_hours']:.6f}→{r['new_gate_hours']:.6f}h.|Every old accepted key/text retained;44hfuture cap/acceptance/books/seeds/nulls unchanged; draft only.|\n"
 summary+=f'''|2026-11-02 / Tier1 /942-queue|Recount unchanged forecast formula and939Eye proxy; all six eligible rules replaced.|SPEEDUP_READY:{a['A30_gate_factor']:.3f}×lower A30 gate sum;full queue{a['old_queue_hours']:.6f}→{a['new_queue_hours']:.6f}h ({a['old_queue_days']:.3f}→{a['new_queue_days']:.3f}days).|Extrapolation, not bound or live ETA; other A27jobs/holds unchanged.|
|2026-11-02 / Tier1 /942-checks|Own-child kill/resume, port identity and failed-gate read barriers; original pins.|6/6resume tests;{a['old_pins_preserved']}old pins exact; all configs byte-identical; no Eye input read/hash/fit.|{used()/60:.3f}machine minutes including60sallowance; original936H3request not shown by allowed status/log.|
|942-U1 / unstarted|Lane3runs frozen A30 H3 R2 gate after active job, then cheapest-first A30gates.|UNSTARTED; no request submitted.|Single next agent-only task; independent passing gate still required before any Eye run.|

<!-- /step942 a30-speed -->

'''
 ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text();marker='<!-- step942 a30-speed -->'
 if marker in text:text=text[text.index('<!-- /step942 a30-speed -->')+len('<!-- /step942 a30-speed -->'):].lstrip()
 ledger.write_text(summary+text)
 (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** Step942 replaces the six Finnish A30 legality engines with output-identical faster searches.

All 2,304 reduced tuples, 96 full-width expansions, 96 rank windows and 26 already-graded practice cases pass. Reader-driven keyword binding, exact rank-subtree pruning and H3 action-signature memoization retain every legal key and full text. All six rules have unsubmitted R2 packages; acceptance, books, seeds, nulls and 44-hour future caps are unchanged. No full gate or Eye run occurred.

The six A30 gates fall {a['old_A30_gate_hours']:.2f}→{a['new_A30_gate_hours']:.2f} h ({a['A30_gate_factor']:.2f}×). The full conditional queue falls {a['old_queue_hours']:.2f}→{a['new_queue_hours']:.2f} h ({a['new_queue_days']:.2f}days), retaining other A27 jobs and holds. These are extrapolations; active remaining time is unknown. [Report](notes/A30_SPEED_20261102.md), [queue](results/a30_speed_20261102/QUEUE_R2.md), [ledger](notes/IDEAS.md), [research map](research-map.html).

NEXT: Lane3 runs the frozen A30 H3 R2 gate after the active job, then the remaining A30 gates cheapest first.
''')
 manifests();clock('stage5_report_checkpoint',machine_seconds=used())
if __name__=='__main__':report()
