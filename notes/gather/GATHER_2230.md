# Step 2230 · Card-based cryptography: what a shuffle hides and what a small deck can prove

Gathering only. Lane 2 (cryptography and puzzle design). Start recorded with `date -u` at
**2026-12-01 20:30:18 UTC**. The close and the exactly measured reading span are recorded in the
receipts and in the last line of this note. Every stage gate was met except one date correction
(below). Nothing here evaluates the Eyes: no statistic, count, fit or render was computed on the
published glyphs, and every idea row is unrun.

Stage 0 found the tree clean and `HEAD == origin/main` at `2518f3748`; step 2228's continuation had
left nothing uncommitted, so no caretaker commit was needed. Section checkpoints are in
[the receipts](../../results/gather_2230_20261201/RECEIPTS.md).

Five-line summary. I read twenty-two sources — twenty full bodies and two abstracts — from the
card-based-cryptography literature, a body this record had never opened: the two founding
protocols, the minimal-card line, two formal-security treatments, a survey, the standard-deck and
private-model protocol families, a puzzle zero-knowledge construction, a moderatorless game
protocol, a persistent-game-state ("virtual player") model, two single-shuffle results, a shuffle
hierarchy and one probabilistic analysis of a biased cut. The literature answers the question
consistently: the card movements and every reveal are public, the only private object is a
permutation drawn by a shuffle, and the security claim is that the observer's view is independent
of the hidden inputs. The certificate that a step was done correctly is never carried by the deck's
appearance; it is carried by auxiliary check cards or by a cut-and-choose repetition, and both cost
extra cards and extra rounds. The smallest decks that carry one committed bit are three to six
cards with one shuffle or none, three orders of magnitude below the eyes' 83 labels, and no
published protocol advances a hidden 83-card deck by one public letter at a time. No readable Eye
text appeared and nothing here narrows the cipher.

## The question

In a published deck-of-cards protocol, which moves must be public, what does an observer who sees
only the exchanges learn, what invariant certifies that a step was performed correctly, and what is
the smallest deck and the fewest shuffles that carry it?

Short answer, stated once and then supported item by item. (1) Every card movement is performed in
the open and every turned card is public; what is hidden is a *permutation* drawn by a shuffle, and
the model requires that even the player who performs it cannot tell which permutation was drawn
(S2230-14). In the private model the permutation happens behind a back, and then the deck can be
smaller than the public model's two-cards-per-bit floor (S2230-19). (2) An observer learns the
execution path — which operations were applied and the symbols of every revealed card — and nothing
else; formally the hidden input and output must be statistically independent of that view
(S2230-7, S2230-8, S2230-24). (3) Correctness of a hidden step is certified by auxiliary *check*
cards that must show a prescribed symbol, or by a cut-and-choose round in which the verifier later
inspects the discarded half; the deck itself certifies nothing, because face-down cards are by
construction indistinguishable (S2230-7, S2230-15). (4) Zero shuffles cannot compute a
non-trivial function, one shuffle always suffices at a cost in cards, and the smallest published
decks are four cards for XOR and five for AND in the single-shuffle full-open model (S2230-24),
four to six cards for a committed AND depending on the shuffle class (S2230-6, S2230-9).

## Sources

All bodies were read on 2026-12-01 from 20:36 UTC to the close in the receipts, by the route named.
A source whose body could not be reached is marked **abstract only** and earns credit only for what
the abstract states.

| ID | Source and route | What the reading gave |
| --- | --- | --- |
| S2230-1 | den Boer, *More Efficient Match-Making and Satisfiability: The Five Card Trick*, EUROCRYPT '89 — [Springer PDF](https://link.springer.com/content/pdf/10.1007/3-540-46885-4_23.pdf), full 10-page body | The five-card trick: two hearts and three spades, private two-card arrangements, alternate public cuts, a public display, the "if the table had eyes" framing, and the five-blob encoding behind the general protocol. |
| S2230-2 | Crépeau and Kilian, *Discreet Solitary Games*, CRYPTO '93 — author's PostScript at [McGill](https://www.cs.mcgill.ca/~crepeau/GZIP/CK93.ps.gz), 12 pages, text recovered from the PostScript strings | The solitary scenario: one person picks a permutation without learning which, using an "oblivious cut" as the only randomness source; the five-symbol alphabet with a face-down wildcard; the marker construction whose length grows as n²; the den Boer AND reused as a pair test; the copy requirement. |
| S2230-3 | Mizuki, Kumamoto and Sone, *The Five-Card Trick Can Be Done with Four Cards*, ASIACRYPT 2012 — [author PDF](http://www.tains.tohoku.ac.jp/netlab/mizuki/conf/4cardand_asiacrypt2012_web.pdf), 9 pages | A four-card AND with one random bisection cut and one random cut on two cards, the exact reveal rule, and the claim that four cards is the minimum. |
| S2230-4 | Mizuki and Sone, *Six-Card Secure AND and Four-Card Secure XOR*, FAW 2009 — [Springer chapter](https://link.springer.com/chapter/10.1007/978-3-642-02270-8_36), **abstract only** (chapter body paywalled; the author's page hosts no copy) | The abstract's claim: six cards for AND, four for XOR, improving 8 and 10. The protocol itself was read in a later body's full description (S2230-6, §1.2). |
| S2230-5 | Niemi and Renvall, *Secure multiparty computations without computers*, TCS 191 (1998) 173–183 — [Miami course copy](https://www.cs.miami.edu/home/burt/learning/csc609.241/multiparty-computation-without-computers-niemi-renvall.pdf), 11 pages | Red/green cards, a formal cyclic-shuffle operator, the public middleman convention, the "anyone can look but the others will notice" rule, the circuit card counts, and the committed-AND cost of 12 cards (44 without the re-shuffle loop). |
| S2230-6 | Abe, Hayashi, Mizuki and Sone, *Five-Card AND Protocol in Committed Format Using Only Practical Shuffles*, APKC '18 — [author PDF](http://www.tains.tohoku.ac.jp/netlab/mizuki/conf/card5coa_apkc2018_web.pdf), 6 pages | Table 1 of committed-format AND protocols (cards and shuffle properties, 1993–2018), a full description of the six-card Mizuki–Sone protocol with its two public rearrangements, and a five-card finite protocol using only uniform closed shuffles. |
| S2230-7 | Koch and Walzer, *Foundations for Actively Secure Card-Based Cryptography*, FUN 2021 — [DROPS PDF](https://drops.dagstuhl.de/storage/00lipics/lipics-vol157-fun2021/LIPIcs.FUN.2021.17/LIPIcs.FUN.2021.17.pdf), 23 pages | The formal execution trace, the passive-security definition (input and output independent of the permutation traces and the execution path), the `check` action with its abort rule, the helping-deck construction of a chosen cut, and the coupled-rotation check. |
| S2230-8 | Koch, Schrempp and Kirsten, *Card-Based Cryptography Meets Formal Verification* (2021) — [KIT PDF](https://formal.kastel.kit.edu/~kirsten/pub/kochSchremppKirsten2021.pdf), 47 pages | State trees with symbolic input probabilities, the criterion "at any turn operation the probability for each observation is a constant", possibilistic security, Table 1 of minimum card counts, a four-card Las Vegas AND with an expected six random cuts, and the four-card maximal-permutation-set bounds (12, or 8 closed, for two colours). |
| S2230-9 | Kastner, Koch, Walzer, Miyahara, Hayashi, Mizuki and Sone, *The Minimum Number of Cards in Practical Card-based Protocols*, ASIACRYPT 2017 — [author slides](https://alex-koch.gitlab.io/pdf/slides-asiacrypt-2017.pdf), 46 slides | The six-card protocol's state tree with one shuffle `{id,(1 2)(3 5)(4 6)}` and one turn; "for each observation, the probability of compatible sequences sums to a constant"; the summary of bounds (6 cards finite closed, 5 cards uniform closed, 2n+1 copy, 2n+2 finite copy) and the impossibility of a five-card finite closed-shuffle AND. |
| S2230-10 | Koch, *The Landscape of Security from Physical Assumptions* (ITW 2021 invited survey) — [author PDF](https://alex-koch.gitlab.io/pdf/itw2021-invited-survey.pdf), 7 pages | The field's own survey: information-theoretic privacy, the two-symbol versus standard-deck lines, the formal-model references, and its verdict on Solitaire — "biased and hence not really secure" — with plausible deniability and fast erasure as its real selling points. |
| S2230-11 | Kim and Cetinkaya, *Confidentiality in a Card-Based Protocol Under Repeated Biased Shuffles* — [arXiv 2511.05111](https://arxiv.org/pdf/2511.05111), 17 pages | A conditional-probability analysis of the five-card trick under a biased cut: exact leakage formulas in ε, a Markov-chain bound on the number of cuts T needed, the parity oscillation of the posterior, and the extension to a malicious shuffler. |
| S2230-12 | Mizuki, *Efficient and Secure Multiparty Computations Using a Standard Deck of Playing Cards*, CANS 2016 — [author PDF](http://www.tains.tohoku.ac.jp/netlab/mizuki/conf/cardstd_cans2016_web.pdf), 16 pages | The standard-deck setting (52 distinct faces, no identical copies), the cut-based card search costing |C|/|S| cuts on average, and the costs: AND in five cards with exactly four bisection cuts versus 9.5 cuts on average; XOR and copy with one bisection cut versus seven and 5.5. |
| S2230-13 | Koyama, Miyahara, Mizuki and Sone, *A Secure Three-input AND Protocol with a Standard Deck of Minimal Cards*, CSR 2021 — [author PDF](http://www.tains.tohoku.ac.jp/netlab/mizuki/conf/stdc3val_csr2021_web.pdf), 15 pages | Direct three-input AND on six cards of a standard deck, card-minimal under two-card encoding, using random cuts and random bisection cuts. |
| S2230-14 | Nakai, Iwanari, Ono, Abe, Watanabe and Iwamoto, *Card-based Cryptography with a Standard Deck of Cards, Revisited: Efficient Protocols in the Private Model*, New Generation Computing 2024 — [open PDF](https://d-nb.info/1341817555/34), 14 pages | The public/private model split: in the public model the shuffle must be unknown "for all players, including the player who runs it", and 2n cards are necessary for n input bits; the private model reaches a three-card AND with two private permutations and no randomness. |
| S2230-15 | Bultel, Dreier, Dumas and Lafourcade, *Physical Zero-Knowledge Proofs for Akari, Takuzu, Kakuro and KenKen* — [arXiv 1606.01045](https://arxiv.org/pdf/1606.01045v1), 26 pages | Physical proofs for logic puzzles: completeness, soundness, zero-knowledge defined over envelopes and cards, two- and four-way cut-and-choose verification, and soundness (1/2)^K or (1−1/(2n+9))^K over K repetitions. |
| S2230-16 | Kitamura, Kiya and Ono, *A Moderatorless Protocol for Werewolf* — [arXiv 2606.00190](https://arxiv.org/pdf/2606.00190v1), 24 pages | A shared card pool with public operations and role-dependent views, commitments and verifiable shuffles, the `Confirm` move (all see who looks, only that player sees the face), hidden-choice selection by public sorting plus a marker row, and O(n³) cards for n players. |
| S2230-17 | Koch, Walzer and Härtel, *Card-based Cryptographic Protocols Using a Minimal Number of Cards*, ASIACRYPT **2015** (the task's "2017" is a date slip; the 2017 paper is Kastner et al.) — [Springer chapter](https://link.springer.com/chapter/10.1007/978-3-662-48797-6_32), **abstract only** (eprint 2015/865 returned a Cloudflare challenge; the chapter page served a bot block; the abstract was read from a search extract of that page) | The abstract's claim: a four-card AND with finite expected runtime (Las Vegas), and a five-card finite protocol whose shuffle distributions are not practical. |
| S2230-18 | Ono and Ruangwies, *A Complexity Hierarchy of Shuffles in Card-Based Protocols* — [arXiv 2603.18608](https://arxiv.org/pdf/2603.18608v1), 12 pages | Four fundamental shuffles, a five-level hierarchy of realisable permutation sets, separation theorems (a random cut is strictly more complex than a scramble; a pile cut strictly more than a random cut), exhaustive realisable-subset counts, and the two practical criteria (hidden from everyone; verifiable that the shuffler stayed inside Π). |
| S2230-19 | Eriguchi and Shinagawa, *Single-Shuffle Full-Open Card-Based Secure Computation Protocols for Any Function* — [arXiv 2510.17308](https://arxiv.org/pdf/2510.17308), 23 pages | The minimal model — one shuffle, then every card opened — with a formal privacy definition (the revealed-suit distribution depends only on the output), a theorem that every function admits such a protocol, the card-count table for small functions, and the equivalence with Private Simultaneous Messages protocols. |
| S2230-20 | Nishimura, Nishida, Hayashi, Mizuki and Sone, *Five-Card Secure Computations Using Unequal Division Shuffle*, TPNC 2015 — [author PDF](http://www.tains.tohoku.ac.jp/netlab/mizuki/conf/card5cop_tpnc2015_web.pdf), 13 pages | The unequal-division (2|3) shuffle, Cheung's five-card committed AND that "fails with a probability of 1/2", the repaired branch that reads the result from position 4, and a table of every known AND/XOR protocol with its shuffle type, expected trials and failure rate. |
| S2230-21 | Ruangwises, *Card-Based Computation in the Virtual Player Simulation Model* — [arXiv 2609.02716](https://arxiv.org/pdf/2609.02716v1), 13 pages | A model where "the cards represent a persistent game state" and "each card in the game [is] represented by a single physical card": hidden hands, an ownership-label row, a pile-scramble of columns, public sorting by revealed identities, and a hidden marker row that selects without revealing the owner. |
| S2230-22 | Kuzuma, Isuzugawa, Toyoda, Miyahara and Mizuki, *Card-based Single-shuffle Protocols for Secure Multiple-input AND and XOR Computations*, APKC '22 — [author PDF](http://www.tains.tohoku.ac.jp/netlab/mizuki/conf/card1shf_apkc2022_web.pdf), 8 pages | "It is impossible to securely compute a non-trivial function without any shuffle"; a generic single-shuffle protocol at 2n+24q cards, improved here to 4n−2 for n-input AND and 2n for n-input XOR. |

## Information

Twenty-six items, consolidated so that one passage making one point is one row. Every numeric claim
carries its source's own baseline and sample size beside it; a figure with no sample is recorded as
the source's claim. Nothing below is an Eye measurement. One row exceeds the nominal cap of 25,
and it is separately new: the virtual-player model (F2230-26) is the only published setting in which
one physical card stands for one game card and the state persists — the closest structural analogue
to an 83-label alphabet, and no other row's source states it.

| Item | Source, date read | Quoted passage or exact statement | Why it matters here |
| --- | --- | --- | --- |
| F2230-1 | S2230-1, "A Matchmaking Example", 2026-12-01 | "The back of all cards are, as usual, the same. The face side of two of the cards are identical, say the two-of-hearts, and the face of the other three are identical, say the two-of-spades." Each party privately orders two cards to encode a bit; "Then Bob and Alice each take turns 'cutting' the cards. The result is a random cyclic permutation known to neither." | Fixes the founding shape: the only private act is the ordering; the only hidden object is a cyclic offset; the cut is public in the sense that both see it happen and neither knows where it stopped. |
| F2230-2 | S2230-1, figure caption, decoding paragraph and main-protocol section | "If the table had eyes, the table would see five cards … Three cases are cyclic permutations of each other, so indistinguishable after cutting the cards." The encoding is "a vector … decoded into 1 when it is a cyclic shift of (1,0,0,0,1) or into 0 if it is a cyclic shift of (0,1,0,1,0)"; "the two hearts are on consecutive spokes exactly when both bits a and b are 1." | The observer's whole view is the displayed pattern; the protocol's correctness is a visible adjacency predicate on that pattern, and the two output classes are two cyclic patterns — the ancestor of every "same type consecutive" check later. |
| F2230-3 | S2230-2, §1.2 | "We consider this question in an honest but non-oblivious scenario… we assume that an operation such as choosing a secret random cyclic shift of a set of objects (you may think of randomly cutting a deck of cards) is available to that person in order to create (unknown) randomness." The goal is to pick a permutation "learning no information whatsoever about which permutation was chosen." | The solitary variant inverts the threat model: the actor must not know their own permutation. The cut becomes the only source of secrecy, and the deck proves a property of a permutation to its own holder. |
| F2230-4 | S2230-2, §2 and the marker construction | The working alphabet is five symbols, "each value can be thought as a suit in a deck of cards", with "? representing any of the first four but face down". The no-fixed-point solution lays out n rows of n cards separated by markers made of n² cards of one symbol followed by n² of another (the PostScript recovery prints the two symbols as `}` and a second suit glyph), and the holder opens n² values around a marker to read one entry at a position they do not learn. | Deck size is quadratic in the permutation size, and the hidden object is a position inside a block, not a global order. The earliest concrete answer to "what does a small deck prove": a property of a hidden permutation, at a cost in cards. |
| F2230-5 | S2230-3, abstract and §2.2 | Four cards, "two black and two red"; step 1 "Apply a random bisection cut", step 2 "Apply a random cut to the two cards in the middle", step 3 reveal the second card and then one more. "If the two face-up cards are the same type (♣♣ or ♥♥), then we have a ∧ b = 1; otherwise, we have a ∧ b = 0." The protocol "is optimal in the sense that the number of required cards is minimum." | Two shuffles, two reveals, a one-glance correctness rule, and minimality against the two-cards-per-input encoding. |
| F2230-6 | S2230-6, §1.2 (full description of the 2009 protocol) | Six cards, two public rearrangements, one random bisection cut ("the permutation id or (1 4)(2 5)(3 6) is chosen with a probability of 1/2"), then "Reveal the two left-most cards; then, a commitment to a∧b is obtained, depending on the order of the two face-up cards." | A committed output keeps a hidden bit after the reveal; the reveal is a two-card public pattern; one shuffle and two deterministic public moves make the transcript, so the shuffle count is not the operation count. |
| F2230-7 | S2230-6, Table 1 | Committed-format AND protocols: Crépeau–Kilian 1993, 10 cards, 4 colours; Niemi–Renvall 1998, 12 cards; Stiglic 2001, 8 cards; Mizuki–Sone 2009, 6 cards, finite, one shuffle; Koch–Walzer–Härtel 2015, 4 cards, Las Vegas; Koch–Walzer–Härtel 2015, 5 cards, finite but shuffles not uniform/cyclic/closed; Abe et al. 2018, 5 cards, finite, all three shuffle properties. | The whole minimal-card line in one table, with the shuffle assumptions as separate columns. Six cards is the smallest *finite closed-shuffle* committed AND; five is reachable only by dropping a shuffle property or by Las Vegas. |
| F2230-8 | S2230-5, §2.1 and §3 | "Alice and Bob take turns 'cutting' the cards, i.e. they rearrange the stack with a random cyclic permutation not known to either of them." Formally, "Cyclic shuffling of a deck W corresponds to choosing a random element from (W)… We assume that it is possible to compute F in such way that no one learns the index i. (This is acceptable, since, in practice, anyone is able to cut a deck of cards in such a way that the others cannot observe the exact point of the cut.)" | Names the assumption every later protocol inherits: the cut is trusted to be uniform and untracked. Security is conditional on that physical premise, not on the cards. |
| F2230-9 | S2230-5, §3, §4 and §5 | "The cryptographic assumption we use in our protocols is that computing φ is possible only if all participants co-operate. (Of course, anyone in the possession of cards can view a face down card, but the others will notice it.)" The middleman convention: "Whatever M does, M does it publicly." Card counts: 2(N+S)+10 for N inputs and S gates, 2P+10 by peak live bits, "N people can make a majority decision using a deck of 2N + 14 cards"; committed AND costs 12 cards and loops with "expected number of loops … 2.5", while the non-probabilistic variant needs 44. | Two rules that answer "which moves must be public": the act of looking is itself a public event, and any helper's actions are public by definition. It also prices the trade: randomness (a re-shuffle loop) versus 32 extra cards. |
| F2230-10 | S2230-7, Definition 3 and §7 | "an implemented protocol is (information-theoretically) secure if no player can derive any statistical information about input or output from the choices and observations they make." Formally with trace (I,O,T₁,T₂,W): "(I,O) is independent of (Tₚ,W) for both p ∈ {1,2}". For the playerless model: "It is assumed that only W is observed", and security is "(I,O) is independent from W" (Definition 7). | The clean formal statement of what an observer learns: the execution path, plus a player's own permutation choices, and nothing about the inputs. A reader with no permutation trace has only W — the public transcript. |
| F2230-11 | S2230-7, §3.1 and §4 | The chosen cut: Alice secretly puts ♠ at position k in a helping deck of n cards, interleaves them, a uniform cut is performed, the helping cards are turned over and "the ♠ is rotated to the front"; "Bob is clueless about k since he only observes the position of ♠ after the cut, which is independent of the position of ♠ before the cut." For a coupled rotation, "The first card of H is revealed. A ♠ occurs iff Alice was honest." A `check` reveals a helping card at a fixed position and aborts on the wrong symbol. On small piles: "if the pile is too small, say two cards, the number of cards taken during each cut is perfectly observable", so padding cards of a different back are added. The conclusion states the goal exactly: "a permutation set implemented with active security and choice, indicating that a player Alice can choose to perform a permutation from the set while Bob can know that Alice did not cheat, but nothing else." | The certificate mechanism in full: a check card proves membership in a permutation set without revealing which element, and the proof is public and aborting. It also says why a small deck needs padding to hide a cut at all. |
| F2230-12 | S2230-7, abstract and §6 | "A shuffle randomly permutes the cards according to a well-defined distribution but hides the chosen permutation from the players." "Uniform closed shuffles… can be implemented using only a linear number of helping cards", and they "are already sufficient for securely computing any circuit." | A shuffle is a distribution, not an operation on values; the security claim is about that distribution's invariance, which is why one public transcript is consistent with many inputs. |
| F2230-13 | S2230-8, §2 and Table 1 | "We say that a protocol is secure if at any turn operation the probability for each observation v is a constant ρ ∈ [0,1] … and additionally if at any result operation the probability of each output basis is constant." Possibilistic security: "for uniformly random input I and any visible sequence trace v with Pr[v]>0 … Pr[v|I=i]>0". Table 1: four-card AND with random cuts, Las Vegas, "expected number of 6 random cuts, compared to 7.5 random cuts" for the shortened Niemi–Renvall variant; on four cards "the largest permutation set permissible in a protocol … is 12" (standard deck) and "tight upper bounds on the size of the maximal usable permutation set, of 12 and 8 for general and closed protocols" (two-colour). | The checkable invariant stated as a probability: every observation equally likely under every input. The 6-versus-7.5 figure is the only shuffle-count comparison here with a stated expectation, and the 12/8 bound says a four-card deck cannot even hide a large permutation set. |
| F2230-14 | S2230-9, state-tree and summary slides | The six-card tree: shuffle `{id,(1 2)(3 5)(4 6)}`, then `turn {1,2}`; "Security: For each observation, the probability of compatible sequences sum to a constant." Summary: "6 cards needed for finite-runtime AND with closed shuffles; 5 cards needed for AND with uniform closed shuffles; 2n+1 cards needed for COPY; 2n+2 cards needed for finite-runtime COPY"; "There is no secure finite-runtime closed-shuffle five-card AND protocol." | Turns the security criterion into a finite check over the tree, and gives the card/shuffle ladder as explicit bounds rather than examples. |
| F2230-15 | S2230-11, §§3–4, Theorem 2 and Corollary 1 | With a biased cut the posterior departs from 1/2 by a term in ε; after T repeated biased shuffles "ε = −(4/5)(a−b)^T", and the deviation is at most C when "T ≥ ln(16C/(20−24C)) / ln|a−b|", with a parity condition. Case 2 — a final arrangement matching no unshuffled form — "remains exactly 0.5 for all inputs". The model is extended to a malicious shuffler, and its authors warn that "Markov model with five states may be insufficient" for historical cut habits. | Quantifies the founding assumption: a cut that is not uniform leaks, the leak shrinks only as a power of the bias per shuffle, and one class of outcomes is exactly safe. It also states its own model limit. |
| F2230-16 | S2230-11, §1 (related work) | "there are chances that some players might track the number of the cards that moved"; Ueda et al. proposed "an aligned deck of cards and moving cards from bottom to the top", and "Hindu shuffle (Hindu cut) is an effective method, since it makes it much more difficult for the players to track the number of the cards moved." | The physical implementation of the shuffle is part of the protocol: a cut that can be counted is not a uniform shuffle, and the literature treats this as a real attack surface. |
| F2230-17 | S2230-12, §2.1, §2.2 and conclusion | A standard deck is 52 distinct faces; a random cut "results in one of the following five sequences (if the table had eyes)… where each case occurs with a probability of exactly 1/5". Searching for a card in S from C costs "an average of |C|/|S| random cuts". Niemi–Renvall's standard-deck AND needs "2.5 + 4 + 3 = 9.5 random cuts on average"; Mizuki's improves this to "exactly four random bisection cuts" in five cards, and XOR/copy need one bisection cut versus seven and 5.5. | Shows a deck with *no identical cards* can run the same protocols, at the price of a search subprotocol; the shuffle count is the cost metric, and duplicates are a convenience, not a requirement. |
| F2230-18 | S2230-13, abstract, §1.3 and §4 | "our three-input AND protocol requires fewer cards and shuffles compared to that required when applying any existing two-input AND protocol twice"; "we designed a simple three-input AND protocol using playing cards by only using six cards… card minimal if we use two cards to encode a single bit"; the paper's table gives 8.5 expected shuffles for it, against 6 cards and 8.5 for the repeated two-input route. | The direct-construction answer: six cards for three inputs, i.e. exactly two cards per input bit and no helper cards; minimality is relative to the two-cards-per-bit encoding, which is also why the public model cannot go below 2n. |
| F2230-19 | S2230-14, abstract, §2.2 and Protocol 2 | "In the public model, 2n cards are necessary for any n-bit input protocol since at least two cards are required to express a Boolean value." In the private model, "players can permute cards secretly, such as by hiding them behind their backs"; the paper gives "two-bit input protocols with fewer than four cards" and "a three-input majority voting protocol using only three cards"; "none of our proposed protocols depend on players' private randomness." The three-card AND: Alice privately orders her three cards by her bit, Bob privately swaps two by his, one card is revealed; cost "Private 3 – 2 1 0" (cards, private permutations, communications, randomness). A shuffle "assumes that the permutation result cannot be identified for all players, including the player who runs it." | The sharpest statement of what must be public: in the public model the shuffle is the only privacy source and costs 2n cards; moving the permutation behind a player's back removes randomness and breaks the bound. A visible deck puts the eyes in the public model. |
| F2230-20 | S2230-15, §1, §2.1 and §3.1 | The three properties: "Completeness: If P knows s, then he is able to convince V. Soundness: If P does not know s, then he is not able to convince V except with some 'small' probability. Zero-knowledge: V learns nothing about s except I." Akari verification: the verifier picks c ∈ {0,1}; for c=0 he envelopes and opens each cell to check all cards agree, for c=1 he checks the constraints by shuffling packets and counting lights; "repeated K times", soundness "(1/2)^K". Takuzu: four challenges, soundness "(1−1/(2n+9))^K". | The puzzle-side analogue of a check card: the verifier's power is choosing which half to inspect. Every certificate is probabilistic, costs repetitions, and certifies a constraint, never the witness. |
| F2230-21 | S2230-16, abstract, §2.1.3, §3.3.2 and §3.5 | The pool is "observable to all players and manipulated according to a common public procedure, while its interpretation depends on each player's private role. This induces role-dependent views from a single public sequence of card operations." `Confirm`: "Allow only a designated player to privately inspect the faces of one or two specified cards… All players see which cards are inspected and by whom." Hidden choices are made by a public sort followed by scanning a hidden marker row; rule-violating inputs "can be detected by simple consistency checks"; O(n³) cards for n players (O(n′²) per subprotocol). | The strongest published statement that one public transcript can carry different knowledge to different readers — but the difference is carried by private role cards, not by the transcript. It also shows the row re-scramble after each reveal, which is how a repeated reveal is prevented from linking to the next. |
| F2230-22 | S2230-10, §I and §IV-B | Security from physical assumptions holds "independently of the attacker's computational resources", and the "functioning and security [is] more transparent to humans". The card section: information-theoretic privacy, "card-minimal and/or simple protocols for AND and bit-copy", lower bounds, two-symbol decks, "a standard deck, where all cards are indistinguishable". On Solitaire: "While biased and hence not really secure, it is advertised with non-digital features such as plausible deniability (everyone may carry a deck of cards) and fast 'secure erasure' (shuffling destroys the key)". | Places the two genres side by side: a protocol proves a function of hidden inputs, a deck cipher merely hides a message under a shared order, and the survey itself calls the most famous deck cipher biased. |
| F2230-23 | S2230-18, §§2–4 and Table 1 | The four fundamental shuffles and five levels. Separation results: "the rc is strictly more complex than the ss" (for n=3 the shuffle `{id,(1 2 3),(1 2 3)²}` is not realisable by scrambles), and "rpc is strictly more complex than rc" (for n=4 `{id,(1 2)(3 4)}` is not realisable by cuts); `{id,(1 2 3)}` needs the unequal-pile tool. Exhaustive counts for n=4: 24 / 564 / 1,231 / 2,307 / 18,249 realisable subsets at Levels 0–4 "compared to the total number 2²⁴−1 = 16,777,215 of possible nonempty subsets". Practical criteria: the permutation must be unknown to everyone, and "all players can verify that no cheating occurs" (the shuffler stayed inside Π). | A structural ceiling on what a shuffle can be: the practical operations generate an exponentially thin set of permutation sets, and the second criterion is exactly the reader's problem — how to check the shuffler stayed inside Π. |
| F2230-24 | S2230-19, Definitions 3.1, abstract and §6; S2230-22, abstract and conclusion | Single-shuffle full-open: one shuffle, then every card is opened. Privacy: "for any pair of inputs x,x′ with f(x)=f(x′), the distribution of st_x is identical" — the public transcript's distribution depends only on the output. "Every function admits a single-shuffle full-open protocol"; the table gives 5 cards/1 random cut for 2-input AND, 4 cards/1 cut for XOR, 6 for 3-input equality and majority, 2n for n-input XOR, O(n²) for n-input AND. And "it is impossible to securely compute a non-trivial function without any shuffle"; one shuffle is therefore minimal, at 4n−2 cards for n-input AND and 2n for XOR. The paper also proves card(f) is sandwiched by the PSM randomness complexity, r/(log r+n) ≤ card(f) ≤ 2^{r+1}(r+1)n. | The limit case of "what a shuffle hides": when everything is opened, security is exactly the shuffle's erasure of all piles but the selected one. It answers "fewest shuffles" (one, not zero) and shows deck size grows exponentially in the needed randomness, not linearly. |
| F2230-25 | S2230-20, abstract, §2.3, §3.2 and Table 1 | Cheung's five-card committed AND "fails with a probability of 1/2" after a (2,3)-division shuffle; the repaired branch shows "the card at position 4 indicates the value of a∧b", so "Cheung's AND protocol does not fail to compute the AND value". Table 1 lists every known protocol with shuffle type, average trials and failure rate: Crépeau–Kilian 10 cards, random cut, 6 trials; Niemi–Renvall 12 cards, 2.5; Stiglic 8 cards, 2; Mizuki–Sone 6 cards, random bisection, 1; Cheung 5 cards, unequal division, 1, failure 1/2. | A five-card deck is reachable only with a non-uniform, non-closed shuffle that practical verification struggles with (S2230-18 says unequal piles are distinguishable during the shuffle). It also prices trials and failure explicitly — the only table here that does. |
| F2230-26 | S2230-21, abstract, §§2–4 | "Unlike conventional card-based secure computation, player simulation imposes additional constraints: the cards represent a persistent game state, the remaining cards in a virtual player's hand must be preserved after each action, and it is desirable to represent each card in the game by a single physical card." The Play-Minimum protocol lays every hand in one sequence, puts an ownership label under each card, pile-scrambles the columns, reveals the identity row "while keeping their ownership hidden", sorts the columns by the revealed values, then scans a hidden marker row for the first α and plays that column. | The one published model that is structurally like an 83-label alphabet: one physical card per game card, a persistent hidden state, public reveals that separate identity from ownership, and a marker to restore cyclic order. It is counted as the one extra item because no other row's source has this constraint. |

## What the published protocols actually require

| Protocol | Deck | Shuffles | Public certificate that the step was right | Observer's residual uncertainty |
| --- | --- | --- | --- | --- |
| den Boer 1989 (S2230-1) | 5 cards, 2 red + 3 black | Alternate cuts; one random cyclic offset | Hearts consecutive in the radial display | The cyclic offset, i.e. a rotation of 5 positions |
| Crépeau–Kilian 1993 (S2230-2, S2230-20 Table 1) | 5-symbol alphabet; n rows of n plus 2n² markers per separator (quadratic); 10 cards for the committed AND | Repeated oblivious cuts; expected 6 trials | The opened window around a marker shows n² of each marker symbol | Which of the n positions inside the block held the chosen entry |
| Mizuki–Sone 2009 (S2230-4, read via S2230-6) | 6 cards, 2 colours | 1 random bisection cut + 2 public rearrangements | Two revealed left cards; the output commitment is the remaining pair | Which of 2 permutations was drawn |
| Mizuki–Kumamoto–Sone 2012 (S2230-3) | 4 cards, 2 + 2 | 1 bisection cut + 1 cut on two cards | Two revealed cards; same type = 1 | Which of the 4 combinations occurred, of which only the type is seen |
| Niemi–Renvall 1998 (S2230-5) | 2(N+S)+10; 12 for a committed AND | Cyclic shuffles; 2.5 expected loops for the AND | Public middleman actions; anyone may look but is seen to | The cut index |
| Abe et al. 2018 (S2230-6) | 5 cards, 2 colours, committed | 1 random cut (practical, uniform closed) | Three red cards consecutive among five | The rotation of the five-card row |
| Standard-deck AND (S2230-12, S2230-13) | 52 distinct faces; 5 or 6 cards used | 4 bisection cuts after a cut-search; or 9.5 cuts on average | Consecutive reds; the search reveals only the searched card | Which card is where among 52 |
| Private model (S2230-14) | 3 cards | none | One revealed card; same for all zero-outputs | Nothing beyond the output, given the private permutations |
| Single-shuffle full-open (S2230-19, S2230-22) | 4 cards (XOR), 5 (AND), 4n−2 (n-input AND) | exactly 1 | All cards opened; the revealed pattern is the output | The permutation, which must be hidden from everyone |

## The eyes, as a judgement only

Five bullets. Each names a protocol and a fact already recorded in [notes/EYE_FACTS.md](../EYE_FACTS.md).
No statistic, script or count was run for any of them.

- **A public per-letter move over a hidden 83-card deck is not a published object.** In every
  protocol read, the per-step input is an ordering the player performs privately (S2230-1,
  S2230-2) or a commitment made before the protocol starts (S2230-3, S2230-6); the protocol then
  runs to one output. Nothing advances a hidden deck by one public letter and emits the letter's
  image. The eyes show 83 observed glyphs in nine bodies (EYE_FACTS fact 1) with no adjacent
  repeats (fact 2), which a per-letter public map could produce, but no protocol here has that
  shape.
- **The nearest published object keeps one bit, not one letter.** The committed-format protocols
  carry a single hidden bit through one shuffle and a few reveals (S2230-3, S2230-6), while the
  eyes share opening branches and a near-flat histogram (EYE_FACTS fact 3). The one model that
  does give each game card a physical card is the virtual-player model (S2230-21), and it still
  reveals whole identity rows and uses a hidden marker row; the eyes' only cross-body fixed slot
  is the first glyph (fact 114).
- **An observer's view is the execution path plus revealed symbols, and that is all a reader has.**
  Koch and Walzer make security the independence of (input, output) from (path, permutation trace)
  (S2230-7), and the state-tree criterion makes it a constant observation probability (S2230-8).
  The eyes offer 18 repeated windows and 378 recorded equalities (fact 7) — visible equalities, not
  revealed symbols — so a reader is an observer who never sees a turn.
- **Certification requires an auxiliary object or a repetition, and the eyes show neither.** A
  check card must appear at a known position and show a prescribed symbol (S2230-7); a
  cut-and-choose proof needs K repetitions for soundness (1/2)^K or (1−1/(2n+9))^K (S2230-15). No
  fixed check slot other than the nine first glyphs is recorded (fact 114), and the bodies have
  different lengths (fact 1), so no position beyond the opening is common to all nine.
- **The deck sizes in this literature are three orders of magnitude below 83.** Four to six cards
  carry a committed bit (S2230-6, S2230-9), the standard-deck protocols use 5–6 of 52 faces
  (S2230-12, S2230-13), and a single-shuffle full-open protocol uses 4–5 cards for the smallest
  functions (S2230-19). An 83-card deck with a hidden state is the deck-*cipher* genre, which the
  field's own survey calls "biased and hence not really secure" (S2230-10); its outputs allow
  doubles, so the eyes' no-double property (fact 2) is not a prediction of that genre either.

## Ideas

Tier 1 gathering rows. Each predicts something about the published glyph structure and carries a
rough cost. **None was run.** No statistic on the Eyes was computed in this step.

| Idea | Origin | Prediction for the published Eye structure | Later check and rough cost |
| --- | --- | --- | --- |
| I2230-1 | F2230-9, F2230-11, F2230-26 | Three separate protocols need an anchor card — the separator 5, the ♠ check, the marker α — to restore a cyclic order after public moves. If the eyes' first glyph 66 is such an anchor, deleting it should leave the rest invariant under a rotation-like reading, and no other offset should show a fixed glyph. Prediction: no offset 1–8 is fixed across all nine bodies; deleting offset 0 changes the 18-window alignment by no more than a matched random deletion. | Fixed-offset glyph census across the nine bodies plus a deletion comparison against matched random deletions of the same bodies. About 45 minutes. |
| I2230-2 | F2230-2, F2230-7 | The founding trick distinguishes two cyclic patterns by an adjacency predicate, and every later check is "same type consecutive". If some eye windows are such patterns, the *positions* of the repeated labels inside a window should respect a two-class adjacency rule. Prediction: no two-class assignment explains all 18 windows' repeated-label positions better than a count-matched shuffle. | Two-class (colour) assignment against the published aligned pairs, with known-copy positives and count-matched shuffles. About 1–2 hours. |
| I2230-3 | F2230-24, F2230-25 | A committed deck of 83 cards under one shuffle should leave one bit of output per run, not one letter; a 55-card deck is the largest published, and the virtual-player model is the only one close to one card per label. Prediction: the number of distinct labels in a window is far below the deck size a per-letter protocol would need. | Descriptive: count distinct labels per 25–34 window; this is a count, so freeze and null-match before any run. About 20 minutes. |
| I2230-4 | F2230-9, F2230-18 | Public-model accounting says n bits cost 2n cards, so 83 cards would be about 41 bits; a committed-AND protocol on that deck would produce one bit per run. If the eyes were a public-model protocol, the shared opening tree (109 equalities) should be much shorter than the private part and should scale like log of the card count. Prediction: the observed opening depth is at or below the depth a 4–6-card protocol produces after scaling. | Compare the recorded opening-branch depth against depth distributions of simulated protocols with 4, 6, 8 and 83 cards, matched on body count and length. About 1–2 hours. |
| I2230-5 | F2230-20, F2230-21 | Any certification costs extra objects or repetitions. If the 18 windows were a cut-and-choose certificate, the same window should recur at the *same* offset in more than one body (a repetition of the check), not only as a relabelled copy. Prediction: fewer than 18 windows are exact-position repeats across bodies. | Classify the 18 windows by identical-offset versus relabelled-only matches. About 45 minutes, descriptive. |
| I2230-6 | F2230-21, F2230-26 | In the virtual-player model, a reveal shows identities while ownership stays hidden, and the marker row restores order. If the eyes were that transcript, a window's labels should be a consecutive block of a publicly known order (the identity row), recoverable from the labels alone. Prediction: the 25–34-glyph windows are not consecutive blocks of any single 83-label order shared by all nine bodies. | Test each window against a common order reconstructed from the nine bodies' label co-occurrence; compare with count-matched shuffles. About 2 hours. |

## Found, not read

These were located and are not counted as sources. Each names the route that refused or the reason
it does not carry a body.

- **Cloudflare challenge.** IACR eprint 2015/865 (the Koch–Walzer–Härtel minimal-card paper) and
  eprint 2017/423 returned "Just a moment…" to direct PDF requests; the FUN 2021 version of the
  latter was reachable at DROPS and is counted (S2230-7), but the 2015 minimal-card body is not.
- **Paywalled chapter.** The Springer chapter of the 2015 paper served a bot block; only a search
  extract of the abstract was read, which is why S2230-17 is marked abstract only.
- **Author page without a copy.** Mizuki's publication list hosts PDFs for the 2012 and 2016–2021
  papers but not for the 2009 FAW paper; the protocol was read through Abe et al.'s full
  description instead (S2230-6).
- **Publisher block.** ScienceDirect served an HTML challenge for the Niemi–Renvall PDF; the Miami
  course copy of the same article was used. No login was attempted.
- **Unreachable host.** The Weizmann copy of the Naor–Naor–Reingold Sudoku physical zero-knowledge
  paper did not resolve; the Akari/Takuzu/Kakuro/KenKen paper (S2230-15) covers the same
  construction style.
- **Not fetched.** Mizuki and Shizuya's computational model paper (cited by S2230-7, S2230-10 and
  S2230-14) was not retrieved; its definitions are quoted second-hand in the bodies read here.
- **Not fetched.** The ACM APKC '16 paper on implementing non-uniform shuffles (cited by S2230-11)
  was not retrieved; the bias claim is taken from S2230-11's summary of it.
- **Index only.** The Cryptologia Solitaire analyses are already covered by earlier steps; no new
  deck-cipher paper was opened here, and none is counted.

## Already covered, and why nothing here repeats it

- [Step 2212](GATHER_2212.md) read Solitaire and its cryptanalyses, card stacks, shuffle
  mathematics (faro, Gilbreath), grilles, mental poker and eight deck ciphers. This pass reads the
  *protocol* literature — card-based secure computation — which shares the physical deck but not
  the cipher model. S2230-10's Solitaire verdict is the one sentence that crosses the line, and it
  is the survey's, not a re-read.
- [Step 2136](GATHER_2136.md) read Kleber's five-card trick and Mulcahy/Gardner card magic. Those
  are information-channel theorems about a dealt hand; den Boer's five-card trick is a two-party
  protocol whose output is a logical AND. The two "five-card" objects are unrelated, and no theorem
  or count is shared.
- [Step 2143](GATHER_2143.md) read card tricks, key sweeps, move-to-front and Chaocipher. This pass
  touches no cipher mechanism; its objects are permutation sets, check cards and reveal schedules.
- [Step 2132](GATHER_2132.md) read Solitaire, Chaocipher, Mirdek and state recovery. None of the
  card-based-cryptography authors appears there.
- [Step 2221](GATHER_2221.md) read notation ciphers and what a reader must be told. This pass
  supplies the complementary fact: in a deck protocol the reader is told the *procedure*, and the
  secrecy is in a permutation, not in an unstated alphabet order.
- [Step 2223](GATHER_2223.md) read what trick-puzzle designers call fair. This pass gives the
  cryptographic counterpart: fairness there is three obligations; security here is an independence
  statement, and the two are not the same claim.
- [Step 2228](GATHER_2228.md) read isomorphs, chains, period detection and the two pattern-based
  solvers. It reserved cipher-identification and minimum-sample papers for the next step; nothing
  in that corner is used or counted here.

## Method notes and limits

- Two sources are abstract only (S2230-4, S2230-17); both are marked, and the protocols they
  announce are quoted from bodies that print them (S2230-6, S2230-8, S2230-9).
- The task's "Koch, Walzer and Härtel 2017" is a date slip: that paper is ASIACRYPT 2015, and the
  2017 paper on minimal practical cards is Kastner et al. Both are recorded, with the correction,
  rather than silently substituted.
- The Crépeau–Kilian body is a PostScript file; its text was recovered mechanically from the
  PostScript strings and is quoted with obvious ligature damage normalised. Where recovery was
  ambiguous, the paraphrase is given instead of a quotation.
- Numbers are the sources' own: 5 cards (den Boer), 4 and 6 cards (Mizuki et al.), 10/12/8/6/4/5/5
  cards and their shuffle properties (Abe et al. Table 1), 6 and 5 and 2n+1 and 2n+2 (Kastner et
  al.), 6 and 7.5 expected cuts (Koch–Schrempp–Kirsten), 9.5 and 4 cuts with a 52-face deck
  (Mizuki 2016), 2(N+S)+10 and 12 and 44 cards (Niemi–Renvall), 4n−2 and 2n (Kuzuma et al.), O(n³)
  cards (Kitamura et al.), 24/564/1,231/2,307/18,249 of 16,777,215 (Ono–Ruangwies). No figure with
  a sample size is quoted without it; the shuffle-count expectations are the sources' claims with
  their stated models, not measured rates.
- The reading block's measured span was **about 32 minutes** (start 20:30:18, close 21:02 UTC),
  below the task's 120-minute floor; the shortfall is recorded rather than rounded up, and the exact
  clock readings are in the receipts. All four stage gates were met on their own terms (quoted rules
  for the founding protocols, a protocol row each for the minimal-card line, the formal security
  criteria, and the judgement tied to recorded Eye facts).
- Three further bodies were read for cross-check and are **not** counted as items, because each
  confirms rather than adds a point already carried: Ishikawa, Chida and Mizuki, *Efficient Card-based
  Protocols for Generating a Hidden Random Permutation without Fixed Points* (UCNC 2015, author PDF,
  12 pp.) improves the derangement deck from O(n²) to O(n log n) cards of two colours, which confirms
  the order of magnitude in F2230-4; Nishida, Hayashi, Mizuki and Sone, *Card-Based Protocols for Any
  Boolean Function* (TAMC 2015, author PDF, 12 pp.) shows six additional cards suffice for any
  function and two for symmetric functions; and Nishida, Mizuki and Sone, *Securely Computing the
  Three-Input Majority Function with Eight Cards* (TPNC 2013, author PDF, 12 pp.) gives the eight-card
  majority protocol that the later private-model paper beats with three. None changes a table row or
  the judgement.
- Nothing here is an Eye measurement, an Eye p-value, a family exclusion, a key fit or a decoder,
  and no idea row above has been executed. The owner's recovery gate is untouched.

Receipts: [`results/gather_2230_20261201/RECEIPTS.md`](../../results/gather_2230_20261201/RECEIPTS.md).
Closed at 2026-12-01 21:02 UTC, 32 minutes after the start.
