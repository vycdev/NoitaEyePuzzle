#106 complete short-period masks from small-alphabet opening cribs

Status: completed Tier1 NOTHING, October16 18:13UTC. The pre-input rule is
retained below; the outcome and exact negative scope follow at the end.
Root owns this note, scripts/tier1_periodic_gap_cribs.py and
results/tier1_periodic_gap_cribs_20261016/. Helper owns NONE, read-only algebra.
Local stop19:10UTC; hard October17 05:46:59UTC remains unchanged.

105's proposed clockwise small-plaintext Wheatstone wheel is cancelled before
implementation:61/old positive-step ABA obstruction already covers it. Zero
new tests/inputs/controls.106 is a new crib-derived-key scope of October11's
periodic nonzero-gap carrier, NOT a newly discovered/source-grounded cipher.
Old trials used eight literal masks and a complete82 plaintext inventory.
The historical P83/P82 inventory is not an input or new plaintext assumption.
80's mod83 additive clock bound does not transfer to the inner mod82 wrap.

## Exact rule and complete-key criterion

Only EN27=`ABCDEFGHIJKLMNOPQRSTUVWXYZ `,
FI30=`ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ `, EN31=EN27+`.,!?`, FI34=FI30+`.,!?`.
Exact order, NFC uppercase, no source repair or guessed plaintext order.
Eight known D books: LUMIKKI,KOLMISILMÄ,NOITA,SAMPO,KALEVALA,
VÄINÄMÖINEN,ILMARINEN,LOUHI. D is stable-unique ord(ch)%83 of the uppercase
word followed by unused0..82 ascending. R is its inverse. No unknown D fit.

At event t, p is the small alphabet's index, K is an L-periodic vector of
residues0..81, and d=1+((p+K[t%L])%82). Update z=(z+d)%83, then emit D[z].
The independent key parameters are the D word, L, all K entries and initial
coordinate Z0. L ranges1..10 ONLY. The output wheel has83 states;82 is an
inner distance residue space, not the plaintext alphabet. c0 is discarded
metadata. c1 is event0, common reset/phase0 and common Z0/K across allnine.
c1..15 are plaintext headers and carry state/phase into body c16. No seed
from c0, per-message key, body reset, reversed read or alternative framing.

For a declared opening p[0:n], derive at t>=1:
u[t]=((R(c[t+1])-R(c[t]))%83)-1,
K[t%L]=(u[t]-p[t])%82. A zero outer gap is invalid, not82 or a skipped event.
Require EVERY phase to be represented at t>=1 and every repeated assignment
to agree. Then derive Z0=(R(c1)-1-((p[0]+K[0])%82))%83. Check the same
complete K/Z0 against every member of its source group, without treating
copied ciphertext/crib constraints as independent confirmation. Derive no
entry from a continuation, and never fill a missing phase. The unknown Z0
was selected BEFORE computation; an earlier informal helper proposal's fixed
Z0=0 was not implemented/tested. Period aliases reduce to the least divisor
period; keep source IDs and period aliases, deduplicate identical full keys.

The fixed public source packet has312 opening hypotheses/779 supported
alphabet pairs, G24=E1/W1/E2 at c1 and G20=E4/W4/E5 at c1. Use single
openings only, no40795 paired-crib menu. All source text bytes remain fixed.
Each supported pair is attempted under eight books and ten periods; short
rows with an unrepresented phase are UNDERIDENTIFIED, not failed full keys.
Only fully derived keys read allnine continuations in canonical order.
At the first zero gap/out-of-alphabet plaintext rank, stop before any update;
retain invalid position and STATE_UNKNOWN, never skip or repair it. Reencrypt
every retained valid prefix, and fully reencrypt any full decoder output.
Inspect every produced candidate string, excluding supplied crib characters
from evidence. Sustained uncribbed FI/EN is SIGNAL; isolated words/validity
or a consistent key alone do not demonstrate a solution.

## Controls, limits and exact input allowlist

Before source packet or Eye values, run four PUBLIC known-rule controls,
one per alphabet, periods1/3/7/10. Derive all mask entries/Z0 from a single
20/24-character group opening, then recover nine full known texts exactly.
Check independent circle encoder/decoder, wrong-crib and phase coverage,
primitive-period aliases, residue/coordinate wrap, zero gaps, invalid small
ranks, ignored distinct metadata and c15/c16 carried phase/state. These are
algebra/implementation controls, not a blind optimizer recovery gate. This
Tier1 attack uses the user's explicit deterministic crib-propagation rule:
every unknown is exactly forced, no optimizer/free completion/stopped fitter.
If a control fails, stop before actual/source access; do not tune this suite.

This conditional clocked deck carrier guarantees no adjacent repeats. Same
plaintext at equal K phase gives D-conjugated translations/equality patterns.
Different phases need not. Equal registered starts are at the same offsets;
unverified plaintext equivalence at other offsets is NOT assumed. This is
not a general guarantee of every Eye isomorph, flatness or mod101 closure.
Allnine are already exposed; there is no holdout or novelty claim.

Context/source-only reads: AGENTS.md, notes/SOLVE_GOAL.md, notes/IDEAS.md,
data/research-map.json, notes/WHEATSTONE_SOURCE_PREFLIGHT.md,
scripts/tier1_periodic_mask_gap.py and scripts/tier1_unshuffled_deck_cribs.py.
Only after controls: results/grimm_small_cribs_20261012/COMPACT_PREFIXES.json
(400837B, SHA256192a86dad5674fcc074bca9f7bce9efc54ba4d314c61b5027c3c80f07fd368c3),
ALPHABETS.json in that exact directory (3855B,
SHA256a4bca7ad34bee22f81b2f5905991ec0d6e59bcafb54708e40cb179128c009d08),
data/derived/messages.json (834847B,
SHA256b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08).
Own source/results may be read for execution/inspection/manifests. No old
result payloads, private fixture, raw/truth search, run_all.py, downloads,
corpus expansion or external post. Bulk outputs/snapshot go in ignored
generated/ with committed size/hash manifest and exact regeneration commands.
Stop after this menu, regardless of result; no more books/periods/cribs/frames.

## Executed outcome and interpretation

Four public known-rule cases passed before source/Eye access:4/4 complete
K/Z0 keys,36/36 full plaintext messages,4108 event/oracle comparisons,
36 carried-body checks and6724 exhaustive inner residue boundaries. Wrong
cribs and missing phases were rejected4/4 each. No blind recovery-gate credit.

The complete bounded menu ran62320 settings in0.66seconds:61168 contradicted
their opening,736 lacked enough known phases (UNDERIDENTIFIED), and416
derived complete distinct keys. Every accepted opening had exactly L+1
characters: each mask phase was assigned ONCE, with zero redundant crib
equations. Thus those keys are interpolations, not independently supported
matches. All eight books produce52 such keys each; no period alias reduced
the416. Longer supplied openings all contradict their phase assignments.

All416 complete keys were decoded across allnine messages with strict
invalid-rank stops and exact prefix re-encryption. Zero fully valid messages,
zero allnine decoders and zero substantive uncribbed text. All3744 diagnostic
strings/22798 characters were inspected via their258 distinct strings
(1667 distinct-string characters); every non-ASCII string was also displayed
with escaped codepoints. Maximum valid prefix16, maximum continuation beyond
its imposed source crib6, `KUÄ!SU` after `KIRJOKARVA`; three one-character
body prefixes supply no evidence. No probability or language score was used.

This closes only these416 full keys under the declared finite source/book/
period/alphabet/framing menu. The736 incomplete settings are UNKNOWN, not
failures of completed keys. Other books, longer periods, different openings,
plaintext orders, framing and GAK/XGAK rules remain untested. Stop106; do not
expand this mask menu or read more text into the fitted short openings.

Receipts: CONTROL.json, ACTUAL_STARTED.json, RESULT.json and READING.json in
results/tier1_periodic_gap_cribs_20261016/. RESULT's AWAITING_READING status is
the immutable pre-inspection state; READING completes it as NOTHING. MANIFEST
pins the exact18090-byte executed source, ignored public controls and all
trials. SUPPLEMENT pins READING and the original pre-input note snapshot.
KEY_PAIRS.md records all eight book rows. Regeneration requires Python3's
standard library only; use MANIFEST's three fresh-output commands, then
inspect every rendered string as documented by READING. Existing receipts
are never overwritten. No new research-map node, review, post or download.
