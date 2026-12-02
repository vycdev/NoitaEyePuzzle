# Receipts — step 2267 (gather: stemmatics, agreement blocks and correction)

Run: lane 3, 2026-12-02. Repository `/Users/vycdev/code/NoitaEyePuzzle-lane3`.
All fetches by a plain UA (`research-reader/1.0 (puzzle research)`); no login, no cookie, no paywall
workaround, no retry loop against a blocking host. Fetched bodies and extracted text live in the ignored
`generated/gather_2267/` (33 MB, not committed) and are not required to reproduce the note.
Fetch window 20:59–21:26 UTC.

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
