# Compact transposition-factor known-text rung v3 — October 29, 2026

No readable text appeared or was sought. **ACTIONS-HARD-V3**. This synthetic known-text
study earns no unknown-plaintext recovery-gate credit and no cipher SIGNAL.
Both exact encodings pass the binding gate: **10/10 projected solution sets and
12/12 fresh N83/m8 supplied-key/invalid controls each**, without corrections.
The pilot returns **0/6 m8 fits** and
**0/2 m4-under-m8 fits**. Supplied plaintext is
input, not recovered readable text.

## Scope and clock

Start 2026-10-29T22:30:59+00:00, hard cap 12,600 charged seconds. UTC elapsed is measured
awake time on the owner-declared never-sleeping Mac. Design and size counts were
sealed at 2026-10-29T22:35:37.978417+00:00, within 40 minutes; exact clock checks precede each stage
and case and checkpoints follow them. Final audit is at 2026-10-29T23:14:07.113481+00:00,
2588.113 s charged. One research worker/thread at a time;
its idle supervisor blocks on readiness and samples only its own child's RSS.
Inherited nice 10 is asserted, with no priority or system-setting change.

No Eye input, hash or fit; private fixture; historical action/heldout answer;
game/save/login; external research post/contact; package/download; other-process
intervention; system/power setting or power/event log is accessed. Historical
288 observation packets and already-exported S/readers only are authenticated
against their committed SHA manifests. No evaluator container is opened. All
writes, bulk, caches and temporary files are task-local. Shared ledger/map/rules
and excluded running-step paths are untouched. The owner 98%-plus-proven-
equivalence gate remains unchanged.

## Two exact compact models

DESIGN.md proves both model correspondences. F1 uses m binary endpoint pairs,
identity padding, active-count parity and strictly increasing larger endpoints.
Descending elimination of the largest site gives the unique minimal ordered
factorization; its active count equals N-cycles(T). F2 stores a sorted moved-site
set of at most 2m and binary image ranks, with identity sentinel padding and a
rank permutation. It has a unique representation per bounded-support action.
Its exact-image CEGAR cuts remove only actions with distance>m or wrong parity.
Both retain the historical exact-m support, rather than silently accepting all
d<=m permutations. Fully supplied F1 over-distance actions are rejected by
sound constant preprocessing of their unique factorization; this control is
not an unknown-action search proof.

The common plaintext-prefix trie and observed-card paths are the same as 288.
Binary positions replace one-hot trajectories. A supplied cycle S is conjugated
to S(x)=x+1, so card-path lookup becomes modular predecessor; all roots, readers
and returned keys are transformed consistently. Universal no-double and bank
legality remain exact. These changes affect both action and trajectory encoding.

Pre-solve counts at N83/A27/m8, the same 317-character pilot_0 observation packet,
S/readers supplied, 270 trie nodes and 9,342 card-path edges:

| Encoding | Primary bits/action | Key-stage vars | Key-stage clauses | Total vars | Total clauses | Build s |
|---|---:|---:|---:|---:|---:|---:|
| F1 | 120 | 17,848 | 50,923 | 2,345,483 | 10,690,638 | 6.641 |
| F2 | 176 | 47,467 | 262,036 | 1,622,781 | 9,040,561 | 6.048 |

The key-stage counts include all Tseitin/comparator auxiliaries before no-double
and card-path constraints. Per action, F1 uses 661 variables / 1,886 clauses;
F2 uses 1,758 / 9,705. Primary F2 bits exclude 112 derived image-site bits
per action. Construction peak for the sequential size precheck is
1.999 GiB; that high-water
measurement is cumulative within its process. Compared with 288's 2.761M vars /
18.422M clauses on this packet, clauses fall 41.97% (F1) and 50.92% (F2).
That historical CDCL batch had all key components unknown; this is no isolated
matched speedup claim. Most remaining variables belong to card trajectories.

## Binding exact gate

Each encoding reproduces the entire ten projected key sets, not merely counts:
1,2,8,1,4 positive and zero for all five corrupted companions. Every enumerated
witness passes a separate card-position scatter decoder and gather re-encryption.
Enumeration blocks canonical key representations and projects auxiliaries out.
The reference sets are step187's independent exhaustive physical oracle, pinned
and reused by 288. There is no defect, correction or failed-gate restart.

Seeds 344000000..344000002 give three fresh full-size keys, EN27/FI30 uniform
and EN27 generic-S, with 317 characters each. Every encoding accepts 3/3 valid
keys and rejects 9/9 corrupt-observation, wrong-parity and excess-distance
controls. An 11-cycle has support11<=16 but distance10>8; the parity-invalid
action is a transposition. F2 reaches and cuts those illegal exact actions.
Controls are fully supplied, not evidence of unknown-action power. Solver
UNSAT is not accompanied by an independently checked formal proof certificate.
See TINY_F1/F2.json, CONTROLS_F1/F2.json and ENCODING_GATE.json.

## Power/scaling pilot and serialized finalizer

PILOT_PROTOCOL.json was sealed before pilot plants. Seed344100000 supplies the
same fresh m8 key at 120/200/317 known characters, split 37/39/44, 62/64/74 and
98/102/117. Three random-token bodies share 24 characters. Seed344100001 is an
independent m4 plant under the historical m8 bound. Both have S/readers supplied
and every action unknown. The corrupt companion contradicts one shared reset
observation; it tests consistency, not arbitrary wrong-but-legal ciphertext.
Each encoding gets 300 s per case including construction, one worker, no hints or
retained learned clauses. A 7.5 GiB own-child RSS guard protects the hard 8 GiB limit.

| Encoding | m8 fits | m4-under-m8 fits | Reset corruption | Admission |
|---|---:|---:|---|---|
| F1 | 0/3 | 0/1 | UNSAT | stop |
| F2 | 0/3 | 0/1 | UNSAT | stop |

Total pilot process time **1878.871 s**; maximum observed case resident size
**7.756 GiB**. Full time, memory, conflicts, variables, clauses,
CEGAR counts and seals are in PILOT.json and PILOT_TABLE.md. Capped results are
UNKNOWN, never UNSAT or family exclusions. Conflict rate is not conflicts to
solution, so it cannot by itself establish the required length trend.
Memory-guarded cases: pilot_F1_m8_L317, pilot_F1_m4_under_m8, pilot_F2_m4_under_m8.
For a killed worker, its last progress counters are lower bounds and its
sampled RSS is an observed maximum; an unobserved instantaneous peak is unknown.

The serialized finalizer/report rehearsal passes before pilot selection:
two real supplied-key worker outputs are independently replayed, a genuine
construction-time timeout is closed, and duplicate/missing-output/tampered-key
records are rejected. All pilot outputs are sealed before grading. The full
finalizer, physical replay, aggregate and table run on serialized pilot records,
and a second clean audit reproduces the aggregate exactly. REHEARSAL_AUDIT.json
and generated/FINAL_PILOT_AUDIT.json record this closure.
After closure, both generating keys are independently regenerated from their
fresh seeds; all eight positive input packets pass physical replay (1,908
characters including repeated prefix rungs). PLANT_REPLAY.json certifies that
every capped positive problem has a legal witness, independently of solver
success. This reveal occurs after the pilot outputs are sealed.

## Frozen development comparison and interpretation

Stage 4 is **NOT_RUN_PILOT_STOP**: zero of eight planned packets attempted, not eight failed solves. The same four 288 packets and their previously exported S/readers were authenticated, but no development search was launched and no fresh development plants were generated. Both optional S-unknown/LF4 descriptions are gated off. This is the requested capability stop, not an external implementation blocker.

A pass would reopen known-text rung (a), with S unknown and readers supplied as
the next research step. A capped failure describes this solver's capability;
it supplies no exclusion of the TC family or claim about actual Eye plaintext.
The scalar source is known synthetic text, without a language-scoring objective.

REPRODUCE.md gives commands; GENERATED_MANIFEST.json pins ignored bulk and
RECEIPTS.json pins compact inputs/code. Delivery checks the staged artifact
budget and whitespace, commits only owned files and pushes origin main. Lane 1
owns the shared ledger; its handoff is notes/pending/step344_IDEAS_ROWS.md.

NEXT: Ablate the number of unknown letter actions in compact F2 on fresh N83/m8 plants with S/readers supplied, starting with one unknown action.
