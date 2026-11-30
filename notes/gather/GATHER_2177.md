# Passive records and starting states · step 2177 · incomplete checkpoint

A passive record can identify a current state when the right observed trace occurs and the reader is already known.
The protocol example observes inputs and outputs, a stronger record than glyphs alone.
A known dictionary and a known left boundary can identify a first codeword after enough later symbols.
Word-count delay and symbol-count delay can differ for infinite dictionaries.
No readable Eye text appeared; this is not the requested two-hour reading pass.

## Sources

The indicated sections were read on 2026-11-30 UTC. Earlier reads of the 2006 fascicle's §2 and the 2007 slides are background only.

| ID | Distinct body and fresh locator |
| --- | --- |
| S2177-1 | López, Cavalli, Yevtushenko and Kushik (2016), [Improving Protocol Passive Testing](https://files01.core.ac.uk/download/287447224.pdf), §§II, IV–V; Simple Connection Protocol example. |
| S2177-2 | Berstel, Perrin and Reutenauer (2006), [Deciphering delay](https://www-igm.univ-mlv.fr/~perrin/Livres/Livrecodes/Fascicules/Delai/DelaiDechiffrage.pdf), §3, especially Proposition 4 and its infinite-code example. |
| S2177-3 | Alexander Hulpke, [Computational Group Theory lecture notes](https://www.math.colostate.edu/~hulpke/lectures/m676cgt/hulpkenotes.pdf), §III.7, Algorithm III.27 and discussion of conjugacy. |

## Information

| ID and source | Short exact excerpt and observation model | Why it matters |
| --- | --- | --- |
| F2177-1 · S2177-1 §§II, IV–V | “might never be observed”. A supplied protocol model gives a list of short homing input sequences. The observer sees an input/output trace of one running system, with initially unknown state, and uses the output response to identify the *current* state. In the SCP example `req.conn` with `support.refuse` gives state s2. | The known input and output are both needed; no chosen input is assumed to occur. A glyph-only trace lacks one side of this example, and current-state identification does not recover the original state. |
| F2177-2 · S2177-2 §3 | “both definitions differ when X is infinite”. For the known code `b ∪ ba*c ∪ a*d`, verbal delay is 1, but literal delay is infinite: arbitrarily long runs of `a` do not simplify the ambiguity. Proposition 4 connects literal delay to a finite-delay automaton for `X*`. | One supplied, boundary-aligned emitted stream can resolve its first codeword only under the stated delay condition; a bound in codewords alone need not bound visible symbols for an infinite dictionary. This does not identify an unknown original phase. |
| F2177-3 · S2177-3 §III.7 | “without elimination of conjugates”. Given a finitely presented group and index cap, the basic algorithm branches on an existing coset or one new coset and rejects inconsistent deductions. Its complete tables enumerate all subgroups up to that cap; later conjugacy pruning changes what is retained. | A known presentation and rooted action constraints are inputs, not learned from an unlabeled output string. Preserving root distinctions matters for return/nonreturn questions. This elaborates the normal-table observation already covered in F2163-29, not a new puzzle prediction. |

## Ideas

| ID and origin | Glyph prediction | Deferred test and rough cost |
| --- | --- | --- |
| — | No distinct new idea established in this checkpoint. | — |

## Covered and access

[Step 2174](GATHER_2174.md) already covers the survey §§3.2–3.3 and 7.4, Moore pp. 135–139, the two partial-synchronization extracts, and the fascicle §2. [Step 2166](GATHER_2166.md) already covers the Franaszek slide extract and Guesnet's interpreting-delay examples. The [Eye facts](../EYE_FACTS.md), [developer statements](../DEV_STATEMENTS.md), ledger, research map and prior gathering tables were checked as context without opening raw glyph input.

**Found, not read:** Lee and Yannakakis (1994), [DOI 10.1109/12.272431](https://doi.org/10.1109/12.272431), remained abstract/catalogue-only on checked routes. The survey's passive-testing references include [Lee et al. (1997)](https://doi.org/10.1109/ICNP.1997.643699) and Wang–Schwartz (1993); no original full body was established in this pass. Perrin's later Montreal slide sections and further rooted word-return and formal framing material remain to be read. [Timing and next routes](../../results/gather_2177_20261130/CHECKPOINTS.md).
