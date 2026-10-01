# Linked adjacent-return domain filter

The specified contiguous English27 rank alphabet still fails. The three
other frozen alphabets and an unrestricted numerical alphabet retain nonempty
domains, even when every consecutive same-card return is linked to the
registered suffix action comparisons. These are necessary domains, not a
key, a simultaneous satisfying assignment, or decoded Eye text.

The mechanism is emit the selected card, rotate it to the top, then swap
top and successor. Immediately after an emission, that card has relative
position1. For an intermediate rankq, the card must not be selected:
q differs from its current positionz. Rotate byq and swap the first two
positions. The new target position is0 when (z-q) modN is1, and otherwise
is (z-q) modN. At the next same-card event, its rank must equal this position.
This supplies a finite relation between the intervening ranks and the
returning rank. The filter covers all consecutive returns, with no gap cap.

Forward and backward bit sets compute the exact supported values of each
occurrence in one return relation. Different occurrences of the same global
rank variable are relaxed to independent choices within this calculation.
Intersecting their individual supports is sound pruning, but does not make
the local relation exact under repeated-variable identity. A separate
two-gap relation is exact: the ciphertext returns at gap2 iff the current
rank is F(previous), where F(0)=0 and F(q)=N+1-q for q>=2. Its same-variable
case checks the diagonal explicitly. Rank1 remains permitted at first
events; no adjacent repeats exclude it at later events.

Every reduction records the original constraint, variable, occurrence,
and removed values. A fresh-state replay recomputes the local supports and
reproduces all final domains. None of the passing cases is declared solved.
The log records the pass explicitly, so repeated applications of the same
constraint use fresh domain snapshots. A saved three-pass repeated-variable
regression has no literal solution and replays its full contradiction.

Two separately scoped Eye policies run:

- Independent initial decks, no plaintext correspondence assumptions.
- One common initial deck, literal ciphertext-prefix rank identities, and
  the191 registered suffix action columns, omitting each first action.

The same four alphabets as `adjacent_codebook_probe.py` are frozen:0..26,
0..29, ASCII-minus-32 uppercase plus space, and raw ASCII uppercase plus
space modulo83. The unrestricted case allows all83 ranks. Only0..26 is
rejected, in both policies, by the previously established gap3 impossibility.
The other cases make10 to47 reductions; no further exclusion is inferred.

Controls exhaust120 tiny independently materialized return-word support
sets. Thirty-six random full-deck positives retain all6,480 true ranks.
The full83-card, prefix-matched ASCII plant supplies914 training events;
its key and actual ranks are absent from filter input. It retains all true
ranks, checked only after propagation. This validates a necessary filter
at the real size; it does not calibrate hidden-key recovery.

Run `python scripts/adjacent_return_domains.py`. The deterministic default
uses only the standard library and no earlier output or timed solver.

An independent reviewer reconstructed all ten problems directly from the
raw body streams, actual common-prefix lengths and suffix action graph,
then scalar-replayed every saved reduction and expanded final domain pool.
The review checked10,263 literal return words,500 domain-support cases,
17,472 binary relations,4,000 repeated-variable traces and200 exhaustive
global-assignment cases. A generic log-boundary bug found in that review
was fixed by the explicit pass identifiers; the Eye outcomes were unchanged.
