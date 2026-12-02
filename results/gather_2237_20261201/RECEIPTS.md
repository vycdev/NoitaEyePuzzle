# Receipts · step 2237 (gather): no-replacement sampling and constrained no-repeat streams

Reading-only step. No code was run except text extraction of the public PDFs (pypdf) and calculator
arithmetic on the sources' own formulas. No Eye input file was read or hashed. No deck, sequence or
solver was run.

Repo state at start: `git status --porcelain` empty; head `0234b2e30` (step 2234 close-out).
Clock: start 2026-12-01 23:23:41 UTC; close-out recorded at the commit time in the final message.

## Fetch log (public sources only; nothing behind a login)

| Source | URL | HTTP | bytes |
| --- | --- | --- | --- |
| S2237-1 | https://online.stat.psu.edu/stat506/Lesson01.html | 200 | 20835 (text) |
| S2237-2 | https://online.stat.psu.edu/stat414/Lesson07.html | 200 | 19960 (text) |
| S2237-3 | https://www.itl.nist.gov/div898/handbook/glossary.htm | 200 | 66196 (text) |
| S2237-4/5 | https://www.cs.cornell.edu/courses/cs4850/2025sp/handouts/randalgs.pdf | 200 | 519379 |
| S2237-6/7 | https://math.dartmouth.edu/~prob/prob/prob.pdf | 200 | 2993135 |
| S2237-8 | https://openresearch-repository.anu.edu.au/server/api/core/bitstreams/610d9f53-b304-4205-9c2e-98fbb1a46f1a/content | 200 | 1443962 |
| S2237-9 | https://arxiv.org/pdf/math/0610076 | 200 | 887495 |
| S2237-10..13 | https://people.math.harvard.edu/~ctm/home/text/others/shannon/entropy/entropy.pdf | 200 | 366296 |
| S2237-14/15 | https://www.itsoc.org/sites/default/files/2021-03/itNL0901.pdf | 200 | 921512 |
| S2237-16..19 | https://arxiv.org/pdf/2204.07013 | 200 | 458204 |
| S2237-20 | https://cmrr-star.ucsd.edu/static/book/book_pdf/chapter3.pdf | 200 | 438418 |
| S2237-21 | https://u.math.biu.ac.il/~solomyb/TEACH/19/SYMDYN/Lec3.pdf | 200 | 179936 |
| S2237-22/23 | https://www.dwc.knaw.nl/DL/publications/PU00018235.pdf | 200 | 2311529 |
| S2237-24 | https://arxiv.org/pdf/1304.2820 | 200 | 123220 |
| S2237-25 | http://debruijnsequence.org/db/home and /db/graph | 200 | 12553 / 14039 |
| S2237-26 | https://library.utia.cas.cz/separaty/2017/MTR/matus-0475977.pdf | 200 | 332074 |
| S2237-27 | https://arxiv.org/pdf/2404.06632 | 200 | 508309 |
| S2237-28 | https://www.math.ucdavis.edu/~junxian/paper/DistConsDiff.pdf | 200 | 317511 |
| S2237-29 | https://arxiv.org/pdf/2011.14532 | 200 | 577905 |
| S2237-30 | https://www.kybernetika.cz/content/2020/6/1111/paper.pdf | 200 | 412685 |
| S2237-31 | https://web.stanford.edu/class/cs265/Lectures/Lecture14/l14.pdf ; https://people.math.wisc.edu/~valko/courses/331/MC3.pdf | 200 | 2 PDFs (Kac) |
| S2237-32 | https://www.statslab.cam.ac.uk/~as2572/MixingNotes.pdf | 200 | 3609621 |
| (supporting) | https://arxiv.org/pdf/math/0604397 (Hwang–Janson, read only for F2237-8) | 200 | 342307 |

Dated negatives (refusals, not oversights):
- `stat110.hsites.harvard.edu`, `projects.iq.harvard.edu/stat110` and `stat110.net`: HTTP 403 to a
  normal browser user agent on 2026-12-01 (three separate URLs). Harvard Stat 110 notes were therefore
  replaced by S2237-4, S2237-5 and S2237-8.
- `dml.cz` bitstream for Harremoës–Matúš (Kybernetika 56, 2020): HTTP 500; the bounds are quoted from
  S2237-27 instead.
- Brian Marcus's publications page lists current arXiv items only; the Marcus–Siegel–Wolf survey PDF was
  not located there.
- `debruijnsequence.org/db/properties`: HTTP 404 (no properties page at that path).

## SHA-256 of every fetched file (before the local copies were removed)

```
6e4e3411984f3edf99dbfe8b941cb5e8a321379ff0cae6ae5c1f592ad8882ca8  shannon.pdf
6d1bae25bae349fee939e270798b0f87c2faf4dff6ca6e2575b6c0114dc5e17a  debruijn1946.pdf
763eab9894983ddfd6cd7f84685548d1515a9326a2d9fd015474534460551a5e  gs.pdf
18001372f3cb29a18afeeecee8af12ddef8da331414d1520460bcdb3fe9b09ba  kleinberg.pdf
cbeebe2bc40c777ced57b447b9d4a850dd74f74b5f1cc56d5ba0405226882f5d  occ.pdf
406e3559e5e408032e6e47fedbbd8ed5ee94773d38dc33d976507633c692e5c5  pemantle.pdf
5259faa0823112c91d791e66c4738bf414403c08d06c123a52848114c47c884b  dna.pdf
e3aa0881d6eb73df9459b679b5b0020818ba74783f181a67ed7f65874d4061d0  cmrr3.pdf
2fe4a6302a0920cedb651977bcc8c0f1d3debad1da1a07fc1a313f74ce7bedb5  solomyak3.pdf
913fe453eaeec556903b5ae83f1b608e65657cd96353b69a9b38fc00c71c0fa6  hurlbert.pdf
00693f0a875e7f766d4c63e6c919a90b801931e8cfe9531faa752cda9be45793  mutze.pdf
2507ba678667951f377b8f9a2d37b1ff0269ba1f65818b40e4cb1416ef2fc7e9  dbcontrib.pdf
75a5fdc6746ba324b5fe930f5c05eb273d5a602e24c2592ab53c96bad4666b83  wolf2001.pdf
bfe8b8c26be06548b41093c3e5a5672f3de384b355df02ea37915646997373e1  matus.pdf
e8659b365da3d40a11f90e428ad0ebc90578bd4c6e4973be29840431e7581620  jgk.pdf
d1d442f13361f41568091be22f689751cd7876982342eeb583358c7a3d10c1af  distdiff.pdf
a3571260ed991cbce9bde430d1343e151649e3b7911026fb25623cb30a7547ab  mrry.pdf
3a86ec354e011f8edb61401d52a32a31c4a99b178c7c688ddbed95947e5c786d  hm.pdf
fdb9321ab50bace5b318de71235d3244e43950890a1f8f9fac21ded0b55a6a1c  hj.pdf
6b12ea6d26d7c63871951b818323b5bc0d68c81bf941209badffbbcc4b685f58  mix.pdf
6cf6d794997af34ddbd06666af462b8c65b229dd73579db318d5d91888aae31f  dbgraph.html
26fa71d59ef3677ce5b7688e9415b55bc848322382637385e4fec48149b83703  dbsite.html
```

These copies were deleted after the hashes were recorded (they are public and refetchable; the note
contains every number used). Nothing from `generated/` is committed.

## Counts

- Sources: 32 (S2237-1 … S2237-32), plus Hwang–Janson read only through S2237-8. Five of the
  information items (F2237-26 … F2237-30) come from sources beyond the first 25 and each is
  separately justified in the note.
- Information items: 30.
- Ideas: 8 (I2237-1 … I2237-8), none run.
- Arithmetic items: 10 labelled calculations in the note's "Arithmetic on the sources' own formulas"
  section; each names the formula it comes from.

## Note

`notes/gather/GATHER_2237.md` (hash recorded at commit below).

## Note hashes (final staged bytes)

```
d96040ee18e293df0b05386502fe8b76f86ced7b877bd4a028f70dfd39dbff0e  notes/gather/GATHER_2237.md
327438777acef36ea1d34fe3207fe205d8ec093d897726d686480a3d653eba76  notes/pending/step2237_IDEAS_ROWS.md
```
