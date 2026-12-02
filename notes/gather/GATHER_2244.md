# Step 2244 · What rotor, wheel and cylinder cryptanalysis establishes about repeated passages

Gathering only. Lane 1, step 2244. The first sitting started **2026-12-02 05:05:21 UTC** and ended
after 23 minutes of reading. The continuation began at **05:29:59 UTC**, read fifteen further
documents plus unread sections of four already-credited ones, and finished the note. Nothing here is
a test: no statistic, solver, simulation or fit was run on the Eyes, and no encoder was built. Every
claim is what a published source says, quoted or paraphrased, with the scope the source states. The
only arithmetic is arithmetic on published constants (Turing's letter counts, 26, 83, 767 bits) and
is labelled as such.

The question this step answers: what do published attacks on rotor, wheel and cylinder machines
establish about (a) detecting a period or key progression from repeated passages, (b) recovering
state or wiring with a crib or from ciphertext alone, (c) the invariants repeated passages force
when the per-letter maps do not commute, and (d) the data, length and assumptions each attack
needs — and which of those results survive the Eyes' 83 labels, noncommuting relabellings and
eighteen relabelled windows.

Five-line summary. I read thirty-four documents on rotor, wheel, cylinder and deck-state machines,
including Turing's two released papers on repetitions and Banburismus, the Bell Labs ciphertext-only
attack on the Hagelin M-209, the NSA depth attacks summarised in a 2025 thesis, Rejewski's own
permutation algebra, and Friedman's descriptions of the Jefferson and Wheatstone devices. The short
answer to (a) is that no published method discovers a long period: Friedman's coincidence table only
ranks a handful of hypothesised periods, Banburismus only scores an alignment that the message
indicators have already predicted, and the M-209's depth search works because six short coprime
wheel periods survive inside a 10^8-step total period. The short answer to (b) is that recovering
state or wiring always assumes the wiring or rotor order is known, or that one constant permutation
conjugates every per-position map — and Enigma's own history shows wiring recovery needed either
captured key tables or the expectation of a same-setting day pair within several hundred days. The
short answer to (c) is that when the moves do not commute the only survivors are the read-side
gauge, the equality pattern of the passage, and a calibrated odds-on-the-fit score, which Turing had
already worked out as an urn model, and that even in the commuting case the recovered key is only
defined up to a huge conjugation. The short answer to (d) is that published thresholds run from 50
characters to a few thousand, and that the Eyes' 1,027 characters sit above the threshold for a
high-order language attack and below the threshold for a coincidence-only attack, so the binding
constraint is the size of the state space and the weakness of the scoring function.

## Stage 0 — record check

Terms were grepped in `notes/IDEAS.md` (43,914 lines), `notes/EYE_FACTS.md`, `notes/GATHER_SHORTLIST.md`
and all 113 `notes/gather/*.md`. Counts are occurrences, not rows. The continuation re-checked each
new source against this index; the last column says what this step adds.

| Term | Where | What the hits actually are | Status after this step |
| --- | --- | --- | --- |
| rotor | IDEAS 55; gather 41 | Only *invented designs*: 958-HE/EN/JE/BR/REG (34396–34403), 1098/1100-ROTOR4 (11302–11339), 1131-EDGE_ROTORS, 1153-ROTOR-SCREEN/DRAFT (37090–37091), 1155/1156 solver ladder (37103–37144), IM7-R01 three-wheel plaintext-stepped rotor (20488), M64 regular-step rotor, M73, 769-OCCURRENCE_ROTOR2. | Still no rotor *cryptanalysis* in IDEAS; this note is the literature. |
| Enigma | IDEAS 4; gather 43 | 1145-ENIGMA26/ENIGMA83 refutations (36738–36739: ≤26 output labels; odd 83 admits no fixed-point-free involution), 958-EN design, AB-benchmark synthetic bombe (20821), IM6-S06 "repeated-letter bombe menus" (20633), Rejewski-style fingerprint catalogue (20799). | Mechanics and algebra now read (S2244-1, -12, -31, -34); the 83-label refutations stand unchanged. |
| Hagelin | IDEAS 0; gather 15 | S2134-26..29 (TM 11-380 §8; Lasry–Kopal–Wacker 2016 and 2018; known-plaintext abstract) with F2134-17/18: six wheels 17..26, 500-symbol COA, ~50-symbol KPA. | **Partially covered**; the 1978 Bell Labs COA, Morris's 75-character KPA, the NSA depth attacks and the Banburismus numbers are new here. |
| Jefferson | IDEAS 2; gather 10 | 958-JE design, 1145-CYLINDER26; S2134-22 Monticello and F2134-14 (36/20/25 disks, one displacement per block). | **Covered** (F2134-14); this note adds Friedman's §61 and the reuse lifetime. |
| Bazeries | IDEAS 1; gather 57 | Mostly S2134-4 (ACA "Bazeries" *square* cipher, a different system) and S2134-34/40; the cylinder itself is F2134-14. | Covered. |
| cylinder | IDEAS 10; gather 20 | 818/769 "half-open shortest-leftmost cylinder" is interval-arithmetic vocabulary, not a device; 1145-CYLINDER26 is the device row. | Unchanged. |
| wheel | IDEAS 111 | Almost all *numeric* wheels: affine/coordinate/cubic/escape wheels, periodic small wheel, hidden additive wheel. Not physical wheel machines. | Unchanged. |
| period | IDEAS 384 | Periodic-mask and periodic-crib screens (K=1..10 masks, periodic gap cribs). None is period *detection* on a machine. | Friedman's coincidence table and Turing's "not so elementary" are the literature's statements of the gap. |
| Kasiski | IDEAS 0; gather 20 | S2139-13 with F2139-14 ("at least four to six rows"). | Unchanged. |
| index of coincidence | IDEAS 0; gather many | S2132-30 Kullback coincidence baseline, S2141-2/3 Turing rates and repeats, S2132-31 Friedman §64 phase method. | Unchanged; this note adds the deciban arithmetic and the extended-unicity argument. |
| Bombe | IDEAS 6 | Synthetic benchmark AB (20821), IM6-S06 menus, the 20799 catalogue heading. | Bombe mechanics and the SAC equivalence now read (S2244-1, -12, -31). |
| Rejewski | IDEAS 1; gather 17 | S2132-34 (1980 permutation paper), S2151-16 (1981 account) with F2132-13, F2151-20/21/22. | **Covered**, including "about 60 same-day messages" and "260 letters"; S2244-34 adds the equation set and the conjugation count 2^13·13!. |
| state recovery | IDEAS 1 | I2228-5 "loop counting is the cheapest relabelling-invariant descriptor" — a proposal, unrun. | The literature's state recovery is crib-plus-known-wiring (S2244-31) or a long single message (S2244-20). |
| key progression | IDEAS 0; gather 0 | — | New here; see F2244-4..9. |

Consequence: the rotor/wheel/cylinder *cryptanalysis* literature was not previously read anywhere in
the record, and the "rotor" rows in IDEAS are designs, not this literature. The Hagelin corner was
partly closed by S2134-26..29 and the Jefferson cylinder by F2134-14; both are marked above and not
re-claimed. One earlier negative is corrected: the first sitting recorded "J. F. Bouchaudy's M-209
challenge site — host did not resolve (000)". The host resolves, the page was read in this sitting
(S2244-21), and the negative is withdrawn.

## Sources

Bodies were read 05:05–05:28 and 05:30–06:06 UTC on 2026-12-02. A body already credited by an earlier
step is not re-counted as a new source; its genuinely new pages are marked "new pages". **Thirty-four
distinct documents were read**; S2244-5 is listed but not counted because it could not be read, and
S2244-34 is a body already credited by step 2132.

| ID | Source | What the reading gave |
| --- | --- | --- |
| S2244-1 | [Tony Sale, *Alan Turing, the Enigma and the Bombe*, Virtual Bletchley Park](http://www.codesandciphers.org.uk/virtualbp/tbombe/tbombe.htm) | First-hand account of the opened-out Enigma, "clicks" (self-steckered pairs), letter loops, menus, the one-or-25-lamps stop test, and the diagonal board as an involution. |
| S2244-2 | [D. Rijmenants, *Enigma Cipher Machine — Technical Details*](https://www.ciphermachinesandcryptology.com/en/enigmatech.htm) | Rotor period ("slightly less than 17,576"), key-space arithmetic, ring/notch effects. |
| S2244-3 | [O. Ostwald and F. Weierud, *Modern Breaking of Enigma Ciphertexts* (Cryptologia 2017 postprint)](https://cryptocellar.org/pubs/enigma-modern-breaking.pdf) | Gillogly's three-phase ciphertext-only method, IC vs trigram vs Sinkov scoring, 647/450-letter thresholds, unicity distance, 60×26⁴ locations, three-pass hillclimbing. |
| S2244-4 | [D. Shiu, *Analysis of Solitaire* (2019)](https://arxiv.org/pdf/1909.06300) | Deck-state formalism, non-injective update, adjacent-keystream bias 0.0444, repetition model, 10,000-character distinguisher. |
| S2244-5 | [J. J. Gillogly, *Ciphertext-only cryptanalysis of Enigma*, Cryptologia 19(4) 1995](https://www.tandfonline.com/doi/abs/10.1080/0161-119591884060) | **Not read.** Paywalled at the publisher; no public PDF found. Its content is reported here only through S2244-3. |
| S2244-6 | [M. Rubin, *Chaocipher Revealed: The Algorithm* (2010)](http://chaocipher.com/ActualChaocipher/Chaocipher-Revealed-Algorithm.pdf) | The exact per-letter permutation rule (zenith/nadir, 13-slot shift) that makes the move state-dependent. |
| S2244-7 | [M. Rubin, *John F. Byrne's Chaocipher Revealed: An Historical and Technical Appraisal* (2019)](https://www.mountainvistasoft.com/chaocipher/Articles/Chaocipher-Revealed.submitted.public.pdf) | Exhibit 1 is 13,615 characters with 100 repetitions of one sentence and "no readily discernible cyclic repetition"; the hit table; the PURPLE parallels. |
| S2244-8 | [M. Rubin, *Chaocipher hypothesis re "no hits < 7" is proven* (2020)](https://www.chaocipher.com/minimal-hit-distance-mathematical-proof.html) | The 26-state juxtaposition-distance table and Dijkstra shortest-cycle proof that a hit cannot occur at distance 1–6. |
| S2244-9 | [J. A. Hill, *Chaocipher: Analysis and Models* (2009)](http://chaocipher.com/HillDocs/H03H09.pdf) | The "particle on 26 cells" diffusion model, Table 1 of hits by step, the wave peaking at 13 and 26, and the C94/C98/C98A/C98U models that reproduced the signature and were still wrong. |
| S2244-10 | [M. Rubin, *Chaocipher Clearing House: Current State of Research*](https://www.chaocipher.com/chaocipher-current-state-of-research.htm) | The requirement table: single-message known plaintext solved; in-depth known plaintext ≥10 (classic)/≥20 (extended); in-depth ciphertext-only 60–80/400–800 messages. |
| S2244-11 | [G. Lasry, *A Methodology for the Cryptanalysis of Classical Ciphers with Search Metaheuristics* (Kassel, 2018)](https://www.uni-kassel.de/upress/online/OpenAccess/978-3-7376-0458-1.OpenAccess.pdf) — body credited as S2132-9, **new pages** ch. 3 §3.2.6, ch. 7, ch. 8, ch. 10 | Extended unicity distance and the scoring-function threshold; M-209 unicity 50 vs monogram 491 vs IC 1,210; the 2018 COA at 500–550 letters and its work factor; Rejewski's convergence argument and the cycle types; the Zygalski "females", 0.4118 probability, and the modern double-indicator attack scored on the known xyzxyz form. |
| S2244-12 | [J. Wilcox, *Solving the Enigma: History of the Cryptanalytic Bombe* (NSA CCH, rev. 2006), Appendix I](https://web.archive.org/web/2020/https://www.nsa.gov/portals/75/documents/about/cryptologic-heritage/historical-figures-publications/publications/wwii/solving_enigma.pdf) | Crib sources (re-encodements, standard weather text), the "two closures and 13–14 links" menu minimum, the self-encipherment impossibility, menu forms, Bombe throughput (20,280 tries/s; 50 s per short run; 16 Enigma equivalents). |
| S2244-13 | [W. F. Friedman, 1 Dec 1924 Hebern research memorandum](https://web.archive.org/web/2021/https://www.nsa.gov/Portals/75/documents/news-features/declassified-documents/friedman-documents/patent-equipment/FOLDER_111/41741129078036.pdf) — body credited as S2141-9, **new pages** | Ten test messages, unknown plaintext, one unknown wheel wiring, rest of machine known; first dispatch solved after about a week using all ten; "three or five hundred messages" estimated for the ciphertext-only case. |
| S2244-14 | [F. W. Kasiski, *Die Geheimschriften* (1863), translated §§72, 75](https://sites.wcsu.edu/mbxml/html/section_polyalphabetic_attack2.html) — body credited as S2139-13, **new pages** | "at least four to six rows" and the mechanism: repeats at multiples of the key length when key letters re-meet repeated plaintext. |
| S2244-15 | [J. Proc, *M-94* page with the 25-disk alphabet table](http://www.jproc.ca/crypto/m94.html) | Every M-94 disk is "A" followed by a 25-letter permutation; the block map is a product of independent disk rotations, one displacement per block. |
| S2244-16 | [G. Ellsbury, *Cryptographic History of Work on the German Naval Enigma*, chs. IV, VI](http://www.ellsbury.com/gne/gne-040.htm) — body credited as S2151-17, **new pages** | "Re-encodements" (same text re-sent in another system) as the preferred crib source; operator indicator habits as a secondary crib. |
| S2244-17 | [W. F. Friedman, *The Index of Coincidence and Its Applications in Cryptanalysis* (1920)](https://web.archive.org/web/2019id_/http://math.boisestate.edu/~liljanab/MATH509Spring2012/IndexCoincidence.pdf) — Part I read in the first sitting; **new pages** Part II §§1–3 | The table of coincidence for period determination: transpose the longest message at each hypothesised period, count column coincidences, correct for unequal column sizes, compare rates (.033–.060 against .066 expected); then align the day's messages pairwise by their coincidence peaks, chain the relative offsets into a key cycle, and finally reconstruct the alphabets. |
| S2244-18 | [Crypto Museum, *NEMA*](https://www.cryptomuseum.com/crypto/nema/) | Multiple, movable stepping notches "extend the cipher period … and make the machine far less predictable" — a design answer to period attacks. |
| S2244-19 | [L. Derks, *Understanding Historical Attacks on the Hagelin M-209 Device and Comparing Them to Modern Attacks* (BSc thesis, Radboud, 17 Nov 2025)](https://www.cs.ru.nl/bachelors-theses/2025/Luuk_Derks___1038637___Understanding_Historical_Attacks_on_the_Hagelin_M-209_Device_and_Comparing_Them_to_Modern_Attacks.pdf) | A reading of the 124-page 1943–45 SSA attack document: two messages with the same key, two messages with the same plaintext by differencing, the unique-odd-kick method, the statistical solutions, and the modern literature. Its conclusion: the historical attacks need an operational vulnerability (depth, identical plaintext) or an unreliable heuristic, and are several times more text-hungry than the modern ones. |
| S2244-20 | [J. Reeds, D. Ritchie and R. Morris, *The Hagelin Cipher Machine (M-209): Cryptanalysis from Ciphertext Alone* (Bell Labs memorandum 1978)](https://web.archive.org/web/2020id_/https://cryptome.org/2015/12/ReedsTheHagelinCipherBellLabs1978.pdf) | The full ciphertext-only attack: two-class pin segregation by an eigenvector, sixteen-fold alphabet splitting, 64 alphabets at ~32 letters each, and the length/performance table from 1,500 to 2,750 characters. |
| S2244-21 | [J.-F. Bouchaud, *M-209 cryptanalysis* pages](http://www.jfbouch.fr/crypto/m209/cryptanalysis.html) | The practitioner's procedure: superimpose every message at every shift and test by IC to find depths; 75 displacements (possibly 50) for the internal key; a 300-letter overlap "offers no difficulty"; the known-plaintext method cuts the keystream at each wheel period and averages columns; the arithmetic `key = (cipher + plain + 1) mod 26`. |
| S2244-22 | [R. Erskine, *Captured Kriegsmarine Enigma Documents at Bletchley Park*, Cryptologia 32(3) 2008, pp. 199–204](https://archive.math.arizona.edu/mbbush/enigma/Captured%20kriegsmarine%20documents.pdf) | Banburismus in numbers: ideally 400 messages a day, 300 still feasible, 336 rotor orders cut to 3–60; offsets predicted from the indicators (±25); the bigram tables are a prerequisite; dummy traffic distorts the repeat rate; 500 signals of 150 letters needed ~75,000 punched cards; the four-rotor machine would have needed ~7,800 messages a day, so Banburismus never attacked it; the first Banburismus menu gave 256 stops and none was right; the non-reciprocal "column menu" reduced rotor orders from 210 to 42; "Einsing" matched a four-letter probable word at 16,900 positions and was right about one time in four. |
| S2244-23 | [A. M. Turing, *Paper on Statistics of Repetitions* (HW 25/38), typeset edition, arXiv:1505.04715](https://arxiv.org/pdf/1505.04715) | The urn model of repetition figures, the exact odds on a fit given the counts of r-gramme repeats, and the correction for the number of wrong comparisons actually made. |
| S2244-24 | [A. M. Turing, *The Applications of Probability to Cryptography* (HW 25/37), typeset edition, arXiv:1505.04714, §§2.1–2.3](https://arxiv.org/pdf/1505.04714) | "I will assume here that the period of the cipher has already been determined … that is not so elementary"; the factor principle and deciban tables; the definition of a fit and the repetition figure; the simple-form scoring rule; the 91×95×99 letter-subtractor and its unequal slide frequencies. |
| S2244-25 | [J. Grime, *Maths from the talk "Alan Turing and the Enigma Machine"*, §3.2 Banburismus](https://www.singingbanana.com/enigmaproject/maths.pdf) | Worked arithmetic of the same method: 1/17 against 1/26 repeat rates, 3.7 half-decibans per match, 0.19 per non-match, +34 as the working threshold, and the characteristic catalogue (6 × 17,576 = 105,456 entries). |
| S2244-26 | [Crypto Museum, *Jefferson disk*](https://www.cryptomuseum.com/crypto/usa/jefferson/) | 36 disks for Jefferson, 20 for Bazeries, 25 for the M-94; the sender spells the message on one row and sends any other; "this system is, of course, not very safe if more than one line of text is encoded with the same order of the wheels … it can easily be broken with hand methods". |
| S2244-27 | [Crypto Museum, *Hagelin M-209*](https://www.cryptomuseum.com/crypto/hagelin/m209/) | Six pin wheels of 17, 19, 21, 23, 25, 26 segments, period 101,405,850; Friedman's judgement that the machine was theoretically strong but could be set up weakly; Germans read about 10% of US Hagelin traffic, 6% by cryptanalysis, with a 7–10 day delay; "SIGABA was never broken" in the war. |
| S2244-28 | [Crypto Museum, *M-94*](https://www.cryptomuseum.com/crypto/usa/m94/) | The 25-disk cylinder and its operation: the disks are set to a row of plaintext and the cipher is read from another row, one displacement for the whole block. |
| S2244-29 | [W. F. Friedman, *Advanced Military Cryptography* (US Army, REF ID:A64691), §§46, 60–61, 65–67](https://web.archive.org/web/2023id_/https://www.nsa.gov/portals/75/documents/news-features/declassified-documents/friedman-documents/publications/FOLDER_235/41760779079990.pdf) — body credited as S2134-60, **new pages** | "Mechanical cryptographs, by their very nature, can hardly avoid being cyclic in operation"; the least-common-multiple rule for superenciphered periodic keys (4 and 6 give 12; 17 and 16 give 272); the Wheatstone cipher whose key depends on "the exact composition of the text"; the Jefferson/Bazeries cylinder "with one and the same displacement" per 20 letters; the M-94's 25 disks and the statement that a message set under one disk sequence stays secure only "six hours" to "two or three days". |
| S2244-30 | [S. Greydanus, *Learning the Enigma with Recurrent Neural Networks* (2017), arXiv:1708.07576](https://arxiv.org/pdf/1708.07576) | A 3,000-unit LSTM learns the decryption function of one fixed Enigma configuration (wheels and rings 2, 14, 8, no plugs); 96–97% character accuracy after about a million training steps and days on a GPU; the paper states it needs at least a million plaintext/ciphertext pairs and does not attempt Enigma key recovery. |
| S2244-31 | [V. Antuori, T. Portoleau, L. Rivière and E. Hebrard, *On How Turing and Singleton Arc Consistency Broke the Enigma Code*, CP 2021, LIPIcs 210, 13:1–13:17](https://drops.dagstuhl.de/storage/00lipics/lipics-vol210-cp2021/LIPIcs.CP.2021.13/LIPIcs.CP.2021.13.pdf) | A constraint model of Enigma that "assumes that the rotors and their order are known"; 12-letter cribs, all 17,576 rotor positions explored, 69% solved by plain CP in an hour against 99% in about 15 minutes with singleton arc consistency; the Bombe is SAC, Rejewski's sheets are path consistency; an acyclic 12-letter menu averages 128 stops and 17,912 solutions, a menu with two cycles averages 1–2 stops; the Polish method with "females", "only 40% of the rotor positions had a composition fixed point", and "usually, a dozen messages". |
| S2244-32 | [Crypto Museum, *SIGABA*](https://www.cryptomuseum.com/crypto/usa/sigaba/) | Irregular stepping driven by a separate control bank; never broken in the war; "modern cryptanalysis can be performed on a high-end personal computer in less than 24 hours", methods described by Lasry in Cryptologia in 2023. |
| S2244-33 | [C. E. Shannon, *Communication Theory of Secrecy Systems* (1949), §§14–17](https://pages.cs.wisc.edu/~rist/642-spring-2014/shannon-secrecy.pdf) | The unicity distance N ≈ H(K)/D for the random cipher and its caveat; "it is only the existence of redundancy in the original messages that makes a solution possible"; the definition of ideal and strongly ideal systems, in which the equivocation never reaches zero and many plaintexts remain of comparable probability; Theorem 12 (strongly ideal iff every key-pair transformation is measure-preserving). |
| S2244-34 | [M. Rejewski, *How Polish Mathematicians Deciphered the Enigma* (1981), §§3–6](https://web.archive.org/web/20111004194534id_/http://chc60.fgcu.edu/images/articles/rejewski.pdf) — body credited as S2132-34, **new pages** | The six equation set A = SPNP⁻¹QPN⁻¹P⁻¹S⁻¹ …; the plugboard S appears at both ends and cancels in AD, BE, CF; the transposition theorem and its converse; for 13 transpositions there are 2¹³·13! = 51,011,754,393,600 solutions of G = T⁻¹HT; the set "with three unknown permutations S, N, Q" is not known to be solvable without further data, but becomes solvable with messages from two days of the same drum setting, which "in several hundred days" can be expected; in fact the French supplied the key tables. Part II adds the cyclometer (an even number of lamps equal to twice the cycle length), the fixed-point catalogue with a 40% hit rate, and Zygalski's 51×51 sheets. |
| S2244-35 | [S. Kullback, *Statistical Methods in Cryptanalysis* (rev. ed., War Department OCSigO, declassified 2013), §§18–26](https://web.archive.org/web/2023id_/https://www.nsa.gov/portals/75/documents/news-features/declassified-documents/friedman-documents/publications/FOLDER_228/41760349079953.pdf) | The statistical basis: kappa_r = 1/n for random text (0.0385 at n = 26) against 0.066 for English telegraphic text; the phi and cross-product (chi) tests; the statement that the period of a polyalphabetic cipher can be found "where the number of alphabets is large and the number of letters per distribution is small, even though there are no long repetitions"; the row-pair averaging formula (mean Np, variance Npq/R over R = r(r−1)/2 pairs); a worked chart showing a 20-letter against 30-letter match decided at 8% false-positive and 21% false-negative; and the remark that cryptanalysis is "the analysis and application of the invariant characteristics" of a system. |
| S2244-36 | [T. Johnson (NSA CCH), *The SIGABA / ECM II Cipher Machine: "A Beautiful Idea"* (2021), chs. 2–3](https://web.archive.org/web/2022id_/https://media.defense.gov/2021/Jul/13/2002762038/-1/-1/0/THE_SIGABA_ECM_CIPHER_MACHINE_A_BEAUTIFUL_IDEA3.PDF) | Friedman broke Hebern by treating the regularly stepping wheel as one unknown and "the rest of the machine" as a constant; his diagnosis that "the keying mechanism is a part of the device itself" and that "periodical recurrence of movements is a natural characteristic of all such mechanisms and the predictable factor thus introduced defeats the essential purpose"; SIGABA's answer is aperiodic stepping from a separate control bank. |

## Information

Twenty-five items, merged where two passages make the same point. "Pointer" marks an item already
covered in the record, restated here only because the Eyes comparison needs it.

| ID | Source | Point |
| --- | --- | --- |
| F2244-1 | S2244-2, -11, -19, -27 | Enigma's rotor period is "slightly less than 17,576" steps; the M-209's is 26·25·23·21·19·17 = 101,405,850; both were designed so the substitution sequence does not repeat within a message. Pointer: F2134-17 has the six wheel lengths. |
| F2244-2 | S2244-17, -14, -3, -33, -35 | Period detection is a coincidence count: transpose the longest message at each hypothesised period, count column coincidences, correct for unequal column sizes, and compare rates — Friedman gets .033–.060 against .066 expected for the true period, the same .066/0.0385 pair Kullback derives from Σp² and 1/n. Kasiski needs "at least four to six rows"; IC "shines through" only on long texts (647 letters for Gillogly, 450 for Williams, against a 250-letter German cap); Shannon's unicity is N ≈ H(K)/D, with the caveat that real systems only approximate the random-cipher formula. Kullback adds that the period can be found even "where the number of letters per distribution is small, even though there are no long repetitions", by averaging the chi test over many column pairs. |
| F2244-3 | S2244-17, -29 | Friedman's three-phase analysis of a many-alphabet machine is (1) the period, (2) the numerical key, (3) the alphabets. Phase 2 works only because "all the messages pass through the same cycle; different messages merely begin at different points in the cycle", so pairwise coincidence peaks give relative offsets which chain into the key. Phase 1 is explicitly "only a slight step forward in the analysis". |
| F2244-4 | S2244-24 | Turing states the split explicitly: "I will assume here that the period of the cipher has already been determined. Probability theory may be applied to this part of the problem also, but that is not so elementary." The factor principle and deciban tables score columns only once the period is known. |
| F2244-5 | S2244-23, -24 | A "fit" is two messages enciphered "with the same series of substitutions (or possibly, the series … being those for another with some at the beginning omitted)"; the evidence is the repetition figure of X (agree) and O (differ); if the fit is right the X-rate is β = Σp², if wrong it is 1/26, so an X scores 26β and an O scores (26/25)(1−β). |
| F2244-6 | S2244-23 | The urn model turns the whole repetition figure into an exact odds statement, including a term for how many wrong comparisons were made — the multiplicity of alignments tried is part of the calculation, not an afterthought. |
| F2244-7 | S2244-22, -25 | Banburismus does not discover a progression: it scores an alignment the indicators have already predicted to within ±25, needs the current bigram tables, ideally 400 messages a day (300 still feasible), and cuts 336 rotor orders to 3–60. Each match is worth +3.7 half-decibans and each non-match −0.19, with +34 as the working threshold; dummy traffic with a different repeat rate "made Banburismus difficult and sometimes impossible" if not marked up; the first Banburismus menu produced 256 stops and none was correct. |
| F2244-8 | S2244-22 | The cost scales with traffic: 500 signals of 150 letters needed ~75,000 punched cards, and the four-rotor machine would have needed about 7,800 messages a day, "no traffic in an M4 cipher ever approached that figure", so Banburismus never attacked it. |
| F2244-9 | S2244-24 | Turing's "letter subtractor" has period 91×95×99 and its slides are *not* equally frequent (a slide of 25 has three decompositions, a slide of 15 has many), so a crib must be scored by the convolution of the component slides rather than by a uniform prior. |
| F2244-10 | S2244-1, -12, -31 | A "click" is the same cipher/plain pair at two offsets; a menu is a cycle of crib letters; the Bombe's stop test rejects a position when all 26 lamps light; the diagonal board wires row B/G to G/B because the plugboard is an involution. The US Navy menu minimum was two closures and 13–14 links; a Bombe tried 20,280 assumptions a second; in CP terms the Bombe is singleton arc consistency over rotor positions, and a menu with no cycle averages 128 stops against 1–2 for one with two cycles. |
| F2244-11 | S2244-22 | When reciprocity is not available, a "column menu" associates a cipher letter with its assumed plain equivalent at a single fast-rotor position, treating that rotor and the Stecker as a set of non-reciprocal Stecker; this reduced the rotor orders to be tested from 210 to 42, at the cost of weaker rejection. "Einsing" is the traffic version: encipher a four-letter probable word at all 16,900 positions and match; it was right about one time in four. |
| F2244-12 | S2244-11, -31, -34 | Rejewski's A…F are the six per-position permutations, each a product of 13 disjoint transpositions because the reflector makes the machine reciprocal; the cryptanalyst knows the products AD, BE, CF, whose cycle types are conjugation-invariant (the plugboard S appears at both ends and cancels); a product of two fixed-point-free involutions has an even number of cycles of each length, and conversely. The middle-rotor assumption holds with 77% probability and cuts 3!·26⁵ to 3!·26³ = 105,456. |
| F2244-13 | S2244-1, -11, -34 | Recovering the *wiring* was a separate problem and needed extra data: the six-equation set "with three unknown permutations S, N, Q" is not known to be solvable from traffic alone, but becomes solvable with messages from two days of the same drum setting — a pair to be expected "in several hundred days" — and in fact the French key tables supplied S. The day's characteristics identify such pairs but do not guarantee them. Every modern model states the same premise: Antuori's CP model "assumes that the rotors and their order are known". |
| F2244-14 | S2244-31 | With a 12-letter crib over all 17,576 rotor positions, plain CP solves 69% within an hour and singleton arc consistency 99% in about 15 minutes average; every rotor position is still explored, and the whole thing must be repeated for each of the 60 rotor orders. The number of stops and solutions depends sharply on the menu's cycle count, not just its size. |
| F2244-15 | S2244-31, -11, -34 | The Polish ciphertext-only attack needed no crib but did need many messages carrying *known repeated plaintext at known positions* (the doubled indicator, xyzxyz) and it used fixed points of composed permutations ("females"): Zygalski's probability of at least one fixed point is 0.4118, "about a dozen messages" are usually needed, and the method fails if the middle rotor turns over inside the prefix. Lasry's comparison table gives Zygalski's requirement as 55–137 indicators to collect 11 females, against 8–12 indicators for the modern re-derivation, which scores candidate plugboards on the known xyzxyz form and does not need females at all. |
| F2244-16 | S2244-19, -21, -11 | Morris's known-plaintext reconstruction of the M-209 settings works from about 75 characters (partial solutions from 50); the method averages the derived displacement for each pin over the positions where that wheel's pin recurs, discarding positions where the modulo-26 wrap makes the value ambiguous. |
| F2244-17 | S2244-20, -11 | The Bell Labs ciphertext-only attack needs 300–450 words: at 1,750 characters 13% were readable, at 2,250 73% perfect, at 2,500 83%, at 2,750 100%; it segregates each wheel's pins into two classes by an eigenvector and then identifies 64 alphabets of about 32 letters each. Lasry's re-simulation puts the same algorithm at 1,250–1,500 characters, and his own COA at 500–550. |
| F2244-18 | S2244-19, -21 | The M-209's standard in-depth attack subtracts two messages, removes the slide difference, complements, and finishes with probable words; IC is the practical way to *find* depths by superimposing messages at every shift. |
| F2244-19 | S2244-19 | A second M-209 attack needs two messages with the same *plaintext* but different keys: differencing at widths 26, 25, 23, 21, 19 and 17 cancels the wheels one at a time, identical fifth differences prove the plaintexts are equal, and the kick patterns are then reconstructed. It requires that the double-lug effect be absent. |
| F2244-20 | S2244-19, -27, -32, -11 | The M-209 attack ladder: Barker 2,000–4,000 letters, Beker–Piper 2,500, Sullivan 2,500, Lasry 500–550 (2018, about an hour at 750 and 10–20 hours at 500 on a 10-core PC) and about 50 for known plaintext. Pointer: F2134-18. Even SIGABA, unbroken in the war, now falls "in less than 24 hours" on a PC (Lasry 2023, as summarised by the museum; length and crib conditions not stated there). |
| F2244-21 | S2244-30 | The RNN result is a *fixed-configuration* attack: one machine (wheels and rings 2, 14, 8, no plugs) is learned from at least a million plaintext/ciphertext pairs and days of GPU time, to 96–97% character accuracy; keyphrase recovery is demonstrated for Vigenère and autokey, not for Enigma. |
| F2244-22 | S2244-6..-10, -11 | Chaocipher permutes both alphabets after every letter as a function of the letter just enciphered, so "the system does not generate isomorphs": Exhibit 1 is 13,615 characters with 100 repetitions of one sentence and "no readily discernible cyclic repetition". A hit cannot occur at distance < 7 (proved by shortest cycle on 26 states), and observed hits peak at 13 and 26. |
| F2244-23 | S2244-10, -11, -4 | Chaocipher/Solitaire data requirements: single-message known plaintext 50–100 characters; in-depth known plaintext ≥10 (classic) or ≥20 (extended) messages; in-depth ciphertext-only 60–80 or 400–800 messages. The in-depth known-plaintext attack is the sharpest published result for a non-commuting machine: messages "as short as 10 characters each", ten of them, with the scoring weighted 1000/i towards the first n = 10 positions, succeed with 100% probability at a work factor of 10⁵–10⁷ decryptions (200,000/s). Divide and conquer works because the read alphabet is pure gauge and scores the first n = 8 characters (n > 12 does not converge). Solitaire's update is not injective, its adjacent-equality bias is 0.0444 against 1/26, and a 10,000-character comparison separates 444 from 385 repeats. |
| F2244-24 | S2244-26, -28, -29 | Jefferson/Bazeries/M-94: the sender spells the message on one row and sends any other, so a whole 25-letter block uses "one and the same displacement"; the disk sequence is the key and is reused for the whole message, which makes the cipher a periodic substitution of period 25/26. A message set under one disk sequence stays secure only "six hours" to "two or three days", and the device is "not very safe if more than one line of text is encoded with the same order of the wheels". |
| F2244-25 | S2244-29, -36 | "Mechanical cryptographs, by their very nature, can hardly avoid being cyclic in operation, thus causing periodicity to be exhibited in the cryptograms"; superenciphered periodic keys combine by least common multiple (4 and 6 give 12; 17 and 16 give 272). Friedman's diagnosis of the Hebern machine he broke states the general principle: the regularly stepping wheel is one unknown and "the rest of the machine" a constant, and "periodical recurrence of movements is a natural characteristic of all such mechanisms and the predictable factor thus introduced defeats the essential purpose". The Wheatstone cipher is the counter-example: its key depends on "the exact composition of the text to be enciphered". SIGABA is the deliberate design answer — aperiodic stepping from a separate control bank, "5,855 stepping actions … dependent solely on the key", which "precluded all known analytical solutions and prevented 'short-cut' solutions with captured cipher wheels". |

## Which results apply to an 83-label state, and which do not

**(a) Period and key progression from repeats.** Nothing here is a period *test* that can run on
1,027 characters. Kasiski needs P ≪ N; the rotor and wheel periods are 1.7×10⁴ to 10⁸ by construction
(F2244-1); and for an 83-site deck the period would be the order of a permutation on 83 sites, up to
~10⁴⁰. Turing separates the two problems and calls period-finding "not so elementary" (F2244-4), and
Friedman's own phase-1 method needs a message longer than the hypothesised period (F2244-2, -3).

What the literature does offer is a *verification* statistic for a predicted progression. Banburismus
scores an alignment already predicted to within ±25 by the indicator procedure (F2244-7); the M-209
depth search is the discovering version, superimposing every message at every shift and testing by IC
(F2244-18), which works because the overlaps are hundreds of characters and the in-depth repeat rate
is 1/17 against 1/26. Kullback's averaging variant is the one route that does not need long repeats at
all: with many column pairs the chi test's variance falls as 1/R even when each column has only a few
letters (F2244-2), which is the only published period search whose data profile resembles the Eyes'.
Friedman's phase 2 is the exact structural analogue of the windows *when the key cycle is shared*:
"all the messages pass through the same cycle; different messages merely begin at different points in
the cycle", and the relative offsets are read off pairwise coincidence peaks (F2244-3). The Eyes'
windows are the same relation — same text at the same positions, state differing by a constant
relabelling — and the record has already done the alignment.

The difference matters. The M-209 same-plaintext attack detects equal plaintext by cancelling an
*additive* key and reading an identical difference pattern (F2244-19). With non-commuting per-position
maps there is nothing to subtract, and two messages with the same plaintext but different states look
exactly like two messages with different plaintexts. So the Eyes' windows can only be found by the
fixed-relabelling criterion the record already uses, and cannot be found by differencing.

**(b) State and wiring recovery with a crib.** Every published recovery needs the wiring, and every
*efficient* one needs a conjugation. Enigma: each per-position map is a product of 13 disjoint
transpositions (reciprocity), all are conjugate by one plugboard, so the products AD, BE, CF have a
cycle type independent of the plugboard (F2244-12); remove conjugacy and the invariant vanishes,
remove reciprocity and the two-involution theorem does not apply. The Bombe then needs two closures
and 13–14 links (F2244-10), and the modern CP version needs the rotor order known and a 12-letter
crib, and still explores all 17,576 positions per order (F2244-14). Wiring recovery was separate and
needed either captured key tables or the expectation of a same-setting day pair within several
hundred days (F2244-13). Hagelin: Morris's known-plaintext method needs 75 characters and works only
because the key is a *sum* of per-wheel contributions that can be cut at each wheel period
(F2244-16); the ciphertext-only attack needs 300–450 words of one message and a language model,
because it clusters pin distributions rather than solving for a permutation (F2244-17).

The Polish method is the closest structural analogue to the Eyes' situation: no crib, many messages,
and *known repeated plaintext at known positions* supplied by the doubled indicator (F2244-15). That
is what the eighteen windows supply. It is tractable because the state space is 26³ = 17,576 positions
and 41% of them admit a fixed point; the Eyes' is 83! with no such enumeration. Antuori's "path
consistency" framing makes the same point: the sheets work because there are three variables of 26
values each. The Chaocipher in-depth attack shows the other end of the trade: a non-commuting,
state-dependent machine *is* solvable from very short messages — ten messages of ten characters — but
only with a known plaintext for those first ten characters and a weighted first-n score (F2244-23).
That is the most favourable published data profile for a machine of the Eyes' shape, and it still
presupposes the one thing the Eyes do not supply.

**(c) Invariants when the maps do not commute.** Three survive, and two do not.
Survivors. First, the read side is a gauge: holding the driver fixed and letting the naming float
changes the putative plaintext by a substitution, which is why the Chaocipher attacks score partial IC
over the first eight characters (F2244-23). Second, the equality *pattern* of a passage is invariant:
for a general state machine, two aligned texts with the same plaintext satisfy
ct_B[i] = A_i^B (A_i^A)⁻¹ (ct_A[i]), and a *constant* relabelling exists exactly when the two sequences
of per-position maps differ by one fixed conjugation — the literature's "same key" condition
(F2244-5). Third, Turing's odds machinery needs only the probability that two aligned positions agree,
β = Σp² for a right fit and 1/A for a wrong one, so it transfers to any alphabet size and to
pattern-based agreement (F2244-5, -6).

Casualties. Rejewski's cycle structure is an invariant *of a conjugacy class* (F2244-12); the record's
fact 13 (a common additive chart would force commuting maps) is the statement that no such class
exists for the Eyes, so the product/cycle method has nothing to compute on. Worse, the premise fails
outright: A…F are products of *disjoint transpositions*, and a transposition covers two points, so
such a permutation has even degree — on 83 labels it must have at least one fixed point and cannot be
all transpositions. The method is therefore not merely inapplicable but undefined at odd degree. The
Bombe's diagonal board needs an involution; on 83 labels no fixed-point-free involution exists, so the
reciprocity shortcut is unavailable, and the only published adaptation, the non-reciprocal "column
menu", needs a known plaintext/cipher pair and buys weaker rejection (F2244-11). The
Hagelin/Jefferson invariants are additive or commuting by construction (F2244-17, -24, -25), and the
M-209's odd/even attack in particular needs a non-trivial homomorphism to Z/2, which a prime 83 does
not have.

Even in the commuting case the recovered object is a gauge class, not a key. Rejewski's own count for
26 letters is 2¹³·13! = 51,011,754,393,600 solutions of G = T⁻¹HT (F2244-34); the wiring is recovered
only up to that conjugation, and the extra data that fixes it is exactly the plugboard tables. This is
the published form of the record's 83!-style free-slot situation, and it is why the owner's amended
gate compares plaintexts modulo re-encryption rather than keys. Shannon supplies the criterion for
when a claimed reading should be believed at all: "if a proposed system and key solves a cryptogram
for a length of material considerably greater than the unicity distance the solution is trustworthy.
If the material is of the same order or shorter than the unicity distance the solution is highly
suspicious", and by design a system can "line up" the language's redundancy with the grain of the key
so that "the consistency conditions are automatically satisfied" and the equivocation never reaches
zero (F2244-33, -2). The record's thousands of ciphertext-equivalent plaintexts are that phenomenon,
not a defect of the search.

A further consequence, stated as inference rather than as a source claim: because a state-dependent
move like Chaocipher's destroys fixed relabellings (F2244-22), the *existence* of the eighteen
relabellings is itself a constraint on the Eyes' step. Within a window the relative map between any
two bodies must be constant, which happens automatically for a fixed step (a shared shuffle) and
generically fails for a plaintext-driven or state-dependent step of the Wheatstone/Chaocipher kind
(F2244-25). So the windows are evidence for a step that is fixed, at least locally, and against the
"key depends on the text" family — not evidence about the plaintext.

**(d) Data and length budgets.** Published thresholds: Kasiski 4–6 rows; ~600 letters of in-depth
material (Chaocipher classic ciphertext-only); 50–100 known characters (Chaocipher single message);
10–20 messages × 8–10 characters (in-depth state recovery); 50–75 characters (M-209 known plaintext);
500–550 (Lasry 2018) to 1,250–1,500 (Reeds 1978, re-simulated) characters (M-209 ciphertext-only);
250–647 letters (Enigma ciphertext-only); a dozen messages × 6 characters (Polish sheets); 10,000
characters (Solitaire repeat distinguisher); a million plaintext/ciphertext pairs (RNN).

The length threshold is not a single number, because it depends on the scoring function. Reeds's
"extended unicity distance" replaces the language redundancy D by the redundancy of the statistic the
attack actually uses: for the M-209, Shannon's unicity is about 50, the monogram-based figure is 491,
and the IC-based figure is 1,210 — and Lasry's COA, which uses monograms, succeeds at 500–550. This
is the most useful transferable result in the whole reading. For the Eyes, with the record's ≤767
effective key bits, the Shannon-style threshold at an English redundancy of 1.5–3.5 bits/letter is
N ≈ 220–510 characters, comfortably below 1,027; at the IC redundancy of 0.357 the same key space
would need ~2,150 characters, well above 1,027. So the text is long enough for a high-order language
attack and too short for a coincidence-only one, which is consistent with the record's IC-based
screens all failing.

Two further thresholds from the same literature cut the same way. Kullback's worked example is a
~300-letter message with 40–50 alphabets, six or five letters per alphabet, and the averaged phi test
distinguishes the true alphabet count from the alternatives (F2244-35) — so a period/alphabet-count
test at the Eyes' scale (about twelve letters per label at p = 83, six at p = 170) is inside the
published method's demonstrated regime, which is a sharper result than "too short". Kullback's charts
then decide a *column match* at 20 letters against 30 with 8% false-positive and 21% false-negative,
and Zygalski's requirement of 55–137 indicators to collect eleven females against 8–12 for a modern
scoring attack (F2244-15) shows how much a better statistic buys. The Eyes' scheduled columns hold two
or three letters, not twenty, and their eighteen windows are fixed in number, not extendable by
collecting more traffic.

A second arithmetic comparison: at 83 labels the per-position evidence is *stronger* than Enigma's,
not weaker. A wrong alignment agrees with probability 1/83 = 0.01205; a right one with β = Σp² ≈ 0.062
using Turing's own 1,000-letter count, a factor of 5.16 or 0.712 bans (14.25 half-decibans) per
position, against Enigma's 26/17 = 3.69 half-decibans. Over a 25-character window that is ~18 bans.
The Eyes are hard not because the signal per position is weak, but because the relabelling is free (so
the event is pattern agreement, not label agreement) and because the state space is 83!, not 26³.

One last calibration of what "known wiring" buys. SIGABA's design note puts the residual cost, with
the rotors captured and every wiring known, at 10!·2¹⁰ rotor placements and "2^48.4 trial decryptions
to get the rotors in the right order" (S2244-36) — small by the Eyes' standard and still enough that
the machine was never broken in the war. The Eyes' own estimate is ≤767 effective bits, so brute force
is not the obstacle for them either; the obstacle is that no published attack starts without either the
wiring or a crib.

## Ideas

None run. Each names a prediction about the published glyphs and a rough cost. I2244-1..-5 are from
the first sitting; I2244-6..-9 are new.

| ID | Idea | Prediction (on the published glyphs) | Cost |
| --- | --- | --- | --- |
| I2244-1 | In-depth, first-*n* divide-and-conquer with the deck side fixed and naming as gauge, scored by partial IC on the first 8–12 characters of the nine bodies, as F2244-23 does for Chaocipher. | Under a correct driver hypothesis the nine opening segments score above a matched renaming-shuffled null; under a wrong driver they are related by a *fixed* renaming rather than agreeing in language. Separation at n = 8–10, failure at n > 12. | 2–3 h |
| I2244-2 | Return-distance ("hit") profile with 83 labels: build the juxtaposition-distance transition table for candidate per-letter moves on 83 sites and compute the minimum return distance by shortest cycle, as S2244-8 does for 26. | Families that forbid adjacent equal outputs have minimum return distance ≥ 2; if the window pairs sit below the computed minimum for every candidate family, the family is wrong. The observed minimum should scale to tens, not 2–6. | 1–2 h |
| I2244-3 | Menu-rejection analogue: build the correspondence graph of the 246 aligned pairs, count closed loops of length 3–6, and compute how many 83-label state hypotheses a loop rejects (F2244-10, -11). | With few closed loops the rejection is weak; the surviving set should stay above 10², so a Bombe-style search cannot converge. F2244-14 gives the benchmark: an acyclic 12-letter menu leaves 128 stops, a two-cycle menu 1–2. | 1 h |
| I2244-4 | Bound the crib a cylinder model needs: with 83 labels a single "row" must be 83 characters to determine a disk, longer than any body (F2244-24). | Any cylinder/row model must place an 83-character crib inside one body; the longest body is 136, so at most one body can support it and the model fails the all-nine requirement. | 45 min |
| I2244-5 | Repeat-bias existence test: the Eyes forbid adjacent equal outputs, so the Solitaire/Chaocipher near-identity bias is unavailable; check whether the pair-distance distribution is consistent with a pure state-machine null. | Distances indistinguishable from a no-near-identity null; an excess at short distances would contradict the no-double mechanism. | 1 h |
| I2244-6 | **Turing odds on the fit, transferred to 83 labels and to pattern matching.** Score every pair of bodies at every offset by the repetition-figure odds of F2244-5/-6, with the agreement event being "the two positions fall in the same block of the equality partition" rather than "the same label", and with the wrong-comparison term of F2244-6 carrying the multiplicity of pairs × offsets. | If the eighteen windows are an isolated phenomenon, the score distribution shows a clean gap and no near-miss bump. If it shows a bump of near-misses above the calibrated null, the exact-match threshold has been hiding candidate windows and the density claim of 2240 weakens. | 2–3 h |
| I2244-7 | **Polish-sheet analogue on the windows.** Treat the eighteen windows as messages with known repeated text at known positions; for each candidate relative shift d between two windows, count the aligned pairs consistent under the observed relabelling and compare to the 1/83 null, then enumerate surviving d and check whether the 18 windows admit a single consistent shift set, as Friedman's phase 2 chains the day's messages. | If the progression is a fixed shift, the surviving set per window pair is small and the shifts compose into one cycle; if the per-letter maps are position-dependent, the surviving set stays large and the shifts do not compose. | 1–2 h |
| I2244-8 | **State-prior correction.** The deck update is not injective (F2244-23) and Turing's slides are not equally likely (F2244-9); count preimages of the update after k steps and use the resulting distribution as the prior in crib scoring instead of a uniform prior. | The state distribution after k steps is strongly non-uniform, so whole-key scores shift by many bans and a uniform-prior scorer systematically overrates low-preimage hypotheses. | 2 h |
| I2244-9 | **Scoring-function threshold audit.** Compute Reeds's extended unicity distance for the Eyes at 83 labels for three scoring functions (monogram IC, trigram, word-level), using the record's ≤767 bits as H(K), and check which of the record's failed screens were below their own threshold. | IC-based screens should sit below threshold at 1,027 characters (≈2,150 needed), trigram and word-level screens above it (≈220–510); if so, the record's IC failures carry no information about the cipher, and only the language-model screens do. | 1–2 h |
| I2244-10 | **Alphabet-splitting with the shared openings as the first split.** After the 9–17-character opening relabelling is fixed, double the alphabet with that bit and re-run the discrimination among ambiguous alignments, as Reeds's sixteen-fold splitting does after each wheel (F2244-17). | The ambiguous alignments should shrink by roughly the factor the first split's separation implies (a few-fold); a split that does not help would mean the openings are not the informative part. | 2 h |
| I2244-11 | **Kullback period scan at 83 labels.** Run the chi/cross-product period test over every p from 2 to ~170 (so each column keeps ≥6 letters), with the null calibrated at 1/83 rather than 1/26, and with the row-pair averaging and exact variance Npq/R that Kullback gives (F2244-2, -35). Report a z-score per p rather than a p-value, so the multiple-comparison structure is explicit. | No p should stand out beyond the calibrated null, since the deck's period is astronomically long; if some p does, the step is shorter than believed. The test also quantifies how weak the "no short period" statement is at 1,027 characters, which the record's K=1..10 mask screens did not. | 1–2 h |

## Found, not read

Collected but not read; these are **not** counted as sources.

- **Morris 1978**, *The Hagelin Cipher Machine (M-209): Reconstruction of the Internal Settings*,
  Cryptologia 2(3):267–289. Publisher page is abstract-only; the abstract gives the 75/50-character
  figures. Method detail comes from S2244-21, S2244-19 and S2244-11 §7.3.2.1.
- **Sullivan 2002**, *Cryptanalysis of Hagelin Machine Pin Wheels*, Cryptologia 26(4):257–273.
  Tandfonline returns 403 to this client. Summarised through S2244-19 and S2244-11, including the
  criticism that its recovered text had IC 0.045, closer to random (0.0385) than to English (0.0738).
- **Lasry 2023**, *Cryptanalysis of SIGABA*, Cryptologia. Paywalled; the only figure used here is the
  museum's "<24 hours on a high-end PC" (S2244-32).
- **Reeds et al. 2024**, neural known-plaintext attack on the M-209 (University of Tartu, AERE
  Perennius). DSpace timed out twice on 2026-12-02; not read.
- **Kruh 1980**, *The Evolution of Secret Devices* (TAC paper, cryptomuseum copy). The PDF is a scan
  with no text layer; not OCR'd.
- **NSA, *The Cryptographic Mathematics of Enigma***. `nsa.gov` returns 403 to this client for the
  PDF path; not retried through a mirror.
- **Davies 1999**, *The Bombe — A Remarkable Logic Machine*, Cryptologia 23(2). No public copy found;
  Bombe mechanics above come from S2244-1, S2244-12 and S2244-31.
- **Kruh 1981**, *The Genesis of the Jefferson/Bazeries Cipher Device*: only the first page visible;
  the cylinder facts come from S2244-26, S2244-28, S2244-29 and F2134-14.

## Clock and effort

| Stamp (UTC) | Event |
| --- | --- |
| 05:05:21 | first sitting starts; Stage 0 greps begin |
| 05:16:09 | Stage 0 index assembled |
| 05:21:54 | first source batch fetched and read |
| 05:24–05:28 | second batch read; first sitting ends 05:28:24 |
| 05:29:59 | continuation begins; reads the existing note, receipts and git log |
| 05:30–05:33 | M-209 block: Derks 2025, Reeds 1978 (archive copy), Bouchaud page |
| 05:33–05:36 | Banburismus block: Erskine 2008, Grime lecture notes |
| 05:36–05:39 | Turing's two released papers |
| 05:39–05:42 | Jefferson, M-94, M-209 museum pages; Friedman A64691; Greydanus; Antuori; SIGABA; Shannon |
| 05:42–05:50 | Rejewski 1980, Friedman IC Part II, Lasry ch. 3 §3.2.6 and ch. 7, ch. 10 |
| 05:50–06:06 | remaining sections: Derks §5, Erskine pp. 203–204, Bouchaud indicator pages, Lasry §8.5/§10.6–10.7, Kullback §§18–26, the SIGABA paper, Shannon §§16–17/20 |
| 06:06 | reading stops; note, receipts, checks and commit follow |

Reading: about **23 minutes** in the first sitting and about **37 minutes** in the continuation,
**~61 minutes** by the `date -u` samples. That is well short of the 110-minute floor, and I did not
idle to make it up: the sections of the accessible literature that bear on this question were all read
by 06:06, and the rest of each volume treats other ciphers; the remaining named items are paywalled,
image-only or unreachable, and are listed under "Found, not read". The first sitting's shortfall came
partly from fetch failures; this one comes from saturation. The shortfall is recorded rather than
padded, as the step's own rule requires. Writing and correction: about 40 minutes across both
sittings.

Nothing was run on the Eyes: no statistic, no solver, no simulation, no fit, no glyph work, no family
narrowing. The only computation was arithmetic on published constants (Σp² = 0.0621 from Turing's
1,000-letter count, 1/83, 26/17, 767/D, 83!), reported as arithmetic in the text. No file outside this
repository was written; no login, download needing a login, install, contact or external post
occurred. `notes/IDEAS.md`, `notes/GATHER_SHORTLIST.md`, `README.md`, the research map and lanes
2242/2243's pending files were not edited.
