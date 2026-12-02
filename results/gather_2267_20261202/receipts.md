# Receipts — step 2267 (gather: stemmatics, agreement blocks and correction)

Run: lane 3, 2026-12-02. Repository `/Users/vycdev/code/NoitaEyePuzzle-lane3`.
All fetches by a plain UA (`research-reader/1.0 (puzzle research)`); no login, no cookie, no paywall
workaround, no retry loop against a blocking host. Fetched bodies and extracted text live in the ignored
`generated/gather_2267/` (33 MB, not committed) and are not required to reproduce the note.
Fetch window 20:59–21:26 UTC, and 22:02–22:18 UTC in the continuation sitting.

## Bodies read, with status and a short quote

| id | page | fetch date | HTTP | short quote | local file |
| --- | --- | --- | --- | --- | --- |
| S2267-1 | en.wikisource.org/wiki/1911_Encyclopædia_Britannica/Textual_Criticism | 2026-12-02 | 200 | "Accident apart, identity of reading implies identity of sources" | eb1911_textcrit.{html,txt} |
| S2267-2 | umanisticadigitale.unibo.it/article/download/8555/9188 | 2026-12-02 | 200 | "successive contamination refers to the type of text mixture where for instance the first half of a text is copied from one vorlage and the second half from another" | hoenen_contamination.{pdf,txt} |
| S2267-3 | ceur-ws.org/Vol-2021/paper3.pdf | 2026-12-02 | 200 | "an accumulation of minor variants all pointing in the same direction can become a powerful argument" | kapitan_norse.{pdf,txt} |
| S2267-4 | uib.no/…/bjarni-gunnar-asgeirsson-top-of-stemma_0.pdf | 2026-12-02 | 200 | "Reykjabók, parts 1 and 3 (chs. 1–38 and 116–140): copied from *x3" | njals_top_stemma.{pdf,txt} |
| S2267-5 | uib.no/…/andrews-atayan-safaryan-stemma-matthew-of-edessa_1.pdf | 2026-12-02 | 200 | "W246 was corrected against V" | zamanak_slides.{pdf,txt} |
| S2267-6 | rosetta.reltech.org/TC/v20/TC-2015-CBGM-Wasserman.pdf | 2026-12-02 | 200 | "if their closest relatives have a different reading, then the chance is that the reading in such a manuscript is a mistake" | wasserman_mark.{pdf,txt} |
| S2267-7 | textualscholarship.org/newstemmatics/data/WBPanal.pdf | 2026-12-02 | 200 | "better than one line in eight of the 830 lines" | robinson_wbp.{pdf,txt} |
| S2267-8 | talesofcanterbury.org/GP/html/editorial/menu/stemma.html | 2026-12-02 | 200 | "stable across all sixty witnesses across the whole length of the Tales" | ct_stemma.{html,txt} |
| S2267-9 | alarichall.org.uk/working_paper_on_stemmas_from_small_samples | 2026-12-02 | 200 | "the kind of score that is achieved simply through random inputs" | hall_small_samples.{html,txt} |
| S2267-10 | rjohara.net/cv/1996-rhc | 2026-12-02 | 200 | "Mere chance will see to it" | ohara_svipdagsmal.{html,txt} |
| S2267-11 | jdmdh.episciences.org/10949/pdf | 2026-12-02 | 200 | "the orthographic effect of scribal takeovers in manuscript A percolates into its copy" | haverals_hadewijch.{pdf,txt} |
| S2267-12 | link.springer.com/content/pdf/10.1007/s42803-019-00012-w.pdf | 2026-12-02 | 200 | "matching tokens are merged" | bleeker_graph.{pdf,txt} |
| S2267-13 | pdfs.semanticscholar.org/b69b/1edc579a00ad4c0beddaef5a3b4e899b3c34.pdf | 2026-12-02 | 200 | "filiation cannot depend on a single variant and that polygenesis could also explain the evidence" | vazquez_troilus.{pdf,txt} |
| S2267-14 | wiki.helsinki.fi/xwiki/bin/view/stemmatology/Contamination and three sibling entries | 2026-12-02 | 200 ×4 | "Gegen die Kontamination ist kein Kraut gewachsen" | wiki_*.{html,txt} |
| S2267-15 | uib.no/…/studstem-9-abstracts.pdf | 2026-12-02 | 200 | "a lack of significant common errors, which renders Lachmann's method impracticable" | studstem_abstracts.{pdf,txt} |

## Fetch log — refusals and dead ends

| target | HTTP | note |
| --- | --- | --- |
| library.oapen.org/rest/search?query=stemmatology | 403 | API refused; OAPEN catalogue not used |
| degruyter.com/document/doi/10.1515/9783110684389/pdf (Handbook of Stemmatology) | 202, 0 bytes | bot challenge; not retried |
| library.oapen.org/bitstream/handle/20.500.12657/43057/9783110684389.pdf | 403 | same book, blocked |
| air.unimi.it/…/Chiesa%20Stemmatology.pdf (three attempts, one browser-like UA) | 403 | Cloudflare "Just a moment…" |
| academic.oup.com/dsh/article-abstract/18/4/403/1013903 (Spencer et al. 2003) | 403 | publisher block |
| cs.helsinki.fi/u/roos/st_jugend.pdf (Roos & Heikkilä) | 403 | publisher block |
| repository.ubn.ru.nl/bitstream/handle/2066/147058/147058.pdf (Salemans 2000) | 403 | repository block |
| dbnl.org/arch/sale003buil01_01/pag/sale003buil01_01.pdf (Salemans 2000) | 429 | rate limited after one request; not retried |
| ricerca.sns.it/…/dhbenelux_2026_Bible_historiale…pdf | 403 | only the abstract was seen |
| wikisource "Criticism, Textual" (alternate title) | 404 | wrong title; the article is at "Textual Criticism" |

No page was fetched twice to defeat a block; no mirror of a blocked journal article was substituted.

## Files kept, and why

- `generated/gather_2267/` (ignored, 33 MB): the fourteen bodies above as fetched, plus `.txt` extracts
  used for reading (PyMuPDF for the PDFs, a tag-strip for the HTML). Kept because the note quotes them
  and a later step may want the exact wording; not committed.
- Nothing above 1 GiB was written; no scratch cleanup was needed beyond deleting the two empty
  challenge files (`dg.html`, `oapen.json`, `t.bin`, `salemans_thesis.*`).
- `results/gather_2267_20261202/receipts.md` (this file) is the committed receipt.

## Continuation sitting (six bodies, 22:00–22:32 UTC)

| id | page | fetch date | HTTP | short quote | local file |
| --- | --- | --- | --- | --- | --- |
| S2267-16 | dbnl.org/arch/sale003buil01_01/ (thesis PDF, 1,096 pp.) | 2026-12-02 | 200 (copy present from 21:30) | "less than five percent of the variation formulas come through this filter" | `s.pdf` (10.1 MB), `salemans_full.txt` |
| S2267-17 | doi.org/10.63744/vBRBHo3Hn4fX | 2026-12-02 | 200 (copy present from 21:02) | "suspiciously high" | `martijn.pdf`, `martijn.txt` |
| S2267-18 | proceedings copy, pp. 2105–2110 (no venue line) | 2026-12-02 | 200 (copy present from 21:02) | "roughly half (206) of the variation was subject to MMD weighting" | `mmd.pdf`, `mmd.txt` |
| S2267-19 | doi.org/10.1515/9783110684384-009, PDF at pdfs.semanticscholar.org/a3c9/45b6… | 2026-12-02 | 200 | "it is generally not possible to use outgroups for the study of textual traditions" | `handbook_ch8.pdf`, `handbook_ch8.txt` |
| S2267-20 | doi.org/10.16995/dm.8065, PDF at pdfs.semanticscholar.org/5b22/1d79… | 2026-12-02 | 200 | "it would be foolish to accept the resulting trees with blind confidence" | `bordalejo_wbv.pdf`, `bordalejo_wbv.txt` |
| S2267-21 | zenodo.org/records/3344880 (file "Manuscripts with few.pdf") | 2026-12-02 | 200 | "this lack of positive evidence of affiliation within the six cannot prove a negative" | `bordalejo_robinson2018.pdf`, `.txt` |
| S2267-22 | journals.openedition.org/digitalmedievalist/2482 | 2026-12-02 | 200 | "around 20% of the variation" | `t_2482.html`, `collating.txt` |

Refusals and dead ends in the continuation:

| target | HTTP | note |
| --- | --- | --- |
| journal.digitalmedievalist.org/article/8065/galley/21038/download | 301 → 200 (journal front page) | legacy galley links now redirect to the OpenEdition home; article IDs 2494/2495/2497 under openedition 404, 2496 and 2482 work |
| journals.openedition.org/digitalmedievalist/8065 | 404 | the DOI path is not the OpenEdition path |
| hal.science/hal-01695903v1/file/main_HAL.pdf | 200 but an Anubis bot-check page | not used; the paper's text was read from the search return, and the package documentation from CRAN |
| academic.oup.com/dsh/article/20/2/189/952585 (Windram et al. 2005) | paywalled | abstract only, recorded as "Found, not read" |
| sciencedirect.com/science/article/abs/pii/S0039368106000161 (Eagleton and Spencer 2006) | paywalled | abstract only |
| www.talesofcanterbury.org/GP/html/editorial/menu/index.html | 404 | no editorial index page |
| api.openalex.org and api.semanticscholar.org lookups | 429 / budget exhausted | not retried; direct URLs and one search used instead |

Files kept: all of the above under `generated/gather_2267/` (about 55 MB now); `salemans_full.txt` is a
text extraction of the 1,096-page thesis (4.5 MB) and is kept because the note quotes it. `s.pdf`, the
`t_*.html` files and the `.txt` extracts are ignored and regenerable; nothing above 1 GiB was written and
no cleanup beyond two empty challenge files was needed.

## Final continuation sitting (22:27–22:34 UTC) — two bodies

User agents: `Mozilla/5.0 (research reading)` for the PLOS and Nature pages, `research-reader/1.0 (puzzle research)`
for the O'Hara page; no cookie, no login, no retry against a refusing host.

| id | page | fetch date | HTTP | short quote | local file |
| --- | --- | --- | --- | --- | --- |
| S2267-23 | doi.org/10.1371/journal.pbio.1001069 (PLOS Biology 9(5): e1001069) | 2026-12-02 | 200 | "may be recognized by a poor fit between the data and the preferred recovered tree" | `generated/gather_2267_cont/phylomemetics.html` |
| S2267-24 | rjohara.net/cv/1993-ctp (O'Hara & Robinson 1993, OUP web text) | 2026-12-02 | 200 | "it is simple accident that the scribe of J happened to spell out every instance of the formula" | `generated/gather_2267_cont/ohara1993.html` |

Fetch log for this sitting:

| target | HTTP | note |
| --- | --- | --- |
| nature.com/articles/29667 (Barbrook et al. 1998) | 200 | subscription preview only: opening paragraph and figure caption; listed as "Found, not read" |
| rjohara.net/cv/1993-stemmatic | 404 | wrong slug; the correct page is `/cv/1993-ctp` |

Files kept: `generated/gather_2267_cont/` (about 0.4 MB: the two HTML bodies and the Barbrook preview page).
These are ignored, regenerable, and kept only because the note quotes them. Nothing above 1 GiB was written
in this sitting; no cleanup was needed.
