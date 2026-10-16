#115 literal Spritz83 plaintext-feedback screen

Status: completed Tier1 NOTHING, October16,2026 19:20UTC.
The pre-input19:16UTC declaration is retained below, followed by the outcome.
Root owns this note, scripts/tier1_spritz_feedback.py and
results/tier1_spritz_feedback_20261016/. Read-only source helper owns NONE.
Local stop20:15UTC; overall October17 05:46:59UTC unchanged.

## Different mechanism and assumptions

No Spritz occurs in the exact prior IDEAS/map/source-register search. This
changes the state machine itself, not the seeds/words/initialization of99's
RC4 KSA+faro or the old RC4-held-deck update. Use the published variable-N
Spritz core atN83, with its83-card permutation and six registers. Plaintext
selects a subsequent AbsorbByte action. This is NOT a GAK permutation-action
proof: Spritz Crush is many-to-one. Ordinary forward decoding still works.

Primary source: Rivest/Schuldt, October27,2014,
[Spritz](https://people.csail.mit.edu/rivest/pubs/RS14.pdf), Figure2/section3.2,
AppendixE. Root checked the primary specification and vector table. A helper
misread Whip indentation; root corrected it BEFORE implementation/controls:
Whip(r) does r Updates, then advances w ONCE to the next residue coprimeN.
The prose on printed page10 confirms this. No actual input was involved.

ForN83, D=ceil(sqrt83)=10; bytes mean N-values0..82. AbsorbByte uses base10
low digit then high digit. The fullness boundary is41 NIBBLES and may split
one byte; do not round to a number of whole bytes. StandardN256 vectors
validate the unmodified core; they are not publishedN83 vectors.

Invented channel/feedback, fully fixed before actual input:

1. Canonical alphabet EN27=A-Z+SPACE, FI30=A-Z+ÅÄÖ+SPACE;
   EN31=EN27+.,!? and FI34=FI30+.,!?; uppercase/NFC, no repairs.
2. Eight literal keys LUMIKKI,KOLMISILMÄ,NOITA,SAMPO,KALEVALA,
   VÄINÄMÖINEN,ILMARINEN,LOUHI. Fold each Unicode codepoint mod83 to an
   N-value. Initialize identitySpritz83; Absorb(word values); AbsorbStop.
   This is a declared numeric key encoding, not direct UTF8 or a Noita key.
3. Before plaintext p, obtain z=Drip()%82. Emit
   c=(h+1+((p+z)%82))%83; set h=c; AbsorbByte(p) AFTER emission.
   Decoder computes delta=(c-h)%83. delta0 is invalid; otherwise
   p=(delta-1-z)%82. p>=alphabet length is invalid. Halt at the first invalid
   event, with no feedback or later-state/text recovery after it.
4. c0 is discarded metadata, c1 first text, header15 carries into c16 body,
   one common keyed reset and common unknown primerh0 for allnine messages.
   For each possible first plaintext p0, c1 fixes the complete primer
   h0=c1-1-((p0+z0)%82) mod83. Thus at most976 complete semantic keys:
   8 words x(27+30+31+34). No unknown permutation/key completion or optimizer.

The outer nonzero gap BUILDS IN no adjacent repeats. Common reset/plaintext
builds shared openings. Neither property is new evidence for this invented
adaptation. Generic isomorph preservation/flatness/mod101 are not proved or
claimed; its many-to-one feedback does not inherit deck-equivariance theorems.
Only substantive readable uncribbed text and exact reencryption can supply
SIGNAL. A negative closes only these exact literal keys/core/channel/frame.
This is one bounded exception to broad exploratory-menu caution, not a restart
of any stopped fitted-key solver. No core/word/channel/primer/frame expansion
follows failure. No cryptographic-security or developer-use claim is made.

## Controls, actual release and input allowlist

Before actual input: three published8-byte stream and three8-byte32-hash
prefix vectors atN256; independent immutable-state core oracle for mixed
N83 absorption/drip/fullness/wrap operations. Four public known-key EN/FI
cases must derive the exact primer from the first crib letter, decode/replay
allnine messages, preserve no-repeat and exact common2/G24/G20 geometry and
carried15-header states. Report given-key controls separately from blind
fitted-key recovery (zero gate credit).

Only after PASS: one read of data/derived/messages.json,834847B/SHA256
b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08.
Enumerate all complete keys from E1c1/first-letter hypotheses. E1 rejects a
key for allnine; decode other messages only for full E1 survivors. Check every
shared-opening member for any survivor. Read all retained valid prefixes
and substantive full outputs; invalid diagnostic prefixes are not successful
continuations. Reencrypt every retained prefix, and full/carried bodies for
complete valid messages. No guessed key from text scoring, p-value or null.

Exact other allowlist: instructions/IDEAS/map, this note, prior notes only for
nonoverlap (no imports), primary paper through web, own new public controls/
receipts/generated packets. No other raw/results/scratch/truth/private fixture,
source corpus, downloads/Steam login, run_all or external posting. Tier1 has
no freeze, independent review or map node. On credible text notify the user
immediately and apply retained Tier2; never claim a solution from a prefix.

## Controls passed, before actual input

At19:19UTC, allthree conventional stream and allthree hash prefixes match
the primary table (48 published bytes). All276 mixed immutable-oracleN83
state comparisons pass, including nibble-boundary and w-wrap histories.
Four given-key cases decode36 full messages/36 carried bodies and4108 events
with exact common2/G24/G20/five-header geometry. Zero fitted/blind gate credit.
Source15846B/SHA256705d56981809ad0bc4dee9c929e8c70d414c8ff942495c9732322f736ef211d0;
public controls59295B/SHA2567ef6ba2cd5ce9ffd5c562fe9efc5be745a8413bdc969137bc65024aae2c1464e.
One literal actual batch is now released under the unchanged rule above.

## Completed actual outcome,19:19:27UTC

All976 complete semantic candidates fail E1 before c11, so no key reaches
the body or another message. Counts by first invalid c index:2:628,3:212,
4:100,5:23,6:4,7:4,8:1,9:1,10:3. Longest valid prefix9;976 prefixes contain
1530 characters. All prefixes reencrypt exactly, but that supplies no valid
full-message/decoder evidence. No actual complete or carried-body replay is
claimed, since no full E1 survives. Every possible first crib letter was
included, so no longer supplied opening can rescue these976 candidates.

Root read all176 distinct retained strings/435 characters with exact aliases
covering every prefix. Longest strings are garbled; isolated IN/HI/ZED etc.
are not substantive text. All prefixes are known-invalid diagnostics;0 body
text or SIGNAL. No missing entries/keys were guessed and no source dictionary
or full-crib packet was accessed. The actual core source matches the passed
control snapshot and all manifest pins verify.

Scope: ONLY the eight word/NFC-codepoint-mod83 keys, four fixed small
inventories, first-letter-derived common primer and exact core/channel/
feedback/framing above. This closes neither general Spritz adaptations nor
GAK/XGAK, unknown key words, different framing or every game-derived cipher.
Stop115 without another word/feedback/channel/round/primer variant. Primary
core validation is implementation evidence, not an Eye clue or fitted gate.

[Result](../results/tier1_spritz_feedback_20261016/RESULT.json),
[controls](../results/tier1_spritz_feedback_20261016/CONTROL.json),
[eight literal-key rows](../results/tier1_spritz_feedback_20261016/KEY_PAIRS.md),
[reading coverage](../results/tier1_spritz_feedback_20261016/READING.json),
[source/generated pins and regeneration](../results/tier1_spritz_feedback_20261016/MANIFEST.json).
Commands refuse old output artifacts; regenerate only in a fresh output
location/checkout and retain original result/source bytes.
