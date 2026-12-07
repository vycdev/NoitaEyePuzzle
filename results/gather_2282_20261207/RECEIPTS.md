# Receipts — step 2282 (lane 3), 2026-12-07

Read-only gathering. No test, script, score, fit or key was run; no Eye input file was opened, hashed,
searched or measured. All downloads are page images, OCR, or open-access PDFs/HTML of printed books and
studies; every URL is in `notes/gather/GATHER_2282.md` (Source table) and repeated below.

## Retrieval commands

    # 1537 Osiander, MDZ/BSB BSB00029465 — manifest, then hOCR and page images
    curl -A "eye-research-gatherer/1.0 (hobby puzzle research)" \
      https://api.digitale-sammlungen.de/iiif/presentation/v2/bsb00029465/manifest -o manifest.json
    curl -A "eye-research-gatherer/1.0 (hobby puzzle research)" \
      https://api.digitale-sammlungen.de/ocr/bsb00029465/<n> -o ocr/p<nnn>.hocr      # n = 1..402
    curl -A "eye-research-gatherer/1.0 (hobby puzzle research)" \
      https://api.digitale-sammlungen.de/iiif/image/v2/bsb00029465_000<nn>/full/1500,/0/default.jpg -o img/p<nn>.jpg

    curl -A "eye-research-gatherer/1.0 (hobby puzzle research)" \
      https://etheses.bham.ac.uk/3329/2/Strickland_12_PhD.pdf -o strickland.pdf          # 4,251,200 B
    curl -A "eye-research-gatherer/1.0 (hobby puzzle research)" \
      https://www.sbl-site.org/wp-content/uploads/2024/11/UsersGuideNestle_Trobisch_SBL.pdf -o sbl_na28.pdf
    curl -A "eye-research-gatherer/1.0 (hobby puzzle research)" \
      http://diglib.hab.de/edoc/ed000218/download/page-608.pdf -o hab608.pdf             # 1 page
    curl -A "eye-research-gatherer/1.0 (hobby puzzle research)" \
      https://virtualreligion.net/primer/osiander.html -o primer_osiander.html

Text extraction from PDFs used `pypdf` (already present in the environment; no install). OCR hOCR was parsed to
lines with a small `html.parser` script (kept only as the sizes below; the script itself is three dozen lines
and is not committed).

## Files kept (SHA-256, bytes)

    ocr/p014.hocr  29679  6b13d18e8e2bbe1fa1a3610ec99b763914f43cadf63809f1a70bb2b7e674e0c2
    ocr/p015.hocr  25243  1205654ca59564df764108ccebeb2eb58f896175653cc9b18ff0b89a24cc6300
    ocr/p018.hocr  43143  ca4d72b77a07560135c4b45216b5495bcb8af2ab6be07c1c1f582e62426b2bdd
    ocr/p019.hocr  23720  fa349f09e5550a8f8b1a08255bf58e5540be89c3f25dd26783b0e8de8705ec6b
    ocr/p032.hocr  39558  93e4ba07b5dcf117d49387a9a614ead297bfde0974b6a0cf63b911bc7d08a486
    ocr/p037.hocr  45149  7c3fdef29824ffdd4257bbf4e2730fa14f04a39672189301818b03d3a3a40ecd
    ocr/p040.hocr  17606  f6191fefdb651ca31858aaca73796e3c1595e6c7e448305210ed48c09d5acf58
    ocr/p050.hocr  39387  30833686b6edefd0cc599994de807307a64144dd9a35f6b4a8580adcd77cb442
    ocr/p051.hocr  34544  9b12d8100e796c52d323a75f1fba2f8f87ebe368462f8a77181f83c7ceabf92a
    ocr/p285.hocr  46797  29bf7fa9131d5c65c7183dd9eb038d5976e3f0e2919dded99bd1b089d0058ffc
    ocr/p290.hocr  55810  ae80b4039671b261635d2fd33167cb4b77e1ee9a3387c34a26f5d86045059701
    ocr/p372.hocr  48262  5de27709261a22047474a8b06328025d69538ffb3cda0bff7316c5677daf6733
    ocr/p385.hocr  57092  f998e2d359ab10f37e069d1dc164cf3adbcf3b4cc9fe367fcdfe8c72635ebe40
    img/p014.jpg  490421  fef8e176c6bd17d989f127a125073656283039f0cc98751171cea9ce4edb318e  # the Canon + table
    img/p015.jpg  502217  37ba9e6d4cbdbcd19b8129c85a995918f5437fc2ecaa13f0f52e07951db232ec  # mnemonic + rules
    img/p019.jpg  411832  74ef1cd0460207795955da30bcd29db26bc146d6c86ffe1aea20323e7f268b7a  # Elenchus book 1
    img/p037.jpg  502057  bf9d0a08121ce38171c3e7b4127d7a27916cd5ab86dd525da3ee9cd29109c12d  # passion synopsis
    img/p040.jpg  389863  8700756ee2030012a39fbd797ab3c7405ec16ad989b8d9739121724adc3e2770  # FINIS, empty column
    img/p051.jpg  494213  7f3362556a03359598fab7bccda3b9ac2bceb058ee16f94f93090baae301babb  # Latin body page
    img/p285.jpg  555795  fe69ff1d08b34218a5bb27dd765d712d2cbeb78ac4c0476e7283adc46e8b5bc1  # three placements
    img/p290.jpg  588591  1573edd6a9ac36e6cbd89d3ac6a948708f712c6cafcc71a2e15a930cf821d4ec  # Greek, margin variants
    sbl_na28.pdf 1210532  db43fcd3f70a6049438cb2d31a23c75f6f287ea024a73228f6eda2ad3f55e081
    strickland.pdf 4251200  4879640c781b34b8b079f8941d905d0483044b6e77826a2520e68f97485b880b
    hab608.pdf    34982  58820f316c0f5cd4e331033b6f4a2a12661fda86e966d5f4688d8f516f0f431d
    combining.pdf 5078980  adcff83ebcbcdb42f5b78f12aa071dd61415b01d70b5e4d82d52fc0b4be5cf63
    primer_osiander.html 8911  6655bdda826d8004f34a5b17c91f018cf5f43800c6f3c9a7abd322d691fd9edc
    ora.html 66151  (ORA landing page, kept only as provenance)

All of the above are kept under the ignored `generated/gather_2282/`. Disk used before pruning: 25 MB; after pruning: 21 MB.

## Deleted after the receipts were written

Full-resolution page JPEGs (`p050_full.jpg`, `p051_full.jpg`, `p285_full.jpg`, `p290.jpg` duplicates), the
crop images used to read single marks, the OCR of the ~330 pages not cited, `praefatio.txt`, the extracted
text dumps of the two large PDFs, the 404 body returned by the WRS course URL, the PRDL 403 body and the API
JSON responses (Crossref, OpenAlex, archive.org, Google Books). None of these is needed by a later step; the
cited pages are kept as hOCR and eight page JPEGs above. Nothing outside `generated/gather_2282/` was
deleted.

## Refusals, dated (UTC)

* 16:53 PRDL author page for Osiander — HTTP 403.
* 16:54 Google Books API `inauthor:Osiander intitle:Harmoniae` — HTTP 429 (shared daily quota).
* 16:55 archive.org advanced search, `creator:(Osiander)` 117 hits — no digitised harmony among the first 40.
* 17:16 WRS course chapter PDF (`Chapter_3-Harmony_Outline_Jesus_Life.pdf`) — HTTP 404.
* 17:17 OpenAlex, `search=Osiander harmony gospels` and the citing-works endpoint — no open study of the
  letter code; den Hollander 2004 already recorded closed by 2279 and not chased again.
* 17:10 MDZ site search for a 1545/1561 Osiander harmony — no results.
* 17:30 e-rara.ch `search?operation=searchRetrieve&query=Osiander+Harmonia` — browser-verification page.
* 17:41 BSB OPAC SRU endpoint (`opacplus.bsb-muenchen.de/metaopac/sru`) — HTTP 404, endpoint moved.
* 17:39 OpenAlex, the Spanish history-of-harmonies article (2008/2009) — no open-access copy (`oa_url` null).

One route did succeed late: an OpenAlex filter for open-access works on gospel combination returned Jacob A.
Rodriguez's 2021 Oxford D.Phil. thesis (5,078,980 B), downloaded from ORA and read for its long abstract and
its chapters 4 and 6 (Tatian's sequencing; Irenaeus's two axes and his list of 27 Lukan pericopes).

## What a later step would read

1. `img/p014.jpg` + `ocr/p014.hocr` — the Canon and the fifteen values (the key itself).
2. `img/p015.jpg` + `ocr/p015.hocr` — the mnemonic, the chapter-key rule, the variant/order rule, the
   small-type rule.
3. `img/p285.jpg`, `img/p290.jpg` — the three placements in use on one page, and the margin field.
4. `img/p040.jpg` — membership by column presence and by empty ruled space.

## Continuation session (17:39–18:05 UTC, 2026-12-07)

Read-only. Four new bodies fetched, none of the first session's sources re-read. Commands (all with the
generic agent string `eye-research-gatherer/1.0 (hobby puzzle research)`):

    curl -L https://ora.ox.ac.uk/objects/uuid:26d745be-6991-458a-9214-9198d2d7ed32/files/sk3569463d \
      -o crawford2017.pdf                       # Coogan, JECS 2017 (ORA filename is the depositor's)
    curl -L https://papiro.unizar.es/ojs/index.php/titivillus/article/download/3102/2769 -o titivilus.pdf
    curl -L https://www.theworkofgod.org/Bible/Asp/SJerome2.htm -o jerome2.html
    curl -L https://epub.ub.uni-muenchen.de/29080/1/Wallraff2013_DOP_CanPsalm.pdf -o wallraff2013.pdf
    curl -L https://archive.org/advancedsearch.php?q=title:(harmoniae evangelicae) ...   # JSON query
    curl -L https://archive.org/download/gerardiioannisvo00voss/gerardiioannisvo00voss_djvu.txt
    curl -L https://archive.org/download/synopsisevangel00griegoog/synopsisevangel00griegoog_djvu.txt

Text extraction: `pypdf` page text for the three PDFs; tags stripped with `html.parser`-free regex for the
Jerome page. Suppressed fontTools warnings on the Wallraff PDF (missing font encodings; text still extracted).

Files kept under ignored `generated/gather_2282/new/` (SHA-256, bytes):

    crawford2017.pdf   292555  97bddc22b0c3d42d0f79aa3bba334fa61970fb300e6fc2fb7b03301e3b3febd4
    coogan2017.txt      69022  f8ac6b941c9c8bab49d0dd20969dcbaa814b54b36b84d71656521ddf4886de28
    titivilus.pdf     1053322  2eef3ec9575a0c25a6c7c10a8649edb9af1a0a5c43a82425e0d50357b74c721d
    titivilus.txt       79648  2da73abed173768c7e37eea94d3e0ac9cb7ce7ae3d1db500816561f9bfb07cd1
    jerome2.html        40405  5ea71ee6d04b42c0640fd4dc54a515b6ea6b09f393ba7d563bc5ad1c48d7b293
    jerome2.txt         31978  7fc2bbea8075c1b2acd2fc6d3fb8713cad0a3339d0987f738120e58f0f891976
    wallraff2013.pdf   970861  0986692dfe59044b2c4d83e35332d91c06b79fba396b54968b38995b129b3f23
    wallraff2013.txt   102130  efec40873b312cc94f65e8344e7ee174a0aaff6e060fde8137a6895fce15d068
    vossius.txt       1086906  296eb43360619b4760464a7ebc73426f38982b27313c5a7e978a7abb92ff8c21
    griesbach.txt     1304560  7d69702124823ee4d9cdacf29c5a26938bf97d0523c0269da8389ff183f71e09

The last two are kept as negatives only: `vossius.txt` (1656 harmony, no letter/column apparatus anywhere in
the text) and `griesbach.txt` (1822 synopsis, OCR unusable — recorded as a refusal). Disk before/after: 96 GiB
free; `generated/gather_2282/` 47 MB → 27 MB. Nothing above 1 GiB existed, so nothing large was deleted.

Queries that returned nothing, recorded in the note: MDZ JSON search 404 (17:41); OpenAlex den Hollander
0 results (17:44); archive.org advanced search for `Synopsis evangeliorum` gave 15 hits, only one pre-1900 and
its OCR is salad (17:52).

## Third entry (17:55–18:02 UTC) — verification only, no new body

    date -u                                    # 17:55:24, 17:55:43, 17:56:19, 17:56:33, 17:57
    curl -sS -m 30 -A "Mozilla/5.0 (research reading; contact none)" \
      -o generated/gather_2282/c3/cyclo.html https://biblicalcyclopedia.com/O/osiander.html
    # 298 B: "301 Moved Permanently" — not followed, recorded as a refusal, file deleted again

The continuation's stop rule (110 minutes after the 16:07:49 start, i.e. 17:57) was reached two minutes after
this entry began, so nothing was read. Checked that the note, these receipts and
`notes/pending/step2282_IDEAS_ROWS.md` agree; the pending rows' "reading stopped at 17:57" is corrected there to
17:52 (the note's figure). Counts unchanged: 10 sources, 36 items, 6 ideas, ~71 minutes of reading.
