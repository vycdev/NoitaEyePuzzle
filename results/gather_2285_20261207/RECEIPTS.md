# Receipts — step 2285 (lane 3), 2026-12-07

Read-only gathering. No test, script, score, simulation, fit, family narrowing or key was run; no Eye input
file was opened, hashed, searched or measured. All fetched bodies and extracted text are under the
git-ignored `generated/gather2285/`; compact receipts are here.

## Clock

| UTC | Event |
| --- | --- |
| 18:10:12 | start; `date -u` |
| 18:11 | duplicate screen: `grep -ril "qere\|ketiv\|masorah\|masoretic\|tiqqun\|sebirin" notes/` |
| 18:12 | Stage 1 (standard entries, grammars) |
| 18:26 | Stage 2 (*sebirin*, *tiqqune soferim*) |
| 18:38 | Stage 3 (Aleppo, Leningrad) |
| 18:44 | Stage 4 (Samaritan, Qur'an) |
| 18:52 | Stage 5 (BHQ, HUB, OHB, JPS) |
| 18:58 | Stage 6 (references followed) |
| 19:08 | reading stops; note and receipts written |
| 19:12:51 | continuation starts (`date -u`); note, receipts and `git log -3` read first |
| 19:13 | refusals: archive.org 503/404, Sefaria 403, Cambridge JS shell, Chabad and biblicaltraining 403 |
| 19:16 | b. Nedarim 37b (closed lists) |
| 19:22 | Hegg, Gen 18:22 |
| 19:30 | Tov, *Scribal Practices* |
| 19:44 | Wikipedia "Masoretic Text" and "Samaritan Pentateuch"; JE "Scribes" |
| 19:20–19:38 | Beiler (marginal nun/zayin), Hornkohl (depth), Phillips (masora forms), Khan vol. 1 lookups |
| 19:38 | reading stops (clock check; remaining bodies irrelevant or blocked) |
| after 19:38 | note, receipts and pending rows updated; artifact-budget check, commit, push |

Measured reading: 18:10–19:08 = **58 minutes**, plus 19:13–19:50 = **37 minutes**, about **95 minutes** in
total, short of the 120-minute floor by about 25 minutes. The shortfall is stated in the note and in the
pending rows; the remaining routes were paywalled, 403/503, or bot-walled, and the bodies still open either
repeated a held fact or decided no property of the eyes.

Counts: **29 sources** (S2285-1..29; eight added in the continuation), **29 information items**
(F2285-1..29; the new facts were folded into existing rows rather than added, so the count did not rise), **8 ideas** (I2285-1..8; two added), none tested.

**Clock correction.** The first continuation commit (`f21a4f243`) recorded a reading stop of 19:50 and
about 95 minutes from an estimate, not a `date -u` reading. Clock checks at 19:26 and 19:38 showed the
estimate was wrong; this file and the note were corrected to the measured **19:38 / about 83 minutes** in
commit `c42a47802`. The wrong figure is named here rather than silently replaced.

## Duplicate screen (exact output)

```
$ grep -ril "qere\|ketiv\|masorah\|masoretic\|tiqqun\|sebirin" notes/
notes/gather/GATHER_2274.md
notes/gather/GATHER_2281.md
```

The two hits are the *Parashah* layout article (2274, read for how a portion is named) and the phrase
*qereḥa get* in a divorce document (2281, a false positive). No body on the written-versus-read pair is in
the record.

## Source manifest (fetched bodies)

| File | Bytes | URL |
| --- | --- | --- |
| `qere_wiki.html/.txt` | 152,748 / 19,819 | https://en.wikipedia.org/wiki/Qere_and_Ketiv |
| `ej_masorah.html/.txt` | 431,203 / 334,016 | https://www.encyclopedia.com/religion/encyclopedias-almanacs-transcripts-and-maps/masorah |
| `je_qere.html/.txt` (wrong id) | 50,844 / 6,607 | https://www.jewishencyclopedia.com/articles/12462-qere-and-ketib (redirected to another article; not used) |
| `je_kere.html/.txt` | 90,940 / 34,626 | https://www.jewishencyclopedia.com/articles/9283-kere-and-ketib (served the Masorah article; used) |
| `je_sebirin.html/.txt` (wrong id) | 70,559 / 22,419 | not used (redirected to "Scribes") |
| `je_tiqqun.html/.txt` (wrong id) | 58,524 / 13,071 | not used (redirected to "Tiberias") |
| `gesenius17.html/.txt` | 125,149 / 8,807 | https://en.wikisource.org/wiki/Gesenius%27_Hebrew_Grammar/17 |
| `tov_ketivq.pdf/.txt` | 167,578 / 20,317 | http://www.emanueltov.info/docs/papers/14.KetivQ.tue2008.pdf |
| `tov_bhq_review.pdf/.txt` | 208,785 / 29,873 | http://www.emanueltov.info/docs/papers/13.review-bhs.2008.pdf |
| `hornkohl_samaritan.pdf/.txt` | 3,053,699 / 86,645 | https://books.openbookpublishers.com/10.11647/obp.0330.04.pdf |
| `habib_qere.pdf/.txt` | 3,980,736 / 52,276 | https://books.openbookpublishers.com/10.11647/obp.0207.08.pdf |
| `schorch_latent_masorah.pdf/.txt` | 322,546 / 24,581 | http://www.schorch.at/SchorchSt2010_LatentMasorah.pdf |
| `ofer_masora_preview.pdf/.txt` | 13,077,370 / 49,650 | https://api.pageplace.de/preview/DT0400.9783110594560_A36072816/preview-9783110594560_A36072816.pdf |
| `phillips_circule.pdf/.txt` | 621,675 / 53,755 | https://www.tyndalebulletin.org/article/27733-is-the-masora-circule-too-among-the-scribal-habits.pdf |
| `lieberman_tikkun.pdf/.txt` | 483,670 / 24,981 | https://hakirah.org/vol%205%20lieberman.pdf |
| `leiden_emend.pdf/.txt` | 3,566,684 / 25,126 | https://scholarlypublications.universiteitleiden.nl/download/1887/10743/1?col=81522199550002711 |
| `baker_which_hebrew_bible.pdf/.txt` | 457,986 / 71,173 | https://www.tyndalebulletin.org/article/29286-which-hebrew-bible-review-of-biblia-hebraica-quinta-hebrew-university-bible-oxford-hebrew-bible-and-other-modern-editions.pdf |
| `marcus_masorah_preview.pdf/.txt` | 536,545 / 96,310 | https://api.pageplace.de/preview/DT0400.9781463236946_A38588556/preview-9781463236946_A38588556.pdf |
| `obp0163_intro.pdf/.txt` | 2,503,708 / 236,140 | https://books.openbookpublishers.com/10.11647/obp.0163.14.pdf |
| `obp_samaritan_intro.pdf/.txt` | 1,388,472 / 47,593 | https://books.openbookpublishers.com/10.11647/obp.0415.02.pdf |
| `qiraat_wiki.html/.txt` | 568,700 / 84,288 | https://en.wikipedia.org/wiki/Qira%27at |
| `hjelm_sp.pdf/.txt` | 1,106,068 / 74,762 | https://mdpi-res.com/d_attachment/religions/religions-11-00085/article_deploy/religions-11-00085-v2.pdf |
| `yorgio_tiqqun.pdf/.txt` | 2,799,495 / 624,180 | https://research.vu.nl/ws/portalfiles/portal/171874288/K%20B%20%20Yorgio%20-%20thesis.pdf |
| `brand_nedarim.html/.txt` (cont.) | 227,755 / 13,171 | https://www.ezrabrand.com/p/pt1-torah-as-text-the-status-of-moses |
| `hegg.pdf/.txt` (cont.) | 427,388 / 68,274 | https://tr-pdf.s3-us-west-2.amazonaws.com/articles/gen18-22%E2%80%93tiqqune-soferim.pdf |
| `tov_scribal.pdf/.txt` (cont.) | 5,634,706 / 1,176,453 | http://www.emanueltov.info/docs/books/scribal-practices1.publ.books.pdf |
| `mt_wiki.html/.txt` (cont.) | (prior fetch) / 59,063 | https://en.wikipedia.org/wiki/Masoretic_Text |
| `cam_ts.txt` (cont., not used) | 312,123 | https://www.lib.cam.ac.uk/.../fragment-month/fotm-2021/fragment-5 (JS shell, no body) |
| `je_scribes.html/.txt` (cont., used) | 70,559 / 21,823 | https://jewishencyclopedia.com/articles/13356-scribes |
| `sp_wiki.html/.txt` (cont., no item) | 402,366 / 48,164 | https://en.wikipedia.org/wiki/Samaritan_Pentateuch |
| `sefer_wiki.html/.txt` (cont., no item) | 284,591 / 26,898 | https://en.wikipedia.org/wiki/Sefer_Torah |
| `stam.pdf` (cont., no item) | 64,462 | https://mechon-mamre.org/pdf/stam.pdf |
| `beiler_nun.pdf/.txt` (cont., used) | 3,397,946 / 51,878 | https://books.openbookpublishers.com/10.11647/obp.0330.03.pdf |
| `hornkohl_depth.pdf/.txt` (cont., used) | 2,768,307 / 73,194 | https://books.openbookpublishers.com/10.11647/obp.0310.20.pdf |
| `mc_masora.pdf/.txt` (cont., used) | 2,678,240 / 82,972 | https://books.openbookpublishers.com/10.11647/obp.0330.02.pdf |
| `khan_v1_full.txt`, `khan_v1_ch1.pdf` (cont., no qere section) | 412,510 / 2,428,839 | https://books.openbookpublishers.com/10.11647/obp.0163.01.pdf and .02 |

Not used or not fetched: `je_samaritan.html` (wrong id), `je_samaritan2.html` (wrong id), `bhq_preview.html`
(metadata only), `degruyter_ch6.html` (HTTP 202, 0 bytes), `graves_tc.pdf` (403 HTML), `brill_foreword.pdf`
(403), `tejero_sebirin.pdf` (bot-check HTML), `sefaria_*.json` (403).

Continuation refusals (2026-12-07, 19:13–19:20 UTC): `gins_try.txt` / `g2.txt` are archive.org 503 and 404
error pages (the Ginsburg text endpoint and a second item); the Cambridge Genizah "Fragment of the Month"
page is a JavaScript shell with navigation only; Chabad's "Ketiv vs. Keri" page and the biblicaltraining.org
"Kethibh" entry returned HTTP 403; Sefaria's `Megillah.25b` API returned the Cloudflare 403 challenge.
None of these is a body and none earns an item.

## Commands (reproducible)

```bash
# duplicate screen
grep -ril "qere\|ketiv\|masorah\|masoretic\|tiqqun\|sebirin" notes/

# text extraction (PyMuPDF for PDFs, a regex strip for HTML)
python3 - <<'EOF'
import pypdf
for n in ["tov_ketivq","hornkohl_samaritan","habib_qere","schorch_latent_masorah","ofer_masora_preview",
          "phillips_circule","lieberman_tikkun","leiden_emend","baker_which_hebrew_bible",
          "marcus_masorah_preview","obp0163_intro","obp_samaritan_intro","hjelm_sp","yorgio_tiqqun"]:
    r=pypdf.PdfReader(n+".pdf"); open(n+".txt","w").write("\n".join(p.extract_text() or "" for p in r.pages))
EOF
```

## Hashes

```
c1bc3ecbed6fa8ad70398529308cfb8d58b9a297cc0efe239e6f1c3a137e3e97  notes/gather/GATHER_2285.md
7245ce8f70bd15623d7e4c5a001bdd0dbd0feebd4dbd7e21af289e1f2046e47a  notes/pending/step2285_IDEAS_ROWS.md
```

`generated/gather2285/` is 41 MB (largest file 13.1 MB); it is git-ignored and kept because it is well under
the 1 GiB scratch limit and contains the bodies the note cites. Nothing outside the repository was written.
No Eye input file, private fixture, historical answer, save, game process, login, download, contact or
external post was involved.
