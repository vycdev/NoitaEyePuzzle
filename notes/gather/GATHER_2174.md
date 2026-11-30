# Partial parsers and state identification · step 2174 · progress only

A partial parser can rule out a starting state when a visible word has no path from it.
A careful reset instead requires a path from every possible start.
Observable outputs can distinguish starts, but merging silent alternatives can erase their history.
A chosen identifying sequence is not guaranteed to occur in a passive record.
This reading pass is incomplete; no Eye text was read or recovered.

## Sources

The cited sections were read on 2026-11-30 UTC. These are body excerpts, not claims to have read entire works.

| ID | Source and locator |
| --- | --- |
| S2174-1 | Berlinkov, Ferens, Ryzhikov and Szykuła (2026), [journal body](https://dmtcs.episciences.org/en/articles/16465/download), §§1.2–1.5, 3.8, Proposition 3.17. |
| S2174-2 | Lee and Yannakakis (1996), [author-posted survey](https://www.researchgate.net/publication/2985061_Principles_and_Methods_of_Testing_Finite_State_Machines-a_Survey), §§3.2–3.3, 7.4. |
| S2174-3 | Moore (1956), [Gedanken-Experiments](https://www.cs.cmu.edu/~cdm/resources/Moore1956-gedanken-experiments.pdf), pp. 135–139, Theorem 1. |
| S2174-4 | Ruszil (2020), [On synchronization of partial automata](https://arxiv.org/pdf/2004.08801), §1 and Fig. 1. |
| S2174-5 | Berstel, Perrin and Reutenauer (2006), [Deciphering delay](https://www-igm.univ-mlv.fr/~perrin/Livres/Livrecodes/Fascicules/Delai/DelaiDechiffrage.pdf), §2, Proposition 1 and Example 1. |

## Information

| ID and source | Excerpt and finding | Relevance and prerequisites |
| --- | --- | --- |
| F2174-1 · S2174-1 §§1.2, 1.4, 3.8 | “undefined for all states outside C”. A reset word maps the nonempty set of surviving starts to one state. For X={x}, x=y^k with primitive y, the literal automaton has rank k; the construction is a single cycle and letters cannot merge two states. A primitive x has a reset by eliminating other possible phases. | Known code and an actually observed valid word are necessary to discard impossible starts. This is path nonexistence, not a model of missing output; it does not recover the original start. The existence bound specifies a word, not its occurrence in passive data. |
| F2174-2 · S2174-4 §1, Fig. 1 | “all transitions are defined”. Careful synchronization demands every candidate start remain valid throughout and finish at the same state. The four-state example has shortest careful word `abca³b²ca`, length 10, above (4−1)². | A missing transition invalidates that proposed careful word rather than filtering a start. The complete transition graph is supplied; this is a chosen word, no output or repeat trial required. |
| F2174-3 · S2174-3 pp. 138–139 | “any pair of its states are distinguishable”. Moore's machine nevertheless admits no single experiment, even adaptive, identifying every initial state: starting with 1 merges q1 and q2 with equal output, while starting with 0 similarly merges q1 and q3. Two copies at the same initial state can use different experiments; a word can still reset the current state to q3. | Known deterministic machine, chosen inputs and visible outputs are supplied. Pairwise distinguishability and current-state knowledge do not establish initial-state identification in one trial. |
| F2174-4 · S2174-2 §§3.2–3.3, 7.4 | “we lose information irrevocably”. Its adaptive identification tree branches on observed outputs; the worked six-state machine has one but no preset distinguishing sequence. When one exists, its cited construction has maximum depth n(n−1)/2. | The known machine and interactive chosen inputs are supplied, not a reset or second trial. The survey's passive model still observes both input and output; the glyph record alone does not provide both. |
| F2174-5 · S2174-5 §2, Example 1 | “has an infinite deciphering delay”. For {aa, ba, b}, arbitrarily long b(aa)^d stays compatible with a different first codeword ba. | Even a supplied dictionary and known left boundary can leave the first word ambiguous for arbitrarily long continuations. This is not a theorem about an unknown starting phase. |

## Ideas

| ID and origin | Prediction about published glyphs | Deferred comparison and rough cost |
| --- | --- | --- |
| I2174-1 · reasoning from F2174-1 and F2174-3 | If an independently supplied known partial reader maps a shared glyph fragment's surviving phases to one current state, independently framed later identical continuations should yield the reader's same predicted outputs. | First demonstrate on synthetic known-reader packets, compare compatible alternative phases and matched non-reset fragments; freeze the reader and phase convention independently. Roughly 1–2 hours setup and under one CPU minute scoring. This is untested and no reader or continuation semantics are established for the Eyes. |

## Already covered

Step [2166](GATHER_2166.md) covers known prefix-code reset and finite-delay framing, and [2163](GATHER_2163.md) covers unknown permutation transitions and homing. The published fact record and developer statements do not supply a parser, reset, chosen plaintext or source/output pairing. Consulted [Eye facts](../EYE_FACTS.md), [developer statements](../DEV_STATEMENTS.md), IDEAS and the research map for overlap; no raw Eye input opened.

## Found, not read

Lee and Yannakakis (1994), [Testing finite-state machines: state identification and verification](https://doi.org/10.1109/12.272431): abstract and bibliographic record only; not counted as a read body. The survey identifies the result but does not substitute for its proof. Lane 2's unread rooted coset-table, word-return, and framing references remain queued. This progress checkpoint is not the requested 120-minute reading pass.
