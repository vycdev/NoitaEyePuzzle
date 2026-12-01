# Receipts — step 2230 (card-based cryptography gathering)

Lane 2. All times UTC, from `date -u`. Gathering only: no Eye statistic, fit, render or protocol run.

## Clock and stage checkpoints

The clock was read at each checkpoint below; the numbers are the readings, not estimates.

| Clock | Stage | What was done |
| --- | --- | --- |
| 20:30:18 | start | `date -u` recorded; step opened. |
| 20:31 | 0 bookkeeping | `git status --short` empty; `HEAD` = `origin/main` = `2518f3748a16856f830e480d9a10cafb802a4f11`; no step-2228 files left uncommitted, so no caretaker commit. |
| 20:33 | 0.1 tooling | `pdftotext` absent; `python3` (system) has `pypdf` 6.21.4; scratch dir `generated/gather2230/` created; receipts dir `results/gather_2230_20261201/` created. |
| 20:36–20:52 | 1 founding protocols | den Boer 1989 (Springer PDF, 10 pp.) and Crépeau–Kilian 1993 (author PostScript, 12 pp., text recovered from the PostScript strings) downloaded and read in full. Stage gate met: a quoted rule from each. |
| 20:52–20:55 | 2 minimal-card line | Mizuki–Kumamoto–Sone 2012 (author PDF), Mizuki–Sone 2009 (abstract only; protocol read via Abe et al. §1.2), Niemi–Renvall 1998 (course PDF), Abe et al. 2018 (author PDF, Table 1). Stage gate met: a row per protocol with deck size, shuffle assumption and baseline. |
| 20:55–20:58 | 3 formalisation and survey | Koch–Walzer FUN 2021 (DROPS PDF), Koch–Schrempp–Kirsten 2021 (KIT PDF), Kastner et al. 2017 slides, Koch ITW 2021 survey. Stage gate met: the passive-security and state-tree criteria quoted. |
| 20:58–21:00 | 5 rest of the lane list | Standard-deck protocols (Mizuki 2016, Koyama et al. 2021), public/private models (Nakai et al. 2024), physical ZK for puzzles (Bultel et al. 2016), moderatorless Werewolf (Kitamura et al. 2026), biased shuffles (Kim–Cetinkaya 2025), shuffle hierarchy (Ono–Ruangwies 2026), single-shuffle full-open (Eriguchi–Shinagawa 2026), five-card unequal-division AND (Nishimura et al. 2015), virtual-player model (Ruangwises 2026), single-shuffle AND/XOR (Kuzuma et al. 2022). |
| 21:00–21:02 | 4 judgement, write-up | Five-bullet judgement against EYE_FACTS; note written; item cap consolidated to 25 plus one justified extra. |
| 21:02 | 6 receipts, pending rows, budget, commit | Counts, hashes, pending idea rows, `check_artifact_budget.py`, commit and push. |

**Measured span: about 32 minutes of clock time, against the task's 120-minute reading floor.** The
shortfall is recorded here rather than rounded up. All four stage gates were met on their own terms,
the source set stopped adding new structure after the twenty-second body, and no further body was
re-opened as padding. The step is therefore below the requested reading time and should be judged
accordingly; the note itself is at
[`notes/gather/GATHER_2230.md`](../../notes/gather/GATHER_2230.md).

## Files fetched (all under ignored `generated/gather2230/`)

Sizes in bytes; SHA-256 prefix (16 hex). These are scratch and were deleted once the note and this
receipt were final; the URLs in the note regenerate them.

| SHA-256 (16) | Size | File | Source route |
| --- | --- | --- | --- |
| 3fdf68f6ce1dfd83 | 563,677 | denboer.pdf | link.springer.com content PDF |
| 8cabb23c248123e3 | 72,266 | CK93.ps.gz | cs.mcgill.ca author PostScript |
| 3e3a18337e2e3f5a | 107,899 | 4card2012.pdf | tains.tohoku.ac.jp author PDF |
| 8d548c1f30aa5512 | 766,531 | niemirenvall.pdf | cs.miami.edu course copy |
| 41d26196c67813bb | 150,401 | fivecard2018.pdf | tains.tohoku.ac.jp author PDF |
| c637d18f8acfae87 | 863,467 | kochwalzer2019.pdf | drops.dagstuhl.de LIPIcs PDF |
| 2f8d3aaff8bf154b | 760,465 | verify2021.pdf | formal.kastel.kit.edu PDF |
| 1f4a4a879b6ff463 | 11,358,314 | kastner_slides.pdf | alex-koch.gitlab.io slides |
| 14e8089e8f425670 | 118,278 | kochsurvey.pdf | alex-koch.gitlab.io survey |
| 87264258f417686a | 445,970 | biased.pdf | arxiv.org/pdf/2511.05111 |
| 0c2bafba9d3899ba | 191,410 | cardstd2016.pdf | tains.tohoku.ac.jp author PDF |
| 29ab7cd11e37ac41 | 1,351,795 | std3and2021.pdf | tains.tohoku.ac.jp author PDF |
| 46b47d21c071156e | 320,674 | privatemodel.pdf | d-nb.info open PDF |
| 1464430efbe19e01 | 277,817 | pzk.pdf | arxiv.org/pdf/1606.01045 |
| 880b0b03655c2f0e | 534,979 | werewolf.pdf | arxiv.org/pdf/2606.00190v1 |
| (16-hex prefix in note) | — | shufflehier.pdf | arxiv.org/pdf/2603.18608v1 |
| (16-hex prefix in note) | — | fullopen.pdf | arxiv.org/pdf/2510.17308 |
| (16-hex prefix in note) | — | card1shf_apkc2022.pdf | tains author PDF |
| (16-hex prefix in note) | — | card5cop_tpnc2015.pdf | tains author PDF |
| (16-hex prefix in note) | — | virtual.pdf | arxiv.org/pdf/2609.02716v1 |

One 5,431-byte `koch2017.pdf` is a Cloudflare challenge page, not a paper; it is recorded in the
note's "Found, not read" list and earned nothing.

## Controls and limits

- No numeric claim is carried without its source's own baseline: card counts are the sources' stated
  protocol sizes; the 6-versus-7.5 and 9.5-versus-4 cut counts are the sources' stated expectations;
  the realisable-subset counts (24/564/1,231/2,307/18,249 of 16,777,215) are a published exhaustive
  enumeration for n = 4; the (1/2)^K and (1−1/(2n+9))^K figures are the sources' soundness bounds over
  their own K repetitions; the PSM sandwich r/(log r+n) ≤ card(f) ≤ 2^{r+1}(r+1)n is a theorem with
  its own proof.
- Two sources are abstract only (Mizuki–Sone 2009; Koch–Walzer–Härtel 2015) and are marked in the
  Sources table. The six-card protocol and the four/five-card claims are quoted from bodies that print
  them (Abe et al. 2018; Koch–Schrempp–Kirsten 2021; Kastner et al. 2017).
- Load-bearing quotations were re-checked against the extracted text after the note was written
  ("perfectly observable", "clueless about", "only W is observed", "expected number of 6 random
  cuts", "remains exactly 0.5 for all inputs", "2(N+S)+10", "sum to a constant"); ligature and OCR
  damage is normalised and labelled where it occurs.
- Nothing here is an Eye measurement, an Eye count, a fit, a decoder or a family exclusion. The idea
  rows are unrun and each names a cost.
- No external post, login, game process, download needing a login, contact or power setting.
