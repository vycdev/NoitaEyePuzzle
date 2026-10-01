# Optional online fixed-prior nogood filter

Online clause filtering removes repeated bad candidate assignments, but
the frozen 83-card key remains unrecovered at the unchanged visited-node
budget. No Eye attempt, larger search budget, archived frequency ranking,
or traversal tuning is used. The stable earlier probes remain unchanged.

## Exact rule and inputs

Only a decoded rank outside the frozen allowed set is learned. The
certificate fixes the initial-token assignments of cards read along that
ciphertext path; it omits unrelated decisions. The existing support
verifier independently replays every unique conjunction before insertion.
An unknown support bound is explicitly rejected. A failure against an
equality class or a propagated domain, when its actual rank still lies in
Q, is never learned by this rule.

The online dictionary groups vectors by their support-card sets, and
indexes groups by card. Groups and vectors are discovered during the
current run. It reads no archive, empirical recurrence list, fitted key,
or plaintext. After baseline MRV and degree scoring choose a card, its
candidate token values are checked against groups whose other literals
are all assigned. A matching vector forbids that value before recursion.
Card scoring and ascending token order stay unchanged; filtering does not
promote another card. No conflict-directed backjump or frequency-based
clause priority is implemented.

Each inference input contains only size, training ciphertext, registered
rank-equality windows, frozen Q, normalization policy, and node/solution
limits. Its key and numeric plaintext fields are null. Exact copies of
these truth-free inputs are included with all four archived attempts.

The 83-card input is the unchanged prefix-matched seed 8305102 and
`Q={0,33,...,58}`: eight streams, 914 events, 825 trie edges, 10 pairs and
122 suffix columns. It uses the public common-first ciphertext card as
the cyclic token 0 anchor while leaving the initial head free. The
withheld ninth stream has 113 events, with 20 shared prefix symbols and 93
beyond that prefix. No candidate was found to predict it.

The separate 11-card calibration freezes `Q={0,2,4,7}` before generating
new ciphertext. It reuses the existing seed 8304101 key and temporal
equality/head-coverage template, renames that template's four numeric
selectors into the fixed Q, and reencodes all streams. This preserves its
word classes and four distinct first selectors while changing its
ciphertext. This is an easier known-prior fixture, not the earlier
unknown-K4 calibration. Its inference receives four streams / 146 events
and 19 paired columns, never the template key, mapping, or numeric ranks.
Only post-inference validation reads truth. The 31-symbol withheld stream
has one shared prefix symbol, leaving 30 beyond that prefix.

## Bounded observations

Both small runs exhaust the key space and return one true relative key,
with all 31 withheld numeric ranks correct. The fixed-prior baseline needs
53 visited nodes; learning needs 51, learns eight clauses and skips two
candidate recursions. These are calibration successes, not Eye content.

Both 83-card runs stop at 100,000 visited nodes and remain unknown, with a
maximum 51 assigned cards:

| Quantity | Baseline | Online cache |
| --- | ---: | ---: |
| Processed trie edges | 122,331 | 134,807 |
| Replayed frozen-Q failures | 89,452 | 70,229 |
| Candidate recursions skipped by cache | 0 | 154,314 |
| Parent choices with every candidate cached bad | 0 | 16,634 |
| Unique clauses learned/replayed | 0 | 70,229 |
| Repeated already-learned failures | 0 | 0 |
| Online support-card groups | 0 | 13 |
| Vector lookup queries | 0 | 260,645 |
| Literal bytes constructed for queries | 0 | 4,496,970 |
| Observed concurrent-run seconds | 11.200 | 21.666 |

The same 100,000-node cap counts **visited** states. It excludes skipped
candidate recursions, so it is not equal total search work or an identical
traversal prefix. The cache reaches beyond parts of the baseline tree by
omitting certified bad choices; 134,807 processed events cannot be read as
a throughput improvement. The two processes were run concurrently, and
their wall values do not establish isolated throughput or a general speed
ratio. Lookup cost and all 70,229 independent clause replays are additional
work. No further budget or isolated timing repetition was run.

The cache has eliminated repeat failures in the visited region and
certifiably blocked many candidate calls. It has not increased the
observed key-assignment maximum or produced an 83-card candidate. The
recovery gate therefore remains unmet.

## Verification and archives

```text
python scripts/adjacent_nogood_search.py
```

The deterministic stdlib default compares 48 complete N4/N5 searches with
literal enumeration, learning on/off, and free/common-first heads. It
checks all 27 learned tiny clauses and 84 matching full-key completions:
every completion retains the certified frozen-rank violation. Unknown
support-bound learning is rejected. Runtime is about 0.2–0.3 seconds, with
LF output and no timing fields.

`results/adjacent_nogood_search_attempts.json` preserves the four original
temporary JSON files by content and SHA256, their source hashes, exact
regenerated inference inputs, and observed stdout timing. It does not
rewrite the original measurements after the replay CLI was added.

```text
python scripts/adjacent_nogood_search.py --replay-result results/adjacent_nogood_search_attempts.json
```

Replay checks the exact inputs, both saved unique small keys and held-out
predictions, the two unknown 83-card records, and eight saved certificate
examples. The original runs independently replayed 70,237 unique learned
clauses in total; the full clause dictionaries are not exported, so
offline archive replay covers the saved certificate subset rather than
claiming to recheck every original conjunction. It never reruns the large
searches. Optional fresh runs require a separate output:

```text
python scripts/adjacent_nogood_search.py --mode search --case plant --node-limit 100000 --no-learning --output BASELINE.json
python scripts/adjacent_nogood_search.py --mode search --case plant --node-limit 100000 --output CACHE.json
```

This establishes an exact online pruning method and bounded measurement,
not a recovered 83-card key, plaintext, or exclusion of the adjacent
cipher family.
