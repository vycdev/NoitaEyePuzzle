# Complete small-alphabet keys for prefix reversal/right rotation

Status: completed Tier1 NOTHING,October15,2026. All6380 complete keys fail
E1 byc7;85 diagnostic strings read, no substantive passage. Original
assumptions below retained; [interpretation](../results/tier1_prefix_right_keys_20261015/INTERPRETATION.md).

Tier1 screen43. Budget
12:46--13:46UTC, actual cap300s; global deadline October17 05:46:59UTC.
Root owns the new script/result/note in primary; the read-only helper owns
no paths and accesses no ciphertext. Previous turn completed42 and pushed
02b2783; no completed experiment is repeated.

Hypothesis: the existing prefix-right action uses an ordered rotated initial
deck and a consecutive small-letter action table. For plaintext index p,
j=(p+v)mod83, emit D[j], reverse physical positions0..j inclusive, then
rotate the whole deck right one. D0[i]=(i+rho)mod83. Four exact inventories:
EN27 A-Z+SPACE; FI30 A-Z+ÅÄÖ+SPACE; EN31 A-Z+SPACE+.,!?;
FI34 A-Z+ÅÄÖ+SPACE+.,!?. Uppercase only, no source repair or fitted alphabet.
c0 is metadata, c1 first text;15 header actions carry, identical common reset.

The emitted card ends at position1. Exclude every v whose full small-letter
palette contains rank1, guaranteeing no adjacent text repeats. This leaves
83-N offsets per N-character inventory. Every one-character E1 crib gives
rho=(c1-(p+v))mod83. Enumerate all N characters, not selected words:
1512 EN27+1590 FI30+1612 EN31+1666 FI34=6380 complete keys. All83 cards
remain state/cipher labels, not an83-character plaintext alphabet. The
ordered initial deck and consecutive action table are strong assumptions.

For each key, decode allnine in the fixed recorded order, stopping at the
first card rank outside the small membership. Save exact failure/prefix and
unexamined suffix/messages; do not skip gaps or fill meanings. Read every
distinct uncribbed valid prefix, including known-invalid diagnostics. Fully
valid keys require ordinary nine-message reencryption and shared24/20 starts.
A substantive exactly reencrypted uncribbed passage supplies SIGNAL even if
another message disproves the common-key framing. Single letters do not.

Ciphertext determines the numeric rank trajectory from rho independently of
v/inventory. Reuse these calculations across interpretations, recording
logical keys and numeric events separately. No words, phrases, seeds, alternate
actions/frames, arbitrary initial permutation or unknown-key fitter. Beyond
no-repeat and conditional label-isomorphism under identically selected ranks,
other isomorphs/flatness/mod101 are not claimed. Tier1 needs no statistical
null, freeze, independent reviewer or map node for these complete literal rules.

Overlap checked in IDEAS and research-map: prefix-right/higher-return and
prefix-pair-ascii-windows are local arbitrary-deck relaxations, without common
full keys.26/32 use pure reversal with no final rotation. This action is not
move-to-front: endpoint repeated-card rank obstructions do not transfer.
The helper rejected full-source inverse-J as the immediate next step because
long text still leaves unseen cards unbound; no source extension was run.

Exact actual input allowlist:
- scripts/tier1_lore_prefix_cuts.py,19639B,SHA256
  fe8d5b964fee3d9098bcbf8e89ab8a63ab2db57742a41f1e1502699aeae52f44;
  reuse only fixed memberships, named message order, pin/save helpers.
- data/derived/messages.json,SHA256
  b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08.
Source-only context: AGENTS.md,notes/{SOLVE_GOAL,IDEAS,PREFIX_RIGHT_RETURNS,
PREFIX_RIGHT_KEY_PREFLIGHT_20261015}.md,data/research-map.json,
scripts/isomorphism_deck.py. No source crib file or retired P83 inventory.

Before canonical access run four new public known-key controls with200 tail
characters each; independent position scatter versus physical gather at every
state, all83 rank actions, first-letter complete-key containment, shared reset,
15-header carry, metadata exclusion, invalid-card stop and cache reuse,
repeat-character/no-adjacent-output behavior, conditional relabeling. These
are given-key propagation controls and earn0 blind fitted-key gate credit.
Preserve executed source/RESULT/manifest bytes, bulk under ignored generated/.
Cap/unvisited keys are UNKNOWN. No private fixture, broad recursive search,
run_all, downloads/login or external posting.
