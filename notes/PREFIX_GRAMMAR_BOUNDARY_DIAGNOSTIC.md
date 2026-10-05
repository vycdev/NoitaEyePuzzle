# Why the four prefix parses survive

The four parse-compatible grammars do not yet supply a useful whole-message
decoding clue. Their completion is guaranteed by just the first 1–7 canonical
trigrams of each original body, independently of the remaining digits.
Preserving the first seven trigrams while shuffling the rest produced at
least four complete parses in all 1,999 controls. In 1,992 controls, at least
four settings also used all 29 leaves. No text or key was fitted in this test.

## What was tested

For an escape pair `(a,b)`, every other quinary digit pair is a leaf; `(a,b)`
requires one more digit, giving five escape leaves. There are 24 leaves of
length two and five of length three. Every possible pair is covered, and all
five escape continuations are permitted. Thus an internal digit sequence is
never rejected: a finite parse can fail only on an unfinished last codeword.
The code lengths satisfy `24/5^2 + 5/5^3 = 1`.

The fixed menu covers all 25 escapes, in both forward and complete-digit-stream
reverse directions. Initial markers are omitted. The primary statistic counts
settings that consume all eight bodies and jointly use all 29 leaves. The
secondary statistic counts all-eight complete parses without the coverage
condition; this matches the historical parse-selection rule. The previously
reported four survivors were known before this diagnostic, so this is a
retrospective comparison, not an independent discovery set.

The first conditional null independently shuffles each body's exact multiset
of canonical trigram labels, rejecting orders with adjacent equal labels.
It preserves lengths, counts, canonical digit composition and the already
observed absence of equal neighboring trigrams. It does not preserve endpoints,
shared motifs or longer serial dependence. Rejection is performed independently
per body, which samples the product of the body-specific conditional nulls.

Every replicate reruns the full 50-setting selection. The fixed seed is
2026100542, with 1,999 replicates, a 1,000-proposal rejection cap per body and
a 50-second soft runtime cap. The run completed in 2.59 seconds without caps.
The [STARTED record](../results/prefix_grammar_diagnostic_actual_v1/STARTED.json)
pins the complete menu, source and input identity before input access.

## Boundary certificate

For a fixed escape, the parser has four relevant states: a codeword boundary,
one pending first digit equal to `a`, one pending first digit different from
`a`, or the pending third digit of an escape. The suffix diagnostic composes
the transition map of successively longer suffixes. It stops only when **all
four possible starting states end at a codeword boundary**. Such a suffix
guarantees completion regardless of the preceding stream; synchronization to
an unfinished state would not suffice.

| Reversed escape | Shortest sufficient suffix, in digits | Corresponding original body beginning |
|---|---:|---:|
| `(0,3)` | 11 or 17 | First 4 or 6 trigrams |
| `(1,0)` | 5 in every body | First 2 trigrams |
| `(1,3)` | 3 in every body | First trigram |
| `(4,0)` | 15 or 21 | First 5 or 7 trigrams |

These are minima for the all-four-states boundary property, not minimum
plaintext explanations. All four settings reverse the digit stream, so its
final suffix is the beginning of the original body. Fixing the first seven
original trigrams therefore preserves completion of all four grammars for
**any** remaining digit sequence. It does not by itself guarantee use of all
29 leaves, which is counted separately.

## Explanatory boundary-conditioned comparison

The second experiment explicitly uses the first result: seven fixed trigrams
were chosen because the largest observed certificate was 21 digits. Its
[fresh STARTED record](../results/prefix_grammar_boundary_diagnostic_actual_v1/STARTED.json)
discloses that adaptive choice before rereading the input. It keeps those
first seven trigrams and shuffles each body's remaining multiset, again
rejecting equal adjacent labels, including across the fixed/movable boundary.
The new fixed seed is 2026100543; the other limits are unchanged. All 1,999
replicates completed in 8.08 seconds.

| Count across the whole 50-setting menu | Observed | Whole-body null: replicates at least as large | First-seven-fixed null: replicates at least as large |
|---|---:|---:|---:|
| All eight parse completely | 4 | 0 / 1,999 | 1,999 / 1,999 |
| All eight parse and use all 29 leaves | 4 | 0 / 1,999 | 1,992 / 1,999 |

The whole-body comparison has a plus-one tail fraction of 0.0005; after fixing
the short beginnings, the full-leaf statistic has a tail fraction of 0.9965.
These describe the specified randomization models, **not** probabilities that
the grammar is correct or incorrect. The change shows that short beginnings
can account for the apparent parse-selection signal. It does not explain
the origin or meaning of those beginnings, exclude a true prefix encoding,
or establish a language. No general statistical claim is made about all
the hypotheses previously explored in this repository.

Both runs use the same isolated first-eight projection (914 labels), with
its brief-pinned digest checked after a fresh exclusive start record. The
first eight have been used extensively. The ninth, raw data and private
Finnish fixture were not accessed.

## Controls and research consequence

The producer DFA matches a separate literal codeword reader in 78,100 tiny
state/word comparisons; all 25,000 block-map checks pass, including reverse
semantics and all four starts. Another 120 controls check suffix minimality,
and small complete-menu and conditional-shuffle checks pass. A separate
design implementation also passed 97,650 synthetic stream comparisons; its
earlier syntax-failed source attempt remains preserved. The original driver
received an independent source review before the first actual run.

The [independent actual audit](../results/prefix_grammar_diagnostic_independent_v5/result.json)
used a byte-regex framing recognizer and literal leaf decoder, without
importing the producer. It reproduced all 3,998 null records, per-body
rejection counts, both observed statistics and all 32 minimal boundary
suffix lengths. Its four earlier failed or capped attempts are preserved;
the successful fifth attempt has its own source and start record. The
third attempt was terminated at its execution cap, not mistaken for a
completed audit after a tool observation timeout.

The decision tree keeps the prefix grammar compatible but removes it from
the next-test shortlist. Another language fit is not justified by successful
parsing alone. A worthwhile continuation needs a prediction about the
message interiors or a concrete, independently testable semantic mechanism.
