# PINSOLVE38 protocol

Use synthetic L1249, 29 cards, floor readers, unknown initial card names and 385 known letters (3/8) over nine messages. Use the H59 and H14 search bytes and versions from `0ecb9db27` and the C1 selector and shared-top-20 fallback from `a7de58efc`. For fresh search each arm is capped at 1,200 awake seconds and 400 distinct texts. Each solver child is timed and reaped, has a 4 GiB watchdog and starts with at least 6 GiB free disk. Use at most two solver children and four total awake hours.

## Archive calibration

Compare these rules in increasing order of caution. Pin only originally unknown positions and require both arms to have certificates.

1. Unanimity over the union of the leading 20 texts in each arm, ranked by the frozen C1 five-gram score and encounter order.
2. Unanimity over both whole pools.
3. Whole-pool unanimity with the last six characters of every message freed.

Use the opened two-arm views from 1493, 1498, 1488 and 1490 with the same artifact pins and eligibility as 1502. The rule that pins all its letters correctly on the most nonempty paired views wins. Break ties toward more caution. Report each case, including no-pin views, and apply the winner to the previously abstained 1493 opened Finnish case fi1. Stop if the pilot neither completes nor produces a certificate.

Re-solve with the 1497 compact E+P clause engine, using full materialization with explicit interior letter units. Before building, propagate the native root masks and known glyph positions through pinned transitions and leave disputed transitions free. Retain the original prefix lengths for native root indexing. Apply the stock text blocking clauses and certify one legal key per distinct text. The re-solve cap is 900 awake seconds and 2,000 distinct texts. Only a terminal UNSAT certifies completeness. Test finite key and text sets independently before the pilot.

Choose with C1 on the distinct union in first-arm, second-arm, then pinned encounter order. On C1 abstention apply the unchanged 1502 fallback to the two original arms. There is no extra selection rule. For archive safety, remove every 98%-accurate input-pool text before producing pins, then run the same re-solve and selector on those views and on the archived shuffles. Require zero below-98% returns on those views and silence on every shuffle. A pool with no pins skips the re-solve. A complete empty shuffle must stay silent.

## Development and fresh gate

Freeze by publishing the code, calibration, pinned-engine patch and this protocol to origin before the development re-solve. Reuse the immutable 1502 development pools for EN_a, EN_c, en1, fi0 and the shuffle. Seal decisions and witness hashes before grade-time answer access. Advance only at three or more of four returns with at least 1,007 correct letters, legal keys reproducing all nine ciphertexts for every return, certified equivalent residual positions, and a silent shuffle. Silence requires no selection and no certificate clearing the frozen four-gram floor.

Use the 1502 sampler, publication seals and evaluator separation on admission. Reserve two unused alias-checked English works and two unused alias-checked Finnish works first published after 1870. Publish the source and seed commitments before sampling. Use independently drawn source and key seeds, one matched suffix shuffle, and opaque shuffled labels. Publish packet hashes before search. Run both frozen arms on all five packets, then the same pinned re-solve and selection. Publish all pool hashes and selected-witness hashes before the grader opens the evaluator seed file. Apply the same three-of-four gate. When fewer than 135 minutes remain at entry, publish the sealed packets as a handoff. Use only synthetic inputs.
