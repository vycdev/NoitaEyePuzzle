#103 rotate the read block, then discard the whole block

Status: completed Tier1 NOTHING for the block-discard mechanism,17:42UTC.
The pre-input specification and completed scope follow;0 keys/plaintext.
Root owns this note,scripts/block_discard_preflight.py and
results/tier1_block_discard_20261016/. Read-only helper owns NONE.
Local stop18:40UTC; hard October17 05:46:59UTC unchanged. No fitter,
source-window campaign, unknown permutation completion or gate restart.

Inspiration: Lymm's [XGAK example](https://raw.githubusercontent.com/wiki/Lymm37/eye-messages/Extended-Group-Autokey-(XGAK).md)
mentions front read positions being moved to the back. Our particular
composition is invented; it is not Lymm's concrete cipher or a Noita rule.
On83 distinct cards, a plaintext alphabet of size N in27/30/31/34 selects
j=0..N-1: emit D[j], rotate ONLY the firstN cards leftj, then move that
ENTIRE N-card block to the back. Exactly:

`D_new = D[N:] + D[j:N] + D[:j]`.

The output finishes at fixed position h=83-N. Thus this particular mechanism
has a fixed-readout/GAK representation, despite its XGAK inspiration. Next
frontN excludes that position, so there are no adjacent repeats. Fixed action
histories give conditional label-substitution isomorphs. Repeating j=0 rotates
the full deck by N, an83-cycle, so all83 labels are reachable. No automatic
claim about shared actual plaintext, flatness or mod101 follows.

Potential later complete-key trial: the eight established lore words supply
the same numeric-mixed D and keyword-mixed exact EN27/FI30/EN31/FI34 orders.
One common initial rotation rho is a second independent parameter; every
possible first letter j determines rho=(base.index(c1)-j) mod83. These are
complete literal keys, not fitted missing cards. c0metadata/c1text/header15
carry/common reset. No actual literal-key decoder is released yet. Check the
following stronger whole-mechanism obstructions first.

## Exact return laws, before any payload

For N27, emitted A ends at56; after the next update it is at29, still outside
the read region0..26. Thus no internal ABA is possible, independent of D,
plaintext, word/rotation or letter ordering.

For N30/31/34, A ends at h=83-N; after the next event it reaches k=83-2N
inside the frontN. Hence an internal ABA occurs iff the current letter index
equals k (23/21/15). The next event moves that entire region to the back,
whether A was selected or not. Consequently A is outside the front region
before the third following output: an internal ABCA is IMPOSSIBLE. This law
depends on this exact whole-block update, not on general XGAK.

Verify all122 N/j updates against an independent forward-position oracle,
all3746 pairs of subsequent choices, the four83-cycles and four512-event
public random-selector controls/seeds103300..103303. Compare all control
states; check no-adjacent-return and the appropriate lag2/3 laws. These are
implementation/geometry tests,0 blind/fitted-key credit. No p-value/null is
needed for an exact necessary condition; no exploratory language score.

Only after PASS, read ONE exact actual file:
data/derived/messages.json,834847B/SHA256
b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08.
Allnine exposed; no holdout/blinding claim. Use c1..end, never c0; count
within-message lag2/3 returns and retain deterministic first witnesses with
global c indices. Separately report witnesses wholly in c16..end without
changing the tested framing. An observed forbidden gap rejects the stated
N mechanism for ANY deck/order/rotation. If all four sizes are rejected,
STOP before word-key construction or crib/source access. Otherwise record
a separate literal-trial release; no mechanism/region-size/framing repair.

Context allowlist: instructions/IDEAS/map,notes/PUBLISHED_DECK_RULES_20261016.md,
SMALL_DECK_PHASE_SUMMARY.md,COMPACT_RING_CHAOCIPHER_20261016.md; own public
controls/receipts. No raw/scratch/truth/private fixture, broad search,run_all,
download/login, posting/new thread, Tier2 freeze/reviewer/map node or history
rewrite. Preserve exact executed source, bulk public controls/snapshot ignored
under generated/, SHA/size manifest and reproduction command. After ledger
edits run the map build/test and staged artifact-budget check, commit/push.

## Completed outcome and exact witnesses

All122 N/j updates,3746 subsequent-choice pairs, four83-cycles and2048
public random-selector state events pass independent forward-position replay.
Actual c0-omitted streams contain five lag2 returns and nine lag3 returns;
ALL are wholly within c16..end, so none crosses a metadata/header boundary.
These are re-used public ciphertext facts under the new model, not a new
community discovery. Deterministic first witnesses:

- W2 c21..c23 is12,21,12, contradicting N27's no-ABA law.
- E1 c42..c45 is48,42,19,48, contradicting N30/31/34's no-gap3 law.

All four declared inventories are rejected for ANY starting deck, rotation,
keyword or plaintext-to-index assignment. The argument does not even need a
common reset across messages.0 literal-key/crib/source tests or plaintext;
stop this mechanism without changing the block, order or update convention.
RESULT.json retains every witness and the precise four computed cases.

### Algebraic corollary, not an additional computation

The same reasoning actually excludes EVERY size1<=N<=41. After emission the
card is at h=83-N>=N. After the next event it is at k=83-2N. If N<=27, k>=N,
so lag2 return is impossible. If28<=N<=41, k<N; the next event sends it to
h+((k-j) modN)>=h>=N, so lag3 return is impossible. The two observed witnesses
therefore reject that entire small-alphabet range, independent of key/letters.
Moreover W2 itself also has c96..c99=63,14,53,63 (already in RESULT's retained
witness list). Its two patterns exclude every fixed N1..41 for that message;
allowing different N between messages cannot rescue allnine. N remains fixed
within each message, as required by the declared update/read-region model.
The executed finite controls cover the original four sizes only; they are
not claimed to enumerate all41 sizes. Historical receipts/source are intact.
Larger blocks or different updates are outside the result and are not retries
licensed by it. This does not exclude GAK/XGAK or general discarded-card ideas.

Exact source7658B/SHA256
8ea8bf2b1ba9f078f312877e9832b00fcef6cf7546aad7ee24a9151383e67014;
the snapshot and5769B public-control gzip stay ignored/generated. MANIFEST
retains both SHA/size pins, canonical pin, seeds and exact regeneration command.
CONTROL/RESULT/MANIFEST are compact committed evidence; no new map node.
