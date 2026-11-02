# H3 full-key English recovery contract — step926

Synthetic only. Named attempt H3 FULL-KEY DECODE at A27 without a crib (new1254,
the first non-B2 rule from new1240). This is not 923-U1's row-major variant.
The canonical model is Marathon53 small896.py H3, prose CRIB_MODE923_H3.md,
and exact action port short_rule_crib923.cpp. PINS.json fixes their bytes.

All unknowns: six symbols w[0..5] independently in 0..26, affine multiplier
1..82, and offset 0..82. No dictionary, opening guess, supplied reader or hidden
key field. Model ID, alphabet, delay, readers and frame are public. Nominal key
count is 27^6*82*83 = 2,636,783,848,134 (41.261916 bits). Aliases are retained,
never silently discarded or counted as separately identified plaintexts.

Stable sort columns 0..5 by (w[j],j); append sites j,j+6,...<83 in that order.
Face at routed site x is (multiplier*x+offset) mod83. Readers are floor(83*a/27).
At every emission, select reader (letter+sum(previous up to3 letters+1))mod27.
Emit before pulling; the first3 pulls are the +1 frame. Thereafter use the
letter delayed by3. For each letter, independently order first14 readers and
first13 nonreaders. Three rounds move markers n-2 and n-1 forward in the
shortened circle by 1+(letter+w[k])mod3 and 1+(letter+w[k+3])mod4 respectively,
then triple-cut around those two markers, including markers in the middle.
Swap the first three disjoint pairs in each resulting order; add1 to the
swapped site for the pull. Body decks and histories reset independently.

Only actions use w[0..2]mod3,w[3..5]mod4 and letter mod12. Initial decks retain
full symbols. Every one of 720 column permutations and 82*83 affine tuples
gets the first-four-emission bank filter. These four emissions precede any
keyed pull that could affect them: at time t<=3 invert the affine and route,
subtract t, and require membership in the fixed reader bank. This is a necessary
condition independent of plaintext; shared observations are deduplicated only
as identical (face,time) tests. No known-opening predicate is present.

For each retained route, enumerate weakly increasing symbol values, requiring
a strict increase at each descent of column indices. This is a bijection to
all six-symbol strings of that stable order. Its unconditioned count is
binomial(32-descents,6); the sum over routes is 27^6. All 729 values of (w0,w1)
partition the full search; these fixes are enumeration partitions, not oracle
knowledge. Route/affine labels and words jointly cover each nominal key once
before sound rejection. Reduced controls explicitly reduce only symbol and
affine domains while preserving all83 sites and A27 geometry.

The input-only native decoder follows the physical position of each queried
face through every intervening pull. Reject any illegal reader immediately.
The 918 interleaved prefix four-gram and closed-token-cost prunes are retained:
all log probabilities are nonpositive and token costs nonnegative, so a prefix
already below the final floor, or above the final ceiling, cannot recover.
Features exclude the first/last incomplete token; costs are charged only at
closed interior tokens. The exact unchanged A27 v3 finalizer is applied to every
complete candidate surviving these necessary base thresholds. Pin
READABILITY_V3.md SHA256 cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69.
No Finnish scoring. Select maximum four-gram score among accepted candidates,
ties lexicographic (word,multiplier,offset). ANY accepted null candidate fails
that null, regardless of ranking. Legal keys must physically re-encrypt all9
bodies. Caps and unfinished chunks are unresolved, never rejected or credited.

Frozen timing pilot: seeds926500000+10000*i, order PLANT,Gibbs NONE,PLANT,salad.
Fresh book IDs chosen before generation: 161 (Sense and Sensibility),1342
(Pride and Prejudice). Exclude all A27 T/C/H and earlier gate/crib books
11,84,98,2701,345,174,768,1661,219,74,120,76,5186,7000. Both pilot books are
disjoint from that exclusion. Framing is exactly 918 OPENINGS_ONLY_WORD_WINDOWS,
nine lengths98,102,117,101,136,123,118,119,113, total1027; not the full18-passage
Eye framing. Two keyword symbols supplied ONLY for this reduced pilot. Require
2/2 exact, physical re-encryption and0 readable candidates on both completed
nulls. Every candidate gets unchanged v3. Full-width truth-containing route/
affine shards enumerate all six symbols unknown. A separate physical brute
counter checks exact candidate sets and decisions on explicit small domains.
Altered ciphertext, off-by-one reader and wrong H3 expansion must expose their
introduced inconsistency through the real finalizer; other legal keys may exist.

Stage3 failure stops extended timing/gate preparation. No pilot is a recovery
gate; no full gate, Eye search, live request or long job starts in this step.
Awake cap3.5h; one numerical worker; total numerical/build/test wall charge<=45min.
