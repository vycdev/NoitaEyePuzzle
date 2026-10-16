Status: completed October16,2026; NOTHING for the stated6380 complete keys.

This is an invented small-plaintext83-card adaptation of Josephus count-out,
not a developer-attributed cipher or a fixed common shuffle. The exact rule
and membership/order/framing were written before computation in the preflight.

For plaintext index p, j=p+v with v=1..83-N. Start D0[i]=(i+rho)%83. Emit D[j].
Count j+1 remaining cards from position0, current counting as1, remove that
card and resume at its successor; continue until all83 original positions form
J_j. Replace D with [D[J_j[i]]] for i0..82. Since J_j[0]=j, the emitted card
becomes the held head; every next j>0 prevents adjacent repeated ciphertext.
Position-only actions give conditional isomorphism under card relabeling,
without claiming every observed Eye isomorph or checksum follows.

Four exact memberships are EN27=`ABCDEFGHIJKLMNOPQRSTUVWXYZ `,
FI30=`ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ `, EN31=`ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?`,
FI34=`ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ .,!?`. Same key/reset before each c1;
c0metadata; header15 carried. No repaired text, arbitrary letter cuts,
unknown initial permutation, keyword expansion, optimizer or free assignments.

First crib character p0 plus observed c1=66 derives the complete rotation
rho=(66-p0-v)%83. Every possible first character/v is enumerated. Cipher-forced
numeric trajectories depend on rho only and are cached across inventory/v;
this is exact reuse, not another tested key family.

| Membership | Complete keys | Latest first invalid symbol |
| --- | ---: | ---: |
| EN27 |1512| c6 |
| FI30 |1590| c10 |
| EN31 |1612| c10 |
| FI34 |1666| c10 |

Actual: October16 11:14:34UTC,0.125s. All6380 keys fail E1;0 full E1 keys,
0 allnine candidates,0 other-message trials and0 full-tablet comparisons.
The82 numeric E1 trajectories cover8036 events. Every trial's complete key,
first invalid rank and supported prefix is retained in ignored
generated/KEY_TRIALS.jsonl.gz with a committed hash/size. Four small inventory
menus and this full set of offsets/rotations are covered, not just sampled.

All988 distinct valid-prefix diagnostics/2746 characters were displayed/read,
longest9, with no substantive passage. The console substituted non-ASCII glyphs;
all167 non-ASCII diagnostic strings were redisplayed with exact Unicode escapes.
Isolated SEA/WED and one-letter words are not a solution; every prefix belongs
to a key that fails at its recorded next symbol. Unsupported suffixes were
never decoded or filled. No complete plaintext or actual full-reencryption
credit;0 blind fitted-key recovery gate credit. RESULT.json's frozen
READING_PENDING status is completed by separate READING_RESULT.json.

Before actual access, deque versus literal one-step counting agreed on all82
orders, every order was a permutation/held-head action and inverse checks
passed. Four public given-key controls (seeds63300..63303) each recovered their
unique exact key from a98-character source crib. All1184 characters replayed
exactly, including191/197/199/205 uncribbed characters. Carried-header states,
no repeats and exact full reencryption were checked. These direct complete-key
checks do not supply blind fitted-solver validation or authorize reopening one.

Scope: this ordered-rotation initial deck, four memberships/contiguous p+v
actions, this one count-out convention and c0metadata/common-reset/header15
carry. Arbitrary initial decks, arbitrary action tables, alternate count
conventions, reading/nonce rules and generic Josephus/GAK remain open. No new
variant follows this failure. Allnine are already exposed; no holdout claim.

Reproduce with Python3.12/stdlibrary from the repository root. The pinned
control source pack has screen54's manifest/generation instructions. Preserve
historical receipts, use a fresh ignored output target:

```powershell
python -c "import scripts.tier1_josephus_deck_cribs as m; from datetime import datetime,timezone; m.OUT=m.ROOT/'results/tier1_josephus_deck_20261016/generated/reproduce'; m.DEADLINE=datetime.max.replace(tzinfo=timezone.utc); m.prepare(); m.actual()"
```

The operational deadline override permits reproduction only, not new research.
Do not run if that target exists. See MANIFEST.json for source/input/receipt and
generated bulk hashes. No external posts, downloads, private input or map node.
