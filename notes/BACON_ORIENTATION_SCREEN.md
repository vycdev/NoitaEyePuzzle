# A bounded Bacon biliteral test of eye orientations

No shared binary classification, direction and grouping phase passes the
fixed Bacon alphabet on all eight tested bodies: **0 of 300 settings** survive.
Allowing each body its own direction and phase leaves one syntactically
compatible classification. No Eye plaintext or historical origin is identified.

## Historical rule and explicit Eye hypothesis

Bacon's table represents 24 letters using five binary choices, from `aaaaa`
through `babbb`. Under `a=0`, `b=1`, most-significant bit first, these are values
0 through 23; values 24 through 31 are unused. See the primary text's table
on PDF page 124 (zero-based page 123) in
[The Advancement of Learning, Book VI](https://oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/1433/Bacon_AdvancementLearning0414.pdf).

Applying that table to eyes is a hypothesis, not an authenticated Noita clue.
The frozen model expands every canonical label into three base-five digits
`[n//25, (n//5)%5, n%5]`, preserving leading zero. It tests all 30 nonconstant
classifications of the five orientation values into two binary classes.
Each body is read forward or with the complete flattened digit stream
reversed, with a grouping phase from 0 through 4. Only the incomplete prefix
and tail implied by that framing are ignored. At least one complete group
must remain, and every complete five-bit group must belong to the fixed table.

Two criteria were declared before input access:

- A permissive criterion shares one binary classification but allows each
  body to choose its own direction and phase.
- A common-framing criterion requires the same classification, direction
  and phase for every body.

The old [binary ASCII implementation](../scripts/cipher_models.py) uses
seven- and eight-bit printable-character tests. This five-bit historical
alphabet is a different finite model, not a repeat of that menu.

## Controls, corrections and independent audit

The [producer controls](../results/bacon_orientation_design_v1/attempt_03/COMPLETION.json)
check all 24 table entries and all eight unused patterns. Fast and literal
framing agree on 1,171,800 short quinary cases and 614,100 short binary cases.
Two full-length constructed carriers also pass, but their random digit
triples can represent labels above 82. They are general parser controls,
rather than controls matching the observed label restriction.

Before any actual run, [independent controls](../results/bacon_orientation_independent_v1/review.json)
added two eight-body, 914-label plants restricted to values 0 through 82.
Each three-bit carrier chunk was encoded by selecting a compatible canonical
label. All 2,400 frame checks per plant matched a separate literal oracle,
and each body's 68 planted letter codes were recovered. These controls are
nonunique: four classifications pass the permissive criterion per plant.
Their [common-framing check](../results/bacon_orientation_independent_v1/review_addendum.json)
also passes, with three shared classification/framing settings per plant.

The [actual protocol](../results/bacon_orientation_actual_v1/STARTED.json)
pins both criteria, source files, passing controls and input identity before
reading or hashing the isolated eight-body snapshot. All 2,400 body/frame
records are saved, including each first invalid word and complete decoded
strings for valid frames. No source-text or language-score search is used.

An [independent actual audit](../results/bacon_orientation_actual_independent_v1/COMPLETION.json)
matches every record, invalid witness and decoded string. It also checks the
equivalent rejection rule directly: a five-bit code is at least 24 exactly
when its first two bits are both 1. This checks syntax alone; it does not
verify meaning in any language.

## Outcome and limits

The [completed screen](../results/bacon_orientation_actual_v1/COMPLETION.json)
retains only `[0,0,0,0,1]` under the permissive criterion: orientation 4 maps
to `b`, all other orientations to `a`. There is no direction/phase pair that
works for that map in every body. Thus the common-framing model fails, while
the more permissive model remains compatible. The valid per-body decodings
were inspected in full and supply no coherent complete Eye content; syntax
passing alone is not a decipherment.

This screen concerns the standard canonical digit stream and its reversal,
the fixed 24-entry table, and the stated partial-end convention. Other
carriers, physical traversals, changed tables, changing classifiers, additional
encryption and other framing rules are outside its exclusion. The first eight
have been reused extensively; initial markers and the ninth actual body were
not accessed. Neither the compatibility result nor a familiar historical
mechanism proves that Noita uses Bacon's cipher.

The [historical review](../results/historical_encoding_leads_v1/result.json)
also considered Polybius and Ogham. Its
[addendum](../results/historical_encoding_leads_v1/root_review_addendum.json)
corrects Polybius's final group to four letters and makes the methodological
distinction explicit: authenticated provenance is not required to test a
clearly stated finite hypothesis. Those other analogies supplied no new
specified Eye rule in this pass.
