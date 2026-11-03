"""Build plain-English report and authorized shared-ledger update from receipts."""
from fnob979_common import *
from collections import Counter
NOTE=ROOT/'notes/FREE_NAMING_ORDERED_BEAM_20261103.md'
def main():
 checkpoint('stage5_document_before');rows=read(R/'PILOT_ROWS.json');tab=read(R/'CELL_TABLE.json');ctrl=read(R/'CONTROLS.json');rec=read(R/'RECOUNT.json');dep=read(R/'TRUTH_DEPARTURES.json')['rows'];now=checkpoint('stage5_document_checkpoint');aw=now['awake_seconds']/60;ma=machine()/60
 baseline=[d for d in dep if d['B']==16384];summary={}
 for g in ['0x','1x']:
  ds=[d for d in baseline if d['rung']==g];seen=[d['ordered_text_departure']['position']for d in ds if d['ordered_text_departure']];old=[d['old977_text_departure']['position']for d in ds];summary[g]=dict(observed=len(seen),positions=sorted(Counter(seen).items()),old_range=[min(old),max(old)],phaseA_complete=sum(d['phaseA_complete']for d in ds),censored=len(ds)-len(seen))
 write(R/'DEPARTURE_SUMMARY.json',summary)
 weak=all(c['label']=='BEAM_WEAK'for c in tab['cells']);assert weak,'Eligible stages must be handled before this all-weak closeout writer.'
 coverage=read(R/'WIDE_COVERAGE.json');missing_wide=coverage['missing_calls'];wide_n=coverage['completed_wide_calls']
 celltable='\n'.join('|'+c['rule']+'|'+str(c['A'])+'|'+c['label']+'|'+str(c['widths']['0x'])+' / '+str(c['caps']['0x'])+' s|'+str(c['widths']['1x'])+' / '+str(c['caps']['1x'])+' s|'+str(c['complete_call_sets']['0x'])+' / '+str(c['complete_call_sets']['1x'])+'|'for c in tab['cells'])
 dtable=[]
 for ident in sorted({d['plant']for d in baseline},key=lambda v:(RULES.index(v.split('_')[0]),int(v.split('_')[1][1:]),v)):
  dd={d['rung']:d for d in baseline if d['plant']==ident};cols=[ident]
  for g in ['0x','1x']:
   d=dd[g];o=d['old977_text_departure'];n=d['ordered_text_departure'];cols += [f"b{o['body']}:{o['position']}",f"b{n['body']}:{n['position']} ({'new'if n['new_label']else'named'})"if n else('Phase A capped'if not d['phaseA_complete']else'no loss observed; capped')]
  dtable.append('|'+'|'.join(cols)+'|')
 widths=sorted({r['B']for r in rows});status=dict(Counter(r['status']for r in rows));basecounts={g:sum(r['kind']=='plant'and r['rung']==g and r['stats']['phaseA_complete']for r in rows if r['B']==16384)for g in ['0x','1x']}
 text=f'''# Crib-first ordered free-naming beam — step 979, November 3, 2026

**No readable plaintext was recovered. No Eye packet was read or hashed.**
All twelve cells are **BEAM_WEAK** at the tested settings shown below;
the table separately identifies any unfinished wider call sets.
The main line stops: **zero owner gates and zero Eye runs**.
This is a bounded development result, not a cipher-family exclusion.

Start **{START.isoformat()}**; documentation checkpoint **{now['utc']}**:
**{aw:.3f} awake minutes / 240**, **{ma:.3f} charged machine minutes / 200**,
pilot **{tab['pilot_machine_seconds']/60:.3f} / 110 machine minutes**.
CLOCK.jsonl records UTC and the shared-job status at every stage and call boundary.
The Mac is specified not to sleep; UTC elapsed is used for measured awake time.
One serial numerical worker/thread runs while joint_long_964_20261103 reports running.
No unrelated process, long-job copy, power setting or event log is touched.
A transient model/network interruption loses the first wider execution session.
INTERRUPTION.json records the full UTC gap, the 163 already sealed calls, and a
conservative extra 64-second charge for one unsealed interrupted call. The
original deadline and search cutoff are not extended. The locked wrapper
resumes missing rows only; no completed output is overwritten. An optional
own-process niceness syscall is unavailable, so the wrapper keeps the
environment-provided background priority; no setting changes.

## Exact setup and shared openings

PINS.json freezes 972's ENGINE_SPEC, original plants, synthetic answers, complete
saved witness files and source; 977's decoder, model binaries, MODELS and truth-departure
receipts are pinned as well. Original files are read-only throughout.
TRANSITIVE_INPUT_PINS explicitly checks the menu against the already-pinned
972 freeze and all twelve wrong-entry selector files against the pre-pilot Git
commit recorded at start; this check occurs during the wider pilot and changes
no selection.
The 24 plants are reused development examples; their answers grade results and
supply observational truth flags. This is explicitly not an experimenter-blind
owner gate. Flags never affect legality, score, signatures, ordering or selection.
No 978 output or held-out Eye answer is opened.

**Shared-prefix tying is valid for all six rules and both alphabets.**
Induct on prefix length under a common fixed key and per-body reset. Equal prior
plaintext gives the same physical deck and previous-three-letter shift. Equal
next ciphertext labels identify the same card and reader; the injective reader
bank and invertible modular letter shift force the same next letter. The base
case is the common reset deck. This proves equality for whole ciphertext
prefixes only, not shifted matching substrings or arbitrary repeated passages.
The decoder assigns one independent letter at the earliest body representative
and advances all tied copies, counting their actual multiplicity in the score.

Phase A reuses 972's exact backwards paths, lazy demanded action digits and
canonical action periods. It places every supplied opening character first and
keeps every legal partial naming before any beam truncation. Each newly bound
action digit triggers complete crib-path replay. A fixed 800,000-seed memory
limit or call cap makes Phase A incomplete; partial seeds are never used as a
beam or called an exhaustive zero. One-x is exactly the inherited 151 letters
(24/24/24/5/9/5/20/20/20); zero-x supplies none.

Phase B keeps nine heads per state. It first selects the earliest body whose
next label is already named. For a fully resolved action path this gives zero
or one legal letter; still-unknown key digits branch exactly, rather than being
silently assigned. Otherwise it chooses the head with the fewest legal letters,
computed by exact existence checks over demanded missing digits, with body-order
ties. One independent letter is expanded at a time. Language only ranks legal
children. The frozen ranking formula is **sum of conditional log probabilities
/ number of placed body letters**, with separate context for each body and all
shared copies counted. This makes states at different head positions comparable.
Ties use parent order, ascending letter and 972's local digit DFS. Streaming
stops at B+1 unique legal children; later candidates cannot score higher.
Full plaintext, heads, partial word and naming are compared after hashing;
a hash collision never merges states. Complete keys receive legal completion
of unused digits and unseen label sites, followed by exact physical replay.

The **same order-four models as 977, by byte hash**, rank the search: English
PG2956/4300 and Finnish PG13745/11967; no training or scoring-table tuning occurs.
Their original source-disjointness limits are inherited, not called a new audit.
The production C++ core was compiled once and stayed byte-identical through
controls, pilot and recount.

## Controls

**24/24 reduced complete leaf sets** agree with both 972's exact solver and a
separate tuple enumeration, **9,216 tuples**, including actual A27/A30 on reduced
N59/N67 decks and exhaustive A3/A4 cases. Wide beams on these cases do not truncate.
**24/24 full-size supplied-truth paths** remain legal with all true letters and
canonical true word supplied; these are legality controls, not unknown-key recovery.
**3/3 injected faults are caught**: duplicate naming by independent physical
verification, attempted skipped forced event by the C++ scheduler invariant,
and an invalid shared-opening tie by complete-prefix equality checking.
No actually reached injection escapes detection.
The complementary post-pilot PHASEB_RETENTION check supplies the full true
word and singleton naming, gives no crib, and verifies all 1,027 letters pass
through Phase B on all 24 plants at B1 with language off. It earns no recovery
credit; the production binary stays unchanged.
SETUP_CORRECTIONS.json records that the first forced-event fixture supplied raw
H3 digits to a canonical-residue domain, admitted zero seeds and never reached
the injection site. Correcting that fixture to modulo 3/4 required no decoder,
model or pilot change; the full controls were rerun before the pilot freeze.

## Power pilot

Tested widths: **{widths}**. Caps scale the inherited 8 s at B16,384 by width:
64 s at B131,072; the conditional unrun B524,288 setting is priced at 256 s.
WIDTH_PRICE receipts preserve measured extrapolations and memory bounds.
All B16,384 calls run first, before wider calls.
The baseline completes all 144 calls. The wider pass completes **{wide_n}/144**;
**{len(missing_wide)}** later calls are unrun because the next frozen full-call cap cannot
fit the remaining 110-minute pilot budget. WIDE_COVERAGE.json lists every such
call, and the table does not treat an unfinished wider call set as exhaustive.
The optional B524,288 pass is unrun; WIDTH_PRICE_524288 records its measured
price and remaining budget, and its conservative resident bound exceeds 3 GiB. Original 972's two structural
nulls per plant run at zero-x, and exactly 977's two preselected wrong-menu
cribs per plant run at one-x. No control is selected by a new solver result.
Every call is sealed to its output hash before result grading; this does not
make the reused development suite blind.

|Rule|Alphabet|Pilot label|0x B / cap|1x B / cap|All calls present 0x / 1x|
|---|---|---|---|---|---|
{celltable}

**{len(rows)} calls; {tab['full_legal_calls']} full legal decodes;
{tab['full_legal_leaves']} complete leaves; zero 98% recoveries.**
Statuses: `{status}`. Correct-character counts and truth-leaf ranks are null
when there is no full output; they are not invented zeros. Every saved per-call
row records status, seconds, head-level first departure and whether its next
label was new, phase-A completion/seeds, width/cap, memory peak and output hash.
A cap is unresolved. BEAM_EMPTY means extinction of the retained beam, not
exhaustion of the free-naming puzzle model. Controls with no returned leaf
supply no text sample whose quality can be assessed.

### B16,384 departure comparison with 977

The earlier zero-x losses were at positions **{summary['0x']['old_range']}**;
ordered losses are `{summary['0x']['positions']}` ({summary['0x']['observed']}/24 observed,
{summary['0x']['censored']} censored). Earlier one-x losses were at positions
**{summary['1x']['old_range']}**; ordered losses are `{summary['1x']['positions']}`
({summary['1x']['observed']}/24 observed, {summary['1x']['censored']} censored).
Exact Phase A finishes in {basecounts['1x']}/24 one-x baseline calls; all zero-x
calls begin from the one empty-crib seed. Censored calls must not be interpreted
as retention to the end or as a measured truth loss. Position indices below
are zero-based, and `b` is the zero-based body index. Because heads are state-specific,
a text-loss body/position identifies the first truth-compatible parent at the loss
wave; other surviving text-compatible keys may have had different heads. The
wave records loss of every text-compatible state, not a common time-major event.
The raw per-call stats also retain the planted canonical-key path departure. The event orders differ,
so the number of independently expanded letters is also saved in the receipt.

|Plant|977 0x loss|979 0x loss|977 1x loss|979 1x loss|
|---|---|---|---|---|
{chr(10).join(dtable)}

The changed ordering removes the specific premature one-x guesses identified
in 977: every known opening is placed before any language pruning, and observed
one-x losses move beyond those openings. It does not supply enough zero-x
language power: the planted path still disappears at very short prefixes when
new naming and action choices multiply. Wider beams or a different order could
in principle help, but these finite, frequently capped searches establish no
sufficient width and no plausible priced route to the required full-text/null
separation. More width also leaves exact crib enumeration unchanged. Under the
requested all-weak stop, this free-naming short-rule language-beam line rests
unless 976 reports a qualifying one-x finish; no full study is started here.

## Gate, Eye and independent closeout

Stages 3/4 are **ineligible**, not missing implementation: no BEAM_0X cell can
enter a fresh owner gate, no BEAM_1X-only cell requires a menu request draft,
and no gate authorizes an Eye freeze or packet access. The 98% plus proven
ciphertext-equivalence owner rule remains unchanged. There is no Eye-parent
null construction, actual-input fit, readable Eye result, cipher SIGNAL or Tier 2
promotion in this step. No claim is made that the broad cipher family is excluded.

Independent inverse-pull position replay checks **{rec['saved_witnesses']} saved
leaves/witnesses / {rec['independent_characters']:,} characters**, including all
original 972/977 saved leaves and 979 reduced/retention witnesses and any pilot
leaves. Every plaintext and ciphertext replays exactly; all global/per-body
label histograms agree. It independently rebuilds all twelve cell labels and
checks every frozen decoder/model/binary and historical pin unchanged.
Lane 1 folds all published pending handoffs at start and close, preserving their
claims and limits. The closeout folds 976, 978 and 980. The published 976 handoff
reports no qualifying one-x finish at 60/600-second caps and a NO_GO 40-hour
request because completion cost lacks a supported forecast. Its capped results
remain UNKNOWN; no raw 978 output is opened. The conditional resumption
condition is therefore not met, and the free-naming beam line rests. The ledger records this task as **new1338**, the successor to
977's NEXT; its five-sentence daily summary and existing research-map node are
updated without growing AGENTS.md. Map tests, staged artifact budget, commit
and push complete delivery. Bulk outputs and the binary remain ignored, with
SHA/size manifest and regeneration instructions.

NEXT: Select and price a different low-parameter cipher family for fresh synthetic recovery testing.
'''
 NOTE.write_text(text)
 daily='''## Daily summary — November 3, 2026 (UTC), step 979

We tested whether placing all guessed openings first and then choosing the message with the fewest possible next letters helps solve the artificial puzzles.
The program passed its exact small tests and checks with the full answer supplied, and it caught all three planted mistakes.
The new order kept some correct guesses longer, but searches with no guessed opening still lost the right text very early and recovered no complete message.
All twelve tested rule and alphabet combinations remained weak within their tested limits, so no fresh recovery gate or Eye search ran and no readable text appeared.
The separate exact search also found no qualifying result, so we will keep this approach paused and choose a different cipher family.

'''
 ledger=ROOT/'notes/IDEAS.md';s=ledger.read_text();assert '## Step979'not in s
 lines=['\n\n## Step979 — Crib-first ordered free-naming beam (new1338)\n','|Date / tier / ID|Hypothesis and expected observation|Frozen test|Outcome and numbers|Limits|','|---|---|---|---|---|']
 for c in tab['cells']:
  lines.append(f"|2026-11-03 / Tier1 / new1338-{c['rule']}-A{c['A']}|Exact openings first and one constrained head per expansion retain the true free-naming text longer.|B0x={c['widths']['0x']},1x={c['widths']['1x']}; caps {c['caps']}; original2plants/2nulls/2wrong-menu cribs per plant; complete0x/1x={c['complete_call_sets']} .|NOTHING / {c['label']}; zero full legal decodes or98%recoveries; no gate/Eye run.|Finite ordered beam, caps UNKNOWN; line rests unless976 reports a1xfinish. [Report](FREE_NAMING_ORDERED_BEAM_20261103.md).|")
 lines.append(f"|2026-11-03 / Tier1 / new1338-controls|Exact leaf sets and shared-prefix proof protect puzzle legality.|24exact cases/9216tuples;24supplied-text plus24full-key beam paths;3injected faults; pinned977models.|CONTROLS_PASS / RECOUNT_PASS; {rec['saved_witnesses']} witnesses/{rec['independent_characters']} characters physically replay; all12labels recounted.|True words/text supplied for legality only; setup fixture correction recorded. [Recount](../results/fn_obeam_979_20261103/RECOUNT.json).|")
 ledger.write_text(daily+s+'\n'.join(lines)+'\n')
 path=ROOT/'data/research-map.json';data=read(path);n=next(n for n in data['nodes']if n['id']=='short-rule-free-naming-crib');n['observed']+=f" Step979: crib-first ordered beam,24exact sets/9216tuples,24supplied-text plus24full-key beam paths,3faults pass;{len(rows)}calls at{widths},0full legal leaves;12BEAM_WEAK;0gates/0Eye access;128of144widercalls complete,16unrun at110minute pilot cap."
 n['next']="Free-naming short-rule language beam rests;976's published handoff reports no qualifying1xfinish and no supported40hcompletion forecast. Select and price a different low-parameter cipher family for a fresh synthetic pilot."
 n['revisitWhen']="A separately directed exact one-opening result qualifies a cell, or a substantively different synthetic method establishes full-text/null separation; repeating order/width tuning alone is deferred."
 n['limits']+=" Exact crib enumeration can cap before any beam starts; unobserved truth departures are censored, not successes. Sixteen later wider calls are unrun at the110machine-minute pilot cap; the144-call baseline is complete. Identical whole ciphertext prefixes force equal plaintext only under the common fixed key and reset model."
 n['evidence'] +=[dict(label='Step979 exact-openings ordered beam and limits',path='notes/FREE_NAMING_ORDERED_BEAM_20261103.md'),dict(label='Independent979 saved-witness and label recount',path='results/fn_obeam_979_20261103/RECOUNT.json')];path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main()
