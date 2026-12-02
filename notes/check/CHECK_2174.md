# Check of GATHER_2174 (Codex checker, GPT-6, 2026-12-02 14:52:48–14:59:37 UTC)

## Summary

Four information items are accurate. The partial-reset item correctly reports the rank theorem but overstates what a reset can tell us about the starting state.

An observed reset can identify the initial phase if exactly one phase admits the word. A reset that merges several surviving phases only fixes the ending state from the word alone.

Ruszil's carefully synchronizing example requires ten symbols. Moore's machine can reset to a known state even though no single adaptive experiment can always identify its initial state.

The survey's adaptive-depth bound and the known-boundary deciphering-delay example both check out.

All five bodies were verified. The deciphering-delay fascicule was retrieved from a public archive after the original host failed certificate validation.

The sole idea leaves the independent Eye observation unspecified. Its synthetic comparison could check a reader implementation.

## Counts

| | in note | checked | CONFIRMED | PARTLY | WRONG | UNREACHABLE | NOT A FACT | ALREADY KNOWN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Information | 5 | 5 | 4 | 1 | 0 | 0 | 0 | 1 |

| | in note | checked | NEW AND SOUND | DUPLICATE | ALREADY TESTED | CONTRADICTED | VAGUE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ideas | 1 | 1 | 0 | 0 | 0 | 0 | 1 |

| | listed | checked | problems |
| --- | ---: | ---: | --- |
| Sources | 5 | 5 | 0 substantive problems. Two access caveats are documented below. |

## Information items

| # | item (short) | verdict | evidence |
| --- | --- | --- | --- |
| F2174-1 | Partial reset and the rank of a one-word prefix code | PARTLY · ALREADY KNOWN (reset mechanism) | §1.2 says the word is “undefined for all states outside C” and that the image has one state for a partial DFA. §1.4 gives the literal automaton. In §3.8, Proposition 3.17 proves rank k for x = y^k with primitive y, using a single cycle whose letter actions are partial injections. The note's categorical claim about the original start is too strong. A valid rank-one word on this cycle can be defined at only one phase. For primitive x, x itself is defined only at the root, so observing it identifies the starting phase relative to the supplied code. A full known code suffices for phase exclusion, but knowledge that a particular path is undefined also suffices to exclude that start. The numerical bound is on length, and the proof supplies a witness. Occurrence in a passive record is separate. Step 2166 already describes elimination of impossible starts and cites this paper. F2166-49 gives the general phase-exclusion observation. The specific rank-k result is new to the searched record. [§1.2 and Prop. 3.17](https://dmtcs.episciences.org/en/articles/16465/download) · [Earlier phase-exclusion coverage](../gather/GATHER_2166.md#next-reading) |
| F2174-2 | Careful synchronization and the shortest ten-letter word | CONFIRMED | §1 requires that “all transitions are defined” for every start and that the destinations coincide. Fig. 1 supplies the four-state partial graph, including which edges are absent. The source identifies `abca³b²ca` as shortest. Its length is 1 + 1 + 1 + 3 + 2 + 1 + 1 = 10 and (4 − 1)² = 9. An undefined step disqualifies a careful word for that starting set. [§1, Fig. 1, pp. 1–2](https://arxiv.org/pdf/2004.08801) |
| F2174-3 | Moore's single-experiment limit | CONFIRMED | Theorem 1 says “any pair of its states are distinguishable.” Fig. 3 on p. 134 and the proof on p. 139 show that 1 sends q₁ and q₂ to q₃ and 0 sends q₁ and q₃ to q₄. In each pair the initial outputs agree and all outputs agree after merging. Page 135 explicitly permits branching on past outputs. Page 138 uses two copies with the same unknown start and different input words, and p. 139 identifies q₃ as the first experiment's predetermined observed end state. [Fig. 3 and pp. 135–139](https://www.cs.cmu.edu/~cdm/resources/Moore1956-gedanken-experiments.pdf#page=7) |
| F2174-4 | Adaptive identification tree and passive input/output requirements | CONFIRMED | §3.2 and Figs. 3.2–3.3 show the six-state example and why it has an adaptive tree but no preset distinguishing sequence. The quote “we lose information irrevocably” describes two states merged by an input that gives equal outputs. §3.3 bounds the constructed tree's depth by n(n−1)/2 when a complete splitting tree exists, which gives 6 × 5 ÷ 2 = 15 as an upper bound for six states. §7.4 lets the experimenter passively observe input and output together. The recorded Eye material supplies no such pairing. [Survey §§3.2–3.3 and 7.4](https://www.researchgate.net/publication/2985061_Principles_and_Methods_of_Testing_Finite_State_Machines-a_Survey) · [Developer record](../DEV_STATEMENTS.md#verified-recorded-statements) |
| F2174-5 | Infinite deciphering delay with a known left boundary | CONFIRMED | §2, p. 2, Example 1 says the suffix code “has an infinite deciphering delay.” For every d ≥ 0, b(aa)^d has 1 + 2d symbols and is a prefix of ba(aa)^d with 2 + 2d symbols. The two candidate first words share the same left boundary. A known complete endpoint would distinguish these two strings, and the example concerns how much of a continuation must be seen. Proposition 1 addresses finite delay and unique decipherability. [Archived 2006 fascicule, §2](https://web.archive.org/web/20240416092102id_/http://www-igm.univ-mlv.fr/~perrin/Livres/Livrecodes/Fascicules/Delai/DelaiDechiffrage.pdf#page=2) |

## Ideas

| # | idea (short) | verdict | pointer or reason | promise 1–5 | sharpest prediction | cheapest test, cost |
| --- | --- | --- | --- | --- | --- | --- |
| I2174-1 | Compare continuations after a supplied partial reader synchronizes | VAGUE | Once a deterministic reader reaches the same state, the same subsequent input entails the same legality and output by definition. The proposed synthetic packets can check that implication in an implementation. The note gives no fixed reader, independent rule connecting the predicted outputs to observable glyphs, or observable criterion that would reject the Eye hypothesis. Earlier phase exclusion and a concrete four-state reset model cover related mechanisms. The latter was screened on 16 matched practice groups with zero 13-runs and zero target masks, under its own deck and read-swap assumptions. [Step 2166](../gather/GATHER_2166.md#next-reading) · [IM19-CY4](../IDEAS.md#L17855) · [Published record](../EYE_FACTS.md) | — | — | — |

## Sources spot-check

| # | body checked | existence and reading plausibility |
| --- | --- | --- |
| S2174-1 | Berlinkov, Ferens, Ryzhikov and Szykuła | The 2026 journal PDF opened directly. §§1.2–1.5, §3.8 and the exact one-word result appear in the body. [Journal PDF](https://dmtcs.episciences.org/en/articles/16465/download) |
| S2174-2 | Lee and Yannakakis | The cited ResearchGate page exposed the public author-uploaded full-text transcription through its indexed copy, including all three cited sections. The direct shell request returned HTTP 403. The body identifies David Lee and Mihalis Yannakakis and the page credits Yannakakis with the upload. [ResearchGate body](https://www.researchgate.net/publication/2985061_Principles_and_Methods_of_Testing_Finite_State_Machines-a_Survey) |
| S2174-3 | Moore | The CMU-hosted scan opened directly. The cited printed pages and Theorem 1 are present. Fig. 3 on p. 134 independently resolves the state subscripts in the scan. [CMU scan](https://www.cs.cmu.edu/~cdm/resources/Moore1956-gedanken-experiments.pdf) |
| S2174-4 | Ruszil | The arXiv v2 PDF opened directly. §1 gives the word and Fig. 1 displays the four-state graph. [ArXiv PDF](https://arxiv.org/pdf/2004.08801) |
| S2174-5 | Berstel, Perrin and Reutenauer | The cited HTTPS URL failed certificate hostname validation in curl and could not be opened directly by the web tool. The indexed PDF and the Wayback capture of the same university-hosted path over HTTP both expose the 2006 body. I retrieved the archived PDF and read §2, Proposition 1 and Example 1. [Original link](https://www-igm.univ-mlv.fr/~perrin/Livres/Livrecodes/Fascicules/Delai/DelaiDechiffrage.pdf) · [Archived PDF](https://web.archive.org/web/20240416092102id_/http://www-igm.univ-mlv.fr/~perrin/Livres/Livrecodes/Fascicules/Delai/DelaiDechiffrage.pdf) |

All five rows identify distinct bodies whose cited passages could plausibly have been read. The access caveats concern retrieval during this audit.

## Padding and counting

The sequential IDs imply five sources, five Information rows and one Idea, and the actual rows match. The note gives no separate numerical total. The 1994 paper is explicitly outside the Sources list under “Found, not read.” Zero items look padded. F2174-1 repeats a previously recorded mechanism within a substantive new rank proposition, and the other items report distinct results.

I searched the fact and developer records, the idea ledger, the research map, the README and gathering notes predating this note. Earlier coverage includes known-boundary delay in F2166-22 and the homing distinction in S2163-21. The searches did not locate the same deciphering-delay example, the Ruszil example, Moore's counterexample or the survey's depth result. The later ledger entry indexed as 2174-1 points back to the audited note. [Step 2166](../gather/GATHER_2166.md#information) · [Step 2163 homing receipt](../../results/gather_2163_20261130/LOCATORS.md#s2163-21--rivest-and-schapire-inference-of-finite-automata-using-homing-sequences-1993)

CHECK_SUMMARY step=2174 info=5 confirmed=4 partly=1 wrong=0 unreachable=0 notfact=0 known=1 ideas=1 new_sound=0 duplicate=0 tested=0 contradicted=0 vague=1 best_promise=0 padded=0
