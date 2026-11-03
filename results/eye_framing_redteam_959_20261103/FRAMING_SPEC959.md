# Independent Eye framing specification — step 959

Frozen before reading scripts/c1k1_eye_frame933.py or scripts/c1k1_eye_common933.py.
Written sources read: results/c1k1_eye_run_20261102/EYE_INPUT933.md,
STAGE4_PROTOCOL933.md, INPUT_RECEIPT.json, AGENTS.md and data/research-map.json.
The repeat-map metadata confirms that the 151 opening positions form 42 nontrivial
classes and 240 pair equalities. No implementation or production table defines
this rebuild.

The sole authenticated source is data/derived/messages.json, expected SHA-256
b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08.
Read its bytes once after this specification has been committed and pushed.
Use the messages collection and each named record's values, in exactly this order:
east1, west1, east2, west2, east3, west3, east4, west4, east5.
Discard exactly the first integer (original c0) of each record. Retain original
c1 onward, including the published opening/header positions. Do not decode glyphs,
rename labels, subtract offsets, reverse, shift, rotate or cut a second header.
The values already carry the authenticated numeric label convention.

Require lengths 98,102,117,101,136,123,118,119,113; total 1027; integer labels
0 through 82, all 83 used; zero within-body adjacent equalities. The opening
prefix lengths relative to the longest member of each branch are
24,24,24,5,9,5,20,20,20. Equivalently, all nine share two positions; six
(E1,W1,E2,E3,E4,W4) share five; four (E1,W1,E2,E3) share nine;
E1/W1/E2 share 24; E4/W4/E5 share 20. Verify all 36 exact pairwise longest
common prefix lengths, including the separating symbol where both bodies continue.
The six-body and four-body group membership above will be checked, not assumed
from abbreviated tree numbers: an inconsistency in this prose must be reported
as a specification error before scientific interpretation, with no silent repair.

Serialize the object with its sole key ciphertext and these nine arrays using
Python json.dumps(indent=2, sort_keys=True), followed by one newline. Require
10277 bytes and SHA-256
92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f.
Compare bytes directly with the authenticated prior packet named in PINS.json.
Also compare the complete E1/W1 aligned equality mask (including all post-opening
positions) with that prior packet, and record the true positions and the
post-opening-only mask separately. This verifies a known all-message fact;
it does not create held-out evidence.

Independent code must reject six deliberately changed packets: swap two bodies;
cyclically shift one body by one symbol; change the digit significance convention
on numeric labels; reverse one body; retain c0 instead of dropping it; remap one
label. Reject by exact bytes and report which structural checks additionally fail.
No mutation is an authorized alternative Eye framing.

A byte mismatch is FRAMING_MISMATCH and puts every consuming run on HOLD.
A missed mutation is FAILED_CONTROL. Otherwise report FRAMING_SOUND. The raw
read is framing-only, not key fitting. Later recovery/replay access requires the
separate pushed freezes and the owner gate; no earlier Eye runner may be invoked.
