# Small plaintext / splay-tree crib trial49

Status: COMPLETED Tier1 NOTHING. Sole0.782s actual run;540 complete candidates
all invalid byc5,0 whole-source fits or body text. Root alone owns
scripts/tier1_small_splay_crib.py and results/tier1_small_splay_20261016/ plus
this note/docs. Read-only long_crib_preflight owns no files. About one hour,
ending by2026-10-16 09:30UTC; actual computation cap300s. Global deadline stays
October17 05:46:59UTC. No fitter, gate restart, new thread, posting or download.

Hypothesis: a lore-keyed83-node self-adjusting tree uses a small canonical
plaintext rank palette with a crib-derived offset. This is a new leaf of the
historical tree construction, not a new cipher discovery. Its previous trial
used one numeric-mixed KOLMISILMA book, full82 plaintext and c0 as text. None of
that result excludes this different small-alphabet/book/frame combination.

Fix the same lower-middle balanced topology: a subtree of n nodes has
floor((n-1)/2) left nodes and the remainder on the right. Assign labels in
preorder, using only the FIRST EIGHT already recorded lore books K0001..K0008.
No word selection after results. Each word's stored exact UTF8 spelling uses
CRC32/BZIP2, seed1+CRC mod2147483646, then continuous Park--Miller/removal
sampling as recorded in37. Recompute the CRC, seed and full book hash.
No dictionary expansion, arbitrary book/shape fitting or alternate RNG recipe.

Plaintext inventories/order: EN27=`ABCDEFGHIJKLMNOPQRSTUVWXYZ `;
FI30=`ABCDEFGHIJKLMNOPQRSTUVWXYZ`+U+00C5,U+00C4,U+00D6+SPACE;
EN31=EN27+`.,!?`; FI34=FI30+`.,!?`. Uppercase only, no deletions/repairs.
For rank q=alphabet.index(character), action rank is r=q+v+1 with
0<=v<=82-N, where N is the inventory size. Select the CURRENT preorder node
at r, emit its card, then bottom-up splay it to root using the historical
exact zig/zig-zig/zig-zag rotations. The root/rank0 is invalid.

One literal keyword plus one numerical offset, identified by a first-letter
crib: if the first observed card initially lies at preorder r0, then for each
possible first character q, v=r0-q-1. Keep only allowed v. These enumerate all
complete keys compatible with that first card and inventory. Check all fixed
source openings from the existing518-row packet against the full derived
prefix, including every shared member; an imposed first letter is not evidence.
Shared identical ciphertext confirms no independent plaintext beyond the model.
Also decode allnine under every complete key, even without a whole source fit,
and actually read every distinct nonempty known prefix/body.

c0 is metadata only. Common reset beforec1; c1 is text event0; fifteen text
header events carry into bodyc16 without reset. No separate header opcode mode.
At the first out-of-palette/root selection, stop BEFORE update and retain
INVALID and later STATE_UNKNOWN counts. Never skip a bad letter or bridge it.
Ordinary text reencryption validates only identified prefixes unless the whole
message is valid. A consistent full crib remains conditional; substantive
readable UNCRIBBED text under a reproducible key supplies SIGNAL.

No adjacent repeats are guaranteed within modeled text: the emitted node becomes
root and all next allowed ranks are nonzero. Relabeling commutes with rotations
when topology and rank actions agree. Shape memory means arbitrary different
entry topologies need not preserve isomorphs; no general isomorph/flatness/mod101
fit is claimed. Eight known books are the exact tested scope, not all trees.

Before Eye access, four public nonaffine known-key controls must recover the
offset from a known first character, decode and ordinarily reencrypt complete
FI/EN texts and carried bodies. Compare each pointer splay with an immutable
tuple-tree oracle; check invalid-root/outside-palette stops and label relabeling.
These are given-key implementation controls, not fitted-key calibration credit.

Exact input allowlist (plus AGENTS/SOLVE_GOAL/IDEAS/map for context):
- scripts/tier1_splay_hold_tree.py,25924B,
  SHA256`6f3467edaef21d47d7d5581a37469f1bb5f422324d3912b8fa5a4b2880e29656`.
  Extract only the named pure topology/rotation/tuple-oracle definitions by AST;
  never execute/import its module, P82, fixtures or actual modes.
- results/tier1_lore_prefix_cuts_20261015/LITERAL_BOOKS.jsonl,290860B,
  SHA256`cdd97e04cd30e3019fe0469ee60aa955f95ea05055e8521b6fdbe3d5d2057fbe`;
  use only its first8 rows as literal keys.
- The three exact COMPACT_PREFIXES.json files pinned in37: grimm_small_cribs_20261012,
  english_kalevala_small_cribs_20261015 and riddle_opening_small_cribs_20261015.
  Their retained literal texts/hashes and eligibility rules are unchanged.
- data/derived/messages.json,834847B,
  SHA256`b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08`,
  only after controls. Allnine exposed; no holdout claim.

No private fixture, scratch/truth, broad raw/results search, run_all or new source
review. Bulk outputs stay in ignored generated/ with hashes and commands.
No freeze, independent review or research-map entry is required for Tier1.

Prelaunch discarded idea: reading only the left of two41-card rings after a
held/left/right3-cycle forbids ABA: a just-emitted card is held, then in the
right ring, so cannot be read from the left at distance2. Known ABA facts already
contradict it. No implementation, payload access or actual-batch credit for it;
do not patch the cycle direction to evade this necessary-condition failure.

## Completed scope and reproduction

Four public known-key controls passed808 pointer/immutable-tree event comparisons,
exact first-crib offset recovery, full/carried-body text reencryption, nonrepeat,
relabeling and invalid stops. They supply0 blind/fitted recovery-gate credit.
All8 CRC/seed/terminal/book hashes reproduce their retained registry entries.

Of976 word/inventory/first-character proposals,436 give an inadmissible offset;
540 are complete keys. Their4,860 message executions produce5,454 known slots,
4,860 INVALID slots and544,266 later STATE_UNKNOWN slots. First failures are
c2:4,302, c3:540, c5:18; none reaches the15-event body boundary. All4,860
identified prefixes ordinarily reencrypt, but0 complete-message/body proofs.
The518 unchanged source openings give148,797 eligible/130,923 unsupported
checks and0 fits. Repeated shared-member checks are not independent evidence.

Root fully displayed/read P00001..P00072:72 distinct diagnostics/118 characters,
longest4.34 strings are only an imposed one-character crib; there are46 total
characters beyond the imposed first character across distinct strings. Every
origin is already invalid;0 substantive uncribbed FI/EN, full messages or body
strings. RESULT's producer reading_credit0 is preserved; READING_RESULT records
the separate actual reading. No Tier2 promotion or new research-map node.

Use Python3.12 standard library within the original authorized window and fresh
output: `python scripts/tier1_small_splay_crib.py prepare`, then
`python scripts/tier1_small_splay_crib.py actual`. The frozen driver's clock and
overwrite guards intentionally remain; future newly authorized work needs a
separately named driver/output, retaining these original bytes. Preparation
must pass before actual input access. Manifest pins source, inputs, receipts and
ignored bulk. Rebuilding artifacts does not itself supply fresh reading credit.

After reading, the new604,238-byte origin packet was relocated unchanged from
READING_PACKET.jsonl into generated/READING_PACKET.jsonl. Its original hash is
preserved in READING_RESULT and MANIFEST; the manifest gives the exact Move-Item
regeneration step. The committed5,119-byte READING_INDEX retains all72 strings,
all118 characters and origin counts. Full1,443,208-byte outputs and executed
source snapshot stay ignored. No historical answer or earlier artifact moved.

This closes only these8 exact books/four small contiguous palettes/crib offsets/
balanced topology/c0metadata/c1reset/header15carry. Other initial books, shapes,
rank maps and framing are open. Stop this literal tree menu after this screen;
do not expand words, offsets, shapes or fixtures to chase the negative result.
