# Support-only projected failure measurements

The frozen 83-card baseline revisits the same failing path assignments
many times under different off-path choices. This justifies testing an
indexed cache of exact local nogoods. It does **not** show that learning
will recover the key or reduce total runtime. No learning, backjumping,
Eye inference, or larger search budget is used in this probe.

## Certificate scope

Only a literal decoded rank outside the already frozen rank set
`Q={0,33,...,58}` is recorded. A failure against a propagated rank domain,
an equality class, or an unknown codebook support bound cannot use this
local certificate. Those constraints may depend on other streams.

A processed ciphertext prefix determines token-deck updates by reading
only the initial-token assignment of each card emitted along that path.
Cards moved as latent neighbors need no identity assignment: tokens move
whether assigned or not. Keeping the assignments of every distinct card
in the prefix therefore preserves the complete prefix token trajectory
and the failing rank. Every assignment outside that prefix can change
without repairing this rank violation.

These are conservative **sufficient** path supports, not proved minimal
causal supports. Each yields the exact nogood clause
`OR(card_to_token[c] != saved_token[c] for c in support)`.
The fixed common-first anchor is omitted only when its token 0 value is a
global cyclic-normalization condition. The initial head remains free;
after the shared first ciphertext output, all compatible heads produce
the same anchored token state. The physical-origin model without this
normalization retains every path literal.

One independently replayable planted example uses common-first anchor
card 69 at token 0 and ciphertext prefix `[69,61,8,40,63,21,61]`. Its five
key literals are:

| Card | Initial token |
| --- | ---: |
| 8 | 33 |
| 21 | 4 |
| 40 | 2 |
| 61 | 1 |
| 63 | 35 |

Starting after the anchor emission with token deck `[1,0,2,...,82]`, the
six following ranks are `[0,33,52,33,52,80]`. Rank 80 is outside Q.
Every bijective completion of these five literals has the same failure,
regardless of all other card labels. This is a plant certificate, not an
Eye key or plaintext interpretation. The virtual anchor update sets a
coordinate frame; it does not supply the first numeric plaintext code.

## Same-budget measurements

The probe preserves the committed baseline traversal exactly: frozen
prefix-matched seed 8305102, first eight streams, 122 suffix columns,
Hall/degree settings, and 100,000 search nodes. Both support-only runs
match the baseline statistics: 122,331 processed edges, 89,452 rejected
states, maximum 51 assigned cards, unknown outcome, and no candidate.

| Quantity | Result |
| --- | ---: |
| Frozen-Q rank failures | 89,452 |
| Unique projected clauses | 21,733 |
| Repeated projected clauses | 67,719 |
| Repeats under changed off-path assignments | 67,719 |
| Distinct support card sets | 13 |
| Distinct failed path nodes | 14 |
| Mean support literals | 16.52 |
| Mean off-path decisions omitted | 28.85 |
| Maximum off-path decisions omitted | 38 |
| Failures retaining the latest decision | 89,452 |
| Immediate backjump distance greater than 0 | 0 |

Thus 75.7% of failures repeat an already observed projected conjunction.
Only 178 unique clauses recur; 21,555 occur once. The most repeated clauses
appear 704 times. The largest omission certificate retains 11 path literals
and omits 38 other decisions. Normalized-anchor token 0 is separately fixed
and is excluded from these decision counts.

The dominant failing path is the plant's east3 prefix through body index 14:
54,973 failures depend on 13 card assignments. The next largest is west2
through index 33, with 11,125 failures and 28 literals. These are zero-based
body indices, and neither a recurrence count nor a location is used to
alter traversal or rank clauses.

As anticipated, the current decision occurs in every recorded support.
That card normally unlocks the path which then fails. The present clauses
therefore support no immediate conflict-directed jump. They can still
forbid a candidate current card/token when all other support literals are
already fixed, avoiding a repeated bad path replay under unrelated choices.
The 13 support-card sets suggest a small number of lookup groups, but any
future cache must learn online without using these archived frequencies
or planted truth to choose clauses. Measurement overhead is observed
around 9.6–9.7 seconds versus the earlier 7.5-second instrumented baseline.

## Controls and reproduction

```text
python scripts/adjacent_nogood_support.py
```

The deterministic stdlib default compares 16 complete N4/N5 key searches
with literal enumeration, including common-first head freedom and fixed
priors which can omit 0 or permit 1 initially. Every survivor set agrees.
It checks 15 saved path certificates against 55 matching full relative-key
completions: every completion has the same rank violation. Default runtime
is about 0.1 second; JSON uses LF and contains no timing fields.

Two original 100,000-node measurements, their original source/temporary-file
hashes, summary histograms, and representative signed key-conjunction
certificates are preserved in
`results/adjacent_nogood_support_attempts.json`. Observed elapsed values
are transcribed from the original stdout and are not regenerated.

```text
python scripts/adjacent_nogood_support.py --mode replay --input results/adjacent_nogood_support_attempts.json
```

Replay checks 26 saved certificate instances using only their token
conjunction and ciphertext prefix, without running a search. The
representatives include the repeated-context and largest-projection
cases. The full 21,733-clause set is counted rather than exported.
Optional fresh measurement, with a separate result path:

```text
python scripts/adjacent_nogood_support.py --mode plant --node-limit 100000 --output SUPPORT.json
```

The next justified test is fixed-prior online clause filtering before
child recursion. Unknown-K4 domain failures require a broader proof and
must not be learned by this frozen-Q-only rule. No cache performance or
83-card recovery benefit is claimed by the support-only results.
