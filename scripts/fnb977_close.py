"""Compact receipts, bounded width pricing, lane1 ledger/map closeout."""
from fnb977_common import *
import csv,collections,statistics
NEXT='Propagate all 151 opening letters exactly before language-beam truncation, then measure truth retention on fresh synthetic free-naming keys.'
def event_info(ct,event):
 if not event:return None
 events=[(b,t)for t in range(max(map(len,ct)))for b,row in enumerate(ct)if t<len(row)];b,t=events[event-1];c=ct[b][t];first=all(ct[x][y]!=c for x,y in events[:event-1]);return dict(event=event,body=b,position=t,label=c,first_occurrence_label=first)
def main():
 checkpoint('stage5_close_before');rows=read(R/'PILOT_ROWS.json');cells=read(R/'CELL_TABLE.json');control=read(R/'CONTROLS.json');recount=read(R/'RECOUNT.json')
 assert len(rows)==288 and not any(r['full_legal']for r in rows) and all(c['label']=='BEAM_WEAK'for c in cells['cells']),'Conditional gate/loose branches must be handled before this weak-line closeout'
 assert recount['label']=='RECOUNT_PASS'and read(R/'RANK_CHECK.json')['label']=='PASS'and read(R/'H_BOOK_LEAK_CHECK.json')['label']=='PASS'
 diag=[]
 for r in rows:
  if r['kind']!='plant':continue
  st=r['stats'];ct=read(OG/f"inputs/{r['plant']}.json")['ciphertext']
  diag.append(dict(plant=r['plant'],rule=r['rule'],A=r['A'],B=r['B'],rung=r['rung'],status=r['status'],key_path=event_info(ct,st['truth_exit_event']),key_rank_lower_bound=st['truth_candidate_rank']or None,text_path=event_info(ct,st['truth_text_exit_event']),text_rank_lower_bound=st['truth_text_candidate_rank']or None,deepest_completed_events=st['deepest_events']))
 write(R/'TRUTH_DEPARTURES.json',dict(rows=diag,indices='event1-based; body/position0-based',rank='B+1 is a lower bound when the streamed frontier stops before visiting truth; not an exhaustive global language rank. Key path additionally matches planted canonical action digits and naming; text path matches plaintext only. Neither flag participates in ranking.'))
 with(R/'TRUTH_DEPARTURES.csv').open('w',newline='')as out:
  fields=['plant','A','B','rung','status','key_event','key_body','key_position','key_first_label','key_rank_lower_bound','text_event','text_body','text_position','text_first_label','text_rank_lower_bound'];writer=csv.DictWriter(out,fieldnames=fields);writer.writeheader()
  for d in diag:
   k=d['key_path']or{};p=d['text_path']or{};writer.writerow(dict(plant=d['plant'],A=d['A'],B=d['B'],rung=d['rung'],status=d['status'],key_event=k.get('event'),key_body=k.get('body'),key_position=k.get('position'),key_first_label=k.get('first_occurrence_label'),key_rank_lower_bound=d['key_rank_lower_bound'],text_event=p.get('event'),text_body=p.get('body'),text_position=p.get('position'),text_first_label=p.get('first_occurrence_label'),text_rank_lower_bound=d['text_rank_lower_bound']))
 wide=[r for r in rows if r['B']==16384];widetruth=[d for d in diag if d['B']==16384]
 price=dict(required_successful_width='UNKNOWN: the pilot observes only first departure lower bounds, not ranks of all unvisited prefixes.',recorded_frontier_lower_bound=16385,conditional_scope='More than16384 of the same first-loss candidate frontier would be required to retain its planted path under this ordering. This is not a universal monotonic-width or eventual-recovery guarantee.',proposed_width=262144,scale_from_widest=16,per_call_cap_if_linearly_scaled_seconds=128,wide144_calls_measured_seconds=sum(r['charged_seconds']for r in wide),proposed144_calls_linear_machine_minutes=16*sum(r['charged_seconds']for r in wide)/60,pilot_machine_limit_minutes=50,one_state_array_payload_bytes=1116,proposed_two_beam_payload_MiB=2*1116*262144/2**20,extra_choice_array_estimate_MiB_atA30=30*16*262144/2**20,limits='Linear time scaling is a planning illustration, not a measured bound; physical tracing, sorting, cache and language separation can scale differently. Memory figures omit hashes, score fields, allocator/caches and model. No larger-width call was run.',decision='STOP_MAIN_LINE:12/12BEAM_WEAK. Prefer exact full-crib propagation before any future widening. Repeated-passage tie NEXT from973 held low: its ties bite late, and its current predicate also loses true pairs.')
 write(R/'WIDTH_PRICE.json',price)
 write(R/'STAGE_STATUS.json',dict(stage0='COMPLETE',stage1='CONTROLS_PASS',stage2='COMPLETE;12BEAM_WEAK',stage3='NOT_ELIGIBLE:zeroBEAM_0XorBEAM_1Xcells; no fresh owner gate and no1x-only draft required.',stage4='NOT_ELIGIBLE:no passed gate; zero Eye access, hash, fitting, parent null calls, freezes or authorization spent.',stage5='RECOUNT_PASS',readable_recovered=False,owner_rule='98% plus certified ciphertext equivalence, unchanged; truth-forced controls earn no recovery credit.',main_line_stopped=True,new1332=True,held_low='973 NEXT: pure repeated-passage ties; late constraints cannot repair early beam loss.',next=NEXT))
 write(R/'FOLD_CLOSE.json',fold())
 # Conservative reserve covers initial failed metadata probes, provenance-only
 # scripts, manifests, map/artifact/Git housekeeping, and this close controller.
 charge('administration_and_delivery_conservative_reserve',120)
 now=checkpoint('stage5_documentation_checkpoint')
 # All timestamps on the supplied never-sleep Mac are conservatively awake.
 clocks=[json.loads(s)for s in(R/'CLOCK.jsonl').read_text().splitlines()];gaps=[(datetime.datetime.fromisoformat(b['utc'])-datetime.datetime.fromisoformat(a['utc'])).total_seconds()for a,b in zip(clocks,clocks[1:])]
 write(R/'RESOURCE_SUMMARY.json',dict(start_utc=START.isoformat(),checkpoint_utc=now['utc'],awake_seconds=now['awake_seconds'],charged_machine_seconds=machine(),pilot_machine_seconds=cells['pilot_machine_seconds'],workers=1,numerical_threads=1,long_job_untouched=True,max_checkpoint_gap_seconds=max(gaps),unexplained_long_gap_detected=bool(max(gaps)>600),clock_basis='UTC elapsed conservatively equals awake under never-sleep Mac contract; no system power/event-log access.',machine_basis='Serial own-stage elapsed charges, plus10s failed-control allowance and120s administration/delivery reserve. No overlapping numerical worker.'))
 def span(ds,rung,which):
  vals=[d[which]['position']for d in ds if d['rung']==rung and d[which]];return f'{min(vals)}–{max(vals)}'if vals else'not observed'
 key0=span(widetruth,'0x','key_path');key1=span(widetruth,'1x','key_path');text0=span(widetruth,'0x','text_path');text1=span(widetruth,'1x','text_path')
 table=['|Rule|A27|A30|B / cap|','|---|---|---|---|']
 for rule in RULES:table.append(f'|{rule}|BEAM_WEAK|BEAM_WEAK|16,384 /8s|')
 controlsrows=control['exact_set_cases'];statuses=collections.Counter(r['status']for r in rows)
 note=f'''# Free-naming language beam — step977, November3,2026

**No readable plaintext was recovered. No Eye packet was opened or hashed.**
All **12 rule/alphabet cells are BEAM_WEAK** at the widest tested beam.
The explicit weak-pilot stop ends this main line: **0 owner gates,0 Eye runs**.

Start **{START.isoformat()}**. Documentation checkpoint **{now['utc']}**:
**{now['awake_seconds']/60:.3f} awake minutes /240**,
**{machine()/60:.3f} conservatively charged machine minutes /200**;
pilot **{cells['pilot_machine_seconds']/60:.3f} machine minutes /50**.
One serial numerical worker/thread throughout while `joint_long_964_20261103`
reports running. Status was checked at every recorded stage/cell boundary.
No helper is left running after delivery. No new search approaches the3:15cutoff.
The maximum checkpoint interval is{max(gaps):.3f}s; there is no unexplained
multi-hour gap and no power/event-log investigation.

## Frozen models and exact decoder

Order-four character models use interpolated smoothing: unigram add0.1,
then total10 pseudo-counts from each shorter suffix distribution. Every
conditional distribution normalizes; all stored log probabilities are finite.
English A27 trains on public PG2956 andPG4300; Finnish A30 onPG13745 andPG11967.
The Gutenberg body is lowercased and filtered to972's exact alphabet; no
plant text, opening menu or answers train the models. MODELS.json pins the
book IDs, raw and normalized hashes and both model binaries **before any
plant decode**. SOURCE_FREEZE.json checks178published source/freeze registries
from958–976, including the differently named958/968directories;976reuses972.
The four H books10927/13850/13919/11296 were excluded by ID before training.
A supplementary normalized-hash check against929's published manifest,
completed during this development pilot, also passes; **no H contents are read,
trained, decoded or scored**. The supplemental timing is not called a pre-pilot
hash audit. Registry hashes and normalizations constrain this disjointness claim.

The C++ core reuses pinned972physical ordering and backwards card-path formulas.
It extends plaintext in time-major order across the nine reset bodies, maintains
one global injection from83labels to initial card sites, and checks equal hidden
value iff equal ciphertext label. Missing six-word action digits are bound lazily
only where a physical path needs them;972's proved action periods are preserved.
Crib letters are hard predicates at their events. Only completely legal prefix
children enter a beam; there is **no hard language floor**.

Cumulative language log probability ranks prefixes with separate context per
body. Equal-score ties use current parent order, ascending plaintext letter and
972's local-digit DFS order. A streaming frontier stops afterB+1distinct legal
children because unvisited letter candidates cannot have a better language score.
Exact state-signature deduplication checks full prefixes, partial word commitments
and naming; hashes alone never identify states. Complete leaves bind any unused
word digits and complete the unseen-label permutation legally. Every returned
leaf is physically re-encrypted. Later known crib characters are not prepropagated:
a partial key can be discarded on a score tie before the later opening letters
would have rejected its competitors. This is a material limitation of this beam.

## Controls and setup corrections

**24/24 exact complete key/naming/text-set comparisons** agree with both972and
an independent tuple enumeration: **{control['tuple_trials']:,} tuples** in total.
Reduced cases useN11/A3,N13/A4 and actual-alphabetN59/A27,N67/A30,
binary six-digit words and three freely permutable naming sites; remaining
naming sites are fixed. Wide beams are exhaustive on those controls. They do
not exhaust83!full-size keys. Two additional finite language-on controls preserve
the exact leaf sets and follow an independently computed log-probability order;
replays with and without observational answers have identical selected ordering.

**24/24 original972plants retain their true path under legality**, with language
weight zero and all true letters **and true word digits supplied**. This isolates
legality; it is not unknown-key recovery or a beam-width success.
**3/3 injected faults are caught**: non-bijective naming, reversed physical rule
direction and missing body reset. These exercise independent physical leaf
validation and corrupted decoder paths, not claims of exhaustive C++ mutation testing.
No injected fault escapes detection.

SETUP_CORRECTIONS.json preserves an initial reduced fixture whoseN31/A27reader
sites were adjacent. The beam and independent enumeration agreed on96keys;
972returned0because its no-adjacent-output premise rejects that fixture.
The correctedN59/A27andN67/A30geometry is set before the pilot, with no core
change. Initial book-ID overlap checks and a wrong-language metadata candidate
were rejected before training those candidates. A pre-control build was replaced
with a bounded-memory streaming implementation; the final production core was
compiled once and remained unchanged through controls, freeze and pilot.
There is no post-answer solver or model tuning.

## Power pilot

The original **24plants**, two per rule/alphabet, are reused read-only as a
**development** comparison. This is not a fresh or experimenter-blind owner gate.
Original972answers grade synthetic results and set observational diagnostic flags;
those flags are excluded from ranking, legality, signatures and comparison.
One-x is151letters:24/24/24/5/9/5/20/20/20. Zero-x supplies no letters.
Each width in **{{1,024;16,384}}** uses an **8s call cap /20million expansions**.
The288calls comprise **96true calls,96structural-null calls and96wrong-crib calls**.
Both original972structural nulls run at0x; the first two preselected original972
wrong-menu openings run at1x. Their selection never uses a new solver outcome.
All original source, plant, null, witness and engine files remain pinned unchanged.

{chr(10).join(table)}

**0/288full legal calls;0full legal leaves;0/96true calls recover98%or any complete
plaintext;0/96structural controls and0/96wrong cribs produce a full legal decode.**
Statuses are{dict(statuses)}. BEAM_EMPTY means the retained beam died, **not**
an exhaustive cipher impossibility. A cap is unresolved. With no returned leaf,
characters-correct and truth-leaf rank are **null/unmeasured**, not fabricated zeros.
There are no null text samples to call readable or unreadable; there is simply
no complete legal control output. Per-call timings, correctness fields and all
selected outputs/hashes are in PILOT_ROWS.json and the ignored output packets.

## Where truth leaves, and width cost

AtB16,384the planted **plaintext** first leaves at zero-based body positions
**{text0} at0x /{text1} at1x**; the stricter original canonical-key path leaves at
**{key0} /{key1}**, respectively. TRUTH_DEPARTURES.csv/JSON gives every first
position, body, event, ciphertext label and whether that label is new across all
bodies. A text path may survive after the original key path is lost because other
partial keys still yield the same letters. All first-loss frontier rank reports
that stop streaming are lower bounds, generally **at least16,385**, rather than
exhaustive ranks of unvisited text/key alternatives.

The successful width is **UNKNOWN**. Keeping more than16,384of the same recorded
first-loss frontier would be needed to preserve that planted path under this
ordering; this is not a global monotonic-width theorem. WIDTH_PRICE.json prices
an **unrunB262,144** comparison at16times the widest pilot's observed work:
**{price['proposed144_calls_linear_machine_minutes']:.2f}machine minutes for its144calls**,
with a linearly scaled128s cap. Two raw prefix/key arrays alone would consume at
least558MiB, plus about120MiB of letter-choice records atA30, before state hashes,
scores, allocators, action caches and models. This planning extrapolation is not
a sufficient-width estimate, completion bound or recovery claim. No widening,
fresh full study or search extension follows the all-weak pilot.

## Independent closeout, ledger and scope

A separately written decoder tracks each initial card's current physical position,
using inverse pulls rather than the C++ backwards paths. It replays **{recount['saved_witnesses']:,}
saved leaves/witnesses /{recount['independent_characters']:,}characters**, including every
original972returned witness, all977control leaves, all24planted full keys and any
pilot leaves. Every label is recounted globally and per body; exact re-encryption
passes. It independently rebuilds all12BEAM_WEAKlabels and verifies every frozen
source, model, binary and historical pin. RECOUNT.json gives the exact scope.

Stage3and4are **not eligible**, not missing implementation: noBEAM_0Xcell exists,
noBEAM_1X-onlycell needs a draft, and no gate permits an Eye freeze or packet access.
The98%plus proven-equivalence owner rule is unchanged. There is no actual-input
fit, Eye read/hash, new cipher SIGNAL, family exclusion or Tier2promotion.

Lane1folds all published pending handoffs at start/close, preserving975's claims
and limits;976is included only if its published handoff arrives. new1332records
this test. The973NEXTfor pure repeated-passage ties is **held low**: ties bite
late in a left-to-right search and its current tie rule also loses planted truths.
Historical recommendations are retained; this status does not restart them.
The daily summary and existing free-naming research-map node are updated;
AGENTS.md gains no completed section. Map tests, staged artifact budget and Git
delivery follow. Bulk books, models, binaries and packets stay ignored with a
committed SHA/size manifest and exact regeneration commands.

Only owned977paths and authorized ledger/map housekeeping are edited. No973/976
ignored output, private fixture, historical Eye answer, game/save/login, unrelated
process, long-job copy, settings, power/event logs, external contact or research
post is accessed. Public training books were downloaded without login; no package
or global software was installed. Ordinary Git integration may install published
other-lane changes but does not execute their experiments or edit their artifacts.

NEXT: {NEXT}
'''
 note=re.sub(r'(?<!new)(?<=[a-z])(?=\d)',' ',note)
 note=re.sub(r'(?<=\d)(?=[A-WYZa-wyz])',' ',note)
 note=re.sub(r'(0x|1x)(?=[A-Za-z])',r'\1 ',note)
 note=note.replace('83!full','83! full').replace('AtB','At B').replace('an **unrunB','an **unrun B').replace('from958','from 958')
 note=re.sub(r'(\d) T(?=\d{2}:)',r'\1T',note)
 note=re.sub(r'(?<=[a-z])(?=PG\d)',' ',note)
 note=re.sub(r'(?<=[a-z])(?=A(?:27|30)\b)',' ',note)
 note=re.sub(r'(?<=\d),(?=20\d\d\b)',', ',note)
 note=note.replace('At B16,384','At B = 16,384').replace('six-word action digits',"six-letter word's action digits").replace('useN11','use N11')
 (ROOT/'notes/FREE_NAMING_BEAM_20261103.md').write_text(note)
 daily=f'''## Daily summary — November3,2026 (UTC), step977

We tested whether a language model can fill missing opening guesses for six short puzzle rules with freely named symbols.
The decoder passed 24 exact comparisons, retained 24 supplied true paths and caught all three planted faults while keeping training books separate from the test books.
Neither tested beam width produced a complete decoding in 288 artificial message, shuffled control and wrong opening calls.
All twelve rule-and-alphabet cells were weak, so no fresh recovery gate or Eye search ran and no readable plaintext was recovered.
The next task is to apply all known opening letters before trimming the language beam on fresh artificial examples.

'''
 ledger=ROOT/'notes/IDEAS.md';s=ledger.read_text();s=daily+s
 s+='\n\n## Step977 — Free-naming language beam (new1332)\n\n|Date / tier / ID|Hypothesis and expected observation|Frozen test|Outcome and numbers|Limits|\n|---|---|---|---|---|\n'
 for c in cells['cells']:
  s+=f"|2026-11-03 /Tier1 /new1332-{c['rule']}-A{c['A']}|A character language prior replaces the missing crib under a free83-label naming.|B1024/16384,8s/call;2plants at1x/0x,2structural nulls and2wrong-menu cribs per plant per width.|NOTHING /BEAM_WEAK;0full legal outputs; no98%recoveries, gate or Eye access.|Finite beam/pilot only; no family exclusion. [Report](FREE_NAMING_BEAM_20261103.md).|\n"
 s+='|2026-11-03 /Tier1 /new1332-controls|The language beam preserves exact puzzle legality and ranks only legal prefixes.|24exact set comparisons/9216tuples,24truth-forced legality paths,3faults; independent physical recount.|CONTROLS_PASS /RECOUNT_PASS; models and original972pins preserved.|Truth control supplies word and text; no recovery credit. [Recount](../results/fn_beam_977_20261103/RECOUNT.json).|\n'
 s+='|2026-11-03 /Tier1 /new1328-NEXT status after977|A pure passage-tie rule may eventually add constraints.|HELD_LOW;973ties bite only at later copies;977loses truth early.|No new tie search; existing impure-rule limits preserved.|A future task needs fresh purity controls and useful earlier propagation; no automatic restart.|\n'
 ledger.write_text(s)
 p=ROOT/'data/research-map.json';x=read(p);n=next(z for z in x['nodes']if z['id']=='short-rule-free-naming-crib')
 n['evidence']+=[dict(label='Step977 language beam, first-loss diagnostics and limits',path='notes/FREE_NAMING_BEAM_20261103.md'),dict(label='Independent977 witness and label recount',path='results/fn_beam_977_20261103/RECOUNT.json')]
 n['observed']+=' Step977:24exact sets/9216tuples,24truth-forced legality paths,3faults pass; B1024/16384 at8s,288calls,0full legal leaves;12BEAM_WEAK;0owner gates/0Eye access.'
 n['rule']+=' For the language beam, a0xpilot with both plants >=98%and null separation may enter the fresh owner gate;977qualifies no cell.'
 n['next']=NEXT+' Pure repeated-passage ties held low because constraints bite late; historical972/973recommendations retain their original scope.'
 n['limits']+=' Language-beam extinction is not exhaustive impossibility; streamed truth ranks are lower bounds. The supplied-word truth controls are legality checks only.'
 n['revisitWhen']='A separately directed synthetic method changes early ranking or propagates all known opening constraints before beam truncation; fresh pilot and unchanged owner gate still required.'
 p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
 write(R/'FOLD_AFTER_LEDGER.json',fold())
 manifest=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():manifest.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
 write(R/'GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(x['bytes']for x in manifest),regeneration=['/Users/vycdev/eyeloop/venv/bin/python scripts/fnb977_setup.py pins','/Users/vycdev/eyeloop/venv/bin/python scripts/fnb977_setup.py models','/Users/vycdev/eyeloop/venv/bin/python scripts/fnb977_native.py','/Users/vycdev/eyeloop/venv/bin/python scripts/fnb977_controls.py','/Users/vycdev/eyeloop/venv/bin/python scripts/fnb977_pilot.py freeze','/Users/vycdev/eyeloop/venv/bin/python scripts/fnb977_pilot.py run','/Users/vycdev/eyeloop/venv/bin/python scripts/fnb977_leakcheck.py','/Users/vycdev/eyeloop/venv/bin/python scripts/fnb977_rankcheck.py','/Users/vycdev/eyeloop/venv/bin/python scripts/fnb977_recount.py','/Users/vycdev/eyeloop/venv/bin/python scripts/fnb977_close.py'],requirements='Python3.12,numpy,clang++; one serial numerical worker. Predecessor972read-only plants/menu/answers/outputs and published source registries required. Run in a fresh isolated copy; do not overwrite frozen receipts during replay.',seeds=['977010001 reduced controls; original972plants reused unchanged; no fresh gate or Eye-parent null seeds consumed.']))
 print(canon(dict(labels=collections.Counter(c['label']for c in cells['cells']),calls=len(rows),awake_minutes=now['awake_seconds']/60,machine_minutes=machine()/60)),flush=True)
if __name__=='__main__':main()
