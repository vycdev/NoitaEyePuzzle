"""Closeout without reopening original or cached Eye bytes."""
from af1161_decode import *
import unicodedata
clock('stage5_start')
# Replay only synthetic held keys and public books, never cached Eye payloads.
replays=[]
for name in DESIGNS:
 p=G/f'answers/{name}_plant0_held.json';x=read(p)
 assert x['key']==key_draw(name,x['seed']) and x['naming']==naming_draw(x['seed'])
 replays.append(dict(design=name,seed=x['seed'],held_key_and_naming_replayed=True,packet_replay='UNRUN: no source packet was produced'))
books=[]
for b in read(R/'SOURCES1161.json')['books']:
 raw=(ROOT/b['raw']['path']).read_bytes();s=raw.decode('utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',s,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',s,re.I)
 body=unicodedata.normalize('NFKD',s[a.end():z.start()].lower()).encode('ascii','ignore').decode();body=re.sub('[^a-z]+',' ',body).strip()
 assert body==(ROOT/b['normalized']['path']).read_text();assert pin(ROOT/b['raw']['path'])==b['raw'] and pin(ROOT/b['normalized']['path'])==b['normalized']
 books.append(dict(book=b['book'],raw_and_normalization_replay=True))
# Re-run only the fast symbolic83-anchor chart proof; no numerical solver.
from af1161_count import universal_chart_gauge
old=read(R/'COUNT1161.json')['universal_gauge'];assert universal_chart_gauge()==old
syntax=[]
for p in sorted((ROOT/'scripts').glob('af1161_*.py')):ast.parse(p.read_text());syntax.append(str(p.relative_to(ROOT)))
preserved=[]
for old in read(R/'PINS1161.json')['files']:
 now=pin(ROOT/old['path']);assert now==old;preserved.append(old)
write(R/'REPLAY1161.json',dict(held_seeds=replays,books=books,chart_gauge_anchor_branches=83,chart_gauge_replayed=True,syntax_parsed=syntax,returned_legal_keys=0,reencryption='No solver returned a key; zero outputs to reencrypt. Not a recovery success.',solver_control_replays='CAPPED by required monitor; syntax and chart proof do not validate the consumers.'))
write(R/'PRESERVATION1161.json',dict(pinned_originals_unchanged=preserved,shared_ledgers_edited=False,other_clone_writes=False,protected_task_or_private_inputs_opened=False,Eye_original_imports=1,post_stage4_Eye_bytes_reopened=False,process_intervention='Only own foreground supervisors; required ps queries denied, no solver child ever started.',network='Public Gutenberg books and authorized git fetch/push only',owner_gate_changed=False))
children=[json.loads(s) for s in (R/'CHILDREN1161.jsonl').read_text().splitlines()];counts=collections.Counter(r['returncode'] for r in children)
assert len(children)==47 and counts=={125:47}
write(R/'EXECUTION_BLOCKER1161.json',dict(reason='macOS workspace sandbox denies execution of ps with PermissionError(1,Operation not permitted)',required_command='ps -o rss= -p <own child PID>',queries='Initial own-process inventory query and direct retry denied. Every later foreground supervisor repeats its own preflight once, twice denied, before spawning a solver.',solver_attempts=47,all_CAPPED=True,solver_children_started=0,algorithmic_timeouts=0,memory_exhaustions=0,FAILED_CONTROL=0,stage_breakdown=dict(encoding_controls=4,coordinate_controls=2,source_builders=2,Eye_designs=2,Eye_null_builders=4,Eye_random=32,Eye_coordinate=1),unrun=dict(ladder_decoder_plants=16,ladder_nulls=16,coordinate_plants=4,gate_plants=8,gate_nulls=8,Eye_parent_null_design_tests=8,Eye_coordinate_null_tests=4),scope='CAPPED is execution unavailable, never UNSAT or evidence of mechanism. UNRUN means no required input was generated. No request for approval or unmonitored/API workaround was made.'))
# Preserve Eye-stage hashes without opening those generated files again.
eye={p['path']:p for p in read(R/'EYE_STAGE_ARTIFACTS1161.json')['files']};files=[]
for p in sorted(G.rglob('*')):
 if not p.is_file():continue
 rel=str(p.relative_to(ROOT));files.append(eye[rel] if rel in eye else pin(p))
write(R/'GENERATED_MANIFEST1161.json',dict(files=files,Eye_pins_reused_from_single_import_stage=True,regeneration='Stage0 public books/metadata and fast count script are reproducible. Stage1controls and Stage2sources require a sandbox permitting the mandated ps RSS query. The frozen Stage4entry refuses a second Eye import in this checkout; use a separately authorized new run, not deletion of the latch.',dependencies=['Python3.12','numpy','ortools'],temporary_and_bulk_root='generated/af1161',seeds=read(R/'RESERVATIONS1161.json')['seeds']))
report='''# AFFNAME — step 1161, lane 2

No readable text appeared. The required RSS monitor was rejected by the Mac sandbox, so **all 47 timed attempts are CAPPED before a solver child starts**. No full-size plaintext or key was returned. This run supplies no free-naming Eye exclusion, recovery-gate credit, mechanism evidence or new cipher SIGNAL.

Start **2026-11-07T02:30:45Z**; deadline **06:00:45Z**. Every elapsed second is charged awake. Stages 0–3 remained synthetic. Each stage was committed and pushed; FREEZE1161 was pushed and byte-verified on origin/main before the one original Eye import. Stage 4 took **12.865 seconds including freeze delivery**, against its 2,700-second cap. The entire run finishes far inside the 12,600-second limit because the specified monitoring API is unavailable; no extra search budget can repair a denied executable.

## Exact model and naming-free statements

The step1158 encrypters, bank `B[a]=(a+1)^5 mod83`, identity chart before clock49, public body charts after49, ALIGN and phase laws are copied unchanged into an owned namespace. The extension is exactly `c=N(C_b(F_phase(B[a])))`, with the identity outer chart before49 and one global bijection N. The physical consumer allows arbitrary A27text. It does not impose source-copy windows, a book, a language score or guessed opening text on the Eye or random controls.

At a fixed phase/chart, an injective27point bank emits at most27distinct labels; equal labels force equal plaintext ranks and distinct labels force distinct ranks. Across phases the same label couples X=N^-1 through known charts, but does not by itself assert equal plaintext. If two aligned passages are explicitly declared copied source, their relabelling is `N C_j C_i^-1 N^-1`. Those nonlinear public charts do **not** in general become affine under X=N^-1. AFFCOORD is consequently a separate, weaker conditional equal-word hypothesis, not a theorem of either phase design.

## Counts, gauges and limits

Each design pays exactly **83!** naming permutations. Mechanical counts are **6806^17** and **387942^13**; paid totals multiply these by83!. The universal gauge for both designs is **1**. An exhaustive83-anchor propagation through all public charts and their inverses proves that their centralizer in the entire83!permutation group is the identity. This fast exact proof was replayed at closeout; it does not rely on a numerical solver or assume an affine gauge.

**The exact tuple-specific all-text alias census is not settled.** For a fixed phase tuple, names on unused output sites give precisely `(83-|U|)!` aliases, where U is the union of all phase/bank/body-chart images. Coincidences between different phase tuples are a separate obligation. A trivial universal gauge does not justify claiming that all paid keys are distinct map classes. The report therefore uses paid keys as a rigorous class upper bound, and does not claim completion of the requested exact alias census.

| Design | log10 Epaid(49) | log10 iid Eclasses(1027), upper | Opening-conditioned no crib /12 /24, upper |
|---|---:|---:|---|
| AFFINE17-FN |165.857266|−311.127347|−244.830618 /−276.320621 /−304.947896|
| PROJECTIVE13-FN |173.352071|−303.632542|−237.335813 /−268.825816 /−297.453091|

These are the unchanged COUNTGATE1141 arithmetic and the conservative1154/1158sequential-colouring adapter, with exact27reach and83!paid naming. There are901distinct opening/mask cells and22/42distinct fixed cells for12/24shared-opening cribs. With d earlier forbidden neighbours, the allowed target probability is at most27/(83−d), or1/(83−d) for a specified crib letter. No false27/82equality or independent-key assumption is introduced. All upper bounds clear the numerical count criterion without a crib, so neither design is called PAD_LIKE. The complete mandatory empirical COUNTGATE run and exact class census remain incomplete; these bounds alone do not confer recovery power.

AFFCOORD has exactly83!/6806coordinate classes before window relations, quotienting the valid global affine shift-and-scale gauge. Its unknown window actions are nonzero affine maps. It has no A27plaintext consumer or causal next-output support, so COUNTGATE's27/83test and plaintext-opening identifiability are **not applicable**. Reusing that source formula would be incorrect.

## Implementations and controls

Two exact consumer encodings are implemented: finite phase-catalogue/image bitset propagation with branching on coordinates and phase maps; and CP-SAT with one AllDifferent naming map, bank lookup, legal pole, nonzero phase slope, modular arithmetic and inverse-chart lookup. Every production SATreturn must pass a separate literal physical re-encryption of all returned messages. A full UNSAT can request exact prefix binary search within the same call budget; a capped prefix does not receive a certified first death.

The reduced oracle enumerates every naming and legal phase map for all equality patterns through four cells at prime5and three cells at prime7. It includes two proved faults: bank-image capacity and conflicting crib letters for one label. The naming-injectivity mutant must accept the capacity fault where production rejects. **These runtime tests did not execute.** Each encoding's120-second control and600-second rerun was CAPPED at monitor preflight; no encoding wins the race. The hidden-coordinate positive control likewise has120/600second CAPPED attempts. All owned Python sources parse, but syntax checks and the independent chart proof do not validate either consumer.

The older AFFINE_ALGEBRA report already gives an82branchF83conditional exclusion for three of14registered old windows. The task's context mentions the older SMTtimeout but omits that later result. This run does not equate the requested18detected passages with those old14conditional contexts and transfers no old verdict to them.

## Ladder and gate

Fresh public books are75500,75503,75505,75506,75507,75508. Their IDs and raw/normalized hashes are disjoint from the safe committed reservation/source metadata examined across accessible clones. Protected tc1159/tcdec3_1159/pb1160/pbank2_1160and long-job namespaces were never read, including reservations; the simultaneous request to check those reservations cannot override the explicit prohibition. Freshness against those inaccessible reservations is therefore **not certified**. All six books and normalization hashes replay.

Plants1161100000–3, nulls1161150000–3, gate1161400000–3/1161450000–3and Eye-parent nulls1161300000–3are reserved. Each design's first uniform phase key and free naming were held and replayed from seed1161100000. The unchanged SOURCESAT1151G_NATconstruction received a420-second cap but its required monitor failed before startup. No key was redrawn, no source grammar was replaced and no plant was generated.

For **each design**, N0, C24, C12andRwere explicitly reached: all have **2plants UNRUN,2nulls UNRUN, correct counts unavailable**, because their common held-key source packet does not exist. Intended caps are600seconds per ladder call and900seconds for Rplant0. There were zero decoder calls and no measured search wall. AFFCOORD on the two plants per design is also UNRUN. This is not0/2recovery and not a cipher rejection. **L*=none; gate UNRUN; zero gate plants generated.** REQUEST_DRAFT_1161_READY is false: a monitor denial cannot establish a ciphertext-only wall within10times its cap. No crib menu is invented.

## One frozen Eye import

FREEZE1161 is commit **e8087c4e3**. The sole original import verifies the933/959frame hash `92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f`, drops c0and resets all nine bodies. No fitted recovery is authorized because no gate passed. The allowed route is ungated exact physical legality, with no opening crib. All-nine prior knowledge is disclosed; there is no heldoutmessage9claim.

| Test | SAT | UNSAT | CAPPED | UNRUN |
|---|---:|---:|---:|---:|
| AFFINE17-FN full Eye,600s |0|0|1|0|
| PROJECTIVE13-FN full Eye,600s |0|0|1|0|
| Each design's8iid controls,30s each |0|0|8|0|
| Each design's8opening-conditioned controls,30s each |0|0|8|0|
| Each design's4Eye-parent null legality tests,60s |0|0|0|4|
| AFFCOORD full Eye,600s |0|0|1|0|
| AFFCOORD on4Eye-parent nulls,60s |0|0|0|4|

The four strict Eye-parent null constructors themselves are **4CAPPED/0generated** at60seconds. Dependent null model tests are UNRUN, not negative results. AFFCOORD's detector child never started, so18is the requested public passage count, not a newly confirmed count. No exact first death, legal key, plaintext, A27v3score or readable passage was returned. There are no UNSATs to compare with random text; even a future shared random UNSAT would exclude a key set rather than provide mechanism evidence.

## Execution blocker and closeout

The exact blocker is `PermissionError(1, Operation not permitted)` when the sandbox tries to execute `ps`. An initial own-process inventory and a direct retry both failed. Each foreground supervisor thereafter retries its own RSSpreflight once; two failures produce CAPPED **before spawning its numerical child**. No monitoring failure is silently ignored, and no alternate API or unmonitored solver is substituted. No permission question is asked. All47supervisors exit and are reaped; zero solver children start, zero algorithmic timeouts occur and zero memory exhaustions occur. The cap breakdown is4encoding controls,2coordinate controls,2source calls,2full Eye designs,4null constructors,32random controls and1Eye coordinate call.

Stage5replays two held keys/namings and six public books, replays all83chart-gauge anchor branches, parses every owned Python source, and verifies all pinned prior sources unchanged. There are zero returned keys to reencrypt; this is not a passed re-encryption control. GENERATED_MANIFEST1161uses the hashes sealed inside Stage4for Eye-derived files, without reopening original or cached Eye bytes. No private fixture, scratch search, protected task data, other-clone write, shared ledger edit, game/Steam/save/login, installation, external research post/contact, other-process intervention or persistent system/power change occurred. Network use was public books and authorized Git delivery only. Artifact-budget and staged-whitespace checks run at every checkpoint.

Receipts: COUNT1161, CONTROL_RACE1161, LADDER1161, GATE1161, FREEZE1161, EYE_VERDICTS1161, AFFCOORD_EYE1161, EXECUTION_BLOCKER1161, REPLAY1161and GENERATED_MANIFEST1161under results/affname_1161_20261107/.

NEXT: Run the two reduced exact-consumer control suites with the mandated psRSSmonitor available before generating fresh ladder inputs or repeating any Eye test.
'''
(ROOT/'notes/AFFNAME_20261107.md').write_text(report)
pending='''No readable text appeared; the free glyph naming and affine-coordinate solvers could not run because the sandbox denied the required process-memory monitor. The exact universal chart gauge is trivial and conservative counts remain identifiable, but all47timed attempts were capped before solver startup, no ladder or gate was powered, and both Eye model verdicts plus AFFCOORD remain unknown.

| Tier | Hypothesis | Expected observation | Test | Result | Numerical line |
|---|---|---|---|---|---|
|1|AFFINE17/PROJECTIVE13with one unknown83glyph naming may survive the fixed naming exclusions.|A controlled physical decoder or exact every-naming rejection.|Two exact encodings; held-key SOURCESATladder; frozen ungated Eye legality.|UNCLEAR|Universal gauge1;83!paid naming; iid log10expected-class upper−311.127/−303.633; controlrace4CAPPED; source2CAPPED; N0/C24/C12/RallUNRUN; L*=none; gateUNRUN.|
|1|The18detected copy relabellings admit one shared affine coordinate chart.|An injectiveF83coordinate witness or exact contradiction.|Hidden-coordinate positive control and600sEye CP-SATcondition with matched nulls.|UNCLEAR|Control120/600sCAPPED; plantsUNRUN; Eye1CAPPED;4nulltestsUNRUN. Older14window conditional algebra exclusion is not transferred.|
|1|The public body charts leave an unpriced global naming gauge.|A nontrivial permutation commuting with every public chart.|Exhaustive83anchor propagation across charts and inverses, replayed.|NOTHING|Exactly1universal gauge; tuple-specific alias census unresolved; unused names have(83−|U|)!aliases for a fixed phase tuple.|

Compact report: notes/AFFNAME_20261107.md. Receipts: results/affname_1161_20261107/. All47CAPPEDattempts are monitor denials, with zero numerical children started. Per design: fullEyeCAPPED; iid0SAT/0UNSAT/8CAPPED; opening-conditioned0/0/8; parent nulls4UNRUNbecause4strict constructorsCAPPED. No shared files or other pending handoffs edited. Freshness against explicitly protected1159/1160reservations cannot be certified.

NEXT: Run the two reduced exact-consumer control suites with the mandated psRSSmonitor available before fresh ladder inputs or any new Eye test.
'''
# Plain-English two sentence handoff uses ordinary spacing, including numbers.
pending=pending.replace('all47','all 47').replace('two reduced','two reduced')
(ROOT/'notes/pending/step1161_IDEAS_ROWS.md').write_text(pending)
clock('stage5_complete',CAPPED_calls=len(children),readable_texts=0)
checkpoint('stage5 report pending handoff seed replay manifest and blocked execution audit')
