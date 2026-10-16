#97 packet reversal exposes word spaces

Status: completed Tier1 NOTHING for the stated SPACE82/PG7000 model,16:54UTC.
No plaintext/key recovery; the pre-computation rule and scope follow.
Root owns this note, scripts/tier1_packet_space_mask.py and
results/tier1_packet_space_mask_20261016/. Read-only paper helper owns NONE.
Local stop17:50UTC, global October17 05:46:59UTC unchanged. No fitted solver,
keyword/rank/update/source menu or stopped increasing-packet campaign.

This reuses the EXACT October11 equal-width packet operator, not a new cipher:
emit D[r],swap0/r; split82-tail into width-r packets including the final
short packet, reverse packet order and preserve internal order. Its prior
one-literal complete82/c0-decoded trial does not cover this source hypothesis.
Here LEFT is ANY initial83-permutation, plaintext FI30=A-Z ÅÄÖ SPACE with
r=53+index(character),c0metadata/c1text/header15carry. Each message may even
have a different reset deck for the necessary result below; no common reset
is needed. For these ranks the two-packet update simplifies to
[D[r],...,D82,D1,...,D(r-1),D0]. Rank81 is an83-cycle, so this family can
emit all83 labels; a reachability objection does not dispose of it.

## Stronger first test, before three-crib propagation

The emitted card stays at0. At the following event, that old held card is
swapped into the last position of the first width-r packet and therefore
lands at82 after reversing packet order, for EVERY legal r1..82. Thus for
zero-based c1-text indices t>=2:

`cipher[t]==cipher[t-2] iff rank[t]==82 iff plaintext[t]==SPACE`.

Both spaces AND nonspaces must match. This does not constrain the first two
plaintext positions or cross the discarded c0. The law is independent of
initial card names/orders, common-reset assumptions and other letter ranks
provided they never use82. It is not a statistical language-frequency claim.

Before actual input: verify all82 updates against the independent source-
position ordering, all6724 previous/current rank pairs, the simplified
large-rank update and the83-cycle rank81. Four fixed public EN/FI L/S known
texts with random decks/seeds97300..97303 must decode/reencrypt and satisfy
the exact space mask, including unconstrained leading positions. These are
given-key implementation controls,0 blind/fitted recovery credit.

After PASS, exactly one canonical input read and one source read:
- data/derived/messages.json,834847B/SHA256
  b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08;
- data/reference_texts/kalevala_finnish_pg7000.txt,658382B/SHA256
  23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631.

Whole-file NFC/uppercase/NFC, historical L retain only FI letters; S replace
all other runs by one SPACE and trim. Expect lengths468256/539802. One global
format for allnine. L has no spaces, so any observed within-message ABA from
c3 onward immediately contradicts that format, without a window sweep.
S checks every full message-length source window against its complete mask,
ignoring only the first two positions. Stop that format at the first message
with0 matches; predeclared order E1,W2,W1,E2,E3,W3,E4,W4,E5 (the prior record
already distinguishes E1 and W2). No source-offset/deck completion or p-value.
A match is only necessary compatibility, not plaintext/SIGNAL or an actual key.

Supplemental exact allowlist: instructions/IDEAS/map, SMALL_DECK_PHASE_SUMMARY,
scripts/tier1_equal_packet_hold_deck.py as text and ONLY its pure update,
position_oracle functions via AST, this note and own new public controls/
receipts. No other raw/results/scratch/truth/private fixture, broad scan,
run_all, download/login, external post or new app thread. No Tier2 freeze,
reviewer or map entry; compact source/receipts and ignored public snapshots
with SHA/size and exact regeneration. A failure stops this semantic/source
hypothesis; no swapping SPACE with a rare letter to evade its prediction.

## Completed outcome

All82 literal packet/source-position oracle checks,6724 previous/current
rank pairs,30 large-rank simplifications and the rank81 full83-cycle check
pass. Four public known-key texts total702 characters, with694 internal mask
events; full/carried-body replay agrees. Their base L/S strings receive
alphabet-coverage suffixes (including SPACE), and the EN/S case has a separate
leading-space boundary toy. They are not claims about source-window grammar.

The actual marker-omitted corpus has five ABA events: W2 zero-based text22,
E3 text28, W3 text27/77/95. Other messages, including E1, have none. These are
known repeat locations re-used under this model, not new community findings.
In this model they force exactly five spaces from c3 onward; the first two
characters of each message remain unclassified.

Letters-only source text has no SPACE, contradicting W2's forced event.
Its E1 windows trivially satisfy the mask, but this is not a source fit/key:
the allnine hypothesis fails at W2 without a window scan. Spaced source text
has0 compatible E1 windows among all539705 full98-character windows. No other
spaced message, deck inference, three-source merge, plaintext or key was run.
Both formats are rejected for ANY initial deck per message, solely within
the stated SPACE82 semantics, packet update and whole-PG7000 source law.

After the result, a separate direct-substring oracle checks14016 public
binary-mask/boundary cases, all PASS. It fills the rolling matcher's toy
coverage gap; no source, parameters or actual-input result was changed or
rerun, and no fresh-calibration claim is made. The committed toy reproducer
also confirms the existing receipt without overwriting it or reading actual
inputs: `python scripts/check_packet_space_mask_toys.py`.
[Toy receipt](../results/tier1_packet_space_mask_20261016/MASK_TOYS.json).

Stop97. Other plaintext units at82, sources, header/reset conventions and
updates remain open; this is not a language-wide or general deck exclusion.
[Controls](../results/tier1_packet_space_mask_20261016/CONTROL.json),
[actual result](../results/tier1_packet_space_mask_20261016/RESULT.json),
[source/snapshot pins and regeneration](../results/tier1_packet_space_mask_20261016/MANIFEST.json).
