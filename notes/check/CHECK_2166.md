# Check of GATHER_2166 (Codex checker, GPT-6, 2026-12-02 15:00:01–15:13:49 UTC)

## Summary

The note is a reliable survey of code framing. Of 52 information items, 49 are accurate and three need qualifications.

The one Eye idea is contradicted. The recorded parity and frequency totals leave too few glyph occurrences to support a shared comma-free pair dictionary at the proposed body cut.

The clean-stream result does hold for a known comma-free dictionary. A fragment of length 2k−2 locates the phase, and 2k−1 guarantees a full aligned word.

Chee proves eventual optimality for partition codes. Equality with Levenshtein's numerical bound additionally requires a divisible alphabet size.

The two-sided reset bound uses both auxiliary constructions. A globally forbidden fragment excludes every phase.

All 48 source rows were checked. The Oviedo thesis body was the one source I could not independently open. No numbered information item depends on it.

## Counts

| | in note | checked | CONFIRMED | PARTLY | WRONG | UNREACHABLE | NOT A FACT | ALREADY KNOWN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Information | 52 | 52 | 49 | 3 | 0 | 0 | 0 | 1 |

| | in note | checked | NEW AND SOUND | DUPLICATE | ALREADY TESTED | CONTRADICTED | VAGUE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ideas | 1 | 1 | 0 | 0 | 0 | 1 | 0 |

| | listed | checked | problems |
| --- | ---: | ---: | ---: |
| Sources | 48 | 48 | 4 limited listed routes, of which 3 resolved via mirrors and 1 body remained inaccessible |

## Information items

Source IDs refer to the public links in [GATHER_2166](../gather/GATHER_2166.md#sources). I searched the earlier gathering notes, Eye fact and developer registers, idea ledger, research map and README for the individual claims and related puzzle proposals. The known count marks the substantive overlap indicated on F2166-8.

| # | item (short) | verdict | evidence |
| --- | --- | --- | --- |
| F2166-1 | Comma-free phase and complete word | CONFIRMED | S2166-1 §1 excludes every nonzero splice of an ordered pair, including a self-join. Self-joins exclude periodic words and pairs of distinct rotations. S2166-22 §I gives 2k−2 clean symbols. There are k−1 full windows at distinct phases. Membership selects one or, by exclusion, the unexamined phase. A length of 2k−1 covers every phase. |
| F2166-2 | Pair roles and capacity | CONFIRMED | S2166-1 Thm. 3, p. 205, gives ⌊q²/3⌋. The admissible directions are head-only to shared or tail-only, and shared to tail-only. The given joins expose 22 and 21 respectively. Balanced role classes maximize the cross-products and give three words at q=3. |
| F2166-3 | Crick's triplet cuts and capacity | CONFIRMED | S2166-2 Figs. 2–3 contrast ambiguous cuts with dictionary-restricted cuts. At p. 418 the self-join BCABCA excludes CAB and ABC. Four constant triplets are excluded and the remaining rotation classes number (64−4)/3=20. The example dictionary attains 20. |
| F2166-4 | Binary single-indel residues | CONFIRMED | S2166-3 §1 uses pure insertion/deletion distance >2s. Theorem 1 proof, p. 847, partitions by the weighted count modulo n+1. The largest of n+1 classes has at least 2ⁿ/(n+1) words, so the sizing cost is at most log₂(n+1) bits. |
| F2166-5 | Continuous deletion framing | CONFIRMED | S2166-3 p. 848 defines the deletion cap per length-n segment and gives construction 1 from an s-deletion-correcting code of length n−2s−1. Padding by 1ˢ and 0ˢ adds 2s and yields width n−1. |
| F2166-6 | PPP flags, stuffing and FCS | CONFIRMED | S2166-4 §3.1 defaults to 16-bit FCS. §§4.1–4.2 specify flag 0x7e and its 0x7d 0x5e escape. §§5.1–5.2 scan for the bit flag and stuff zero after five ones. |
| F2166-7 | Edit-indexed tags and rate | CONFIRMED | S2166-5 Thm. 4.1 charges at most nδ+2k half-errors for k missed genuine indices, including unassigned ones. Empty or multiply assigned positions become erasures. Thm. 1.1 uses an outer code and gives rate >1−δ−ε. |
| F2166-8 | Rooted include/exclude refiners | CONFIRMED · ALREADY KNOWN | S2166-6 §§5.3 and 5.5 define the rooted path comparisons and injectivity check. Prop. 4.2 permits composition. Using the empty word compares an endpoint with the root. The earlier finite-size compatibility argument already combined rooted positive and negative paths, a cap and partial injections. This paper supplies the specific edge-addition refiners. [Step 2163, I2163-1 receipt](../../results/gather_2163_20261130/LOCATORS.md#transfer-details-for-the-two-ideas) |
| F2166-9 | Permutation automata consistency | CONFIRMED | S2166-7 §4, pp. 407–409, defines letter actions as bijections. Thm. 4 uses mod-two equations for two states and proves hardness with max sample length two and an unrestricted alphabet. Thm. 5 fixes a binary alphabet under its separate parameters. The accepting set is part of the unknown automaton. |
| F2166-10 | Forbidden prefix merge | CONFIRMED | S2166-8 Fig. 1 labels abb negative and bb positive. The shared b transition would carry merged prefixes ab and b to one state for both outcomes. §4.2 encodes such deterministic transitions with parent relation variables. |
| F2166-11 | Mixed moments of returns | CONFIRMED | S2166-9 Remark 7.3 gives the common-cycle divisor rule. Write Fix(g²)=C₁+2C₂ for the 1- and 2-cycle counts. For uniform g and N≥3, E[C₁²]=2 and E[C₁C₂]=1/2, so the mixed moment is 3 and the product of means is 1×2=2. Step 2163 had the paper and the mixed-power topic, while the divisor and numerical example are additional. [Earlier reading pointer](../../results/gather_2163_20261130/LOCATORS.md#access-notes) |
| F2166-12 | Chosen validity feedback | CONFIRMED | S2166-11 §3, pp. 4–5, grants a validity bit for chosen words and requires that the products of the two public representatives differ by order in the secret quotient. Key recovery also assumes a feasibly enumerable set sufficient to recover a presentation or valid private key. The earlier chosen-response example uses a stronger output label. [Earlier example](../gather/GATHER_2163.md#information) |
| F2166-13 | Local synchronization-tag decoding | CONFIRMED | S2166-12 Thm. 5.2 locates the index from the last O(log n) received tags when relative suffix error density is below the stipulated threshold. The moved-block construction moves payload with its tags. Handling arbitrary duplicates would need additional decoding rules. |
| F2166-14 | Strict non-overlap and pair capacity | CONFIRMED | S2166-13 §1 forbids every nonempty proper prefix–suffix match, including between copies of one word. Thm. 6 gives ⌊q/2⌋⌈q/2⌉, attained by disjoint head and tail sets split as evenly as possible. |
| F2166-15 | Eventual optimum for partition codes | PARTLY | S2166-14 Thm. I.1 proves eventual equality with the best partition code at fixed width, with no explicit threshold. The real-valued Levenshtein bound cₙqⁿ is attained only if n divides q. For other sufficiently large q the partition construction can be optimal while falling strictly below that bound. [Chee v2](https://arxiv.org/pdf/2611.28776v2) |
| F2166-16 | Barker likelihood vs correlation | CONFIRMED | S2166-15 §§I–II model the surrounding data. Table I, p. 118, gives probabilities of a wrong location of .09 for OPT and .19 for COR at E/N₀=1 for the length-13 Barker word in a 91-symbol frame. |
| F2166-17 | CFB recovery after a bit edit | CONFIRMED | S2166-16 Appendix D says CFB1 resynchronizes b+1 positions after the insertion or deletion. Other segment sizes require external restoration of synchronization after a bit slip. §6.3 gives the ciphertext feedback update once boundaries agree. |
| F2166-18 | Seven data bits, eight feedback bits | CONFIRMED | S2166-17 Appendix D p. 16 and the appended change notice describe 7-bit CFB(a). The 8-bit feedback unit consists of a prescribed leading 1 and seven cipher bits. |
| F2166-19 | Pair graph and sharp phase length | CONFIRMED | S2166-18 Ex. 2.2 gives two circular cuts for 012012. §4.1 gives acyclicity and the longest-path parameter. For a clean linear fragment of m glyphs to admit both phases, its m−1 internal edges plus one predecessor and one successor must be legal, forming a path of m+1 edges. A longest p-edge path supplies p−1 internal glyphs that admit both phases, so p suffices sharply. |
| F2166-20 | Minimum parser rank and unary lengths | CONFIRMED | S2166-19 §1.2 defines d(X) as the minimum image rank and Cor. 3.6 at p. 398 gives divisibility of each unary codeword length by d(X). Coprime lengths force rank one. |
| F2166-21 | Substitution-tolerant phase | CONFIRMED | S2166-20 Remarks 1–2 and the definition of code separation distinguish the aligned Hamming distance from distance to shifted joins. At separation 2s+1 the radius-s balls are disjoint. The aligned distance separately establishes unique correction at a genuine cut. |
| F2166-22 | Eight bits for a six-bit maximum | CONFIRMED | S2166-21 p. 956 states that the fifth encoding “has delay 8.” Its two candidate continuations start with 00 and 001 and can agree for seven bits, as in 00110101 and 00110100. Table VII, p. 957, illustrates the distinct unknown-phase problem. |
| F2166-23 | Borderless marker and payload capacity | CONFIRMED | S2166-22 §II proves the marker rule and Table I gives the two counts. I recomputed length-ten avoiders by the unbordered-marker recurrence a(m)=2a(m−1)−a(m−4) for 1110, yielding 600, and the three-term recurrence for avoiding 111, yielding 504. |
| F2166-24 | Shortened Golay slip direction | CONFIRMED | S2166-23 §2.1, pp. 570–572, adds the syndrome of the shortened-away bit and gives separate gain and loss decision rules. The example shortens (23,12) to (20,9) and recovers a one-bit framing slip in either direction. |
| F2166-25 | Distributed 25-bit marker | CONFIRMED | S2166-24 §I lists two sets of six reserved positions, with at least three discrepancies for every nonzero shift. There are 25−12=13 payload positions and ⌊(3−1)/2⌋=1 guaranteed tolerable substitution for phase recognition. |
| F2166-26 | COBS delimiter ambiguity | CONFIRMED | S2166-25 §III.E, PDF p. 7, says an encoded tail can have seven zero bits. A run of zeros alone has an ambiguous start there. The proposed one followed by 15 zeros prevents a false match across the join. |
| F2166-27 | Periods 11 and 15 | CONFIRMED | S2166-26 §5 Lemma 1 gives 11+15−gcd(11,15)=25. Fig. 2 shows two independent glyph classes at 24 and just one at 25. |
| F2166-28 | Ambiguous fragment ending | CONFIRMED | S2166-27 Ex. 2.11, p. 54, uses {ba,bad,db}. After any common legal prefix, bad is either a whole word or ba followed by the initial d of db. |
| F2166-29 | Strong periods with one known hole | CONFIRMED | S2166-28 Thm. 5.1 gives L(h,2,q)=(2n+1)q+m+1, h=nq+m and q odd with q>2. Substituting h=0 and h=1 gives q+1 and q+2. §4 explains the vertex deletion. |
| F2166-30 | Synchronizing length distributions | CONFIRMED | S2166-29 Property, pp. 396–397, gives existence of a synchronizing prefix code under conditions (1)–(3). For finite complete length distributions, Kraft equality gives the required zero residual and condition (3) is gcd one. |
| F2166-31 | Short reset approximation | CONFIRMED | S2166-30 §7 Lemma 13 and Thm. 14 use a known literal Huffman decoder. The initial word reaches at most ⌈logₖ n⌉ states or synchronizes. Merging pairs gives the stated approximation. Thm. 15 strengthens the approximation guarantee. |
| F2166-32 | Fair-coin first hits | CONFIRMED | S2166-31 Ex. 2.10. Substituting p=q=1/2 into the three printed ratios gives 5/12, 1/3 and 1/4 for THH, HTH and HHT. |
| F2166-33 | Markov-weighted overlap | CONFIRMED | S2166-32 p. 635, Def. 2, weights the remaining symbols after a suffix–prefix match conditional on the marker. For 101 the advance is two and the shared overlap has length one. Appending 01 from final state 1 costs p₁₀p₀₁, or (1/2)²=1/4 for fair independent bits. Thms. 2.1–2.2 use the autocorrelation in the count law. [Journal text](https://www.academia.edu/15359662/On_Pattern_Frequency_Occurrences_in_a_Markovian_Sequence) |
| F2166-34 | BCH slip plus two flips | CONFIRMED | S2166-33 pp. 623–629 and Table 2 give a (15,7) starting code, a degree-two subcode constraint and two guard bits, yielding (17,5). The example corrects two complements and derives a left slip of 3−2=1. The warning on p. 629 concerns false syndromes in the word containing an actual gain or loss. [Indexed journal scan](https://citeseerx.ist.psu.edu/document?doi=0969a0833e80f309cb05570677736897d6fa4df2&repid=rep1&type=pdf#page=8) |
| F2166-35 | Parasite parse length | CONFIRMED | S2166-34 Prop. 1, p. 17-02, gives q≤d≤2q, with d the degree defined by the largest number of whole rival codewords and the original cuts excluded internally. |
| F2166-36 | Unlimited clean waits | CONFIRMED | S2166-35 Ex. 1 puts xᵠxᵠ inside yx²ᵠz for every positive q, where the proposed midpoint fails as a code boundary. In this example z marks a word end whenever present. [Journal text](https://www.academia.edu/126152995/A_combinatorial_property_of_codes_having_finite_synchronization_delay) |
| F2166-37 | Conditioning endpoint | CONFIRMED | S2166-36 §1, pp. 306–307, distinguishes conditioning on a lawful run through fixed n from conditioning through the r-th occurrence. Table 1 gives examples for the stopping-point law. |
| F2166-38 | Effect of a known opening | CONFIRMED | S2166-37 §5 gives HHT probability 1/2 after H and 1/4 from empty. After initial T, HHT cannot be first, as the first HH run would already complete THH or follow a prior winner. Thus the empty-start probability averages 1/2 and 0 with equal weight. |
| F2166-39 | Three periods force two classes | CONFIRMED | S2166-38 Prop. 24 and Cor. 25 give the gcd-residue classes at the graph threshold. At 12 positions the odd and even groups each reduce to six sites with steps 3 and 4, which already connect each group. Step 5 preserves the same classes. |
| F2166-40 | Fixed-end conditioning in Nuel | CONFIRMED | S2166-39 §2.4 Table 1, p. 156, gives .9748567886 and .4578925276 in the r=5 row at n=500, rounding to .97486 and .45789. The second column of probabilities imposes the run rule through the entire packet. |
| F2166-41 | Relabeling a prefix tree | CONFIRMED | S2166-40 pp. 310–311 define the elementary sibling-subtree exchange and give Thm. 4.1 for finite maximal period-one codes. Thm. 6.1, pp. 316–317, gives the corresponding road-coloring statement and explains why flips preserve the underlying renewal graph. |
| F2166-42 | Weighted width five | CONFIRMED | S2166-41 p. 17 explicitly gives a³b and ab² under weights 1 and 2. Their degrees are 3+2=5 and 1+2·2=5. Ex. 7.1 supplies the off-cut degree-seven match that breaks a direct weighted extension of Eastman's dip rule. |
| F2166-43 | Bounded canonical extension | CONFIRMED | S2166-42 Ex. 5.1.3 adds baa to {bab}. Thm. 5.2.1 retains a given finite comma-free code in a finite N-canonical extension and gives explicit upper bounds on maximum word length and the canonical parameter. |
| F2166-44 | Finite maximal completion | CONFIRMED | S2166-43 pp. 127–128 distinguish the bounded primitive i-word case, with at most one addition, from the infinite case. Thms. 5.12–5.13 prove that the constructed augmented set is comma-free and maximal. |
| F2166-45 | Reset length from prefix-tree height | CONFIRMED | S2166-44 Thms. 1.1–1.3 give (k−1)(4k−5) for synchronizing literal decoders and the sharp 2(k−1)²−1 bound for consecutive lengths. At k=3 the latter is seven, the length of the shortest reset aabbbaa in Ex. 8.1. |
| F2166-46 | Closure under a shifted join | CONFIRMED | S2166-44 Lemma 5.1 assumes closure of the entire short-word set A at offset x and concludes A=D^(r/g), where g=gcd(x,r) and D consists of g-symbol blocks. |
| F2166-47 | Forbidden fragments and synchronizing pairs | PARTLY | S2166-45 Prop. 3 and Lemmas 3–5 use two auxiliary constructions, one forward and one reverse. R must bound the shortest uncompletable fragments for both, as the general R_F(n,d+1) does. With that premise and a complete synchronizing original code, the two padding pieces add at most 2n−2. [Carpi and D'Alessandro](https://arxiv.org/pdf/1612.07881v1) |
| F2166-48 | Quadratic forbidden-fragment bound | CONFIRMED | S2166-46 Thm. 1.1 gives 4k²−3k for a finite nonempty incomplete uniquely decipherable code. The §3 example proves length five by exhibiting 10110 and a legal concatenation containing all shorter words. |
| F2166-49 | Omitted codeword and all residues | PARTLY | S2166-46 Prop. 5.1 gives k²+k−1 for the first uncompletable fragment when k≥2. The implication in the last column confuses the missing codeword with an uncompletable fragment. An occurrence of the missing codeword rules out its aligned phase. An uncompletable fragment has such an occurrence in every phase. [Chandelkar and Chadha](https://arxiv.org/pdf/2609.30817v2) |
| F2166-50 | Detection delay for restricted overlaps | CONFIRMED | S2166-47 §I and Fig. 1 give delays of n for deletion and 3n for insertion when lengths 1 through k are forbidden, and 2n for either when lengths n−k through n−1 are forbidden, under the illustrated one-corrupted-block assumptions. |
| F2166-51 | Capacity with short overlaps forbidden | CONFIRMED | S2166-47 Thm. 2 gives qⁿ/(2k) for 2k≤n. Example 9 has two compatible head choices, one tail choice and n−4 unrestricted middle bits, giving the exact binary maximum 2×2ⁿ⁻⁴=2ⁿ⁻³. |
| F2166-52 | Waiting times for 131 | CONFIRMED | S2166-48 Cor. 3 uses O(m+q) time for mean and variance with independent draws. Ex. 8 and Lemma 9 give 2×6×2+2=26 from the empty start, and 26−2×6=14 after 2113. |

## Ideas

| # | idea (short) | verdict | pointer or reason | promise 1-5 | sharpest prediction | cheapest test, cost |
| --- | --- | --- | --- | --- | --- | --- |
| I2166-1 | One comma-free pair dictionary from the second glyph of every message | CONTRADICTED | At least 77 glyph labels retain both aligned roles after omitting terminal partials. The other six labels together can cover fewer than 300 of the 511 complete pairs under the recorded frequency bound. [Step 662 parity inventory](../DICE_PARITY_LOCK_20261030.md#single-eye-graph-reading) · [82 at both parities](../DIGIT_STABILIZER_REDTEAM_20261030.md) · [Eye facts 1 and 66](../EYE_FACTS.md) | — | — | — |

The check uses only published aggregates. The nine printed body lengths sum to 1,027, and five are odd, leaving (1,027−5)/2=511 disjoint complete pairs. These bodies use the same post-first c1 framing as step 662. Dropping the five unmatched final glyphs can remove at most five labels from the intersection of the head and tail sets, leaving at least 82−5=77 labels in both roles. Any legal pair with two such labels would be the off-cut join of an observed word ending in its first label and another beginning with its second label. Each of the 511 pairs therefore needs at least one of the at most six remaining labels.

For recorded body counts fᵢ, the published normalized Simpson value .99815414 over 83 glyphs gives Σfᵢ² ≈ 1027²[1−.99815414(1−1/83)] ≈ 14,631. Even rounding this upper bound up to 15,000, Cauchy–Schwarz bounds the sum of any six counts by √(6×15,000)=300. Those occurrences cannot cover 511 disjoint pairs. The earlier bipartition and shuffled-pool proposals use different constraints. [Step 2136, I2136-3](../gather/GATHER_2136.md#ideas) · [Shuffled-pool controls](../../data/research-map.json)

## Sources spot-check

I checked S2166-1 through S2166-48, including both endpoints of the list. The correct primary text or scan was available for 47 rows at the cited route or an alternate public route. The body receipts are consistent with the relevant passages. The checks establish plausible access and reading scope.

- S2166-3 and S2166-20 are Math-Net landing pages with full-text links. Both Russian bodies opened via those links. S2166-7 opens a whole proceedings volume, and PDF pp. 412–425 contain the cited chapter. S2166-29, S2166-40 and S2166-41 had university hostname certificate mismatches. I inspected the recovered PDFs at the cited paths and cross-checked S2166-41 with the published author-hosted version. [Published S2166-41](https://reutenauer.math.uqam.ca/wp-content/uploads/2024/05/graded-alphabets-1.pdf)
- S2166-32, S2166-33 and S2166-35 identify the correct journal publications. Their listed DOI routes gave publisher records or a redirect without the needed passages. The journal texts at the public alternate routes supplied the passages. [S2166-32](https://www.academia.edu/15359662/On_Pattern_Frequency_Occurrences_in_a_Markovian_Sequence) · [S2166-33](https://citeseerx.ist.psu.edu/document?doi=0969a0833e80f309cb05570677736897d6fa4df2&repid=rep1&type=pdf#page=8) · [S2166-35](https://www.academia.edu/126152995/A_combinatorial_property_of_codes_having_finite_synchronization_delay)
- S2166-10 is a registered Oviedo handle, but the repository PDF, landing page, and OAI route returned an anti-bot interstitial. The Wayback CDX request returned HTTP 503. Exact URL and title searches did not surface a usable indexed body in this check. Earlier indexed access remains plausible but unverified. [Handle API](https://hdl.handle.net/api/handles/10651/16318) · [Cited PDF](https://digibuo.uniovi.es/dspace/bitstream/handle/10651/16318/TD_MariaIsabel.pdf?sequence=1)
- The 48 listed rows refer to distinct bodies within this note. None points only to a search results page. S2166-9 revisits a body already seen in step 2163, with additional proof and example sections identified by the note. S2166-42 and S2166-43 are separate articles.

## Padding and counting

The declared counts match the numbered rows exactly, with 48 sources, 52 information items and one idea. I found zero padded information rows. F2166-37 establishes the distinction between conditioning endpoints and F2166-40 adds the fixed-packet numerical comparison. F2166-38 reuses the empty-start baseline and adds the effect of a known opening. The access-only negative results are outside the numbered information table.

The opening paragraph's glyph inventory, shared openings and no-double premise were already in the Eye facts register. Its qualification about proposed copies and its statement about the scope of recorded developer remarks fit the cited local record. None of those recap statements is counted among the 52 numbered rows. [Eye facts](../EYE_FACTS.md#existing-record-collected-before-the-new-eye-measurements) · [Developer record](../DEV_STATEMENTS.md#verified-recorded-statements)

CHECK_SUMMARY step=2166 info=52 confirmed=49 partly=3 wrong=0 unreachable=0 notfact=0 known=1 ideas=1 new_sound=0 duplicate=0 tested=0 contradicted=1 vague=0 best_promise=0 padded=0
