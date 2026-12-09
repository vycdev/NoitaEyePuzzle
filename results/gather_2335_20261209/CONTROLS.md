# Step 2335 controls (run before any read, 2026-12-09 02:07–02:11 UTC)

These are the outputs as returned **before** this step wrote any file. A rerun after the note and the pending
rows were written naturally also returns this step's own files; the pre-read run is the control.

## (a)
$ grep -ril "17538" notes/
notes/gather/GATHER_2329.md

## (b)
$ grep -ril "brûlart\|brulart" notes/
notes/gather/GATHER_2329.md

## (c)
$ grep -ril "istruzioni per cifrare\|instructions aux chiffreurs" notes/
(none)

## (e)
$ ls notes/pending/step2335_IDEAS_ROWS.md
No such file or directory

## (d) Author screening before reading (by author, title, shelfmark and domain, not domain alone)

| Author / term | Pre-read hits in `notes/` | Verdict |
| --- | --- | --- |
| Daniel Tant / ARCSI Reims edition | GATHER_2329 (S2329-11) | held; re-read as a held section |
| Somogyi | GATHER_2329 (S2329-4) | held; re-read as a held section |
| Sacco | GATHER_2283, -2289, -2228, -2329 | held (S2329-16); re-read |
| Zanotti | GATHER_2283, -2329, -2257, CHECK_2257 | held (S2329-17); not re-read this step |
| Parisi | GATHER_2329 (S2329-5) | held; re-read the rules page |
| Vito | GATHER_2329 (S2329-6), GATHER_2295 | held; re-read the doubles passage |
| Desenclos | GATHER_2292, -2295, -2329 | named at 2329 as an English-language exclusion; this step found a French 2019 ARCSI summary (S2335 background) and a French 2021 HAL chapter (blocked) |
| Brulart | GATHER_2329 only | the shelfmark and the second-hand rule were named, never opened |
| Pasini | no file | new author; screened, then read (S2335-2) |
| Omont / Auvray catalogue | no file | new body; screened, then read (S2335-3) |

**Post-write rerun.** `grep -ril "17538" notes/` and the same for "brulart" now return `GATHER_2335.md` and
`pending/step2335_IDEAS_ROWS.md` in addition to `GATHER_2329.md`; that is expected and is not a control failure.
