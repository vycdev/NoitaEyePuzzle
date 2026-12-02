# Step 2249 receipts — sources and their local copies

All copies are in the ignored directory `generated/gather2249/`; nothing there is committed. Sizes in bytes,
SHA-256 of the exact downloaded object. Retrieved 2026-12-02 between 07:50 and 08:11 UTC. "OCR" means the
PDF has no text layer and was converted locally with `pymupdf` page rasterisation plus `ocrmac` (Apple
Vision), installed into `~/eyeloop/venv`; the OCR text stays beside the PDF.

| Step ID | File | Bytes | SHA-256 | OCR |
| --- | --- | ---: | --- | --- |
| S2249-1 | `gs_empirical.pdf` (Ganesan–Sherman 1994, MD-SOAR bitstream `b8e714fb-…`) | 1,036,751 | `f96cc7666d20958a09b313988be89d97b0f5c2446c785c72913b1327be705303` | yes, 21 pp |
| S2249-2 | `ct1994b.pdf` (Cavnar–Trenkle, let.rug.nl mirror) | 78,009 | `58fa304c9c67b53bf13c2d1558ed722648975559e1db54d9e4de5564b38f5ddc` | no |
| S2249-3 | `lrec2010.pdf` (Vatanen et al., LREC) | 516,869 | `e29df68c059e1867a1deabc23aee61abcd178c626ac076655a45db0d9ea37162` | no |
| S2249-4 | `jauhiainen2019.pdf` (JAIR survey) | 540,316 | `5286e8eab8e88c4ffa82f9cdfbbf61d80004f0a2a1702f8cac3cbd74f04633a8` | no |
| S2249-5 | `baldwin2010.pdf` (NAACL) | 303,716 | `cb8f6b5532658ecfa76c37a9800349551fc4ff3e5e96abbc11c817753495cf90` | no |
| S2249-6 | `jm3.pdf` (Jurafsky–Martin SLP3 ch. 3) | 221,933 | `4c49ef5fd5ee99cd4e01d8c755662756daf701bbe3db4da5abf693a64485e60f` | no |
| S2249-7 | `conf1999.pdf` (Elworthy, arXiv cs/9907010) | 106,183 | `69a29745fb6cfc87818870fb1ebc267282e37d6715cdf066d48e45fa77ffbf62` | no |
| S2249-8 | `P12-3005.pdf` (Lui–Baldwin, langid.py) | 103,054 | `86b27c1f2629852c572b9676434b6aed23a25bb9327b35b1b990254a5ad2433d` | no |
| S2249-32 | `reproduction_lid_short.pdf` (Toftrup et al., EACL 2021 SRW, ACL Anthology `2021.eacl-srw.6`) | 973,682 | `0b5bfd975cb66051d108d3cca79bda44cd4c127f1140d4a1b2a7fcfe909b4b6c` | no |
| S2249-33 | `apple_lid.html` (Apple ML Research article, 2019-07-24; text extracted to `apple_lid.txt`) | 51,445 | `686bbb08eadccdd4ae7a23e44713154b8a449405f9fc9da3a399428a95b4ae89` | n/a |
| S2249-34 | `helda_fin_lid.pdf` (Jauhiainen et al. 2022, DHNB, via helda.helsinki.fi bitstream) | 268,307 | `2f93d7923c83edbcb8e56001d204a59038b1074b6867787403b7045296ba92a0` | no |
| duplicate body | `gs1993.pdf` (Ganesan–Sherman 1993 guide, already S2158-32) | 2,131,075 | `8f18fbe0fd4cb2f922672472e3d27364bcb370c0a962ab7a8295465087f2b683` | yes, 36 pp |
| duplicate body | `friedman_ic.txt` (Friedman IC, archive.org `41761039080018` djvu text; already S2214-14) | 189,846 | `42c14bfbbb24881e38c31da59ca97211b6b347f71f3d5d0b2018fbc5c66a2eec` | archive OCR |

Regeneration: the URLs are the links in `notes/gather/GATHER_2249.md`. The MD-SOAR bitstream needs a browser
`Accept: application/pdf` header and a referer of the handle page; a bare `curl` gets HTTP 400.

Ignored scratch deleted at the end of the run: the 36-page OCR of the 1993 guide and the raw HTML pages. The
eight source PDFs and their extracted text are kept (about 4.9 MB total) because the note's numbers are
quoted from them and the receipts are worthless without the objects.

## Continuation session (08:32–09:40 UTC, 2026-12-02)

Retrieved 08:32–09:12 UTC; all HTTP 200 from the publisher-hosted URLs in `notes/gather/GATHER_2249.md`. Two
attempts are recorded as failures rather than copies — `sibun96` (CiteSeerX HTML shell, Wayback "has not
archived that URL") and `dunning1994` (empty object at both CiteSeerX and Semantic Scholar) — and were deleted
rather than kept as fake receipts.

| Step ID | File | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| S2249-9 | `heli2017.pdf` — Jauhiainen–Lindén–Jauhiainen 2017 (ACL W17-0221) | 761,899 | `4a8956d140b717298071a463f6e6f06c6a9921fe3fd4b9c6ceef3ca4d3b22d1f` |
| S2249-10 | `vdgoot2025.pdf` — van der Goot 2025 (ACL 2025.acl-long.891) | 849,001 | `16e033db67f020f8d19647702c2e5821df9b7188f687280464139500539c8b86` |
| S2249-11 | `gaskell2023.pdf` — Gaskell–Bowern (CEUR Vol-3313 paper 4) | 1,725,409 | `5b819777d71a32cb45e5425ffe7c202bfcbe6a412f7e071034dc2b9ba4dab0c8` |
| S2249-12 | `hughes2006.pdf` — Hughes et al. 2006 (LREC L06-1274) | 265,808 | `1a03fdf333be143300841c086a09c702fcf541432c9ec131c4e3e09376ddb9ca` |
| S2249-13 | `dunning1993.pdf` — Dunning 1993 (CL J93-1003) | 755,281 | `67f0cbb699a9033abbbf4af2c6ee40003efcbcf5fb7d6cebb36140b0f52bbdc5` |
| S2249-14 | `sibun1994.pdf` — Sibun–Spitz 1994 (ANLP A94-1003) | 710,972 | `a918e783047b03c8c571cb80476dcb945b226ce656904e8d34af8eb47cc9c8a9` |
| S2249-15 | `fastdetect.pdf` — Bao et al. 2024 (ICLR Fast-DetectGPT) | 791,784 | `e00241cde24c72ad20494e243b62fa0fec2df14809468920f0d851adaf64fb2d` |
| S2249-16 | `eder2010.pdf` — Eder DH2010 (ab-744) | 378,002 | `0282ce6af71d15f274bbcdda7bfc5723d7b9702376ef978c992ffb72fa2ca04f` |
| background | `dsl2014.pdf` — Zampieri et al. 2014 (W14-5307) | 131,585 | `a5d0640b4d2ba94283f213ac8953298dbb6b49ad915ff1f7b632a1bbf2afce9d` |
| background | `goodman2002.pdf` — Goodman 2002 (arXiv cond-mat/0202383), read and not used | 83,250 | `d4a067f19bd99f070e1db8bca9b248a1e14106830d322824d73fd313172b8b15` |
| already credited | `ent2020.pdf` — Lindemann–Bowern 2020 = S2137-13 | 8,096,894 | `be6dd1c9607023a25d95fb0e4c466025fb055c2a88004b643afccb4fc07d8f50` |

`ent2020.pdf` and `goodman2002.pdf` are kept for audit only: the first is a body already credited as S2137-13
(§4.2 is the new section quoted in prose), the second was read and rejected as not bearing on length or null
(its subject is a topic-classification evaluation artifact), so neither is a counted row. Text extracts sit
beside every PDF; `gaskell2023.txt` and `eder2010.txt` are the ones the quoted numbers were checked against.

## Link re-check (09:0x UTC, continuation)

All eighteen source links in the note return HTTP 200 to a plain client except the two MD-SOAR addresses for
S2249-1 (`mdsoar.org/handle/11603/12834` and its DOI `10.13016/m2y6pw-pf7r`), which now return **HTTP 400** to
a bare client *and* to a Mozilla user-agent; the session-1 copy `gs_empirical.pdf` is intact and its SHA-256
still matches the row above (`f96cc766…5303`, 1,036,751 bytes), so the audited object is unchanged even though
the landing page has started refusing automated requests. The ten continuation links were each checked with a
single `HEAD`/`GET` and are listed with hashes above.

## Third session (08:56–09:30 UTC, 2026-12-02)

Retrieved 08:57–09:11 UTC. The nine PDFs are in the ignored directory `generated/gather_2249/` (the
session-2 copies stay in `generated/gather2249/`); text extracts sit beside each PDF and are what the note's
numbers were checked against. Every link returned HTTP 200 on a plain `curl -sSL` with a 60 s timeout.

| Step ID | File | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| S2249-19 | `clark_gold.pdf` — Clark et al. 2021, ACL (arXiv 2107.00061) | 2,350,986 | `c6a4e882fd7883679435d6cb61f5b0f22be30daae1dec310cec7b4f52de66a99` |
| S2249-20 | `guo_calib.pdf` — Guo et al. 2017, ICML (arXiv 1706.04599) | 1,349,691 | `cb654a65acb785ed4387d6c2db1301d065075dddc2d363676836a2f2a14bc50d` |
| S2249-21 | `mclaren2017.pdf` — McLaren et al., Interspeech 2017 (ISCA archive) | 584,276 | `57226019530b0cbac1f3d974fc871a5ebd28b27ca1134754bc7954ae8efc1559` |
| S2249-22 | `malmasi2017.pdf` — Malmasi, arXiv 1707.04817 | 101,321 | `382344f3538c4d0ba6ac56746d999cc9f5b12b928962f635ffa78b38288ee9ba` |
| S2249-23 | `vlbrummer2007.pdf` — van Leeuwen–Brümmer 2007 chapter (lands.cls.ru.nl) | 415,221 | `7733b29c8a0ec7708b949ea4f1d12b21e2a6af4cc8c1d62a3bfea77d52655e7b` |
| S2249-24 | `hendrycks2017.pdf` — Hendrycks–Gimpel, ICLR 2017 (arXiv 1610.02136) | 211,205 | `7987ceacab204bf71831719a365c74e5c8bc6a5572acff4ad5d6e11f6d1ddb1d` |
| S2249-25 | `angelopoulos2021.pdf` — Angelopoulos–Bates (arXiv 2107.07511) | 5,360,733 | `c69aa191d8363c25b36685db4adb7e6980e55ee39892fd3626206c16e1e0efa1` |
| S2249-26 | `sp80022.pdf` — NIST SP 800-22 Rev. 1a | 7,583,475 | `38aba1b34a7fa52c440790d6e0cabf498e4b525177b3b6cebb399ab8ccf031d2` |
| S2249-27 | `kirch2023.pdf` — Kirchenbauer et al., ICML 2023 (arXiv 2301.10226) | 1,461,511 | `7690ccaa0ff7038219c966d8466b63d5d241e30beff9aeb2860e205ab392fc20` |
| S2249-28 | `mckay1999.pdf` — McKay et al., Statistical Science 14(2) 1999, from McKay's ANU page | 426,996 | `b222a8761e0c8c01d68859a454b416743ddcfbf7b994dd2811dd8e856c039d5d` |

One retrieval path failed and was deleted rather than kept: the first guess at McKay's Statistical Science PDF
(`dilugim/StatSci/statistical_science.pdf`) returned a 315-byte HTML 404 page and was removed; the index page at
`dilugim/StatSci/index.html` names the real file, `StatSci.pdf`, which is the audited object above. Also
arXiv `2105.00071`, which the first guess at Clark et al.'s
identifier returned, is a different paper (Dziri et al., BEGIN); the correct identifier `2107.00061` was then
fetched and its title checked in the extracted text before any row was written.

Scratch deleted at the end of the session: the extracted `.txt` of the NIST suite and of the conformal tutorial
(the two largest extracts, ~480 KB together) and the wrong-paper download. The nine PDFs (about 21 MB) and the
remaining extracts are kept because every quoted number in the new section comes from them.

## Fourth session (09:18–09:44 UTC, 2026-12-02)

Retrieved 09:21–09:31 UTC; all HTTP 200, hashes of the exact objects downloaded.

| Step ID | File | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| S2249-29 | `pommerening.pdf` — Pommerening, *Language Statistics* ch. 1 (4el.ch library copy, 89 pp) | 779,068 | `65d241f287b334afd5a063c84ca1e717a40f996e67f16a746228318165980292` |
| S2249-30 | `pygarble_bench.html` — pygarble benchmark page (Zenodo preprint DOI 10.5281/zenodo.23312785) | 57,509 | `b934eca5fa233568c5f060627c41bf77069c7ffe6adede04d7944ef5ae29e8e7` |
| S2249-31 | `nostril.pdf` — Hill, JOSS 3(25):596 (2018) | 131,507 | `685fd88922bc9921a7d9440b4f0f58fbfaf0a2a3b541427a9043315afe0209a0` |
| S2249-31 | `nostril_readme.md` — project README carrying the four result tables | 14,485 | `ac9a1c63777d2af60f8e3f54815589e64e698f9dc649d7935dd8f7cc3d30a05c` |

Extracted text (`pommerening.txt`, `nostril.txt`) lives beside the PDFs in the same ignored directory. The
Pommerening PDF is a 89-page lecture-note compilation; only chapter 1 (pp. 1–12 of the numbering, the MFL test
and its empirical check) contributed, and §2 of the chapter is where the German and French repeats are.
