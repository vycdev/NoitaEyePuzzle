"""Frozen delivery templates; no additional scientific construction."""
import json,math,datetime
from pathlib import Path
from route import encoded,digest
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[1]
def save(name,obj): (ROOT/name).write_bytes(encoded(obj))
def read(name): return json.loads((ROOT/name).read_bytes())
def main():
    freeze=read('FREEZE.json'); controls=read('CONTROLS.json'); pilot=read('PILOT.json'); comparison=read('MAIN_COMPARE.json'); auth=read('MAIN_AUTHORIZATION.json')
    reseal=read('RESEAL.json')
    assert controls['passed'] and pilot['passed'] and comparison['equal'] and auth['passed']
    obj=read('generated/main_A/OBJECT.json'); decision=read('generated/main_A/DECISION.json')
    events=[json.loads(x) for x in (ROOT/'CHECKPOINTS.jsonl').read_text().splitlines()]
    after=[e for e in events if e['event']=='after']; charge=180+sum(e['cpu']+e['launch_tail'] for e in after)
    # Includes this still-running finalizer/supervisor and later artifact/Git: an additional20s.
    runtime=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),conservative_inclusive_CPU_seconds=math.ceil(charge+20),
                 charged_before_finalization=charge,finalizer_artifact_Git_tail_reserve=20,unmetered_preparation_delivery_allowance=180,
                 completed_owned_children=len([e for e in after if e['stage']!='main_authorization']),
                 every_completed_owned_child_collected=all(e['collected'] for e in after),startup_stalls=sum(e.get('startup_stall',False) for e in after),
                 relaunches=0,failed_stages=[e['stage'] for e in after if e.get('returncode',0)!=0],
                 current_delivery_child_collected_by_supervisor_after_receipt=True,structural_bounds=read('PRECHECK.json'))
    assert runtime['conservative_inclusive_CPU_seconds']<600
    save('RUNTIME.json',runtime)
    sizes=[]
    for p in sorted((ROOT/'generated').rglob('*')):
        if p.is_file():
            data=p.read_bytes(); sizes.append(dict(path=str(p.relative_to(ROOT)),bytes=len(data),sha256=digest(data)))
    save('MANIFEST.json',dict(files=sizes,total_files=len(sizes),total_bytes=sum(r['bytes'] for r in sizes),ignored=True))
    save('FINAL_VERDICT.json',dict(verdict='FINITE_INTERFACE_COMPLETE',alias_scoped=True,main_equal=comparison['equal'],
        exact_optima=decision['optima'],native_bounds=[dict(N=x['N'],A=x['A'],lower_states=x['lower_states'],lower_bits=x['lower_bits'],upper_bits=x['upper_bits']) for x in obj['native']],
        historical835='ALIAS_SCOPED/QUALIFIED_PARTIAL; full-pilot fault injections NOT_RUN',historical837='independent success; cadence837,nextdue842',
        recovery_gate_used=False,readable_Eye_text=False,EOF_line='REST absent conclusion-changing consumer'))
    table=[]
    for s in obj['summaries']:
        counts=[r['completion_count'] for r in obj['groups'][s['length']]['rows']]
        ex=s['expected']
        table.append(f"|{s['length']}|{s['source_count']}|{s['canonical_count']}|{','.join(map(str,counts))}|{s['optimum_states']}|{s['worst_case_bits']}|{ex['index_entropy_bits']:.9f}|{ex['huffman_expected_bits_numerator']}/{ex['huffman_expected_bits_denominator']}|")
    physical=[]
    for name in ('fixed_D0','post','reverse_product'):
        r=controls['routes'][name]; c=r['consumer']
        physical.append(f"|{name}|{r['observer']['selected_wire_mismatches']}|{c['visited_trial_rows']}|{','.join(c['errors'])}|")
    note=f'''# Anticipatory boundary information — step840, lane2

**FINITE_INTERFACE_COMPLETE, ALIAS_SCOPED.** No readable Eye text appeared or was
sought. Synthetic exact-cover counts, universal compatibility/fooling theorems,
all required controls, full cold pilot and unchanged main/empty-storage rebuild
completed. This is the third direct835/837/840 EOF extension, not a new family.

The immediate-output machine sees a known-length source left to right, PRE-updates
by the fixed837 inverse action and reads the fixed reader. Its only source-dependent
initialization is one charged deck chosen by advice. Any compatible deck may be
used; D0/actions/naming/framing are fixed globally. For source u, emitted queried
slots q_i give exact constraints G(q_i)=E_i(u); compatible decks number (N-r_u)!.
Joint compatibility is exactly partial-bijection consistency of the union, which
is equivalent to pairwise consistency. Thus minimum deck advice states equal the
chromatic number of the incompatibility graph, or equivalently the exact deck
cover number. Canonical-product support is only a constructive upper bound.
See the pre-outcome [proof](../results/anticipatory_boundary_information_20261101/PROOF.md).

|Length|Sources|Canonical states|Compatible decks/source (lex order)|Advice optimum|Worst-case bits|Chosen-index entropy|Huffman expected bits|
|---|---:|---:|---|---:|---:|---:|---:|
{chr(10).join(table)}

Expected costs use ONLY uniform binary sources at EACH fixed length and the
frozen DP cover's first-compatible assignment. Index entropy bounds coding cost
for that assignment; expected cost is not minimized over all possible covers.
Known lengths have separate codebooks. One-state advice has an empty zero-bit
code; epsilon remains a source with120 legal initial decks. Cover witnesses,
all120 physical-deck masks and exhaustive incompatible-partition lower
certificates are retained, not merely an optimizer's claimed value.

For native83/A27 and30, same-prefix family20,21,22 yields first wire labels
43,42,44. Therefore at least3 advice states (2 worst-case bits) are required at
any fixed L>=2, by appending the same zero tail. Upper bound remains83! states,
414bits. Supplemental N7/A2 family00,01 gives2 states/1bit lower and13bits upper.
Only these8 literal length2 supplemental sources were evaluated: no native deck
or group enumeration/search. The lower prefix bound survives arbitrary internal
memory for deterministic causal advice machines that emit immediately; unrestricted
buffering permits zero advice by computing at EOF. The stronger deck-cover theorem
is restricted to the stated deck interface. No general optimal latency/memory claim.
N5 disjoint cages, inverse and re-encryption are newly proved, not assumed from837.

Original pre-outcome Git seal **{freeze['original_freeze_id']}** at
{freeze['original_freeze_UTC']}; [FREEZE](../results/anticipatory_boundary_information_20261101/FREEZE.json)
preserves its raw commit and source blobs/UTC through rebases. Pre-pilot repair
reseal **{reseal['original_freeze_id']}** at {reseal['original_freeze_UTC']} is separately
pinned. Start16:25:24UTC;
proof/interface and code seal precede17:10:24UTC. Every stage has a clock-before
and checkpoint-after receipt. No post-pilot scientific changes or smaller domain.

All14 faults were rejected and5 legal routes passed through the same constructor,
observer, decision, FULL Markdown renderer, report-first parser and independent
final consumer. Canonical-as-lower, wrong completion, pooled/free advice, omitted
empty/zero row, false optimum/bound/report/verdict and cap-as-exact earn interface/
integrity credit. Lawful A/B, whole-rule slot+label conjugacy, a real unused-slot
noncanonical deck and genuine no-change/empty/zero cases pass. The no-change route
repeats the lawful domain and naming supplies no null-sensitivity credit. The
paper noncanonical witness is G=[3,2,4,0,1] for source0; it differs from canonical
[2,3,4,0,1] only at unqueried slots and still emits0.

|Regenerated physical fault|Selected tiny wires changed /15|Trial rows fully checked|Consumer evidence categories|
|---|---:|---:|---|
{chr(10).join(physical)}

The cold pilot ran the COMPLETE1800-trial domain in both engines and regenerated
fixedD0 and POST physical faulty domains through the final consumer; every route
finished all semantic checks. No exception/hash/schema rejection earns mechanism
credit. Factor2 inclusive forecast {auth['factor2_inclusive_CPU_forecast']:.6f}CPU<600
was sealed before main. Main and empty-storage reconstruction matched all
{comparison['compared_bytes']}bytes of object, decision, full report and consumer.
All compatible sets/counts, covers, lower certificates and complete reports were
sealed before any A/B comparison. A chronologically moves physical decks; B
symbolically builds queried slots and partial-bijection completions. The third
consumer uses dictionary physical states and exhaustively verifies lower
certificates without optimizing. One author, shared mathematics, schema, DP and
renderer limit independence; this is not a blinded or human-independent study.

One pre-pilot POST constructor failed on an absent cover and earned ZERO physical
credit; explicit no-cover reporting was repaired and Git-resealed, then the
affected control repeated in new storage. Four complete unaffected feasible
routes were retained. An initial pre-pin artifact check also stopped at its
missing-receipt guard; the failed attempts remain in checkpoints/stdout/stderr.
No failed pilot or rebuild, startup stall/relaunch or post-pilot repair.
Conservative inclusive CPU charge is
{runtime['conservative_inclusive_CPU_seconds']}seconds, including180seconds preparation/
Git/delivery allowance and a20second finalizer/artifact/Git reserve. Structural
inclusive bounds:94796 physical/source occurrences,5700000 emitted/checked labels,
260000 transitions,21000000 graph/pair operations,867360 DP mask edges,
88000000 parser bytes and12000000 comparison bytes. These are bounds, not claimed
exact observed totals.25 complete catalogues include all controls, pilot and main;
the additional failed partial constructor is charged as a full26th catalogue.
[receipts](../results/anticipatory_boundary_information_20261101/RUNTIME.json) and
[checkpoints](../results/anticipatory_boundary_information_20261101/CHECKPOINTS.jsonl)
retain owned-child collection and timings. SIGINT forwarding/collection was
rehearsed on one newly created child; all supervised children are collected.
One serial worker, one-thread libraries, unchanged absolute754bootstrap and
absolute Python -I -S -B, non-login pipes, first-statement markers/faulthandler,
disabled inherited alarms and task-local temp/cache. No helper left running.

Bulk stays ignored with [manifest](../results/anticipatory_boundary_information_20261101/MANIFEST.json)
and exact regeneration. Shared ledger/map/README/AGENTS and other pending files
are untouched; no map build, subagents or other-clone write. No Eye/private/
historical answer, game/Steam/login/download/install/contact/post, process
inventory/intervention, settings/power/event logs. No natural-source likelihood,
actual key bits, label recovery, passive identifiability, family points or owner
recovery credit;98%+proven-equivalence gate unchanged/unused.

Historical810miss;822PILOT_TOO_SLOW;823/824native aggregateNOT_RUN;827frozen1188vs1494;
829original route failure/prepilot repair/six-new scope;834shared_split exception/
no later physical pair-law credit;835ALIAS_SCOPED/QUALIFIED_PARTIAL/full-pilot faults
NOT_RUN;838FAILED_REQUIRED_PILOT/no main/no cadence are unchanged.837 remains an
independent successful audit with cadence837,nextdue842;840 earns none by title.
EOF line now RESTS unless a conclusion-changing consumer justifies more work.

|Rank|Unstarted agent-only follow-up|Why / scope|
|---|---|---|
|1|Audit whether any pending research consumer actually needs a stronger EOF bound|Conclusion-changing triage only; otherwise keep EOF rested.|
|2|Compare deck compatibility and arbitrary causal-advice conflict graphs on a separately frozen finite language|Only if a concrete consumer needs the distinction; no continuation started.|
|3|Price minimum expected advice over all compatible covers under a supplied synthetic prior|Separate from this chosen-cover Huffman cost; no natural-source prior.|
|4|Derive a bounded-lookahead tradeoff under an explicitly charged output schedule|Requires new proof/interface; no general latency inference here.|
|5|Characterize joint slot constraints for overlapping copied intervals|Conditional extension, no fitted Eye naming or global-map assumption.|
|6|Classify fixed-reset causal aliases among reversal-conjugated deck actions|Requires explicit hypotheses; no new family coverage.|

NEXT: Triage the next non-EOF pending research question for a concrete,
conclusion-changing consumer; keep the EOF line rested.
'''
    (REPO/'notes/ANTICIPATORY_BOUNDARY_INFORMATION_20261101.md').write_text(note)
    pending=f'''# Step840 handoff — lane2

The fixed immediate-PRE deck interface has exact compatible-deck constraints and a proved advice-cover characterization, while canonical-product support supplies only an upper bound. All tiny counts, physical controls, cold pilot and independent reconstruction completed; native lower2bits/upper414bits is scoped to immediate output, and the EOF line now rests.

|Date / Tier / ID|Hypothesis|Result|Qualification|
|---|---|---|---|
|2026-11-01 / Tier1 /840 /Take1026 /new1032 /837-U1|Price anticipatory initial-deck advice under fixed sequential PRE interface.|Exact N5/A2 advice optima L0..3: {decision['optima']}; all1800trials/catalogue. [Report](../ANTICIPATORY_BOUNDARY_INFORMATION_20261101.md).|FINITE_INTERFACE_COMPLETE / ALIAS_SCOPED; canonical support is not a lower bound.|
|2026-11-01 /840-proof|Per-source queried slots and partial bijections determine compatible decks.|Joint compatibility iff pairwise, so exact deck-cover optimum equals incompatibility chromatic number. Native83/A27,30 family20/21/22 forces3states/2bits; upper414bits.|Arbitrary causal immediate-output prefix bound survives memory; buffering permits zero advice. No key bits or latency optimality.|
|2026-11-01 /840-controls|Controls must reach parsed full production reports.|14/14fault rejects,5/5legal passes; full pilot A/B plus2physical mutants; {comparison['compared_bytes']}sealed bytes equal main/rebuild.|Initial POST no-cover constructor exception retained/no credit, prepilot repair/reseal and affected-route repeat. One author/shared schema+DP+renderer; naming/nochange no null credit.|
|2026-11-01 /840-runtime|Inclusive scientific/delivery caps and preservation.|ConservativeCPU {runtime['conservative_inclusive_CPU_seconds']}<600;94796rows/5700000labels bounds. SIGINT rehearsal and all own children collected; no stalls/relaunches.|Pre-pin artifact guard failure retained; no failed pilot/rebuild or postpilot repair. No Eye input/text or recovery credit. Owner98%+equivalence unused.|
|2026-11-01 /840-admin|Preserve historical scope and rest EOF.|835partial/full-pilot faultsNOT_RUN;837independent success,cadence837,nextdue842;838failedpilot/no main/no cadence;810/822/823/824/827/829/834 qualifications unchanged.|No cadence by840title. Six follow-ups ranked, none started. EOF REST absent conclusion-changing consumer.|
'''
    (REPO/'notes/pending/step840_IDEAS_ROWS.md').write_text(pending)
    print(json.dumps(dict(verdict='FINITE_INTERFACE_COMPLETE',CPU=runtime['conservative_inclusive_CPU_seconds'],manifest_files=len(sizes),bulk_bytes=sum(r['bytes'] for r in sizes),optima=decision['optima'])),flush=True)
if __name__=='__main__': main()
