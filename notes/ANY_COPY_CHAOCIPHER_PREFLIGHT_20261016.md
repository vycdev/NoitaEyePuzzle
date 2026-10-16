#89 arbitrary-copy homophonic Chaocipher

Status: completed October16,2026; NOTHING for the eight LEFT books/24 source
openings. Pre-computation plan retained below; outcome follows at the end.

Root owns this note, `scripts/tier1_anycopy_chaocipher.py` and
`results/tier1_anycopy_chaocipher_20261016/`. Mathematical helper is read-only,
owns NONE. One screen, local stop16:30UTC;120-second mode cap and unchanged
hard deadline October17 05:46:59UTC. No fitted optimizer or key completion.

## A changed selection law, unchanged books/update/frame

64 assumed the FIRST matching RIGHT face. Its nearly complete disequality
graphs therefore do not exclude an encoder choosing ANY matching copy, for
example at random. This larger selection family is the new hypothesis; it
is not a new LEFT word, initializer, rotation or counting direction. Earlier
repeated-book trials also imposed first-copy selection. Their ordinary
reencryption failures cannot be erased or reinterpreted as successes.

Keep eight numeric LEFT books exactly: NFC-uppercase LUMIKKI, KOLMISILMÄ,
NOITA, SAMPO, KALEVALA, VÄINÄMÖINEN, ILMARINEN, LOUHI; stableunique
ord(character)%83, then unused0..82. Allow all cyclic rotations only.

RIGHT contains83 physical cards, reserved token0 with faceNone and82 ordinary
tokens with fixed faces in EN27=`ABCDEFGHIJKLMNOPQRSTUVWXYZ `,
FI30=`ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ `, EN31=`ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?`,
FI34=`ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ .,!?`. Each inventory character appears
at least once; other multiplicities/order are arbitrary. Case/spacing literal.
Token0 is a token name, not an Eye label or plaintext character.

Before EVERY event swap reserved to RIGHT0. A plaintext character may choose
ANY matching face at j>0; emit LEFT[j], rotate LEFT byj/move1->41 and RIGHT
byj+1/move2->41 (zero-based final insertion41). The emitted LEFT card becomes
head0, so j>0 prevents the next identical output. Common key/reset across all
nine; c0metadata/c1text/header15carry. Random choices can be correlated over
shared openings; their probability is not a test here. Conditional positional
isomorphs require compatible choices/states; this does not explain every
isomorph, flatness or mod101 automatically.

This is a randomized cipher family: a complete face map supplies an unambiguous
decoder. Encryption also needs valid copy choices. Do not claim deterministic
first-copy reencryption. Retain actual choices when checking roundtrip and
verify face equality at each chosen rank; rank-trace wire replay alone is not
plaintext verification. Unknown face entries remain UNKNOWN.

## Exact reduction and deterministic crib constraints

Reuse62/64's physical token transport. All c1=66. Any original nonzero first
rankj is absorbable into arbitrary RIGHT faces using post-first pull maps
U_j/U_1; canonical firstj=1 gives the same LEFT and pinned RIGHT state.
Because ANY copy is permitted, future rank choices remain legal exactly when
their selected faces match. This is equality of the UNION over RIGHT keys and
LEFT rotations. It does not equate specific fixed coin streams.

Ciphertext and known LEFT fix every read rank and RIGHT-token trajectory.
Unlike64, add NO first-copy disequality edges. A98-character E1 crib assigns
face(token_t)=source_t. One token requiring two faces is an exact contradiction.
For each inventory, also reject if the remaining unassigned tokens cannot
cover its missing characters. Otherwise some full face map exists, but no
unconstrained entries are filled. Decode only assigned tokens through gaps.
No free copy-choice optimization is needed to obtain these identities.

## Inputs, controls, actual menu and reading

Exact input allowlist: instructions/IDEAS/map, this note,62/64's notes;
`scripts/tier1_small_chaocipher.py` (AST-extract standard_update ONLY; SHA
f8dde816c5b7026fdbe747d0dd6655c85fdd489bec768832f1828fa4276afb63);
54's `results/tier1_tablet_affine_20261016/generated/MODELS.json` (SHA
d6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86);
64's `results/tier1_homophonic_right_20261016/MANIFEST.json` metadata and,
after PASS only, PREPARE.json (SHA45e2fc083354ceb8c372d64ae87a120f95f24d16cfd861c0b6bedff79648ba96),
TRIALS.json (SHA9d88a38636224a990137f8ad102664b24def2e491f1650db5afe2519a925e34a),
and generated/GRAPHS_READINGS.json.gz
(SHA2a9ee999a4f3e5eae2e253f6c18808a38faf2f900d13b9edefa33af05b2392a6).
Those pins match64's committed manifest. Reuse its verified token transport:
no new canonical ciphertext access or duplicate Eye trajectory computation.
Own result files only; no private fixture, scratch/truth/broad search or run_all.

Four public controls seeds89300..89303, alternating EN27/FI30/EN31/FI34,
firstfour54 sources, actual lengths and15/24/20 shared starts. Random balanced
face assignments among82 cards; known numeric LEFT books; random matching
copies, with reset choice streams to preserve supplied common prefixes.
GLOBAL L/S formatting of all source/control plaintext before construction,
as in79. Test an independent scatter/gather update, exact plaintext/copy/wire
replay, canonicalization of all82 first ranks, both token/face collision
directions as applicable, unknown preservation and missing-letter capacity.
No blind key-recovery credit: these controls have supplied physical keys.

Require >=24 correct novel characters AND >=12 contiguous novel span in3/4
controls. Mask E1 entirely; W1/E2 first24, E3/W2/W3 first15, E4/W4/E5 first20.
If gate fails STOP with0 Eye access; no changed controls or threshold.

Only on PASS: eight unchanged LEFT classes x24 unchanged tablet98 sources,
four fixed memberships, all shared members and continuations. Transfer64's
87 ONE_TOKEN_TWO_FACES certificates, verifying their two token/character
positions; newly bind only105 previously stopped first-copy-edge rows.
Reuse no old first-copy inequality; retain repeated-token conflicts. Four
fixed random no-adjacent corpora seeds89380..89383 preserve lengths and
15/24/20 shared prefixes. No new source/word/frame after the result. Read every
distinct nonempty novel span with gaps retained. Readable uncribbed FI/EN
requires immediate user notice and Tier2; a complete verified face map and
valid copy choices are required before claiming a full decoder/solution.

Commands: `python scripts/tier1_anycopy_chaocipher.py controls`, ONLY on PASS
`python scripts/tier1_anycopy_chaocipher.py actual`, then `manifest`. Python
standard library. Compact receipts committed; bulk/snapshot ignored under
generated/ with SHA/size and regeneration commands. No posting/login/download.

## Completed outcome,15:29UTC

Fresh ANY-copy controls pass3/4 usefulness:616/621/613/542 novel characters,
longest spans19/18/31/10. The fourth failure remains recorded; no threshold
change. All4108 supplied-key plaintext events decode and reencrypt with their
explicit valid copy choices. All328 first-rank canonicalizations agree in
both directions. These are partial-face/given-key controls, not blind key recovery.

The source menu completes in0.625s. All105 newly checked source assignments
conflict;87 older token/face conflicts transfer after endpoint verification.
Thus all192 logical LEFT/source pairs fail without the first-copy premise.
The second conflicting source position is between c4 andc25. No first-copy
edge, clique or graph-color bound is used. No new canonical Eye payload or
Eye transport calculation was needed: all8216 historical token events were
reused with pinned hashes. All768 null source cases also conflict; this supplies
no statistical lead or p-value.0 face maps, nullable arrays, reading spans,
complete unknown keys, actual plaintext reencryption or SIGNAL.

Root's separate saved-witness checker verifies all960 two-position certificates,
the105/87 new/transferred split, old token-route identity and empty projections.
It imports no cipher implementation and reruns no search. This is receipt
verification within Tier1, not an independent Tier2 review.

The negative covers ONLY these eight numeric LEFT orders (all cyclic rotations),
the24 fixed current-English tablet98 openings, ANY stationary82-card RIGHT
face assignment and ANY matching-copy choices under the declared update/frame.
Arbitrary LEFT orders, other plaintexts or different mechanisms remain open.
Do not extend this result into another word/source/rotation/frame menu.
Per-word rows and commands: [result record](../results/tier1_anycopy_chaocipher_20261016/INTERPRETATION.md).
