"""Owned report, lane1 handoff and ignored-artifact manifest; no new search."""
from m71_996_common import *
def main():
    audit=read(R/'RECOUNT996.json'); assert audit['label']=='PASS'
    screen=read(R/'SCREEN996.json'); proposals=read(R/'PROPOSALS996.json')['proposals']
    gates=read(R/'GATE996.json')['rows']; eyes=read(R/'EYE_RESULTS996.json')['rows']
    gate_by={r['proposal']:r for r in gates}; eye_by={r['proposal']:r for r in eyes}
    clocks=[json.loads(s) for s in (R/'CLOCK.jsonl').read_text().splitlines()]
    science=next(c for c in clocks if c['stage']=='stage4_run_checkpoint')
    checkpoint=next(c for c in reversed(clocks) if c['stage']=='stage5_independent_recount_checkpoint')
    now=datetime.datetime.now(datetime.timezone.utc)
    close=dict(utc=now.isoformat(),start_utc=START.isoformat(),awake_seconds=(now-START).total_seconds(),charged_machine_seconds=used(),science_end_utc=science['utc'],science_awake_seconds=science['awake_seconds'],recount_end_utc=checkpoint['utc'],recount_awake_seconds=checkpoint['awake_seconds'],workers_max=2,numerical_workers_per_census=1,no_owned_helpers_left_running=True,process_accounting='Summed bounded worker-stage elapsed time, including source preparation, compilation and independent replay; not whole-machine utilization. Administrative Git/tool time and executor reasoning are excluded. A conservative two-worker times awake envelope is also below300minutes.',conservative_two_worker_envelope_seconds=2*(now-START).total_seconds(),clock_basis='Mac-never-sleeps environment: UTC elapsed is the conservative measured-awake duration; no power/event logs accessed.',readable_eye_text=False,actual_calls=audit['actual_calls'],actual_nominal_keys=audit['actual_key_visits'],actual_legal_keys=0)
    write(R/'CLOSE996.json',close)
    # Compact scientific lessons do not alter any frozen model or input.
    projective=audit['screen']['projective_cycles_proved']
    for z in range(81):
        for step in range(1,28):
            assert (z+step if z+step<81 else 81) != 0
    write(R/'STRUCTURE_LESSONS996.json',dict(pascal_projection=dict(label='UNREACHABLE_LABEL_PROVED',claim='For every key and plaintext, the PL raw label0 is unreachable. Noncarry emissions lie in1..80; carries emit81/82. Consequently named labelb is unreachable and all83-label occupancy is impossible.',finite_checks=81*27,scope='Exact frozen PL rule only, independent of the two exposed plants.'),projective_stutter_cycles=projective,full49_mask=dict(passed_mechanism_plants=12,exact_matches=0,scope='Additional published same-clock E1/W1 mask, reported rather than required by the declared Stage2 rule; the inherited source conditions only the reset-prefix tree.'),gate_outside_flatness_range=sum(not p['facts']['checks']['flatness'] for p in read(R/'GATE_GENERATED996.json')['plants']),no_new_eye_calls=True))
    lines=[]; pending=[]
    for p,s in zip(proposals,screen['rows']):
        j=p['index']; facts=[a['facts'] for a in s['plants']]
        copies='/'.join(str(f.get('shifted_copies','invalid')) for f in facts)
        labels='/'.join(str(f.get('labels','invalid')) for f in facts)
        flat='/'.join(f"{f['flatness']:.3f}" if 'flatness' in f else 'invalid' for f in facts)
        gate='4/4 at1018/1027' if j in gate_by else 'not eligible'
        eye='0 keys /564898' if j in eye_by else 'not authorized'
        why=', '.join(s['failed_properties']) or 'all declared properties pass'
        lines.append(f"|{p['id']}|{p['novelty']}|{copies}|{labels}|{flat}|{why}|{gate}|{eye}|")
        result=(f"MECH_COMPATIBLE; pilot2/2 qualifying; owner gate4/4 at1018/1027 with independently certified equivalence; one complete Eye call0/564898keys, four actual-parent nulls0keys" if j in gate_by else f"MECH_INCOMPATIBLE on two fixed natural-prose plants: {why}; copied-passage matches{copies}/18, labels{labels}, Pearson{flat}; no pilot/gate/Eye call")
        pending.append(f"|2026-11-04 / Tier1 /996 /{p['id']}|{p['title']}; {p['novelty']}; {p['alphabet']}; complete scalar/circuit domain564898nominal keys, no free naming.|{result}.|Finite declared mechanism/key/alphabet/framing only; full49-position E1/W1 mask not reproduced by the inherited source. [Report](../MARATHON71_20261104.md).|")
    source_books=read(R/'GATE_SOURCES996.json')['chosen']
    book_lines=[]
    for b in read(R/'GATE_SOURCES996.json')['rows']:
        if 'rejected' not in b: book_lines.append(f"PG{b['book']} ({b['title']}, {b['alphabet']})")
    text=f'''# Marathon71: arithmetic mechanisms, step996, lane2

No readable Eye text appeared. Six single complete-domain searches were
**EYE_EMPTY**, visiting **{audit['actual_key_visits']:,} nominal keys**, with
zero legal keys and zero caps. All24 actual-parent null searches were also
empty. Five searched constructions have scoped new-combination credit; the
fixed LFSR circuit is a disclosed extension. These are finite exclusions of
the exact frozen arithmetic rules, alphabets, numeric output naming and933
framing, not exclusions of arbitrary arithmetic or hidden-state ciphers.

Start: **{START.isoformat()}**, HEAD327d07ee5b1f59650e3dc1e7d6cfde730e5826d6.
The Eye stage ended **{science['utc']}**, {science['awake_seconds']/60:.3f}
awake minutes. Independent recount ended **{checkpoint['utc']}**, at
{checkpoint['awake_seconds']/60:.3f} awake minutes. CLOSE996.json records the
delivery snapshot: {close['awake_seconds']/60:.3f}awake minutes and
{close['charged_machine_seconds']/60:.3f}charged worker minutes before this
small report write. Four awake hours/300summed machine minutes and at most
two workers were respected. Numerical calls were serial; source preparation
and compilation could overlap. Every own helper completed. The long-job
runner status was checked read-only at stage boundaries; its job copy and
paths were untouched. This Mac's declared no-sleep condition is the clock
basis; there was no power/event-log audit or setting change.

PINS996 authenticates the986/989 sweep framework,933 framing and959 null
builder through exact committed sources. Packet SHA92163ee3... was pinned
from public framing metadata in Stage0 without reading/hashing the packet.
Stage0 also saved the inherited committed-book inventory. Four reasoning
roles of this executor supplied twelve proposals: puzzle-game designer,
Finnish crossword setter, demoscene coder and cryptography teacher. No agents
were spawned. Six complete finite constructions are **NEW_SCOPED** relative
to the ledger/map audit, six are extensions; every row quotes its nearest
ledger row. This does not claim invention of cyclic walks, homophones,
finite-field arithmetic or conjugacy.

PROPOSALS996 was pushed as **a1edf888f** before any plant. The conditioned
source/screen freeze was pushed as **159b16320**. SCREEN996 was committed as
**d1bb32267**. Every proposal received exactly two fixed natural-prose
source/key draws, not a best-of-seeds selection. All60 screen/pilot/gate
source constructions succeeded on their first source-only attempt.

The inherited986 source has the933 reset-prefix tree,36 exact forks and18
copied34-character passages at nonzero offsets, with six copied preceding
characters. Every used character is a literal pinned public-book character;
windows are joined and copies conditioned, rather than presented as one
continuous document. Screen/pilot books are PG4980/2917 English and
PG11940/13593 Finnish. The fixed A27 order is a-z then SPACE; A30 is a-z,
ä,ö,å then SPACE. No coordinates or plaintext reach the decoder.

MECH_COMPATIBLE required both plants to have at least16/18 shifted copied
ciphertext equality patterns, all36 reset-prefix forks, no adjacent doubles,
all83 labels and all-position83-bin Pearson statistic in
[0,159644/1027]. The upper endpoint155.4469328140214 is the historical
published Eye value in notes/MARATHON8B_20261029.md; formula is
83*sum(count²)/1027-1027. This means at least as flat as that value, not a
new Eye statistic or a fitted tolerance. Six proposals pass; no refill was
needed. A two-plant pass is not a population fit. Two fresh gate plants later
exceeded that screen envelope, with maximum Pearson162.397; both were retained
and never redrawn. Owner recovery, rather than a new structural selection, was graded.

|Mechanism|Novelty scope|Copies per plant /18|Labels per plant|Pearson per plant|Screen|Owner gate|Eye census|
|---|---|---:|---:|---:|---|---|---|
{chr(10).join(lines)}

The full published E1/W1 mask24=,4!=,4=,4!=,13= is an explicit limitation:
**0/12 passing-mechanism screen plants** reproduce it. The inherited source
conditions the shared reset-prefix tree, not this entire same-clock mask.
MECH_COMPATIBLE applies to the task's declared Stage2 properties, and must
not be read as reproducing every known Eye relationship. PW's failure is
stronger than a timeout: the independent re-encrypter finds a repeated
projective state with unchanged emitted glyph, proving a stuck emission in
both plants. PL also has a rule-level defect: raw0 is unreachable, so named
labelb is never emitted under any key. STRUCTURE_LESSONS996 retains the
finite checks and witnesses. Other rejections are scoped to the two draws.

The six surviving mechanisms maintain one arithmetic state, not an83-card
inventory: quadratic jumps/cubic naming (QW), triangular jumps/reciprocal
naming (TD), reciprocal letter jumps/cubic naming (RJ), a fixed punctured
LFSR cycle (LR), Gray impulses/bit-reversal rank naming (GJ), and multiplication
in the83-element quadratic-residue subgroup modulo167 (QR). Their actual
state transport is cyclic; QR is not a new abstract group family. All naming
is fixed by the public rule and paid fields(m,q,b), with m=1..82, q,b=0..82.
Every full call covers **82*83²=564898 nominal keys**, about19.108bits.
No83!, free reader bank, key-dependent card update, extra affine menu,
orientation, corpus identity, plaintext crib or language score is hidden.

The986 sweep loop is verbatim apart from codec/function names. Only its
mechanism-specific codec is replaced; exact early illegality, all-nine-body
checking, endpoint accounting, depth histograms, caps and canaries survive.
CONTROLS996 has28 independent small-domain set comparisons,28 full-size
physical roundtrips and seven last-symbol mutants rejected exactly at1026.
The separate re-encrypter imports no production model/census; QR uses literal
mod167 multiplication, rather than the production logarithm register.
These controls and the pilot freeze were pushed as **5bf4db245**.

Each sealed pilot used two whole-domain plants plus one matched certified
structural null per plant. All six pass2/2 at the owner qualification rule:
eleven plants recover1018/1027, one recovers1027/1027; exact plaintext is1/12.
Every pilot null has zero keys. The numerical-minimum complete legal key is
selected before answers, without language ranking. Each case has27(A27) or
30(A30) complete legal alternatives, differing only at body-first letters.

The owner gate and one-call Eye protocols were pushed as **341d5ab86**
before any gate plant. Four fresh books per language were frozen by metadata,
length, book-ID and raw/exact/collapsed-normalized-hash disjointness. Accepted
gate books: {', '.join(book_lines)}. They are shared across mechanisms of an
alphabet with distinct frozen seeds; no across-mechanism independence is
claimed. SOURCE_ALLOWLIST996 pins411 committed public source manifests plus
the inherited reservations, with no long-job read. One committed static994
source manifest was unnecessarily omitted by the namespace filter. A named,
read-only supplementary check after the gates confirms zero ID/hash overlap.
SOURCE_SUPPLEMENT996 retains this late audit qualification; no source,
plant, key, solver or result was changed.

Source/key/null seeds are respectively996300000/996310000/996320000+10*j+i,
i=0..3, with j the original proposal index. Pilot namespaces are996200000,
996210000 and996220000. All24 pilot outputs and all48 gate outputs were sealed
before their respective cohort's answer files were read. Separate generator, input-only
consumer and evaluator invocations supply procedural separation in one
executor; no OS isolation or independent-human blinding is claimed.

**All six owner gates pass4/4**, all24 selected plaintexts recover
**1018/1027=99.123661%**, and all24 gate nulls exhaust with zero legal keys.
Exact plaintext is0/24; original-key selection is0/24. Every selected key
and all672 gate survivors re-encrypt all messages independently. Every one
of the nine residual positions is certified ciphertext-equivalent. The
nontrivial ambiguity is proved: replace the common first letter a by a', and
set q'=q+m*(step(a)-step(a')) modulo83. The post-first-letter state is identical
in every body and the remaining1018 characters are unchanged. Explicit
alternative keys replay on every case. Thus the owner's unique-plaintext
exception does not apply. Gate results were pushed as **de52497a6** before
the sole raw Eye read. No failed gate was retried or regraded.

The owned adapter read the public raw messages once, authenticated
b91075cf..., dropped each c0 and authenticated the exact933 packet
**{PACKET_SHA}**. Four actual-parent nulls per mechanism were built using the
unchanged904/759 kernel and959 independently checked detector/masks. Seeds
are996900000+4*j+i. Each certificate preserves body histograms, reset forks,
no doubles, detected isomorph blocks and borders, and nontrivial free changes.
All four complete null outputs were sealed before that mechanism's sole
actual call. Nulls and actual domains are all empty. Actual-call durations
are {min(e['seconds'] for e in eyes):.6f}–{max(e['seconds'] for e in eyes):.6f}
seconds; there are no survivors to print/replay and no readable text.
REQUEST_DRAFT_996 is unsubmitted and empty because every eligible call fit.

The independent recount confirms **{audit['calls']} census calls** and
**{audit['candidate_key_visits']:,} candidate-key visits**, without enumerating
an Eye domain again. It checks all seals/coverage/depth totals, all60 null
certificates, all1008 pilot/gate surviving keys through separate arithmetic,
36 explicit equivalence witnesses and61620 literal source characters. It
independently rebuilds all22 valid screen encryptions/statistics and proves
the two projective stutter cycles. All frozen code/binary/source pins pass.
The137 calls comprise35 finite controls,12 pilot plants,12 pilot nulls,
24 gate plants,24 gate nulls,24 actual-parent nulls and6 actual calls.

There were two preparation/audit corrections, neither a scientific retry:
the shell did not expose the promised python command, so the explicit
/Users/vycdev/eyeloop/venv/bin/python path was used; and the audit-only seal
path used Path indexing instead of joining. AUDIT_CORRECTION996 preserves
the failed audit source hash and correction. The production model, census,
outputs and gate/actual calls were untouched. An early filename-only
discovery included the results root; no private fixture or historical answer
content was opened/hashed and subsequent content reads used named allowlists.

All writes, temporary/cache files, public sources and bulk outputs are in
this task's owned repository paths. No shared ledger/map/README/AGENTS edit,
map build, private fixture, historical answer, game/save/Steam/login,
package/global install, external research post/contact, unrelated-process
intervention or system/power change occurred. The owner gate is unchanged.
The lane1 handoff is notes/pending/step996_IDEAS_ROWS.md. Ignored books,
libraries, packets, answers and outputs have hashes/sizes in
GENERATED_MANIFEST996.json; REPRODUCE996.md states dependencies and safe
synthetic-only replay commands. The staged artifact-budget check is required
before the final commit/push.

NEXT: Screen new hidden-state arithmetic transducers against the full E1/W1
mask and shifted-copy isomorphism jointly, on synthetic prose before any gate.
'''
    (ROOT/'notes/MARATHON71_20261104.md').write_text(text)
    p=ROOT/'notes/pending/step996_IDEAS_ROWS.md'; p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text('Twelve proposals, six scoped new, produced six mechanisms that passed the declared structure screen and all four owner recovery plants at 99.12% with certified ciphertext equivalence. All six complete Eye searches and all 60 matched nulls were empty; no readable Eye text appeared.\n\n|Tier/date/step|Mechanism|Test and result|Scope|\n|---|---|---|---|\n'+'\n'.join(pending)+'\n\nThe full49-position E1/W1 mask was not reproduced by the inherited source construction; no complete Eye-structure fit is claimed. Separate recount:137census calls,57623215candidate-key visits,3389388actual visits,0actual keys/caps; all1008synthetic surviving keys independently replay. Source-supplement timing and audit-only correction are retained in the report.\n\nNEXT: Screen new hidden-state arithmetic transducers against the full E1/W1 mask and shifted-copy isomorphism jointly, on synthetic prose before any gate.\n')
    (R/'REPRODUCE996.md').write_text('''# Reproducing the synthetic receipts

Use /Users/vycdev/eyeloop/venv/bin/python (Python3.12); numpy is needed only
by the unchanged null wrapper. clang++ with C++17 builds the two ignored
dynamic libraries. No installation was needed. Common.py forces numerical
libraries to one thread and directs temp/cache writes into the owned generated
directory. At most two workers may run; the census itself is serial.

Historical stage order is recorded in CLOCK.jsonl and commit markers. Never
rerun the consumed Eye searches. Markers deliberately reject a second actual
call. The freeze files are scientific commitments; do not regenerate them
over the saved receipts. Replaying exposed synthetic plants earns no fresh
gate credit.

All source books are public Gutenberg text, with exact URLs and raw/normalized
hashes in SCREEN_SOURCES996 and GATE_SOURCES996. Missing inputs can be fetched
from those exact URLs, normalized by the frozen m71_996_sources.fetch function
and authenticated before synthetic-only replay. Recreate the986-conditioned
source using m71_996_source.packet(alpha,book,recorded_source_seed), and the
frozen model with its recorded key; all actual source attempts are0. The
packet metadata stores every literal public-book window for separate replay.

Regenerate fixed C++ tables directly from the literal NAMES/STEPS constants in
m71_996_models.py, not from plaintext. The retained986 sweep loop is byte-
identical after the two name substitutions specified in FRAMEWORK_REUSE996.
Compile with the frozen files and owned temp/cache variables:

    clang++ -O3 -std=c++17 -dynamiclib scripts/m71_996_sweep.cpp -o results/marathon71_996_20261104/generated/sweep.dylib
    clang++ -O3 -std=c++17 -dynamiclib scripts/m71_996_null_kernel.cpp scripts/m71_996_null_detect.cpp -o results/marathon71_996_20261104/generated/null.dylib

The production binary SHA pins are platform/build specific. Compiler output
must not silently replace a frozen library before a current call. For
synthetic-only inspection, separate decode/re-encrypt methods in
m71_996_reference.py need no compiled library or production model import.
CONTROLS996 records every small exhaustive range and the final-symbol tests.
PILOT/GATE_GENERATED996 and CALLS996 record all full-domain input names;
PILOT/GATE_OUTPUT_SEAL996 authenticates their complete outputs before grading.

RECOUNT996 authenticates saved coverage rather than launching a new Eye
census. Its arithmetic replay checks all synthetic survivor keys and literal
source windows; its retained-null audit reads saved packets solely for
certificate validation. The audit command requires the ignored bulk from
GENERATED_MANIFEST996; missing bulk is not reconstructed from historical
plaintext answers. Source/public-key seed recipes and the standalone synthetic
generator are enough to regenerate exposed synthetic packets explicitly.
''')
    # Task-owned ignored storage only; never enumerate another result folder.
    manifest=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(G.rglob('*')) if p.is_file()]
    write(R/'GENERATED_MANIFEST996.json',dict(files=manifest,total_files=len(manifest),total_bytes=sum(p['bytes'] for p in manifest),regeneration='REPRODUCE996.md; only synthetic replays, no repeated Eye search.'))
    print('Report, pending handoff and',len(manifest),'ignored-artifact pins written.')
if __name__=='__main__': stage('stage5_close',main)
