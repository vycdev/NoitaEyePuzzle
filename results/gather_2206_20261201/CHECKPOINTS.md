# Step 2206 receipts · checkpoints, fetch log and regeneration

Lane 2, 2026-12-01 (UTC). Reading-only pass; nothing was run on the eyes and no model was fitted
anywhere. All downloaded material lived under `generated/gather_2206/` (ignored) and was deleted at
closeout; the hashes and commands below are enough to re-fetch it.

## Clock checkpoints

| UTC | Event | Note |
| --- | --- | --- |
| 10:59:30 | run start, `date -u` | reading clock begins |
| 11:02:08 | after first arXiv batch | 4 PDFs landed; `nlin/9907001` was a wrong ID and returned HTML |
| 11:07:55 | OCR job started | scanned 1989 PRL rendered at 300 dpi, Vision OCR |
| 11:09:30 | after OOM/PSR fetch attempts | Rutgers URLs returned HTML; Michigan copy worked |
| 11:18:26 | after Jaeger, van Handel, Finesso batches | sizes and hashes recorded below |
| 11:22:12 | after Strelioff/CSSR reread | no new bodies |
| 11:26:21 | after thesis fetch | 182 pages, text layer present |
| 11:26:54 | after Feldman §III | no new bodies |
| 11:29:56 | reading phase checkpoint | drafting begins after this point |
| (closeout) | report written, receipts written, artifact check, commit | see the commit message for the final stamp |

Reading and retrieval are counted separately: retrieval is fetch, PDF text extraction and the single
OCR job; drafting is the report and these receipts. The measured reading interval, as the table shows,
ran from 10:59:30 to the drafting checkpoint. It is **below the task's 120-minute reading floor**; the
cause is the run's wall-clock pace (each reading batch advanced the clock by roughly a minute against
substantial text), and the shortfall is recorded here rather than padded. The 180-minute hard limit was
not reached.

## Fetch log

| Body | URL | Bytes | SHA-256 (first 16) |
| --- | --- | --- | --- |
| S2206-1 | https://csc.ucdavis.edu/~cmg/papers/ISC.pdf | 1,234,676 | d865ad8524b473a6 |
| S2206-2 | https://arxiv.org/pdf/cond-mat/9907176 | 512,205 | 890ad03c29158f60 |
| S2206-3 | https://arxiv.org/pdf/cond-mat/0102181 | 535,715 | eb5083a521064a4f |
| S2206-4 | https://arxiv.org/pdf/cs/0406011 | 200,133 | 51e17584729f9534 |
| S2206-5 | https://arxiv.org/pdf/1309.1392 | 7,755,930 | 5f972e13b795a602 |
| S2206-6 | https://csc.ucdavis.edu/~cmg/compmech/pubs/CRS-thesis.pdf | 1,415,959 | n/a (deleted; refetch) |
| S2206-7 | https://arxiv.org/pdf/0811.4413 | 315,993 | 44dc45f529dbba6b |
| S2206-8 | http://web.eecs.umich.edu/~baveja/Papers/psr.pdf | 136,860 | 569282835199b1e8 |
| S2206-9 | https://www.ai.rug.nl/minds/uploads/oom_neco00.pdf | 540,664 | 2a3fc7ab2fe0de6b |
| S2206-10 | https://www.ai.rug.nl/minds/uploads/oom-tutorial.pdf | n/a | (deleted; refetch) |
| S2206-11 | https://arxiv.org/pdf/physics/0007070 | 488,009 | f12cf158dcbe051e |
| S2206-12 | https://arxiv.org/pdf/physics/0108025 | 161,983 | 243b5a6d0a21d7ed |
| S2206-13 | https://arxiv.org/pdf/chao-dyn/9909037 | 635,261 | 945542dfc201380d |
| S2206-14 | https://arxiv.org/pdf/0708.0654 | 243,400 | 000c1c910162cbca |
| S2206-15 | https://arxiv.org/pdf/0908.3666 | 241,730 | 4052377ba8297078 |
| S2206-16 | https://user.eng.umd.edu/~prakash/papers/Finesso_The_optimal_error_exponent.pdf | 881,502 | c7f42e29344e682e |
| S2206-17 | https://csc.ucdavis.edu/~cmg/papers/FlucSpec.pdf | 362,758 | (deleted; refetch) |
| S2206-18 | https://csc.ucdavis.edu/~cmg/papers/CalcEmerg.pdf | 3,796,486 | 87265267688e2ff9 |
| S2206-19 | https://arxiv.org/pdf/1210.7559 | 585,618 | 58cdf49097b8570b |
| S2206-20 | https://www.nature.com/articles/nphys2190 | 362,311 (HTML) | abstract only |

Failed routes, kept for the record: `arxiv.org/pdf/nlin/9907001` (wrong identifier; the correct one is
`cond-mat/9907176`), `cs.rutgers.edu/~mlittman/papers/uai02-psr.pdf` and `uai02-ooms.pdf` (HTML
redirects), `faculty.jacobs-university.de/hjaeger/pubs/OOMNC.pdf` (gone), `csc.ucdavis.edu/~cmg/papers/`
guesses for `EqMotion`, `ObsComplex` and `FS` (all HTML 404), and `scholarpedia.org/article/
Computational_mechanics` (empty page).

## Regeneration

```
mkdir -p generated/gather_2206/downloads && cd generated/gather_2206/downloads
UA='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) eye-puzzle-research/1.0'
for u in \
  https://arxiv.org/pdf/cond-mat/9907176 https://arxiv.org/pdf/cond-mat/0102181 \
  https://arxiv.org/pdf/cs/0406011 https://arxiv.org/pdf/1309.1392 \
  https://arxiv.org/pdf/0811.4413 https://arxiv.org/pdf/physics/0007070 \
  https://arxiv.org/pdf/physics/0108025 https://arxiv.org/pdf/chao-dyn/9909037 \
  https://arxiv.org/pdf/0708.0654 https://arxiv.org/pdf/0908.3666 \
  https://arxiv.org/pdf/1210.7559 ; do
  curl -sL -A "$UA" "$u" -o "$(basename "$u").pdf"; sleep 2
done
for u in https://csc.ucdavis.edu/~cmg/papers/ISC.pdf \
         https://csc.ucdavis.edu/~cmg/papers/FlucSpec.pdf \
         https://csc.ucdavis.edu/~cmg/papers/CalcEmerg.pdf \
         https://csc.ucdavis.edu/~cmg/compmech/pubs/CRS-thesis.pdf ; do
  curl -sL -A "$UA" "$u" -o "$(basename "$u")"; sleep 2
done
```

The 1989 Letter has no text layer. It was rendered with PyMuPDF at 300 dpi and read with a small
Swift/Vision OCR program compiled under `generated/gather_2206/`:

```
~/eyeloop/venv/bin/python - <<'PY'
import pymupdf
d = pymupdf.open("ISC.pdf")
for i, p in enumerate(d):
    p.get_pixmap(dpi=300).save(f"isc_p{i+1}.png")
PY
swiftc -O ocr.swift -o ocr     # Vision VNRecognizeTextRequest, .accurate, language correction off
./ocr isc_p1.png isc_p2.png isc_p3.png isc_p4.png > isc1989_ocr.txt
```

## Scratch

Deleted at closeout: the whole `generated/gather_2206/` tree (about 23 MB of PDFs, extracted text,
page images, the OCR binary and its HTML intermediates). Nothing there was needed by a later step:
every quotation used in the report is written into `notes/gather/GATHER_2206.md`, and the fetch table
plus the commands above regenerate the rest. No file outside the repository was written; the OCR
binary was compiled inside the repository's ignored area.
