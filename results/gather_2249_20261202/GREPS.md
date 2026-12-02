# Step 2249 duplicate-check greps

Run 2026-12-02 08:21 UTC from the repository root, case-insensitive, over notes/IDEAS.md,
notes/EYE_FACTS.md, notes/DEV_STATEMENTS.md and the 117 earlier notes/gather/*.md (this note excluded).

| term | files |
| --- | ---: |
| `sinkov` | 9 |
| `ganesan` | 1 |
| `cavnar` | 0 |
| `trenkle` | 0 |
| `vatanen` | 0 |
| `jauhiainen` | 0 |
| `elworthy` | 0 |
| `jurafsky` | 0 |
| `perplexity` | 1 |
| `language identification` | 1 |
| `index of coincidence` | 7 |
| `word salad` | 2 |
| `readability` | 8 |
| `chi-square` | 10 |
| `kullback` | 8 |
| `nuhn` | 6 |
| `baldwin` | 1 |
| `botha` | 0 |
| `sibun` | 0 |
| `savi-naini` | 0 |
| `forsyth` | 0 |

Zero-hit terms: `cavnar`, `trenkle`, `vatanen`, `jauhiainen`, `elworthy`, `jurafsky`, `botha`, `sibun`, `savi-naini`, `forsyth`.
`baldwin` hits are Baldwin and Sherman (S2158-33 and the 1990 Decipher article), not Baldwin and Lui.
`perplexity` hits once, in a ciphertext-scoring note (GATHER_2151, Aldarrab's Borg figure); it is not a language-model evaluation.
`sinkov` appears in nine earlier notes and in every case records an access failure, not a reading.

## Where the duplicate bodies are credited

* **S2214-14** — GATHER_2214.md
* **S2214-15** — GATHER_2214.md
* **S2158-32** — GATHER_2158.md
* **S2136-17** — GATHER_2136.md
* **S2151-1** — GATHER_2151.md, GATHER_2158.md, GATHER_2206.md, GATHER_2228.md, GATHER_2244.md
* **S2151-3** — GATHER_2151.md
* **S2151-4** — GATHER_2151.md
* **S2132-30** — GATHER_2132.md, GATHER_2136.md, GATHER_2141.md, GATHER_2206.md, GATHER_2244.md
* **S2132-39** — GATHER_2132.md, GATHER_2151.md
* **S2151-5** — GATHER_2151.md, GATHER_2158.md

Method: a duplicate was accepted only when the same body (author, title, year) was found; a shared
technical term such as `index of coincidence` was not treated as coverage of Friedman's paper.

## Continuation-session greps (08:34–09:05 UTC, same roots)

| term | notes/gather files | notes/ files (excluding gather) |
| --- | ---: | ---: |
| `Dunning` | 0 | 0 |
| `van der Goot` | 0 | 0 |
| `Gaskell` | 0 | 0 |
| `Lindemann` | 1 (S2137-13) | 0 |
| `Voynich` | 3 | 1 |
| `285 languages` | 1 (this note) | 0 |
| `Hughes` | 0 | 0 |
| `HeLI` | 0 | 0 |
| `Botha` | 1 | 1 |
| `Sibun` | 1 (this note's Found-not-read) | 1 |

`Sibun` and `Botha` hits outside this note are the same one-line citations of the *further reading* rows in
earlier gather notes, not readings. `Lindemann`/`Voynich` hits are S2137-12 (Reddy–Knight) and S2137-13
(Lindemann–Bowern), both already credited; §4.2 of the latter is quoted in prose and not counted.

## Access failures re-checked (continuation)

| body | check | result |
| --- | --- | --- |
| Sinkov, *Elementary Cryptanalysis* | archive.org advancedsearch for `title:(elementary cryptanalysis)` | 5 hits; the three real ones are `access-restricted-item: true` (`elementarycrypta0000unse`, `elementarycrypta0000hele`, `bwb_Y0-EHD-966`) |
| Beker–Piper, *Cipher Systems* | archive.org advancedsearch for `title:(cipher systems)` | `ciphersystems0000unse` is `access-restricted-item: true`; no other edition present |
| Sibun–Reynar 1996 | CiteSeerX `10.1.1.52.4524` document endpoint; Wayback availability API | HTML shell only; `{"archived_snapshots": {}}` — never archived |
| Dunning 1994 memo | CiteSeerX and Semantic Scholar PDF endpoints | empty object / 0 bytes at both |
| Botha–Barnard 2012 | `repository.up.ac.za` simple-search | no record returned |
| Ganesan–Sherman TR CS-93-03 | `mdsoar.org` DSpace REST discover | 404 (Angular SPA only); not found |
