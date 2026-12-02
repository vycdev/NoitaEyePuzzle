# Gather 2269 — Ciphers on a small alphabet: format-preserving encryption and the shuffle constructions

Lane 2, gathering only, 2026-12-02/03. **Nothing was run**: no test, script, score, simulation,
fit, family narrowing, key or search over any cipher, and nothing at all was done to the eye files.
No eye input file was opened, hashed or searched. Every statement below comes from a page that was
read; the one formula that could be evaluated at a small domain is written and left unevaluated.

Start `date -u` **2026-12-02 22:08:43 UTC**; the clock samples are in the receipts. Downloads under
ignored `generated/gather_2269/`; compact receipts under
[`results/gather_2269_20261203/`](../../results/gather_2269_20261203/). Reading and writing minutes,
measured separately, are in [Time](#time).

**Counts:** 14 source rows (12 paper or standard bodies and 2 slide decks standing in for papers
this client could not open), 26 information items, 5 unrun ideas. Papers met but not read are
listed under [Found, not read](#found-not-read).

## Answer in short (five lines)

1. A format-preserving cipher is a *deterministic permutation of one whole formatted domain*: it
   encrypts a string of n symbols to another string of n symbols, and "the ciphertext has the same
   format" is its only defining property (F2269-26). It is defined for a domain of a few
   dozen points only in the degenerate sense that the definition lets the domain be any finite set
   (F2269-26); the standards do not approve such a domain, and their current floor is a million
   points (F2269-3).
2. The floor is not arbitrary. The 2016 standard required only that the domain exceed 100 "in order
   to preclude a generic meet-in-the-middle attack on the Feistel structure", while recommending a
   million against guessing; the 2019/2025 revision made a million a requirement and deleted the
   eight-round FF3 mode outright after published attacks (F2269-1, F2269-3). The stated
   reason is that on a small domain "the attacker may plausibly compromise a significant fraction of
   the domain" (F2269-4).
3. Every construction that provably works on an arbitrary finite domain costs either *linear time
   and space* — the prefix cipher materialises a table with one entry per point (F2269-6) — or
   *hundreds to thousands of rounds*: swap-or-not needs "r = 6 lg N rounds" before its bound is good
   (F2269-12); the sometimes-recurse cipher reaches full security in O(lg N) expected rounds but its
   own slide table spends 544 expected rounds on a six-digit domain (F2269-14); the Thorp shuffle
   cannot reach N queries at all, only N^(1−1/r) (F2269-11). There is no cheap middle: the 2002
   paper's open problem is precisely that "known bounds are not nearly so strong" for
   intermediate-sized domains (F2269-9).
4. Small domains are not merely inefficient, they are attacked. A four-round Feistel's *entire round
   tables* are reconstructed from about N^(3/2)(N/2)^(1/6) known plaintexts in O(N^3) time, and FF3
   was totally broken with O(N^(11/6)) chosen plaintexts using two tweaks (F2269-15, F2269-16); the later
   linear attack has data cost Õ(N^(r/2−1.5)) and still reaches "quite close to the required" NIST
   floor (F2269-17), because a random round function on a small group has linear correlation of
   typical size 1/√|G| (F2269-18).
5. For the leading family — each hidden letter applies its own move to a deck of 83 cards — the
   literature says two things. A *fixed-tweak* per-symbol cipher is a single permutation of the
   alphabet, so equal plaintext symbols stay equal and any repeated ciphertext window is a repeated
   plaintext window (F2269-26, F2269-23); and a *per-position tweak* removes that leak only by making
   the effective domain (tweak × plaintext) large, which is exactly the setting the FF3/FF3-1 attacks
   exploit through the tweak schedule (F2269-18, F2269-23). Neither reading supports "flat label
   counts and no adjacent repeats" as a consequence of any proved small-domain cipher: those are
   properties of the deck mechanics, not of the cipher theory, and no standard construction covers a
   domain this small.

## Stage 0 — duplicate screen (passed)

What a new body had to add: not another name in a cipher taxonomy, but the *content* of the
format-preserving standard, its domain rule, its definitions, its proofs and its attacks. Searched
`notes/IDEAS.md`, `notes/EYE_FACTS.md`, `notes/DEV_STATEMENTS.md`, `notes/GATHER_SHORTLIST.md` and
every `notes/gather/*.md` for `format-preserving`, `small domain`, `finite domain`, `Feistel`,
`swap-or-not`, `shuffle cipher`, `cycle-walking`, `tweakable`, `pseudorandom permutation`,
`arbitrary finite domain`, `small-domain`, `prefix cipher` and `Thorp`. Hits per term: 2, 8, 26, 12,
7, 2, 1, 0, 0, 0, 7, 2, 1. The zero terms are the tell: no body in the record defines a tweakable
cipher or a pseudorandom permutation, and only one note mentions cycle-walking, in a trial list.

| Body or claim | Already held by | Status for this step |
|---|---|---|
| Card-shuffle *mixing times*: Thorp 1965, Bayer–Diaconis, Bernstein–Nestoridi, cutoff for random-to-random and deterministic scans | S2236-1…-48, F2236-24, -49, -62 | **different question**: how fast a shuffle mixes, not what a cipher on [N] is or what it proves. Re-read only for the Thorp name; no source re-credited |
| "few-round swap-or-not" and 14 shuffle families ruled out empirically | S2233-4, -57 (F2233-10) | an *empirical exclusion* of named families, citing no construction or bound; not a reading of the literature |
| One-round word-keyed swap-or-not action bank (Tier 1, NOTHING) | `notes/SWAP_OR_NOT_LITERAL_20261016.md` (cited there) | an *application* that cites the HMR arXiv page; the paper's security result, its round count and its domain generality were never read |
| FEISTEL83 taxonomy row, "barely touched"; 4-round 4+3-bit cycle-walked trial | `notes/FAMDIV_20261106.md` row 73, `RAPID_FIRE_MARATHON_20261025.md` item 18 | checklists and trials with no source body and no standard; nothing on domain floors or proofs |
| Feistel as a way to build huge quasigroups | S2246-30, -34 | a different construction question (quasigroup isotopy) |
| Forms, shorthand, progressive alphabets, permutation polynomials, rotors | GATHER_2266, 2263, 2255, 2257, 2243, 2244 | none treats a cipher on a small finite domain, a tweak, or a shuffle cipher |

New corner: the FPE standard and its revision history; the definitions (PRP, strong PRP, tweakable);
the three arbitrary-domain constructions with their proofs and open problem; the four shuffle ciphers
(Thorp, swap-or-not, sometimes-recurse, mix-and-cut as cited); and the attack line that forced NIST to
raise the floor and delete a mode. Nothing in the record holds any of these bodies.

## Stage 1 — the standard (S2269-1, -2, -3)

**The shape, in plain words.** FF1 (the surviving method) takes a numeral string over an alphabet
of size `radix`, splits it into a left and a right half, and runs ten Feistel rounds. In each round
the *right* half, the tweak, the length and the round number are fed to a PRF built from AES; the
PRF's output number is added to the left half modulo `radix` raised to the length of the left half;
the halves then swap. Decryption runs the same rounds backwards, subtracting instead of adding.
Nothing about this is specific to decimal digits: the alphabet can be any `radix` from 2 to 2^16,
and the format is preserved because every operation is a permutation of the same numeral string.
FF3, now removed, was the same idea with eight rounds and a 64-bit tweak; FF3-1 (2019 draft only)
used eight rounds and a 56-bit tweak (F2269-2, F2269-3).

**The domain requirement.** The 2016 publication requires `radix^minlen ≥ 100` for both modes and
explains why in Appendix A: the floor exists "in order to preclude a generic meet-in-the-middle
attack on the Feistel structure", and the same appendix says that to limit guessing "the value
radix^minlen should generally be at least one million", calling that "suggested rather than
required" (F2269-1). The FFX design document derives the same number: with eight rounds,
`radix^n ≥ 100` is exactly what makes Patarin's meet-in-the-middle attack cost at least 2^128, so
the 2016 floor of one hundred points was a *round-count artefact*, not a claim that a hundred-point
domain is safe (F2269-19).

**The revision.** The 2019 initial public draft replaced FF3 by FF3-1 and made a million the
requirement, saying the floor was "raised from one hundred in the original publication to one
million in Rev. 1" (F2269-3). The February 2025 second public draft keeps only FF1 and states the
reason in one footnote: "the attacker may plausibly compromise a significant fraction of the
domain" (F2269-4). The current draft is a draft: NIST's final Rev. 1 has not been published, and
the 2019 ipd was formally withdrawn on 3 February 2025.

**Caveats the standard itself states.** Security is only strong-PRP security; the number of rounds,
the imbalance and the adversary's number of plaintext/ciphertext pairs all enter the quantitative
claim; and tweaks must change per instance or equal plaintexts give equal ciphertexts (F2269-23).

## Stage 2 — the definition (S2269-4; the BRR paper refused)

The Bellare–Ristenpart–Rogaway–Stegers paper (SAC 2009, ePrint 2009/251) could not be opened by
this client: ePrint answered every request with HTTP 403 and a Cloudflare "Enable JavaScript and
cookies" page (see [Found, not read](#found-not-read)). The definition was therefore read in one
author's later survey, Rogaway's *Synopsis of Format-Preserving Encryption* (2010), which restates the
BRR definition and says so: "Some of this section is taken from Bellare, Ristenpart, Rogaway, and
Stegers".

**The definition in my own words.** An FPE scheme is a deterministic map
`E: K × N × T × X → X ∪ {⊥}`. `K` is the key space, `N` the format space (which fixes the allowed
lengths and alphabet), `T` the tweak space, and `X` the domain of formatted strings. For every key,
format and tweak, `E` restricted to that format slice must be a permutation of the slice, with an
inverse decryption map; it is deterministic (no randomness, no state) and length-preserving.
"Format-preserving" therefore adds three things over ordinary encryption: the ciphertext lies in
exactly the same set of formatted strings as the plaintext, the map is a permutation of that set
(so decryption is possible and no two plaintexts collide), and there is no ciphertext expansion.
Security is the conventional PRP notion — an adversary with the key cannot distinguish the
permutation from a uniformly random permutation of the slice — and its strong (chosen-ciphertext)
version, with the tweak naming an independent instance.

**The taxonomy and its warning.** The synopsis separates *tiny-space* FPE (domain small enough that
spending O(N) time and space is acceptable — it prints N ≤ 2^10 as "just illustrative"),
*small-space* (up to 2^128 points, the FFX/FF1 setting) and *large-space* (wide-block encryption).
Its warning is the one that matters here: "on tiny domains, small-space schemes will typically have
worse or effectively absent provable-security guarantees (although no known attacks)"
(F2269-5). It also observes that a Knuth shuffle is not oblivious and so only works for tiny-space
FPE, while the Thorp and recursive-merge shuffles are oblivious (F2269-10).

## Stage 3 — arbitrary finite domains (S2269-5)

Black and Rogaway (CT-RSA 2002) fix the exact question: build a cipher on `[0, k−1]` from a block
cipher whose domain is a power of two. Three methods, each with what it assumes and proves:

1. **Prefix cipher.** Encipher all k points with the block cipher, rank the outputs, and use the
   ranking as the table. It assumes only a PRP, is a uniform random permutation if the block cipher
   is ideal, and costs O(k) time and space: "this method is practical only for small values of k",
   and it leaves "a table of sensitive data which must be stored somewhere" (F2269-6).
2. **Cycle-walking.** Encipher with a block cipher on the next power of two, and if the output is
   out of range, encipher again until it lands in range. Theorem 1: the result "is a uniform random
   permutation on M" — no security is lost — and the expected number of calls is at most two
   (F2269-7).
3. **Generalized Feistel `Fe[r,a,b]`.** Write the number in mixed radix `a × b ≥ k`, run r Feistel
   rounds with modular addition, and cycle-walk if the result leaves `[0,k−1]`. The three-round
   bound is `(q+Δ)²/2^{n+1}·(⌈2^n/a⌉+⌈2^n/b⌉)`, with `Δ = ab − k` (F2269-8).

The paper's open problem is the sentence that matters for a domain of a few dozen points: "we have
not provided any construction which works well (and provably so) for intermediate-sized values of k
… Known bounds are not nearly so strong" (F2269-9). It also gives the one-off trick for extending
a domain by a single point, and warns that repeated use degrades the bound quickly.

## Stage 4 — the card-shuffle line (S2269-6, -7, -8)

**The correspondence.** A shuffle of a deck of N cards *is* a cipher on N points: put a card at each
position, shuffle, and read off where the card from position x landed; that position is the
ciphertext, and the randomness of the shuffle is the key. For this to be a feasible cipher the
shuffle must be *oblivious* — one can follow one card without tracking the others — which the
ordinary riffle shuffle is not, and the Thorp shuffle and swap-or-not are (F2269-10).

**Thorp shuffle (Morris–Rogaway–Stegers 2009).** Pair position x with x + N/2, flip a coin per pair,
and drop the pair left-then-right or right-then-left; repeat. The paper proves that the Thorp
shuffle "on N cards mixes any N^{1−1/r} of them in O(r lg N) steps", so 2r passes give non-adaptive
security to about N^{1−1/r} queries and 4r passes give CCA security to 2^{n(1−1/r)}; it never
reaches N, and an appendix gives a matching lower bound, `r = 2^{θ+1}` rounds for
`q = 2^{θ+n/2}` queries (F2269-11).

**Swap-or-not (Hoang–Morris–Rogaway 2012/2014).** Generalize the pairing to any abelian group:
`X' = K_i − X` in `[N]`, and swap X with its partner iff a Boolean round function on the pair says
so. This works for *any* N, not just powers of two, and needs no cycle-walking. Theorem 5:
`Adv ≤ 4N^{3/2}/(r+2)·((q+N)/2N)^{r/2+1}`. "Roughly said, you need r = 6 lg N rounds of
swap-or-not to start to see a good bound on CCA-security"; the paper calls it "the best bounds
known for a practical scheme for enciphering credit-card numbers", and leaves it a conjecture that
it is secure for all N queries (F2269-12, F2269-13). Its proof assumes ideal round functions: the
proceedings version's inner-product instantiation was pointed out to be linear and "trivially
breakable".

**Sometimes-recurse (Morris–Rogaway 2014).** Lightly shuffle the deck with swap-or-not, cut it, and
recurse on one half. This reaches full security against an adversary asking all N plaintexts in
Θ(lg N) *expected* rounds; the slides' table gives, for a six-digit domain, 544 expected rounds
(fixed split), 5168 worst and 272 best, and states the open problem of O(lg N) *worst-case* time
(F2269-14). The mix-and-cut shuffle is the same family; its paper was not reached.

## Stage 5 — attacks, and the references they point to (S2269-9, -10, -13, -14)

**Two total breaks.** Durak and Vaudenay (CRYPTO 2017) break FF3 with a slide attack using only two
tweaks: O(N^{11/6}) chosen plaintexts and O(N^5) time, tested for N ≤ 2^9, reducing FF3 to a
four-round Feistel; their generic four-round attack reconstructs the *entire* round-function tables
from N^{3/2}(N/2)^{1/6} known plaintexts in O(N^3) time, and they note that "FF1 with N = 7 and FF3
with 7 ≤ N ≤ 10 do not offer a 128-bit security" (F2269-15, F2269-16). Beyne (CRYPTO 2021) then
breaks FF3-1 itself by linear cryptanalysis over Z/NZ: data cost Õ(N^{r/2−1.5}), and FF3-1 at
N = 10^3 is distinguished with 2^23 queries; his left-half recovery reaches N < 2^12, "quite close
to the required N ≥ 10^3" (F2269-17). The mechanism is the tweak: treating the tweak as part of the
input gives a large effective domain, and a random round function on a small group has linear
correlation of typical size 1/√|G| (F2269-18).

**What the attacks do to the theory.** NIST's response was not to repair the small domain but to
forbid it (F2269-3). The Feistel-based FPE literature itself is explicit that "practical FPE schemes
F are mostly Feistel-based, and Feistel … notoriously lacks tight analyses showing prp security for
small domains and number of rounds" (F2269-20). The generalized-Feistel paper proves that numeric
Feistel `Feistel♯[M,N]` is CCA-secure to nearly N queries with `r(6⌈log_M N⌉+4)` rounds, and says
of the `2^{n(1−ε)}` bound that "this may be a disappointing bound when n is small" (F2269-21).

**Two structural facts worth keeping.** A balanced Feistel is a composition of an even number of
transpositions at each round, so the permutation it defines is always even; with N or N−1 queries
that is a trivial distinguisher, which is why the FFX security definition stops at N−2 queries
(F2269-22). A tweakable cipher is a family of independent permutations indexed by the tweak, and
"The tweak is not intended to provide additional uncertainty" (F2269-23); constructions built from
a block cipher by masking are secure only to the birthday bound, q ≪ 2^{n/2}.

## Found, not read

- **M. Bellare, T. Ristenpart, P. Rogaway, T. Stegers, *Format-Preserving Encryption*, SAC 2009,
  ePrint 2009/251** (<https://eprint.iacr.org/2009/251>): the ePrint PDF answered HTTP 403 and a
  Cloudflare JavaScript page on every attempt; the Springer version is not open. Its abstract and
  the definition were read only in the authors' 2010 synopsis (S2269-4) and in the search client's
  rendering; neither is counted as a source row or an item. This is the one gap in Stage 2.
- **V. T. Hoang, S. Tessaro, N. Trieu, *The Curse of Small Domains: New Attacks on
  Format-Preserving Encryption*, CRYPTO 2018** (<https://eprint.iacr.org/2018/556>): ePrint 403;
  the Springer chapter served a 3,038-byte client-challenge HTML instead of the PDF. Its abstract
  (read on the publisher's page) says its Feistel attacks "become feasible on small domains, e.g.,
  8 bits, for suggested round numbers"; not counted.
- **B. Morris, P. Rogaway, *Sometimes-Recurse Shuffle*, EUROCRYPT 2014** (ePrint 2013/560): ePrint
  403; the authors' page links only to ePrint. The EUROCRYPT slides were read instead (S2269-8).
- **F. B. Durak, S. Vaudenay, CRYPTO 2017 paper**: ePrint 403 and EPFL Infoscience 405; the RWC 2018
  slides were read instead (S2269-9).
- **P. Rogaway, *The Mix-and-Cut Shuffle*, CRYPTO 2015**: not on the author's papers index and not
  found on arXiv; no fetch attempted beyond those two places.
- **M. Bellare, V. T. Hoang, S. Tessaro, *Message-recovery attacks on Feistel-based FPE*, CCS 2016**:
  ePrint 403; the `acmccs.github.io` mirror returned 404.
- **J. Patarin, *Generic attacks on Feistel schemes*, ePrint 2008/036**: no accessible copy found;
  read only through its summarised complexities in S2269-9 and S2269-10.

## Skimmed, not counted

- The NIST CSRC landing pages for the Rev.1 drafts (used only to find the PDF links).
- Crossref and OpenAlex lookups (used only to resolve the fourteen GATHER_2266 identifiers).
- The publisher abstract pages of the two refused papers (abstract only, no body).

## Sources (S2269-n)

| Row | Document and link | Parts read | Extent | Date |
|---|---|---|---|---|
| S2269-1 | Morris Dworkin, *Recommendation for Block Cipher Modes of Operation: Methods for Format-Preserving Encryption*, NIST SP 800-38G, March 2016 (with 2016 update): <https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-38G.pdf> | §1–2 (purpose, FF2 removal), §4.5 (Feistel), §5.1–5.2 (FF1 and FF3 prerequisites, algorithms, round counts), App. A–C (parameter choices and security, security goal, tweaks), App. E | 28 pp., full | 2026-12-02 |
| S2269-2 | Morris Dworkin, Nicky Mouha, *Recommendation for Block Cipher Modes of Operation: Methods for Format-Preserving Encryption*, NIST SP 800-38G Rev.1, Second Public Draft, February 2025: <https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-38Gr1.2pd.pdf> | Abstract; §1–3; §4 (FF1 requirements, algorithm description); App. A (plaintext guessing, analytic attacks), App. B (security goal), App. C (tweaks), App. G (change log, FF3 removal, floor history) | 34 pp., full | 2026-12-02 |
| S2269-3 | Morris Dworkin, *Recommendation for Block Cipher Modes of Operation: Methods for Format-Preserving Encryption*, NIST SP 800-38G Rev.1 Initial Public Draft, February 2019 (withdrawn 3 February 2025): <https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-38Gr1-draft.pdf> | Abstract, §1–2, the FF3-1 prerequisites (radix^minlen ≥ 1,000,000, 56-bit tweak), App. A security notes, App. F revision history | part (about 12 pp.) | 2026-12-02 |
| S2269-4 | Phillip Rogaway, *A Synopsis of Format-Preserving Encryption*, draft 3, 27 March 2010: <https://web.cs.ucdavis.edu/~rogaway/papers/synopsis.pdf> | §1–3 in full: the problem, syntax and PRP definition (taken from BRR), the tiny/small/large taxonomy, tiny-space techniques, oblivious vs non-oblivious shuffles | 18 pp., §1–3 | 2026-12-02 |
| S2269-5 | John Black, Phillip Rogaway, *Ciphers with Arbitrary Finite Domains*, CT-RSA 2002: <https://web.cs.ucdavis.edu/~rogaway/papers/subset.pdf> | §1–6 (prefix, cycle-walking, generalized Feistel, Theorems 1–2, discussion, open problems) and App. A | 17 pp., full | 2026-12-02 |
| S2269-6 | Viet Tung Hoang, Ben Morris, Phillip Rogaway, *An Enciphering Scheme Based on a Card Shuffle*, arXiv:1208.1176v2 (CRYPTO 2012): <https://arxiv.org/pdf/1208.1176v2.pdf> | §1 (swap-or-not, card-shuffle view, generalized domain, results), §2–3 (definitions, Theorem 3, Theorem 5), §4 (complexity), §5 (tweaks), §6 (FPE landscape), §7 | 13 pp., full | 2026-12-02 |
| S2269-7 | Ben Morris, Phillip Rogaway, Till Stegers, *How to Encipher Messages on a Small Domain: Deterministic Encryption and the Thorp Shuffle*, CRYPTO 2009: <https://web.cs.ucdavis.edu/~rogaway/papers/thorp.pdf> | §1 (results, equivalence to maximally unbalanced Feistel, related work), §2–3 (definitions, Theorems 1–5 and corollaries), §4 (5x trick), §5 (tweaks), App. B (lower bound) | 19 pp., full | 2026-12-02 |
| S2269-8 | Ben Morris, Phillip Rogaway, *Sometimes-Recurse Shuffle: Almost-Random Permutations in Logarithmic Expected Time*, EUROCRYPT 2014, slides: <https://www.iacr.org/conferences/eurocrypt2014/20.pdf> | All 24 slides: FPE framing, Knuth vs oblivious shuffle, swap-or-not as inner shuffle, the SR algorithm, the round-count table, tweaks, split choice, summary and open problem | 24 slides | 2026-12-02 |
| S2269-9 | F. Betül Durak, Serge Vaudenay, *Breaking the FF3 Format-Preserving Encryption Standard over Small Domains*, CRYPTO 2017, RWC 2018 slides: <https://rwc.iacr.org/2018/Slides/Durak.pdf> | Slides 1–56 (with substantive text): FPE and the domain mismatch, FF3 structure and parameters, determinism and tweaks, the contribution tables with complexities, the 4-round attack, the experiments | 56 of 91 slides (the rest figures) | 2026-12-02 |
| S2269-10 | Tim Beyne, *Linear Cryptanalysis of FF3-1 and FEA*, CRYPTO 2021: <https://cosicdatabase.esat.kuleuven.be/backend/publications/files/conferencepaper/3384> | §1 (history, contribution, Table 1), §2 (the three schemes), §3 (linear trails, Theorem 3.2), §4 (χ² distinguisher), §5 (message recovery), §6 (experiments), conclusion | 29 pp., §1–6 | 2026-12-02 |
| S2269-11 | Mihir Bellare, Phillip Rogaway, Terence Spies, *The FFX Mode of Operation for Format-Preserving Encryption*, Draft 1.1, 20 February 2010: <https://csrc.nist.gov/csrc/media/projects/block-cipher-techniques/documents/bcm/proposed-modes/ffx/ffx-spec.pdf> | §1–3 (definition, parameters, radix^n ≥ 100, round minima), App. A–B (A2/A10 profiles), App. D (design choices), App. E (security definition), App. H (round counts, meet-in-the-middle derivation) | 18 pp., full | 2026-12-02 |
| S2269-12 | Moses Liskov, Ronald L. Rivest, David Wagner, *Tweakable Block Ciphers*, CRYPTO 2002: <https://people.csail.mit.edu/rivest/pubs/LRW02.pdf> | §1–3 (definition, strong tweakable security, two constructions and the birthday bound), §5 (discussion) | 16 pp., §1–3 and §5 | 2026-12-02 |
| S2269-13 | Mihir Bellare, Viet Tung Hoang, *Identity-Based Format-Preserving Encryption*, CCS 2017: <https://acmccs.github.io/papers/p1515-bellareA.pdf> | §1 (FPE definition and the tiny-domain examples), §2 (games), §4 (attacks), §7 (discussion of Feistel analyses) | 18 pp., §1–2, §4, §7 | 2026-12-02 |
| S2269-14 | Viet Tung Hoang, Phillip Rogaway, *On Generalized Feistel Networks*, CRYPTO 2010: <https://web.cs.ucdavis.edu/~rogaway/papers/feistel.pdf> | §1 (results; numeric and non-binary alphabets), §2 (definitions), §5 (unbalanced numeric Feistel, Theorem 8), §6 (type-1/2/3, Theorem 10), Fig. 2 | 26 pp., §1–2 and §5–6 | 2026-12-02 |

## Information items (F2269-n)

| Row | Source | Date | Excerpt | Why it may matter |
|---|---|---|---|---|
| F2269-1 | S2269-1 | 2026-12-02 | "The specifications of FF1 and FF3 only impose a modest absolute minimum on the number of possible inputs; in particular, radix^minlen ≥ 100, in order to preclude a generic meet-in-the-middle attack on the Feistel structure"; the same appendix says the value "should generally be at least one million" against guessing, "suggested rather than required". | Fixes the standard's actual domain floor and its purpose: 100 is an anti-meet-in-the-middle device, not a safety threshold; the safety suggestion was a million. |
| F2269-2 | S2269-1 | 2026-12-02 | "Four rounds are shown in Figure 1, but ten rounds are actually specified for FF1, and eight rounds for FF3." | The round count is fixed by the standard, not chosen by the user; a "standard" small-domain cipher is 8–10 Feistel rounds, the depth the attacks below target. |
| F2269-3 | S2269-3 | 2026-12-02 | The required domain floor "was raised from one hundred in the original publication to one million in Rev. 1", and FF3-1's tweak was reduced "from 64 bits for FF3 to 56 bits". | The revision's two changes — bigger domain, shorter tweak — are the direct response to the attacks; a standardised small-domain cipher now starts at a million points. |
| F2269-4 | S2269-2 | 2026-12-02 | Footnote 9: "The fundamental problem seems to be that — unlike the previously approved encryption modes — for FF1, the attacker may plausibly compromise a significant fraction of the domain." | States the reason small domains are different in kind, not just degree: the adversary can see most of the codebook. |
| F2269-5 | S2269-4 | 2026-12-02 | Taxonomy: tiny-space FPE "N ≤ 2^10" (illustrative), small-space up to 2^128; and "on tiny domains, small-space schemes will typically have worse or effectively absent provable-security guarantees (although no known attacks)". | Puts a domain of a few dozen points in the tiny class and says the standard small-space proofs say nothing useful there. |
| F2269-6 | S2269-5 | 2026-12-02 | Prefix cipher: "this method is practical only for small values of k", and "although this initialization is a one-time cost, it results in a table of sensitive data which must be stored somewhere." | The cheapest exact cipher on a tiny domain is literally a permutation table with one entry per point — the "names" become the key. |
| F2269-7 | S2269-5 | 2026-12-02 | Theorem 1: the cycle-walking cipher "is a uniform random permutation on M"; the expected number of calls is at most two. | Shows that a domain of arbitrary size can be had with no proven security loss, provided one can afford a cipher on the next power of two. |
| F2269-8 | S2269-5 | 2026-12-02 | Generalized Feistel `Fe[3,a,b]` bound `(q+Δ)²/2^{n+1}·(⌈2^n/a⌉+⌈2^n/b⌉)`, with `Δ = ab − k`. | The security degrades with the "slack" Δ between the chosen rectangle and the domain; on a small domain the slack is a large fraction of k. |
| F2269-9 | S2269-5 | 2026-12-02 | "we have not provided any construction which works well (and provably so) for intermediate-sized values of k … Known bounds are not nearly so strong." | The paper that introduced arbitrary-domain ciphers says the intermediate (few-dozen to few-thousand) range has no good provable construction. |
| F2269-10 | S2269-4 (and S2269-6) | 2026-12-02 | A shuffle of N cards is a cipher on N points (position in, position out); the Knuth shuffle is not oblivious and "only works to make a tiny-space FPE scheme", while the Thorp and recursive-merge shuffles are oblivious. | Supplies the exact bridge from "a move on a deck" to "a cipher on the deck's positions", and says which shuffles can be computed without the whole deck. |
| F2269-11 | S2269-7 | 2026-12-02 | "the Thorp shuffle on N cards mixes any N^{1−1/r} of them in O(r lg N) steps"; Appendix B: for `q = 2^{θ+n/2}` queries "one will need a number of rounds that is at least r = 2^{θ+1}". | A proven shuffle cipher cannot reach the full domain: security stops at N^{1−1/r}, and the lower bound shows the rounds must grow with the query count. |
| F2269-12 | S2269-6 | 2026-12-02 | "Roughly said, you need r = 6 lg N rounds of swap-or-not to start to see a good bound on CCA-security"; the cipher works on any `[N]` by `X' = K_i − X`. | Gives the round cost of the only construction designed for arbitrary, non-power-of-two domains — and it is logarithmic in the domain, with a large constant. |
| F2269-13 | S2269-6 | 2026-12-02 | Swap-or-not yields "the best bounds known for a practical scheme for enciphering credit-card numbers"; the authors "conjecture that swap-or-not works well for N queries and reasonable r … but no such result is proven here." | Even the best proven small-domain cipher is not proven secure against the full codebook; the standard's million-point floor sits above this gap. |
| F2269-14 | S2269-8 | 2026-12-02 | Sometimes-recurse "full security in O(lg N) expected rounds"; round table for a six-digit domain: 544 expected, 5168 worst, 272 best (fixed split); open problem: O(lg N) worst-case time. | The best known asymptotic route to full-domain security still costs hundreds of rounds at a small size, and its worst case is open. |
| F2269-15 | S2269-9 | 2026-12-02 | "Our FF3 attack requires O(N^{11/6}) chosen plaintexts with time complexity O(N^5). Our attack was successfully tested with N ≤ 2^9." | A standardised 8-round small-domain Feistel is totally broken at the sizes a few-dozen-symbol domain would sit in. |
| F2269-16 | S2269-9 | 2026-12-02 | The generic 4-round attack "reconstructs the entire tables for all round functions" from `N^{3/2}(N/2)^{1/6}` known plaintexts in `O(N^3)` time; "FF1 with N = 7 and FF3 with 7 ≤ N ≤ 10 do not offer a 128-bit security." | Few-round Feistel on a small domain leaks its entire codebook from a modest number of known pairs — the opposite of a hidden key. |
| F2269-17 | S2269-10 | 2026-12-02 | Data complexity `Õ(N^{r/2−1.5})`; "FF3-1 with N = 10^3 can be distinguished … using 2^23 encryption queries"; left-half recovery reaches `N < 2^12`, "quite close to the required N ≥ 10^3". | The current standard's own floor is barely above the practical attack range; the security margin is thin even at a million points. |
| F2269-18 | S2269-10 | 2026-12-02 | The attacks treat the tweak as part of the input ("the tweak TR is … considered to be a variable part of the input"), and Theorem 3.2 gives a random function's nontrivial linear correlation variance `1/|G|`. | A per-position tweak does not remove structure: it creates a large effective domain whose small round-function group produces large correlations. |
| F2269-19 | S2269-11 | 2026-12-02 | "We insist that radix^n ≥ 100. This last requirement is to prevent the meet-in-the-middle attack"; Appendix H: "Our requirement radix^n ≥ 100 guarantees that r_m ≤ 8 for all choices of a." | Derives the 100 floor exactly: it is the domain size at which 8 rounds make the meet-in-the-middle attack cost 2^128. It is a round-count bound, not a security claim. |
| F2269-20 | S2269-13 | 2026-12-02 | "practical FPE schemes F are mostly Feistel-based, and Feistel … notoriously lacks tight analyses showing prp security for small domains and number of rounds." | The FPE literature's own assessment: on a small domain, the standard construction has no tight proof. |
| F2269-21 | S2269-14 | 2026-12-02 | Numeric Feistel `Feistel♯[M,N]` is CCA-secure to nearly N queries with `r(6⌈log_M N⌉+4)` rounds (N > M); "this may be a disappointing bound when n is small". | Gives the round cost of a cipher on a numeric domain (the shape a modulus-k alphabet needs): logarithmic in the domain ratio, and weak when the round-function domain is small. |
| F2269-22 | S2269-11 | 2026-12-02 | "balanced Feistel constructions give rise to only even permutations … giving rise to a trivial distinguishing test if N or N−1 queries are asked." | A structural fingerprint: any balanced-Feistel-based move is an even permutation, detectable from the full codebook. |
| F2269-23 | S2269-12 | 2026-12-02 | "each fixed setting of the tweak gives rise to a different, apparently independent, family of standard block cipher encryption operators"; "The tweak is not intended to provide additional uncertainty"; the masking constructions are secure only for `q ≪ 2^{n/2}`. | Defines the tweak precisely and warns that building one from a block cipher costs a birthday-bound loss — severe on a small domain. |
| F2269-24 | S2269-11 | 2026-12-02 | FFX-A2 "never use[s] fewer than 12 rounds"; CCA thresholds "q2(32) > 580 and q2(50) > 37000" for A2 and "q10(6) ≥ 62" for the decimal profile; the authors do not regard Patarin attacks as "real" because "they need more than radix^n − 2 queries per tweak". | The concrete design point: 12+ rounds, and a *proven* CCA threshold of only 62 queries at a six-digit domain — the proofs say almost nothing at small sizes. |

## Ideas (I2269-n), none tested

| Row | Idea | Prediction about the published glyphs or their making | Rough cost |
|---|---|---|---|
| I2269-1 | The determinism fork. A format-preserving cipher is deterministic and stateless: with a fixed tweak it is one permutation of the alphabet, so equal plaintext symbols stay equal at every occurrence; with a per-position tweak it is a different permutation at each position, so repeats vanish unless the plaintext itself repeats. | Under a fixed-tweak reading, each of the eighteen repeated windows must be a repeated *plaintext* passage, and the label substitution between two aligned windows must be one and the same permutation wherever it appears; under a per-position reading, no two windows should agree beyond chance. The two readings make opposite predictions on the same alignment. | One alignment of the existing window pairs and a consistency check of the induced label maps; no new input. |
| I2269-2 | The names are the table. On a tiny domain the cheapest exact cipher is the prefix cipher: encipher every point, rank, and store the ranking. The "unknown names of the 83 cards" would then be exactly that table, and the table is the key. | If the maker used a table, then a small number of aligned label pairs (from the repeated windows) determines the whole mapping, and further pairs must agree with it; a wrong alignment would contradict itself quickly. | Solve a small matching/consistency problem over the aligned positions; no fit to a cipher model. |
| I2269-3 | The parity signature. A balanced Feistel is always an even permutation (F2269-22), and a swap-or-not round on an odd-size domain is an involution with exactly one fixed point, so the parity of a composed move records the number of rounds modulo two. | The per-letter moves inferred from different repeated windows should all share one parity (all even, or all odd), and the number of fixed points of each inferred move should match the round type. A mixed-parity set of inferred moves would point away from a Feistel/swap-or-not making. | Infer several dozen position maps from the window alignments and compute their parity and fixed-point counts. |
| I2269-4 | The tweak-schedule fingerprint. If the maker used the position as a tweak (as FF3-1 uses an alternating tweak), the effective domain is position × label, and the linear attacks say a short-period tweak schedule leaves a detectable trail. | On a per-position-tweak reading the label frequencies should show a period equal to the tweak period at small periods, and no such period on a fixed-tweak reading; the tests separate the two readings without fitting a key. | A period scan of label frequencies at small candidate periods, validated first on synthetic plants with known tweak schedules. |
| I2269-5 | Table versus mixing. The two proven ways to cipher a tiny domain are a one-entry-per-point table (F2269-6) or hundreds of rounds of an oblivious shuffle (F2269-12…14). | A high-round shuffle's per-position map should look like a random permutation (no short cycles beyond chance); a table-based making should show one fixed permutation repeated wherever the same position recurs. A cycle-length census of the inferred maps separates them. | Cycle census on the inferred per-position maps from the repeated windows. |

| F2269-25 | S2269-13, S2269-4 | 2026-12-02 | For an ideal FPE the false-positive advantage of testing a key on d plaintext-ciphertext pairs is `1/(N(N−1)···(N−d+1))`; and a tiny-domain cipher can be keyed by "a number k ∈ [N!]" naming the k-th permutation, "one AES call enough to usually determine permutation on N ≤ 34 points". | Quantifies both ends of a tiny-domain key: a handful of aligned pairs pins the permutation, and the whole permutation can be named by a short integer — the deck's "names" need not be many independent secrets. |
| F2269-26 | S2269-4 | 2026-12-02 | "A scheme for format-preserving encryption (FPE) is a function E : K × N × T × X → X ∪ {⊥} where the sets K, N, T, and X are called the key space, format space, tweak space, and domain"; for each (K,N,T) it must be a permutation of the format slice. | The definition itself: a deterministic permutation of one formatted slice — the object the leading family would have to be an instance of, and the source of the determinism fork (I2269-1). |
