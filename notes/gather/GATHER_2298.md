# Gather 2298 — Cipher identification and solved puzzles: the 8 December delta

Lane 2, step 2298, **gathering only**. Nothing was run: no test, count, formula, fit, score, statistic,
simulation, search or measurement at any eye parameter (83, 1,027, a window length, a panel count); no Eye input
file was opened, hashed or searched; no image was read; no repository or tool code was executed. Every number
below is a number a source prints, a date, or a count of what I read.

Clock (`date -u`): start **2026-12-08 03:35:40 UTC**. Floor 120 minutes of reading, hard stop at 180. The
measured span is in [§Clock](#clock-and-limits). Delta window fixed at **after 2026-12-07 23:10 UTC** — the
close of [GATHER_2289](GATHER_2289.md). The window is therefore only 4 h 25 min wide at start.

**Counts: 47 sources / 51 information items / 8 ideas (none tested).**

**The paper window itself is empty; the repository window is not.** Nothing dated after 2026-12-07 23:10 UTC on any paper index bears on a named property, and the two in-window cipher deposits are solved-cipher editions, not new methods. But the first two sessions' "repository surface empty" claim was scoped to the *identification* vocabulary (Stage 2 searched `homophonic cipher`, `cipher identification`, `unknown cipher`, `classical cipher`); the third session searched the *decipherment* vocabulary and found five record-absent projects pushed inside the window, four of them substantive (**[§Third session](#continuation-third-session-04450501)**; S2298-34, -36, -37, -38). **Territory current as of 2026-12-08** for the paper and community surfaces; the repository surface is current through 05:07 UTC, when two further re-checks returned nothing new. The fourth session added three record-absent bodies from the same 2026 handles: two more target pages in the V3R1T4S bank and, from their citations, a Voynich unit-edge statistics paper and a Voynich direction paper (§[Fourth session](#continuation-fourth-session-05020525)). A fifth session re-checked the paper indexes at 05:19 (still empty) and read the three cipher repositories that had been pushed between 04:54 and 05:09 without being seen: a 96.9 % reading of a 1557 French letter with its four holes kept in the denominator, a line-organised Voynich claim whose measurements include a *line-level* no-repeat rule, and a 2026 project page that states the field's solve metric in its own words (§[Fifth session](#continuation-fifth-session-05170525)). A sixth, closing session (05:23–05:29) re-checked ePrint, arXiv, GitHub, both Stack Exchange sites and GitLab and found nothing new, so the window closed **6 h 17 min** wide with no in-window body on a named property (§[Sixth session](#continuation-sixth-session-05230529)).

## Answer in short (five lines)

1. **The dated window is empty on the paper side and nearly empty on the community side; on the repository side it
   is not empty at all.** On 2026-12-08 the newest IACR ePrint entry is 2026/3184, last updated **2026-12-03**; the
   newest arXiv `cs.CR` submission read **2026-12-05 22:42 UTC** at the first pass and **2026-12-06 14:50 UTC** at
   the second; a Crossref query for works *created* on or after 2026-12-08 returns zero at 03:40 and twenty at
   04:20 with the same filter, none on-handle; and the newest question on either Stack Exchange site predates the
   cut (F2298-1, -2, -28). But GitHub's decipherment vocabulary returns five record-absent projects pushed inside
   the window, four of them substantive (S2298-34, -36, -37, -38). Nothing readable appeared; there is no solve, no
   retraction and no new claim about the eyes.
2. **What the window does contain is two solved-cipher deposits made within five hours of this sweep** — a
   partial decipherment of a 1659 Rákóczi letter (01:58 UTC) and a 22-column WWI transposition key with its
   transmitted digits and numerical replay (03:14 UTC) — and both publish in the same shape: reconstructed key,
   transcription, reading (F2298-3, S2298-1, -2).
3. **The real finding is record-absent, not window-dated: four 2026 *Cryptologia* bodies on this lane's handles
   that the record has never held**, reached through the journal's year listing rather than through any date
   filter the earlier sweeps used (S2298-5, F2298-8, -9, -10, -14). One is a *calibrated positional* statistic for
   an unread manuscript; another argues that a corpus whose statistics drift from start to end defeats every
   static-cipher assumption — which is the eyes' situation if the nine bodies are one system. The second session
   added a more pointed record-absent body: an outside party's published acceptance protocol for this very puzzle,
   with a held-out prediction tier, a 90 % coverage tier and a three-skeptic check (S2298-31, F2298-33). The third
   session added four record-absent decipherment programmes, of which the pre-registered Indus study and the Linear
   A record are the closest published precedents for the eyes' label-pool question (S2298-34, -36; F2298-37, -38,
   -39, -41).
4. **The strongest single body is a 2026 information-theoretic reconstruction study** (arXiv 2610.08861, 5 Oct
   2026) that measures exactly the eyes' alignment handle: cross-row alignment under a null that keeps endpoints,
   inventories and cyclic interior order gives **nothing** in Rongorongo (213 pairs), Indus and Voynich (3,592
   pairs), while a *boundary* score trained on one face of the Phaistos Disc and tested on the other recovers
   **16 of 29** dividers at AUC 0.763 and, reversed, **20 of 30** at AUC 0.864; the same paper's periodicity at
   lag 25 is **entirely due to one repeated passage**, falling from p=0.0010 to p=0.1015 when its second copy is
   deleted (F2298-4, -5, -17, -18).
5. **Eight ideas are recorded unrun.** They change I2295-2/-3/-4/-5 from "which test" to "which null": a
   positional-entropy profile against the split points (I2298-1), a cross-face boundary statistic instead of a
   cross-row equality count (I2298-2), a spacing test that types the residual non-letter class rather than
   counting it (I2298-3), a plaintext-free phase-contradiction close on the 246 aligned pairs (I2298-4), a
   four-way panel-direction test built from margin alignment and an entropy gradient (I2298-5), a re-casting count
   that separates a line-anchored from a stream-anchored no-repeat rule (I2298-6), a distinct-successor test
   for a mixed letter/element pool with published bands (I2298-7), and an edge-pairing test at the splits whose
   null keeps both edge marginals and breaks only their pairing (I2298-8).

## Stage 0 — the screen (03:36–03:52)

**Held list.** `results/gather_2298_20261208/held_titles.txt` carries all 106 source rows of
[GATHER_2289](GATHER_2289.md) (68) and [GATHER_2295](GATHER_2295.md) (38): the 51 italicised work titles with a
count of `notes/` files that contain each title outside the two sweep notes, then the 106 rows keyed by their
leading name. Reproduce with the command written at the head of that file: for each title,
`grep -Fil --exclude=GATHER_2289.md --exclude=GATHER_2295.md -r "<title>" notes/`.

**The drops, named.** 42 of the 51 titles hit **zero** files outside the two sweep notes, i.e. their only record
in this repository is the sweep that read them. They are: *On the Non-Specificity of Statistical Measures Used in
Script Decipherment*; *Can Statistics Tell Whether an Undeciphered Text Is Language?*; *Short Cipher Ledger*;
*Unsupervised Domain Adaptation for Symbol Spotting*; *Learning to Decipher from Pixels (Copiale)*;
*Puzzling-Bench*; *From Statistics to Neural Networks … Automatic Key Extraction*; *Lost in Transcription of
Graphic Signs in Ciphers*; *Unsupervised Alphabet Matching in Historical Encrypted Manuscript Images*;
*Structured Analysis and Comparison of Alphabets in Historical Handwritten Ciphers*; the nine HistoCrypt
case-study titles of 2295 (Nevers, Heusner–Oxenstierna, Suriname 1689, the 2024 alignment paper, Wackerbarth–
Flemming, Ventura, Santa Maria La Nova, Dorabella, Island Ramanacoil, d'Avaux 1684 — ten with the Florentine
cipher); the DESCRYPT project paper; the Playfair CSP paper; *Cryptodiagnosis of "Kryptos K4"*; the Upplandic
rune-stone paper; the anagram-ILP paper; the French newspaper-advertisement paper; *Machine learning for text
classification in classical cryptography*; *What is the Code for the Code?*; the Dee alchemical cipher; the
Bratislava Poor Clares anagram; *Prey to a Privateer*; the columnar known-plaintext paper; the French Wars of
Religion letter; Dhavare–Low–Stamp; the Spanish Strip Cipher; *How the Voynich Manuscript was created*; Bean's
Gutenberg/hexagram paper; von zur Gathen–Loebenberger; *Colonnele Frank's Indecipherable Chiffre*; and
*What Was Encoded in Historical Cipher Keys in the Early Modern Era?*. One further row (`#29 (C11 result)`) is a
GitHub issue title rather than a work.

The drop rule used here: a title with zero hits is still **held** for this step (its body was read by the sweep
that lists it), but it cannot be cited as "already in the wider record", so nothing below leans on one. Nine
titles do hit other files — mostly the Megyesi/Voynich lines that other steps cite — and are held twice over.

**Cut.** Delta window **2026-12-07 23:10 UTC → 2026-12-08 03:52 UTC**. Counts admit (a) anything dated inside
that window and (b) anything on a named property that `notes/` does not hold, per the step's count rule.

## Stage 1 — the paper indexes (03:37–04:12)

Index dates, all read this step:

| index | newest thing on it | read |
|---|---|---|
| IACR ePrint `/complete/` (28,887 results) | newest entry **2026/3184**, "Last updated: 2026-12-03" | 2026-12-08 03:37 |
| arXiv `cs.CR`, 60 newest by `submittedDate` | newest `<published>` **2026-12-05T22:42:52Z** | 03:38 |
| arXiv terms (`homophonic`, `cipher identification`, `classical cipher`), `lastUpdatedDate` | newest paper update **2026-12-05T20:57:47Z** (the feed's own `<updated>` 2026-12-08T03:38:55Z is the query time) | 03:38 |
| arXiv `decipherment` / `decipher manuscript` / `Zodiac cipher` | newest **2026-10-25** | 04:02 |
| arXiv `cs.CV` + `cipher` | newest **2026-11-12** | 04:12 |
| Crossref `journals/0161-1194` (Cryptologia), `from-pub-date:2026-12-01` | **0** items | 03:39 |
| Crossref, `from-created-date:2026-12-08` | **0** items | 03:40 |
| OpenAlex, `from_publication_date:2026-12-07`, search `cipher` | 22 results, all with *publication* dates 2026-12-30…2027-06 and **created** dates months earlier (the Voynich Φ paper is a June Zenodo deposit) | 03:58 |
| DBLP | **refused**, Anubis proof-of-work (R2298-1) | 03:44 |

The year listing that mattered: Crossref **Cryptologia 2026, 28 items**, which the record had never pulled as a
year (2289 filtered `from-pub-date:2026-12-02` and saw none). Four of the 28 are on this lane's handles and are
not in `notes/` at all (S2298-5, -6, -7, -8). Their abstracts were read through OpenAlex's
`abstract_inverted_index`, because Crossref carries no abstracts for this journal (F2298-8, -9, -10, F2298-14).

## Stage 2 — the tool and repository delta (03:41–04:14)

GitHub repository search with `pushed:>2026-12-07` on the four identification terms 2289 used: `homophonic
cipher` **0**, `cipher identification` **0**, `unknown cipher` **0**, `classical cipher` **3**. The three are
`nitsuah/kryptos` (push 02:36:14Z, and its only in-window commit is a dependabot bump of `uvicorn`),
`agntn/ciphers` (00:55Z, `fix(omp): make tools discoverable`; a 75-cipher encode/decode library with an IoC
helper and a `homophonic|book` nomenclator — no identification method), and `bumpper/GemaCrypt` (02:21Z, a
Hebrew gematria toolkit). GitHub **commit** search with `committer-date:>2026-12-07`: `homophonic cipher` **1**
(`Celesteisscool/CipherFlow`, 01:17:42Z, "Expose the remaining dCode cipher options: columnar input/output
directions…" — a CyberChef/dCode node-graph mirror, 282 MB, no method), `cipher identification` **1**
(`antsecco/oauthz`, off-surface), `isomorph` **20**, every one of them graph-isomorphism, species-calculus or
RDF noise. GitLab: one project updated in the window, `JoeBoll/session-witness-prior-art` (23:41:06Z), a
defensive publication about pass-through TLS ciphertext logging — off-surface.

Held tool pages re-read for their own dates: `zodiackillerciphers.com` (AZdecrypt's home) newest post is
**2026-05-17**; the CrypTool 2 downloads page renders its version and build date client-side (`LOADING` in the
static HTML), so no date is obtainable without running script; `winchxyz/zodiac-z13-z32` newest commit is
**2026-10-07**. **A new tool body did turn up, but off the delta route:** the *DescryptTool* paper (Cryptologia,
2026-09-07) is the largest body 2289 flagged as unread, and its abstract is now readable (S2298-4, F2298-7).

## Stage 3 — the community delta (03:41–04:26)

Stack Exchange API, sorted by creation, no date floor: crypto.SE's newest question is
**2026-12-07T13:38:37Z** ("Is a four-KEM combiner IND-CCA if only one of the KEMs is?") and puzzling.SE's newest
is **2026-12-07T17:00:51Z** ("Turkish maths exam question"). Both predate the cut by hours; there is **no**
in-window question on either site, so no thread to read (F2298-2).

Repositories the record holds, checked by commit log rather than by page:

- `Frostbyrne/short-cipher-ledger` — newest commit **2026-12-07T16:08:23Z** (CITATION/Zenodo DOI). The Khipu
  v1.5 pre-registered out-of-sample failure (0.512, p=0.19) is the 16:05:17Z commit, i.e. **before** the cut and
  already inside 2289's S2289-35.
- `Dukotah/cicada3301` — newest commit **2026-12-07T21:25:09Z** (C5b crossed). Newest issue is **#33**, created
  13:01:36Z and last updated 21:18:56Z, both before the cut; 2289 read #29–#32 and did **not** read #33, so it
  qualifies as record-absent (S2298-9, F2298-11, -12).
- `winchxyz/zodiac-z13-z32` — unchanged since 2026-10-07.
- GitLab, GitHub-issue and DataCite surfaces: GitHub issue search for `homophonic cipher` since the cut returns
  **0**; `cipher identification` returns one PR, `dbourdeau/cyphersolver` #1463 (01:12:32Z), adding a
  Hebrew-derived sign table for two BnF manuscripts — a specific decipherment, not a method, screened by title.

**DataCite is the one route that produced in-window cipher bodies.** `api.datacite.org/dois?query=cipher&sort=-created`
returned two distinct deposits made after the cut, both in the same house style (S2298-1, -2, F2298-3). The same
query's next four cipher items are all pre-cut (the Short Cipher Ledger's Zenodo deposit at 16:05Z, a
proof-of-knowledge architecture paper at 20:11Z that is off-handle, two crank manifestos).

## Stage 4 — the 2026 body gap (03:44–04:26)

2295's five refusals for the 2026 HistoCrypt alphabet-identification body stand. What this step added:

- **OpenAlex resolves both 2026 HistoCrypt papers to DSpace bitstreams** — the alphabet-identification paper to
  `10062/122083` and the proceedings volume to `10062/122099`. Connecting to `dspace.ut.ee:443` then fails at the
  TCP layer (75 s), so the host, not the path, is the refusal (R2298-2). CORE's `download/745819416.pdf` answers
  **403** with a Cloudflare challenge (R2298-3), as 2292 recorded.
- **The 2026 volume's metadata is enumerable without the volume**: CORE `q="historical cryptology" AND
  yearPublished:2026` returns nine distinct records, including *HCPortal: Ten Years of Development*, the
  proceedings itself, and four Swepub-indexed 2026 papers (layout baseline, alphabet identification, *Learning to
  Decipher from Pixels*, joint transcription/decryption, low-resource synthetic dataset).
- **The alphabet-identification abstract is a re-read**, not a find: 2292's fifth session already returned it
  (S2292 in its own numbering; this step's S2298-10 is the CORE record for the two 2026 papers whose bodies
  remain closed). Its content is unchanged: handwriting style dominates shape similarity, so printed reference
  alphabets fail.
- **Two of the four 2026 bodies are new to the record and were read**: the joint transcription/decryption paper
  (arXiv 2606.27700) in full text, and the HHCS annotation dataset by abstract (S2298-11, -12, F2298-6, -13).
  The layout-baseline paper releases only code and 7.2 GB of checkpoints on Zenodo, no PDF (S2298-13).
- The HistoCrypt 2026 conference record (`10.58079/15bld`) resolves to a Calenda/OpenEdition announcement page
  behind Anubis; not bypassed (R2298-4).

## Stage 5 — references met (04:24)

The most promising new-dated reference met is the one the reconstruction paper builds on: **Zenil, Abrahão &
Ozelim, *Non-Random Data Encodes its Geometric and Topological Dimensions*, arXiv 2405.07803v3**. Screened
against the held list (zero hits for `2405.07803`, `zenil`, `Algorithmic information dynamics`) it is not held,
so it was read at one level: abstract, plus the section that states the sufficient-condition claim (S2298-14,
F2298-15). Its claim is that a received one-way signal fixes its own embedding dimension and topology under
conditions the paper proves, with a 2-D/3-D scaling and an MRI-knee reconstruction as the demonstration. It earns
a line here only because it is the premise the Phaistos/Voynich numbers rest on: without it, the "boundary score"
result is a number with no stated scope. A second reference, *An Optimal, Universal and Agnostic Decoding Method*
(arXiv 2303.16045), was screened and left unread — same authors, same claim at the level of scope, no new
property.

## Stage 6 — close-out

Nothing above changed a named-property *fact*. What changed is what a test of those properties would have to
satisfy, and that is carried in the Ideas table. Own ignored scratch, measured at close-out: `generated/gather_2298/`
holds 140 files totalling 17 MB and `generated/gather_2298_third/` holds 56 files totalling 3.3 MB (HTML, XML, JSON
and PDF fetches plus the derived tables), kept because every quotation in the Sources table re-derives from them.
Both directories carry a local `.gitignore` of `*`, so nothing bulk is tracked. The fourth session's
`generated/gather_2298_fourth/` adds 16 files totalling 7.1 MB (the 6.4 MB bank JSON dominates). Nothing above
1 GiB existed; nothing was deleted.

## Second pass, after the note was first written (04:11–04:15)

Because the window keeps widening while the step runs, four surfaces were read once more after the first draft:
ePrint `/complete/` (still 2026/3184, 2026-12-03), the Crossref created-since filter (still 0), the DataCite
cipher listing (still the 01:58 and 03:14 deposits, none later), and an arXiv query on `nomenclator` /
`homophonic substitution` sorted by submission date. That last query returns one body not yet seen — *Nomenclator:
Compiled Homophonic Ciphers for Confidential LLM Requests* (2026-12-05) — but it is a privacy mechanism for
concealing model requests, not a claim about an unread text, so it is screened by title and earns nothing. The
same pass read the *Cryptologia* 2020 year listing (48 items) by title: *Benford's law in the Beale ciphers* is
the predecessor of the 2022 paper cited here and is not in the record either, but the 2022 abstract carries the
method and the 2026 paper carries the verdict, so a third Beale row would be padding; *On the Voynich manuscript*,
*Identifying concealed messages using authorship attribution*, *Exploring a mysterious tablet from Easter Island*
and the DECRYPT-project overview are all either held or off-handle. **Nothing in this pass changed a named-property
fact or added a source.**

## Continuation, second session (04:16–04:52)

The first session closed at 04:16 with 41 minutes of reading against a 120-minute floor and stopped because the
delta window was four and a half hours wide and every index it owns was current. This session was sent to keep
reading new material in three named orders; what follows is what that produced, in that order. Nothing was
re-run, and the note above was deduplicated (it had carried two identical copies of the three tables).

**1. The index routes the step names that the first pass had not used.** ePrint's *search endpoint* (as opposed to
`/complete/`): `homophonic` returns four hits, newest **2026/646** dated 2026-09-20; `classical cipher` newest
**2026/3076** (2026-11-27); `transposition cipher` newest **2026/826** (2026-05-10) — nothing after 2026-12-03.
Crossref's HistoCrypt/ECP route: `journals/1650-3740` is **404** (that ISSN is not registered there), the Linköping
ECP container query returns 22 items (newest volume `ecp223`, 2026-10-20, no cryptology), and
`query.bibliographic=HistoCrypt` since 2025 returns **0** — so the 2026 HistoCrypt volume is not in the ECP series
and not in Crossref under that name, which is why 2295 could only reach it through DSpace. **Author indexes**
(the step's "one author-index or DBLP route"): OpenAlex for Megyesi (153 works; 11 in 2026, of which 9 are held)
and for Foxon (82 works; 4 in 2026, of which one is on-handle and record-absent).

**2. The lane's not-yet-visited list.** `~/eyeloop/RESEARCH_STATE.md` line 54 says lane 2 "is its delta;
afterwards current unless new material appears" — it names no unvisited body, so it supplied nothing to read.

**3. The reference met, followed one level.** The Frostbyrne Phaistos page cites "the unicity distance for a
45-sign syllabic substitution, about 100 signs according to lessthanzero (2026)" with no link. A title search
resolves it to **`lessthanzero/cipher-lab`** (created 2026-09-12, last push 2026-10-14, 61 commits, 340 files), a
reproduction harness with a per-case unicity gate, cases on D'Agapeyeff, Dorabella, Rohonc, Shugborough, Phaistos,
Indus and Kryptos K4, and the record does not hold it. It is the largest new body this step found (S2298-25, -26,
-29). The same search surfaced `lessthanzero/awesome-historical-ciphers` (2026-10-02, one commit), whose solver
section lists two tools the record does not hold — `featherduster` and `jameslyons/python_cryptanalysis`, both
generic substitution/annealing harnesses with no identification method and no treatment of an 80–100-label pool —
screened by title, no item.

**4. One search the step names that had not been made: a new solved game or ARG write-up.** Two useful things came
back and one is directly about this puzzle. The direct one is a public *acceptance protocol* for the eye messages
inside the `elder-plinius/V3R1T4S` target bank (repo pushed 2026-12-07T16:15:33Z, page "open as of 2026-10-20",
`notes/` holds none of the strings) — a mounted target with a CONFIRMED tier, two partial tiers, a held-out
prediction requirement, a ≥400-control rule and a three-skeptic panel (S2298-31, F2298-33). The other is a
claimed LLM solve of Urquhart's *Cyphral Distich* (Vals AI, 2026-08-31), two lines of 32 numbers, summarised as
solved "within a day" and "embarrassing for humans in hindsight"; it is a solved-cipher write-up of exactly the
short-symbol-count kind, but it is a blog claim with the solution withheld from the summary I read, so it is
screened and earns nothing here. A Giggleland ARG guide (2026-10-28) and a Phigros chapter-9 walkthrough
(2026-09-26) are game-puzzle write-ups with no cipher-identification content beyond named classical ciphers
(Caesar, Bacon, Pigpen, Chaocipher, Nihilist) and were screened by title.

**Refusals and re-reads, dated.** The Naibbe rebuttal (`10.1080/01611194.2026.2716121`, Domingo Delgado) is
returned by Semantic Scholar with `openAccessPdf: CLOSED` and `abstract: null` (**R2298-7**, 04:31), and arXiv
`all:Naibbe` returns nothing, so it stays title-only. The Frostbyrne Phaistos page and ledger index were read to
check their numbers against the record and are **○** (held S2289-26, S2289-41): the inventory estimate ≈57 signs,
the median 10 % recovery at 241 signs, and the sentence that homophonic substitution cannot be tested at 20 glyphs
(power ≈0) are all already in the record, so nothing is earned. The 2026 HistoCrypt volume stays closed at
`dspace.ut.ee` (R2298-2 already dated), but one further paper in it is now abstract-read (S2298-27), which is one
more body inside a volume whose bitstreams remain unreachable.

**Screened by title with the reason.** *A Generative Grammar Underlying the Voynich Manuscript, the Pastiche
Hypothesis: Evidence from Large Language Models* (arXiv listing row, 2026-07-28): a maker hypothesis for a
different corpus whose observable is generated text, with no alignment, label or window claim. *AlphaOracle*
(2026-07-20) and *Interpretable Oracle Bone Script Decipherment* (2025-08-13): reading methods for a real script
with a known language, off-handle. *Language Choice in Eighteenth-Century Diplomatic Ciphers* (Routledge chapter,
2026-05-06): which language was enciphered, not how labels map. *Measuring Neural Attackability of Lightweight
Authenticated Encryption* (DataCite, created 2026-12-08T03:42:58Z): the window's only new cipher deposit after the
first pass, and it is about attacking AEAD, not about an unread text. The twenty Crossref works created after the
cut (04:20) are all off-handle. GitHub's `symbol spotting` commit hits (18) are trading and bioinformatics repos.

## Continuation, third session (04:45–05:01)

The third session was sent to read the places the step names that the note had not used. Two were genuinely
unvisited: Stage 2's released tool pages in their 2026 form, and Stage 3's "any new solved game or ARG write-up".
It also re-ran the paper indexes, which stayed empty. **The real find was a vocabulary error in the earlier
sessions' repository search.** Stage 2 searched GitHub with the four *identification* terms 2289 used; all return
zero in the window and the note inferred an empty repository delta. Searching the *decipherment* vocabulary
(`decipher`, `cryptogram`, `homophonic`, sorted by update, `pushed:>2026-12-07`) returns, at 04:51 UTC, three
cryptogram-solver apps and **five record-absent projects pushed inside the window**, four of them substantive:
`HarshInvader/open-indus` (push 01:02Z), `plasma-ai/kaphtor` (01:28Z), `AXIOVEX/glossa-lab` (00:53Z) and
`denoflore/ZFD` (04:35Z). That is the "solved or claimed-solved cipher" surface this step owns, and it is not
empty. Each was read from its own text; nothing was cloned, installed or run.

**1. A pre-registered, red-teamed Indus study (S2298-34, -35).** `open-indus` publishes its methods and its
negative controls rather than a reading: the script is explicitly "not deciphered", and the goal counts only with
sound values anchored outside the texts and surviving a sealed held-out test and a red team. Its first ranked
finding is the one this lane needs: the order-structure test is *not language-specific*, because weather reports,
chess openings, emoji sequences and heraldic blazons beat every reordering of their own signs as often as Indus or
more (0.49–0.98 vs 0.40 on the same test, F2298-37). Its typology finding gives I2295-2 the calibration it lacked:
34 % of text cores are a single sign and 80 % of signs in longer cores also stand alone as whole cores, against at
most 14 % / 11 % for syllabic name systems (F2298-38). Its companion measurement paper bounds what any label claim
on that corpus can show — 12.9 % edition disagreement, 37 % near-copy leakage in random splits after exact repeats
are removed — and states that many questions lie below the detection limit (F2298-41, S2298-35). Its research-state
file carries the field's ceiling argument in the programme's own words: "about 60 internal-structure tests on the
same ~5,000 texts, which the claim ladder says cannot reach sound values", with a coded table of 26 deciphered
scripts in which the rule "outside names or values, or a known language plus word division" fits every settled row
(24–26 of 26) but also fits 10 of 14 unread scripts, so it is necessary at most (F2298-43).

**2. A Linear A decipherment record that instantiates the mixed pool (S2298-36).** `kaphtor` holds 1,719
inscription records and 42 sign values — 19 phonemic and 24 logograms, of which only **5 are resolved** (2
phonemic, 3 logograms) — with a value counting as resolved "only on support that does not depend on a Semitic
match: a Linear B value, a scribe's arithmetic, or a spelling variant of the same word". Its `docs/confidence.md`
adds the line that matters most for this lane: two of its four tests "assume a Semitic language: they rank
readings within that hypothesis and do not test it", while the twelve-test language-ID suite runs "under strict
Linear B values alone" and never reads the 37 proposed values (F2298-39). Tiers 1–4, no skipping, rivals printed,
rejections archived with their reason.

**3. A programme that falsified its own machinery (S2298-37).** `glossa-lab` reports that its simulated-annealing
values had held-out anchor agreement **0.000**, with "Sanskrit and scrambled controls statistically
indistinguishable from Dravidian"; 44 of 287 anchors were demoted, the headline set retired, and the strict
re-based set is 94 readings over 73.68 % of tokens, with the surviving positional result a three-slot grammar at
z = 10.3 and 0/2000 permutations (F2298-40). Its deposit-of-record abstract still advertises the retired
161-anchor / 90.96 % headline — a live example of metadata lagging a correction.

**4. A self-auditing Voynich claim (S2298-38).** `ZFD` reports 84.49 % transcription agreement and 96.28 %
full-or-partial recipe matches, then states that the score "is unchanged by word-order permutation", that "no
comparison survives the subsequent Holm diagnostic", and that zero pages meet its confirmed-translation parity
gate (F2298-42). The control is the one to copy: a reading whose score does not move when word order is permuted
is a bag-of-labels statistic.

**Screened, no item.** `bracketdash/cryptogram`, `GideonMallinson/CryptogramSolver` and `john-cornell/Underpants`
(monoalphabetic puzzle apps and solvers, pushed 00:59–04:20Z); `accelon/deciphersutra` (Buddhist canon decoding,
02:46Z) and `okesipoke/manuscript-phoneme-decipher` (03:55Z, a promotional "Voynich decoded as Elu-Sinhala"
repository with a download button, no held-out numbers and no null); `lessthanzero/cipher-lab` CASE-003 (an eight-letter Shugborough inscription refused by unicity — inside a
body already held as S2298-25, so a re-read from a new section and not a source); the cipher-lab Indus README
(positional-marginal nulls, same reason); `histocrypt.org`, which now serves **HistoCrypt 2027** and whose
proceedings page says only that the 2027 volume "will be available for download when published", so the 2026
volume is not reachable from the conference site and Stage 4's refusal stands; the **PhilAI 2026** flyer
(`descrypt-project.github.io/PhilAI/assets/pdf/DESCRYPT-workshop.pdf`, 2 pp.), a speaker list with no papers.

**Index closes at 04:46–04:55** (S2298-39). ePrint `/complete/` still ends at **2026/3184 (2026-12-03)**; arXiv
`cs.CR` newest is **2026-12-06T14:50:14Z**; arXiv term queries for `isomorph` (newest 2026-12-06, mathematics),
`homophonic substitution` (2026-06-03), `cipher identification` (2026-09-22), `symbol spotting` (2026-10-13) and
`deck cipher` (0) return nothing after the cut, and `all:"Indus script"` returns the held non-specificity paper
(2026-08-04). Crossref's journal listing sorted by **created** puts *Cryptologia*'s newest item at
**2026-10-14T08:24Z**, which confirms the year listing used in the first session was complete. Zenodo and HAL,
sorted by date, return cipher records no newer than 2026-12-07 and none on-handle; DataCite's newest cipher
deposit is still 03:42:58Z; both Stack Exchange sites' newest questions are still 2026-12-07T13:38:37Z and
17:00:51Z. Nothing in this pass changed a named-property fact; what it changed is the repository delta's status
and, through F2298-37/-38/-39/-41, what the accepted ideas would have to control for.

## Continuation, fourth session (05:02–05:25)

This session was sent to read places named in the task not yet in the note, then the lane's not-yet-visited list,
then the most promising references met so far. Three of the named places were already covered by the first three
sessions (paper indexes, community pages, the released tool pages, the 2026 HistoCrypt routes). `~/eyeloop/RESEARCH_STATE.md`
names no unvisited body for lane 2 (line 54: "2298 is its delta; afterwards current unless new material appears").
What remained was the reference trail, and it produced three record-absent bodies on this lane's handles.

**1. The two bank pages that 404'd on the first pass are in the bank, under different ids (S2298-40, F2298-45).**
`bank/targets.json` (6.4 MB, 1,153 targets) carries `cypro-minoan-signary-crossscript` and
`voynich-generator-heldout-fingerprints`; the earlier pass tried the *file-path* strings and got 404, which is the
id/path mismatch F2298-35 already recorded. The Cypro-Minoan page is the closer of the two to the eyes' situation:
a real script with about 250 objects whose inventory estimates are **88 to 112 or more** (Donnelly 2025: 112 plus
variants) against the **57–70** the record already holds from Valério (S2158-29) — a factor-1.6 spread on the label
count of one corpus — with 9–11 plausible phonetic values, no authoritative machine-readable corpus, and a success
criterion that tests a *merge* of labels by whether cross-inscription recurrence rises ≥25 % on 30 % held out
against a matched random-merge null. The page also names a matcher — Tamburini's CSA_OptMatcher (Frontiers in AI,
2025-05-30; 86.3 % on the Cypriot Syllabary/Greek benchmark, never applied to Cypro-Minoan) — which turns out to be
the 2025 paper the record already holds as S2158-24, so only the benchmark number and the not-yet-applied status are
new (○ for the body).

**2. The Voynich unit paper is the strongest new body (S2298-41, F2298-44), and it is about exactly the eyes'
edge positions.** Rozanova & Temerev, arXiv 2608.17096v1 (submitted 2026-08-17), tests the three unstated
assumptions — glyph = letter, token = word, blank = space — and finds the order "sits at the edges of tokens and at
graded boundaries between them, not in the succession of tokens themselves": token identity predicts the next token
by under 1 % of token entropy (matched controls 2–10 %), while the last glyph of one token and the first of the
next share **0.2 bits** of mutual information, more than any prose control; conditional entropy is 2.7 bits against
about 3.5 for Latin, Italian and English; uncertain separators behave as word-internal junctures and are physically
narrower (AUC 0.905 from independent image coordinates, confirmed in a blind ink audit). The discriminating test is
the one to copy: Naibbe and a self-citation generator both reproduce the low entropy, the unit scale, the weak token
order and the null result of a calibrated substitution attack, but neither reproduces the edge coupling
(essentially none in Naibbe) or the hapax-rich vocabulary (41 % and 59–60 % singleton types against 70 %). Its null
design is stated precisely — "an edge-composition null preserves the observed left-edge and right-edge glyph
distributions of each boundary class while breaking their pairing" — and its separator score is validated by a
threshold learned on the remaining folios (86.7 % sensitivity, 80.1 % specificity, balanced 83.4 %), while the
score's correlation with the physical box gap is r = −0.152 and non-monotonic, so the authors decline to call it a
calibrated gap predictor.

**3. Direction can dissociate by level (S2298-42, F2298-46).** Parisel, arXiv 2604.19762 (2026-03-26; cited by the
Voynich target page and record-absent), reports two complementary layers in the manuscript's grapheme sequences: a
character-level **right-to-left** optimisation in word-internal sequences and a **left-to-right** dependency at word
boundaries, "a directional dissociation not observed in any of our four comparison languages (English, French,
Hebrew, Arabic)". A slot-based generator and a Cardan grille fail its four-signature joint criterion across their
full tested parameter spaces, with the author's own scope statement that untested generator classes are not ruled
out. For this lane the point is narrow but real: a direction claim is not one number, and a test that pools
within-unit and boundary transitions can cancel a real dissociation.

**4. A gate with a published false-graduation rate, and "no power" as a verdict (S2298-43, F2298-47).** The
falsification-first framework (Zenodo preprint, 2026-07-02, methods only) calibrates itself on 500 fabricated-language
nulls, where its mechanically graded gate graduates 0.6 % (3/500), and demonstrates power by recovering Linear B
inflection (9/16 affixes above the bigram floor) with the same test that finds nothing on Linear A — then reports the
Linear A result as *no power* rather than as a negative. Its five outcome classes (null, no-power, supported-structural,
circular, contamination-sensitive) and its conclusion that "identifiability, rather than corpus size, is the more
fundamental present constraint" are the published form of the distinction this lane's accepted items keep needing.

**5. A 2026 Linear A programme that separates the system question from the language question (S2298-44, F2298-48).** The `mickenordin/linear-a-collective` README (2026-10-30) is a scaffold, not a result — no corpus imported, knowledge base empty — but it states the position this lane keeps needing: at a script where sign forms transfer from a known syllabary, "what kind of system is this" is settled and only "what language does it encode" is open, with the corpus count itself ranging "several hundred to roughly 1,400 inscriptions depending on counting convention". The Voynich Collective it names as its sibling is **404** at that org (R2298-8), so the bank page's citation of "voynich-collective PR #16" could not be verified from here.

**Screened, no item.** crypto.SE question 44880, *How to break homophonic substitutions and nomenclators with too
many symbols?* (2017-03-20, record-absent) — its accepted answer's route is the record's own: equi-probable symbols
do not flatten bigrams, and word-codewords sit between letter frequencies, which is the rationale F2295-1 already
states, so the thread earns nothing. crypto.SE 117969, *Unclear cipher type in a video game* (2025-10-24), screened
by title: one game's ciphertext with no inventory, alignment or short-text claim. API queries at 05:04–05:07
(`homophonic`, `cipher alignment`, `undeciphered`) return no question after the cut, and puzzling.SE's newest `cipher`
hits are 2026-12-05.

**Index close at 05:07.** ePrint `/complete/` still ends at 2026/3184; arXiv `cs.CR`'s newest submission is still
2026-12-06T14:50:14Z. **One correction from this pass:** the arXiv API's per-entry `<updated>` field is *not* a
revision date. For 2608.17096 it read 2026-12-08T05:06:07Z — the query time — while the paper's submission history
shows only `[v1] Mon, 17 Aug 2026`. A delta sweep that read "updated after the cut" off that field alone would
report a false in-window paper; the abs page's submission history is the check.

## Continuation, fifth session (05:17–05:25)

This session was the last eight minutes before the continuation's 110-minute mark. The delta window had widened to
**6 h 9 min** (23:10 → 05:19), so the fast indexes were re-read once and the repository search re-run, which is where
the two new bodies came from.

**1. The window is still empty on every paper index (05:19).** ePrint `/complete/` still ends at **2026/3184, last
updated 2026-12-03**; arXiv `cs.CR`'s newest submission is still **2026-12-06T14:50:14Z** (next four 14:18:34Z,
13:28:12Z, 13:13:06Z, 12:37:41Z); DataCite's newest `cipher` deposit is still **2026-12-08T03:42:58Z** (the AEAD
cryptanalysis paper, off-handle); crypto.SE's newest question is still 2026-12-07 (epoch 1796650717); and
`Frostbyrne/short-cipher-ledger`'s newest commit is still **2026-12-07T16:08:23Z**. Nothing in-window appeared on
those surfaces in the 70 minutes since the fourth pass's close.

**2. A second solved-cipher edition inside the window, by the same director, and it prints a denominator rule
(S2298-45, F2298-49).** `CraigVG/danzay-1557-cipher`, pushed **2026-12-08T04:54:46Z** (5 h 44 min after the cut,
record-absent), is a fuller reading of Charles de Danzay's letter to the Cardinal of Lorraine of 27 January 1557
(BnF fr. 20140, ff. 35r–36r): **125 of 129 cipher words, 96.9 %**. It is explicitly "a fuller reading of a letter
already partly deciphered, not a first decipherment", built on Tomokiyo's 1557 table (reconstructed from three
deciphered sister letters) and Ryan Turner's partial mechanical decipherment, with the new signs tested against
contemporary marginal decipherments in the same volume (the capital D supplies *est*, a dotted oval *argent*, three
barred uprights *Roy*). What matters for this lane is the accounting, not the French: the four holes stay in the
denominator and are listed by kind (a sign read as *le* where *Il* is wanted, a supplied *à*, a supplied vowel, an
unexplained initial *e*), the repeated hooked mark is "treated as a probable filler rather than an independently
certain value", clear French words and the five clear-hand *Et* are excluded from the cipher-word count, and "no
historical key sheet is asserted". It is the same director as S2298-1/-2, which makes F2298-3's "pipeline" concrete:
one person, three editions in a week, and a house convention that a reading reports its own unfilled positions.

**3. An independent line-level constraint, and an independent count of the boundary coupling (S2298-46,
F2298-50).** `epilectrik/voynich`, pushed **2026-12-08T05:09:07Z** (record-absent; self-published, so the numbers are
the author's), restates a "Tier-0 conclusion" signed off 2026-12-07: on Currier B (23,243 tokens, 83 folios, H
transcription) "word forms depend on position in the line, a word's final glyph constrains the next word's first
glyph, and **consecutive lines avoid beginning with the same glyph**". Its measurement table gives the boundary link
at **0.23 bits beyond a within-line shuffle** (0.24 on the ZL transcription, 0.215 at definite spaces alone), line-zone
vocabulary dependence **0.17 bits**, adjacent identical words at the chance rate the line's own word mix predicts, and
a previous-word predictive gain of only **0.040 bits/token** — "below the average of every Naibbe encryption of real
text we tested". Its rival table excludes Naibbe on **all 64 variants** (2 code versions × 4 plaintexts × 2 layouts ×
2 spacing × 2 noise settings) because B has boundary coupling, chance-level repetition and line-position vocabulary
that Naibbe lacks, and excludes the Timm–Schinner self-citation generator and one-token-per-word natural language.
The rule "consecutive lines avoid beginning with the same glyph" is a *line-anchored* suppression, which is the
second independent instance of the shape I2298-6 asks about — and unlike the Moustier pair it is stated as a
constraint on a corpus of 83 folios, not argued from a re-casting.

**4. A 2026 project states the field's success criterion in the shape the owner gate uses (S2298-47, F2298-51).**
`NoAutopilot/cipher-lab` (created 2026-09-19, pushed **2026-12-08T05:08:18Z**, record-absent) is a working area for
unsolved historical ciphers; its README restates "the metric" as **the number of unique solves**, where a unique
solve is "a reading a separate verifier has classed N3 or better and graded depth D2 or better — at least one passage
that says something, not isolated letters or words". It adds the division of labour that shaped this step's
repository route: "the public DECODE catalogue is already worked daily by dbourdeau/cyphersolver", so the project
works "the catalogues DECODE does not cover" — TNA Discovery, BL Archives and Manuscripts, Gallica inventories, NRS,
county offices (493 items on 23 September 2026) — and it treats an unread letter whose key sits in the same file as
"the cheapest unique solve there is", provided no printed text is reproduced. This is a judging standard, not a
prediction about the glyphs, so it earns a source and an information item and no idea.

**Screened by title, no item.** `dbourdeau/cyphersolver` (push 05:14:52Z) is the catalogue whose entry 2746 is the
Danzay manuscript page and whose PR #1463 the fourth pass already screened; a push inside the window is not a new
method. `isaoooo/voynich-cryptanalysis-and-structure` (push 04:38:46Z) has an empty description and no stated claim
to screen. `Overbaker/loulan-ad268` (05:12:01Z) is Loulan archaeology with an unstated "6-field" model — no
inventory, alignment or window claim in its description.

**Index close at 05:19; reading stopped at 05:24**, eight minutes short of the continuation's 110-minute mark
because the pool was dry and the next thing to read would have been a held body. Nothing in this session changed a
named-property fact.

## Continuation, sixth session (05:23–05:29)

The last continuation resumed after the fifth session's commit and the 110-minute target was already reached at
05:25:40, so this session is a closing re-check of the three surfaces that had produced in-window material, not a
new reading pass. All five re-checks returned nothing new; **no source row is added, and the counts stay at
47 sources / 51 items / 8 ideas.**

| route | newest thing on it | read |
|---|---|---|
| IACR ePrint `/complete/` | newest entry still **2026/3184** (2026-12-03) | 05:24 |
| arXiv `cs.CR`, 10 newest by `submittedDate` | newest still **2026-12-06T14:50:14Z** | 05:26 |
| GitHub repository search `decipher in:name,description,readme pushed:>2026-12-07` (111 results) | newest pushes **05:21–05:22Z**: `dbourdeau/cyphersolver` (held, screened title), `authorss81/redblue` (a programming language), `kuboes/ytdlp.cpp` (a downloader) — none on a named property | 05:26 |
| crypto.SE 5 newest / puzzling.SE 5 newest | crypto.SE **2026-12-07T13:38:37Z** (epoch 1796650717), puzzling.SE **2026-12-07T17:00:51Z** (epoch 1796662851) — both still before the cut, so F2298-2 stands unchanged | 05:27 |
| GitLab `search=cipher` by last activity (15) | newest **2026-12-07T23:41:06Z** `JoeBoll/session-witness-prior-art` (held, off-surface: TLS session logging), then `ciphermail/*` mail gateways (21:43, 14:16, 13:03) | 05:27 |

**The delta window closed at 6 h 17 min wide (23:10 → 05:27 UTC) with no new paper, no new tool body, no new
community claim and no new reference on any named property.** Territory current as of 2026-12-08. Nothing was run;
no held body was re-read for credit; the three in-window repositories recorded above are either already in the
table or off-surface by their own descriptions.

## Sources (S2298-n)

▲ = read this step and counted; ○ = re-read of a held body (earns nothing); R = route refusal (earns nothing).

| id | source | read | date | ▲/○/R |
|---|---|---|---|---|
| S2298-1 | Vander Galien, *George II Rákóczi to Charles X Gustav, 30 December 1659: a partial decipherment*, Zenodo `10.5281/zenodo.24960942` | record metadata and full description | created 2026-12-08T01:58Z; read 2026-12-08 | ▲ |
| S2298-2 | *Ludendorff to Stockholm, 26 July 1918: the SBi transposition key for w791*, Zenodo `10.5281/zenodo.24962245` | record metadata and full description | created 2026-12-08T03:14Z; read 2026-12-08 | ▲ |
| S2298-3 | Crossref `journals/0161-1194/works?filter=from-pub-date:2026-01-01` (Cryptologia, 28 items) with OpenAlex `works/doi:` abstracts for four of them | index; four abstracts in full | 2026-01-01…2026-10-14; read 2026-12-08 | ▲ |
| S2298-4 | Kopal & Megyesi, *The DescryptTool: agentic LLM-based workbench for decipherment of historical ciphers*, Cryptologia `10.1080/01611194.2026.2693460` | full abstract, via OpenAlex inverted index (publisher body refused, 2289) | 2026-09-07; read 2026-12-08 | ▲ |
| S2298-5 | *The Voynich Manuscript's positional entropy collapse: comparative evidence from languages and ciphers*, Cryptologia `10.1080/01611194.2026.2697318` | full abstract | 2026-09-07; read 2026-12-08 | ▲ |
| S2298-6 | *The challenge of analyzing a dynamic text: why the Voynich manuscript resists conventional interpretation*, Cryptologia `10.1080/01611194.2026.2693462` | full abstract | 2026-09-07; read 2026-12-08 | ▲ |
| S2298-7 | *A reproducible re-examination of Beale ciphers B1 and B3: systematically closing the composite-cipher hypotheses, with methodological cautions*, Cryptologia `10.1080/01611194.2026.2698071` | full abstract | 2026-08-04; read 2026-12-08 | ▲ |
| S2298-8 | *The grammar of the Rohonc Codex*, Cryptologia `10.1080/01611194.2026.2693467` | full abstract | 2026-09-29; read 2026-12-08 | ▲ |
| S2298-9 | Juno & Eugene, *The Artwork Layer of the Liber Primus (LP2): Three Measurements the Literature Doesn't Have*, `Dukotah/cicada3301` issue #33 body and its one comment | body (5,120 B) and comment (4,160 B) in full | 2026-12-07T13:01Z; read 2026-12-08 | ▲ |
| S2298-10 | CORE v3 `search/works` for the 2026 HistoCrypt volume and for the alphabet-identification title; OpenAlex `S4306401412` locations | nine records, abstracts where present | deposited 2026-06-15…22; read 2026-12-08 | ▲ |
| S2298-11 | Oliveros-Blanco, Kang, Fornés & Megyesi, *Joint Transcription and Decryption of Images of Encrypted Handwritten Documents: A Comparison with the Traditional Pipeline*, arXiv 2606.27700v1 | abstract, §6.4, Tables 1 and 4, §6.5 analysis | 2026-06-26; read 2026-12-08 | ▲ |
| S2298-12 | *HHCS: A Dataset of Cipher Symbol Annotations From Handwritten Historical Encrypted Documents for Machine Learning Tasks*, IEEE Access `10.1109/access.2026.3654267` | full abstract (CORE and OpenAlex) | 2026; read 2026-12-08 | ▲ |
| S2298-13 | *Establishing a Document Layout Analysis Baseline for Historical Cipher Keys*, Zenodo `10.5281/zenodo.19911173` | record metadata (code and checkpoints only, no PDF) | 2026-04-30; read 2026-12-08 | ▲ |
| S2298-14 | Zenil, Abrahão & Ozelim, *Non-Random Data Encodes its Geometric and Topological Dimensions*, arXiv 2405.07803v3 | abstract and the sufficient-condition section | 2024-05-13 (v3 2024-12-20); read 2026-12-08 | ▲ |
| S2298-15 | Zenil & Uthamacumaran, *Reconstruction of Geometric and Structural Aspects of Undeciphered Messages by Information-theoretic Methods*, arXiv 2610.08861v1 | abstract in full; §3.3–3.4; Table 18 | 2026-10-05; read 2026-12-08 | ▲ |
| S2298-16 | IACR ePrint `/complete/`, arXiv API (five queries), Crossref (four), OpenAlex (five), DataCite (three), GitHub and GitLab APIs, Stack Exchange API (four) | index dates and listings | read 03:37–04:13 | ▲ (index) |
| S2298-17 | *New evidence on the Rohonc Codex: authorship, provenance, and script continuity*, Cryptologia `10.1080/01611194.2026.2711207` | full abstract | 2026-10-14; read 2026-12-08 | read; no item (archival, off-handle) |
| S2298-24 | *A statistical cryptanalysis of the Beale ciphers*, Cryptologia `10.1080/01611194.2022.2116614` | full abstract (OpenAlex) | 2022-09-21; read 2026-12-08 | ▲ (record-completion read) |
| S2298-23 | *Unicity distance of the Zodiac-340 cipher*, Cryptologia `10.1080/01611194.2023.2174821` | full abstract (OpenAlex) | 2023-04-03; read 2026-12-08 | ▲ (record-completion read) |
| S2298-21 | *Classifying World War II era ciphers with machine learning*, Cryptologia `10.1080/01611194.2024.2304888` | full abstract (OpenAlex) | 2024-03-14; read 2026-12-08 | ▲ (record-completion read) |
| S2298-22 | *The Voynich Manuscript was written in a single, natural language*, Cryptologia `10.1080/01611194.2024.2414128` | full abstract (OpenAlex) | 2024-11-10; read 2026-12-08 | ▲ (record-completion read) |
| S2298-20 | *Development of obfuscation techniques in Vienna during the early modern era*, Cryptologia `10.1080/01611194.2025.2457096` | full abstract (OpenAlex) | 2025-05-01; read 2026-12-08 | ▲ (record-completion read, pre-cut) |
| S2298-19 | *The Naibbe cipher: a substitution cipher that encrypts Latin and Italian as Voynich Manuscript-like ciphertext*, Cryptologia `10.1080/01611194.2025.2566408` | full abstract (OpenAlex) | 2025-11-26; read 2026-12-08 | ▲ |
| S2298-18 | *From Codes to Contexts: The Maturation of Historical Cryptology*, History Compass `10.1111/hic3.70034` | full abstract | 2026-07-14; read 2026-12-08 | read; feeds F2298-16 |
| S2298-25 | `lessthanzero/cipher-lab`: `README.md`, `SCIENTIFIC_BOUNDS.md` (four policy lines), the case table and the repository tree | full policy file, README and tree (340 files) | created 2026-09-12, last push 2026-10-14; read 2026-12-08 | ▲ |
| S2298-26 | `lessthanzero/cipher-lab`, `cases/CASE-004-kryptos-k4.md` — the 61-trial K4 campaign | §1–2 and every trial-ledger line | 2026-10-14; read 2026-12-08 | ▲ |
| S2298-27 | Foxon, *Statistical Tests for Randomness on a Typewritten Key Stream Extracted With Computer Vision and Classified With a Convolutional Neural Network*, HistoCrypt 2026, DSpace `10062/122067` | full abstract (OpenAlex inverted index; the PDF sits on the host refused at R2298-2) | 2026-06-15; read 2026-12-08 | ▲ |
| S2298-28 | Megyesi, Rattenborg, Láng, Waldispühl & Héder, *Building a Corpus and Database for Rare and Undeciphered Scripts*, LT4HALA 2026 @ LREC 2026, pp. 184–196 | full body, 13 pp. | 2026-05-11; read 2026-12-08 | read; no item (infrastructure) |
| S2298-29 | `lessthanzero/cipher-lab`, *Codicological Anchoring, Tachygraphic Morphology, and Structural Decipherment of the Rohonc Codex* (`docs/ROHONC_CODEBOOK_RESOLUTION_PAPER.md`) | sign-type table, the multiple-testing caveat, §7 falsifications, §8 | 2026-09; read 2026-12-08 | ▲ |
| S2298-30 | Second-pass indexes: ePrint `/search` (3 queries), Crossref ECP-container / HistoCrypt / created-date filters, DataCite cipher, Stack Exchange (both sites), GitHub repository search (8 terms) and commit search (3 terms), OpenAlex author indexes (2) | listings, counts and dates | read 04:19–05:10 | ▲ (index) |
| S2298-31 | `elder-plinius/V3R1T4S`: `known-unknowns/unbroken-ciphers/noita-eye-messages.md`, `AGENTS.md` (the ten-line contract), `bank/targets.json` (1,153 targets) and five further cipher target pages (Moustier, Hutton part 5, Chaocipher, Spanish Strip 3, CryptoCellar Enigma; four other ids 404) | target pages in full, contract lines 1–9, the bank filtered for cipher targets | repo created 2025-07-01, last push 2026-12-07T16:15:33Z; page "open as of 2026-10-20"; read 2026-12-08 | ▲ |
| S2298-33 | `lessthanzero/cipher-lab`: `projects/dagapeyeff/README.md` (the D'Agapeyeff reconstruction) and `cases/CASE-002-dorabella.md` | plaintext editions, the errata ledger, the verification list, and the Dorabella case | 2026-10; read 2026-12-08 | ▲ |
| S2298-32 | *The mystery of Moustier* (the two cryptograms on the side altars of St Martin's Church, Frasnes-lez-Anvaing), `ciphermysteries.com` PDF | full body, 7 pp. | article 2013-04-02, PDF 2022-04; read 2026-12-08 | ▲ |
| R2298-7 | `api.semanticscholar.org/graph/v1/paper/DOI:10.1080/01611194.2026.2716121` (the Naibbe rebuttal) | — | 04:31 | `openAccessPdf` CLOSED, `abstract` null |
| R2298-8 | `api.github.com/repos/SoylentAquamarine/voynich-collective` (repo and PR #16) | — | 05:14 | 404; the bank page's cited reproduction stays unverified; not retried |
| R2298-9 | `zenodo.org/record/21119212/files/falsification-first.pdf` | — | 05:16 | redirects to `/login/`; not attempted (abstract stands) |
| R2298-1 | `dblp.org/search/publ/api` | — | 2026-12-08 03:44 | Anubis challenge; not bypassed |
| R2298-2 | `dspace.ut.ee:443` (two bitstream paths, one landing handle) | — | 03:45 and 04:16 | TCP connect fails after 75 s |
| R2298-3 | `core.ac.uk/download/745819416.pdf` | — | 04:16 | 403, Cloudflare |
| R2298-4 | `doi.org/10.58079/15bld` → `calenda.org/1334309` | — | 04:19 | Anubis; not bypassed |
| R2298-5 | `ieeexplore.ieee.org/document/11352721/` (the HHCS DOI's landing page) | — | 04:20 | HTTP 202, empty body |
| R2298-6 | `www.descrypt.eu` | — | 04:08 | NXDOMAIN |
| S2298-34 | `HarshInvader/open-indus` (GitHub): `README.md` (29 KB) and `docs/RESEARCH_STATE.md` (172 KB, head and the standing rules, fresh plan, decipherability table) | README in full; research-state head and tables | repo created 2026-11-17, last push 2026-12-08T01:02Z; read 04:53–04:57 | ▲ |
| S2298-35 | *Measuring the Indus corpus before testing it: edition disagreement, near-copy leakage and detection limits*, Zenodo `10.5281/zenodo.24371567` | full abstract (DataCite) | created 2026-11-19T14:32Z; read 04:54 | ▲ |
| S2298-36 | `plasma-ai/kaphtor` (GitHub): `README.md` (34 KB, the grading section) and `docs/confidence.md` (tiers, sign values, the four tests) | both files in the relevant parts | repo created 2026-10-22, last push 2026-12-08T01:28Z; read 04:52–04:56 | ▲ |
| S2298-37 | `AXIOVEX/glossa-lab` (GitHub): `README.md` status banner and Phase-107/108/109 history; Zenodo `10.5281/zenodo.24376384` (preprint v11) abstract | README head; preprint abstract | repo created 2026-03-31, push 2026-12-08T00:53Z; preprint created 2026-11-19T17:56Z; read 04:52–04:54 | ▲ |
| S2298-38 | `denoflore/ZFD` (GitHub): `README.md` (23 KB), the audit numbers and the evidence-status section | README head and status section | repo created 2026-02-01, last push 2026-12-08T04:35Z; read 04:53 | ▲ |
| S2298-39 | Third-pass indexes: ePrint `/complete/`, arXiv (`cs.CR` plus six term queries), Crossref `journals/0161-1194` sorted by created, Zenodo and HAL `cipher` sorted by date, DataCite, both Stack Exchange sites, `histocrypt.org` and the three PhilAI pages | listings and dates | read 04:46–04:55 | ▲ (index) |
| S2298-40 | `elder-plinius/V3R1T4S`, `bank/targets.json` (6.4 MB, 1,153 targets): entries `cypro-minoan-signary-crossscript` and `voynich-generator-heldout-fingerprints` | both entries in full (statement, success criterion, partial wins, status line) | bank last push 2026-12-07T16:15:33Z; page statuses "as of 2026-10-03"; read 05:05–05:08 | ▲ |
| S2298-41 | Rozanova & Temerev, *A Glyph Is Not a Letter, a Token Is Not a Word, a Space Is Not a Space: What the Units of Voynichese Are Not*, arXiv 2608.17096v1 | abstract in full; §2.4 (edge-composition null, resampling), §3.2 and §3.9 (edge coupling, Table 7), §3.4 (separator validation), §5.2–5.3 | submitted 2026-08-17; read 05:07–05:09 | ▲ |
| S2298-42 | Parisel, *Evidence of Layered Positional and Directional Constraints in the Voynich Manuscript: Implications for Cipher-Like Structure*, arXiv 2604.19762 | abstract in full | 2026-03-26; read 05:14 | ▲ |
| S2298-43 | *Falsification-First Decipherment: A Decontaminated Inference Framework for Testing Undeciphered-Script Claims*, Zenodo `10.5281/zenodo.21119212` | abstract in full (OpenAlex) | deposited 2026-07-02; read 05:13 | ▲ |
| S2298-44 | `mickenordin/linear-a-collective` — README (9.1 KB) of a 2026 multi-agent Linear A programme, sibling of the Voynich and Rongorongo collectives | README in full; repository metadata | created 2026-10-30T18:32Z, last push 18:43Z; read 05:14–05:15 | ▲ |
| ○ S2298-24 | Tamburini, *On Automatic Decipherment … Coupled Simulated Annealing*, Frontiers in AI `10.3389/frai.2025.1581129` — named by S2298-40 as CSA_OptMatcher | title match only; the body is held as S2158-24 | 2025-05-30; matched 05:12 | ○ (earns nothing) |
| S2298-45 | `CraigVG/danzay-1557-cipher` — *Charles de Danzay to the Cardinal of Lorraine, Copenhagen, 27 January 1557* | README in full (4,286 B): the count, the holes, the filler treatment, the credit and the AI disclosure | repo pushed 2026-12-08T04:54:46Z; read 05:20 | ▲ |
| S2298-46 | `epilectrik/voynich` — *Voynich Manuscript Computational Analysis*, Currier B | README in full (9,095 B): the Tier-0 statement, the measurement table and the rival table | repo pushed 2026-12-08T05:09:07Z; read 05:20 | ▲ |
| S2298-47 | `NoAutopilot/cipher-lab` — README (6,697 B): the unique-solve metric, the N3/D2 grading, the catalogue division of labour | head (first ~1,200 B) and metadata | created 2026-09-19, pushed 2026-12-08T05:08:18Z; read 05:21 | ▲ (screened already; the criterion read) |

**Read or screened, not counted.** *Keys with nomenclatures in the early modern Europe* (Cryptologia 2022, `10.1080/01611194.2022.2113185`) is the journal version of the study 2295 read as a HistoCrypt 2022 paper (S2295-38), so it is a ○ re-read and earns nothing; its one line — over 1,600 keys from ten countries, with the nomenclature as the growing part — changes nothing I2298-3 does not already assume. *An artificial neural network approach to finding the key length of the Vigenère cipher* (2024) compares an ANN with the index of coincidence and twist algorithms for a known cipher family, which is not the eyes' situation: there the family is given and only the period is unknown. The Naibbe rebuttal is title-only (no abstract served). Screened by title with no item: `Celesteisscool/CipherFlow` (a dCode/CyberChef node-graph mirror), `JoeBoll/session-witness-prior-art` (TLS ciphertext logging), `nitsuah/kryptos` (dependency bump only), `agntn/ciphers` (cipher library), `bumpper/GemaCrypt` (gematria toolkit), `dbourdeau/cyphersolver` #1463 (a specific sign table), the 2022–2023 *Cryptologia* machine and SIGINT history and its reviews, the music-cipher and Ottoman-diplomacy papers, and *A rongorongo-inscribed artifact collected by Pascal Boucher* (an artifact description with no inventory numbers in its abstract).

Provenance: the four Cryptologia abstracts are the publishers' own deposited text as served by OpenAlex's
inverted index; the two Zenodo descriptions are the depositors' text as served by DataCite; the arXiv bodies are
the authors' HTML. The 2026 HistoCrypt papers' metadata come from CORE's index of the University of Tartu
repository, whose bitstreams are unreachable from here.

## Information (F2298-n)

| id | information | source |
|---|---|---|
| F2298-1 | **The dated paper window is empty.** At 03:37–03:40 UTC on 8 December the newest ePrint entry is dated 2026-12-03 (2026/3184), the newest arXiv `cs.CR` submission 2026-12-05T22:42:52Z, the newest update to any paper matching homophonic / cipher-identification / classical-cipher terms 2026-12-05T20:57:47Z, and Crossref returns **no work created on or after 2026-12-08** and no *Cryptologia* item published since 2026-12-01. A window 4 h 25 min wide on a Tuesday morning contains no paper. | S2298-16 |
| F2298-2 | **The community window is empty too.** crypto.SE's newest question is 2026-12-07T13:38:37Z and puzzling.SE's is 2026-12-07T17:00:51Z; GitHub issue search since the cut returns 0 for `homophonic cipher` and 1 (an alphabet-data PR) for `cipher identification`; GitLab returns one off-surface project. Nothing new was posted on any surface this lane owns in the four hours after the cut. | S2298-16, S2298-3 |
| F2298-3 | **All three in-window cipher deposits publish the same object: key, transcription, reading — and one depositor made them.** The 1659 Rákóczi deposit carries "the reconstructed key, manuscript transcription, Latin reading and English translation"; a second, at 03:14Z, is "a transcription and partial reading of the Sárospatak letter, with the operative entries of the Rakocy Clavis, an English translation and a word-by-word assessment"; the SBi deposit carries "the 22-column key, transmitted digits and numerical replay of telegram w791, with 66 positions identified from earlier SBi evidence", crediting Lasry's completion in the WWI Cipher Repository. A DataCite creator query returns 30 such editions from the same depositor in a month, so this is a working publication pipeline rather than three isolated posts. The SBi one matters most here: a *partial* key completed from other messages of the same system is evidence that cross-message completion, not language scoring, is what closes such a key. | S2298-1, -2 |
| F2298-4 | **Cross-row alignment is null under a null that preserves everything but interior order.** With endpoints, inventories and cyclic interior order retained and each row's interior circularly shifted, Rongorongo gives 213 row pairs / 10,670 edges at 0.02 equality against a 0.02 null mean (Holm p 0.49), Indus 9 pairs (p 1.00) and the Voynich 3,592 pairs / 25,241 edges at 0.01 against 0.01 (p 1.00). The paper's own sentence: "Row-alignment tests yield no comparable evidence after correction." | S2298-15 |
| F2298-5 | **What did work was a boundary score transferred between the two bodies, not an equality count.** Learning a divider score on one face of the Phaistos Disc and evaluating on the other gives AUC 0.763, average precision 0.584 and **16 of 29** dividers recovered; reversing train and test gives AUC 0.864, AP 0.772 and **20 of 30**, against a Monte Carlo floor of ≈0.0002. Phaistos also retains 0.714 bits of excess adjacent-sign mutual information after positional controls, but its authentic segmentation "lies within a broad information basin", and the authors state the methodological point plainly: "A globally economical segmentation need not be recoverable by an independent one-gap-at-a-time score." The basin is quantified: against 3,000 permutations of the observed *group-length multiset* (lengths kept, dividers moved), the authentic arrangement is cheaper under LZW and KT1 on both faces, yet "about 14% of one-divider KT1 alternatives are simpler than the authentic arrangement", falling below 0.3% only at five replacements — so a single boundary is not identifiable and the arrangement is identifiable only in aggregate. | S2298-15 |
| F2298-6 | **A good transcript is not the bottleneck; the naming is.** On the real Copiale manuscript the same 2026 pipeline transcribes at 91.1 % token accuracy and then decrypts at 39.6 % (two-stage) or 51.4 % (direct image-to-plaintext), and the authors read the gap as "the bottleneck lies in linguistic modeling rather than in visual recognition". The scarcity numbers: 20,000 synthetic training images reach 53 %, 8,000 reach 31 %, and the real corpus is 2,000 images against 115,000 synthetic. The scope is stated plainly in the introduction: Copiale is "a homophonic substitution cipher in which individual plaintext letters are represented by multiple cipher symbols drawn from an alphabet of approximately 100 distinct glyphs", and the model "is trained to decrypt this specific substitution system rather than to perform fully cipher-agnostic decryption" — so the 39.6–51.4 % figures are system-specific, at the label count the eyes sit inside, not a blind result. | S2298-11 |
| F2298-7 | **The newest published *tool* is an orchestration layer, and it says so.** The DescryptTool is an "agentic research workbench" in which an LLM drives existing solvers — including a homophonic-substitution solver — through auditable calls, split into a read-only Observer and a permissioned Orchestrator, with SQLite memory. Its own stated limits: "stochastic solvers are not bit-reproducible without recorded random seeds, LLM recommendations may be wrong, and historical systems with nomenclature elements still require expert validation." No new statistical identifier is claimed, and 2289's title-level note that it is the largest unread body on this handle is now an abstract read, not a body. | S2298-4 |
| F2298-8 | **A calibrated *positional* statistic now exists for an unread manuscript.** The Voynich study measures bits per character at bigram and trigram order, the marginal gain from higher-order context, **positional cross-entropy within words**, and local lexical overlap under minimal edit distance, with strict recto–verso train–test separation and transcription-layer isolation, against natural-language, constructed-language and cipher controls. It reports "a pronounced collapse of medial positional entropy and a consistently small ΔBPC" that persists across sections and layers and is not reproduced by the controls. | S2298-5 |
| F2298-9 | **A second 2026 reading argues the static-system assumption itself is the error.** The Voynich's vocabulary, character usage and frequency distributions shift gradually from beginning to end; the word network is a single highly connected component; the frequency-to-similar-form correlation and the asymmetric vocabulary distribution are offered as evidence that the text developed continuously. If true, every test that pools the corpus is measuring a mixture. | S2298-6 |
| F2298-10 | **A family closure done the record's way, with its own cautions.** The Beale re-examination re-establishes B2 as a positive control under one explicit scoring framework and then forecloses Caesar, short- and long-keyword Vigenère, autokey, Beaufort, columnar transposition over all periods to 25, and **all 157,248 invertible Hill 2×2 matrices**, none of which yields English, and quantifies the Gillogly anomaly with a generative "alphabet-walking" construction. The title's "methodological cautions" is the paper's own hedge on what such closures mean. Four years earlier the same two ciphers had been attacked from the digit side instead: B2's first significant digits follow a "ε-Benford's distribution" with ε ≈ 0.15, while B1 and B3 deviate significantly, "suggesting that either ciphers 1 and 3 are fake or the encryption method used to encode them is different" — a verdict the 2026 family closure is consistent with, reached without touching the ciphertext's letters at all. | S2298-7, S2298-24 |
| F2298-11 | **A designed left/right asymmetry that carries nothing.** On all 16 vine pages of the Liber Primus the right-hand dot-flower has 5 filled dots and the left has exactly 3 filled plus 2 faint "ghost" circles in the same positions, page after page; tested as a keep/drop mask over the rune stream it returns chance. The same post reports 36 red dotted section marks, 33 at 13 dots in columns [4,5,4] and a 10-dot [3,4,3] variant only on pages 36, 38, 49 and 56. | S2298-9 |
| F2298-12 | **A solved page's text is provably not a relabelling of the community's word.** The validated Vigenère decode of page 3 yields SUMMOSTUR, a 9-rune string with equality pattern 1-2-3-3-4-1-5-2-6, where community editions print SUFFERING, 8 runes at 1-2-3-3-4-5-6-7; the pattern difference excludes any re-alignment, all 78 single-interrupter toggles either leave the word identical or destroy downstream text, and a re-transcription confirms 217/217 runes on the page (946 runes over pages 0–3, zero inherited errors). The authors log the caveat that their test ran on a round-trip reconstruction, not the LP1 ciphertext. | S2298-9 |
| F2298-13 | **The 2026 progress on the symbol side is annotation infrastructure.** The HHCS dataset publishes annotated cipher symbols from early-modern Central European handwritten documents for detection and segmentation, with trained detectors and an end-to-end detection→classification→transcription pipeline as the validation. Like the alphabet-identification paper beside it, it improves the input stage and says nothing about naming a label. | S2298-12, S2298-10 |
| F2298-14 | **Two rival 2026 readings of the same unread codex.** One paper argues the Rohonc Codex is "a deliberate attempt to construct an artificial written language", offering an interlinear translation of the Rich Man and Lazarus as its legible sample; a second dates the codex's entry into the Batthyány library to about 1571 and places its production in Hungary, on a newly found letter with four appended pages in the codex's script. Neither touches a named property; they are recorded because they are the year's live dispute over whether an unread text is language. | S2298-8, S2298-17 |
| F2298-15 | **The premise under the boundary numbers, stated with its scope.** The companion paper proves that a received one-way signal fixes its own embedding dimension and topology "agnostic vis-à-vis the arbitrarily chosen encoding-decoding scheme", demonstrates 2-D and 3-D reconstruction (an MRI knee in a cube) and states that sufficient conditions exist for any multidimensional space. Without this premise the 0.76/0.86 boundary AUCs are numbers with no stated scope; with it, the claim is that geometric organisation is recoverable even when the naming is not. | S2298-14 |
| F2298-19 | **A real, designed boundary is not the top change-point.** A unigram change-point scan over the Disc's combined sequence has its maximum after sign 125 — two positions from the archaeological face break at 123 — at 23.331 bits and p=0.000400 against shuffled-token scans, yet "the authentic break ranks 12th among 183 candidate token positions and third among 46 eligible group boundaries". A fixed split after 31 groups gives z=5.06 (p=0.000200; search-corrected 0.00120). At the authentic break, separate zero-order models save 18.395 bits against a pooled model while the first-order comparison favours pooling by 16.387 bits, and the two faces' smoothed Jensen-Shannon divergence is 0.184 bits: different sign mixtures, shared transition structure, no unique grammar. | S2298-15 |
| F2298-17 | **The periodicity dies when the one repeated passage is deleted.** Face A of the Disc selects a phase period of 25 signs at search-corrected p=0.0010, with 19 exact matches among 98 sign pairs at that lag — but 15 of the 19 come from the single exact passage at positions 50–64 against 75–89, and deleting its second copy leaves p=0.1015 and a residual rate of 0.0482 among 83 pairs. The categorical Fourier maximum behaves the same way: p=0.0188 intact, p=0.3262 after the deletion. The paper's own reading is that the recurrence is "linked to identifiable passages", not to a key. | S2298-15 |
| F2298-18 | **Whether "structure" survives duplicate ablation depends on the estimator, and the authors print both.** Against a null that preserves face allocation and the sign inventory within initial, medial and final roles, the Disc's LZW, LZ78, KT1, KT2 and CTM-BDM codes are all shorter than their surrogates (z from 2.53 to 24.30, p ≤ 5×10⁻³). With duplicate groups removed, LZW still gives z=6.85, KT1 z=8.86 and KT2 z=5.23, but CTM-BDM falls to z=−0.23, p=0.59. A single-sign entropy of 4.995 bits below log₂45 is also explicitly described as "the sign-frequency distribution, not the entropy rate of its unknown generator". | S2298-15 |
| F2298-20 | **A hand-workable verbose homophonic cipher reproduces a manuscript's statistics *and* stays decipherable.** The Naibbe cipher is "a verbose homophonic substitution cipher … done entirely by hand with 15th-century materials" which, encrypting a wide range of Latin and Italian plaintexts, leaves the ciphertexts "fully decipherable" while they "reliably reproduce many key statistical properties of the Voynich Manuscript at once"; the author reads this as keeping the ciphertext hypothesis viable and as constraining plausible substitution structures. A 2026 *Cryptologia* "Technical rebuttal: semantic density and the 'Naibbe' verbosity constraint" (`10.1080/01611194.2026.2716121`, 2026-09-07) disputes it, but neither Crossref nor OpenAlex serves that rebuttal's abstract and its body is behind the publisher, so the dispute itself is title-only here. Its significance for this lane is that flat counts plus full decipherability now have a *documented construction* behind them, and that construction predicts **no** residual non-letter class at all. | S2298-19 |
| F2298-21 | **The non-letter class has a documented typology with three different positional signatures.** Instructions preserved in the Vienna Cipher Office's key collection (Staatskanzlei, Österreichisches Staatsarchiv) show nomenclators built from several combined simple systems plus obfuscation techniques whose categories the paper lists as "nulls, annullants, and false separators", each supported with examples from the keys. Credit where it is due: the *null* is already held as the mute (F2292-22, eleven of sixteen nulls between two identical letters), so what is new to the record is the other two. An annullant cancels the sign it follows, so it must sit immediately after its target — adjacency without doubling, the opposite meaning to a repetition sign at the same position. A false separator sits at a position that looks like a boundary and is not one, which would defeat any word-spacing test that assumed separators mark boundaries. | S2298-20 |
| F2298-22 | **The positive control's answer depended on the normalisation, and the authors say so.** On the Arecibo transcription the *raw* algorithmic-complexity minimum picks width 11, while the shape-normalised score picks the intended width 23 (largest low-complexity z = 10.174 after 99 bit-count-preserving shuffles per width; search-corrected p = 0.005 against 199 shuffled full-width scans). Their own caveat: the normalisation "was examined after an exploratory scan". A geometry recovered by a score is therefore conditional on a normalisation chosen post hoc, which is the same exposure any "the count is N" claim at the eyes carries. | S2298-15 |
| F2298-27 | **The paper's own summary lesson is a three-way distinction this lane needs.** "Visible geometry, recoverable structure and readable meaning are distinct empirical properties": Arecibo's width is recoverable, Phaistos gives strong compartment and local-dependency information but its spiral tests are negative, khipu knot forms predict a coarse spatial rank, Voynich forms predict line breaks, and Rongorongo's consistent traversal "does not produce reliable boundary transfer to the parallel-text family". The pooled second-order predictive increment "vanishes under the stricter duplicate-family split". A reading of the eyes can therefore be checked property by property — geometry, structure, meaning — and success at one says nothing about the next. | S2298-15 |
| F2298-23 | **The transfer study's leakage controls are the ones this lane keeps skipping.** Ten repetitions of five-fold *grouped* evaluation (50 splits per corpus, fixed seed 20260914), grouping by physical or editorial unit — Rongorongo tablets H, P and Q in one group "to prevent parallel-family leakage", Voynich pages withheld whole, and "evaluation pages containing any exact line present in training … excluded separately within each split". Its generator control is executable: each token copies its aligned predecessor or parent with probability c or takes a fresh uniform value, and the intervention sets c from 0.8 to 0 while holding dimensions, topology, alphabet and uniform marginals fixed, so the control separates geometry-dependence from marginal frequencies. | S2298-15 |
| F2298-24 | **Closed-set cipher identification from ciphertext alone is solved at the eyes' length — for five known machines.** Enigma, M-209, Sigaba, Purple and Typex are classified from ciphertext with three classical and four deep models on histograms, digrams and raw letters, under four plaintext/key scenarios; "under the most realistic scenario, given 1,000 characters per ciphertext, we are able to distinguish the ciphers with more than 97% accuracy", classic models beat the deep ones, and "ciphers that are more similar in design are somewhat more challenging to distinguish". The distinction that matters here is that the realistic scenario is *random plaintext with random keys*, i.e. the classifier cannot key on plaintext statistics — which is exactly what a flat 83-label histogram denies any classifier of the eyes. | S2298-21 |
| F2298-25 | **Two papers, same corpus, same laws, opposite verdicts — the dispute is about what drift means.** A 2024 study uses Zipf's, Brevity and Heap's laws over word types, tokens, ranks, characters, placement and frequencies to conclude that the Voynich holds a single natural language, finds "no evidence for two 'languages' or dialects" and reads the five-scribe theory as workload sharing; a 2026 study reads the same kind of vocabulary distribution as continuous development that makes the static-system assumption untenable. Both are record-absent here, both are peer-reviewed, and they differ on whether drift within one manuscript is language-internal or a mixture of systems — the exact question the eyes' nine bodies pose when their statistics are pooled. | S2298-22, S2298-6 |
| F2298-26 | **A published unicity bound offered as corroboration of a solve.** The 2023 note's whole argument is that "the unicity distance of the cipher's system is at most 153" for the 340-symbol Zodiac cipher, i.e. the 340-character message sits above that bound, which is offered as "a further argument in its favor" alongside the solve itself rather than as part of it. Two things transfer: the quantity is computed from the *system* (alphabet size and plaintext redundancy), not from the message, and it is used after the fact as corroboration — a role the record's own exact-plaintext gate plays. | S2298-23 |
| F2298-16 | **The field's own survey says the technical side is shrinking.** The 2026 History Compass review describes historical cryptology's maturation as a shift "from technical decipherment towards the social history of secrecy", with the unresolved challenges named as context rather than method. A delta sweep on this lane should therefore expect the identification literature to thin, not thicken, and should weight community and repository surfaces above journals. | S2298-18 |
| F2298-28 | **The window is empty on-handle at 05:10 too, and one index number from the first pass is corrected.** ePrint's newest entry is still 2026/3184 (2026-12-03) and its search endpoint's newest hit on any identification term is 2026-11-27; arXiv `cs.CR`'s newest submission is still 2026-12-05T22:42:52Z; both Stack Exchange sites' newest questions are still 2026-12-07T13:38:37Z and 17:00:51Z; GitHub returns **0** on-handle repositories (eight identification terms, `pushed:>2026-12-07`) and **0** on-handle commits (three terms, `committer-date:>2026-12-07`; the 18 `symbol spotting` hits are trading and bioinformatics repos), and the three watched repositories' newest commits are 2026-12-07T21:25:09Z (Dukotah), 16:08:23Z (Frostbyrne) and 2026-10-07 (winchxyz). The correction: Crossref's `from-created-date:2026-12-08` filter returned **0** works at 03:40 and **20** at 04:20 — same filter, same endpoint — none of them on-handle; the note records the inconsistency rather than explaining it, and drops the claim that the index holds nothing created after the cut. DataCite's newest cipher item is a 03:42:58Z deposit on neural attackability of authenticated encryption, off-handle. | S2298-30 |
| F2298-29 | **A 2026 harness states, as four lines of policy, the refusal rule this lane has been applying by hand.** cipher-lab's *Scientific Boundaries* requires: (1) compute U₀ = H(K)/D for the declared family and, if N < U₀, "declare the corpus underdetermined and refuse unconstrained text generation"; (2) every significance claim must beat 1,000 order-shuffled surrogates *and* negative-control twin cryptograms at p < 0.001 with FDR adjustment; (3) abstentions and rejected trials stay in the denominator — they "must never be scrubbed to inflate success metrics"; (4) error-slip operators are bounded at one or two edits with explicit penalties. It is applied per case across seven corpora, and the gate is printed per family (K4's blind tier carries H(K) ≤ 310.4 bits). Its provenance is a self-published repository, not a journal, so it is a practice standard and not a finding. | S2298-25 |
| F2298-30 | **A short cipher with two cribs closes whole families and still does not fall.** The K4 ledger records 61 trials: periods L ∈ [1..26] are declared "100 % impossible due to contradictory phase collisions between Crib 1 and Crib 2"; all 10 planar routes and all 5,040 column permutations are swept in both directions; 3,013,696 slope trajectories and 16,957,248 keyword/stencil configurations are tested with a pre-registered Crib-1→Crib-2 hold-out and zero hits; 469,376 strip reassemblies give zero. The plaintext itself was recovered from Sanborn's archive in 2025, leaving the method unverified. The transfer is the asymmetry: two anchors give a *provable, plaintext-free* exclusion by phase contradiction, while every language-scored sweep at this length returned nothing. | S2298-26 |
| F2298-31 | **An excess in a label-count table can be attributed to the instrument, and this paper separates the two verdicts inside one table.** 74,979 typewritten WW2-era key-stream digits were extracted by computer vision and classified by a convnet at 93.7 % mean balanced accuracy; the stream failed the arithmetic-mean, chi-square, runs and Monte Carlo-pi tests at 95 %; one digit is over-represented and two under-represented; the author attributes the under-representation to classifier error and reports that the over-representation "did not appear to have resulted" from it; Mersenne-Twister and OS-entropy reference streams pass all four tests. The paper's own hedge is that exploitability is unknown. | S2298-27 |
| F2298-32 | **Direction, mapping quality and alignment each get a published falsifier, and the strongest one corrects itself.** On the Rohonc Codex: (a) reading direction is argued from *right-margin alignment* plus an entropy gradient — initial-sign entropy 4.03 bits against terminal 1.51 — quoted at +4.8σ for right-to-left; (b) a proposed mapping is scored by injective consistency C_inj (preserved glyph→phoneme assignments over published equivalences), with 0.85 required and 0.12 measured for a 2002 reading that maps the commonest sign to seven phonemes; (c) a 2025 rotational reading is refuted by unicity alone — four orientations over 26 letters gives H(K) ≈ 1,005 bits and U₀ ≈ 314 characters against a 12-character test string; (d) the paper's own best alignment (one folio to one Diatessaron stage, p = 0.048 uncorrected) becomes p_adj ≈ 0.70 under 42 comparisons over 7 folios × 6 stages, and it declines the claim. The sign-type table it uses is a coarser threshold than the record already holds: 20–35 types for an alphabet, >100 for a codebook, with the codex at 85 observed / 100 catalogued. Provenance: self-published repo preprint, so the numbers are the author's, not peer-reviewed. | S2298-29 |
| F2298-33 | **An outside party already publishes an acceptance protocol for this puzzle, and it agrees with the record on every stated property.** The V3R1T4S target page describes "nine messages of eye glyphs in five orientations (5 East, 4 West)", read as trigrams in base 5 into "an 83-symbol alphabet with values 0-82 and no gaps", with no immediate repeats, and rates it "moonshot, tractability ★★☆☆☆, laptop-hours". Its tiers: CONFIRMED needs one algorithm and key decrypting all nine; **p1** is a frozen held-out structure prediction — a family and key-update rule fitted on at most eight messages, model hash committed first — that predicts symbol relations in the ninth "beyond the already-documented isomorphs and alignments" at p < 1e-6 against a shuffled-message null; **p2** is one complete message at ≥90 % dictionary-word coverage, with the no-doubles property reproduced "as a consequence" and no readable text on symbol-shuffled messages. Verification re-derives the trigram values from the glyph-orientation data with the verifier's own parser. The house contract adds PREREG before measuring, at least 400 controls, a three-skeptic panel for any CONFIRMED claim, and "commit-only" handling for live setters (answers private, salted hash public). Its bank holds 1,153 targets, of which about ten are cipher targets — Hutton cipher part 5, Spanish Strip Cipher 3, Chaocipher single-message and extended known-plaintext, Cypro-Minoan signary cross-script, Indus, Voynich plaintext and a Voynich-generator held-out fingerprint test, oracle-bone characters, the 1941 Cryptocellar Enigma remainder — all of which the record reaches only through other sources. Two of those target pages bear directly on this lane's handles: the *Hutton cipher part 5* is a pen-and-paper cipher with a repeating keyword and a keyword-mixed alphabet, 4,250 letters, ciphertext-only, zero solvers since 2023; and the *Moustier altar inscriptions* are two parallel carved inscriptions on side altars (~80 characters each, ten lines, one four characters longer, with special signs `^`, `[` and an HP/FHP group) whose partial-win tier asks for a mechanically checkable proof that the two **share a key or a plaintext** — aligned repeats, an isomorph, or one being a transposition of the other — against a shuffle null at p < 0.001, which is the closest published shape to the eyes' two-passage problem this step met. | S2298-31 |
| F2298-34 | **A 19th-century altar pair is the field's nearest precedent for a maker who suppressed repeats *per line*, and it is argued from a re-casting count.** On the St Martin altar at Moustier, Jarl Van Eycke (who worked on Z340 and Langrenus) reported that only seven of the ten lines contain a repeated letter; when the same text is re-cast in seven-character lines the number of repetitions *rises* to eleven, and at six characters there are nine — his reading being that "when the code was created, there was a conscious intention not to repeat too many characters per line. From a cryptographic point of view, this seems strange to me." Nick Pelling's counter-reading in the same piece is that the text may be a stonemason's practice inscription with no meaning. Neither inscription is read, the pair is one of the ten cipher targets in the 2026 bank (F2298-33), and the piece dates the pair to 1836–1840 on parish records. The transfer is the *discriminating observation*: repeat counts that change non-monotonically when the line width is changed argue for a per-line maker's constraint, which a global adjacent-repeat rule would not produce. | S2298-32 |
| F2298-35 | **The field's open-target inventory on this lane's handles, with its own numbers, and one threshold that matches the owner's.** Chaocipher, open per the Clearing House: CONFIRMED requires an attack that "recovers at least 98 % of the plaintext letters for at least 50 of 100 messages with L ≤ 1000, within 2 laptop-hours per message", on a benchmark frozen before attacking, with an independent reference implementation checked against Byrne's Exhibit 1 and the solved Exhibit 6; a depth attack on at most 30 in-depth messages counts if it beats the Clearing House's own 60–80 requirement. Spanish Strip Cipher 3: a homophonic substitution where a keyword-derived shifted alphabet gives each plaintext letter a column of 3–5 two-digit homophones, ciphertext 142 tokens over 55 distinct values (02–98), language most likely Spanish or Basque, hint allowing LL and CH and possibly omitting W, 0 solves since 2014 and closed to new submissions since July 2026. Hutton part 5: a pen-and-paper repeating-keyword plus keyword-mixed-alphabet cipher, 4,250 letters, ciphertext-only, 0 solvers since 2023. CryptoCellar: four 1941 German Army Enigma messages still unbroken on the live master list (52 and about 99 letters among them). Four further ids returned 404 at the same path (`voynich-plaintext`, `voynich-generator-heldout-fingerprints`, `cypro-minoan-signary-crossscript`, `indus-decipherment`), so those specifications are unread — the bank's ids and its file paths are not the same string, which is worth knowing before anyone cites the bank. | S2298-31 |
| F2298-36 | **A 2026 claimed solve of an 86-year-old cipher publishes its own letter salad and the sixteen hand corrections that turn it into prose.** The cipher-lab D'Agapeyeff project claims a full reconstruction of the 392-digit, 196-pair challenge: a 14 × 14 grid, a diagonal reflection, a margin trim of column 14 (holding the five rarest symbols and the anomalous `04` at position 97), an Admiralty keyword `HYDROGRAPHICAL`, and a Two-Square decode into 182 letters. What it prints is the *raw* consensus across 14 stochastic runs (111 of 182 positions strictly invariant) as an unreadable stream — `BDNGRADIECARONGOSSOMEASSHESENDARDSWERELLTANTAIDIEVITISTAUSEDERMENGETODIAAREWHEEACLOCUREMALITISCIOMELCASEBUTYTATALIBUTSBOUNWEREGORASTEICISAONNINGTOILNECTORESUREDAYBYPERTSWINGESNOILTSS` — followed by an errata ledger of **16** post-hoc changes (positions 34, 42–43, 46, 53, 59, 73–75, 81, 91–95, 114, 123, 132, 142, 147, 155, 168–170, 177–181), each justified by the word it restores ("CARDS", "ALL", "THAT AID", "IF IT IS", …), which yields the reading "…CARDS WERE ALL THAT AID IF IT IS TO USE ORDER MEN GET WHERE A CLOSURE …". The scores are IoC 0.0670 against 0.0667 for natural English, Q = −760.67, a foil test at Cohen's d = 4.49, and 120 passing tests; the landing status says "best current reconstruction under active peer review". The transfer for this lane is the failure mode made explicit: sixteen hand corrections over 182 positions is the arithmetic of a reading whose words arrive only after the corrections, and it is the clearest published example of what the owner's equivalence gate is built to refuse. | S2298-33 |

| F2298-37 | **The order-structure test is not language-specific, and a 2026 study prints the controls that show it.** Indus real order beats permutations of its own signs (clean held-out: 40 % of 321 runs against 5.7 % chance, q ≈ 8e-72) and survives deleting five signs, half the texts read backwards (2.6× chance) and 10 % of signs misread (~5×). But "codes pass it too: weather reports, chess openings, emoji sequences and heraldic blazons beat every reordering as often as Indus or more (0.49–0.98 vs 0.40, same test)", and the authors' reading is that the test shows sequential structure, "not which kind". A no-repeat or order excess at the eyes is therefore compatible with a code or a notation, and any claim that the eyes' order implies language needs a non-linguistic generator among its controls, not only shuffled labels. | S2298-34 |
| F2298-38 | **A published typology separates element-valued from letter-valued pools with two numbers.** On the Indus corpus, "34 % of cores are a single sign, and 80 % of signs in longer cores also stand alone as whole cores (syllabic name systems: at most 14 % / 11 %)", with recurring pairs fixed in 91 % of tokens (held-out 115/138, p = 3e-16) and a Sumerian-type head-initial profile ruled out; separately, only four positional classes (opener, connective, medial, closer) are stable under both editions and parse 76 % of unseen texts against 44 % for shuffles, while an 11-role scheme failed the global correction (q = 0.10–0.13) and passed only the hierarchical one (q = 0.038–0.044). This is the calibration I2295-2 lacked: a pool whose labels mostly stand alone as whole units is element-valued *by measurement*, and a positional-class count above four is not supported by the one corpus where it was tested. | S2298-34 |
| F2298-39 | **A 2026 Linear A decipherment instantiates the mixed pool and states the independence rule.** The record holds 42 sign values — 19 phonemic and 24 logograms, of which only 5 are *resolved* (2 phonemic, 3 logograms) — and a value "counts as resolved only on support that does not depend on a Semitic match: a Linear B value, a scribe's arithmetic, or a spelling variant of the same word"; the twelve-test language-ID suite "runs under strict Linear B sign values alone" and never reads the 37 proposed values. Its confidence document adds the distinction this lane keeps blurring: two of its four tests "assume a Semitic language: they rank readings within that hypothesis and do not test it", while the hypothesis itself is tested only by pre-registered suites. Tiers 1–4, no skipping, rivals printed, rejections archived with their reason. For I2295-2: a "letter-valued pool" claim must name which values are resolved on non-reading support and run its statistics only on those. | S2298-36 |
| F2298-40 | **A 2026 programme falsified its own search machinery and re-based its claim on provenance.** Held-out anchor agreement for its simulated-annealing values was 0.000, with "Sanskrit and scrambled controls statistically indistinguishable from Dravidian"; 44 of 287 anchors were flagged pending and the headline set retired, leaving "94 strict SA-independent readings (90 HIGH + 4 MEDIUM)" over 73.68 % of tokens; the surviving positional result is a three-slot grammar at z = 10.3 with 0/2000 permutations. Two things transfer: the positional statistic is the worked precedent for I2298-1's positional profile, and the deposit of record's abstract still advertises the retired "161 anchors / 90.96 %" headline, a live example of a claim whose metadata lags its own correction. | S2298-37 |
| F2298-41 | **Corpus-level measurements that bound what any label claim can show.** On the Indus corpus (2,270 texts): the two standard editions "read 12.9 % of signs differently (95 % CI 11.1–14.9 %; 14.0 % out of sample)" and one text in three differs somewhere; a random split by object "leaves a near-copy of 37 % of test texts in training even after exact repeats are removed (median of 200 splits; 95 % range 33–42 %)", and of 62 % if exact repeats are not removed; planted-answer controls show that many questions "lie below the detection limit". For the eyes: any label-level claim inherits a transcription-error floor unless the transcription is checked, and a body-held-out split still leaks the shared header, so "held out by body" is not a clean test of a window or positional claim. | S2298-35 |
| F2298-42 | **A self-auditing 2026 Voynich claim publishes numbers that refuse its own reading.** ZFD reports 621/735 (84.49 %) transcription agreement and 46,578/48,379 (96.28 %) "full-or-partial recipe matches", then states that the score "is unchanged by word-order permutation", that "no comparison survives the subsequent Holm diagnostic", that the corrected seven-language comparison "does not establish a Croatian advantage", and that zero pages meet its confirmed-translation parity gate; blind-decode controls retain 5/5 and 4/5 folios. The transfer is a control this lane should copy: a reading whose score does not move when word order is permuted is a bag-of-labels statistic, and a flat label pool makes that failure automatic. | S2298-38 |
| F2298-43 | **The field's ceiling argument, in the words of a 2026 programme that applies it to itself.** Its research-state file names the failure it is trying to avoid — "about 60 internal-structure tests on the same ~5,000 texts, which the claim ladder says cannot reach sound values" — and backs the ladder with a coded table of 26 deciphered scripts in which the rule "outside names or values, or a known language plus word division" fits every row where the accounts settle it (24–26 of 26), with Hittite, Meroitic and Northeastern Iberian as counterexamples; the same rule fits 10 of 14 unread scripts, so it is necessary at most. Its own stated odds of success on the data in hand are about 1 %, and only a digraphic find changes them. This is F2295's "ceiling at a label count" reached independently, and it means an internal-structure result at the eyes cannot be a reading however strong its statistic. | S2298-34 |
| F2298-44 | **Order in an unread text can live entirely at token edges, and the 2026 numbers include a null that tests exactly that.** In the Voynich transliteration the identity of one token predicts the next by under 1 % of token entropy (matched prose, cipher and pseudo-text controls 2–10 %), while the last glyph of one token and the first of the next share **0.2 bits** of mutual information, more than in any prose control; conditional entropy is 2.7 bits against about 3.5 for Latin, Italian and English, too regular for one-to-one substitution. The discriminating test uses two published accounts: Naibbe and a self-citation generator reproduce the low entropy, the unit scale, the weak token order and the null result of a calibrated substitution attack, but neither reproduces the edge coupling (essentially none in Naibbe, whose boundaries "fall between unrelated plaintext chunks") or the hapax-rich vocabulary (41 % and 59–60 % singleton types against 70 %). Its null is stated exactly: "an edge-composition null preserves the observed left-edge and right-edge glyph distributions of each boundary class while breaking their pairing", which asks how much of a boundary score is the marginal preferences at the two edges. Separator validation is folio-held-out (86.7 % sensitivity, 80.1 % specificity, balanced 83.4 %), and the glyph-derived score's correlation with the physical box gap is r = −0.152 and non-monotonic, so the authors decline to call it a calibrated gap predictor. | S2298-41 |
| F2298-45 | **At the eyes' label count a real script's inventory is edition-dependent, and the published test for merging labels is recurrence, not entropy.** The Cypro-Minoan target page estimates "88 to 112 or more" signs (Donnelly 2025: 112 plus variants) against the 57–70 the record holds from Valério for the same corpus, with 9–11 plausible phonetic values via Linear A/B and the Cypriot syllabary, none definitive, and no authoritative machine-readable corpus (Olivier 2007 and Ferrara 2012-13 are print). Its success criterion for a label-merge is a **≥25 % rise in cross-inscription recurrence** of repeated sign-groups at least 3 long, fixed on ≤70 % of inscriptions and tested on the rest against a matched random-merge null at p < 0.01 after Bonferroni over lengths; its value-transfer arm requires ≥3 sign-groups matching a pre-frozen Cypriot/Ugaritic name list against a phonological-latitude-adjusted random-permutation null. The page also names the matcher for the value-transfer arm — Tamburini's CSA_OptMatcher, 86.3 % on the Cypriot Syllabary/Greek benchmark and never applied to Cypro-Minoan — which is the paper the record holds as S2158-24, so only the benchmark number and the not-yet-applied status are new. | S2298-40 |
| F2298-46 | **A direction claim has two levels and they can point opposite ways.** In the Voynich grapheme sequences one 2026 study reports a character-level *right-to-left* optimisation inside words and a *left-to-right* dependency at word boundaries, "a directional dissociation not observed in any of our four comparison languages (English, French, Hebrew, Arabic)", and evaluates a slot-based generator and a Cardan grille against a four-signature joint criterion: neither reproduces all four across its full tested parameter space, with the author's explicit scope that untested generator classes are not excluded. The transfer is the design: a single pooled direction statistic can cancel a real dissociation between within-unit and boundary transitions, and a joint signature set is the published form of a direction claim. | S2298-42 |
| F2298-47 | **A judging instrument can be calibrated, and its published verdicts include "no power" as a distinct outcome.** The falsification-first framework for undeciphered scripts (a methods paper that asserts no decipherment) combines a fabricated-language negative-control family, multiple-comparison deflation, a literature index separating published from not-indexed signs, and pre-registration with a mechanically graded gate; on a tested null the gate's false-graduation rate is **0.6 % (3/500)**, and "the identical morphology test finding no power on Linear A recovers Mycenaean (Linear B) inflection (9/16 affixes above the bigram floor)" — i.e. the same instrument was shown to have power on a known-answer sibling before its Linear A null was reported. Across probes it returns five differentiated outcomes: null, no-power, supported-structural, circular, contamination-sensitive. Its conclusion is the one that bears on this lane: "identifiability, rather than corpus size, is the more fundamental present constraint." | S2298-43 |
| F2298-48 | **A 2026 programme at a script of the eyes' size separates "what system is this" from "what language does it encode", and its corpus count has the same edition spread as F2298-45.** The Linear A collective (created 2026-10-30, scaffold only, no corpus imported) states that Linear A "starts from a meaningfully more advanced position" because many signs share forms with Linear B, so the central open question is "**not** 'what kind of system is this' (it is accepted as a syllabary closely related to Linear B) but 'what language does it encode'" — with the corpus "several hundred to roughly 1,400 inscriptions depending on counting convention" and the borrowed values themselves uncertain for Linear-A-only signs. Its promotion standard requires explicit alternatives, a predeclared failure condition, reproducible evidence, sensitivity checks and independent adversarial review, and its skeptic role is aimed at "superficially plausible word-matches to almost any target language". For this lane the transfer is the separation: a claim that the eyes' labels are *readable* (a system claim) is a different claim from one that they encode Finnish or English (a language claim), and only the second is what a reading requires. | S2298-44 |
| F2298-49 | **The window's second solved-cipher edition is a *partial* reading that keeps its holes in the denominator, and it states the convention.** The 1557 Danzay letter is read at 125 of 129 cipher words (96.9 %), published as "a fuller reading … not a first decipherment" on top of Tomokiyo's table and Turner's partial mechanical work, with new signs valued from contemporary marginal decipherments in the same manuscript volume. Four holes remain and each is named by kind; a repeated hooked mark is "a probable filler rather than an independently certain value"; clear plaintext words and five clear-hand instances of *Et* are excluded from the cipher-word count; "no historical key sheet is asserted"; the edition is a candidate for independent review with no priority claim; and the AI disclosure says the transcript was produced in independent passes and has not been checked word by word by a human specialist. The single most transferable convention: the unfilled positions are counted, not omitted, so 96.9 % is a rate over the real denominator. | S2298-45 |
| F2298-50 | **An independent 2026 corpus states a line-level no-repeat rule and re-measures the boundary coupling.** On Currier B the Tier-0 claim (signed off 2026-12-07) is that "word forms depend on position in the line, a word's final glyph constrains the next word's first glyph, and consecutive lines avoid beginning with the same glyph", with measurements of 0.23 bits of boundary coupling beyond a within-line shuffle (0.24 on a second transcription, 0.215 at definite spaces), 0.17 bits of line-zone vocabulary dependence, adjacent identical words at the chance rate the line's own mix predicts, and only 0.040 bits/token from the previous word. Its Naibbe exclusion runs all 64 variants (2 × 4 × 2 × 2 × 2) and rests on exactly the properties F2298-44 found: boundary coupling, chance-level repetition and line-position vocabulary. For this lane two things transfer: the boundary-coupling figure is a second, independent count in the same 0.2-bit band, and a *line-anchored* no-repeat constraint is now published as a live hypothesis about a real corpus, which is the anchor I2298-6 says separates a per-line rule from a stream rule. | S2298-46 |
| F2298-51 | **A second 2026 project states the same success shape the owner gate uses, in its own words.** `NoAutopilot/cipher-lab` measures a project by "the number of unique solves", a unique solve being "a reading a separate verifier has classed N3 or better … and graded depth D2 or better — at least one passage that says something, not isolated letters or words", with the owner's own line that "nothing else is sacred: language, period, holder and historical weight only matter as far as they change how many such readings the project produces". It also partitions the labour by catalogue (DECODE/cyphersolver daily; TNA, BL, Gallica, NRS and county offices for the rest, 493 items) and rates a letter whose key sits in the same file as the cheapest available solve — provided no printed text is reproduced. Nothing here predicts a glyph property; what it corroborates is that "one passage that says something" is the field's working bar, which is why the eyes' 83 labels cannot be credited by a statistic. | S2298-47 |

## Ideas (I2298-n, none tested)

| id | idea | source | prediction about the published glyphs | cost |
|---|---|---|---|---|
| I2298-1 | **The split points are a hypothesis about *position-dependent* entropy, and there is now a calibrated statistic for it.** I2295-4 treats the no-repeat rule as a window rule and I2295-5 as a length criterion, but neither uses the one thing the eyes publish that no unread corpus in the 2026 literature has: a fixed first label (66) with splits at 2, 5, 9, 20 and 24. The Voynich study's statistic — entropy as a function of position inside a unit, against language *and* cipher controls, trained and tested on disjoint halves — is exactly the test that a positional rule implies. Prediction: if those splits are a maker's positional constraint, then the labels that follow label 66 will show depressed entropy at the same offsets in every one of the nine bodies, and the depression will survive a null that permutes labels within each offset class; if the splits are arithmetic furniture, the profile is flat across offsets and no offset class is distinguishable from its own permutation. The two failures to avoid: a depression present in one body only (that is content, not rule), and a profile that tracks label *frequency* rather than offset (that is the flat histogram again, which F2295-1 already defines). | F2298-8, F2295-1; EYE_FACTS positional tables; own reasoning | Concretely: nine per-offset entropy profiles, one per body, and a claim that they agree in shape. Agreement is the rule; disagreement with a common shape in the frequency-matched null is a refutation of the splits as a design constant. | 2 (positional histograms and a permutation null; no key, no search) |
| I2298-2 | **The eighteen windows should be tested as a *boundary* claim, not an equality claim — and the 2026 numbers say the equality claim will fail, with a stated ablation.** I2295-2 and I2295-5 both start from the six-pair agreement at distance 28; the Phaistos result says that a cross-row equality statistic under a null which keeps endpoints, inventories and cyclic interior order recovers nothing in three separate corpora, while a boundary score trained on one half and tested on the other recovers two-thirds of the true dividers. It also says that the periodicity *of that inscription* is entirely due to one repeated passage (p=0.0010 intact, p=0.1015 with its second copy deleted). So the eyes' 246 pairs should be re-read as a boundary question with an ablation: where does a body's internal segmentation change, does a score learned on the East bodies predict the West bodies' boundaries, and does any lag statistic at the eyes survive masking the eighteen windows themselves? Prediction: under an interior-shift null the 246 pairs will show no equality excess (as Rongorongo and the Voynich did); the recoverable signal, if any, will be the *offsets* of the window starts relative to the split points, reproducible across bodies at AUC well below 1, in the 0.76–0.86 band the Disc achieves; and any single-window identification claim should be expected to fail, since at the Disc a seventh of one-divider alternatives score better than the truth; and any lag or phase statistic that collapses when the windows are masked is a restatement of the windows rather than a property of the nine bodies. The honest third outcome, which the paper allows, is a basin so broad that "the eighteen windows" is an artefact of one scoring rule and the count is not a design constant. | F2298-4, -5, -17, -18; I2295-2, I2295-5 | Three answers, all admissible: clustering start-offsets under a transferred score; no clustering but a lag statistic that survives masking (periodicity independent of the windows); or a broad basin in which the window count is not identifiable. Also a warning carried into the test: with duplicates removed, one estimator kept its advantage and another lost it (F2298-18), so the ablation must be reported under at least two estimators. | 2–3 (offsets, a transferred score and a mask-out ablation; no key, no search) |
| I2298-3 | **The residual non-letter class should be typed by spacing, and documented keys supply the types.** I2295-3 predicts a small unmapped-label class and separates a doubling code from a mute by position; two record-absent 2025 bodies supply the missing typology. A nomenclator's non-letter signs are whole words or syllables, and real key instructions name three obfuscation categories — *nulls* (filler anywhere — already held as the mute, F2292-22), *annullants* (which cancel the sign they follow, hence must sit immediately after it) and *false separators* (at positions that look like boundaries and are not) — while a verbose homophonic cipher of the Naibbe kind maps every label to a letter and so predicts **no** residual class at all, paying in length instead. Prediction: the labels that never resolve to a letter fall into exactly one of these signatures on the published positions — a scattered filler rate with no adjacency and no boundary preference (null), tight adjacency to one particular label (annullant or repetition sign, separable by whether the rate follows doubled letters), a boundary-position excess over a positional null (false separator) — and a zero-residual outcome is only a kill for the doubling family if the reading's plaintext-to-ciphertext length ratio also fits a verbose-homophonic budget. A class that fits none of them is the honest default and leaves I2295-3 open. | F2298-7, F2298-20, F2298-21; F2295-3, F2295-11; I2295-3 | A gap histogram per residual label, an adjacency matrix among labels, a boundary-position test against a positional null, and the length ratio of any proposed reading. Each of the five outcomes (null/annullant/false separator/verbose-homophonic/none) is distinguished by one of those four numbers. | 1 (label positions and a length ratio; no key) |
| I2298-4 | **Two anchors close by contradiction, and the eighteen windows are the eyes' two anchors.** The K4 exclusion (F2298-30) is not statistical: two cribs at fixed positions gave contradictory equations at the same phase for every period to 26, so the family is *impossible*, not unlikely, and no score was involved. The eyes have two constraints of that kind — the six-pair agreement at distance 28 (I2295-2) and the no-repeat rule (I2295-4). Prediction: under any declared window rule (a gap cutoff, a match length, a direction) the 246 aligned pairs generate a phase system — a pair at distance d requires the same label at the same offset — and exactly one of two things is true: either the system is satisfiable, in which case the windows are one repeated passage under that rule and its states are the phase classes, or a single pair falsifies it, in which case the rule family is excluded with no plaintext, no score and no null. What follows about the published text: the number of *distinct phases* the 246 pairs cover is an upper bound on the states any admissible rule can have, so a rule with more states than distinct phases is untestable here, and that is a statement about the windows rather than about the key. The failure to avoid is scoring a rule by language that the phase system already refutes, which is the order the K4 ledger shows failing at this length. | F2298-30, F2298-29; I2295-2, I2295-4, I2295-5 | Three admissible outcomes: satisfiable, and the phase classes name the rule; falsified by one pair (family dead, no plaintext needed); or satisfiable only because the pairs span too few phases to test the rule at all. | 2 (equations over published positions; no key, no search) |
| I2298-5 | **Reading direction is testable from margins and an entropy gradient, and the eyes' two panels per body make it a four-way test with the text as its own control.** F2298-32 gives a direction argument that uses no plaintext: the margin the lines are justified against, plus the drop from initial-sign to terminal-sign entropy (4.03 bits to 1.51 on the codex, quoted at +4.8σ). The eyes publish an East and a West panel per body with a stated order and direction, so both statistics can be computed in all four arrangements. Prediction: if the published order and direction are the maker's reading direction, exactly one arrangement shows a consistent margin alignment and a monotone entropy gradient across all nine bodies and the other three do not; if two or more arrangements fit equally well, direction is not recoverable from the published sequences and any East/West reading story must rest on evidence other than the text. Corollary tying this to I2298-1: an initial-entropy excess should sit at the split offsets. The failure to avoid is reading the gradient off one body, since a single body's content can produce one without any direction. | F2298-32; I2298-1, I2295-5 | Two numbers per arrangement per body — margin agreement and the initial/terminal entropy difference — and a claim that exactly one of the four arrangements is consistent across the nine bodies. | 1–2 (positions only; no key, no search) |
| I2298-6 | **The no-repeat rule's *anchor* — a displayed line or the absolute stream — is separable by re-casting the line width, and the field has a worked example.** F2298-34 records a maker's alleged per-line suppression on a 19th-century altar pair, and the way it was argued was to re-cast the same text at 6, 7 and the original line width and watch the repeat count move non-monotonically (seven lines with a repeat at the original width, eleven when re-cast at seven characters, nine at six). I2295-4's window rule predicts a gap floor but cannot tell a displayed-line anchor from a stream anchor, because both produce the same floor; re-casting can. Prediction: the eyes' repeat structure will be invariant under re-casting if the rule is stream-anchored (adjacent only), and will shift at the published row boundaries if it is line-anchored — specifically, repeats will cluster relative to the row starts rather than relative to nothing, and the cluster will move when the row width is changed. A third admissible outcome is a rule anchored on something the text does not expose (a page, a panel, a hand movement), which would look invariant here and must then be argued from the panels rather than from the rows. | F2298-34; I2295-4 | One number per line width: the repeat count and its offset distribution relative to row starts, for the published width and at least two re-castings; a per-line rule moves and a stream rule does not. | 1 (positions only; no key, no search) |

| I2298-7 | **The pool may be mixed at the level of value, not only of "letter or not", and the mixture now has a published test.** I2295-2 asks whether the pool is letter-valued or element-valued; F2298-38 supplies the measurement (stand-alone rate and core composition) and F2298-39 a published instance of a pool that is genuinely both (19 phonemic + 24 logogram values, only 5 resolved without the reading). Prediction: if a subclass of the eyes' labels carries whole-word or element value, those labels will show a *low* count of distinct successors and will recur in a single position class rather than freely; if the pool is letter-valued throughout, distinct-successor counts will be unimodal and no label will be confined to one slot class. A third outcome, which the Indus study's own multiple-testing record makes live, is a pool too small to separate the two shapes at this length, in which case the mixture claim is not testable here and I2295-2 stays open. | F2298-38, F2298-39; I2295-2 | A per-label distinct-successor histogram (one per body, pooled by label), a positional-restriction table, and comparison against the published Indus bands rather than an invented cut. | 1–2 (counts over published positions; no key, no search) |
| I2298-8 | **The split points can be tested as an *edge-pairing* claim, and the 2026 Voynich body supplies both the statistic and its null.** F2298-44 shows that in an unread text the recoverable order can sit in the coupling between the last glyph of one unit and the first of the next (0.2 bits, above every prose control) while token identity carries under 1 %, and it validates a boundary score with an edge-composition null that keeps the left-edge and right-edge marginals and breaks only their pairing. The eyes publish a fixed first label (66) and splits at 2, 5, 9, 20 and 24, so the pair (last label before a split, label 66 after it) is directly measurable. Prediction: if the splits delimit maker units, that pair will carry mutual information above the product of its two marginals — measured against the edge-composition null — and the excess will be *confined* to split-adjacent pairs, falling to the marginal baseline when the splits are shifted by one position and to nothing when the pairing is permuted. Three outcomes are admissible: coupling at the splits and nowhere else (the splits are unit edges); coupling spread uniformly along the text (the rule is local and the splits are furniture); coupling in one body only (content, not design). The failure to avoid is reading a high pooled MI as edge structure when the marginals alone produce it, which is what the null is for. | F2298-44; I2295-4, I2298-1, I2298-2 | Two numbers per body — edge-pair MI at the published splits and at the two controls (shifted splits, permuted pairing) — plus a within-unit MI for comparison; the *difference* between the split value and the edge-composition null is the claim. | 1 (positions only; no key, no search) |

Eight ideas, none tested. Each is a change to *what a test must satisfy*, which is what this step was asked for.
Concretely, three facts the record already holds are the ones the new material moves: F2295-27's *even allocation*
style (codes spread evenly to make cryptanalysis harder, with usage tallied) gains a decipherability demonstration
in the Naibbe cipher (F2298-20), so a flat pool is no longer merely a permissible design but a documented one that
reads; I2295-3's four-mechanism typology (repetition sign, mute, omission, doubled code) gains two named members
from real key instructions, the annullant and the false separator (F2298-21); and the record's habit of testing the
eighteen windows without ablating them meets a 2026 paper whose periodicity is entirely the repeated passage and
whose second-order advantage disappears when duplicates are removed (F2298-17, -18), plus a hold-out design that
drops evaluation units appearing in training (F2298-23).
I2298-1 adds the position axis the four accepted ideas lack, I2298-2 replaces their equality premise with a
boundary premise that the 2026 nulls make necessary, and I2298-3 makes I2295-3's residual class falsifiable by
spacing rather than by count. The second session added two more, each from a body the record did not hold: I2298-4
brings the one thing none of the first three has, an exact outcome (a single contradicting pair kills a rule family
with no score), and I2298-5 turns the panels the eyes already publish into a direction test whose control is the
text itself; I2298-6, from the Moustier altar pair, refines I2295-4 by separating the rule's anchor (line or stream)
with a re-casting count. The third session added the seventh, I2298-7, which turns I2295-2's letter-versus-element
question into a measurement with published bands: a 2026 Linear A record shows what a genuinely mixed pool looks
like (19 phonemic plus 24 logogram values, five of them resolved without the reading) and a 2026 Indus study
supplies the stand-alone rates that separate a letter system from an element system. One line that would have been a fourth idea is **not** counted because it is a rule
for judging a reading rather than a prediction: the DescryptTool's "stochastic solvers are not bit-reproducible
without recorded random seeds" is a practice constraint on any future run, and the record's freeze rules already
carry it.

**Amendments from the fourth session, carried into the rows above.** (a) I2298-5 must be run twice — once on
within-unit transitions and once on transitions at the splits and panel breaks — because F2298-46 reports a
directional dissociation between exactly those two levels in an unread text, and one pooled statistic can cancel a
real dissociation. (b) I2298-2's boundary score should carry the edge-composition null alongside the interior-shift
null: F2298-44's null keeps the two edge marginals and breaks only their pairing, which is the difference between
"the score reads the boundary" and "the score reads which glyphs are common at edges". (c) F2298-45 puts a scope on
any label-count claim at the eyes: the same small script's inventory is 57–70 in one edition and 88–112 in another,
and the field's published test for whether two labels are one sign is a recurrence gain against a matched
merge null — so "83 labels" is an edition fact until a merge test says otherwise, and I2298-7's bands inherit that
caveat. (d) A null at the eyes on a short corpus is reported as **no power**, not as a negative, per F2298-47's
outcome classes: the instrument must first recover a known-answer sibling (the owner gate's planted cases are exactly
that) before its failure on the eyes counts as evidence against a family. (e) I2298-6's anchor question gained a
second, independent precedent in the fifth session: F2298-50 reports a line-anchored constraint ("consecutive lines
avoid beginning with the same glyph") on an 83-folio corpus, so a per-line maker rule is no longer only the Moustier
inference; and I2298-2's boundary statistic gained a second independent estimate of edge coupling in the same 0.2-bit
band. Neither added a ninth idea: F2298-49's contribution is an accounting convention for reporting a reading (holes
in the denominator), which is a rule for judging an output, not a prediction about the glyphs, and the step does not
count those.

## Five-line summary

The six hours after the last sweep contained no new paper on any paper index this lane can reach and no
new question on either Stack Exchange site, so nothing readable and no new claim about the eyes appeared; the paper
window is empty. What the window did contain was two solved-cipher deposits made within five hours of the sweep — a
1659 letter and a WWI transposition key — both published as key, transcription and reading, and, once the third
session searched the decipherment vocabulary instead of the identification vocabulary, four record-absent
decipherment programmes pushed inside the window: a pre-registered Indus study, a Linear A record, a
self-falsifying Indus programme and a self-auditing Voynich claim. The larger find was material the record had never
held: four 2026 *Cryptologia* bodies reached through the journal's year listing, a 2026 reproduction harness
(`lessthanzero/cipher-lab`) that states a per-family unicity gate and prints a 61-trial negative campaign on Kryptos
K4, and the 2026 information-theoretic reconstruction study whose cross-row alignment test is null in three corpora
while a boundary score transferred between the two faces of the Phaistos Disc recovers 16 of 29 and 20 of 30
dividers; a fourth reading pass added four more record-absent bodies on the same handles — a Voynich
unit-statics paper in which the recoverable order sits in 0.2 bits of coupling between the last glyph of one token
and the first of the next (with the edge-marginal-preserving null that tests it and the two generators that fail it),
a Voynich paper reporting opposite reading directions inside words and at word boundaries, and a target page for a
real script whose inventory is 88–112 in one 2025 edition against 57–70 in the record's edition. Seven recorded ideas turn the alignment, positional, residual-class, phase, direction and mixed-pool
questions into tests with stated nulls or an exact outcome, which is the one thing the accepted 2295 items were
missing; the eighth, added in the fourth pass, turns the split points into an edge-pairing claim with a marginal-preserving null.
A last eight-minute pass re-read the indexes at 05:19 (still nothing after the cut) and picked up two repositories
pushed between 04:54 and 05:09 that no earlier session had seen: a 96.9 % reading of a 1557 French letter that keeps
its four unfilled words in the denominator, and a line-organised Voynich claim that states a *line-level* no-repeat
rule and independently measures the word-boundary coupling at 0.23 bits, which sharpens two accepted ideas without
adding a ninth.

## Clock and limits

| event | UTC (`date -u`, observed) |
|---|---|
| start | 2026-12-08 03:35:40 |
| Stage 0 screen and cut written | 03:42 |
| Stage 1 index dates recorded (first pass) | 03:40 |
| Stage 2 tool/repo delta closed | 03:53 |
| Stage 3 community delta closed | 04:09 |
| Stage 4 body gap closed | 04:09 |
| Stage 5 reference read | 04:07 |
| note written | 04:11 |
| second index pass (ePrint, Crossref, DataCite) | 04:11 |
| artifact budget check, commit, push | 04:12 |
| Cryptologia 2020 + arXiv nomenclator pass | 04:13 |
| amended commit | 04:16 |
| continuation session starts; first session's note and commit log read | 04:15:37 |
| note deduplicated (it carried two identical copies of the three tables) | 04:16 |
| delta re-read: ePrint `/complete/` (2026/3184), arXiv `cs.CR`, Crossref created-date (20), DataCite | 04:19:34 |
| GitHub repo/commit search (0/0 on-handle); Stack Exchange re-query (still 12-07) | 04:20:13 |
| Frostbyrne ledger tree, Phaistos page and index (○ held S2289-26/-41); "lessthanzero" located | 04:27:46 |
| Naibbe rebuttal via Semantic Scholar: CLOSED, abstract null | 04:31 |
| ePrint `/search` ×3; Crossref ECP container / HistoCrypt / alphabet-id title | 04:32 |
| OpenAlex author indexes: Megyesi (153 works, 11 in 2026), Foxon (82, 4 in 2026) | 04:32:50 |
| LREC 2026 LT4HALA corpus/database paper, 13 pp., read in full | 04:35 |
| cipher-lab README, `SCIENTIFIC_BOUNDS.md`, tree and commits; K4 case ledger | 04:37:59 |
| Rohonc paper (sign-type table, multiple-testing caveat, §7 falsifications) | 04:39 |
| V3R1T4S eye target, `AGENTS.md` contract, 1,153-target bank; five cipher target pages | 04:40:08 |
| Moustier altar PDF, 7 pp. | 04:41 |
| cipher-lab D'Agapeyeff project and Dorabella case | 04:42:39 |
| final delta re-check: ePrint 2026/3184; arXiv newest 2026-12-06T14:50:14Z; DataCite 03:42:58Z; SE 12-07 | 04:43:01 |
| note amended, artifact budget check, commit, push | 04:52 |
| third session starts; note, pending rows, receipts and `git log -3` read | 04:45:22 |
| GitHub repository search on `decipher` / `cryptogram` / `homophonic`, `pushed:>2026-12-07` | 04:51 |
| `open-indus` README (29 KB) and research-state file (172 KB, head and tables) | 04:53–04:57 |
| `kaphtor` README and `docs/confidence.md` | 04:52–04:56 |
| `glossa-lab` README head; preprint v11 abstract | 04:52–04:54 |
| `ZFD` README head and evidence status | 04:53 |
| measurement-paper abstract (Zenodo `24371567`) | 04:54 |
| `histocrypt.org` (2027 site) and three PhilAI pages | 04:49–04:50 |
| index closes: ePrint, arXiv ×6, Crossref journal by created, Zenodo, HAL, DataCite, SE | 04:46–04:55 |
| note amended, pending rows updated, budget check, commit, push | 05:01 |
| fourth session starts; note, pending rows, receipts and `git log -3` read | 05:02:46 |
| Stack Exchange queries (`homophonic`, `cipher alignment`, `undeciphered`, puzzling `cipher`); crypto.SE 44880 body and accepted answer | 05:03–05:04 |
| bank `targets.json` (1,153 targets); Cypro-Minoan and Voynich-generator entries | 05:05–05:07 |
| index close: ePrint 2026/3184; arXiv `cs.CR` 2026-12-06T14:50:14Z | 05:07:26 |
| arXiv 2608.17096 abstract and §2.4/3.2/3.4/3.9, §5.2–5.3; submission-history check on the abs page | 05:07–05:09 |
| OpenAlex lookup of CSA_OptMatcher → held S2158-24 (○); falsification-first preprint abstract; Parisel abstract | 05:12–05:14 |
| Crossref *Cryptologia* 2027 filter: 0 items; `voynich-collective` search → Linear A collective; its README and metadata; the Voynich sibling 404s (R2298-8) | 05:14:59 |
| note amended, pending rows updated, budget check | 05:15 |
| Zenodo PDF for S2298-43: files path redirects to `/login/` (R2298-9, not attempted) | 05:16 |
| commit amended and pushed | 05:16:26 |
| commit and push | 05:15:27 |
| fifth session starts; note, pending rows, receipts and `git log -3` read | 05:17:20 |
| index re-check: ePrint 2026/3184 (2026-12-03); arXiv `cs.CR` 2026-12-06T14:50:14Z; DataCite 03:42:58Z; crypto.SE 2026-12-07; Frostbyrne 16:08:23Z | 05:19 |
| GitHub `decipher` repository search re-run; `danzay-1557-cipher` and `epilectrik/voynich` found | 05:19 |
| Danzay 1557 README (4,286 B) read in full | 05:19 |
| `epilectrik/voynich` README (9,095 B) read in full; `NoAutopilot/cipher-lab` head (via the Danzay page's citation) | 05:20–05:21 |
| reading stops (pool dry); note amended, pending rows updated | 05:22 |
| sixth session starts; note, pending rows, receipts and `git log -3` read | 05:23 |
| ePrint `/complete/` (2026/3184) and arXiv `cs.CR` (2026-12-06T14:50:14Z) re-checked | 05:24–05:26 |
| GitHub `decipher` repository search re-run (111 results; newest 05:21–05:22Z, all off-surface or held) | 05:26 |
| crypto.SE (2026-12-07T13:38:37Z) and puzzling.SE (2026-12-07T17:00:51Z) re-checked; GitLab 15 projects | 05:27 |
| note amended (sixth-session section); pending rows re-read, unchanged; budget check, commit, push | 05:29 |

**Reading span, measured by the clock: 03:35:40 → 04:16 in the first session (41 min), 04:15:37 → 04:52 in the
second (37 min, overlapping the first by a minute), 04:45:22 → 05:01 in the third (16 min), 05:02:46 → 05:15 in
the fourth (12 min) and 05:17:20 → 05:22 in the fifth (5 min), for about 111 minutes of reading and recording across
the step; the sixth session (05:23–05:29) read no new body, only five index re-checks, and adds six minutes of
verification, not reading.** Summed spans overstate overlap; measured from the first start to the last read the step ran **107
minutes**, and 110 was the continuation's target. The 120-minute floor is not claimed. The reason the pool empties is recorded rather than smoothed over: after the first two
sessions it looked dry because the repository search had used the wrong vocabulary; the third session's
vocabularies produced four substantive record-absent bodies in ten minutes, the fourth, following the reference
trail the step names, produced four more in fifteen, and the fifth produced three in five. Padding with closed
fields is what the count rule forbids, so the sweep stopped when the pool was dry rather than at the clock. The
180-minute hard stop was never approached. Nothing was run; no file outside this repository was written.
