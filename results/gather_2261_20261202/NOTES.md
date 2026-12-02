# Receipts — step 2261 (lane 3), 2026-12-02

Gathering only. No test, script, score, simulation, fit, family narrowing or key; no Eye input file read, hashed or
searched; no glyph, trigram, window or panel counted or measured. All fetches were public, read-only, with a generic
client string, a few at a time, no login, no account, no post.

- `SOURCES.tsv` — the 78 source rows: URL, fetch date (all 2026-12-02), HTTP status, one short verbatim quote, and the
  saved file under the ignored `generated/gather_2261/`.
- Pages and conversions live in `generated/gather_2261/pages/` (about 28 MiB; not committed). PDFs were converted with
  `pypdf`; HTML with a 30-line local `html2txt.py`. Both helpers are uncommitted scratch under `generated/`.
- Long pages were never printed whole; each was inspected with `grep`/`sed -n` in small windows, per the token budget.

## Refusals and dead routes (dated 2026-12-02)

| route | status | disposition |
| --- | --- | --- |
| `artmuseum.princeton.edu/…/collection-publications-book-sky` and `…/book-sky-xu-bing` | 403 | the same museum brochure text was obtained as a PDF mirror (`dl.icdst.org`, 200) and is cited as S2261-11 |
| `repository.lib.ncsu.edu/bitstream/…/etd.pdf` | bot-detection page | thesis obtained from a 2019 Wayback capture (S2261-5) |
| `www.smithsonianmag.com/smart-news/a-360-page-book…` | 403 | not read; its facts are in S2261-3, -4 and -36 |
| `medium.com/viridisgreen/neural-network-transliteration…` | 403 | not read; its three findings are quoted through S2261-9 |
| `asymptotejournal.com/article.php?cat=Visual&id=24` | 403 | not read (Found, not read) |
| `omniglot.com/writing/tengwar.htm`, `…/klingon.htm` | 404 | not read; S2261-25 and -28 used instead |
| `wired.it/attualita/2013/10/29/codex-seraphinianus/` | 404 | the 2013 Wired quotes read through S2261-3 and S2261-36 |
| `www.math.bas.bg/~iad/serafin.html` | 200 but an unrelated WordPress site now | Derzhanski's note read from a 2016 Wayback capture (S2261-6) |
| `center-for-decipherment.ch/pubs/Maeder 2015__Untersuchung_zur_Donauschrift.pdf` | 200, one-page front matter | book not read; Mäder's findings via S2261-21 |
| `tandfonline.com/doi/abs/10.1080/17586801.2012.683052` | abstract only | Melka & Stanley 2012 recorded as Found, not read |
| `en.wikipedia.org/wiki/Book_from_the_Ground` | 404 | not read |

## Files fetched (counts only)

38 HTML/PDF files were saved. The bodies named in `SOURCES.tsv` are the ones read; the rest are navigation copies of
the same pages (for example `pages/codex_wiki.txt` is the text conversion of `pages/codex_wiki.html`) plus three
scrapped or superseded fetches (`pages/stanley.html` from a scraping site that mixed unrelated documents, `pages/
umn_asemic.txt` before the correct UMN slug, `pages/rohonc.*` dropped as a record duplicate at the Stage 0 screen).

## Continuation sitting (17:26–17:41 UTC, same day)

Fifteen new bodies read, all fetched at 200 with the same generic client string: Cherokee syllabary, Bamum scripts, Vai
syllabary, Pahawh Hmong, N'Ko script, Glozel, asemic.net, Xu Bing "On Square Word Calligraphy", Undeciphered writing
systems, Xu Bing (artist article, background only), Faux Cyrillic, Languages of Art (Goodman summary), Nüshu, Yi scripts, Pollard script. New refusals:
`en.wikipedia.org/wiki/Book_from_the_Ground` 404, `…/Book_from_the_Ground_(Xu_Bing)` 404, `en.wikipedia.org/wiki/
Glozel_tablets` 404, `…/Pseudo-script` 404, `…/Emergent_writing` 404, `mitpress.mit.edu/9780262528191/…` 403;
`en.wikipedia.org/wiki/Notation` served a disambiguation page and was dropped. Files: the twelve `.html` pages above
plus their `.txt` conversions (add `nushu`, `yi`) under `generated/gather_2261/pages/` (`cherokee`, `bamum`, `vai`, `pahawh`, `nko`,
`glozel`, `asemicnet`, `swc`, `undec`, `xubing`, `fauxcyr`, `goodman`). Nothing was deleted: the scratch is 28 MiB, far
below the 1 GiB cleanup trigger.

## Third sitting (17:50–18:02 UTC, same day)

Six new bodies read, all fetched at 200 with the same generic client string, one at a time: Deseret alphabet, Shavian
alphabet, Mandombe script, Quipu, Lorem ipsum, Semasiography (all Wikipedia; saved as `generated/gather_2261/<name>.html`, text
conversions alongside). Charges: Shavian gives a one-sentence design brief (48 letters, 1:1 phonemes) and a
bi-alphabetic published edition; Deseret gives a dated 38-letter phonemic alphabet that was taught, printed and still
failed, plus size-only case; Mandombe gives a fully regular reflection/rotation inventory explicitly *not* forming
phonological classes; quipu gives the semasiographic middle case and non-glyph signifiers; Lorem ipsum gives a documented
garbling of text toward English letter frequency with no meaning. No refusals this sitting. Six information items per
body on average (F2261-175…-200) and six new ideas (I2261-19…-24); no test was run and no eye file was touched.

Reading time for this sitting ≈ 8 minutes (17:51–17:59), writing ≈ 15 minutes; the reading stop was fixed at 18:02 UTC
(110 minutes from 16:12) by the continuation instruction.

## Fourth sitting (18:03–18:23 UTC, same day)

Thirty-two new bodies read, all fetched at 200 with the same generic client string: Adlam script, Balaibalan, Tărtăria
tablets, Dispilio Tablet, Zaum, Lettrism, Hypergraphy, The Adventure of the Dancing Men, The Gold-Bug, Kryptos,
Dorabella cipher, Beale ciphers, Blissymbols, Isotype (picture language), Concrete poetry, Lipogram, Ojibwe writing
systems, Aztec writing, Maya script, Isthmian script, Ol Chiki script, Osmanya script, Warang Citi, Sorang Sompeng
script, Bassa Vah alphabet, Vithkuqi script, Mixtec writing, Kensington Runestone, Kaddare script, Gadabuursi/Borama
script, Medefaidrin, and Xu Bing's "The Destiny of the First Art Rocket" (April 2021), which the xubing.com Artist's
Writings index carries in full.

Refusals and dead routes in this sitting: `en.wikipedia.org/wiki/Book_from_the_Ground` 404 again (and the Chinese
`地书` article is about water calligraphy on pavement, so it was dropped unread); `programmatology.com/pdfs/
cayleyWritingUnderSky.pdf` 404; `en.wikipedia.org/wiki/Pseudo-script` confirmed to have no article; three
`xubing.com/en/database/bookdetails/` pages served navigation only and were not read.

Files: 35 HTML pages saved and converted under `generated/gather_2261/pages/` (plus the three empty navigation
copies); scratch total is about 40 MiB, well under the 1 GiB cleanup trigger, so nothing was deleted.
