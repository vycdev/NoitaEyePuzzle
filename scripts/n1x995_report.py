"""Readable report assembled from compact receipts; no solver or Eye access."""
from n1x995_common import *
import statistics
def stats(rows):
 values=sorted(x['seconds']for x in rows)
 return dict(calls=len(rows),empty=sum(x['status']=='EMPTY'for x in rows),caps=sum(x['status']=='UNKNOWN'for x in rows),median=statistics.median(values),p95=values[math.ceil(.95*len(values))-1],maximum=max(values),wall_median=statistics.median(x['wall_seconds']for x in rows))
def main():
 wall=read(R/'WALL995.json');pilot=read(R/'PILOT995.json');original=read(R/'PILOT_REVISION1_995.json');best=read(R/'BEST995.json');ladder=read(R/'LADDER995.json');rc=read(R/'RECOUNT995.json');fresh=read(R/'FRESHNESS995.json');decision=read(R/'STAGE4_DECISION995.json');menu=read(R/'MENU995.json');cost=read(R/'WRONG_COST995.json')['rows'];pricing={m:stats([x for x in cost if x['model']==m])for m in['A4','CL']};write(R/'PRICING995.json',pricing)
 text=f'''# The 151-letter opening wall, step 995

No readable Eye text appeared. Eye values were never read, hashed or fitted.
Readable recovered text belongs only to synthetic planted controls.

All four fresh A4 runs reached the correct small keyword and capped inside its
free-naming subtree without a witness. All four capped null calls stalled at
that same parent keyword. Refuting the wrong keywords was not the bottleneck
in these four plants.

Start: **{START.isoformat()}**. Report checkpoint:
**{datetime.datetime.now(datetime.timezone.utc).isoformat()}**.
Conservative awake and single-worker machine charge: **{elapsed()/60:.3f} minutes**,
below the 240-minute awake limit and 200-minute machine budget.
Serial solver wall time: **{rc['solver_wall_minutes']:.3f} minutes**;
child CPU time: **{rc['solver_cpu_minutes']:.3f} minutes**.
The long-job status was checked at every stage boundary. Its job copy and
all forbidden long-job paths were untouched. All numerical calls were serial.

## Pins and controls

The {len(read(R/'PINS995.json')['rows'])} hash checks ({rc.get('distinct_historical_files',len(read(R/'PINS995.json')['rows']))} distinct files) cover the 992 engine, physical encrypter,
specification and architecture outputs; the 988 A4 adapter; the 991 separate
encrypter and revised witness rule; the 981 development packets; both opening
menus; the 933 framing specification; and the unchanged structural-null builder.
Historical inputs in lane 2 were read-only. Earlier scientific files and
AGENTS.md remain unchanged. Only the shared ledger and generated research map
are updated outside the owned 995 paths.

Initial filename discovery was broader than the repository's exact-path rule.
It enumerated filenames only; no out-of-scope contents or hashes were read.
INPUT_SCOPE995.json records the correction and the subsequent explicit scope.

All three variants pass the same 12 reduced complete-key-set comparisons,
four unique whole-text controls and three fault types as 992. The two repaired
implementations repeat those controls before any new timing: **five batches,
60 reduced-set comparisons, 691,200 nominal complete keys, and 20 whole-text
controls**. Five actual dropped-keyword calls agree with the filtered oracle
and disagree with the complete-domain set. The other fault checks reject a
nonbijective naming and detect a missing body reset. No timing result is used
before its implementation passes the controls.

Historical reduced controls deliberately retain their original public seeds.
All new research seeds are in the requested 995 range. These are separate-code
checks by the same executor, with output sealing before grading; they are not
independent-human or operating-system-enforced blinding. Solver subprocesses
receive only serialized ciphertext, prefixes, domains, fixed bindings and limits.

## Wall anatomy

**{wall['label']}**: none of the 24 seeded 30-second orderings exhausted
plants 0–2. The baseline exhausted plant 3 alone. This is the frozen empirical
label for eight orderings per difficult plant, not a lower bound on every solver.

| Plant | Baseline wall seconds | Nodes | Maximum decision depth | Most frequent depth | Dominant branch body |
|---|---:|---:|---:|---:|---:|
'''
 for i,row in enumerate(wall['rows'][:4]):
  d=row['by_depth'];text+=f'| {i} | {row["wall_seconds"]:.3f} | {row["nodes"]:,} | {max(k for k,v in enumerate(d)if v)} | {max(range(len(d)),key=lambda k:d[k])} | {max(range(9),key=lambda k:row["by_body"][k])} |\n'
 text+='''
The capped plants concentrate their nodes at depths 23, 25 and 32, compared with
depth 10 for the solved plant. WALL995.json retains histograms by depth, body,
first-occurrence glyph, surviving reader count and conflict type. Each letter
selects a distinct reader card, so surviving letter and reader-card branch counts
coincide. A capped run remains UNKNOWN and supplies no absence claim.

## Three variants and controlled repairs

V1 uses randomized Luby restarts with sound exhaustion bookkeeping and witness
deduplication. The final version uses a 33,554,432-node unit and cycles through
the eight recorded Stage 1 body/letter orderings. Its original 1,048,576-node
unit interrupted even the known easy subtree; those measurements are preserved.
Only a fully completed pass proves exhaustion. An interrupted restart proves
nothing about unvisited completions.

V2 tracks decision dependencies for naming bindings and each body's transition
history. A failed transition explains a set of concrete naming assignments;
short explanations become retained clauses, and decisions outside a conflict
are backjumped. Unlike 988's plain state/nogood memo, V2 carries reasons and
performs nonchronological returns. The original version scanned every retained
clause at each node. The repaired version indexes all clause literals by glyph
and site, checking affected clauses when a new binding is made. Conservative
whole-history explanations can still be broad. The bounded clause store keeps
at most 512 clauses of at most ten decision literals.

V3 is a lazy CP-SAT permutation encoding: AllDifferent, exact forced bindings,
two-output reader relations, and sound forbidden tuples from failed transducer
prefixes. It uses one search worker. It is not a monolithic unrolled deck model
or a hidden naming DFS. Every legal naming remains in the master until an exact
prefix contradiction excludes its assignment tuple. For whole-text controls,
there is no naming branch: the 992 forced preprocessor enumerates the keywords,
then CP-SAT checks each resulting permutation. Caps remain unresolved.

The original V1 and V2 calls, controls and grades remain in their receipts.
PILOT_REVISION1_995.json is preserved; it is not regraded. Both repairs precede
fresh plant generation, and both repeat all controls before timing. The frozen
labels remain unchanged: at least three exhausted exact plants at 60 seconds
means VAR_CUTS_1X, exactly two means VAR_PARTIAL, otherwise VAR_SAME_WALL.

| Final variant | Label | Exact exhausted | Complete-witness plants | Per-plant wall seconds |
|---|---|---:|---:|---|
'''
 for x in pilot['variants']:
  text+=f'| V{x["variant"]} | {x["label"]} | {x["exhausted"]}/4 | {sum(r["keys"]>0 for r in x["rows"])}/4 | '+', '.join(f'{r["wall_seconds"]:.3f}'for r in x['rows'])+' |\n'
 text+='\nFinal V2 learning telemetry:\n\n| Plant | Clauses learned | Learned-clause rejections | Backjumps | Literal checks |\n|---|---:|---:|---:|---:|\n'
 for i,row in enumerate(next(x for x in pilot['variants']if x['variant']==2)['rows']):
  text+=f'| {i} | {row["learned"]:,} | {row["conflicts"][3]:,} | {row["backjumps"]:,} | {row["clause_literal_checks"]:,} |\n'
 text+='\nOriginal pilot exhausted counts: '+', '.join(f'V{x["variant"]}: {x["exhausted"]}/4'for x in original['variants'])+'.\n'
 text+=f'Final development selection: **V{best.get("display_variant",best["best"])}**, by exhausted count then total wall time. Its 300-second grid:\n\n'
 text+='| Plant | Status | Witnesses | Wall seconds | Nodes |\n|---|---|---:|---:|---:|\n'
 for i,x in enumerate(best['long']):text+=f'| {i} | {x["status"]} | {x["keys"]} | {x["wall_seconds"]:.3f} | {x["nodes"]:,} |\n'
 text+='''
Native search caps exclude process/import and shared action-table startup; wall
times above include those costs. In particular, V3's 60-second native calls take
about 62 seconds including Python and OR-Tools startup. Neither a late result
nor a cap is silently credited as a fast exhaustive result.

## Wrong-keyword cost

Twenty distinct wrong keywords per plant are measured for each prior, using
the final selected implementation and the same frozen word samples. Native
times exclude action-table initialization, which is shared across an unknown-key
menu call; wall times include standalone startup. The conservative menu forecast
uses the largest observed native refutation time, not a guaranteed bound.

| Prior | Calls | Empty / capped | Native median / 95th / maximum seconds | Wall median seconds |
|---|---:|---|---|---:|
'''
 for m,x in pricing.items():text+=f'| {m} | {x["calls"]} | {x["empty"]} / {x["caps"]} | {x["median"]:.8f} / {x["p95"]:.8f} / {x["maximum"]:.8f} | {x["wall_median"]:.5f} |\n'
 text+=f'''
## Fresh 1x ladder

Books: **{', '.join(str(x['book'])for x in fresh['chosen'])}**.
IDs and normalized/collapsed hashes are disjoint from the committed 958–994
source metadata union and inherited 977 reservations. Forbidden 964 job paths
are excluded from direct reads. FRESHNESS_CLOSE995.json records the final
collision check against concurrent commits. A collision removes freshness credit.

The unchanged 991 source law uses verbatim public-text windows. All 36 opening
forks and 18 copied 34-character passages are checked before solving. Each call
receives only the 151 opening letters, with keyword and naming unknown. Each
plant has one natural wrong opening and two certified structural nulls. Outputs
for the complete ladder grid are sealed before evaluator answers are opened.
The A4 adapter separately passes 1,000 random physical-encryption comparisons
and four complete whole-text solver controls before this ladder.

| Prior | Label | Exact plants | All wrong/null calls exhaustive empty |
|---|---|---:|---|
'''
 for x in ladder['grades']:text+=f'| {x["prior"]} | {x["label"]} | {x["exact"]}/4 | {x["all_negatives_empty"]} |\n'
 text+=f'''
CL attempted: **{ladder['cl_attempted']}**. Its conservative 531,441-keyword
forecast is **{ladder['cl_forecast_seconds']:.3f} seconds per entry**. CL requires
both VAR_CUTS_1X and a forecast below 1,800 seconds. Failing either condition skips
that ladder. No over-cap follow-up is credited as P_1X. LADDER995.json records
each truth and null call's nodes, keyword counts and planted-keyword location.

'''
 for x in ladder['grades']:
  text+=f'For {x["prior"]}:\n\n| Plant / kind | Status | Keys | Keyword subtrees finished / started | Planted keyword location |\n|---|---|---:|---|---|\n'
  for p in x['rows']:
   for c in p['calls']:text+=f'| {p["plant"]} / {c["kind"]} | {c["status"]} | {c["keys"]} | {c["keywords_finished"]} / {c["keywords_started"]} | {c["true_keyword_location"]} |\n'
 text+=f'''
## Owner gate, Eye verdict and draft

Gate: **{decision['gate']}**. Eye: **{decision['eye']}**.
No gate cohort was generated and no gate was retried. No Eye-parent null or
actual Eye call occurred. The owner's 98% plus proven-equivalence rule remains
unchanged and earns no credit here.

REQUEST_DRAFT_995.json is **unsubmitted and not gate-ready**. It prices a future
capped synthetic A4 pilot at eight machine hours: 16 calls at 1,800 seconds each,
before any new owner gate. This is a budget ceiling, not a prediction of success
or completion. Conditional gate/menu prices and the 30-minute Eye cap are also
listed; no job was submitted or another lane's slot changed.

The deduplicated opening menu has **{menu['real_entries']} real entries and
{menu['decoy_entries']} decoys**: {menu['by_origin']['980']} from 980, then
{menu['by_origin']['944']} additional entries from 944. Of the real entries,
{menu['complete151']} supply 151 letters and {menu['shorter']} supply 48 letters.
Those shorter entries require matching calibration; a 151-letter success alone
would not establish their recoverability. No menu change used Eye values.

## Recount and preservation

Separate serialized-packet recount verifies **{rc['actual_calls']} actual calls,
{rc['witnesses']} witnesses / {rc['physically_reencrypted_characters']} characters,
{rc['output_seal_entries']} seal entries, and {rc['historical_pins']} unchanged
historical pins**. It independently checks every witness's keyword domain,
supplied naming bindings, prefix letters and physical re-encryption. The new
bulk manifest seals all remaining ignored files after log writers finish.
Compact summaries omit inactive zero-filled profiler arrays; every complete raw
stream remains sealed in generated storage. COMPACT_RECEIPTS995.json records
that representation change, which alters no result or witness.

The shell lacked a bare `python` command, so the explicit venv interpreter was
used. The optional attempt to stop an owned prototype child could not verify
its PID because the process-list service was unavailable. No signal was sent;
the serial batch completed normally. OWN_CHILD_STOP995.json records that event.
No unrelated process was intervened in, and no helper remains after completion.

No private fixture, historical Eye answer, scratch search, game/save/Steam/login,
global installation, contact, external research post, power/event logs or
persistent setting change occurred. All new task, temporary and cache writes
were repository-local. Related 880/890 learning work and 988/992 remain
historical. These are bounded capability tests, not cipher-family exclusions,
new cipher SIGNAL, or Tier 2 promotion. Ledger folding, map tests and the staged
artifact check are recorded separately.

NEXT: Encode A4's bank/complement rank transitions directly in CP-SAT and test
the 151-letter true-keyword naming subtree against matched synthetic nulls.
'''
 (ROOT/'notes/NAMING_1X_WALL_20261104.md').write_text(text)
if __name__=='__main__':main()
