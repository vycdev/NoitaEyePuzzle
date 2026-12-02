# Step 2244 · What rotor, wheel and cylinder cryptanalysis establishes about repeated passages

Gathering only. Lane 1, step 2244. Start recorded with `date -u` at **2026-12-02 05:05:21 UTC**;
reading stopped 05:28 UTC and the note was written after that (see the clock section at the end).
Nothing here is a test: no statistic, solver, simulation or fit was run on the Eyes, and no
encoder was built. Every claim below is what a published source says, quoted or paraphrased, with
the scope the source itself states.

The question this step answers: what do published attacks on rotor, wheel and cylinder machines
establish about (a) detecting a period or key progression from repeated passages, (b) recovering
state or wiring with a crib or from ciphertext alone, (c) the invariants repeated passages force
when the per-letter maps do not commute, and (d) the data, length and assumptions each attack
needs — and which of those results survive the Eyes' 83 labels, noncommuting relabellings and
eighteen relabelled windows.

Five-line summary. I read seventeen documents on rotor, wheel, cylinder and deck-state machines:
a first-hand account of the Turing–Welchman Bombe's menu logic, an Enigma technical description,
the 2017 modern ciphertext-only Enigma attack, Rejewski's own permutation paper and the thesis
chapter that restates it, an NSA Bombe history appendix, Friedman's 1924 Hebern memorandum,
Kasiski's translated period chapter, the M-94 disk table, and five Chaocipher/Solitaire documents
including the proof that Chaocipher never repeats a plaintext/ciphertext pair inside seven steps.
The short answer to (a) is that every published period method needs a key schedule whose period is
far shorter than the text, and rotor designers deliberately made that period 17,000 to 100 million
steps so that no such method applies. The short answer to (b) is that state recovery is routine
once the per-letter maps are known up to one constant conjugation, and wiring recovery from
ciphertext alone needed either an extra guess plus captured keys (Enigma) or hundreds of messages
(Hebern). The short answer to (c) is that when the moves do not commute the algebra stops
telescoping: what remains usable is a return-distance invariant (a "hit" profile) and the
observation that the read side is only a gauge, which is why the literature's successful attacks on
such machines are all in-depth attacks scored on the first eight to twelve characters. For the Eyes
that means the eighteen windows are the right object and the 1,027 total characters are far below
every published length threshold; the concrete next test is an in-depth, first-n-characters
divide-and-conquer score with the deck side held fixed and the naming treated as gauge.

## Stage 0 — record check

Terms were grepped in `notes/IDEAS.md` (43,914 lines), `notes/EYE_FACTS.md`, `notes/GATHER_SHORTLIST.md`
and all 113 `notes/gather/*.md`. Counts are occurrences, not rows.

| Term | Where | What the hits actually are |
| --- | --- | --- |
| rotor | IDEAS 55; gather 41 | Only *invented designs*: 958-HE/EN/JE/BR/REG (34396–34403), 1098/1100-ROTOR4 (11302–11339), 1131-EDGE_ROTORS, 1153-ROTOR-SCREEN/DRAFT (37090–37091), 1155/1156 solver ladder (37103–37144), IM7-R01 three-wheel plaintext-stepped rotor (20488), M64 regular-step rotor, M73, 769-OCCURRENCE_ROTOR2. No rotor *cryptanalysis* literature. |
| Enigma | IDEAS 4; gather 43 | 1145-ENIGMA26/ENIGMA83 refutations (36738–36739: ≤26 output labels; odd 83 admits no fixed-point-free involution), 958-EN design, AB-benchmark synthetic bombe (20821), IM6-S06 "repeated-letter bombe menus" (20633), Rejewski-style fingerprint catalogue (20799). |
| Hagelin | IDEAS 0; gather 15 | S2134-26..29 (manual, ciphertext-only pins/lugs, short-ciphertext, known-plaintext abstract) with F2134-17/18. |
| Jefferson | IDEAS 2; gather 10 | 958-JE design, 1145-CYLINDER26; S2134-22 Monticello and F2134-14 (36/20/25 disks, one displacement per block). |
| Bazeries | IDEAS 1; gather 57 | Mostly S2134-4 (ACA "Bazeries" *square* cipher, a different system) and S2134-34/40; the cylinder itself is F2134-14. |
| cylinder | IDEAS 10; gather 20 | 818/769 "half-open shortest-leftmost cylinder" is interval-arithmetic vocabulary, not a device; 1145-CYLINDER26 is the device row. |
| wheel | IDEAS 111 | Almost all *numeric* wheels: affine/coordinate/cubic/escape wheels, periodic small wheel, hidden additive wheel. Not physical wheel machines. |
| period | IDEAS 384 | Periodic-mask and periodic-crib screens (K=1..10 masks, periodic gap cribs). None is period *detection* on a machine. |
| Kasiski | IDEAS 0; gather 20 | S2139-13 with F2139-14 ("at least four to six rows"). |
| index of coincidence | IDEAS 0; gather many | S2132-30 Kullback coincidence baseline, S2141-2/3 Turing rates and repeats, S2132-31 Friedman §64 phase method. |
| Bombe | IDEAS 6 | Synthetic benchmark AB (20821), IM6-S06 menus, the 20799 catalogue heading. |
| Rejewski | IDEAS 1; gather 17 | S2132-34 (1980 permutation paper), S2151-16 (1981 account) with F2132-13, F2151-20/21/22. |
| state recovery | IDEAS 1 | I2228-5 "loop counting is the cheapest relabelling-invariant descriptor" — a proposal, unrun. |
| key progression | IDEAS 0; gather 0 | — |

Consequence: the literature in this step is **not previously read anywhere in the record**, and the
"rotor" rows in IDEAS are designs, not this literature. The four named negatives to carry forward
are: no published rotor cryptanalysis in the record before this step; no Kasiski/IC application to
the Eyes; no Chaocipher/Solitaire reading except S2132-2 (Crowley statistics) and S2132-9 §8.4.2;
no Bombe mechanics beyond the Polish/British outline in S2132-34.

## Sources

Bodies were read 05:05–05:28 UTC on 2026-12-02. A body already credited by an earlier step is not
re-counted as a new source; its genuinely new pages are marked "new pages". Thirteen bodies are new
and four further credited bodies contributed new pages; S2244-5 is listed but not counted because
it could not be read.

| ID | Source | What the reading gave |
| --- | --- | --- |
| S2244-1 | [Tony Sale, *Alan Turing, the Enigma and the Bombe*, Virtual Bletchley Park](http://www.codesandciphers.org.uk/virtualbp/tbombe/tbombe.htm) | First-hand account of the opened-out Enigma, "clicks" (self-steckered pairs), letter loops, menus, the one-or-25-lamps stop test, and the diagonal board as an involution. |
| S2244-2 | [D. Rijmenants, *Enigma Cipher Machine — Technical Details*](https://www.ciphermachinesandcryptology.com/en/enigmatech.htm) | Rotor period ("slightly less than 17,576"), key-space arithmetic, ring/notch effects. |
| S2244-3 | [O. Ostwald and F. Weierud, *Modern Breaking of Enigma Ciphertexts* (Cryptologia 2017 postprint)](https://cryptocellar.org/pubs/enigma-modern-breaking.pdf) | Gillogly's three-phase ciphertext-only method, IC vs trigram vs Sinkov scoring, 647/450-letter thresholds, unicity distance, 60×26⁴ locations, three-pass hillclimbing. |
| S2244-4 | [D. Shiu, *Analysis of Solitaire* (2019)](https://arxiv.org/pdf/1909.06300) | Deck-state formalism, non-injective update, adjacent-keystream bias 0.0444, repetition model, 10,000-character distinguisher. |
| S2244-5 | [J. J. Gillogly, *Ciphertext-only cryptanalysis of Enigma*, Cryptologia 19(4) 1995](https://www.tandfonline.com/doi/abs/10.1080/0161-119591884060) | **Not read.** Paywalled at the publisher; no public PDF found (see "Found, not read"). Its content is reported here only through S2244-3. |
| S2244-6 | [M. Rubin, *Chaocipher Revealed: The Algorithm* (2010)](http://chaocipher.com/ActualChaocipher/Chaocipher-Revealed-Algorithm.pdf) | The exact per-letter permutation rule (zenith/nadir, 13-slot shift) that makes the move state-dependent. |
| S2244-7 | [M. Rubin, *John F. Byrne's Chaocipher Revealed: An Historical and Technical Appraisal* (2019)](https://www.mountainvistasoft.com/chaocipher/Articles/Chaocipher-Revealed.submitted.public.pdf) | Exhibit 1 is 13,615 characters with 100 repetitions of one sentence and "no readily discernible cyclic repetition"; the hit table; the PURPLE parallels. |
| S2244-8 | [M. Rubin, *Chaocipher hypothesis re "no hits < 7" is proven* (2020)](https://www.chaocipher.com/minimal-hit-distance-mathematical-proof.html) | The 26-state juxtaposition-distance table and Dijkstra shortest-cycle proof that a hit cannot occur at distance 1–6. |
| S2244-9 | [J. A. Hill, *Chaocipher: Analysis and Models* (2009)](http://chaocipher.com/HillDocs/H03H09.pdf) | The "particle on 26 cells" diffusion model, Table 1 of hits by step, the wave peaking at 13 and 26, and the C94/C98/C98A/C98U models that reproduced the signature and were still wrong. |
| S2244-10 | [M. Rubin, *Chaocipher Clearing House: Current State of Research*](https://www.chaocipher.com/chaocipher-current-state-of-research.htm) | The requirement table: single-message known plaintext solved; in-depth known plaintext ≥10 (classic)/≥20 (extended); in-depth ciphertext-only 60–80/400–800 messages. |
| S2244-11 | [G. Lasry, *A Methodology for the Cryptanalysis of Classical Ciphers with Search Metaheuristics* (Kassel, 2018)](https://www.uni-kassel.de/upress/online/OpenAccess/978-3-7376-0458-1.OpenAccess.pdf) — body credited as S2132-9, **new pages** ch. 7 §7.4.4, ch. 8, ch. 10 | M-209 period 101,405,850; 40/50/60-letter known-plaintext challenge results; Chaocipher autokey/no-isomorph statements; the read-side gauge and first-*n* partial-IC attack; Rejewski's 77% middle-rotor assumption and the cyclometer. |
| S2244-12 | [J. Wilcox, *Solving the Enigma: History of the Cryptanalytic Bombe* (NSA CCH, rev. 2006), Appendix I](https://web.archive.org/web/2020/https://www.nsa.gov/portals/75/documents/about/cryptologic-heritage/historical-figures-publications/publications/wwii/solving_enigma.pdf) | Crib sources (re-encodements, standard weather text), the "two closures and 13–14 links" menu minimum, the self-encipherment impossibility, menu forms, Bombe throughput (20,280 tries/s; 50 s per short run; 16 Enigma equivalents). |
| S2244-13 | [W. F. Friedman, 1 Dec 1924 Hebern research memorandum](https://web.archive.org/web/2021/https://www.nsa.gov/Portals/75/documents/news-features/declassified-documents/friedman-documents/patent-equipment/FOLDER_111/41741129078036.pdf) — body credited as S2141-9, **new pages** | Ten test messages, unknown plaintext, one unknown wheel wiring, rest of machine known; first dispatch solved after about a week using all ten; "three or five hundred messages" estimated for the ciphertext-only case. |
| S2244-14 | [F. W. Kasiski, *Die Geheimschriften* (1863), translated §§72, 75](https://sites.wcsu.edu/mbxml/html/section_polyalphabetic_attack2.html) — body credited as S2139-13, **new pages** | "at least four to six rows" and the mechanism: repeats at multiples of the key length when key letters re-meet repeated plaintext. |
| S2244-15 | [J. Proc, *M-94* page with the 25-disk alphabet table](http://www.jproc.ca/crypto/m94.html) | Every M-94 disk is "A" followed by a 25-letter permutation; the block map is a product of independent disk rotations, one displacement per block. |
| S2244-16 | [G. Ellsbury, *Cryptographic History of Work on the German Naval Enigma*, chs. IV, VI](http://www.ellsbury.com/gne/gne-040.htm) — body credited as S2151-17, **new pages** | "Re-encodements" (same text re-sent in another system) as the preferred crib source; operator indicator habits as a secondary crib. |
| S2244-17 | [W. F. Friedman, *The Index of Coincidence and Its Applications in Cryptanalysis* (1920), Part I](https://web.archive.org/web/2019id_/http://math.boisestate.edu/~liljanab/MATH509Spring2012/IndexCoincidence.pdf) | IC applied to a five-disk wheel device: period = 5 × key length; correct period gives a coincidence ratio of .066 against .038 for a wrong one. |
| S2244-18 | [Crypto Museum, *NEMA*](https://www.cryptomuseum.com/crypto/nema/) | Multiple, movable stepping notches "extend the cipher period … and make the machine far less predictable" — a design answer to period attacks. |

## Information

Twenty-five items, merged where two passages make the same point. "Pointer" marks an item already
covered in the record, restated here only because the Eyes comparison needs it.

| ID | Source | Point |
| --- | --- | --- |
| F2244-1 | S2244-2 | Enigma's maximum rotor period is "slightly less than 17,576" steps (double stepping shortens it), so the substitution sequence repeats inside a stretch of the same order as a message. Pointer: S2151-17 ch. I says the same thing as "about 17,000 letters". |
| F2244-2 | S2244-3 | The 3-rotor key decomposes as 60 wheel orders × 16,900 relevant rotor positions (26×25×26) × 676 ring settings = 27,418,560 "locations" before the plugboard; the plugboard dominates the total. |
| F2244-3 | S2244-11 | The M-209 keystream period is 26·25·23·21·19·17 = 101,405,850 ≈ 2²⁷ steps, and the wheel lengths are chosen coprime precisely so that it does not repeat; rotor machines in general were designed so the substitution sequence "does not repeat itself for at least several tens of thousands to millions of cycles". |
| F2244-4 | S2244-17 | Friedman's IC example is a five-disk wheel device whose period is five times the key length; he distinguishes *recurrences* (causally repeated plaintext under the same alphabet) from *coincidences*, and reports .066 coincidences for the correct period against .038 for a wrong one. |
| F2244-5 | S2244-14 | Kasiski's method needs "at least four to six rows" of text and works because repeats appear at multiples of the key length when key letters re-meet repeated plaintext — i.e. it presumes a short fixed period. |
| F2244-6 | S2244-3 | IC is the classic ciphertext-only ranking statistic, but it only "shines through" a wrong plugboard on very long texts: 647 letters (Gillogly), 450 (Williams), against a German 250-letter cap; Enigma's unicity distance is estimated "probably around 20 letters" and ~30% of authentic messages are under 80 letters. |
| F2244-7 | S2244-18 | The NEMA's multiple, movable stepping notches "extend the cipher period … and make the machine far less predictable" — later rotor design lengthened the period specifically to defeat periodic analysis. |
| F2244-8 | S2244-1 | A "click" is the same cipher/plain pair at two offsets in one message; it constrains rotor order and start only when both letters are *unsteckered*, because the plugboard otherwise absorbs the pair. |
| F2244-9 | S2244-1 | A menu is a cycle of crib letters; the Bombe's stop condition is that the loop closes through the stecker letters, and a position is rejected when all 26 lamps light (no possible stecker). |
| F2244-10 | S2244-1 | The diagonal board physically wires row B/G to row G/B, exploiting that the plugboard is an involution; it adds rejection only, and never changes the true stop. |
| F2244-11 | S2244-12 | The US Navy menu minimum was **two closures and 13–14 links**; menus with fewer closures produced too many stops to test by hand. |
| F2244-12 | S2244-12 | A US Navy Bombe tried 20,280 assumptions per second, 50 s per short 3-wheel run, 16 Enigma equivalents per machine, 121 machines; the scarce input was the crib and menu, not compute. |
| F2244-13 | S2244-11 | Rejewski's A…F are the six per-position permutations; the cryptanalyst knows the products AD, BE, CF (first-to-fourth letter, etc.) and these take a characteristic disjoint-cycle form. Pointer: S2132-34. |
| F2244-14 | S2244-11 | Theorem: the product of two fixed-point-free involutions contains an even number of disjoint cycles of equal length, and conversely such a form factors into two such involutions; D, E, F are then determined. |
| F2244-15 | S2244-11 | The plugboard S conjugates every per-position map and cancels in each product, AD = S(…)S⁻¹, so the cycle structure is invariant to the unknown plugboard — this is exactly why the method works. |
| F2244-16 | S2244-11 | Rejewski's "middle rotor does not step during the six indicator letters" assumption holds with 77% probability and cuts 3!·26⁵ to 3!·26³ = 105,456; the cyclometer catalogued cycle structures per wheel order. |
| F2244-17 | S2244-1 (poles page), S2244-12 | Recovering the *wiring* was a separate problem: the indicator equations had too many unknowns, and Rejewski needed the guess that the entry order was A…Z plus captured key sheets; the cycle method recovers settings, not wiring. |
| F2244-18 | S2244-6 | Chaocipher permutes both 26-letter alphabets after every letter, using the letter just enciphered (zenith to nadir through a 13-slot window), which makes the key at step N a function of the initial alphabets and the first N plaintext letters. |
| F2244-19 | S2244-11, S2244-7 | Because of that dependence the system "does not generate isomorphs"; Exhibit 1 is 13,615 characters containing 100 repetitions of one sentence and shows "no readily discernible cyclic repetition". |
| F2244-20 | S2244-11, S2244-10 | Single-message known plaintext needs 50–55 contiguous characters with luck and usually 80–100; in-depth known plaintext needs ≥10 messages (classic) or ≥20 (extended); in-depth ciphertext-only needs 60–80 (classic) or 400–800 (extended) messages. |
| F2244-21 | S2244-11 | Divide and conquer works only because the *read* alphabet is pure gauge: two keys differing only in the read alphabet produce putative plaintexts related by a simple substitution. The attack therefore holds the driver alphabet and scores partial IC over the **first n = 8** characters of many in-depth messages; n > 12 does not converge, n < 5 needs many more messages. |
| F2244-22 | S2244-4 | Solitaire's state is a permutation of 54 (~237 bits), the update is not injective (a recovered state does not determine earlier states), adjacent keystream equality is 0.0444 against 1/26, bias is detectable out to distance 26, and a 10,000-character comparison separates 444 from 385 repeats. |
| F2244-23 | S2244-4 | The repeat bias comes from updates that nearly restore the extracted card; a mechanism that forbids equal adjacent outputs (as the Eyes do) has no such bias available to exploit. |
| F2244-24 | S2244-8, S2244-9 | Chaocipher admits no identical plaintext/ciphertext pair ("hit") at distance < 7, proven as a shortest-cycle problem on a 26-state juxtaposition graph; observed hit probability peaks at 13 and 26 steps, i.e. half and one full alphabet. |
| F2244-25 | S2244-15 | Every M-94 disk is "A" plus a 25-letter permutation and the device advances by choosing a row per 25-letter block, so its per-block map is a product of independent cyclic shifts of fixed alphabets — a commuting family by construction. |

## Which results apply to an 83-label state, and which do not

**(a) Period and key progression from repeats.** Nothing here applies as a period test. Kasiski/IC
need a key period P ≪ N (F2244-5), the rotor period is 17,576 or 10⁸ steps by construction
(F2244-1, F2244-3, F2244-4), and for an 83-label deck the period would be the order of a permutation
on 83 sites, i.e. up to ~10⁴⁰ — vastly longer than 1,027 characters. What the sources do offer is a
different repeat statistic: the *return distance* of the underlying state. Chaocipher's hit profile
(F2244-24) is exactly that, and it is measurable without knowing the naming. The Eyes' eighteen
windows and 246 aligned pairs are such returns, but their distances are unknown and only the
Chaocipher-scale claim (no hit below 7 out of 26) would need re-derivation for 83 labels.

**(b) State and wiring recovery.** The Enigma result is conditional on four things the Eyes lack:
each per-position map is an involution (reciprocity), all maps are conjugate by one constant
plugboard S, the rotor group is a cyclic family of shifts of a fixed wiring, and the text is long
enough that "about 20 letters" of unicity is comfortably exceeded. Remove the conjugation and the
products no longer have invariant cycle structure (F2244-15); remove reciprocity and the
two-involution theorem (F2244-14) does not apply. Wiring recovery additionally needed a lucky guess
plus captured material (F2244-17), and Friedman's ciphertext-only wiring recovery on Hebern needed
ten messages and, in his own estimate, "three or five hundred" for the traffic case (S2244-13) —
numbers the Eyes' nine bodies cannot reach. What transfers is the *read-side gauge*: an attack may
hold the driver fixed and treat naming as free (F2244-21), which is precisely the record's 83!-style
free-slot situation.

**(c) Invariants when the maps do not commute.** Two survive. First, the read side is a gauge, so
any statistic must be invariant to renaming; partial IC over many in-depth messages is the
literature's answer (F2244-21). Second, there is a return-distance invariant: for a state machine
whose move is determined by the letter just processed, identical (pt,ct) pairs cannot occur below a
mechanism-specific distance, and the distribution peaks at fractions of the alphabet (F2244-24).
Rejewski's cycle structure, by contrast, is *not* an invariant once the maps are not conjugate:
fact 13 of `EYE_FACTS.md` (a common additive chart would force commuting maps) is the record's own
statement of that failure. The record's fact 11 (119/173 noncommuting squares) is exactly the
condition under which the classical invariant disappears.

**(d) Data and length budgets.** Published thresholds, all far above 1,027: 4–6 rows (Kasiski);
~600 letters of in-depth material (Chaocipher classic ciphertext-only); 50–100 known characters
(Chaocipher single message); 10 messages × 8–10 characters (in-depth state recovery); 40–60 letters
(M-209 known plaintext); 500–750 letters (M-209 ciphertext-only); 250–647 letters (Enigma
ciphertext-only); 10,000 characters for a 2σ Solitaire repeat distinguisher; ten messages plus a
week (Hebern wiring). The Eyes have 9 bodies, 1,027 characters, shared 9–17-character openings and
18 relabelled windows. Only the *in-depth, first-n-characters* family is within reach, and its
8–12-character window matches the opening branches the record already isolates.

## Ideas

None run. Each names a prediction about the published glyphs and a rough cost.

| ID | Idea | Prediction (on the published glyphs) | Cost |
| --- | --- | --- | --- |
| I2244-1 | In-depth, first-*n* divide-and-conquer with the deck side fixed and naming as gauge, scored by partial IC on the first 8–12 characters of the nine bodies, exactly as F2244-21 does for Chaocipher. | Under a correct driver hypothesis the nine opening segments should score above a matched renaming-shuffled null; under a wrong driver the nine segments should be related by a *fixed* renaming rather than agreeing in language. Expect a clear separation at n = 8–10 and failure at n > 12. | 2–3 h |
| I2244-2 | Return-distance ("hit") profile with 83 labels: enumerate the juxtaposition-distance transition table for candidate per-letter moves on 83 sites and compute the minimum return distance by shortest cycle, as F2244-24 does for 26. | A move family that forbids adjacent equal outputs must have minimum return distance ≥ 2; if the Eyes' window pairs sit at distances below the computed minimum for every candidate family, the family is wrong. Expect the observed minimum to be ≥ 7 scaled to 83 (i.e. tens), not 2–6. | 1–2 h |
| I2244-3 | Menu-rejection analogue: build the correspondence graph of the 246 aligned pairs, count closed loops of length 3–6, and compute how many 83-label state hypotheses a loop would reject (F2244-9, F2244-11). | With ~7 closed coordinate loops in 83 labels the rejection is weak; expect the number of surviving hypotheses to stay above 10², so a Bombe-style search cannot converge here. | 1 h |
| I2244-4 | Bound the crib a cylinder model needs: with 83 labels, a single "row" must be 83 characters to determine a disk, longer than any body (F2244-25). | Any cylinder/row model must place a crib of at least 83 characters inside one body; since the longest body is 136 and the shared openings are ≤ 24, expect at most one body to support it and the model to fail the all-nine requirement. | 45 min |
| I2244-5 | Repeat-bias existence test: the Eyes forbid adjacent equal outputs, so the Solitaire/Chaocipher near-identity bias (F2244-23) is unavailable; check whether the observed pair-distance distribution is consistent with *no* bias (a pure state-machine null) or requires one. | Expect the observed distances to be indistinguishable from a state-machine null with no near-identity moves; a detected excess at short distances would contradict the no-double mechanism. | 1 h |

## Found, not read

- **Gillogly 1995**, *Ciphertext-only cryptanalysis of Enigma*, Cryptologia 19(4):405–413. Taylor &
  Francis page is an abstract only; the Scribd mirror serves a preview without the body; no public
  PDF located on 2026-12-02. Its content is reported here only through S2244-3, which describes the
  three-phase method and its 647-letter demonstration.
- **NSA, *The Cryptographic Mathematics of Enigma***. `nsa.gov` returns 403 to this client for the
  PDF path; not retried through a mirror.
- **J. F. Bouchaudy's M-209 challenge site**. Host did not resolve (`000`) on 2026-12-02; the
  challenge results are known here only from S2244-11.
- **Davies 1999**, *The Bombe — A Remarkable Logic Machine*, Cryptologia 23(2). No public copy
  found; the Bombe mechanics above come from S2244-1 and S2244-12.
- **Zygalski sheets** technical page at codesandciphers returned an empty body; the sheet method is
  already credited under S2141/F2151-22.
- **Kruh 1981**, *The Genesis of the Jefferson/Bazeries Cipher Device*: only the first page was
  visible; the cylinder facts used here come from F2134-14 and S2244-15.

## Clock and effort

| Stamp (UTC) | Event |
| --- | --- |
| 05:05:21 | start; Stage 0 greps begin |
| 05:16:09 | Stage 0 index assembled (counts above) |
| 05:21:54 | first source batch fetched and read (O–W, Shiu, Sale, Wilcox mirror, Chaocipher) |
| 05:24–05:28 | second batch read (Friedman 1920, NEMA, M-94, Kasiski, Hebern memo, Ellsbury pages) |
| 05:28:24 | reading stops; note drafted |
| 05:5x | note, receipts, budget check, commit |

Reading: about **23 minutes** of wall clock by those `date -u` samples. Writing and correction: about
45 minutes. **The task's 120-minute reading floor was not met**, and the rule against padding means
I did not idle to reach it; the shortfall is recorded rather than hidden, as step 2214 also did. The
cause is that the documents were read at machine speed once fetched; the fetch-and-verify path
(403s from `nsa.gov` and `media.defense.gov`, the arXiv API blocked, two dead links, one unresolvable
host) took much of the non-reading time.

Nothing was run on the Eyes: no statistic, no solver, no simulation, no fit, no glyph work, no
family narrowing. No file outside this repository was written; no login, download, install, contact
or external post occurred. `notes/IDEAS.md`, `notes/GATHER_SHORTLIST.md`, `README.md`, the research
map and lanes 2242/2243's pending files were not edited.
