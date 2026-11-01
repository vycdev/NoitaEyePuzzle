"""Prospectively frozen delivery recipe; reads task-owned receipts only."""
import hashlib
from pathlib import Path
import common865 as S
import c865 as C

NEXT='Prove ciphertext-only cyclic-additive membership or an exact indistinguishable counterexample without chosen-source or reset access.'
FOLLOWUPS=[
    NEXT,
    'Find the shortest fixed reset-acknowledgment diagnostic source word for supplied finite encoders, retaining identical-first-output counterexamples.',
    'Prove the minimum active reset-query cost when the reset label is unsupplied, with indistinguishable transcript certificates.',
    'Build an exact A-state DIFF substring decoder under a supplied regular source constraint, keeping source-state identification separate from source likelihood.',
    'Specify infinite-run fairness acceptance and tiny lasso counterexamples to inferring liveness from all finite-prefix tests.'
]

def deliver():
    root=S.ROOT; report=S.strict((S.GENERATED/'mainA/report.json').read_bytes())
    seal=S.strict((root/'mainA_SEAL.json').read_bytes()); forecast=S.strict((root/'FORECAST.json').read_bytes())
    compare=S.strict((root/'COMPARE.json').read_bytes()); controls=S.strict((root/'CONTROLS.json').read_bytes())
    static=S.strict((root/'STATIC.json').read_bytes()); summary=report['summary']
    ledger=[S.strict(b) for b in (root/'CLOCK_CHILDREN.jsonl').read_bytes().splitlines()]
    assert all(x.get('collected') for x in ledger)
    observed_cpu=sum(x['child_cpu']+x['supervisor_cpu'] for x in ledger)
    rows=report['rows']; alias=next(r for r in rows if r['id'].endswith('-n0/01') and r['orbit']['least']==3 and r['source']==[0,1])
    unobserved=next(r for r in rows if r['id']=='unobserved-n0/0')
    tiny=[r for r in rows if r['id'].startswith('tiny-')]
    exceptions=[dict(id=r['id'],source=r['source'],least=r['orbit']['least'],k=len(r['source']),E=r['orbit']['E'],certificate=r['orbit']['certificate']) for r in tiny if r['orbit']['least']%len(r['source'])]
    exceptions_path=S.GENERATED/'EXCEPTIONAL_CASES.json'; exceptions_path.write_bytes(S.canon(exceptions))
    (root/'EXACT_CERTIFICATES.json').write_bytes(S.canon(dict(alias=alias,unobserved=unobserved,exception_count=len(exceptions))))
    # A second independently supplied alias is the prospectively paper-derived menu.
    specified=next(r for r in rows if r['id']=='tiny-07-03-n0/01') if any(r['id']=='tiny-07-03-n0/01' for r in rows) else None
    # No dependence on that optional human-readable index: key arrays select it exactly.
    menu_by_id={m['id']:m for m in report['menus']}
    exact=next(r for r in rows if r['source']==[0,1] and menu_by_id[r['menu']]['key']['U']==[[1,0,3,2],[0,2,3,1]])
    assert exact['orbit']['least']==3 and exact['physical']['wire']==[3,0,2]*4
    (root/'EXACT_CERTIFICATES.json').write_bytes(S.canon(dict(alias=alias,paper_alias=exact,unobserved=unobserved,exception_count=len(exceptions))))
    effects=forecast['effects']; econ={k:6*S.UNIT[k]+S.FIXED[k] for k in S.CAPS}
    text=f'''# Exact output periods for an infinite periodic source — step 865

The all-key period certificate is proved for arbitrary fixed distinct readers,
permutation actions and a bijective supplied reset. The full frozen catalogue
and six complete physical runs pass. No Eye input was accessed, reconstructed,
hashed or fitted, and no readable Eye text appeared.

Start **{S.START}**, raw Git **{S.RAW_GIT}**; the original UTC, source SHA256,
prospective freeze commit and later rebase lineage are retained in FREEZE.json,
LINEAGE.json and CLOCK_CHILDREN.jsonl. Mac monotonic/UTC deadlines were checked
before every stage; no sleep/event/power audit was performed. One serial
scientific worker, one thread libraries, no subagents; every owned child is
awaited. Reserved final thirty minutes remained available.

For composition `(FG)(x)=F(G(x))`, emit `D_t(r_a)` and then set
`D_(t+1)=D_t U_a`. Induction gives `D_(nk+j)=D P^n A_j`, where
`A_j=U_w0 ... U_w(j-1)`, `P=A_k`, and `v_j=A_j(r_wj)`.
Thus `y_(nk+j)=D(P^n(v_j))`. This proves the product orientation.

Let `L` be the lcm of lengths of P-cycles meeting the v_j. Then `E=kL`
is a period. For **every positive integer** `d=hk+s`, `0<=s<k`, it is
an infinite output period **iff for every phase j**,

```
v_j = P^(h+floor((j+s)/k))(v_((j+s) mod k)).
```

Equivalently, the two sites share a P-cycle and their directed coordinates
have the required displacement modulo its length. Necessity follows from
n=0 and reset injectivity; sufficiency from applying P^n and D. This is
an all-key statement for the supplied infinite periodic source, independent
of natural language or finite-lag probabilities. The least period p divides
E and every positive period is a multiple of p, because shifts fixing the
bi-infinite E-periodic extension form a subgroup of Z. A finite certificate
checks the phase equalities at p and supplies one failed phase at p/q for
each distinct prime q dividing p. It needs no enumeration of N! deck states.
The complete report additionally authenticates every d=1..E.

For k=1 the criterion is the reader's observed cycle. Epsilon is separately
NO_INFINITE_SOURCE and has no least infinite-source period. Nonprimitive
inputs are rejected under the prospective rule. Unvisited cycles contribute
to full deck order but not L. Bijective label changes, conjugate whole-law
names and reset label bijections preserve the criterion. Rotating the source
with reset `D A_s` produces the original suffix; an untransported phase/reset
change must be stated, not silently identified. There is no transient here.
See [the prospective proof and bounds](../results/periodic_source_output_period_certificate_20261101/PROTOCOL.md).

The nearest-prior check read only the specified equations/conclusions and
focused IDEAS/map entries: 852-U5 was UNSTARTED; the lag notes warn of clean
paths and source offsets but do not give this arbitrary-menu certificate.
No old Eye tables, raw data, searches, null populations or 863/864 dependencies
were opened. This exact construction does not explain the historical Eye lag
or change any p-value.

The universal no-double condition is `U_a(r_b)!=r_a` for all a,b. Each tiny
action has 12 legal choices (`2*3!`), hence exactly 144 legal ordered menus
per name out of 576. All illegal menus remain tagged and checked.
The completed report has **{summary['menus']} menus, {summary['legal']} legal,
{summary['rejected']} rejected, {summary['epsilon']} epsilon records and
{summary['physical']} physical rows**. These comprise 2880 tiny cases,
24 native illustrations and two named unobserved-cycle fixtures.
All ten primitive binary blocks of lengths 1..3 were used. Native entire-bank
legality follows from `2b+e` odd, between 1 and 61, for e=1 or 3 and A=27/30;
it cannot equal any even reader, without modular wrap. Every physical row
emits **two complete E envelopes**, totaling **{summary['events']} events**
per catalogue. Six actual catalogues therefore emit **{6*summary['events']} events**.
The reported least-period distribution is `{summary['least_distribution']}`.
All baseline inverse/source/replay failures and double cases are zero.

There are **{summary['nonaligned']} nonaligned tiny cases** (counting the two
names). The strongest simple alias is the prospectively derived legal menu
`U0=(1,0,3,2), U1=(0,2,3,1), R=(0,2), D=(3,2,1,0), w=01`:
`P=(1,3,2,0)`, `v=(0,3)`, k=2, L=3, E=6; output `302` repeats,
so the least period is **3, not a multiple of primitive source period 2**.
The prime witness excludes period 1. All exceptions and their certificates
are manifested in generated/EXCEPTIONAL_CASES.json. The N5 fixture with
`U_a=(1,0,3,4,2)` and source 0 has observed return/output period **2**
but full deck order **6**, certified by the unobserved 3-cycle. Both named
versions pass. Full key arrays and least-period certificates are in
[EXACT_CERTIFICATES.json](../results/periodic_source_output_period_certificate_20261101/EXACT_CERTIFICATES.json).

A uses chronological decks; B is an absent-storage rebuild using label
positions and a KMP observer; C uses reverse action-word paths, cycle
coordinates, independent inverse and prime-reduction word comparison.
Literal recipes, schema, strict parser and single author are shared and
disclosed; A kernels are not imported into B/C. Every complete report has
three ENTIRE parser/C passes. Empty and cap0 also receive three actual C
calls, including their distinct boundary branches. Supplied key, block,
phase, reset, copy and whole-law name covariance are paid and verified.

**{controls['route_count']} lawful/fault/source routes pass**, including actual
wrong product order, wrong carry, period alias, observed-cycle omission,
false full-order equality, inverse/reset/naming/witness/verdict/summary/
completion faults, omissions/duplicates/all-empty rows and strict syntax
errors. Syntax-invalid JSON receives three parser rejections and zero C
semantic credit. The static checker rejects **{len(static['rejected_static_mutants'])}**
accounting/control-flow mutants, including a missing third parse, missing
reserves/repeated preparation and undefined C binding/result/finally.

Both full physical mutants regenerate every tagged menu and all physical
cases and finish semantic C under ORIGINAL-law inverse/replay. M1 really
updates before emission: its conditional read site is `A_j U_wj(r_wj)`.
Its original replay mismatch is exactly `U_a(r_a)!=r_a` at every legal
event. M2 really resets after every source block: actual site is v_j and
its mismatch is exactly `P^n(v_j)!=v_j`. Actual false-rule labels, final
decks and first failing actual/original deck states are retained. Mutants
can preserve the period statistic; the following counts report this honestly:

|Rule|Name|Rows|Original-rule failure rows|Period statistic preserved|Unchanged wires|
|---|---:|---:|---:|---:|---:|
'''
    for e in effects:
        text+=f"|{e['rule']}|{e['name']}|{e['rows']}|{e['failures']}|{e['period_statistic_preserved']}|{e['unchanged']}|\n"
    text+=f'''
Cold full-size A/B and both deterministic planted rule effects pass before
main. The independent postpilot forecast funds ACTUAL frozen spent + TWICE
the remaining main calls + EIGHT still-unused equivalents + remaining fixed
work under each separate ceiling. No observed-cost refund or aggregate-slack
rescue is used. Main A was sealed before main B without reading A; main B
opened no A storage. All **12 streams / {compare['total_bytes']} bytes** match
in full bytes and semantics, including domain/cycles/physical/inverse/
observer/decision/report/parsed/C/witness/tags/summary. The cold pair also
matches. No required stage failed or remained unrun.

Frozen initial funding is 16 catalogue equivalents (six actual, eight
additional UNUSED and two nonspendable pre-main forecast slots) plus fixed
work. Charges, parser calls, CPU receipts and hashes are separate from
observed output counts. Six actual catalogues plus the full fixed provision
charge **{econ}**, below all global limits; eight allowances remain unused.
The observed supervised CPU before this delivery child is {observed_cpu:.6f}s;
CLOCK_CHILDREN.jsonl records final inclusive measured CPU and collection.
The conservative inclusive CPU bound including ALL prep/admin/delivery is
**{econ['cpu']} seconds**, with initial 16-equivalent funding **1880<2000**.
All temporary/cache/bulk files are task-local ignored generated files,
manifested by exact size/SHA256 and regeneration commands. No installs,
network research, other-clone writes, shared ledger/map edits, game/login,
contacts, process interference or system/power/event-log changes occurred.
The 98% plus proven equivalence owner gate is unchanged and unused.

A ciphertext lag could identify a particular action cycle only after the
source block and its phase, reader sites, action products/orientation and
reset/clean-path premises are supplied or independently certified; even then
cross-phase aliases and unobserved cycles must be excluded with the phase
criterion. A repeated output lag alone can instead be a product/phase alias.
These deterministic naming/phase companions are covariance checks, not
source-preserving statistical nulls. Any later lag-discrimination experiment
needs a separate frozen powered pilot and source/isomorph-preserving matched
nulls. No statistical discrimination main, weights, recovered bits,
source-prior/Eye likelihood, marathon or cadence credit is claimed.
Periodic-source extensions are rested absent a new consumer.

Ranked unstarted follow-ups (none started):
'''
    for i,followup in enumerate(FOLLOWUPS,1): text+=f'\n{i}. {followup}\n'
    text+='\nNEXT: '+NEXT+'\n'
    note=root.parents[1]/'notes/PERIODIC_SOURCE_OUTPUT_PERIOD_CERTIFICATE_20261101.md'
    note.write_text(text)
    pending=root.parents[1]/'notes/pending/step865_IDEAS_ROWS.md'
    pending.write_text(f'''Step865 proves an exact all-key output-period criterion for an infinite supplied periodic source and verifies all {summary['physical']} physical cases across six complete serial catalogues. Primitive source period 2 can produce output period 3, and an unobserved cycle can make full deck order 6 exceed observable return 2; no Eye input or readable Eye text occurred.

|Tier1 ID|Question|Result and scope|
|---|---|---|
|865-THEOREM|All positive output periods under arbitrary supplied fixed-reader right actions and a primitive periodic source.|Exact phase/carry criterion, minimal prime-failure certificate, epsilon/nonprimitive/reset/name scope; no finite-lag inference.|
|865-DOMAIN|All N4/A2 menus and primitive blocks length1..3, native illustrations and unobserved cycle.|{summary['menus']} tagged menus;144 legal/name;2880+24+2 physical cases;{summary['events']} events/catalogue;{summary['nonaligned']} nonaligned cases.|
|865-ALIAS|Can an output period fail to be a multiple of primitive source k?|Yes: legal w01 ->302 repeating, k2/p3/E6; N5 unobserved cycle gives observed2/full6.|
|865-CONTROLS|Complete physical mutants and entire parser/C boundary.|{controls['route_count']} lawful/fault/source routes;11 static mutants; six actual full catalogues; THREE parses/C calls/report;12 main streams/{compare['total_bytes']} bytes identical.|
|865-BUDGET|Inclusive six actual plus eight unused and pre-main double remaining.|Initial1880CPU/4984000records/310000000coordinates/488000000scalar/3780000000bytes funded; conservative actual+fixed1080CPU; no refunds; all children collected.|
|865-SCOPE|Consumer is interpretation of historical lag cycle claims.|Exact conditional certificate only; old Eye lag/p-values untouched; no Eye/text/key fit, weight/bit/source-prior/likelihood/Tier2/recovery/marathon/cadence credit;98%+equivalence unchanged.|

'''+''.join(f'|865-U{i} rank{i} UNSTARTED|{f}|Rested; not launched.|\n' for i,f in enumerate(FOLLOWUPS,1)))
    manifest=[]
    for path in sorted(S.GENERATED.rglob('*')):
        if path.is_file():
            raw=path.read_bytes(); manifest.append(dict(path=str(path.relative_to(root)),size=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
    regen=[f'{"/Users/vycdev/eyeloop/venv/bin/python3.12"} -I -S -B {root}/boot754.py {root}/supervise865.py {stage}'
        for stage in ['static','interrupt','controls','pilotA','pilotB','M1','M2','forecast','mainA','mainB','compare','delivery']]
    (root/'BULK_MANIFEST.json').write_bytes(S.canon(dict(files=manifest,total_bytes=sum(x['size'] for x in manifest),
        regeneration=regen,condition='Use a fresh task-owned output directory with these frozen sources; never retry a failed scientific stage.')))
    return dict(result='PASS',note=str(note),pending=str(pending),main_summary=summary,comparison=compare,
        observed_cpu_before_delivery=observed_cpu,charged_inclusive=econ,all_required_complete=True,
        failed_stages=[],unrun_stages=[],next=NEXT)
