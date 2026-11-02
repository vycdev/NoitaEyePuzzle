# Step933 frozen Eye input adapter — written before input access

Owner/orchestrator direction authorizes exactly one frozen step930 C1/K1 run.
Read the Eye source only after every Stage0 pin and both stand-ins pass. A pin
mismatch or stand-in failure is FAILED_CONTROL and forbids Eye input access.

The sole source is committed `data/derived/messages.json`. Read its bytes ONCE;
SHA256 must be `b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08`,
equal to the committed EYE_REPEAT_MAP ciphertext_sha256. Parse `messages`, take
`values` in order east1, west1, east2, west2, east3, west3, east4, west4, east5,
and remove each original c0, retaining c1 onward. No other header cut, reverse,
rotation, renaming, arithmetic transform, source discovery or selection.

Require lengths [98,102,117,101,136,123,118,119,113], exactly1027 integers0..82,
all83 labels present and zero within-body adjacent equalities. Also verify the
unchanged frozen reset opening tree/forks (24/24/24/5/9/5/20/20/20, all36pairs).
Any failure is INPUT_BLOCKED; no frozen search or second raw read is allowed.
Write exactly {"ciphertext": [the nine arrays]} to this step's ignored
generated/EYE_INPUT.json, recording its file SHA256 and size. All later stages
use that cached packet; Stage4 uses only newly generated synthetic packets and
must not read either the raw or cached Eye arrays.

Stage2 uses the pinned runner, complete domains, A27v3, T-only ranking,120s cap
and seeds unchanged. The new launcher redirects only administrative writes,
temporary paths and clocks to step933, and uses byte-identical copies of frozen
binaries/training assets. Four904/759 Eye-parent nulls, seeds930900000+i, must
certify before any search. No redraw or substitute; blocked or identity null
means NULL_BUILD_BLOCKED. Seal all outputs before labels or interpretation.

Reserved predictions, still unexamined: C1 must have a common slope with zero
within-body differences outside m*{1..27}mod83. K1 must satisfy every inverse
skip/code/tag step under a legal complete key. Report per-slope counts and K1
first-failure/code/tag counts without fitting settings or changing acceptance.
The all-nine facts already used are83labels, no doubles, the opening tree,
18late rich isomorphs of lengths25..34, normalized body IoC.872..1.043,
pooled1.066 and entropy6.273. These are descriptive report-only comparisons.

If and only if both Eye labels are EYE_EMPTY or INCOMPLETE, Stage4 may use the
unchanged930 synthetic screen design with fresh933 seeds for M1/A3. Pre-measurement
rule: any within-body adjacent double OR zero/288 repeat-rich pair matches gives
MAP_POOR and forbids a pilot. A survivor needs a ciphertext-only whole-domain
16-shard cost control<=120s, then a sealed two-plant/two-K927-null pilot. No Eye
arrays may influence those synthetic implementations, sources or selection.

This document must be git-staged before the sole raw input read. Its staged
bytes are authenticated by the adapter. No shared ledger or frozen927/930 file
may be edited. Start2026-11-02T19:37:00UTC, three-hour measured-awake limit,
45machine-minute inclusive limit, one numerical worker and at most two total
processes/threads. The supplied never-sleep condition makes UTC elapsed a
conservative awake measure. No questions or live owner response are needed.
