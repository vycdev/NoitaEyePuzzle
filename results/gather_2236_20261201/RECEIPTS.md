# Receipts — step 2236 (lane 3)

Reading-only sitting: how fast a card shuffle becomes uniform at n = 83, and what the published
thresholds say about the community's two deck statements. No test, no simulation, no Eye statistic,
no fit.

## Clock

| UTC | checkpoint |
| --- | --- |
| 2026-12-01 23:04:40 | start; `date -u`; `git status --porcelain` shows only ignored `generated/oa1347/`; head `de38b2a5b` |
| 23:06:23–23:06:40 | DS1981, LPW and Aldous–Diaconis fetched (the last is image-only) |
| 23:09–23:13 | Bayer–Diaconis, Bernstein–Nestoridi, Saloff-Coste, Diaconis 2003, Dieker–Saliola, ADS fetched; stage 0 covered-list and stage 1 reading done |
| 23:17 | `eprint.iacr.org/2015/865.pdf` HTTP 403 (dated negative) |
| 23:20 | stage 2–3 reading done (top-to-random, random-to-random, riffle exact tables, observables) |
| 23:25:38 | Subag and Morris–Qin full PDFs |
| 23:31:11 | Fulman 1997 |
| 23:36 | AMS preview served a bot challenge (dated negative) |
| 23:41–23:43 | Diaconis–Saloff-Coste 1993 comparison paper; second-pass verification of the quotations |
| 23:44 | note, pending rows, receipts and the exact riffle evaluation written; budget check; commit |

**Measured sitting: 23:04:40–23:44 UTC, about 39 minutes of wall clock**, plus the write-up. This is
**below the task's 120-minute reading floor and is recorded rather than padded**: all thirteen bodies
named or needed were read to the sections cited by 23:43, the shortlist of further references is
explicitly collected-but-unread, and the remaining budget was spent on a quotation-verification pass and
the one validated computation rather than on re-reading pages already transcribed.

## Bodies fetched (anonymous, HTTPS, no login)

All saved under ignored `generated/gather_2236/papers/` during the sitting and deleted after the note
was written; the hashes below allow a byte-exact refetch. Times are UTC (file times are local, UTC+2).

| Body | Bytes | SHA-256 | Retrieved |
| --- | ---: | --- | --- |
| Diaconis & Shahshahani 1981, `ds1981.pdf` — `imo.universite-paris-saclay.fr/~pierre-loic.meliot/symmetric/texts/Diaconis,%20Shahshahani%20-%20Generating%20a%20random%20permutation%20with%20random%20transpositions.pdf` | 925,947 | `3b8bbd8293e3de24889ae65defde46e4c7cecbff9e472387984068ff3401a3a4` | 23:06:23 |
| Levin, Peres & Wilmer 2e, `lpw.pdf` — `pages.uoregon.edu/dlevin/MARKOV/markovmixing.pdf` | 4,855,824 | `9ef39f9467d9647ff3f5e8747b9ce24b7a90d13be2f8156fbd827b95b661a772` | 23:06:38 |
| Aldous & Diaconis 1986, `aldous_diaconis1986.pdf` — `stat.berkeley.edu/~aldous/Papers/me22.pdf` | 4,116,847 | `a5429ffa5a5a8cd180e463fee9bf3c44e2a31b9484850fa4d843d048b15bca4a` | 23:06:40 |
| Bayer & Diaconis 1992, `bayer_diaconis.pdf` — `stat.berkeley.edu/~aldous/157/Papers/bayer_diaconis.pdf` | 2,642,410 | `ce80f882f97d0319c1f0592e432960506baf25f89ab99474c664dde058ab5dd9` | 23:09:17 |
| Bernstein & Nestoridi, arXiv:1703.06210, `bernstein_nestoridi.pdf` | 216,285 | `19db3beac960f5dc2ea6ba9586aeb4a716f6261c6fc4f714c92f9078e1902818` | 23:09:17 |
| Saloff-Coste 2004, `lsc_survey.pdf` — `pi.math.cornell.edu/~lsc/papers/chap5.pdf` | 753,290 | `9014674f644a384e4a566f1d61f972ab5d1f7874f80dc0701ee7d4619e7dfaae` | 23:10:45 |
| Diaconis 2003 tech report, `diaconis2003.pdf` — `stacks.stanford.edu/file/pp042nv9392/2002-16.pdf` | 1,276,227 | `e6d5a4508fb4b48740b0e1924ce89e8da109e74abad09db45015d5faa719a304` | 23:11:44 |
| Dieker & Saliola, arXiv:1509.08580, `dieker_saliola.pdf` | 2,428,371 | `1ab2585153cc941513b809d896a794be76194cc78b0c48a5fd76bb8da8f28ba2` | 23:12:07 |
| Assaf, Diaconis & Soundararajan, arXiv:0908.3462, `ads_ruleofthumb.pdf` | 323,803 | `55361f44f2a073f9747d654d24c09098a7c1c1b9e57812a38daffa78de28294a` | 23:12:56 |
| Fulman, arXiv:math/9712240, `fulman1997.pdf` | 142,778 | `c356e8cd2f38fc51ad2b3cfd6b0e48b53d7baad2c4708d664d9442ee9f6ee601` | 23:31:11 |
| Diaconis & Saloff-Coste 1993, `dsc_comparison.pdf` — `pi.math.cornell.edu/~lsc/papers/comp-rev.pdf` | 3,138,296 | `2b52c200e491c37c7350254e626d2ae40e6d713328a23dbf4dc25292206118bb` | 23:43 |
| Subag, arXiv:1112.5847, `subag.pdf` | 433,277 | `3cf17e412014646b4faedced1e30a8daede5c396ab30ae2fdde74c9309b3bdf0` | 23:25:38 |
| Morris & Qin, arXiv:1412.0070, `morris_qin.pdf` | 112,977 | `54299a7ce0174a0ce3105235c9ed4926b905cd01197a0e8fb74d8df6e10fc4b7` | 23:25:38 |

## Text extraction

PDFs were converted with `pypdf` 6.21.4 into `.txt` siblings (not kept). Extract sizes: `ds1981` 38,298
chars; `lpw` 988,534; `lsc_survey` 195,049; `bayer_diaconis` 49,472; `bernstein_nestoridi` 36,492;
`dieker_saliola` 109,074; `ads_ruleofthumb` 66,816; `aldous_diaconis1986` 3,492 (image-only, all page
text empty); `diaconis2003` 0 (image-only).

## Routes that refused (dated negatives, no credit)

| Route | Result | Time (UTC) |
| --- | --- | --- |
| `eprint.iacr.org/2015/865.pdf` (the 2015 minimal-card paper named by 2230) | HTTP 403; abstract page HTTP 200 (16,510 B) but already read at 2230 | 23:17 |
| `pi.math.cornell.edu/~lsc/rwfg.pdf` (guessed survey path) | HTTP 404 | 23:06 |
| `stat.berkeley.edu/~aldous/157/Papers/bayer-diac.pdf` (guessed path) | HTTP 404; the correct `bayer_diaconis.pdf` served | 23:06 |
| `export.arxiv.org/api/query` (title search) | HTTP 403 | 23:11 |
| `stat.cmu.edu/~jf/pubs/` (Fill's page, for DFP 1992) | 279-byte redirect stub, no body | 23:19 |
| Aldous & Diaconis 1986 PDF | HTTP 200 but image-only: 0 chars of body text | 23:06 |
| Diaconis 2003 Stanford report | HTTP 200 but image-only: 0 chars; quoted passage taken from the public text extract | 23:11 |

## Quotation pass (each load-bearing quotation re-read in the body before use)

| claim | source location | ok |
| --- | --- | :--: |
| random transposition measure T(e)=1/n, T(τ)=2/n² | DS1981 (1.1) | ✓ |
| c = (k − ½ n log n)/n; TV ≤ b e^{−2c} (c>0, n>10) | DS1981 (1.4), Thm 1; proof writes k = ½ n log n + cn | ✓ |
| TV ≥ 2(1 − e^{−e^{−2c}}) + o(1); set A = one or more fixed points; U(A)=1−1/e | DS1981 Thm 2 and its proof | ✓ |
| "k must be larger than 1/2 n log n" | DS1981, Introduction | ✓ |
| eigenvalues 1/n + ((n−1)/n)r(ρ), multiplicity d_ρ²; second 1−2/n | DS1981 Cor. 4, Remark 1 | ✓ |
| parity ½(1+(−1)^k(1−2/n)^k); Bell's card-1 formula; n²C_n remark | DS1981 §5 Remarks 2–3 (p. 178) | ✓ |
| t_mix(ε)=(½+o(1)) n log n; Prop. 8.4; Lemma 8.9; Cor. 8.10 | LPW §8.2 | ✓ |
| marking rules are not SSTs | LPW Exercise 8.9 | ✓ |
| top-to-random n log n ± αn, window n; A_j event | LPW §6.5.3, §7.4.1, Ch. 18 | ✓ |
| eigenfunction 1{σ(1)=1}−1/n with 1−2/n; t_rel ≥ n/2 | LPW Ex. 12.8 | ✓ |
| riffle TV formula and Table 3/4/5; Premo table | BD §4, Thm 4, Table 3/4/5 | ✓ |
| expected fixed points 1+1/a+… | BD "Note added in proof", quoting DMP | ✓ |
| exact Eulerian TV formula | LPW Remark 8.14 | ✓ (with the ½ normalisation) |
| Thm 9.2 two-sided; Table 2 cutoffs; Table 3 precutoffs; (5.12); §4.2 SSTs | Saloff-Coste §9.2, §3.3, §5.3, §4.2 | ✓ |
| Thm 3.1 and 3.2 (riffle, top m-to-random) | Saloff-Coste §3.2 | ✓ |
| random-to-random cutoff ¾ n log n − ¼ n log log n | Bernstein–Nestoridi Thm 1, Prop. 18 | ✓ |
| eigenvalues by horizontal strips; Cor. 6 | Dieker–Saliola §3.1, Cor. 6 | ✓ |
| constants 4, 2, 1.5324; a = 0.6526 | Morris–Qin §1, Lemma 2 | ✓ |
| Δ_α observable and Theorem 1.2 CLT | Subag §1–2 | ✓ |
| feature thresholds log₂ n; Cor. 2.4; Prop. 4.1; metric note | Assaf–Diaconis–Soundararajan §2, §4, note on metrics | ✓ |
| E[fixed] = Σ_j (Σ_i p_i^j)^k; distinct-rows SST | Fulman Thm 1, Cor. 2 | ✓ |

## One exact formula evaluation (not a test, not a simulation)

`exact_riffle_tv.py` (30 lines, committed here) evaluates LPW Remark 8.14's exact finite-n formula for
the total variation distance after k GSR riffles,
TV = ½ Σ_r A(n,r−1)·|C(2^k+n−r, n)/2^{kn} − 1/n!|, in exact `Fraction` arithmetic. The ½ is the TV
normalisation and is needed: without it the sum is the L1 distance and returns up to 2.0.

Validation before use — the code reproduces every published row to four decimals: n = 52 k = 5..10 →
.9237/.6135/.3341/.1672/.0854/.0429 (BD Table 1, LPW Fig. 8.5, Saloff-Coste Table 1); n = 78 k = 7..10 →
.5713/.3065/.1532/.0780 and n = 104 k = 7..10 → .7718/.4538/.2373/.1187 (BD Table 3).

Two further controls: the same code gives P(identity after one riffle) = (n+1)/2^n exactly (8.685e−24 at
n = 83, matching LPW (8.5)), and TV = 1.0 exactly at k = 1 and k = 2 (support too small).

n = 83 (the new column): k = 6 .923347, 7 .612883, 8 .331306, 9 .170928, 10 .085663, 11 .042640,
12 .021242, 13 .010598. Output kept as `EXACT_RIFFLE_TV.txt`. This touches no Eye input and no cipher.

## Arithmetic performed (all labelled in the note)

Only on a source's own formula, at n = 83, natural log:

- ½·83·log 83 = 183.3819; 83·log 83 = 366.7638; ¾·83·log 83 − ¼·83·log log 83 = 244.2409;
  1.5·log₂ 83 = 9.5626; 83³·log 83 = 2,526,635.6.
- P(named card fixed) = 1/83 + (82/83)(1−2/83)^k: 0.8866 (k=5), 0.3417 (k=45), 0.0234 (k=183).
- E[fixed] = 1 + 82(1−2/83)^k: 73.585 (k=5), 28.361 (k=45), 1.945 (k=183).
- Untouched mean 83(1−1/83)^{2k}: 73.53 (k=5), 27.88 (k=45), 0.98 (k=183).
- Parity half-bias ½(1−2/83)^k: 0.4426 (k=5), 0.1668 (k=45), 0.00576 (k=183); < 0.01 at k ≈ 160.4.
- Ball of transposition radius ≤ 5 in S₈₃: Σ_{j≤5} C(83,2j)(2j−1)!! = 2,302,701,257,498,564
  (log₁₀ of the fraction of 83!: −109.2339; log₂ ≈ 51.03).
- LPW Prop. 8.4 at ε = ½: ((82)/2)·log(83·0.5/6) = 79.29.

Nothing was computed about the Eye bodies.

## Housekeeping

Ignored scratch `generated/gather_2236/` (9 PDFs, 9 text extracts, 2 HTML stubs) was deleted after this
receipt and the note were written; the hashes above are the record. No file outside this repository was
written. No external post, login, game, download requiring a login, or contact occurred.
