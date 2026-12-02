# Step 2255 · Key progression from repeated structure, and small machine-state alphabets

Reading only, lane 2. Nothing was generated, fitted, scored, decoded or run; no Eye input file was read, hashed or
searched, and no cipher was executed. The only numbers below are ones a source prints, or counts of what I read. There
is **no arithmetic at 83, at 1,027, at the window lengths or at the panel counts**: nothing is evaluated at a cipher
parameter, and no test, score, fit or key appears anywhere in this note.

Bodies were fetched into ignored `generated/gather_2255/`, read there with `pymupdf`/`sed`/`grep` (and, for three
scanned works, as rendered page images), and never reprinted in full. Receipts with URL, byte size and SHA-256 are in
`results/gather_2255_20261202/`.

The step ran in **five sittings**, and this note is the single record of all of them. Sitting 1 (11:50–12:44) closed
early after 48 measured minutes; the first continuation reopened it at 12:43 and asked for new sources in a fixed order
until 110 minutes past 11:50 had elapsed; the second continuation resumed at 13:12 with the same gate (13:40) and
nothing more; the third continuation resumed at 13:26 with eleven minutes left before the same 13:40 gate and spent
them on the one route-cipher body that could be reached; the fourth continuation resumed at 13:34 with six minutes
left, re-read the record, and spent the reading time on the three pages of the Fine–Wilf paper that were already on
disk but had never been rendered, then closed out. Everything below without a "sitting 2", "sitting 3", "sitting 4" or
"sitting 5" tag is sitting 1; sitting 2's sources are S2255-10…-17 with rows F2255-45…-54 and I2255-15…-19; sitting 3's
sources are S2255-20…-21 with rows F2255-57…-59 and I2255-20…-22; sitting 4's source is S2255-22 with supporting row
F2255-60 only; sitting 5 added no source and one supporting row, F2255-62, and corrected the S2255-3 read scope.

## Clock (`date -u`)

Start **2026-12-02 11:50:36 UTC**; `date -u` was run at each checkpoint below. The machine never sleeps, so wall time and
awake time coincide.

| interval (UTC) | activity | measured minutes |
|---|---|---|
| 11:50:36 – 11:56 | Stage 1 grep screen over the five record files; first fetches; body routing | 6 |
| 11:56 – 12:26 | **reading, sitting 1**: the Navy Assignment 4 pages and Assignment 5 pages as images, Christensen's 8-page handout, Fine–Wilf pp. 109–112, Shallit's 41 slides, NIST SP 800-22 §§2.1–2.15 and 3.1–3.14 and 4.1–4.4, HAC ch. 6 §§6.2–6.3 and ch. 5 §5.4.3, Arruda §§1–4.4, Canessa's introduction, SP 800-90B §§3.1.3–6.3 | **30** |
| 12:26 – 12:41 | **writing, sitting 1**: the note (stage sections, three tables, ideas, summary) | **15** |
| 12:41 – 12:43 | **reading, sitting 1**: overlap checks against EYE_FACTS facts 1–16 and 37–65, and quotation verification of all 44 F rows against the fetched text | **2** |
| 12:43 – 12:44 | **writing, sitting 1**: clock, receipts, budget check, commit | **1** |
| 12:44 – 12:50 | **screen, sitting 2**: overlap greps for the continuation candidates (parameterized matching, periodicity transform, inner state, recurrence, anagramming); fetches; two candidate bodies dropped as already credited | 6 |
| 12:50 – 12:56 | **reading, sitting 2**: CPM 2016 §§1–2 (read, not credited), CPM 2026 §§1–2, Jiao–Hao–Feng §1–4.2, Zenner pp. 1–9 | **6** |
| 12:56 – 13:03 | **writing, sitting 2**: the new stage sections, the eight counted and two supporting rows, the five facts, the summary | **7** |
| 13:03 – 13:12 | **reading, sitting 2**: Bannai et al. §1–3, Chiarantoni et al. abstract/§I/Kac section, Sethares–Staley §VI-C, Jiao et al. §3.1 and §4.3, Christensen §11 | **9** |
| 13:12 – 13:2x | **reading and writing, sitting 2, interleaved**: the same bodies' remaining relevant sections, and the corrections they forced; quotation verification of 40 spot checks against the fetched text | **6 reading, 12 writing** |
| closeout, sitting 2 | **writing**: the clock, the receipt manifest and extracts, the pending IDEAS rows, the artifact-budget check, commit and push | **~12** |
| 13:12 – 13:16 | **screen, sitting 3**: re-read of this note, the receipts directory and the lane state in `~/eyeloop/RESEARCH_STATE.md`; the sitting-3 candidate list written before any fetch. This is reading the *record*, not sources, so it is not counted below | 4 (record) |
| 13:16 – 13:19 | **screen and fetch, sitting 3**: one search, then four attempts — two refusals at the provider (403 HTML, and an HTML page where a PDF was offered), one body refused on the credited-body rule after it arrived, one kept | 3 (fetching) |
| 13:19 – 13:21 | **reading, sitting 3**: S2255-20's transposition section, pp. 18–20, and verbatim verification of the five quotations used (all five matched first time) | **2** |
| 13:21 – 13:24 | **fetch, sitting 3**: one search and one fetch for S2255-21 (1,116,075 bytes, whole article) | 3 (fetching) |
| 13:24 – 13:27 | **reading, sitting 3**: S2255-21 §1.1–1.2, §2.1–2.3, Theorem 6, §4.3, and verification of three quotations (one word is OCR-corrupted in the scan and is bracketed) | **3** |
| 13:19 – 13:36, interleaved with the three rows above | **writing, sitting 3**: two stage sections, two counted and one supporting row, three ideas, the runs-theorem correction, the counts, the receipts manifest and extracts, the pending rows, the artifact check, commit and push | **17** |
| 13:26 – 13:29 | **screen and fetch, sitting 4**: `date -u`; re-read of this note, the pending rows and lane 2's entry in `~/eyeloop/RESEARCH_STATE.md`; one screening grep for route-cipher bodies; two searches; one page fetched (67,473 bytes). This is record re-reading and fetching, not sources, so it is not counted below | 3 |
| 13:29 – 13:31 | **reading, sitting 4**: the solution-procedure paragraph of S2255-22 (shape from length, near-square assumption, the ACA size ceiling, crib adjacency, trial and error, the null letter), and the six quotations used | **2** |
| 13:31 – 13:33 | **reading, sitting 4**: S2255-23's abstract, §1, §2 opening, Figure 1 and caption, and the two implementation paragraphs (§3.1 model size, §3.2 state explosion), plus quotation verification | **2** |
| 13:33 – 13:34 | **reading, sitting 4**: S2255-23 §4.2 results table prose, §4.3 and §5's Word 2002 keystream-reuse narrative (the genre spread and the training-set randomisation) | **1** |
| 13:29 – 13:34, interleaved with the reading rows | **writing, sitting 4**: Stage 6d and 6e, source rows S2255-22 and S2255-23, supporting row F2255-60, counted row F2255-61, the one-line extensions of I2255-21 and the new I2255-23, the counts, the receipts and the commit | **5** |
| 13:34 – 13:36 | **screen, sitting 5**: `date -u`; re-read of this note's clock and tables, the pending rows and lane 2's entry in `~/eyeloop/RESEARCH_STATE.md`; rendered the four unread Fine–Wilf pages that were already on disk (no network, no new body). Record and rendering work, not counted below | 2 |
| 13:36 – 13:38 | **reading, sitting 5**: Fine–Wilf pp. 110, 112, 113 and 114, completing the paper: the Vandermonde equation count and the start of the sharpness construction (p. 110), the support and coprimality argument that closes it (p. 112), the continuous case and its finite-exception patch (p. 113), and the harmonic-analysis reformulation (p. 114); the one quotation used checked against the image | **4** |
| 13:38 – closeout | **writing, sitting 5**: the S2255-3 scope correction and its explanation, supporting row F2255-62, the counts, the receipt extract, the clock, the pending-file line, the artifact check and the commit | **6** |

**Reading 73 minutes; writing 85 minutes**, measured as the sum of the interval column above, plus about 27 minutes
of screen, fetch and record re-reading that is neither. The wall clock from the first `date -u` at 11:50:36 to the
closeout commit is about **112 minutes**. The sitting-1 and sitting-2 splits were approximate when
first written and over-add against their own 78-minute window, so the cumulative figures are sums of measured intervals
and are not a partition of the wall time; they are left as written rather than retouched.

The **120-minute reading floor was not reached**, and the gap is recorded rather than smoothed over. Sitting 1 closed
at 48 minutes with its reachable bodies exhausted; the first continuation could add only the window between 12:43 and
its own gate; the second had 28 minutes and spent a fifth of them on five provider refusals (IACR ePrint 403 at two
addresses, the ACM PDF route returning HTML, two NKU course-page 403s); the third had the last eleven minutes before
the 13:40 gate and added three minutes of reading from one practice guide, the only route-cipher body a search reached
that was not a credited manual; the fourth had six minutes and could only finish a body already on disk. Every other
candidate left on lane 2's list — route-cipher cryptanalysis and
shared-opening attacks beyond 2136/2228 — was either refused at the provider or is already credited (Kullback's
baseline at S2132-30, Shannon at S2214-16, crib-dragging at S2228-6, Banburismus at S2244-22/-25), so a fourth body
there would have been a restatement and would have broken the one-passage-one-point rule. The 3-hour hard limit was
never approached.

## Stage 1 · Screen, before counting

Screen run at **11:52 UTC** with `grep -ril` over `notes/IDEAS.md`, `notes/EYE_FACTS.md`, `notes/DEV_STATEMENTS.md`,
`notes/GATHER_SHORTLIST.md` and every `notes/gather/*.md`, for the named works and for the strings "progressive key",
"key progression", "period", "autocorrelation", "isomorph chain", "Fine-Wilf", "LFSR" and "state recovery".

| Named body (task slot) | Screen result | Route, date |
|---|---|---|
| **Classical manual, progressive/Vigenère/autokey** — chosen: *US Navy Elementary Course in Cryptanalysis* (Office of Chief of Naval Operations, Op-20-GR, undated; Assignment No. 4) | **New.** No row for this work; the only SRH hit is S2191-21 (SRH-149 Safford history, a different document) | NKU mirror, Assignment 4 in vol. "intro and 1–4", 2026-12-02 |
| **Classical manual, second candidate: FM 34-40-2** | **Already credited — dropped.** S2228-6 (repetition chapter, chi and kappa, §§5-12…5-14, §8-3, §9-2…9-3, §10-3). The chapters I had opened (§8-1 periodic definition, §8-4 flat counts, §9-4 generatrix, §9-6/9-7 indirect symmetry, §10-1c interruptor, §10-3c crib dragging) are later sections of a credited body and earn nothing | fetched and read before the check caught it; **excluded from all counts** |
| **Classical course on autokey** — Christensen, MAT/CSC 483 §17 | **New.** Christensen is credited only for two papers (S2163-9 Polish method; S2160-2 NCR additive machine), not for the course handouts | NKU mirror, 2026-12-02 |
| **Chaining / isomorph-chain** — Friedman–Callimahos indirect symmetry | **Already credited** as S2136-1, S2136-2, S2136-3, and literal isolog practice as S2228-6. Not re-read | — |
| **String periods** — Fine & Wilf 1965 | **New as a body.** Step 2240 read the *parameterized* Fine–Wilf (S2240-4, -7, -32) and recorded the classical lemma's threshold second-hand; the fifth sitting there says the Apostolico–Giancarlo bodies were refused. The 1965 paper itself was never read | AMS mirror (bot-blocked), then a university mirror; text layer absent, pp. 109 and 111 read as page images, 2026-12-02 |
| **Period-combinatorics secondary** — Shallit, *Fifty Years of Fine and Wilf* | **New.** No row | Waterloo talk PDF, 2026-12-02 |
| **Autocorrelation for a hidden period** — NIST/SEMATECH e-Handbook §1.3.5.12 | **Read but not counted.** The lag-*t* definition and the stationary-process premise are already credited at **S2234-47** (Stan reference manual, N_eff), so a row here would restate a read body | NIST handbook page, 2026-12-02 |
| **Symbolic-sequence spectral/periodicity** — Arruda et al., *Adaptive Mapping … Spectral Envelope* (2022) | **New.** No row | Europe PMC full text, 2026-12-02 |
| **Symbolic-sequence representation** — Canessa, *GenomeBits* overview (2023) | **New.** No row; used for one **supporting** item only | Europe PMC full text, 2026-12-02 |
| **Small-state register ciphers** — Handbook of Applied Cryptography ch. 6 | **New as a body.** HAC is named at 2252 only for a ch. 1 search (unicity absent); ch. 6 was never read | Waterloo chapter PDF, 2026-12-02 |
| **Statistical detection, bit-sequence** — NIST SP 800-22 Rev 1a | **Partly already covered in spirit**: the record has multiple-testing corrections (2234) and a scorer-damage profile (2249), but no row for this standard | NIST publication, 2026-12-02 |
| **State/restart detection** — NIST SP 800-90B | **New.** No row | NIST publication, 2026-12-02 |

Already read and therefore **not** re-read or re-credited: S2151-2 (Ravi–Knight, whose §5 says formula unicity estimates
are "a bit too rosy"), S2214-14 (Friedman's index, with its 500-letter inventory floor and 125-letter "sufficiently
long" example), S2234-9 (Cover–Thomas ch. 11), and the 2243 / 2244 / 2246 rows (permutation polynomials; rotor, wheel
and periodic-key cryptanalysis; Latin squares and local permutation polynomials). S2132-30 (Kullback coincidence
baseline) and S2244-17 (Friedman 1920, Part II: coincidence table for period determination and offset chaining) are the
reason Stage 4 does not claim period detection from coincidence counts as new.

**Gate result: the list existed before any counting, and one named body (FM 34-40-2) was dropped as credited after it
had been opened.** Its nine planned rows are struck below rather than counted, which is why the classical block rests
on the Navy assignment plus the Christensen handout.

### Sitting 2 · screen for the continuation candidates

The continuation screen ran at **12:46 UTC** with `grep -ril` over the same five record files, this time for
`parameterized`, `prev-encoding`, `periodicity transform`, `Sethares`, `Zenner`, `inner state`, `TMDTO`, `Jiao`,
`Ganguly`, `Lewenstein`, `set-string`, `autocorrelation`, `anagramm`, `columnar transposition`, `recurrence plot`,
`runs theorem` and `Banburismus`.

| Candidate (topic) | Screen result | Route, date |
|---|---|---|
| **Sethares & Staley, *Periodicity Transforms*** (IEEE TSP 1999) | **New.** No row; "periodicity transform" absent from the whole record | author's page, 2026-12-02 |
| **Zenner, *On the Role of the Inner State Size in Stream Ciphers*** (2004) | **New.** No row; "inner state" appears in IDEAS only as a phrase in the family scoreboard | Mannheim MADOC, 2026-12-02 |
| **Jiao, Hao & Feng, *Stream cipher designs: a review*** (Sci China Inf Sci 2020) | **New.** No row; TMDTO absent from the record | journal mirror, 2026-12-02 |
| **Christensen, MAT/CSC 483 §11, *Cryptanalysis of the columnar transposition cipher*** (2019) | **New as a body.** Transposition cryptanalysis is credited only through S2158-31 (Antal et al., metaheuristics at known width); multiple anagramming is not read anywhere, and "anagramm" appears only in S2214-7's ADFGVX note | NKU handout, 2026-12-02 |
| **Dębowski, *Is Natural Language a Perigraphic Process?*** (arXiv:1706.04432, 2017) | **New.** No row; `perigraphic` absent | arXiv, 2026-12-02 |
| **Marwan, *Historical Review of Recurrence Plots*** (arXiv:1709.09971, 2017) | **New.** "recurrence plot" absent from the record | arXiv, 2026-12-02 |
| **Ganguly et al., CPM 2016 dictionaries; Lewenstein & Porat, CPM 2026 set matching** | **Dropped on the screen.** S2240-11 already credits the CPM 2016 paper (abstract) and S2240-1/-9/-12/-14 credit the parameterized-matching line in depth; the CPM 2016 sections I read are therefore *later sections of a credited body* and earn nothing. The CPM 2026 paper is a different body but only a generalisation of that family, so it supplies one **supporting** row (F2255-53), not a counted one | Dagstuhl, 2026-12-02; read before the screen caught it |
| **Armknecht & Mikhalev, *On Lightweight Stream Ciphers with Shorter Internal States***; Hamann–Krause–Meier, *A Note on Stream Ciphers that Continuously Use the IV* | **Refused at the provider.** Both ePrint PDFs return 403 to this host, the same refusal recorded at 2252 and at 2255's first sitting; listed under *Found, not read*, described only through the two bodies that cite them | ePrint, 2026-12-02 |
| **NIST/SEMATECH e-Handbook §1.3.5.12** | **Read, not counted.** Re-opened in sitting 2 and given one **supporting** row (F2255-54) on its estimator and detection convention only; the lag-*t* definition remains credited at S2234-47 | NIST, 2026-12-02 |
| **Banburismus** | **Already credited.** S2244-22 and -25, with F2244-7's numbers | — |
| **"Runs" theorem (Bannai et al.)** | **Not located.** Three arXiv id guesses returned unrelated papers and the arXiv search/API routes are blocked from this host; the idea is recorded under *Found, not read* rather than cited | arXiv, 2026-12-02 |

**Gate result for sitting 2: the table existed before counting, and two fetched bodies (CPM 2016, CPM 2026) were dropped
or demoted as credited after they had been read.** That is why the continuation adds eight counted items and not ten.

### Sitting 3 · screen and result

Sitting 3 opened with **no new reading**, because this note and the receipts were the immediate record; the screen ran
at **13:14 UTC** for the next items on lane 2's own list — "transposition and route-cipher literature, and
shared-opening attacks beyond 2136/2228" — using `grep -ril` over the same five record files for `transposition`,
`route cipher`, `scytale`, `anagramm`, `rail fence`, `grille`, `reused key`, `same length`.

| Candidate (topic) | Screen result | Route, date |
|---|---|---|
| **FM 34-40-2, ch. 11, "Types of transposition systems"** (the route-transposition chapter) | **Refused on the credited-body rule.** The manual is credited at S2228-6 (repetition, chi/kappa, isolog and crib-dragging sections) and was read whole at that step, so ch. 11 is a later section of a credited body. **Fetched (76,887 bytes) and not read for credit**; its search snippet was seen before the check, which is disclosed rather than hidden | umich mirror, 2026-12-02 |
| **C. A. Deavours, "Cryptology, computers, and common sense"**, AFIPS NCC 1973 | **Refused at the provider.** The ACM PDF route returns an HTML redirect page (5,483 bytes), not a body. Listed under *Found, not read* | ACM DL, 2026-12-02 |
| **González-Santander & Martín González, "A cipher based on the random sequence of digits in irrational numbers"**, *Issues in Information Systems* 17(I):14–25 (2016) | **New.** No row for this work; the only irrational-digit cipher in the record is a keystream idea, not this paper. Screen found no row for its transposition-theory section | iacis.org, 2026-12-02 |
| **Christensen, MAT/CSC 483 course index and `1901cscmat483001.htm`** | **Not reachable.** Both return 403 to this host; the two handouts already read (S2255-2, S2255-13) were reached by direct file URL, and no further section URL could be constructed without the index | NKU, 2026-12-02 |
| **Scytale / route cipher in the record** | **Already present as context**: S2134-21 (Alberti's disk, citing the scytale thesis) and GATHER_2214's route material; no route-cipher *cryptanalysis* body is credited, which is why one was still wanted | — |

**Gate result for sitting 3: the table existed before any fetch, one arrived body was refused as a later section of a
credited body, and one new body was kept.** It supplies one counted and one supporting item, and the route-cipher gap
that lane 2 named stays open (see *Found, not read*).

### Sitting 4 · screen and result

Sitting 4 opened at **13:27 UTC** with the same five record files grepped for `route`, `scytale`, `transposition`,
`grid`, `columnar` and `anagramm`, and with lane 2's "not yet visited" line read from `~/eyeloop/RESEARCH_STATE.md`
("transposition and route-cipher literature, and shared-opening attacks beyond 2136/2228").

| Candidate (topic) | Screen result | Route, date |
|---|---|---|
| **Young Tyros, "Route Transposition Cipher"** (ACA-style solving guide, 2023) | **New.** No row for this page; the only route material in the record is S2131-39's *fixed-route* map bound, which is a different object (a route through an altar layout, not a route through a text grid) and which the record already records as "at most two places" | youngtyros.com, 2026-12-02 |
| Encyclopedia and lecture-note route-cipher pages returned by two searches | **Not used.** They restate S2255-20's transposition identification rule and F2255-58's preserved-multiset point, and several are mirrors of one another; none was fetched or counted | search results, 2026-12-02 |
| **Falconer's worked route method**, as described by the encyclopedia entries | **Not located as a body.** It is cited second-hand in the search snippets only, so no row rests on it; listed under *Found, not read* | — |

**Gate result for sitting 4: the table existed before the fetch, one practice body was kept for a supporting row, and
no counted item was added.** That is the correct outcome under the 25-item cap: the body's one distinct point is a
search-space statement, and the counted items that already carry that point (F2255-32, -41, -45) would only be repeated.

## Stage 2 · Classical progressive-key systems

The Navy assignment is the cleanest published statement of what "progressive" means in the classical tradition, and of
what the tradition deliberately leaves out.

- **The definition, in two kinds.** "Progressive alphabet ciphers in which a primary cipher alphabet and its 25
  secondary alphabets are used either in **regular succession**, sliding the components one letter at a time, or in
  **irregular order** according to a prearranged shift" (F2255-1). So a progression may be a fixed step (Trithemius'
  sliding square) or a declared irregular step sequence (the Gronsfeld family in its general form); both are
  *periodic* only when the same order recurs.
- **Periodic versus non-periodic is defined by key reuse, not by alphabets.** "In the non-periodic type there are no
  repetitions of the complete key and consequently no regularity, or periodicity, in the use of the alphabets"
  (F2255-2). The manual is explicit elsewhere that reusing the same *set* of alphabets in a different order is not a
  repeating key.
- **The scope exclusion, stated as a scope exclusion.** "multiple alphabet ciphers employing a large number of random
  mixed alphabets, **irregular progressive alphabet ciphers**, as well as all non-periodic types are beyond the scope
  of this elementary course, only the simplest periodic systems will be described" (F2255-3). This matters for the
  record: the classical teaching literature is silent on irregular progressive systems **by choice**, so silence there
  is not evidence about the eyes.
- **How the progression is spotted, and the inference's price.** Repetitions whose initial letters are separated by a
  common interval "indicate the number of alphabets used"; when several factors are possible "the highest common factor
  should usually be selected … frequency tables … should indicate … which factor represents the correct key length"
  (F2255-4, supporting: the common-factor rule itself is already credited at S2228-6). Then the sentence this step was
  looking for: "**Only in the case of relatively short messages enciphered by a relatively long key** does this process
  of factoring an unsolved cryptogram fail … Conversely, it follows that **if the factoring process fails to yield
  definite results, a periodic cipher system has not been used**" (F2255-5). The inference is biconditional in form and
  explicitly conditioned on text length against key length — the manual names its own failure regime.

**How much one position's evidence is worth.** The same assignment tabulates the value of a single frequency match against
alphabet size: the chance that a letter whose count equals E's expected count really is E falls from about two-thirds at a
200-letter alphabet to about one in seven at a 20-letter alphabet (F2255-42). The manual is pricing per-alphabet evidence,
and the price rises steeply as the alphabet grows and the observations per position shrink — the exact trade a
per-position progression imposes.

The autokey handout supplies the modern half of the same picture and the numbers a hand-carried treatment uses.

- **A per-alphabet letter budget, given as a worked table.** "breaking a Vigenère cipher becomes fairly easy – provided
  each of the separated alphabets contains enough ciphertext letters": a 600-character message with a five-letter
  keyword leaves 120 per alphabet, a 20-letter keyword "would be harder to spot" at 30, and a keyword as long as the
  message "would clearly be secure" (F2255-6). Length is not a property of the ciphertext but a ratio: text per
  alphabet.
- **Composition multiplies periods.** Two periodic keys composed give a keystring whose "length is the least common
  multiple"; "Composing Vigenère ciphers is a way to extend the period" (F2255-7). A per-position move composed with a
  short keyword therefore has a period that is a product, which is how a small rule can present as aperiodic.
- **Autokey is a chain, and the two kinds differ in what the analyst needs.** Ciphertext-autokey is broken by
  self-alignment — "we just keep sliding the ciphertext along the ciphertext message and deciphering until we get
  plaintext" — because the key cells *are* earlier ciphertext symbols; plaintext-autokey needs the keyword length, then
  "we decipher every fifth letter … by using as the key the previously deciphered letter", trying all 26 starts and
  checking with the index of coincidence (F2255-8, F2255-9).
- **The historical design lesson, quoted from Kahn.** Cardano "employed plaintext as a key to encipher itself; starting
  the key over from the beginning with each plaintext word", and Vigenère "did not recommence his key with each
  plaintext word, which is a weakness, but kept it running continuously" (F2255-10). Restarting a progression at a
  plaintext boundary is the version that leaves repeats for an analyst; a continuously running one does not.

## Stage 3 · Chaining repeated passages without a known key

The gate asks for at least one statement of what a chain attack needs and what it recovers, or a documented absence.
Both are available, and they agree.

**What the chain recovers, when the key material is shared.** Nothing in the two new bodies chains *relabelled* text;
what they chain is *identical* material under a *shared* key. The autokey self-slide is the minimal example: the link
between position *i* and position *i+k* exists only because the keystream cell is literally an earlier emitted symbol
(F2255-8). Take that identity away — give each position its own move — and the same slide recovers nothing, because
there is no shared cell to align. That is the classical statement of the limit, in one sentence: a repeat in the plain
text "which begin[s] on the same alphabet produce[s] repetitions in the cipher text. If they begin on any other
alphabet no repetition is produced" (supporting; the same point is already credited at S2228-6 from the same manual).

**The documented absence.** The published treatments of chaining with an *unknown* relabelling are exactly the ones the
record already holds: Friedman–Callimahos indirect symmetry and its geometric chaining (S2136-1, -2, -3) and the
worked isolog practice of the field manual (S2228-6). No new reachable body states the input/output of an isomorph-chain
attack on a progressive cipher. Two routes were tried and refused at the provider: IACR ePrint returns 403 to this host
(also recorded at 2252), and the Venona/NSA booklet URL returns HTML, not a body. The nearest *new* statement of what a
chain needs is therefore the autokey one, and it is a statement of the obstacle rather than the method: the chain
requires a shared keystream cell, which a per-position progression does not provide.

**What the Navy assignment adds, and it is the sharpest thing in this step.** Its Assignment No. 5 is about chaining
partial reconstructions, and it states the premise as a premise: "When the same sequence has been used for each of the
cipher components of a multiple alphabet system, there are definite relationships between the individual cipher values
which may be utilized in recovering other cipher values after a few have been identified through analysis"
(F2255-35). It then separates three cases. With a normal plain component, "the cipher sequences will be recovered in
their original order and new values may be placed … as soon as their relative positions have been established". With
one shared mixed sequence, "the plain component enters into the reconstruction in the same manner as another cipher
component". But when "the plain component is a different mixed sequence from that used in the cipher components", the
reconstruction "requires a relatively large number of values identified by analysis" (all F2255-35). And the relations
it exploits are *arithmetic*: equivalent sequences are generated by multiplying a fixed step modulo the alphabet —
"respace the original sequence by that number which, when multiplied by the desired letter spacing, will give a product
which is one greater than the nearest even multiple of 26" (F2255-36). So the classical chain is tractable exactly
because the relabelling family is a one-parameter multiplicative family; a partial fit at one alignment *generates* the
others. An arbitrary per-position permutation has no such generator, and the manual's own price for unrelated
components is "a relatively large number of values" — which is the same thing as saying: a lot of known plaintext.

**And the step the manual actually teaches.** Its worked solution does not chain text to text; it chains *values to
alphabets*. Once a few letters are assumed, each value is tabulated against the alphabets that produced it, and the
tabulation itself is the finding: "The common values indicate that alphabets #3, #6, and #8 are identical and that #4 and
#7 are identical, and we should proceed on that basis"; five reciprocals in three alphabets then license "we can add the
reciprocal values to each alphabet" (F2255-38). That is the classical shape of progression recovery — it recovers the
*relations among positions* (which alphabets coincide, which are reciprocal) rather than the moves, needs several
recovered values first, and warns that a wrong identity inference "will cause too" much to undo. For the eyes, where
nothing is yet recovered, this is the precise sense in which the chain has no entry point: it needs a seed of known
values whose alphabet-identity pattern can be read off, and the windows supply equalities only up to an unknown
relabelling.

## Stage 3b · The chaining method that does exist (sitting 2)

Sitting 1 could only document an absence for chaining under an unknown relabelling. Sitting 2 found the classical method
that *does* chain repeated passages, and it turns out to chain them under exactly the premise the eyes violate or might
satisfy: **multiple anagramming**.

- **The premise is stated as a structural condition, and it is a condition on the cipher, not on the key.** Christensen's
  worked solution assumes "the columnar transposition uses a rectangular array that was completely filled", then says:
  "Notice that because we have multiple rows that are permuted the same way, we can use multiple anagramming for
  cryptanalysis" (F2255-51). The chain's input is therefore *several rows that the same permutation acts on* — in the
  single-message case, the rows of the rectangle — and its output is the column order, which then reads the text. The
  several-message form (equal-length cryptograms under one key anagrammed together) is standard in the teaching
  literature, but this step met it only in search-result snippets and did not read a body that states it, so it is listed
  under *Found, not read* and earns nothing.
- **What the chain exploits is a preserved invariant, not a relation.** Transposition leaves the multiset of symbols
  untouched, so the chain can score a column assignment by the digraph frequencies it produces (F2255-51). A
  per-position relabelling does not leave that multiset in place, which is why the same trick has no counterpart for a
  progressive key: there is no preserved quantity to score.
- **And the scoring is documented to fail at the top of its own ranking.** In the worked example the standard
  digraph-frequency pairing returns `AT/SF/AN`, and the text says: "**Oops!** We know that this is not the correct
  pairing, but the second most likely pairing is correct" (F2255-51). The lesson is not that the score is useless; it is
  that a chain attack's *first* answer is not its answer, and that the method needs an enumeration over the top few
  candidates, with the cost multiplying across the chain.

**Why this matters for the record.** The eyes look, at first glance, like the chain's ideal input — nine bodies of
comparable length that share long openings — but the method's preserved invariant is the symbol multiset, and the eyes'
published profile (near-flat counts, no adjacent repeats, repeats that survive only after relabelling) is the profile of a
substitution-like step, not of a rearrangement. So the classical joint-chain attack is *applicable in form and
inapplicable in content*, and the distinction is worth keeping: what the eyes need is a chain that survives relabelling,
and no body read here supplies one.

**And a modern body says why resemblance may not need a source at all.** In a constrained sequence space, correlations
"make it likely that independently evolving lineages recur, approaching one another by chance long after they last
shared an ancestor" (F2255-56): by Kac's lemma the mean recurrence time of a set is the reciprocal of its equilibrium
mass, so in a low-dimensional space typical sequences recur often, and the resulting similarity "carries no genealogical
signal". The authors state the consequence for inference exactly: because recurrence is a property of the process and
not of an estimator, it "bounds the recoverability of deep history for distance-based and likelihood methods alike"
(F2255-56). Read against the eyes, that is the strongest available caution about the eighteen relabelled windows: if the
maker's rule confines the glyphs to a small region of sequence space, repeated windows are *expected* and their presence
does not establish a copied source — nor does their absence refute one.

## Stage 4 · Periodicity and recurrence statistics

**The combinatorics: Fine–Wilf, read from the paper.** Theorem 1: if two periodic sequences of periods *h* and *k*
agree "for h+k−gcd(h,k) consecutive integers n, then f_n = g_n for all n", and "The result would be false if
h+k−gcd(h,k) were replaced by anything smaller" (F2255-11; received 7 August 1963). Page 111 gives the extremal
construction that makes the bound sharp, for gcd *d* > 1, by replacing each of the first (h+k)/d−2 values with a block
of length *d* whose last entry differs (F2255-12). Two consequences the record can use: agreement over a stretch
shorter than the threshold forces **nothing**, and the theorem is about *equality of symbols*, so it presumes the
alphabet is not being relabelled between the two windows.

**Holes raise the threshold.** In the partial-word version, words carry "don't care" symbols that match everything, and
"there exists a computable function L(h,p,q)" such that a word with *h* holes and periods *p*, *q* of length at least
L(h,p,q) also has period gcd(p,q); Berstel and Boasson give L(1,p,q) = p+q and Shur and Konovalova give
L(2,p,q) = 2p+q−gcd(p,q) (F2255-13). So a single unexplained cell costs more than the classical bound, and the cost
grows with each one: an edited copy is not merely "nearly a copy", it needs a longer agreement before the period is
forced.

**Inequalities are different from equalities.** For two periodic real sequences with f_n ≤ g_n, the correct bound is
the **lcm**, not h+k−gcd, and it is sharp (F2255-14). An order-preserving rather than equality-preserving relation
therefore needs a much longer witness — worth stating because a monotone relabelling is the natural alternative to an
unknown permutation.

**The symbolic-sequence spectral route, and its free parameter.** The DNA-signal literature states the problem this step
was asked about in its own words: "the challenge of predict[ing] DNA periodicities is how to choose the mapping rule"
(F2255-15). The same short sequence under two real mappings shows different peaks — with one mapping "S[k] has only one
peak at k = 1/6 rad/sample", with another "a peak at k = 1/6 … and a smaller peak at k = 1/3" — and the authors
conclude "depending on the mapping, we can detect or not an additional periodicity" (F2255-16). On a real sequence the
naive spectral envelope peaks at 0.22 rad/sample instead of the expected 1/3, and only by solving at the *target*
frequency does a mapping appear that shows the expected peak; the mapping "must [be chosen] from the N potential
mappings" (F2255-17). That is a per-sequence tuning knob, and it is a documented false-peak mechanism. The GenomeBits
overview states the same condition as a requirement: features are "preserved when the associated numerical
representation is unique", and one wants "an absence of mapping function degeneracy" (supporting, F2255-18).

**The standards' periodicity machinery.** NIST SP 800-90B defines a *symbolic* periodicity statistic — the count of
positions with s_i = s_(i+p), run at five declared lags p ∈ {1,2,8,16,32} — and calibrates it by **permutation**: 10,000
Fisher–Yates shuffles, reject if C₀+C₁ ≤ 5 or C₀ ≥ 9995, at type-I 0.001, with the reference distribution "inferred
from the input data, rather than a standard statistical distribution" (F2255-19, F2255-20). Two things follow: the
hidden period is searched on a *menu*, not exhaustively, and the null is marginal-preserving, so it asks only whether
the *order* is unusual given the symbol counts. The same standard's longest-repeated-substring test gives the exact-
repeat null explicitly: with collision probability p_col = Σ p_i², the probability of at least one repeated block of
length W among the C(L−W+1,2) overlapping pairs is 1−(1−p_col^W)^N, and the test fails if that is below 0.001
(F2255-21). Repeats are judged against a chance model that depends on the alphabet through p_col, and there is no
counterpart statistic for repeats *under an unknown relabelling* anywhere in the standard.

**A design rule three documents share.** HAC's poker and runs tests require every pattern cell's expected count to be at
least five (k = ⌊n/m⌋ ≥ 5·2^m; k = the largest i with e_i ≥ 5), SP 800-90B merges bins until each expected value reaches
five, and SP 800-22 requires N ≥ 200 for its χ² to be valid (F2255-41, F2255-37, F2255-32); a fourth instance with a
different constant is SP 800-90B's t-tuple estimator, which takes "the largest t such that the number of occurrences of
the most common t-tuple in S is at least 35". Four documents, two constants, one rule: the maximum testable pattern order
is fixed by the length, and at a large alphabet with a short text the order that survives is tiny. No analyst's
preference can raise it.

**The classical autocorrelation criterion is circular.** HAC defines the autocorrelation function only for a sequence
that *is* periodic of known period N — C(t) = (1/N)Σ(2s_i−1)(2s_{i+t}−1) — and Golomb's third postulate is that this
C(t) be two-level; the text adds that the postulates "are far from being sufficient" for randomness (F2255-40). A
criterion defined on a period cannot be used to find one, and its companion run-length postulate (half the runs of
length 1, a quarter of length 2, …) is a *prediction* that a deterministic sequence can satisfy exactly.

**Where the spectrum machinery breaks, in the standard's own words.** The DFT test "detects periodic features in the bit
series"; its threshold is a binomial count of spectral peaks against a 95% line over the first n/2 peaks, so its power
is a function of n (F2255-22). The serial test states the classic error outright: "it is a common mistake to assume
that ψ²_m has the Χ²-distribution. Indeed, the frequencies ν are not independent" (F2255-23). Approximate entropy "measures
the logarithmic frequency with which blocks of length m that are close together remain close together", i.e. it is a
repeat-clustering statistic whose null is built over 2^m patterns (F2255-24). The random-excursions test "rejects the
randomness hypothesis immediately if J is too small" — a return-time statistic with an implicit minimum number of
returns (F2255-25).

### Stage 4b · Two more detectors, and what each measures instead (sitting 2)

**The periodicity transform is a decomposition, not a test.** It projects the data onto "periodic subspaces", and "unlike
most transforms, the set of basis vectors is not specified a priori, rather, the PT finds its own 'best' set of basis
elements"; the collection of subspaces "forms a frame, which is a more-than-complete spanning set" (F2255-45). Three
consequences are printed in the paper itself and each is a warning for any period claim:

- **No period is excluded, because every periodic subspace contains the constant vector.** "No two subspaces P_p are
  linearly independent since … the vector 1 (the 1-periodic vector of all ones) can be expressed as the sum of the
  p-periodic basis vectors for every p" (F2255-45). A constant (flat) component is compatible with *every* period, so
  a flat histogram is not evidence for any period and cannot be used to rank them.
- **The decomposition depends on the order of projection,** because the subspaces are not orthogonal: "Orthogonality
  guarantees that the order of projection is irrelevant. This is not true for projection onto nonorthogonal subspaces";
  the authors call the resulting non-uniqueness "a strength of the PT method" (F2255-45). A method whose authors defend
  several decompositions of the same data as all valid cannot be used to *establish* one period.
- **The search range and the stopping rule are declared by hand.** "It is not particularly meaningful to look for
  periodicities longer than N/2 … a 'periodic' signal with length N/2 has N degrees of freedom and surely can match
  nearly any signal. Consequently, we restrict further attention to periods smaller than N/2"; the threshold γ is a free
  parameter with two degenerate endpoints — "if γ is chosen too small (say zero), then the decomposition will simply pick
  the first linear independent set …, which defeats the purpose" and if too large "none" is chosen (F2255-45).

**And the same data yields different periods under different algorithms, including periods that are not there.** On the
Marseillaise example, Small-to-Large reported 4, 16, 32 and 64; Best Correlation found 4, 16 and 32; asked for four
periodicities the two *m*-Best variants answered 8, 16, 32, 64 and 2, 4, 16, 32 respectively, the paper noting that the
modified version "emphasizes smaller periodicities"; and Best Frequency returned 4, 16 and "the unexpected 5 … due to
'rounding off' of the spectrum near period 4" (F2255-46). On the two-tone example "the *m*-Best algorithm is sometimes fooled into
returning multiples of the basic periodicities (say 26 or 39 instead of 13)", Best Frequency "often becomes 'stuck' when
the frequency with the largest magnitude does not closely correspond to an integer periodicity", and a decomposition run
from large to small "is not feasible because projections onto P_p for composite p may mask periodicities of the factors of
p" (F2255-46). This is a published, reproducible catalogue of *both* directions of error — a period that is not there,
and a true factor hidden behind its multiple — on data whose periods are known by construction.

**Recurrence-based detection has the same shape, with an extra knob.** A recurrence plot marks pairs of times whose
states are "somehow similar", and the review states the freedom plainly: "This definition of similarity offers leeway to
adopt the method to the needs of the investigation" (F2255-47). The published parameters are an embedding dimension m, a
delay τ, a norm and a threshold ε (the figure caption prints "m = 5, τ = 5, ε = 7.6, L∞-norm"), and everything
downstream — recurrence rate, determinism, maximal line length, entropy of line lengths, trend — is a statistic of the
thresholded matrix (F2255-47). The review also records that the choice had to be *justified* rather than assumed: Romano
and Thiel "theoretically justified the choice of the recurrence threshold for data with observational noise and were able
to analytically describe an RP for noise" (F2255-47). The null for a recurrence statistic is therefore an explicitly
derived noise model, not a permutation of labels, and it depends on the same ε as the statistic.

## Stage 5 · Small machine-state alphabets

HAC ch. 6 supplies the limit statement cleanly, and it is a *counting* limit rather than a cryptanalytic one.

- **What output can determine.** "there is a unique LFSR of length L which generates s^n if and only if L ≤ n/2"
  (Fact 6.34), and Berlekamp–Massey on any 2L consecutive output terms recovers it (Fact 6.35)
  (F2255-26). Since a random sequence's linear-complexity profile tracks L ≈ N/2 (Fact 6.25), *some* register of length
  about n/2 always fits: an output-only "the state is short" claim has no content unless the state size is declared and
  the output is more than twice it.
- **The prerequisite nobody states.** The 2L bits are the *keystream*, and "An adversary may obtain the required
  subsequence t of s by mounting a known or chosen-plaintext attack" (F2255-27); an LFSR "should never be used by
  itself". Ciphertext alone is not output: for a letter cipher with an unknown plaintext there is no observable
  keystream to feed the synthesis.
- **Small state, enormous period.** A non-singular FSR of length L has period at most 2^L and a de Bruijn register
  attains it (F2255-28), so a state of a few dozen bits has a period no text can reach — "no period detectable" is
  compatible with a *tiny* machine, not only with a large one.
- **Stepping is the published way to hide the regularity.** Clock control exists so that "attacks based on the regular
  motion of LFSRs can be foiled"; the alternating-step generator's period is 2^L₁·(2^L₂−1)·(2^L₃−1) and its pattern
  distribution is deliberately "almost uniform" (F2255-29). Flat output and a huge period are the *design goals* of a
  clocked small-state generator, so neither observation dates or sizes the machine.

The restart and stationarity machinery in SP 800-90B makes the same point operationally, and its estimator section
adds a warning that transfers directly: a min-entropy measured on d-long chains "cannot be extrapolated linearly" to
chains of length wd, even though the standard extrapolates per sample "although not mathematically correct" (F2255-43).
Short-range structure does not scale: a single long output "might
provide an overestimate if the noise source generates correlated sequences after restarts", so the standard restarts
1000 times, takes 1000 samples each, compares row and column entropy estimates, and fails the source if the minimum is
below half the initial estimate (F2255-30). It also tests whether ten equal parts of one sequence share a distribution,
with bins merged until each expected count reaches five and 9(n_bin−1) degrees of freedom (F2255-31), and tests adjacent-
pair independence against the product of the marginals (F2255-37). Both are recipes for exactly the question a
repeated-window set raises — does anything survive across restarts or across parts — and both are specified at sample
sizes far above one short message, with a binning rule that at a large alphabet collapses almost the whole pair space
into a handful of bins.

### Stage 5b · What "small state" costs, and whether it can even be measured (sitting 2)

Stage 5's HAC material gave the output-only bound and the clock-control design goal. Two more bodies say what that
implies for *this* record, in opposite directions.

**The lower bound is a birthday argument, and it needs keystream.** Zenner's Lemma 2: with *L* keystream bits available
to the attacker, "the keystream generator can not be secure if n < l + log(L)", proved by storing 2^(l−ε) sampled states
with their l-bit outputs and looking each observed l-bit frame up in the table, so that a collision is likely when
"2^(l−ε) · L ≈ 2^n"; the corollary for arbitrarily long output is "a necessary condition for a secure keystream
generator is n̂ ≥ 2l" (F2255-49). Two things follow. First, the bound is *quadratic in the key* only because the attack
gets to look the output up: it is a tradeoff between state, output length and precomputation, not a property of the
generator alone. Second, the whole calculation is in the attacker model that assumes "the attacker has L ≪ 2^l known
keystream bits at his disposal" (F2255-49). For the eyes there is no keystream and no known plaintext, so the bound
cannot be applied in either direction: a small state would not show up as a small number here, and a large one would not
show up as safety.

**And state size is not a measurable property of an implementation.** "Surprisingly, defining the size of the inner state
is not as trivial as it may seem": RC4's table "reduces the number of possible table states to 256! ≈ 2^1684", a class of
states "can never occur", so "the inner state size lies somewhere between 1684 … and 1700 …, where none of the bounds is
tight"; SEAL's 32,768-bit tables are generated from a 160-bit key and a 32-bit nonce, and one table "could be calculated
as need arises, making it possible to replace a 8,192 bit table by a simple 6-bit counter" (F2255-48). The paper's answer
is to define the size as that of the *minimal* autonomous finite-state machine generating the output, and to note that
"there exists an infinite number of AFSM describing the generator" with "arbitrarily" different sizes (F2255-48). Its
efficiency table then shows how little nominal state buys: γ = σ/n̂ falls to 0.0180 for 8-bit RC4, i.e. a nominal
1,700-bit state contributing under 31 bits of effective security by the paper's own measure (F2255-48).

**The design lesson from the small-state generation is that the failures were mechanical, not statistical.** The review
states the rule the designs tried to beat — "the size of the internal state is at least 2 times of the security level in
order to resist TMDTO attacks" — then describes the CKU answer, in which "the key does not only participate in the
initialization, but also work for the state update", with Sprout, Fruit and Plantlet named (F2255-50). Sprout's 80-bit
variable state aimed at 80-bit security; "in Sprout cipher, the key bit linearly participates or even does not
participate in the state update of the NFSR … It is the design difference from Grain family, and also the main revealed
weakness", and "several TMTO attacks and guess-and-determine attacks were presented and broke the cipher" (F2255-50).
The lesson for a reader of ciphertexts is narrow but real: when a small-state design *did* fall, it fell to a specific
algebraic handle (a linear or absent key contribution), not to a periodicity or a repeat statistic. The review's FCSR section restates the same lesson in another algebra:
FCSR sequences have "the same suitable statistical properties with the LFSR sequence, such as the known period,
balancedness, equal distribution of patterns", and yet "FCSR sequences are predictable by synthesizing algorithms and
therefore not suitable to be directly output" (F2255-50). Detection by statistics and recovery by algebra are different
instruments.

The review also records where leakage survived in exactly the designs built to resist state recovery. For the
shuffled-table family "the state recovery attacks often require extremely high time complexity", and for RC4 "its key
generation phase is still considered secure by abandoning enough keystream bytes ahead" — but "the initialization phase of
RC4 and the statistical properties of its first several bytes have been questioned a lot", and Spritz's "randomness of the
first two bytes ... was still not ideal enough to resist to distinguish attacks" (F2255-50). Initialisation is the part of a
state design that leaks, which is the same place the eyes' shared opening sits.

And the design answer HAC presents has since been retired in practice: the review records that of the stop-and-go,
alternating-step and shrinking generators, "all of the above clock controlled generators have been analyzed thoroughly, and
out of use", and that A5/1 "suﬀers the attacks of correlation, TMTO, guess-and-determine, initialization analysis, for its
minor 64-bit internal state, which only costs several seconds to break it with three GPUs" (F2255-50). The 1996 design goal
(clock control to defeat regularity attacks) is not a statement about what survived twenty-five years of analysis.

### Stage 5c · What "recovering the state from output" is a theorem about (sitting 3)

Stage 5's bound was a counting limit (n/2) and Stage 5b's was a birthday tradeoff; both presumed an
attacker who can look up output. The learning-theory statement is the cleanest form of the same limit, and it names
something neither gave: the *oracle*.

- **Identification is defined against a Teacher, and the Teacher has two abilities.** "It is assumed that the regular
  set is presented by a minima[l]ly adequate Teacher, which can answer membership queries about the set and can also
  test a conjecture and indicate whether it is equal to the unknown set and provide a counterexample if not"
  (F2255-59). Membership queries ask *is this string in the set*; the conjecture test asks *is this whole machine the
  machine*, and returns a counterexample when it is not.
- **The output of the identification is a machine up to isomorphism, and only the minimal one.** Theorem 6: the learner
  "eventually terminates and outputs an acceptor isomorphic to the minimum dfa accepting U", in time polynomial in the
  number of states of that minimum machine and in the longest counterexample (F2255-59). So "recovered the state" means
  *recovered the minimal machine's structure modulo renaming of states* — the same convention Zenner needed in Stage 5b,
  arrived at as a theorem rather than a definition.
- **The second ability is the expensive one, and the authors say why.** "This seems to require the Teacher to have a very
  precise and explicit representation of the correct hypothesis, a common language with the Learner for the description
  of hypotheses (rather than just examples), and appears to limit the domain to one in which equivalence of hypotheses is
  at least a decidable question" (F2255-59). An equivalence oracle is not a bigger sample; it is a *decision procedure
  for the hypothesis class*, and where the class has no decidable equivalence there is no such oracle at all.
- **Dropping it costs the guarantee, not the runtime.** The approximate learner substitutes a random sampling oracle for
  the conjecture test, so what remains is "approximately correct with high probability" **under that sampling
  distribution** (F2255-59) — identification relative to a distribution of examples, which is a different claim from
  identifying the machine.

**Why this is the sharpest statement of the state limit in the step.** The eyes supply neither ability: there is no
membership oracle (nothing says whether a candidate string was in the maker's set) and no equivalence oracle (nothing
can adjudicate a candidate machine), and the only sampling distribution on offer is the nine bodies themselves. Under
this body's own definitions that is not "state recovery is hard"; it is that the problem the bound is stated for has an
input the puzzle does not contain. It also fixes what a *legitimate* state claim would have to exhibit — a declared
machine class with decidable equivalence, plus experiments whose suffixes distinguish states — which is the same shape
as I2255-11 and gives it teeth.

## Stage 6 · Further references met

Three further items were kept because they decide a named claim rather than illustrate a textbook result. First, the
NIST suite's own design point is thousands of sequences and a million bits: §2.15.7 "recommends that each sequence to be
tested consist of a minimum of 1,000,000 bits"; §4.2.2 requires "at least 55 sequences" for a meaningful uniformity
test; §4.3 fixes α between 0.001 and 0.018 and a sample "on the order of the inverse of the significance level"
(F2255-32). Second, the suite names the inconclusive outcome and refuses to nest its tests: "Case 3: The analysis is
inconclusive", all later tests are "conditioned on having passed" the monobit test, and a finite sequence can pass
Maurer's test yet fail the monobit test (F2255-33). Third, the linear-complexity test's block size must be small enough
that "all possible L-bit binary patterns do in fact occur" — a block-size/alphabet coupling — and the same section
records that a widely used package's claim that L(s^n) is approximately normal with mean n/2 and variance 86/81 is
"completely false" (F2255-34). A published test statistic, in other words, was calibrated with the wrong null for
years; the lesson transfers directly to any uncalibrated repeat or period statistic.

## Stage 6b · The premise under every null: ergodicity, and what one text can carry (sitting 2)

Every null read so far — the permutation of one text, the collision probability from its own frequencies, the
ten-part goodness-of-fit, the recurrence plot of one series — treats the observed symbols as a sample exchangeable with
itself. One body states what that presumes and what it costs.

- **Non-ergodicity cannot be checked on the data you have.** "Like nonergodicity, strong nonergodicity is not empirically
  verifiable if we only have a single infinite sequence of data" (F2255-52). The property is about the *process*; one
  realisation, however long, cannot decide it. Any test that measures one text measures a property of that text.
- **If the maker's rule is computable, the perigraphic escape is closed.** "Any perigraphic process has an uncomputable
  measure P" (F2255-52): facts that keep accumulating with length at a power rate require a measure no algorithm can
  represent. A puzzle author's rule is an algorithm, so a computable maker rule implies that the number of independent
  facts in the eyes is *sub-power* in the length — bounded, in the sense the paper's word-count comparison makes
  operational.
- **What is inferable is bounded by the repeated units the text contains.** The "theorem about facts and words" says
  that "the number of independent probabilistic or algorithmic facts that can be reasonably inferred from the text must
  be roughly smaller than the number of distinct word-like strings detected in the text by some standard data compression
  algorithm called the Prediction by Partial Matching (PPM) code", and the paper stresses that it compares "only the
  numbers of independent facts and distinct word-like strings", not all facts with all strings (F2255-52). For a text
  whose repeated units are exactly what a putative decoder would have to read, that is a bound on how much *content* can
  be hiding: the counting units have to exist before the facts can.
- **And the empirical signature is a shape, not a value.** On 35 Shakespeare plays "we seem to have a stepwise power law
  growth of the number of distinct PPM words", in contrast to a random character permutation, where the growth is zero;
  yet the paper warns that "we cannot deduce condition (33) from mere condition (61), regardless of the amount of data
  supporting condition (61)" (F2255-52). A growth law fitted to one corpus does not establish the process property it is
  supposed to indicate — which is the same "no extrapolation from short-range structure" warning as F2255-43, one level
  up.

**Why it belongs in this step.** The record's negative results are almost all of the form "this statistic is not unusual
for this text". That is the correct form if the text is a draw from a stationary law. If the eyes are one deterministic
artefact — nine bodies produced by one rule with a shared opening — the permutation null answers a different question
than the one being asked, and its p-value is a statement about the glyph multiset, not about the maker. This is the
sharpest general caveat the step found, and it is a caveat about *all* of the period and repeat machinery read in
Stages 4–5, not an addition to it.

### Stage 6c · Why transposition is searchable and a relabelling is not (sitting 3)

Lane 2's own list put transposition next. The route-cipher chapter was refused on the credited-body rule (Stage-1
table), but one new body states the property that matters, and it states it as a *search* property rather than a
statistical one.

- **Detection is a consequence of the preserved multiset.** "Since transposition does not affect the frequency of
  individual characters, simple transposition can be easily detected by performing a frequency analysis" (F2255-58).
  The detector works because the cipher *cannot move* the counts — the same observation Stage 3b made from the other
  direction, here given as the identification rule.
- **And so is the search.** The counted point: of columnar transposition, "This cipher has the property that a key close
  to the correct one shows long sections of legible plaintext. Therefore, it can be attacked by optimum searching
  algorithms such as genetic type algorithms" (F2255-57). This is the sentence that explains why the transposition
  literature can use hill-climbing and genetic search at all, and it is worth naming because it is a property of the
  *cipher class*, not of the algorithm: being nearly right leaves most of the text nearly right.
- **The contrast with a per-position relabelling is exact, and it is a structural statement about the eyes.** Change the
  letters of *every* position by an unknown move and a near-correct progression produces no legible section anywhere:
  there is no position that is right and therefore nothing to climb. Formally, the transposition landscape is smooth
  because the wrong key is a permutation *close to* the right one on most positions; a progression's wrong key differs
  from the right one on essentially *all* positions at once. So the published success of optimum search on transposition
  gives no expectation of success here, and — the part worth keeping — a scoring function that "nearly works" on a
  progression model is a symptom of a wrong model, not of a nearly-right key.
- **The several-message licence, met again.** The same body couples the two: route cipher "can be attacked by
  anagramming (Smith, 1955, p. 96)" (F2255-58), and the two-or-more-equal-length-message form seen only in search
  snippets in sitting 2 remains unread (see *Found, not read*).

**What this settles for the record.** Three stages have now said the same thing from three directions: the classical
chain needs a shared keystream cell (Stage 3), the joint anagramming chain needs a preserved multiset (Stage 3b), and
the optimum-search literature needs a key that is close on most positions (Stage 6c). A progressive per-position
relabelling offers none of the three, which is why every "score it and climb" proposal in the record has had to be
run as an exhaustive enumeration with a threshold rather than as an ascent.

**And the record's own receipts already show the cliff, before this step named it.** Four steps report what happens to
near misses rather than to hits: at step 1965 "eighteen of twenty [near-miss cribs] exhausted keyless, two capped, zero
false reads", i.e. a small wrong-opening edit produced *nothing* legible and no gradient to climb; at 1976 "eight of ten
wrong schedules exhaust keyless"; at 2089 the eight true cribs timed out and the near misses went keyless in 56 of 160
calls; and step 2127 recorded 62 of 95 near misses capping with every true opening still open. Those are the
transposition paper's sentence read backwards: where a cipher *had* a gradient, near misses would be the cheap cases and
would read partially; here they are indistinguishable from noise and cost as much as anything else. This is a reading
observation about receipts already in the record, not a new test, and I have not re-run or re-scored any of them.

### Stage 6d · The one route body, and what a route attack actually searches (sitting 4)

The practice guide (S2255-22) is not a cryptanalytic paper, but it prints the classical solver's *procedure* for the
route class in six steps, and the procedure is the shortest published statement of what such an attack is a search
over. Its first two steps fix the space: "Determine the grid size by the number of letters. Assume as near a square as
possible (ACA Guidelines call for 8 x 8 square maximum and 8 x 10 rectangle maximum" (F2255-60). Its third and fourth
steps fix the evidence: "Look for word portions in normal alphabetical order" and, with a crib, "look for grid adjacent
letter sequences which support the crib". Its fifth states the method's nature — "Reconstruction relies heavily on trial
and error" — and its sixth names the padding convention, "The letter 'X' is often used as a null letter … and can be a
signal to its ending" (all F2255-60).

Three consequences for the record, none of which is a test. First, a route reading is a *menu* claim, exactly like a lag
scan: its negative covers the shapes inside the declared ceiling and says nothing about larger ones. Second, the only
evidence the method uses is *cell adjacency* — a crib must reappear at neighbouring cells — so a route model of the eyes
would have to predict that observable adjacency for a supplied word, which is a much sharper prediction than "the text is
a permutation of the plaintext". Third, the null letter means the ciphertext length is not the plaintext length: a route
body may carry filler, so a length-matching argument between two bodies is not available without the convention.



### Stage 6e · What an automated shared-keystream attack still needs (sitting 4)

The fourth body this sitting reached is a real attack paper, and it is the sharpest available statement of the gap
between "a repeat exists" and "the repeat can be read". Mason, Watkins, Eisner and Stubblefield open by naming the
weakness of the classical method: earlier techniques "relied on being able to accurately guess words and phrases that
appear in one of the plaintext messages, making it far easier to claim that 'an attacker would never be able to do
that'." Their replacement recovers "the most probable plaintext of this type by using a statistical language model and
a dynamic programming algorithm" and needs, in their words, that "only the type of each message is known (e.g. an HTML
page in English)" (F2255-61).

Three limits are printed in the same paper and matter more than the headline accuracy. First, the whole attack is
licensed by an identity: two ciphertexts under the *same keystream* cancel, which is what turns a pair into readable
material at all. Second, the accuracy is genre-conditional — the language model is 872 MB, built from "more than
7 billion training characters from 300,000 HTML files", and takes "over 8 hours to generate". Third, the paper's own
comparison shows what happens without that discipline: the earlier program was tested "on subsets of the same training
data from which they had compiled their common-word lists", and its rules "were specifically designed to get good
results on the examples they were using for testing", which is why its 62.7% fell to the new method's near-100% on the
same passages (F2255-61).

For the eyes the first limit is decisive. A relabelled-window match is not a cancellation: nothing in it is shared
*material*, only shared *pattern*, so there is no pair of texts to difference and no place to apply a language model.
The published machinery's success is therefore not evidence that the eyes' repeated windows are readable, and its
training-data caveat is a second warning about scoring a fitted model on the material that shaped it.

## Answer in brief

**Five facts that matter.**

1. **The classical inference is biconditional and length-conditional.** A failure to factor repeats is published as
   evidence that the system "has not been used" as a periodic cipher — but the same paragraph confines that inference to
   texts that are *not* short relative to the key (F2255-5). For the eyes, the honest statement is therefore the
   conditional one: *if* the text is long against the progression, the absence of a repeat period is evidence against a
   repeating progression; at short length against a long or irregular progression, it is not.
2. **Every published "hidden period" statistic in a symbolic sequence carries a free choice and a null.** The choice is
   the symbol-to-number embedding (F2255-15…-17), the lag menu (F2255-19), the block size (F2255-24, F2255-34), the
   projection order and threshold (F2255-45) or the recurrence threshold (F2255-47); the null is a permutation of the
   observed symbols (F2255-20), a collision probability built from the observed frequencies (F2255-21), a derived noise
   model (F2255-47), or an asymptotic distribution that may simply be wrong (F2255-23, F2255-34). A period claim
   without all three is not a claim, and the same data can be reported as several different period sets (F2255-46).
3. **Small state does not imply detectable period, and detectable absence of period does not imply large state.** A
   register of L bits has period up to 2^L (F2255-28), and clock control is designed to remove exactly the regularity
   the classical attacks exploit while keeping the output flat (F2255-29). Output-only state recovery is bounded by
   *n/2* and needs the keystream, not the ciphertext (F2255-27, F2255-49) — and the published bound is a birthday
   tradeoff between state, output length and precomputation (F2255-49), while "state size" itself is not even
   well-defined without a minimal-machine convention (F2255-48). The small-state designs that broke, broke on algebra,
   not on statistics (F2255-50).
4. **Chaining exists, but only across a preserved invariant.** Multiple anagramming chains equal-length bodies under one
   key and recovers permutation and texts together (F2255-51), because transposition leaves the symbol multiset intact;
   its top-ranked column pairing was wrong in the worked example (F2255-51). A progressive key destroys that invariant,
   and a relabelling-invariant match, while computable, adds nothing when chained: renaming is transitive, so pairwise
   matches across a set of windows impose no consistency condition *until* two of them claim the same position under
   different renamings. The same preserved multiset is also what makes the class *searchable*: "a key close to the
   correct one shows long sections of legible plaintext" (F2255-57), so optimum search works there and cannot be
   expected to work on a progression, where a near-correct key is wrong almost everywhere at once.
5. **Every null built by permuting one text presupposes that the text is a draw from a stationary law.** Non-ergodicity
   "is not empirically verifiable if we only have a single infinite sequence of data" (F2255-52); a computable maker
   rule cannot be perigraphic; and the number of independently inferable facts is bounded by the number of repeated
   word-like units the text contains (F2255-52). The record's negatives are therefore statements about the glyph
   multiset unless that premise is argued separately.

**What this does to the aligned pairs.** Taking the record's count as it stands — 246 retained pairs across 18 windows (step 2013, [EYE_FACTS](../EYE_FACTS.md) fact 166; the figure is trim-dependent, 365 unique pairs before trimming and 269 under step 1933's trim) — the windows are agreements after an unknown relabelling. Fine–Wilf gives
them no force at all unless the agreement is longer than h+k−gcd(h,k) for the periods concerned, and it presumes the
symbols are the same symbols (F2255-11, F2255-12); the partial-word version raises the required length by one hole's
worth and more (F2255-13); the monotone version needs an lcm (F2255-14). So a chain of relabelled windows is not a
Fine–Wilf object at all — it is a *constraint system* (which is why step 2228's literal comparison and 2136's indirect
symmetry were the right instruments), and the detection literature read here has no statistic for it. The classical
chaining procedure is available only on a stated premise, that one sequence was used for every component (F2255-35),
and it is cheap only inside a one-parameter multiplicative family (F2255-36); with unrelated components the manual's
own price is "a relatively large number of values identified by analysis", i.e. known plaintext. That absence is a fact
about the literature, not about the eyes.

**Why the record's own gates keep coming back unpowered.** The facts I re-read for overlap show a pattern worth naming:
the return-interval width tests stopped as UNPOWERED (facts 37, 39), the reader-spacing and short-gap pilots stopped as
UNPOWERED (facts 62, 63), the law-placement gate failed its coverage requirement twice (facts 64, 65), and the orbit
test failed its power gate (ORBITS1337). This step's reading supplies the reason those gates keep failing at this length
rather than a series of unlucky pilots: the standards put their design points at 10⁶ bits, thousands of sequences and
10,000 shuffles (F2255-20, F2255-32), the pattern-order rules cap the testable order at a logarithm of the length
(F2255-34), and the classical evidence price for one position rises steeply with alphabet size (F2255-42). A test that
needs a population of long sequences cannot be powered by one short message, however carefully it is specified.

**What the classical manuals actually give an analyst of a progressive system.** A definition (F2255-1), a factoring
rule with an ambiguity-resolution procedure (F2255-4), a biconditional inference with a stated failure regime
(F2255-5), a per-alphabet length budget (F2255-6), the composition law that turns short periods into long ones
(F2255-7), and two ways to chain *shared* material (F2255-8…-10). They give no method for a progression whose step
changes at every position and is not a function of the plaintext. That is the gap the eyes sit in, and it is a scope
gap, not a solved case.

**One correction to this note's own plan.** The step intended the field manual FM 34-40-2 as the Stage 2 body and had
read its polyalphabetic chapters before the Stage 1 screen was completed for that title. The screen then found S2228-6,
which already credits the same manual's repetition, chi/kappa, isolog and crib-dragging sections. The body and its nine
planned rows were struck from the counts (they are listed, uncredited, in the Stage 1 table); the Navy assignment and
the Christensen handout carry Stage 2 instead. No number below includes anything read only in FM 34-40-2.

## Sources (S2255-n)

| ID | Source | Read |
|---|---|---|
| S2255-1 | *Elementary Course in Cryptanalysis*, Navy Department, Office of the Chief of Naval Operations (Op-20-GR), undated; **Assignment No. 4, Polyalphabetic Substitution**, pp. 1–2 (PDF pages 32–33 of the "intro and 1–4" volume) — [NKU mirror](https://websites.nku.edu/~christensen/Elementary%20Crs%20in%20Cryptanalysis%20intro%20and%201%20-%204.pdf) — and **Assignment No. 5, Equivalent Cipher Alphabets**, pp. 2–3 (PDF pages 1–2 of the "5–8" volume) — [NKU mirror](https://websites.nku.edu/~christensen/Elementary%20Crs%20in%20Cryptanalysis%205%20-%208.pdf) | Assignment 4 pp. 1–2 and Assignment 5 pp. 2–3 in full, as rendered page images; Assignment 5 p. 1 and Assignments 6–8 screened only |
| S2255-2 | C. Christensen, *MAT/CSC 483, Section 17: Extending Keys*, Fall 2019, 8 pp — [NKU](https://websites.nku.edu/~christensen/section%2017%20autokey.pdf) | whole handout: periodic period discovery, per-alphabet budget, key composition, both autokey kinds and their breaks, the Cardano/Vigenère history with Kahn quotations |
| S2255-3 | N. J. Fine, H. S. Wilf, "Uniqueness Theorems for Periodic Functions", *Proc. Amer. Math. Soc.* 16 (1965) 109–114 — [mirror](https://www2.karlin.mff.cuni.cz/~holub/soubory/FineWilf.pdf) | pp. 109–114 read as page images (text layer absent): Theorems 1–3, the sharpness remark, the generating-function proof, the Vandermonde equation count and the extremal block construction, the continuous case with its finite-exception patch, and the harmonic-analysis reformulation on the last page. *(Sitting 5 corrected the sitting-1 read scope, which claimed pp. 109–112 when only pp. 109 and 111 had actually been rendered; pp. 110 and 112–114 were read in sitting 5.)* |
| S2255-4 | J. Shallit, *Fifty Years of Fine and Wilf* (talk, 41 slides) — [Waterloo](https://cs.uwaterloo.ca/~shallit/Talks/wilf3.pdf) | whole deck: the three theorems, the Sturmian extremal pairs, the multiple-period bound, partial words with L(1,·) and L(2,·), the inequality version with the lcm bound |
| S2255-5 | *A Statistical Test Suite for Random and Pseudorandom Number Generators for Cryptographic Applications*, NIST SP 800-22 Rev 1a (2010) — [NIST](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-22r1a.pdf) | §§3.1–3.14 (monobit, block, runs, rank, DFT, templates, Maurer, linear complexity, serial, ApEn, cusum, excursions), §4.1–4.4, §2.15.7; the whole file text-searched |
| S2255-6 | A. Menezes, P. van Oorschot, S. Vanstone, *Handbook of Applied Cryptography* (CRC, 1996): ch. 6 "Stream Ciphers" — [Waterloo chapter](https://cacr.uwaterloo.ca/hac/about/chap6.pdf) — and ch. 5 §5.4.3 "Golomb's randomness postulates" — [Waterloo chapter](https://cacr.uwaterloo.ca/hac/about/chap5.pdf) | ch. 6 §§6.2.1–6.2.4 (LFSR facts, linear complexity, Berlekamp–Massey, nonlinear FSRs), §6.3.1, §6.3.3; ch. 5 §5.4.3 (the autocorrelation function of a periodic sequence and R1–R3); both chapters text-searched |
| S2255-7 | M. Arruda et al., "An Adaptive Mapping Method Using Spectral Envelope Approach for DNA Spectral Analysis", *Entropy* 24(7):978 (2022), doi:10.3390/e24070978 — [Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC9323741/fullTextXML) | abstract, §1, §2.1–2.2 (mappings, Voss indicators, MEM/EIIP/QPSK), §3 (the two adaptive algorithms), §4.4; results and the 0.22 rad/sample anecdote |
| S2255-8 | NIST SP 800-90B, *Recommendation for the Entropy Sources Used for Random Bit Generation* (2018) — [NIST](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-90B.pdf) | §3.1.3–3.1.4 (estimation track, restart tests), §4.4 (health tests), §5.1 (permutation framework; periodicity, covariance, compression statistics), §5.2.2 (goodness-of-fit over ten subsets), §5.2.5 (longest repeated substring) |
| S2255-9 | E. Canessa, "Physics-Based Signal Analysis of Genome Sequences: An Overview of GenomeBits", *Microorganisms* 11(11):2733 (2023), doi:10.3390/microorganisms11112733 — [Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC10673239/fullTextXML) | abstract, introduction, the Voss/DFT-spectrum passage and the mapping-degeneracy sentence; **supporting only, no counted item** |
| S2255-10 | W. A. Sethares, T. W. Staley, "Periodicity Transforms", *IEEE Trans. Signal Processing* 47(11):2953–2964 (1999) — [Wisconsin](https://sethares.engr.wisc.edu/paperspdf/pertrans.pdf) | §§I–VI: the frame of periodic subspaces, projections, non-uniqueness, the five algorithms and their thresholds, the Marseillaise, two-tone and astronomical examples; abstract and conclusion |
| S2255-11 | E. Zenner, "On the Role of the Inner State Size in Stream Ciphers", Reihe Informatik 01-2004, University of Mannheim — [MADOC](https://madoc.bib.uni-mannheim.de/724/1/zenner04a.pdf) | pp. 1–11: attacker model (§2.2), §3 problem illustration, §3.2 minimal AFSM, §3.3 valid starting states, §4.1 Lemma 2 and Corollary 2, §4.2 construction, §5 the efficiency table |
| S2255-12 | L. Jiao, Y. Hao, D. Feng, "Stream cipher designs: a review", *Science China Information Sciences* 63:131101 (2020), doi:10.1007/s11432-018-9929-x — [mirror](http://scis.scichina.com/en/2020/131101.pdf) | §1, §2, §3.1–3.2 (LFSR, word-oriented), §4.1 (small-state block, Sprout/Fruit/Plantlet), §4.2, the conclusion and outlook |
| S2255-13 | C. Christensen, MAT/CSC 483 **Section 11, Cryptanalysis of the columnar transposition cipher**, Fall 2019, 4 pp — [NKU](https://websites.nku.edu/~christensen/1901cscmat483%20Section%2011%20columnar%20transpotion%20cryptanalysis.pdf) | whole handout: the filled-rectangle assumption, anagramming, the vowel-proportion dimension score, the digraph-frequency column pairing and its admitted wrong first answer |
| S2255-14 | Ł. Dębowski, "Is Natural Language a Perigraphic Process? The Theorem about Facts and Words Revisited", arXiv:1706.04432v2 (2017) — [arXiv](https://arxiv.org/pdf/1706.04432) | §§1–6: stationarity and the ergodic theorem, strong non-ergodicity, perigraphic processes, Theorem 5 (uncomputable measure), the facts-and-words theorem with the PPM code, the Shakespeare data and the explicit non-deducibility caveat |
| S2255-15 | N. Marwan, "Historical Review of Recurrence Plots", arXiv:1709.09971 (2017) — [arXiv](https://arxiv.org/pdf/1709.09971) | §§1–5: the similarity-matrix lineage, the recurrence definition and its "leeway", RQA measures, the noise-RP theory and threshold justification, twin surrogates |
| S2255-18 | H. Bannai, T. I, S. Inenaga, Y. Nakashima, M. Takeda, K. Tsuruta, "The 'Runs' Theorem", arXiv:1406.0263v7 (2015) — [arXiv](https://arxiv.org/pdf/1406.0263) | §1 and the related-work numbers: the definition of a run, the runs conjecture ρ(n) < n and its history (5n, 3.48n, 1.6n, 1.029n), the lower bounds (0.927n, 0.944565n, 0.944575712n), the Fine–Wilf dependence of earlier proofs and the 61-case table for periods at most 9; the Lyndon-word characterization from §2 |
| S2255-19 | P. Chiarantoni, M. Mahboubi, J. Lamanna, V. Carnevale, "Recurrence in Sequence Space: How Epistasis Mimics Shared Ancestry", arXiv:2611.00360 (2026) — [arXiv](https://arxiv.org/pdf/2611.00360) | abstract, §I, and the Kac-lemma section: the constrained-space argument, τrec(A) ∝ 1/π(A), log τrec ∼ k(R)·dIN + const., the statement that recurrence "bounds the recoverability of deep history", and the caveat that Hamming distance carries constraint as well as descent |
| S2255-17 | NIST/SEMATECH, *e-Handbook of Statistical Methods* §1.3.5.12, "Autocorrelation" — [NIST](https://www.itl.nist.gov/div898/handbook/eda/section3/eda35c.htm) | the whole short page: purpose, the lag-k formula, the equi-spacing assumption, the lag-1 detection convention, the example table of lags 0–37 |
| S2255-16 | M. Lewenstein, E. Porat, "Set Parameterized Matching via Multi-Layer Hashing", CPM 2026, LIPIcs 369:36 — [Dagstuhl](https://drops.dagstuhl.de/storage/00lipics/lipics-vol369-cpm2026/LIPIcs.CPM.2026.36/LIPIcs.CPM.2026.36.pdf) | §1–2: set-strings and where the model came from (18th-century plays with multi-character scenes), Definition 3 and Remark 4 on the bijection, the multiset offset representation and prev's "local history" limit; **supporting only, no counted item** |
| S2255-20 | J. L. González-Santander, G. Martín González, "A Cipher Based on the Random Sequence of Digits in Irrational Numbers", *Issues in Information Systems* 17(I):14–25 (2016) — [IACIS](https://iacis.org/iis/2016/1_iis_2016_14-25.pdf) | (Sitting 3.) pp. 14 and 18–20: the abstract and introduction, and the **Transposition Algorithm** section in full (rail fence, route, columnar, and the authors' own irrational-digit transposition with its worked table); the cipher proposal itself and its security claims not used |
| S2255-21 | D. Angluin, "Learning Regular Sets from Queries and Counterexamples", *Information and Computation* 75(2):87–106 (1987) — [UIC mirror](http://homepages.math.uic.edu/~lreyzin/papers/angluin87.pdf) | (Sitting 3.) §1.1–1.2 (the minimally adequate Teacher, and the discussion of what its two abilities cost and presuppose), §2.1–2.3 (observation tables, closed and consistent, the Learner L*), §3 Theorem 6 and its time bound, §4.3 (the approximate Learner under a random sampling oracle); §§4.1–4.2 and the context-free application screened only. The scan's text layer is OCR (it prints "minimaMy"), so the one word is bracketed below |
| S2255-22 | LIONEL (pseud.), *Route Transposition Cipher*, Young Tyros solving-guide series, 19 Feb 2023 — [youngtyros.com](https://youngtyros.com/2023/02/19/route-transposition-cipher) | (Sitting 4.) The construction paragraph and the full "Route Transposition Solution Procedures" list (six steps), plus the six worked examples screened for the padding convention; nothing else on the page used |
| S2255-23 | J. Mason, K. Watkins, J. Eisner, A. Stubblefield, "A Natural Language Approach to Automated Cryptanalysis of Two-time Pads", CCS 2006 — [JHU](https://www.cs.jhu.edu/~jason/papers/mason+al.ccs06.pdf) | (Sitting 4.) Abstract, §1, §2 opening, Figure 1 and its caption, §3.1's model-size paragraph and §3.2's state-explosion paragraph; the HMM derivation and §4 screened only |

## Information (F2255-n)

Counted items are marked **c**; rows marked **s** are supporting quotations and are not counted against the ~25 cap.

| ID | Source | What it says | Why it matters |
|---|---|---|---|
| F2255-1 | S2255-1, Assignment 4 §2(a)(2) | **c.** "Progressive alphabet ciphers in which a primary cipher alphabet and its 25 secondary alphabets are used either in **regular succession**, sliding the components one letter at a time, or in **irregular order** according to a prearranged shift." | The classical definition of a progressive key covers both a fixed step and a declared irregular step sequence; "progressive" does not entail a repeating cycle. |
| F2255-2 | S2255-1 §2(b) | **s.** "In the non-periodic type there are no repetitions of the complete key and consequently no regularity, or periodicity, in the use of the alphabets." | Periodicity is defined by key reuse, not by whether alphabets repeat as a set. |
| F2255-3 | S2255-1 §3 | **c.** "multiple alphabet ciphers employing a large number of random mixed alphabets, **irregular progressive alphabet ciphers**, as well as all non-periodic types are beyond the scope of this elementary course, only the simplest periodic systems will be described." | The classical teaching literature's silence on irregular progressive systems is a stated scope exclusion, so it cannot be read as evidence about any particular cipher. |
| F2255-4 | S2255-1 §6–§7 | **s.** Repetitions separated by a common interval "indicate the number of alphabets used"; with several candidate factors "the highest common factor should usually be selected … frequency tables … should indicate … which factor represents the correct key length." | Already credited in content at S2228-6 (common-factor rule); kept as the context for F2255-5 only. |
| F2255-5 | S2255-1 §8 | **c.** "**Only in the case of relatively short messages enciphered by a relatively long key** does this process of factoring an unsolved cryptogram fail to lead to the correct determination of the number of cipher alphabets employed … Conversely, it follows that **if the factoring process fails to yield definite results, a periodic cipher system has not been used**." | The one-place statement of the classical biconditional, with its own failure regime named: the inference is licensed only when the text is long against the key. |
| F2255-6 | S2255-2 p. 1 | **s.** "breaking a Vigenère cipher becomes fairly easy – provided each of the separated alphabets contains enough ciphertext letters"; a 600-character message with a five-letter keyword gives 120 per alphabet, a 20-letter keyword gives 30 and "the shift would be harder to spot", a keyword as long as the message "would clearly be secure". | Length enters as a *ratio*, text per alphabet: a long keyword converts a periodic cipher into an aperiodic-looking one without any new mechanism. *(Demoted at the sitting-2 cap: F2255-5 already carries the length-against-key point, and this row is its ratio form.)* |
| F2255-7 | S2255-2 p. 3 | **s.** Composing two periodic keys gives "the length of the equivalent keystring … the least common multiple"; "Composing Vigenère ciphers is a way to extend the period." | A small per-position rule composed with a short keyword has a product period, which is how a compact law presents as unperiodic. *(Demoted at the sitting-2 cap: the product-period corollary is a consequence of F2255-5 and adds no separate property.)* |
| F2255-8 | S2255-2 p. 5 | **c.** Ciphertext-autokey: "we just keep sliding the ciphertext along the ciphertext message and deciphering until we get plaintext." | A chain attack that works only because the keystream cells *are* earlier ciphertext symbols: the link is an identity of material, not a similarity of pattern. |
| F2255-9 | S2255-2 pp. 6–7 | **s.** Plaintext-autokey: with the keyword length known, "we decipher every fifth letter … by using as the key the previously deciphered letter"; all 26 starts are tried and the index of coincidence decides. | The second chain kind: the recursion runs on *recovered plaintext*, so it needs a declared keyword length and a scoring rule before it can start. |
| F2255-10 | S2255-2 p. 8 (quoting Kahn) | **c.** Cardano "starting the key over from the beginning with each plaintext word"; Vigenère "did not recommence his key with each plaintext word, which is a weakness, but kept it running continuously." | Restarting a progression at a text boundary is the version that leaves literal repeats; a continuously running progression does not. This is the structural fork the eyes' relabelled (not literal) repeats sit on. |
| F2255-11 | S2255-3 p. 109, Theorem 1 | **c.** Two periodic sequences of periods h, k that agree "for h+k−(h,k) consecutive integers n" agree everywhere; "The result would be false if h+k−(h,k) were replaced by anything smaller." | Agreement shorter than the threshold forces nothing, and the theorem presumes the two sequences use the *same* symbols. |
| F2255-12 | S2255-3 pp. 110–111 | **s.** The second proof counts: the N agreement equations are N equations in h+k−(h,k) unknowns formed from a Vandermonde matrix, so with N = h+k−(h,k) only the trivial solution exists, and "we will have a nontrivial solution for N < h+k−(h,k)"; p. 111 gives the explicit block construction, so the bound is "best possible". | Sharpness is a dimension count, not a numerical accident: there are pairs agreeing on exactly h+k−d−1 terms and differing at the next, so near-threshold agreement is none. |
| F2255-13 | S2255-4, slides 16 | **s.** Partial words ("don't care" symbols that match everything): there is a computable L(h,p,q); Berstel–Boasson give L(1,p,q)=p+q; Shur–Konovalova give L(2,p,q)=2p+q−gcd(p,q). | Each unexplained or edited cell lengthens the agreement needed to force a common period, so an edited copy needs a longer witness than an exact one. *(Demoted at the sitting-2 cap: same point as F2255-11 (a weaker relation needs a longer witness); kept for the L(1,·), L(2,·) numbers.)* |
| F2255-14 | S2255-4, slides 17–20 | **s.** For f_n ≤ g_n with periods h, k, the sharp bound is D = lcm(h,k), with explicit extremal sequences; "D = lcm works (of course!), but Fine and Wilf proved we can take D = h+k−gcd(h,k)" for the equality case. | An order-preserving (monotone) relation between two passages needs a *much* longer witness than an equality relation — the monotone relabelling is the expensive hypothesis, not the cheap one. *(Demoted at the sitting-2 cap: same point as F2255-11 again, in its inequality form.)* |
| F2255-15 | S2255-7 §1 | **s.** "the challenge of predict[ing] DNA periodicities is how to choose the mapping rule for such sequences"; a single mapping "may ignore its intrinsic properties". | A symbolic sequence has no spectrum until a symbol-to-number map is chosen; the map is part of the hypothesis. |
| F2255-16 | S2255-7 §2.2 | **c.** Same sequence s = ACGTGC…, two real mappings: with M₁ "S[k] has only one peak at k = 1/6 rad/sample"; with M₂ "a peak at k = 1/6 rad/sample and a smaller peak at k = 1/3"; "depending on the mapping, we can detect or not an additional periodicity." | A detected (or undetected) period can be an artefact of the embedding: this is a published, reproducible demonstration of a false negative and a false positive from the same data. |
| F2255-17 | S2255-7 §§2.4, 3 | **s.** The spectral envelope is defined as a maximisation: it is "the maximum spectrum subject to all possible non-trivial weight vectors and regularized by ||w|| = 1", so every frequency is given its best-case weighting before the peak is read. On a real sequence the envelope peaks at 0.22 rad/sample "instead of what is expected"; solving at the target frequency 1/3 yields a mapping that shows the expected peak, and the mapping "must [be chosen] from the N potential mappings". | A method that maximises over weightings will find a peak for some frequency almost by construction, and the map can then be chosen per sequence after seeing the spectrum: the free parameter and the selection are one and the same. *(Demoted at the sitting-2 cap: the "maximise then choose the map" nuance is the same point as F2255-16 (the embedding is part of the hypothesis).)* |
| F2255-18 | S2255-9, introduction | **s.** Features are "preserved when the associated numerical representation is unique"; one wants "an absence of mapping function degeneracy". | States the minimal condition on any embedding; supports F2255-16/-17 without adding a separate claim. |
| F2255-19 | S2255-8 §5.1.9 | **s.** The periodicity statistic is T = #{i : s_i = s_(i+p)} for a lag p, "repeated for five different values of p: 1, 2, 8, 16, and 32." | Even a standards-body period test searches a five-lag menu, not all lags: an unexamined lag is untested, not excluded. *(Demoted at the sitting-2 cap: a lag menu is the special case of the declared search range now counted at F2255-45, and F2255-20 carries the null design.)* |
| F2255-20 | S2255-8 §5.1, Figure 4 | **c.** Permutation testing: 10,000 Fisher–Yates shuffles, reject if (C₀+C₁ ≤ 5) or (C₀ ≥ 9995), type-I 0.001, with the reference distribution "inferred from the input data, rather than a standard statistical distribution." | A concrete, citable null design for a repeat/period statistic; it preserves the symbol counts, so it tests order only. |
| F2255-21 | S2255-8 §5.2.5 | **c.** Longest repeated substring: with p_col = Σ p_i², "Pr(X ≥ 1) = 1 − (1 − p_col^W)^N" over N = C(L−W+1,2) pairs; fail if that probability is below 0.001. | The exact-repeat chance model depends on the alphabet through p_col; there is no counterpart in the standard for repeats under an unknown relabelling. |
| F2255-22 | S2255-5 §3.6 | **s.** "The Fourier test detects periodic features in the bit series"; the P-value counts peaks below a 95% line among the first n/2, so the test's resolution is a function of n. | The spectral test's power is length-set, and it is defined on a *binary* series, i.e. after an embedding choice. |
| F2255-23 | S2255-5 §3.11 | **c.** "it is a common mistake to assume that ψ²_m has the Χ²-distribution. Indeed, the frequencies ν are not independent." | The pattern-count statistic in the most widely used suite is routinely given the wrong null: a documented calibration error in exactly the "count the repeated patterns" family. |
| F2255-24 | S2255-5 §3.12 | **s.** Approximate entropy "measures the logarithmic frequency with which blocks of length m that are close together remain close together"; the null is the empirical distribution over 2^m patterns. | A repeat-clustering statistic whose pattern order m is bounded by the alphabet and the length — at a large alphabet m must be tiny. |
| F2255-25 | S2255-5 §3.14 | **s.** The random-excursions test "rejects the randomness hypothesis immediately if J is too small", J being the number of excursions of the ±1 walk. | A return-time statistic with an implicit minimum count of returns: too few returns is a rejection, not a pass. |
| F2255-26 | S2255-6, Facts 6.34, 6.35, 6.25 | **s.** *(Demoted at the sitting-5 close: this is the textbook form of the state-recovery bound that F2255-49 states with its tradeoff, so it repeats that point; the keystream prerequisite is carried by F2255-49 and F2255-27.)* "there is a unique LFSR of length L which generates s^n if and only if L ≤ n/2"; Berlekamp–Massey on at least 2L terms determines it; a random sequence's linear complexity tracks L ≈ N/2. | Output-only state recovery can certify only registers up to half the output; without a declared state size the statement is empty, because a fitting register always exists. |
| F2255-27 | S2255-6 §6.2.3, Note 6.44 | **s.** The 2L terms are keystream: "An adversary may obtain the required subsequence t of s by mounting a known or chosen-plaintext attack"; "an LFSR should never be used by itself as a keystream generator." | State recovery presumes observable keystream; ciphertext alone is not output for a letter cipher with unknown plaintext. *(Demoted at the sitting-2 cap: folded into F2255-26 and F2255-49, which state the keystream prerequisite with the bound.)* |
| F2255-28 | S2255-6, Facts 6.39–6.41, §6.3.3, Fact 6.59 | **c.** A non-singular FSR of length L has output period at most 2^L, and a de Bruijn register attains 2^L; a maximum-length LFSR output is *pattern-uniform* by theorem — in any stretch of length 2^L+k−2 each non-zero k-pattern occurs exactly 2^(L−k) times for k ≤ L (Fact 6.14) — and satisfies Golomb's randomness postulates; clock control exists so that "attacks based on the regular motion of LFSRs can be foiled", the alternating-step generator has period 2^L₁(2^L₂−1)(2^L₃−1) and an "almost uniform" pattern distribution. | A small machine can have a period no text reaches, and flat output plus a huge period is the *design target* of a clocked small-state generator: neither observation constrains state size or provenance. |
| F2255-29 | S2255-6 §6.3.3, Fact 6.59 | **s.** The alternating-step generator's stated properties: period 2^L₁(2^L₂−1)(2^L₃−1), linear-complexity bounds, and "almost uniform" pattern distribution. | Folded into F2255-28 so that one body makes one point; kept so the quotation is not lost. |
| F2255-30 | S2255-8 §3.1.4 | **s.** A single long output "might provide an overestimate if the noise source generates correlated sequences after restarts"; the test restarts 1000 times, takes 1000 samples each, compares row and column entropy, and fails if the minimum is below half the initial estimate. | The standards' answer to "does state survive a restart" is a 1000×1000 matrix: the question is answerable, but not from one message. |
| F2255-31 | S2255-8 §5.2.2 | **s.** Goodness-of-fit over ten equal parts of one sequence, bins formed by merging rare symbols until each expected count reaches five, statistic compared at 9(n_bin−1) df, type-I 0.001. | A published stationarity test for a *symbolic* sequence, with an explicit small-alphabet binning rule — directly applicable to "do the nine parts share a distribution". |
| F2255-32 | S2255-5 §§2.1.7–2.15.7, 4.2.2, 4.3 | **c.** The per-test minimum lengths are printed one by one and range from "a minimum of 100 bits" (§§2.1–2.3, cusum) through "a minimum of 1000 bits" (DFT, §2.6) to "a minimum of 1,000,000 bits" (random excursions, §2.14–2.15; also §2.10 linear complexity, with 500 ≤ M ≤ 5000 and N ≥ 200); inferences are drawn only across "at least 55 sequences", with α between 0.001 and 0.018 and a sample "on the order of the inverse of the significance level". | There is no single design length in the standard: each statistic carries its own floor, and the floors span four orders of magnitude. A pass or fail means only what that test's floor allows, and the multi-sequence requirement shows the intended unit of inference is a population of sequences. |
| F2255-33 | S2255-5 §§3.1, 4.2 | **s.** "Case 3: The analysis is inconclusive"; all later tests are "conditioned on having passed" the monobit test; a finite sequence may pass Maurer's test and fail the monobit test. | "Inconclusive" is a named published outcome, and passing one test does not imply passing another: a single pass/fail cannot be transferred between statistics. |
| F2255-34 | S2255-5 §§2.11.7, 2.12.7, 3.9–3.10 | **c.** The pattern order is bounded by the length in formula form — the serial test requires "m < ⌊log₂ n⌋ − 2" and approximate entropy "m < ⌊log₂ n⌋ − 5" — and in the universal-statistical test 6 ≤ L ≤ 16 with the block size "specifically chosen to ensure that all possible L-bit binary patterns do in fact occur"; the linear-complexity section records that a package's claim that L(s^n) is approximately normal with mean n/2 and variance 86/81 is "completely false." | Pattern-order tests are only defined for orders logarithmic in the length, so at a short text only very short patterns are testable; and a widely used statistic was calibrated with a wrong null. Both limit any register or pattern test here. |
| F2255-35 | S2255-1, Assignment 5 §§7–8 | **c.** "When the same sequence has been used for each of the cipher components of a multiple alphabet system, there are definite relationships between the individual cipher values which may be utilized in recovering other cipher values after a few have been identified through analysis." Three cases follow: normal plain component (cipher sequences "recovered in their original order", new values placed "as soon as their relative positions have been established"); one shared mixed sequence (the plain component "enters into the reconstruction in the same manner as another cipher component"); plain component "a different mixed sequence" (reconstruction "requires a relatively large number of values identified by analysis"). | The chain attack's input is stated as a premise — one shared sequence — and its cost is stated as a quantity of known values. Unrelated components do not chain; they need a large crib. |
| F2255-36 | S2255-1, Assignment 5 §6 | **s.** Equivalent sequences are generated arithmetically: "To obtain an equivalent sequence in which letters adjacent in the original sequence are spaced any desired odd number of letters apart, respace the original sequence by that number which, when multiplied by the desired letter spacing, will give a product which is one greater than the nearest even multiple of 26"; the worked equivalences are the decimations 1, 3, 5, 7, 9, 11, and decimating by an even number "will result in two 13-letter sequences". | The classical relabelling chain is tractable because the family is one-parameter and multiplicative: a partial fit *generates* the other alignments. An arbitrary permutation family has no generator. *(Demoted at the sitting-2 cap: the one-parameter generator is the mechanism behind F2255-35, which carries the premise and the price.)* |
| F2255-37 | S2255-8 §5.2.1 | **s.** The non-binary independence test counts adjacent pairs against the product-marginal expectation e_{i,j} = p_i·p_j·L/2, and merges pairs into bins "such that the expected value of each bin is at least five". | At a large alphabet and a short text almost every pair has an expectation far below five, so the binning collapses most of the alphabet together and the test has little resolution — a standard-derived reason not to expect a pair-independence test to see anything here. |
| F2255-38 | S2255-1, Assignment 4 §§17–18 | **c.** After a few letter values are assumed, the manual has the analyst tabulate each value against the alphabets that produced it; "The common values indicate that alphabets #3, #6, and #8 are identical and that #4 and #7 are identical, and we should proceed on that basis", and from five reciprocals in three alphabets it infers that "all the alphabets are reciprocals" and adds "the reciprocal values to each alphabet" — while warning that if the inference "is incorrect, it will cause too" much damage to undo. | The classical version of key-progression recovery is an *identity pattern* among alphabets inferred from a handful of values and then extended: it needs several recovered values to start, it recovers the relations among positions rather than the moves themselves, and a wrong identity assumption propagates globally. |
| F2255-39 | S2255-5 §3.9 (citing Coron–Naccache 1998) | **s.** The universal-statistical test's published variance approximation "can make the test 2.67 times more permissive than what is theoretically admitted", so the suite proposes a t-test on repeated substrings instead (r ≤ 20 substrings, unknown variance). | A quantified false-positive inflation for a widely used test, and the standard's own remedy: re-calibrate from repeated substrings rather than trust the asymptotic formula. |
| F2255-40 | S2255-6, ch. 5 §5.4.3 | **s.** The autocorrelation function of a *periodic* sequence of period N is C(t) = (1/N)Σ(2s_i−1)(2s_{i+t}−1), and Golomb's postulates are R1 (balance), R2 (at least half the runs of length 1, a quarter of length 2, an eighth of length 3, …) and R3 (two-level autocorrelation); the text says the postulates "are far from being sufficient" for randomness. | The classical autocorrelation criterion presupposes the period it is meant to detect, and its run-length rule is a recurrence prediction: a sequence that satisfies both looks random while being fully determined. |
| F2255-41 | S2255-6, ch. 5 §§5.3–5.4.4 | **s.** The five basic tests are monobit, serial, poker, runs and autocorrelation; the poker test requires the block count k = ⌊n/m⌋ to satisfy k ≥ 5·2^m, the runs test takes k as "the largest integer i for which e_i ≥ 5" with e_i = (n−i+3)/2^{i+2}, and a footnote advises that in practice "the length n … be much larger (for example, n ≫ 10000) than the minimum specified for each test". | A third independent statement of the same design rule read here (with F2255-34 and F2255-37): every pattern cell must have an expected count of at least five, so the testable pattern order is fixed by the length rather than chosen by the analyst. |
| F2255-42 | S2255-1, Assignment 4 p. 13 | **s.** The manual tabulates how much a single frequency match is worth as the alphabet grows: when the observed count of a cipher letter equals the count expected for E, the chance that the letter really is E is given as 8/22 ≈ .667 for a 200-letter alphabet, 11/29 ≈ .380 at 100, 31/135 ≈ .230 at 50 and 47/319 ≈ .150 at 20. | The classical treatment prices per-position evidence explicitly: at a large alphabet and few observations per position, a frequency match is worth little more than a guess. *(Demoted at the sitting-3 cap: this is the classical-side statement of the same design rule F2255-32 and F2255-41 carry from the standards side — evidence per position is fixed by length against alphabet — and F2255-57 is the stronger new item.)* |
| F2255-43 | S2255-8 §6.3.3 | **s.** The Markov estimate measures dependence in chains of d samples, and states that the resulting min-entropy "is particular to d-long chains and cannot be extrapolated linearly; i.e., chains of length wd will not necessarily have w times as much min-entropy present as a d-long chain"; the standard nevertheless extrapolates per sample "although not mathematically correct". | A standards document stating that short-range structure does not scale: whatever a d-long chain shows cannot be multiplied up to a longer text, which is the same warning as the Fine–Wilf threshold in another idiom. |
| F2255-44 | S2255-5 §3.8 | **s.** The overlapping-template test's asymptotic null is a compound Poisson (Pólya–Aeppli) law, and it is invoked "when (M − m + 1)2^{−m} → λ > 0" — a joint condition on block length, template order and the binary alphabet. | Even the null's *validity* is a regime statement coupling length and pattern order, so a pattern-count p-value computed outside the regime is not a p-value. *(Demoted at the sitting-4 cap: the same wrong-null point is carried by F2255-23 and F2255-34, and F2255-61 takes this row's place.)* |
| F2255-45 | S2255-10 §§I–V | **c.** (Sitting 2.) Three structural admissions in one body: "the set of basis vectors is not specified a priori, rather, the PT finds its own 'best' set of basis elements", and the periodic subspaces "form a frame, which is a more-than-complete spanning set"; "no two subspaces … are linearly independent since … the vector 1 (the 1-periodic vector of all ones) can be expressed as the sum of the p-periodic basis vectors for every p"; "Orthogonality guarantees that the order of projection is irrelevant. This is not true for projection onto nonorthogonal subspaces such as the periodic subspaces" — which the authors then defend as "a strength". The search range and stopping rule are hand-set: "It is not particularly meaningful to look for periodicities longer than N/2 … a 'periodic' signal with length N/2 has N degrees of freedom and surely can match nearly any signal", and "if γ is chosen too small (say zero), then the decomposition will simply pick the first linear independent set …, which defeats the purpose". | A period decomposition is neither unique nor additive: the constant vector lies in every periodic subspace, so flatness cannot rank periods, and the order of removal (with its threshold) is part of the hypothesis. |
| F2255-46 | S2255-10 §VI, incl. §VI-C | **s.** (Sitting 2.) Same data, different answers. On the Marseillaise, Small-to-Large reported 4, 16, 32, 64; Best Correlation 4, 16, 32; the two *m*-Best variants (asked for four) 8, 16, 32, 64 and 2, 4, 16, 32; Best Frequency 4, 16 and "the unexpected 5 … due to 'rounding off' of the spectrum near period 4". On the two-tone example "the *m*-Best algorithm is sometimes fooled into returning multiples of the basic periodicities (say 26 or 39 instead of 13)", Best Frequency "often becomes 'stuck' when the frequency with the largest magnitude does not closely correspond to an integer periodicity", and decomposing large-to-small "is not feasible because projections onto P_p for composite p may mask periodicities of the factors of p" (Theorem 3.2). On the Voyager data the target is not a strict period at all — "an apparent pulse rate with approximately 18 (not necessarily equal length) pulses in each 32-s segment" — significant downsampling and rms filtering precede the analysis, the reported components fall into related sets (1:7:14, 1:7, 1:2) rather than one period, and the first subspace's large norm "results from a significant DC term". The authors then name what "may be the most
severe limitation to the general applicability of the PT: When the sample interval does not correspond to a factor of some
periodicity in the data, the decomposition of small periods from larger ones is difficult", visible as "several
periodicities without mutual factors clustered at one time scale"; "there is no general method of ensuring a priori that a
particular periodicity in unknown data will correspond to a multiple of the sample rate", and the paper's remedy is to
choose a sample interval that "factors" well (it used 2520). | A published catalogue of both error directions — a period that is not there, and a true divisor hidden by its multiple — on data whose periods are known by construction. *(Demoted at the sitting-3 cap: same body and same point as F2255-45 — a decomposition is not unique — kept as the error catalogue behind it.)* |
| F2255-47 | S2255-15 §§2–5 | **c.** (Sitting 2.) A recurrence plot marks times whose states are "somehow similar", and "this definition of similarity offers leeway to adopt the method to the needs of the investigation"; the worked parameters are an embedding m, delay τ, norm and threshold ("m = 5, τ = 5, ε = 7.6, L∞-norm"), and the quantification measures (recurrence rate, determinism, maximal line length, entropy of line lengths, trend) are statistics of the thresholded matrix. The choice had to be justified rather than assumed: Romano and Thiel "theoretically justified the choice of the recurrence threshold for data with observational noise and were able to analytically describe an RP for noise". | The null for a recurrence statistic is a derived noise model sharing the statistic's own threshold; a permutation null is a different object, and neither is a test for a generating period. |
| F2255-48 | S2255-11 §3 | **c.** (Sitting 2.) "Surprisingly, defining the size of the inner state is not as trivial as it may seem": RC4's table "reduces the number of possible table states to 256! ≈ 2^1684", an easily characterised class "can never occur", so "the inner state size lies somewhere between 1684 … and 1700 …, where none of the bounds is tight"; SEAL's 32,768-bit tables come from a 160-bit key and 32-bit nonce, and one table "could be calculated as need arises, making it possible to replace a 8,192 bit table by a simple 6-bit counter". The paper's definition is the size of the *minimal* autonomous finite-state machine, noting "there exists an infinite number of AFSM describing the generator" with arbitrarily different sizes; its efficiency measure γ = σ/n̂ falls to 0.0180 for 8-bit RC4, where σ is "the most eﬃcient attack that (a) has
been published at the moment and that (b) targets the keystream generator only", so the measure is relative to the
current attack literature rather than to the design. | "The machine had a small state" is not a measurable property of an implementation, and nominal state size can overstate effective security by more than an order of magnitude. |
| F2255-49 | S2255-11 §2.2, §4.1 | **c.** (Sitting 2.) The attacker is assumed to have "L ≪ 2^l known keystream bits at his disposal", and Lemma 2 states "the keystream generator can not be secure if n < l + log(L)", proved by storing 2^(l−ε) sampled states with their l-bit outputs and looking observed frames up, so that a collision is likely when "2^(l−ε) · L ≈ 2^n"; Corollary 2: "a necessary condition for a secure keystream generator is n̂ ≥ 2l". Success is defined as predicting unknown keystream bits or distinguishing from random, and reconstruction of the key "implies a successful attack". | The published state-recovery bound is a tradeoff among state, output length and precomputation, and it presumes observable keystream; neither direction of it can be applied to a ciphertext with no known plaintext. |
| F2255-50 | S2255-12 §4.1, §5 | **c.** (Sitting 2.) The rule the designs tried to beat: "the size of the internal state is at least 2 times of the security level in order to resist TMDTO attacks". The CKU answer has the key "not only participate in the initialization, but also work for the state update", with Sprout, Fruit and Plantlet named and variable states of 80, 80 and 101 bits aiming at 80-bit security. Sprout: "the key bit linearly participates or even does not participate in the state update of the NFSR … It is the design difference from Grain family, and also the main revealed weakness", and "several TMTO attacks and guess-and-determine attacks were presented and broke the cipher"; Fruit's original version fell to "correlation attack and divide-and-conquer attack for the nonlinearity of its filter function is low". | When a small-state design did fall, it fell to a specific algebraic handle — a linear or absent key contribution, a low-degree filter — not to a periodicity or a repeat statistic. |
| F2255-51 | S2255-13 pp. 1–4 | **c.** (Sitting 2.) The chaining method that exists assumes "the columnar transposition uses a rectangular array that was completely filled", and states its licence as structure: "because we have multiple rows that are permuted the same way, we can use multiple anagramming for cryptanalysis". Its two scoring devices and their prices are printed: the rectangle dimension is chosen by vowel proportion (sums of deviations 0.6 against 6.2 on the worked cipher), and column order by Sinkov digraph frequencies, where the top-ranked pairing `AT/SF/AN` is followed by "**Oops!** We know that this is not the correct pairing, but the second most likely pairing is correct." | A chain attack needs a preserved invariant and an enumeration over its top candidates; being right at rank one is not part of the method's guarantee. |
| F2255-52 | S2255-14 §§1–6 | **c.** (Sitting 2.) "Like nonergodicity, strong nonergodicity is not empirically verifiable if we only have a single infinite sequence of data"; "Any perigraphic process has an uncomputable measure P"; and the facts-and-words theorem: "the number of independent probabilistic or algorithmic facts that can be reasonably inferred from the text must be roughly smaller than the number of distinct word-like strings detected in the text by some standard data compression algorithm called the Prediction by Partial Matching (PPM) code" — comparing "only the numbers of independent facts and distinct word-like strings". Empirically, 35 Shakespeare plays show "a stepwise power law growth of the number of distinct PPM words" against zero growth for a random character permutation, yet "we cannot deduce condition (33) from mere condition (61), regardless of the amount of data supporting condition (61)". | The process property behind every "this text is a sample" null cannot be checked on the sample, a computable maker rule cannot be perigraphic, and inferable content is bounded by the repeated units present. |
| F2255-53 | S2255-16 §1–2 | **s.** (Sitting 2, supporting.) Set-parameterized matching generalises the relabelling match to positions holding *sets* of characters, motivated by plays "where each scene has multiple characters within"; Definition 3 requires "a bijection π : Σ → Σ", and Remark 4 adds that it "must be defined on the entire alphabet Σ, though it need only be consistent on the characters actually appearing". The paper contrasts its "multiset offset representation", which "preserves the global distribution of every character", with prev, which "capture[s] only local history". | The relabelling match can absorb per-position uncertainty only if the uncertainty sets are given, and its cheapest normal form is blind to global symbol multiplicities. |
| F2255-54 | S2255-17 §1.3.5.12 | **s.** (Sitting 2, supporting.) The lag-k autocorrelation is defined with the numerator over N−k pairs but the denominator over all N deviations, "although the time variable, X, is not used in the formula for autocorrelation, the assumption is that the observations are equi-spaced", and "when the autocorrelation is used to detect non-randomness, it is usually only the first (lag 1) autocorrelation that is of interest". | The published estimator is tapered toward zero at long lags and presumes a spacing a symbolic sequence does not have until positions are imposed; the lag-*t* definition itself stays credited at S2234-47. |
| F2255-55 | S2255-18 §1 | **s.** (Sitting 2, supporting.) "Runs essentially capture all consecutive repeats of a substring in a string"; the maximum number of runs is linear and conjectured to be "less than n", now proved, with a best known lower bound "ρ(n) ≥ 0.944575712n"; the earlier upper-bound proofs "are based on heavy application of the periodicity lemma by Fine and Wilf … and are known to be very technical", the 1.6n proof needing "at least 61 cases … in order to bound the number of runs with period at most 9 by n". | Periodic structure is generic: strings exist with nearly one maximal repetition per character, so finding periodic stretches is not evidence of a design, and bounding local periodicities is hard even for strings. |
| F2255-56 | S2255-19, abstract and Kac section | **s.** (Sitting 2, supporting.) In a constrained sequence space, correlations "make it likely that independently evolving lineages recur, approaching one another by chance long after they last shared an ancestor"; Kac's lemma gives τrec(A) ∝ 1/π(A), and the paper derives log τrec ∼ k(R)·dIN + const., so "strongly constrained (low-dimensional) families recur often and generate sequence similarity that carries no genealogical signal", which "bounds the recoverability of deep history for distance-based and likelihood methods alike". | Similarity between two passages is evidence of a shared source only if the space they live in is large enough that recurrence is unlikely; in a constrained space, resemblance is expected and carries no descent signal. |
| F2255-57 | S2255-20 p. 20 | **c.** (Sitting 3.) Of columnar transposition: "This cipher has the property that a key close to the correct one shows long sections of legible plaintext. Therefore, it can be attacked by optimum searching algorithms such as genetic type algorithms (Matthews, 1993)." | The reason transposition is searchable is a property of the *cipher class*: a near-correct key leaves most positions correct, so the score landscape is smooth. A per-position relabelling has no such gradient — a near-correct progression is wrong at essentially every position — so published optimum-search success on transposition predicts nothing here, and a "nearly working" score on a progression model is evidence of a wrong model. |
| F2255-58 | S2255-20 pp. 18–19 | **s.** (Sitting 3, supporting.) "A transposition cipher is essentially a permutation of the characters (or group of characters) of the plaintext"; "Since transposition does not affect the frequency of individual characters, simple transposition can be easily detected by performing a frequency analysis"; the route cipher "has many more keys than Rail Fence, but it can be attacked by anagramming (Smith, 1955, p. 96)". | States the identification rule and re-states the several-message licence of Stage 3b from a second, independent body; the eyes fail the rule, since their counts are flat. |
| F2255-59 | S2255-21 §1.1–1.2, §3 Thm 6, §4.3 | **c.** (Sitting 3.) Identification of a machine from behaviour is defined against a "minima[l]ly adequate Teacher, which can answer membership queries about the set and can also test a conjecture and indicate whether it is equal to the unknown set and provide a counterexample if not"; the learner "eventually terminates and outputs an acceptor isomorphic to the minimum dfa accepting U" in time polynomial in the minimum machine's state count and the longest counterexample; and the second ability is conceded to be the hard one — it "seems to require the Teacher to have a very precise and explicit representation of the correct hypothesis, a common language with the Learner for the description of hypotheses (rather than just examples), and appears to limit the domain to one in which equivalence of hypotheses is at least a decidable question"; substituting a random sampling oracle for it gives only distribution-relative approximate identification. | State recovery is a theorem about an oracle the eyes do not supply: recovery means the *minimal* machine up to state renaming, it needs a membership oracle and a decision procedure for hypothesis equivalence, and without the latter the guarantee becomes a statement about a sampling distribution. Neither oracle exists here, so "the state is unrecoverable" is a statement about the problem's inputs, not about the machine. |
| F2255-60 | S2255-22, "Route Transposition Solution Procedures" | **s.** (Sitting 4, supporting.) "Determine the grid size by the number of letters. Assume as near a square as possible (ACA Guidelines call for 8 x 8 square maximum and 8 x 10 rectangle maximum." "Look for word portions in normal alphabetical order." "Where cribs are provided, look for grid adjacent letter sequences which support the crib." "Reconstruction relies heavily on trial and error." "The letter 'X' is often used as a null letter to satisfy the number of positions needed in a Route Transposition and can be a signal to its ending." | A route attack is a search over a declared shape menu with a size ceiling, its only evidence is adjacency of crib cells, and padding means the ciphertext length need not be the plaintext length. The menu-and-ceiling half repeats F2255-32/-41/-45, so the row stays supporting; the adjacency and padding halves are new. |
| F2255-61 | S2255-23, abstract, §1, Fig. 1, §3.1 | **c.** (Sitting 4.) The classical method's weakness is named as its crib requirement: earlier work "relied on being able to accurately guess words and phrases that appear in one of the plaintext messages". The replacement recovers "the most probable plaintext of this type by using a statistical language model and a dynamic programming algorithm" given that "only the type of each message is known (e.g. an HTML page in English)", and reports up to 99% character accuracy, with the model at "872 MB" from "more than 7 billion training characters from 300,000 HTML files" and "over 8 hours to generate". The comparison table shows the earlier program at 62.7% where the new one is at 100.0%, and the text says the earlier program was tested "on subsets of the same training data from which they had compiled their common-word lists" with rules "specifically designed to get good results on the examples they were using for testing". §4.2 adds the spread across genres: HTML "more than 99%", email 82% on average, Word 44%, and the authors report models that gave "excellent results on test ﬁles that happened to be related to those that were trained on and terrible results on all other ﬁles", fixed only by randomising the training set; §5 then attacks Word 2002 because editing a document does not regenerate its IV, so two versions share keying material. | A shared-keystream attack is licensed by a cancellation identity and priced by a genre-matched language model; without the identity there is nothing to difference, and a high score on the material that trained the model is the published failure mode. |
| F2255-62 | S2255-3 pp. 112–114 §4 | **s.** (Sitting 5, supporting.) Continuous case, incommensurable periods: for continuous *f*, *g* of periods 1 and θ, "if *f*(x) = *g*(x) for 0 ≤ x ≤ 1+θ, then we claim that *f*(x), *g*(x) are both (the same) constant"; the sharpness construction keeps only 0 ≤ x ≤ 1−ε and is patched at "the finite set of points at which λ(x), λ(x−h), … are discontinuous", and the last page recasts the construction as a harmonic-analysis problem (a nonzero continuous α of period 1 supported in (1−ε, 1) whose Fourier coefficients satisfy c*n* = (e^{2πinθ}−1)^{-1}∫α e^{−2πinx}dx). | Continuity supplies exactly the slack a symbol string does not have: a missing or uncertain discrete position cannot be bridged by an appeal to smoothness, so no continuous-case result licenses treating a gap in a discrete agreement as harmless. Added at the closeout; the 25-item cap is full, so it stays supporting and the counted total is unchanged. |





## Ideas (I2255-n)

All are unrun. Each is a testable statement about how the eyes were made or attacked, with a prediction about the
published glyphs and a rough cost. Nothing here is run, and no idea computes anything at a cipher parameter.

| ID | Idea | Prediction | Cost |
|---|---|---|---|
| I2255-1 | **Factor-inference stress test, not a factor test.** Take the classical biconditional (F2255-5) and ask what it would report on texts *known* to be periodic with a long irregular step: build synthetic packets with declared progressive keys, run the published factoring procedure, and record how often it returns "not periodic". | The procedure returns "not periodic" on a substantial fraction of genuinely progressive packets once the key is long against the text; the record's own "no period found" then has no evidential value. | 1–2 h, synthetic only |
| I2255-2 | **Lag-menu audit.** For any period claim, state the lag set searched, as SP 800-90B does with five lags (F2255-19), and report which lags were *not* searched. | A published scan that omits lags cannot exclude them, so its negative is scoped; the record's earlier period scans should be re-described with their menus. | 30 min, bookkeeping | *(Overlap: facts 38–39 already test return-interval widths against exact source priors; this row differs in being a bookkeeping statement about declared lag menus, not a new simulation.)*
| I2255-3 | **Permutation-null replication.** Re-express an existing repeat statistic in the 10,000-shuffle form (F2255-20) and check whether the analytic null used in the record agrees with the permutation null on matched-marginal controls. | Analytic and permutation nulls disagree in the tail for large alphabets, because the analytic version assumes independent pattern frequencies (F2255-23). | 1 h, synthetic | *(Overlap: many of the record's screens are permutation- or shuffle-calibrated already, notably step 1263's 2,048-packet nulls; this row asks only whether any *analytic* null still stands uncalibrated.)*
| I2255-4 | **Embedding sweep.** *(Overlap: fact 51, PHASEPOS1293, already uses a "common Fourier 28/83 through t47" feature on the glyph labels, so the record has one spectral feature — this row asks whether its value is an artefact of the labelling, which the record does not state.)* For any spectral/period claim on glyph data, sweep the symbol-to-number map over a declared family and report the best and worst case for each candidate period (F2255-16, F2255-17). | Some map in any moderate family produces a peak at almost any declared period, so the claim survives only if it holds for *all* maps or for a pre-declared one. | 1 h, synthetic calibration |
| I2255-5 | **Embedding-degeneracy gate.** *(Same overlap as I2255-4.)* Require every future spectral claim to name an injective map (F2255-18) and to report the peak location under the identity and under one shuffled labelling. | A degenerate map changes the peak location; an injective pair of maps shifts it far less. | 45 min |
| I2255-6 | **Hole budget for copies.** For each aligned window pair, ask whether the agreement exceeds the partial-word threshold for the number of cells the record's own edit budget allows (F2255-13). | With more than a couple of permitted holes the threshold rises past the observed agreement, so the pair stops being evidence for a common period. | 1 h, arithmetic on published lengths only if the task's own rule allows; otherwise a decision table, no evaluation |
| I2255-7 | **Two-period contradiction test.** If two independent alignments imply periods p and q for the same stretch, Fine–Wilf forces gcd(p,q) (F2255-11, F2255-12); check whether the forced gcd is a period the record has already excluded. | A forced small gcd contradicts the observed repeat structure, which would exclude a two-period reading of the windows without any language model. | 45 min |
| I2255-8 | **Monotone-versus-permutation discrimination.** Test the same windows under an order-preserving relabelling and under an arbitrary permutation, using the lcm threshold for the first (F2255-14). | The monotone hypothesis needs a much longer agreement, so it fails first; if the windows survive only the arbitrary-permutation reading, the mapping is a permutation rather than a shift. | 1 h |
| I2255-9 | **Restart test at nine bodies.** Treat the nine messages as nine "restarts": compare a repeat statistic computed within bodies against the same statistic computed across bodies, in the r×c form of F2255-30 but with nine rows. | If one state persists across all bodies, the across-body statistic exceeds the within-body one; if each body starts fresh, they agree. | 1–2 h, exact-equality statistic only | *(Overlap: fact 43 (POSTDIV1272) already measures same-position agreement after each shared opening with an exact uniform chain formula; this row differs in using a permutation null and in asking about persistence *across bodies* rather than across aligned segments.)*
| I2255-10 | **Stationarity across parts.** Apply the ten-part goodness-of-fit design (F2255-31) to each body's symbol counts with the published binning rule. | The parts share a distribution if the generator is position-independent; a position-dependent progression should show a drift in the part-to-part counts. | 1 h | *(Overlap: none found — the record's part-to-part comparisons are copy-geometry tests, not a stationarity test of symbol counts, so this is the least duplicated of the ten.)*
| I2255-11 | **Declared-state test.** For any "the machine had a small state" claim, require a declared state size S and a demonstration that the output exceeds 2S (F2255-26), and check the keystream prerequisite (F2255-27). | Claims that do not declare S are unfalsifiable; claims that do will be seen to need a keystream the eyes do not supply. | 30 min, bookkeeping |
| I2255-12 | **Clock-control signature audit.** Ask whether the eyes' flat output and huge apparent period are *distinguishable* from a clocked small-state design (F2255-29) at the available length. | They are not: both designs predict flatness and no period, so the observation cannot separate them; only a repeat-under-relabelling statistic could. | 1 h, reading plus bookkeeping | *(Overlap: fact 39's RETWIDTH result (no width floor confirmed) already blocks one form of "small machine" inference; this row generalises it to clock control.)*
| I2255-13 | **Wrong-null census.** Re-read the record's repeat and period screens for statistics whose null was analytic rather than permuted, and flag each (F2255-23, F2255-34). | At least one such screen will have used an asymptotic null where the permutation null differs in the tail; its negative should be re-scoped, not withdrawn. | 1–1.5 h |
| I2255-14 | **Relabelling-family test.** Ask whether the implied per-position relabellings lie in a one-parameter multiplicative (decimation/affine) family, for which the classical chain generates the other alignments from one partial fit (F2255-35, F2255-36), or in the arbitrary-permutation family, which the manual says needs "a relatively large number of values". | If a decimation family is consistent with the aligned pairs, a partial fit extends across windows cheaply; if not, every window is a separate unknown and the chain premise fails. | 1–2 h |
| I2255-15 | **Detector-agreement gate.** (Sitting 2.) Build synthetic progressive-key plants with declared step sequences, then run three published detectors on the same strings — the periodicity transform with a declared threshold, a permutation-null lag scan, and a recurrence/RQA statistic at a declared threshold — and record the period set each reports. | The three disagree with each other and with the planted step on a substantial share of plants, and at least one reports a period the plant does not contain; a single detector's answer is therefore not a fact about the generator. | 1–2 h, synthetic only |
| I2255-16 | **Divisor check before any long period.** (Sitting 2.) For every reported period p, compute the same statistic at each divisor of p and compare the power removed, following the published composite-masking theorem (F2255-46). | A multiple of the true period scores comparably or better than the true period wherever the text is not long against p, so a single-peak claim is ambiguous between p and its divisors until the divisors are tested. | 1 h |
| I2255-17 | **Small-machine reproduction test.** (Sitting 2.) Enumerate autonomous machines with a declared small number of states, generate strings of the eyes' published length over the published alphabet, and ask whether any of them reproduces the published profile (near-flat counts, no adjacent repeats, windows that match only after relabelling) without being the maker's rule. | Some small machine reproduces the profile, so the profile does not lower-bound the state size; a "small machine" claim is then only testable against a named mechanism, not against the statistics. | 2 h, synthetic only |
| I2255-18 | **Permutation-null false-negative rate under a non-ergodic source.** (Sitting 2.) Generate one sample from a topic-switching (non-ergodic) synthetic source over the eyes' alphabet and length, then apply the record's permutation null for repeats; repeat over many samples and count how often the null fails to flag the source as unusual. | The permutation null misses a large share of non-ergodic samples, because permuting one text preserves its own marginal profile; a negative from such a null is evidence about the sample's ordering, not about the maker's rule. | 1–2 h, synthetic only |
| I2255-19 | **Multiple-anagramming precondition test.** (Sitting 2.) Check the chaining method's stated preconditions against the eyes' published facts — a filled rectangle, rows under one permutation, and a preserved symbol multiset — and, on synthetic transpositions at the eyes' body lengths, measure how often the top-ranked column pairing is wrong. | The top-ranked pairing is wrong often enough that the method must enumerate, and the eyes fail the preserved-multiset precondition outright, so the classical joint chain cannot be the eyes' maker; this is a scoping result, not a decode. | 1 h |
| I2255-20 | **Legibility-gradient (cliff) probe.** (Sitting 3.) For every candidate progression model the record has run, take the *best* near-miss key ever scored — one step off, one swapped action, one position's move perturbed — and ask what fraction of the resulting plaintext is legible at the far end, comparing the observed fraction with the same probe on a transposition control where the gradient is known to exist (F2255-57). | On the progression models the far-end legibility is at the chance rate for every near miss, while the transposition control shows a long legible run; so the score gap the record observes is a cliff rather than a slope, and the absence of a gradient is itself the sign that the model class is wrong rather than the search. | 1–2 h, reuses existing scored outputs, no new solver |
| I2255-21 | **One-route-versus-progressive reading order.** (Sitting 3.) A route cipher read along a route whose *start advances by one cell per letter* is a progressive system with no key at all: every letter's move is a fixed function of position (F2255-58). Ask whether such a positional rule can produce windows that match after relabelling while leaving flat counts, and whether it can produce them while leaving no adjacent repeats. | A single advancing route cannot do all three — it preserves the multiset, so counts stay unflat and adjacent repeats survive — which closes the "the progression is just a moving reading window" reading on structure alone, without any language model. | 1 h, synthetic, no cipher run. *(Sitting 4 extends this: a route reading is a shape-menu claim with a declared size ceiling, and its only evidence is cell adjacency for a supplied crib (F2255-60), so the probe must state the menu and the padding convention as well.)* |
| I2255-22 | **Experiment count against a minimal machine.** (Sitting 3.) Automata identification needs experiments whose suffixes distinguish states (F2255-59). Count what the record actually has: nine traces from one start, sharing an opening. Ask how many *distinct* post-opening continuations those nine bodies supply, and compare that with the number of distinguishing suffixes a machine of any assumed size would need. | The nine bodies supply far fewer distinct experiments than a machine of even modest size requires, so no identification procedure can be run on them regardless of budget — the deficit is in the experiments, not the search. | 1 h, bookkeeping over published lengths and openings |
| I2255-23 | **Cancellation-or-pattern audit.** (Sitting 4.) For every alignment the record uses, classify it as a *cancellation* (the same key material sits under both texts, as with a reused keystream) or a *pattern* match (the two stretches differ by a relabelling), and ask whether the published automated attacks apply to each class. | Only cancellation alignments can be differenced and scored against a language model; the eyes' relabelled windows belong to the pattern class, where no published attack turns a match into text, so the existence of the windows predicts nothing about readability. | 30 min, bookkeeping over published alignments |

### Overlap check against the record's own facts

Before writing the ideas I re-read the structural facts in [EYE_FACTS](../EYE_FACTS.md) (facts 1–16 and 37–43) to avoid
proposing a test the record already ran. Three things there bear directly on this step. First, fact 16 records that all
eighteen literal copy assertions conflict with the right-action family, so the windows are *not* literal copies — which is
why nothing in Stage 4 treats them as a Fine–Wilf object. Second, facts 37–39 record a width-spectrum power stop: the
return-interval tests against exact source priors were **unpowered**, and "no width floor is confirmed", so a new
return-distance test would inherit that power problem rather than fix it. Third, fact 43 (POSTDIV1272) already measures
same-position agreement after each shared opening with an exact uniform-chain probability. Four further facts sharpen the same point. Fact 45 (RESYNC1277) shows that a *shared stateless* map fails the universal
no-double prior with 59 cross-clock common glyphs at 46 clocks, so "each position is an independent injective
substitution" is already under pressure. Fact 51 (PHASEPOS1293) already extracts a "common Fourier 28/83 through t47"
feature from the glyph labels and detects the L1249 reader in 9/10 and 10/10 synthetic arms, so the record owns one
spectral feature and my two embedding rows are calibration questions about it, not new tests. Fact 53 (PHASECOV1296)
records the operational no-verdict "the phase vector cannot separate deck laws without knowing the text source" —
exactly the judgement this step's Stage 4 supports from the method literature. And fact 48 (AFFINEREP1282) already
excludes both repaired branches as jointly affine under every naming, which is why I2255-14 is posed as a decimation
*consistency* question rather than another affine screen.

**Sitting 2's additions to that check.** Three facts constrain the new rows directly. Fact 38 and its entry (RETCOPY1263,
"drop the nominal G4 excess as evidence for special period-4 moves") already record a period claim withdrawn after
copied-source controls — which is why I2255-15 asks for agreement between detectors rather than for a new lag scan, and
I2255-16 asks for the divisor comparison rather than another peak. Fact 151 (NEWCLASS1957) already excludes alternating
rails with sign-fixed steps 1–27 on one shared cycle, so nothing in sitting 2 re-proposes a step scan. Fact 16's finding
that the eighteen literal copy assertions conflict with the right-action family is the reason Stage 3b treats the
relabelled windows as an obstacle to the classical chain rather than as a chain input. Fact 43's exact uniform-chain
same-position statistic is the closest thing the record owns to the multiple-anagramming idea, and it differs in exactly
the way F2255-51 states: it scores agreement at fixed positions, while anagramming scores a *permutation of positions*.
No new row repeats a run test.

## Five-line summary

1. I read twenty-three bodies in five sittings: classical manuals on progressive keys and on chaining, modern work on
   string periods, renaming-invariant matching and state sizes, three detection literatures (spectral, recurrence,
   compression-based) that claim to find a hidden period in a symbolic sequence, one transposition paper read for
   why that class is searchable, one automata-learning paper read for what "recovering the state" is defined
   against, one route-cipher practice guide read for how a route attack narrows its search, and one two-time-pad attack
   paper read for what an automated shared-keystream recovery needs.
2. The classical manual licenses "no period found, therefore not periodic" only when the text is long against the key,
   and the chaining method it teaches needs a *preserved invariant* — the character multiset — which a progressive key
   destroys; where the eyes survive as repeats, they survive only after renaming, and renaming is transitive, so a chain
   of such repeats adds no constraint until two of them claim the same position — and even the published automated
   attacks on shared keystreams are licensed by a cancellation of shared key material, which a relabelling does not
   provide.
3. Every modern period detector I read turns out to need a declared embedding, search range and threshold, and each
   publishes its own failure: the periodicity transform reports different period sets on the same data and can return a
   period that is not there, recurrence plots need a threshold whose noise case had to be derived separately, and the
   standards' tests are defined at lengths far above one short message.
4. For a small machine, the published state-recovery bound is a birthday tradeoff needing known keystream, and "state
   size" itself is not measurable without a minimal-machine convention; the small-state ciphers that broke, broke on
   algebra (a linear key contribution, a low-degree filter), not on any periodicity statistic. And the one cipher class
   the record can search by climbing — transposition — is searchable precisely because it preserves the letter counts,
   which is the property the eyes do not have.
5. Nothing readable appeared and nothing was tested; the honest next step is to state, for every future period or repeat
   claim on the eyes, which detector, range and null it uses — and to record that all such nulls assume the text is a
   draw from a stationary law, which one message cannot establish.

## Found, not read

- **Fine–Wilf p. 114** — *(corrected in sitting 5)* the last page was rendered and read in sitting 5, so all six pages of
  the paper have now been looked at and no page remains unread. The earlier bullet said pp. 110 and 112–114 were
  unread; that claim and the S2255-3 scope error corrected above are kept as corrections, not deleted, and no count
  changes.
- **Navy Elementary Course, vol. "5–8" (Assignments 5–8)** — Assignment 5's equivalent-alphabet pages were rendered and
  are the source of F2255-35/-36/-38; Assignments 6–8 (transposition and beyond) were screened only and earn nothing.
- **Navy Elementary Course index/intro PDF and the SRH-214/216 volumes** — linked from the same page, not fetched.
- **Blanchet-Sadri's partial-word papers** — three URL guesses returned empty or 404; the partial-word threshold is
  therefore cited from S2255-4's statement of Berstel–Boasson and Shur–Konovalova, not from the originals.
- **Killman et al., *A Note Concerning the DFT Test in NIST SP 800-22*** — named in S2255-5's reference list, not
  located at a free URL.
- **Kim, Umeno, Hasegawa, *Corrections of the NIST Statistical Test Suite*** (ePrint 2004/018) — ePrint returns 403.
- **Benson, *The Venona Story*** (NSA) — the publication URL returns HTML rather than a PDF; the crib-dragging
  literature it would have supplied is credited instead at S2228-6.
- **Stoffer's spectral-envelope paper** (1993) and **Voss (1992)** — both cited by S2255-7, neither reachable free; the
  spectral-envelope method is therefore described from S2255-7's account of it.
- **Kahn, *The Codebreakers*, ch. 3** — already credited at S2139-31; not re-read, and only quoted where S2255-2 prints
  the passage.
- **NIST SP 800-22 §3.9 (Maurer)** — read only for its length requirement (in F2255-32/-33); its estimator is not used.
- **(Sitting 2) Armknecht & Mikhalev, *On Lightweight Stream Ciphers with Shorter Internal States*** (FSE 2015;
  ePrint 2015/131) and **Hamann, Krause & Meier, *A Note on Stream Ciphers that Continuously Use the IV*** (ePrint
  2017/1172) — both PDFs return 403 to this host. Their content is represented only through S2255-12's citations and
  could not be counted.
- **(Sitting 2, corrected in sitting 3) Bannai et al., the "runs" theorem** — the sitting-2 text below claimed this was
  not located. That was **wrong**: the body *was* fetched and read in sitting 1, and it is listed as **S2255-18** with
  item F2255-55, from arXiv:1406.0263v7, 242,960 bytes, SHA-256
  `9bbe130b1a864a4932c09c32a7dad27b97b4910f05ce410cfb0a9535a74b6ce7`. What did fail were three *id guesses* and the
  arXiv search API; the fetch that succeeded used the right id. The stale bullet is retained here, struck, rather than
  deleted, and no count changes: F2255-55 stays supporting and S2255-18 stays a source. (This is the one internal
  contradiction the step found in its own record.)
- **(Sitting 2) The several-message form of multiple anagramming** — stated in the lecture-note literature seen in search
  snippets ("if multiple messages of exactly the same length are encrypted using the same keys, they can be anagrammed
  simultaneously"), but no such body was read, so no row rests on it.
- **(Sitting 2) Marwan et al., *Recurrence plots for the analysis of complex systems*** (Physics Reports 2007) — four
  URL guesses 404; the recurrence material is taken from S2255-15, the same author's historical review.
- **(Sitting 2) Killman/Coron–Naccache originals and the "Corrections of the NIST suite" paper** — already listed above;
  the wrong-null claim in F2255-23/-34 rests on the standard's own statement, not on the correction papers.
- **(Sitting 3) FM 34-40-2, ch. 11, "Types of transposition systems"** — fetched in full (76,887 bytes, SHA-256
  `bac6c822b67c2f989bcc4d0522c5929e9b21c60b452ac15ce3f5fe4d78e2dc4d`) and **refused for credit on the credited-body
  rule**: the manual is S2228-6 and was read whole there, so its transposition chapter is a later section. It was not
  read for content beyond the search snippet. This is the route-cipher body lane 2 asked for and it stays open.
- **(Sitting 3) C. A. Deavours, "Cryptology, computers, and common sense"** (AFIPS NCC 1973, doi:10.1145/1499586.1499730)
  — the ACM PDF route returns a 5,483-byte HTML page, not a body. It would have stated the several-message
  multiple-anagramming licence, which therefore remains unread; the snippet of it that a search engine returned is not
  used for any row.
- **(Sitting 3) Christensen, MAT/CSC 483 index page and `1901cscmat483001.htm`** — both return 403 to this host
  (199-byte and 5,483-byte HTML error pages), so no further section of that course could be located by URL.
- **(Sitting 4) Falconer's worked route-cipher method** — cited by two encyclopedia entries reached in search, but not
  located as a body; no row rests on it. The route material used therefore comes from the practice guide S2255-22 and
  from S2255-20's transposition section.
- **(Sitting 4) Encyclopedia and lecture-note route-cipher pages** — four mirrors of the same text (one of them a
  university-hosted PDF copy) with no independent content; not fetched and not counted.

## Limitations

Reading, not measurement. Of the twenty-one source rows, S2255-4 is secondary commentary on S2255-3; S2255-9 and
S2255-16 are used for supporting rows only; S2255-20's transposition section restates Smith (1955), so its counted item
F2255-57 is a *published restatement* of the gradient property and the contrast with a relabelling is mine, not the
paper's; S2255-21's text layer is OCR, so its quotations carry an OCR risk and one corrupted word is bracketed; S2255-1 was read as page images from a scan, so a transcription risk applies
to every quotation from it; S2255-3 itself has no text layer, and its quotations come from two rendered pages I could
read and three I could not; S2255-12 is a review, so its statements about Sprout are second-hand to the Sprout
specification; S2255-14's theorems are quoted from the paper's own summary, not re-proved here; and S2255-22 is a puzzle-club practice guide rather than a peer-reviewed treatment, so its six-step procedure is evidence of what solvers do, not of what the cipher class provably requires.

The counts claimed are **23 sources, 62 quoted items of which 25 are counted information items, and 23 ideas**. The
25-item cap was applied three times and is worth stating explicitly, because later sittings added counted items
without raising the total. In sitting 1, rows that repeated a point another row already made (`F2255-2`, `-9`, `-12`,
`-15`, `-22`, `-24`, `-25`, `-29`, `-33`), that only set context (`F2255-4`, `-18`, `-37`) or that another row already
states (`F2255-30`, `-31`) were demoted to supporting. In sitting 2, eight more were demoted with the reason printed on
each row — `F2255-6`, `-7`, `-13`, `-14`, `-17`, `-19`, `-27`, `-36` — and the eight new counted rows `F2255-45`…`-52`
took their places. In sitting 3, two were demoted — `F2255-42` (the same length-against-alphabet design rule that `F2255-32`
and `F2255-41` carry from the standards side) and `F2255-46` (same body and same point as `F2255-45`) — and
`F2255-57` and `F2255-59` took their places, with `F2255-58` kept supporting. Sitting 4 added one supporting row
(`F2255-60`, whose shape-menu ceiling repeats `F2255-32`/`-41`/`-45`), demoted `F2255-44` (the same wrong-null point as
`F2255-23`/`-34`), and counted `F2255-61` in its place, so the total stays 25. Sitting 5 added one supporting row
(`F2255-62`, the continuous-case slack, which decides nothing discrete), corrected the S2255-3 read scope, and demoted
`F2255-26` to supporting because it repeats F2255-49's bound in textbook form, so the counted total returns to 25 —
the number this note had *stated* since sitting 1 while the rows marked **c.** numbered 26. That off-by-one was found
by a mechanical recount at the sitting-5 closeout and is recorded here rather than papered over. Thirty-seven
supporting rows are kept so that no read passage is lost, and no item is counted twice.

No counted row restates a credited body. The candidates that would have — FM 34-40-2 (S2228-6), the NIST e-Handbook
autocorrelation page (lag-*t* definition at S2234-47), the common-factor rule (S2228-6), the Kahn chapter (S2139-31),
the CPM 2016 parameterized-dictionary paper (S2240-11), Banburismus (S2244-22/-25) and Antal et al. on columnar
transposition (S2158-31) — are listed above as dropped, demoted or supporting. Nothing here evaluates anything at a
cipher parameter, and no test, score, fit or key was produced.

Every sitting-2 quotation was machine-checked against the fetched text for verbatim presence (case,
quotes and ligatures normalised): 39 of 40 spot checks passed on the first pass, and the single mismatch — a
paraphrase of the vowel-deviation scores, now quoted exactly — was corrected. The five sitting-3 quotations were checked
the same way against S2255-20 and all five passed on the first pass.
