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
| duplicate body | `gs1993.pdf` (Ganesan–Sherman 1993 guide, already S2158-32) | 2,131,075 | `8f18fbe0fd4cb2f922672472e3d27364bcb370c0a962ab7a8295465087f2b683` | yes, 36 pp |
| duplicate body | `friedman_ic.txt` (Friedman IC, archive.org `41761039080018` djvu text; already S2214-14) | 189,846 | `42c14bfbbb24881e38c31da59ca97211b6b347f71f3d5d0b2018fbc5c66a2eec` | archive OCR |

Regeneration: the URLs are the links in `notes/gather/GATHER_2249.md`. The MD-SOAR bitstream needs a browser
`Accept: application/pdf` header and a referer of the handle page; a bare `curl` gets HTTP 400.

Ignored scratch deleted at the end of the run: the 36-page OCR of the 1993 guide and the raw HTML pages. The
eight source PDFs and their extracted text are kept (about 4.9 MB total) because the note's numbers are
quoted from them and the receipts are worthless without the objects.
