# PRUNE_UNSOUND: exact final-floor candidate is discarded

Do not submit the frozen b2_eye_a27 request, even if the running gate passes.
Do not modify the frozen 904/917/918/928 packages in this step.

The faulty test is `if(score<bound)return false;` at
`results/small_key_longjob2_20261102/search918.cpp:92` (source SHA256
cf4df201bf625950bbe2289fb7e777d647f8e425fcc7914d54159865f90ad6d4).
`native918.py:25` passes the frozen final floor into this interleaved native
accumulator. The complete-text final scorer sums body arrays differently.
Nonpositive increments establish monotonicity in exact arithmetic, but they
do not make these different binary floating-point sums interchangeable.

Concrete witness: historical public A27 NATURAL calibration index362,
book345, seed906800362, independently encoded under B2 keyword
`[8,5,6,5,22,10]`, multiplier69, offset20. Independent physical decoding and
re-encryption pass all1027characters. Frozen v3 accepts the complete plaintext.
Its oracle score and frozen floor are both `-2007.5453470565105`; the native
score is `-2007.545347056511`, lower by `4.547473508864641e-13`.
It is rejected after1027characters, before the complete-candidate callback.

The independent affine enumeration at that fixed keyword has exactly1legal
key; production with language prunes disabled has the same1key and its complete
text passes v3. Production with prunes enabled has0accepted keys and0callback
invocations. BOUNDARY_REPLAY.json records the miss; the ignored witness is
SHA2564169b6cccebb30b116113b662a643653792940b9e5a4d23033bb563a425dc5ec.
The diagnostic is explicitly retrospective calibration reuse, not a fresh gate.

The smallest safe repair in a NEW task-owned version is to pass `bound=-1e300`
when calling Native.search from the gate worker, preserving the lp pointer and
native score calculation/ranking while disabling this native prefix-floor
rejection. Keep the unchanged complete-text v3 callback as the final floor
decision. This avoids changing the acceptance threshold or introducing an
arbitrary acceptance tolerance. Alternatively derive a rigorous outward error
bound covering both accumulation orders before retaining an optimized prune.

First replay this exact witness and the frozen red-team suite against the new
copy. Then re-price the slower search and freeze the revised solver/budget
before any new owner-gate plants. The old gate may finish normally and remain
a historical result; it does not certify the revised engine. No repair or
new gate is run here.
