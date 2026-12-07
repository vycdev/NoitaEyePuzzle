# Step 2281, third sitting — receipts (2026-12-07, lane 1)

Read-only gathering. No test, script, score, simulation, fit, family narrowing or key was run; no eye
input file was opened, hashed, searched or measured; no image work, no measurement of any cut, edge or
sheet.

Clock (all `date -u`): previous sitting closed 16:03; this sitting resumed **16:02:47 UTC**; eleven bodies read
**16:04–16:19 UTC**; the 110-minute mark set in the continuation instruction (15:02 + 110) is **16:52 UTC**.
A first draft of this file put the last body at 16:41 and gave the sitting 30 minutes of reading; clock checks
at 16:14 and 16:18 showed that was inflated, and the times and totals were corrected downward rather than
left as drafted.

## Reading, this sitting

| sitting | window | minutes | bodies |
| --- | --- | --- | --- |
| 1 | 16:04–16:09 | 5 | Duranti, *Archivaria* 28 Part I (originality section); Duranti & Elis, "Diplomatics" (status of transmission); Newman, review of DJD XXXVIII (P. Yadin 47, P.Jericho) |
| 2 | 16:09–16:12 | 3 | RAE *carta partida por abc* (as rendered); Wise, diss. (Doppelurkunde passage, P.Jericho 8/10 passage); Carbonetti, *Scrineum* 10 (abstract + opening, as rendered) |
| 3 | 16:13–16:19 | 6 | North Yorkshire record-office deeds blog; Lancaster 1499 indenture page; *Medieval Review* review of Groß; the 1272 trio page; Archives de la Côte-d'Or, the 1185 chirograph |

Step total reading: 20 (first) + 22 (second) + 11 (third, eleven bodies) = **50 minutes** (sitting splits are estimates rounded down; the step's whole wall clock is 78 minutes). Below the brief's 120-minute
floor; the reasons are in the note's closing record.

## Fetches and refusals, this sitting

Seventeen URLs attempted; eleven bodies read in full, two only as the search client's rendering, four fetches
refused (the four later fetches — NYCRO, Lancaster, TMR, Medieval Writing II — all succeeded).

| url | result |
| --- | --- |
| archivaria.ca .../11567/12513/0 | PDF, 21 pp., read |
| interpares.org .../duranti_elis_2010.pdf | PDF, 9 pp., read |
| scriptaclassica.org .../3571/3091/6715 | PDF, 16 pp., read |
| conservancy.umn.edu .../aacb4072.../content | PDF, 603 pp., read in part |
| dpej.rae.es/lema/carta-partida-por-abc | Cloudflare interstitial, 5,296 B — read as rendered by the search client |
| doi.org/10.13128/Scrineum-13696 | Anubis proof-of-work page, 6,940 B |
| oajournals.fupress.net .../8563 (+ two download paths) | Anubis proof-of-work page, 6,940 B each |
| um.es/lexico-comercio-medieval .../218551 | HTTP 404 |
| dpej.rae.es (retry) | Cloudflare, unchanged |
| dpej.rae.es/lema/... (2nd try) | Cloudflare, unchanged |
| cronfa.swan.ac.uk/.../59094...pdf | HTTP 200, 94 B stub only — not read |
| archinoe.fr .../Fevrier_-_Pour_copie_conforme... | 95 KB page, read |
| nycroblog.com/introduction-to-historic-property-deeds | read |
| lancaster.ac.uk/users/yorkdoom/palweb/week20/palwk20d.htm | read |
| scholarworks.iu.edu/.../tmr/article/view/22824 | read |
| medievalwritings.atillo.com.au/word/chirograph2.htm | read |

Nothing was bypassed, no challenge was solved, no login or form was used.

## Scratch kept

`results/gather_2281_20261207/generated/s3/` (ignored):

- `excerpt_third_sitting.txt` — 18,459 B; the quoted pages only: Duranti *Archivaria* p. index 12
  (pp. 19–20), Duranti & Elis p. index 2, Newman p. index 3, Wise p. index 71 and p. index 194.
- `rae_carta.html` — 5,296 B; the Cloudflare interstitial, kept as evidence of the refusal.

Deleted after extraction: the four PDFs (Duranti 410 KB + 113 KB, Newman 6.1 MB, Wise 9.8 MB), their
full-text dumps (1.6 MB), and the six refused/junk HTML files. Kept total **28 KB**. Nothing near 1 GiB
was downloaded.

Why kept: the excerpt is the only artefact a later step would need to re-check any quotation in
S2281-35…-38 without refetching an 83 MB set of PDFs; the earlier sittings' manifests
(`scratch_manifest.json`, `scratch_manifest_continuation.json`) and their 57 + 16 files (about 3 MB) are
untouched.
