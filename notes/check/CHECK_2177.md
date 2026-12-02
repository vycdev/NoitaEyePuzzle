# Check of GATHER_2177 (Codex checker, GPT-6, 2026-12-02 14:48:23–14:54:26 UTC)

## Summary

The three cited passages exist and support the main examples in this incomplete checkpoint.

The Simple Connection Protocol example identifies the state reached using a model and an observed input/output pair.

The infinite-code example separates word-count delay from symbol-count delay. Infinite delay leaves some streams ambiguous for arbitrarily long prefixes, while other streams resolve immediately.

Hulpke's basic algorithm takes a group presentation and an index cap. A puzzle application would have to supply any return or nonreturn constraints separately.

The passive observation requirements and bounded rooted coset-table method were already in the repository. The protocol example and the infinite-code distinction add detail.

The note proposes zero testable Eye ideas.

## Counts

| | in note | checked | CONFIRMED | PARTLY | WRONG | UNREACHABLE | NOT A FACT | ALREADY KNOWN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Information | 3 | 3 | 1 | 2 | 0 | 0 | 0 | 2 |

| | in note | checked | NEW AND SOUND | DUPLICATE | ALREADY TESTED | CONTRADICTED | VAGUE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ideas | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| | listed | checked | problems |
| --- | ---: | ---: | --- |
| Sources | 3 | 3 | 2 flagged rows. S2177-1 has the wrong author order and needed cached access. S2177-2 is a previously cited body with a fresh section and needed a TLS workaround. |

## Information items

| # | item (short) | verdict | evidence |
| --- | --- | --- | --- |
| F2177-1 | Passive homing and the SCP example | CONFIRMED · ALREADY KNOWN (general observation model) | §II, pp. 316–317, says the input sequence “might never be observed” and gives `req.conn` with `support.refuse` as a route to state s₂. §§IV–V derive candidate homing sequences from a supplied model and apply them to observed input/output traces. The guarantee concerns the state after the trace. The SCP example adds a concrete illustration. The I/O prerequisite, possible nonoccurrence and distinction between reached and starting states were already recorded. [Paper §§II, IV–V](https://files01.core.ac.uk/download/287447224.pdf#page=2) · [GATHER_2174, lead and F2174-3–4](../gather/GATHER_2174.md#information) · [Step 2163 homing receipt](../../results/gather_2163_20261130/LOCATORS.md#s2163-21--rivest-and-schapire-inference-of-finite-automata-using-homing-sequences-1993) |
| F2177-2 | Verbal versus literal deciphering delay | PARTLY | §3, pp. 4–6, gives `b ∪ ba*c ∪ a*d`, verbal delay 1 and infinite literal delay. For all n ≥ 1, the prefix `baⁿ` can extend either to the single codeword `baⁿc` or to the two codewords `[b][aⁿd]`. Proposition 4 gives an equivalence with a finite-delay automaton for X* whose initial and final state are the same. The note's “only under” overstates the condition for one stream. Finite delay gives a uniform guarantee, while an individual stream beginning with `d` resolves its first codeword immediately in this very code. Step 2174 used another code to illustrate ambiguity at a known boundary. This infinite-code example and the word-versus-symbol distinction add information. [Fascicle §3](https://www-igm.univ-mlv.fr/~perrin/Livres/Livrecodes/Fascicules/Delai/DelaiDechiffrage.pdf#page=5) · [GATHER_2174, F2174-5](../gather/GATHER_2174.md#information) |
| F2177-3 | Bounded coset tables and conjugacy pruning | PARTLY · ALREADY KNOWN (bounded rooted enumeration) | §III.7, printed pp. 74–77, identifies Algorithm III.27 as “without elimination of conjugates.” It tries compatible existing targets or a new coset below the cap, backtracks on a coincidence and returns all subgroups up to that cap. The later variant compares re-rooted tables and keeps a representative per conjugacy class. The basic algorithm lists only a presentation and an index cap as inputs. Separate rooted return and nonreturn constraints belong to the proposed application. The earlier reading already covers bounded tables, re-rooting and why pruning by conjugacy can discard distinctions at a specified reader. [Hulpke §III.7](https://www.math.colostate.edu/~hulpke/lectures/m676cgt/hulpkenotes.pdf#page=82) · [GATHER_2163, F2163-29](../gather/GATHER_2163.md#information) · [Step 2163 low-index receipt](../../results/gather_2163_20261130/LOCATORS.md#s2163-57--conder-and-dobcsányi-applications-and-adaptations-of-the-low-index-subgroups-procedure-2005-issue) · [GATHER_2166, F2166-8](../gather/GATHER_2166.md#information) |

The prior-record check used targeted searches of [EYE_FACTS](../EYE_FACTS.md), [DEV_STATEMENTS](../DEV_STATEMENTS.md), [IDEAS](../IDEAS.md), the [research map](../../data/research-map.json), the [README](../../README.md) and earlier gathering notes. The IDEAS paragraph headed “Step 2177 pending ledger” was folded in after the gathering note and carries no prior-record credit.

## Ideas

| # | idea (short) | verdict | pointer or reason | promise 1-5 | sharpest prediction | cheapest test, cost |
| --- | --- | --- | --- | --- | --- | --- |

The dash row records that the note has zero ideas.

## Sources spot-check

| # | result |
| --- | --- |
| S2177-1 | Full paper and cited passages verified in the cached text of the linked PDF. Direct download returned HTTP 522. The publisher's Crossref deposit gives the author order as Natalia Kushik, Jorge López, Ana Cavalli and Nina Yevtushenko. The exact quotation and SCP example make a targeted read plausible. [CORE paper](https://files01.core.ac.uk/download/287447224.pdf#page=1) · [Crossref record](https://api.crossref.org/works/10.1109/QRS.2016.43) |
| S2177-2 | Downloaded the author-hosted PDF after retrying the exact URL with certificate verification disabled following a hostname mismatch. The fascicle is dated 8 October 2006 and §3 contains the example and Proposition 4. The exact dictionary and locator make a targeted read plausible. This is the same PDF as S2174-5, which cited §2. [Author PDF §3](https://www-igm.univ-mlv.fr/~perrin/Livres/Livrecodes/Fascicules/Delai/DelaiDechiffrage.pdf#page=5) · [GATHER_2174, S2174-5](../gather/GATHER_2174.md#sources) |
| S2177-3 | Downloaded the complete Spring 2024 notes from the Colorado State author page. Printed pp. 74–77 have the cited algorithm and re-rooting discussion. The locator and exact quotation make a targeted read plausible. [Hulpke §III.7](https://www.math.colostate.edu/~hulpke/lectures/m676cgt/hulpkenotes.pdf#page=82) |

All three rows point to source documents and represent distinct bodies within this note. The timing receipt credits 22 seconds of focused reading across the three sources. That is consistent with locating specific passages, and the checkpoint explicitly records the two-hour pass as incomplete. [Timing receipt](../../results/gather_2177_20261130/CHECKPOINTS.md)

## Padding and counting

The note gives no numeric totals. Its tables contain 3 source rows, 3 information rows and 0 ideas. The three information rows each supply a distinct example or algorithm detail. F2177-3 revisits known material and adds Hulpke's explicit branching rule, so the prior coverage is flagged and the row is counted as unpadded. Padded items total 0. The access-only notices sit outside the Information table. There is no reported arithmetic to redo.

CHECK_SUMMARY step=2177 info=3 confirmed=1 partly=2 wrong=0 unreachable=0 notfact=0 known=2 ideas=0 new_sound=0 duplicate=0 tested=0 contradicted=0 vague=0 best_promise=0 padded=0
