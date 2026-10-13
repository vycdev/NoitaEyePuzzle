# Screen09 bounded arbitrary-initial-deck crib test

The initial deck is any bijection of all 83 cards. Canonical EN27/FI30/EN31/FI34 plaintext ranks use j=s*p+u with s nonzero and every valid letter cut nonzero. Emit D[j], swap positions 0/j, then pull position 3*i. The exact scale gauge normalizes s=1, v=u/s and D0_normalized(k)=D0_original(s*k). c0 is opaque metadata; c1 is event0 under a common reset; the first15 text events are the header and state carries into the body.

For each source/v class, original emitted positions x_t must have exactly the observed card equality pattern. Passing classes identify an injective partial D0 only. Every compatible G24/G20 pair at the same inventory/v is merged with slot consistency and label injectivity. No missing deck card is filled. Continuation stops before any update at an unmapped card or an invalid rank/current cut0. The allnine prefix replays are ordinary checks on identified text, not recovered full keys or allnine compatibility.

| Inventory | Supported source pairs | Allowed v | Individual classes | Pattern rejected | Compatible partials | Nominal joins | Pattern-precluded joins | Merges/conflicts | Compatible joints |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| EN27 | 126 | 56 | 7056 | 6756 | 300 | 219520 | 219144 | 376 | 0 |
| FI30 | 215 | 53 | 11395 | 10981 | 414 | 609500 | 608764 | 736 | 0 |
| EN31 | 166 | 52 | 8632 | 8351 | 281 | 357760 | 357406 | 354 | 0 |
| FI34 | 272 | 49 | 13328 | 12946 | 382 | 906255 | 905575 | 680 | 0 |
| Total | 779 | - | 40411 | 39034 | 1377 | 2093035 | 2090889 | 2146 | 0 |

Nominal individual source/v classes:65520 =40411 supported +25109 unsupported. All2146 executable joins conflict; no source-pair combination survives this exact model/frame over any initial deck. This does not exclude different openings, actions, inventories or framing. Old ordered-deck negatives are not reused (prior-negative credit0).

All1377 individual partial maps remain saved. Of these,313 have an identified contradiction in at least one message and1064 remain underidentified. Their12393 message prefixes have11454 STOP_UNKNOWN_D0 and939 STOP_INVALID; none reaches END. All12393 identified prefixes re-encrypt;12 include complete15-event headers,0 include full messages or bodies. These partial headers are conditional checks, not independent evidence for the supplied crib.

READING_HANDOFF.json binds71 nonempty distinct uncribbed strings/181 characters to IDs, UTF8 hashes and complete origin references. Generation and identified-prefix re-encryption are distinct from display/read; producer records display0/read0 and stops for the parent reader. Messages outside the supplied source group can reuse the first2 letters forced by shared cipher openings; those letters provide no new independent plaintext support. No automatic language score or readability claim is made.

Controls:the same four fresh non-affine full-deck fixtures pass final controls after a pre-canonical literal-oracle trace-copy repair. Preserve PRE_CONTROL_FAILURE.json, IMPLEMENTATION_FIX.json and generated/PRE_CONTROL_SOURCE.py. This is four fixtures, not eight or a new blind suite. Final source remained unchanged after successful controls, preparation and the sole actual run. See INPUTS/CONTROLS/PREPARE/RESULT for held raw pins and assumptions; generated rows preserve every partial assignment, source origin, stopped output and invalid flag.
