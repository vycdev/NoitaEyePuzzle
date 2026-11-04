"""Requested report, side-lane handoff and ignored-bulk manifest only."""
from m73_1007_common import *
def main():
    recount=read(R/'RECOUNT1007.json');assert recount['label']=='PASS'
    props=read(R/'PROPOSALS1007.json')['rows']+[read(R/'PROPOSALS1007_ADDENDUM_R4.json')['row']]
    screen={x['index']:x for x in read(R/'SCREEN1007.json')['rows']};screen[12]=read(R/'R4_SCREEN1007.json')
    pilot={x['proposal']:x for x in read(R/'PILOT1007.json')['rows']+read(R/'R4_PILOT1007.json')['rows']}
    gates={x['proposal']:x for x in read(R/'GATE1007.json')['rows']};eyes={x['proposal']:x for x in read(R/'EYE_RESULTS1007.json')['rows']}
    ngate=sum(x['passed']for x in gates.values());neye=sum(x['eye_calls']for x in eyes.values());ekeys=sum(x.get('keys',0)for x in eyes.values())
    if ekeys:assert (R/'EYE_WITNESSES1007.json').exists()
    verdicts=[]
    for p in props:
        j=p['index'];s=screen[j];pi=pilot.get(j);g=gates.get(j);e=eyes.get(j)
        verdict=e['label']if e else g['label']if g and not g['passed']else'PILOT_PASS_DEFERRED_GATE_CAP'if pi and pi['passed']else pi['label']if pi else s['label']
        verdicts.append(dict(index=j,id=p['id'],novelty=p['novelty'],title=p['title'],verdict=verdict,failed=s['failed_properties'],screen=s['label'],pilot=pi['label']if pi else'NOT_ELIGIBLE',gate=(str(g['qualifying'])+'/4')if g else'NOT_RUN',eye_keys=e.get('keys')if e else None))
    write(R/'VERDICTS1007.json',dict(rows=verdicts,proposal_count=len(props),new_scoped=9,compatible=sum(x['label']=='MECH_COMPATIBLE'for x in screen.values()),incompatible=sum(x['label']=='MECH_INCOMPATIBLE'for x in screen.values()),gate_passes=ngate,eye_runs=neye,eye_keys=ekeys))
    # Only task-owned generated storage is inventoried. It contains public
    # synthetic texts and the one earned saved Eye packet, never private data.
    bulk=[]
    for p in sorted(G.rglob('*')):
        if p.is_file():bulk.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
    manifest=R/'GENERATED_MANIFEST1007.tsv';manifest.write_text('path\tbytes\tsha256\n'+''.join(f'{x["path"]}\t{x["bytes"]}\t{x["sha256"]}\n'for x in bulk))
    calls=[json.loads(s)for s in(R/'CALLS1007.jsonl').read_text().splitlines()]
    account=dict(start_utc=START.isoformat(),checkpoint_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=elapsed(),conservative_machine_seconds=elapsed()+300,overlap_allowance_seconds=300,native_census_seconds=sum(c['seconds']for c in calls),max_active_workers=2,primary_serial=True,all_own_helpers_completed=True,hard_awake_cap=14400,machine_cap=18000,bulk_files=len(bulk),bulk_bytes=sum(x['bytes']for x in bulk),manifest_sha256=sha(manifest),stop='All six authorized gates and their earned one-call Eye domains completed. Explicit maximum6gates binds; two other pilot-pass hypotheses remain unsubmitted. No budget padding or repeat Eye run.',research_goal_met=len(props)>=12 and ngate>=2 and neye>=2)
    assert account['awake_seconds']<14400 and account['conservative_machine_seconds']<18000
    write(R/'ACCOUNT1007.json',account)
    ggrades=[g for r in gates.values()for g in r['grades']];pgrades=[g for r in pilot.values()for g in r['grades']]
    gatecorrect=[g['correct']for g in ggrades];null_count=sum(len(x['nulls'])for x in gates.values());nullkeys=sum(x['null_keys']for x in gates.values())
    actual_nominal=sum(x.get('nominal_keys',0)for x in eyes.values());reads='No readable Eye text appeared.'if not ekeys else'An actual legal Eye candidate appeared; see EYE_WITNESSES1007 and its separate-code review.'
    table=['|Proposal|Scope|Screen|Pilot|Gate|Eye/final verdict|','|---|---|---|---|---|---|']
    for r in verdicts:table.append(f'|{r["id"]}|{r["novelty"]}|{r["screen"]}|{r["pilot"]}|{r["gate"]}|{r["verdict"]}|')
    physical=['|Proposal|Copies per plant (of 18)|Labels per plant|Pearson per plant|Failed properties|','|---|---|---|---|---|']
    for j,s in sorted(screen.items()):
        fs=[p['facts']for p in s['plants']];physical.append(f'|{props[j]["id"]}|{fs[0]["copies"]}, {fs[1]["copies"]}|{fs[0]["labels"]}, {fs[1]["labels"]}|{fs[0]["pearson"]:.3f}, {fs[1]["pearson"]:.3f}|{", ".join(s["failed_properties"])or"none"}|')
    note=f'''# Marathon73: bounded-key decode attacks, step1007, lane2

{reads} The single earned Eye call for each of {neye} mechanisms
returned {ekeys} legal keys, covering {actual_nominal:,} nominal complete-key
tuples in total. All {4*neye} actual-parent null calls were complete and empty.
These are finite exact-model results, not a broad family exclusion, recovered
Eye source, independent cipher SIGNAL or Tier2 promotion.

Start: {START.isoformat()}. At the report checkpoint: {account['awake_seconds']/60:.3f}
awake minutes and {account['conservative_machine_seconds']/60:.3f} conservative
machine minutes, including a 300 second allowance for short overlapping helper
work. At most two active workers; the main census is serial. Clock basis is
UTC elapsed on the owner-declared never-sleep Mac, with native monotonic call
caps. No power/event-log audit occurred. CLOCK1007 and RESOURCE_POLICY1007
retain stage boundaries and the brief second-worker R4 preparation interval.

The original 12 proposals, pins and required replays were pushed before the
first plant. The 991 A4/A27 gate plant reproduces its exact witness; the 996 pilot
reproduces its complete 27-key set. Both pass, with no replay repair. Packet
SHA 92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f
was metadata only until the earned Eye stage. The 933 frame, 959 NULLS_SOUND
builder and 991/993/984/996 consumers are pinned by commit and SHA.
Stage 0 pinned the 959 builder code and FRAMING_SOUND receipt; its separate
NULLS_SOUND companion metadata receipts are recorded in the later
PINS_NULL_EVIDENCE_ADDENDUM before Eye access. The initial pin receipt is
preserved; no builder, null law or frozen setting changed.
A later synthetic-only supplement reuses that 996 case and replays the second
plant and both nulls, covering the full exposed two-plant/two-null pilot pair.
All four exact key sets match; it earns no fresh gate credit or extra Eye run.

Four previously unused reasoning roles of this executor are orthodontic
archwire technician, polymer extrusion die toolmaker, numismatic die-link
analyst and fountain-pen feed designer. No agents were spawned. Final count:
13 proposals, 9 scoped NEW and 4 extensions. Every initial proposal quotes its
nearest IDEAS row; the later novelty addendum credits earlier rolling sums,
finite memory, right cocycles, cubic naming and exclusion codes. This is
concrete local formula/prior novelty, not 13 independent abstract families or
worldwide invention. No leading-family crib menu or naming-wall formulation
was proposed or run; no 188-letter guess is supplied to any consumer.

R4 was added and pushed before its own plants and before any pilot answer,
within the 55 minute proposal deadline. It explicitly extends the earlier
width-four rolling sum. The pre-answer algebraic proof showed that six
history-rank variants share ciphertext support, so the frozen diversity
priority preferred R4 over SQ3/CARRY. The original catalog and original pilot
code/binary remain preserved. No answer or Eye result selected that change.

{chr(10).join(table)}

Every proposal received exactly two fixed 933 framed public-prose plants, with
18 copied 34-letter passages preceded by six copied letters and all 36 reset
forks. Every used character is from a literal pinned public-book window;
fork/copy joins are disclosed conditioning, not continuous natural documents.
Screen compatibility requires both plants: at least 16 of 18 shifted equality patterns,
all 83 labels, no adjacent doubles, all 36 forks and Pearson at most 159644/1027.
There were eight compatible and five incompatible mechanisms. The failures
are loss of shifted patterns (LEAK/ACC), concentration plus missing labels
(HOMO/PHASE), and concentration alone (EXCL). No encrypted plant was redrawn.

{chr(10).join(physical)}

The full 49 position E1/W1 mask 24=,4!=,4=,4!=,13= is reported for every
natural screen plant and never filtered. None of the 26 natural screen plants
matches it completely. R4 has a separate controlled two-substitution witness
for that mask, which is not a natural-source plant or an all-nine joint-source
claim. The natural hidden-text hypothesis remains unresolved.

The integrated rank models maintain a sum modulo 83 and three or four overwritten
plaintext-history letters. Current-letter rank is always a bijection, and
the nonzero step proves no doubles. AFF uses a right-updated affine register
whose common suffix gives one affine output relabelling; its finite keyword
is paid. Original complete domains are 11,118,887,334 keys (33.37 bits), all
u/v/w,m,q,b fields included. R4 has 16,946,940 keys, with drift 27..56; its
step is drift+current_letter-oldest_letter in 1..82 before nonzero scaling.
Every model fixes A27 and cube-plus-bias numeric output names. No 83! naming,
arbitrary action table, hidden corpus offset, extra seed or reset freedom is
unpaid. Every call cap is 1,200 seconds on one worker, below the 30 minute Eye cap.

ALGEBRAIC_SCOPE1007 proves the exact block shortcut: after inverse cubic
naming, noninitial differences in the integrated models must be m times
1..27. A failed (m,b) block eliminates every keyword/reset phase. A passing
block has exactly 531,441 legal keys for the common-opening frame; different
first letters prove nontrivial plaintext equivalence. Thus the rank variants
are different language filters, not independent structural evidence. Exact
nominal accounting includes analytically rejected blocks; it is not a claim
that every tuple was individually visited. AFF is fully enumerated without
this shortcut; its pilot calls take 366.231–405.033 seconds.

The same fixed smoothed integer trigram table, trained only on public books
4980/2917, ranks complete legal plaintexts. Ties choose the smallest key;
the best 8 witnesses and the exact total legal-key count are retained. No
illegal plaintext projection or expected book/key reaches the consumer.
There are 32 fresh full-size physical roundtrip controls, 32 contiguous exact
key-set comparisons and 8 Cartesian set comparisons; 24/24 injected faults are
detected. Four earlier contiguous controls are retained duplicates from the
failed pre-pilot optimization rehearsal, with no additional coverage credit.

All eight pilots pass 2/2: {len(pgrades)}/{len(pgrades)} qualifying,
{sum(g['exact']for g in pgrades)} exact. All 16 pilot nulls exhaust zero keys.
All outputs of the original cohort and the separate R4 cohort were sealed
before evaluator answer reads. Separation is procedural in this executor,
not an independent human or OS blind.

GATE1007/EYE_RUN1007 were pushed as
{read(R/'GATE_PUSHED1007.json')['commit']} before any fresh gate plant.
Four fresh books are PG72040 (Dorothy Dale's engagement), 72041 (A woman's
debt), 72042 (The Corning Egg Farm book) and 72043 (Engineering reminiscences).
IDs and raw/exact/collapsed hashes are disjoint from the frozen public corpus
inventory and inherited reservations. Forbidden concurrent 1004/1006 paths
were never opened; undisclosed uncommitted choices cannot be audited.
Books are shared across mechanisms with distinct frozen seeds; no
across-mechanism book independence is claimed.

{ngate}/6 gates pass, with {sum(g['qualifies']for g in ggrades)}/24 qualifying
and {sum(g['exact']for g in ggrades)}/24 exact plaintexts. Selected character
counts range {min(gatecorrect)}–{max(gatecorrect)}/1027. All {null_count} matched
gate nulls have {nullkeys} legal keys. Every selected residual has an explicit
legal-key exact all-message re-encryption certificate; unique cases recover
exactly. All eight outputs per mechanism and the complete fresh cohort were
sealed before answers. No gate/model/framing/budget/success rule was retuned.

Before each earned Eye call, four actual-parent nulls are independently
certified using seeds 1007900000+4*j+i, original proposal index j. They keep
body histograms, openings/forks, no doubles, 18 detected isomorphs and borders.
All four full searches are sealed and empty before that mechanism's single
Eye call. Actual packet bytes were authenticated only after gate passing.
No alternative numbering, partial input, crib fit, longer budget or repeated
Eye search was used. SQ3 and CARRY remain only in REQUEST_DRAFT_1007,
unsubmitted, because the explicit maximum six gates binds.

The separate-code recount is PASS: {recount['all_search_calls']} search calls,
{recount['census_calls']} complete-domain/control censuses,
{recount['physical_witnesses_reencrypted']} physically re-encrypted witness
instances, {recount['source_characters_replayed']:,} literal source characters,
and {recount['null_certificates']} null certificates. Caps: {recount['caps']}.
It rebuilds every screen/statistic, finite-set result, source window, fault,
qualification, retained coverage count and output seal. It does not launch
another Eye decode. Returned witnesses are re-encrypted; millions of other
legal key alternatives are counted, not all emitted as text witnesses.

REPAIRS1007 retains the pre-pilot optimization error: a shared-first-glyph
assumption rejected arbitrary random control packets. The corrected solver
decodes each reset body's first letter from its own glyph and common phase;
all seven original control suites then pass. The failed call stays retained.
Initial campaign syntax and a premature no-input launch were corrected
before any solve; no scientific packet or successful call was repeated.
The old pilot-freeze prose placeholder is preserved, with its exact integer
domain authoritative. R4 dispatch/scaffolding were developed before its
answer reveal and before fresh gate freezing; the original pilot is unchanged.

Only task-named scripts/results, this note and step 1007 pending handoff are
authored. Shared IDEAS, AGENTS, README and research-map files are untouched.
Push conflicts were handled by rebasing onto shared main. All bulk/temp/cache
writes are repository-local; no private fixture/historical Eye answer, game,
save, login, package install, external post/contact, unrelated-process action,
power/event log or persistent setting change occurred. All helpers completed.
Generated bulk has {len(bulk)} files/{sum(x['bytes']for x in bulk):,} bytes in the
ignored manifest. REPRODUCE1007 documents the tested preparation helper and
optional exposed synthetic replay, never an Eye rerun.

NEXT: Build and gate an AFF quotient decoder over six paid non-cubic output charts.
'''
    (ROOT/'notes/MARATHON73_DECODE_ATTACKS_20261104.md').write_text(note)
    summary=f'Marathon73 proposed 13 bounded-key puzzle attacks, 9 scoped new; eight passed structure and pilots, and {ngate} fresh gates authorized {neye} single Eye runs with {ekeys} keys. No readable Eye text appeared; five structure failures and two gate-cap deferrals remain explicit, with exact equivalence certificates and a separate-code recount.'
    handoff=['# Step1007 Tier1 rows — lane2','',summary,'','|Tier|ID|Puzzle hypothesis / finite scope|Verdict|Receipt|','|---|---|---|---|---|']
    for v in verdicts:handoff.append(f'|1|1007/{v["id"]}|{v["title"]}; {v["novelty"]}; frozen bounded-key A27/933 numeric chart, no crib.|{v["verdict"]}; failed screen properties: {", ".join(v["failed"])or"none"}.|notes/MARATHON73_DECODE_ATTACKS_20261104.md; results/marathon73_1007_20261104/VERDICTS1007.json|')
    handoff+=['','NEXT: Build and gate an AFF quotient decoder over six paid non-cubic output charts.']
    (ROOT/'notes/pending').mkdir(parents=True,exist_ok=True)
    (ROOT/'notes/pending/step1007_IDEAS_ROWS.md').write_text('\n'.join(handoff)+'\n')
    clock('stage5_report_and_handoff_checkpoint',gate_passes=ngate,eye_runs=neye,eye_keys=ekeys)
if __name__=='__main__':stage('stage5_close_artifacts',main)
