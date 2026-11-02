# Step941 repair freeze

Frozen before either repaired library is built. Synthetic inputs only. Preserve
all frozen 904/917/918/926/928/936/937 bytes and A27 v3 SHA
cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69.

R_OFF removes BOTH native language rejection tests: the four-gram floor is
effectively -1e300 and closed-token word-cost rejection is disabled. Scores and
word costs are still calculated. The complete-text unchanged v3 callback, at
zero tolerance, is the sole acceptance decision. Integer legality, labels,
partition, enumeration, ranking and tie breaking remain 918's.

R_MARGIN retains score rejection only below nextafter(floor-1e-5,-infinity),
and word rejection only above nextafter(ceiling+0.001,+infinity). ERROR_BOUND.md
proves these margins exceed ten times the conservative error bounds. No margin
is applied to the complete-text callback. Model validation requires finite
nonpositive lp, |lp|<=1024 and finite nonnegative token increments<=4096.

Choice: use R_MARGIN only if EVERY Stage2 test passes and it is at least1.5
times faster than R_OFF on the aggregate time of the SAME16 Stage3 shards.
Otherwise use sound R_OFF. A failed repair is REPAIR_UNSOUND. Cap Stage2 at1500
summed machine seconds, Stage3 at1200, H3 audit at600, whole step at4500.

Tests: original boundary; exact oracle sets on all23 frozen937 reduced-width
packets, independently re-enumerated without production imports; at least300
legal key boundary probes from all6 plants, every nonempty NULL packet, and all6
adversarial packets, seed941000000+. Each target is evaluated at its complete
oracle floor and nextafter(floor,+infinity), and at its complete oracle word
ceiling and nextafter(ceiling,-infinity). These stress probes isolate each base
threshold: other v3 clauses are permissive ONLY for the diagnostic (otherwise
the intentionally unreadable NULL/ADVERSARIAL text could never be accepted).
Full23-packet comparisons retain every original v3 clause. Test all selected
keys through the same native evaluate used by the reduced-width search, plus
reduced-width full-enumeration boundary runs for each distinct packet/score.
Identical ciphertext/score/ceiling stress runs may be cached, but every selected
key is individually evaluated; report both counts. This checks the numerical
predicate rather than repeating billions of identical illegal-key visits.

Stage3 shards use full six-symbol domain, single route-affine shard per call,
16 predetermined shards spanning PLANT/NONE/WORD_SALAD/I_ARC. Forecast uses
slowest observed words/second divided by1.5, ideal two-worker scaling, and0.5h
overhead, following932/936. Include historical maximum filtered plant/null
counts. Gate>44h means GATE_TOO_BIG and split plan, no runnable new gate package.
No Eye input is read for forecasting. Package only after selection and pricing;
fresh books disjoint from904–937 source receipts, seeds941200000+10000*i,
OPENINGS_ONLY, same9-case order and exact918 formal success rule. No gate run.

Every stage checks UTC and read-only job progress. Old gate collection only
after RESULT exists and state is no longer running; any old pass is HELD by937.
No b2_eye_a27 request. Verify936 package and integer acceptance/prunes before
submitting H3 A30 when slot is free, respecting any committed939 queue.
