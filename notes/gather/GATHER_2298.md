# Gather 2298 — Cipher identification and solved puzzles: the 8 December delta

Lane 2, step 2298, **gathering only**. Nothing was run: no test, count, formula, fit, score, statistic,
simulation, search or measurement at any eye parameter (83, 1,027, a window length, a panel count); no Eye input
file was opened, hashed or searched; no image was read; no repository or tool code was executed. Every number
below is a number a source prints, a date, or a count of what I read.

Clock (`date -u`): start **2026-12-08 03:35:40 UTC**. Floor 120 minutes of reading, hard stop at 180. The
measured span is in [§Clock](#clock-and-limits). Delta window fixed at **after 2026-12-07 23:10 UTC** — the
close of [GATHER_2289](GATHER_2289.md). The window is therefore only 4 h 25 min wide at start.

**Counts: 24 sources / 27 information items / 3 ideas (none tested).**

## Answer in short (five lines)

1. **The dated window is empty on the paper side and nearly empty on every other.** On 2026-12-08 at 03:37–03:50
   UTC the newest IACR ePrint entry is 2026/3184, last updated **2026-12-03**; the newest arXiv `cs.CR`
   submission is **2026-12-05 22:42 UTC**; a Crossref query for works *created* on or after 2026-12-08 returns
   **zero**; and the newest question on either Stack Exchange site predates the cut (F2298-1, -2). Nothing
   readable appeared; there is no solve, no retraction and no new claim about the eyes.
2. **What the window does contain is two solved-cipher deposits made within five hours of this sweep** — a
   partial decipherment of a 1659 Rákóczi letter (01:58 UTC) and a 22-column WWI transposition key with its
   transmitted digits and numerical replay (03:14 UTC) — and both publish in the same shape: reconstructed key,
   transcription, reading (F2298-3, S2298-1, -2).
3. **The real finding is record-absent, not window-dated: four 2026 *Cryptologia* bodies on this lane's handles
   that the record has never held**, reached through the journal's year listing rather than through any date
   filter the earlier sweeps used (S2298-5, F2298-8, -9, -10, -14). One is a *calibrated positional* statistic for
   an unread manuscript; another argues that a corpus whose statistics drift from start to end defeats every
   static-cipher assumption — which is the eyes' situation if the nine bodies are one system.
4. **The strongest single body is a 2026 information-theoretic reconstruction study** (arXiv 2610.08861, 5 Oct
   2026) that measures exactly the eyes' alignment handle: cross-row alignment under a null that keeps endpoints,
   inventories and cyclic interior order gives **nothing** in Rongorongo (213 pairs), Indus and Voynich (3,592
   pairs), while a *boundary* score trained on one face of the Phaistos Disc and tested on the other recovers
   **16 of 29** dividers at AUC 0.763 and, reversed, **20 of 30** at AUC 0.864; the same paper's periodicity at
   lag 25 is **entirely due to one repeated passage**, falling from p=0.0010 to p=0.1015 when its second copy is
   deleted (F2298-4, -5, -17, -18).
5. **Three ideas are recorded unrun.** They change I2295-2/-3/-4/-5 from "which test" to "which null": a
   positional-entropy profile against the split points (I2298-1), a cross-face boundary statistic instead of a
   cross-row equality count (I2298-2), and a spacing test that types the residual non-letter class rather than
   counting it (I2298-3).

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
satisfy, and that is carried in the Ideas table. Own ignored scratch: `generated/gather_2298/` holds 77 files totalling
5.1 MB (HTML, XML and JSON fetches plus the derived tables), kept because every quotation in the Sources table
re-derives from them; the largest single file is a 1.0 MB OpenAlex page from the volume-enumeration attempt, and
the arXiv HTML of 2610.08861 is 796 KB. Nothing above 1 GiB existed; nothing was deleted.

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
| R2298-1 | `dblp.org/search/publ/api` | — | 2026-12-08 03:44 | Anubis challenge; not bypassed |
| R2298-2 | `dspace.ut.ee:443` (two bitstream paths, one landing handle) | — | 03:45 and 04:16 | TCP connect fails after 75 s |
| R2298-3 | `core.ac.uk/download/745819416.pdf` | — | 04:16 | 403, Cloudflare |
| R2298-4 | `doi.org/10.58079/15bld` → `calenda.org/1334309` | — | 04:19 | Anubis; not bypassed |
| R2298-5 | `ieeexplore.ieee.org/document/11352721/` (the HHCS DOI's landing page) | — | 04:20 | HTTP 202, empty body |
| R2298-6 | `www.descrypt.eu` | — | 04:08 | NXDOMAIN |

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

## Ideas (I2298-n, none tested)

| id | idea | source | prediction about the published glyphs | cost |
|---|---|---|---|---|
| I2298-1 | **The split points are a hypothesis about *position-dependent* entropy, and there is now a calibrated statistic for it.** I2295-4 treats the no-repeat rule as a window rule and I2295-5 as a length criterion, but neither uses the one thing the eyes publish that no unread corpus in the 2026 literature has: a fixed first label (66) with splits at 2, 5, 9, 20 and 24. The Voynich study's statistic — entropy as a function of position inside a unit, against language *and* cipher controls, trained and tested on disjoint halves — is exactly the test that a positional rule implies. Prediction: if those splits are a maker's positional constraint, then the labels that follow label 66 will show depressed entropy at the same offsets in every one of the nine bodies, and the depression will survive a null that permutes labels within each offset class; if the splits are arithmetic furniture, the profile is flat across offsets and no offset class is distinguishable from its own permutation. The two failures to avoid: a depression present in one body only (that is content, not rule), and a profile that tracks label *frequency* rather than offset (that is the flat histogram again, which F2295-1 already defines). | F2298-8, F2295-1; EYE_FACTS positional tables; own reasoning | Concretely: nine per-offset entropy profiles, one per body, and a claim that they agree in shape. Agreement is the rule; disagreement with a common shape in the frequency-matched null is a refutation of the splits as a design constant. | 2 (positional histograms and a permutation null; no key, no search) |
| I2298-2 | **The eighteen windows should be tested as a *boundary* claim, not an equality claim — and the 2026 numbers say the equality claim will fail, with a stated ablation.** I2295-2 and I2295-5 both start from the six-pair agreement at distance 28; the Phaistos result says that a cross-row equality statistic under a null which keeps endpoints, inventories and cyclic interior order recovers nothing in three separate corpora, while a boundary score trained on one half and tested on the other recovers two-thirds of the true dividers. It also says that the periodicity *of that inscription* is entirely due to one repeated passage (p=0.0010 intact, p=0.1015 with its second copy deleted). So the eyes' 246 pairs should be re-read as a boundary question with an ablation: where does a body's internal segmentation change, does a score learned on the East bodies predict the West bodies' boundaries, and does any lag statistic at the eyes survive masking the eighteen windows themselves? Prediction: under an interior-shift null the 246 pairs will show no equality excess (as Rongorongo and the Voynich did); the recoverable signal, if any, will be the *offsets* of the window starts relative to the split points, reproducible across bodies at AUC well below 1, in the 0.76–0.86 band the Disc achieves; and any single-window identification claim should be expected to fail, since at the Disc a seventh of one-divider alternatives score better than the truth; and any lag or phase statistic that collapses when the windows are masked is a restatement of the windows rather than a property of the nine bodies. The honest third outcome, which the paper allows, is a basin so broad that "the eighteen windows" is an artefact of one scoring rule and the count is not a design constant. | F2298-4, -5, -17, -18; I2295-2, I2295-5 | Three answers, all admissible: clustering start-offsets under a transferred score; no clustering but a lag statistic that survives masking (periodicity independent of the windows); or a broad basin in which the window count is not identifiable. Also a warning carried into the test: with duplicates removed, one estimator kept its advantage and another lost it (F2298-18), so the ablation must be reported under at least two estimators. | 2–3 (offsets, a transferred score and a mask-out ablation; no key, no search) |
| I2298-3 | **The residual non-letter class should be typed by spacing, and documented keys supply the types.** I2295-3 predicts a small unmapped-label class and separates a doubling code from a mute by position; two record-absent 2025 bodies supply the missing typology. A nomenclator's non-letter signs are whole words or syllables, and real key instructions name three obfuscation categories — *nulls* (filler anywhere — already held as the mute, F2292-22), *annullants* (which cancel the sign they follow, hence must sit immediately after it) and *false separators* (at positions that look like boundaries and are not) — while a verbose homophonic cipher of the Naibbe kind maps every label to a letter and so predicts **no** residual class at all, paying in length instead. Prediction: the labels that never resolve to a letter fall into exactly one of these signatures on the published positions — a scattered filler rate with no adjacency and no boundary preference (null), tight adjacency to one particular label (annullant or repetition sign, separable by whether the rate follows doubled letters), a boundary-position excess over a positional null (false separator) — and a zero-residual outcome is only a kill for the doubling family if the reading's plaintext-to-ciphertext length ratio also fits a verbose-homophonic budget. A class that fits none of them is the honest default and leaves I2295-3 open. | F2298-7, F2298-20, F2298-21; F2295-3, F2295-11; I2295-3 | A gap histogram per residual label, an adjacency matrix among labels, a boundary-position test against a positional null, and the length ratio of any proposed reading. Each of the five outcomes (null/annullant/false separator/verbose-homophonic/none) is distinguished by one of those four numbers. | 1 (label positions and a length ratio; no key) |

Three ideas, none tested. Each is a change to *what a test must satisfy*, which is what this step was asked for.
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
spacing rather than by count. One line that would have been a fourth idea is **not** counted because it is a rule
for judging a reading rather than a prediction: the DescryptTool's "stochastic solvers are not bit-reproducible
without recorded random seeds" is a practice constraint on any future run, and the record's freeze rules already
carry it.

## Five-line summary

The four hours after the last sweep contained no new paper on any index I could reach, no new question on either
Stack Exchange site and no substantive commit on any repository this lane watches, so nothing readable and no new
claim about the eyes appeared. What the window did contain was two solved-cipher deposits made within five hours
of the sweep — a 1659 letter and a WWI transposition key — both published as key, transcription and reading.
More important, pulling the 2026 *Cryptologia* year instead of a date filter turned up four bodies the record has
never held, including a calibrated positional-entropy statistic for the Voynich and an argument that a text whose
statistics drift from start to end defeats static-cipher assumptions. The single strongest body is a 2026
information-theoretic reconstruction study whose cross-row alignment test is null in three corpora while a
boundary score transferred between the two faces of the Phaistos Disc recovers 16 of 29 and 20 of 30 dividers.
Next, the three recorded ideas convert the alignment, positional and residual-class questions into tests with
stated nulls, which is the one thing the accepted 2295 items were missing.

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
| R2298-1 | `dblp.org/search/publ/api` | — | 2026-12-08 03:44 | Anubis challenge; not bypassed |
| R2298-2 | `dspace.ut.ee:443` (two bitstream paths, one landing handle) | — | 03:45 and 04:16 | TCP connect fails after 75 s |
| R2298-3 | `core.ac.uk/download/745819416.pdf` | — | 04:16 | 403, Cloudflare |
| R2298-4 | `doi.org/10.58079/15bld` → `calenda.org/1334309` | — | 04:19 | Anubis; not bypassed |
| R2298-5 | `ieeexplore.ieee.org/document/11352721/` (the HHCS DOI's landing page) | — | 04:20 | HTTP 202, empty body |
| R2298-6 | `www.descrypt.eu` | — | 04:08 | NXDOMAIN |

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

## Ideas (I2298-n, none tested)

| id | idea | source | prediction about the published glyphs | cost |
|---|---|---|---|---|
| I2298-1 | **The split points are a hypothesis about *position-dependent* entropy, and there is now a calibrated statistic for it.** I2295-4 treats the no-repeat rule as a window rule and I2295-5 as a length criterion, but neither uses the one thing the eyes publish that no unread corpus in the 2026 literature has: a fixed first label (66) with splits at 2, 5, 9, 20 and 24. The Voynich study's statistic — entropy as a function of position inside a unit, against language *and* cipher controls, trained and tested on disjoint halves — is exactly the test that a positional rule implies. Prediction: if those splits are a maker's positional constraint, then the labels that follow label 66 will show depressed entropy at the same offsets in every one of the nine bodies, and the depression will survive a null that permutes labels within each offset class; if the splits are arithmetic furniture, the profile is flat across offsets and no offset class is distinguishable from its own permutation. The two failures to avoid: a depression present in one body only (that is content, not rule), and a profile that tracks label *frequency* rather than offset (that is the flat histogram again, which F2295-1 already defines). | F2298-8, F2295-1; EYE_FACTS positional tables; own reasoning | Concretely: nine per-offset entropy profiles, one per body, and a claim that they agree in shape. Agreement is the rule; disagreement with a common shape in the frequency-matched null is a refutation of the splits as a design constant. | 2 (positional histograms and a permutation null; no key, no search) |
| I2298-2 | **The eighteen windows should be tested as a *boundary* claim, not an equality claim — and the 2026 numbers say the equality claim will fail, with a stated ablation.** I2295-2 and I2295-5 both start from the six-pair agreement at distance 28; the Phaistos result says that a cross-row equality statistic under a null which keeps endpoints, inventories and cyclic interior order recovers nothing in three separate corpora, while a boundary score trained on one half and tested on the other recovers two-thirds of the true dividers. It also says that the periodicity *of that inscription* is entirely due to one repeated passage (p=0.0010 intact, p=0.1015 with its second copy deleted). So the eyes' 246 pairs should be re-read as a boundary question with an ablation: where does a body's internal segmentation change, does a score learned on the East bodies predict the West bodies' boundaries, and does any lag statistic at the eyes survive masking the eighteen windows themselves? Prediction: under an interior-shift null the 246 pairs will show no equality excess (as Rongorongo and the Voynich did); the recoverable signal, if any, will be the *offsets* of the window starts relative to the split points, reproducible across bodies at AUC well below 1, in the 0.76–0.86 band the Disc achieves; and any single-window identification claim should be expected to fail, since at the Disc a seventh of one-divider alternatives score better than the truth; and any lag or phase statistic that collapses when the windows are masked is a restatement of the windows rather than a property of the nine bodies. The honest third outcome, which the paper allows, is a basin so broad that "the eighteen windows" is an artefact of one scoring rule and the count is not a design constant. | F2298-4, -5, -17, -18; I2295-2, I2295-5 | Three answers, all admissible: clustering start-offsets under a transferred score; no clustering but a lag statistic that survives masking (periodicity independent of the windows); or a broad basin in which the window count is not identifiable. Also a warning carried into the test: with duplicates removed, one estimator kept its advantage and another lost it (F2298-18), so the ablation must be reported under at least two estimators. | 2–3 (offsets, a transferred score and a mask-out ablation; no key, no search) |
| I2298-3 | **The residual non-letter class should be typed by spacing, and documented keys supply the types.** I2295-3 predicts a small unmapped-label class and separates a doubling code from a mute by position; two record-absent 2025 bodies supply the missing typology. A nomenclator's non-letter signs are whole words or syllables, and real key instructions name three obfuscation categories — *nulls* (filler anywhere — already held as the mute, F2292-22), *annullants* (which cancel the sign they follow, hence must sit immediately after it) and *false separators* (at positions that look like boundaries and are not) — while a verbose homophonic cipher of the Naibbe kind maps every label to a letter and so predicts **no** residual class at all, paying in length instead. Prediction: the labels that never resolve to a letter fall into exactly one of these signatures on the published positions — a scattered filler rate with no adjacency and no boundary preference (null), tight adjacency to one particular label (annullant or repetition sign, separable by whether the rate follows doubled letters), a boundary-position excess over a positional null (false separator) — and a zero-residual outcome is only a kill for the doubling family if the reading's plaintext-to-ciphertext length ratio also fits a verbose-homophonic budget. A class that fits none of them is the honest default and leaves I2295-3 open. | F2298-7, F2298-20, F2298-21; F2295-3, F2295-11; I2295-3 | A gap histogram per residual label, an adjacency matrix among labels, a boundary-position test against a positional null, and the length ratio of any proposed reading. Each of the five outcomes (null/annullant/false separator/verbose-homophonic/none) is distinguished by one of those four numbers. | 1 (label positions and a length ratio; no key) |

Three ideas, none tested. Each is a change to *what a test must satisfy*, which is what this step was asked for.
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
spacing rather than by count. One line that would have been a fourth idea is **not** counted because it is a rule
for judging a reading rather than a prediction: the DescryptTool's "stochastic solvers are not bit-reproducible
without recorded random seeds" is a practice constraint on any future run, and the record's freeze rules already
carry it.

## Five-line summary

The four hours after the last sweep contained no new paper on any index I could reach, no new question on either
Stack Exchange site and no substantive commit on any repository this lane watches, so nothing readable and no new
claim about the eyes appeared. What the window did contain was two solved-cipher deposits made within five hours
of the sweep — a 1659 letter and a WWI transposition key — both published as key, transcription and reading.
More important, pulling the 2026 *Cryptologia* year instead of a date filter turned up four bodies the record has
never held, including a calibrated positional-entropy statistic for the Voynich and an argument that a text whose
statistics drift from start to end defeats static-cipher assumptions. The single strongest body is a 2026
information-theoretic reconstruction study whose cross-row alignment test is null in three corpora while a
boundary score transferred between the two faces of the Phaistos Disc recovers 16 of 29 and 20 of 30 dividers.
Next, the three recorded ideas convert the alignment, positional and residual-class questions into tests with
stated nulls, which is the one thing the accepted 2295 items were missing.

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

**Reading span, measured by the clock: 03:35:40 → 04:16, about 41 minutes.** The step's floor of 120 minutes was
**not** reached, and it is recorded here rather than smoothed over. The reason is the one the step names for this
case: the delta window was 4 h 25 min wide at start, every index this lane owns was current at first read, and two
later reads of the paper, repository and community surfaces (04:11, 04:13) returned nothing new — the only
in-window bodies that existed at all were the Zenodo cipher-edition deposits at 01:58 and 03:14. Everything else
worth reading was record-absent rather than window-dated, and it was read: four 2026 *Cryptologia* bodies, the 2026
arXiv reconstruction study across ten sections, the arXiv joint-transcription study, the DescryptTool, HHCS and
Naibbe abstracts, two 2024 and one 2023 *Cryptologia* abstract, three year listings (2020–2023) by title, and the
Liber Primus post with its comment. There was no further pool on this lane's handles; the step's instruction for
that state is to report the territory current and stop rather than pad with closed fields. The 180-minute hard stop
was never approached. Nothing was run; no file outside this repository was written.
