# Step 2253 receipts (lane 1, 2026-12-02)

Reading-only step. Clock from `date -u`; no test, score, fit or measurement was run.

## Clock

| UTC | Event |
| --- | --- |
| 11:00:30 | start |
| 11:01:44 | Stage 1 grep over IDEAS/EYE_FACTS/DEV_STATEMENTS/SHORTLIST/gather |
| 11:03:30 | Stage 2 first bodies (Finnish 1849 etext, muhi, termipankki, KaRuSe) |
| 11:10:00 | Stage 3 SKS Tietävä and heritage pages |
| 11:17:00 | Stage 4 poem eye passages and mythology pages |
| 11:23:00 | Stage 5 wiki.gg part pages via api.php |
| 11:28:00 | Stage 6 Finnish puzzle/cipher bodies |
| 11:30:58 | Sources table written |
| 11:32:12 | Information table written |
| 11:36:40 | Further reading and ledger corrections written |
| 11:41:36 | checkpoint commit pushed |
| 11:45:00-11:57:00 | second sitting: Kanteletar, Piechnik conclusions, runos 6-41 for the gaze formulas |
| 11:37:51 | receipts written (first checkpoint) |

## Split

Approximate: reading 54 minutes (11:03-11:57), writing 26 minutes (tables, corrections, receipts). Short of the
120-minute reading floor by about 66 minutes; stated, not padded.

## Counts

- Sources read and credited: 32 (S2253-1..32).
- Counted information items: 21 (F2253-1..21).
- Ideas: 8 (I2253-1..8), all unrun.
- Bodies already credited and not re-read: S2134-1..-9, S2199-1..-49, S2208-51, S2213-31, S2216-11.

## Inputs and files

All fetches are public, no-login pages saved under the ignored `generated/gather_2253/` (2.5 MB, 62 files).
SHA-256 of the principal bodies:

```
150eb5cb2a8ff6d141db9e8175ac91c0b5521b9df596f945d22801fdcde82aeb  piechnik.pdf
b7d74c8498740093cb258a0311bca23f40b6a5791777726810ed475ace2bb508  muhi_mitta.html
028e1c9a1978f0ce0d6190b7c6e85a8cf986887902f7f1d12049480e21cf5d98  karuse.html
75936a9f741e18ec8d2fb2a0ed3a1b499c385a314754506f9e380f7edcc38764  sks_heritage.html
a42686f905aba96ea787f0aa22c91c3ae209921067d6646e3f1e2a18c30813c2  sks_lonnrotin-matkat.html
80b9fb801e344e39c8579009daa1a7f2c3c912f215940fac2c024193b0f1c71f  sks_valmistuminen.html
49f7e12b8a7139f3bc78f780a186b989965ff526511c24922dea5a838210535c  sks_runo.html
7214b2ae191ff91e735c5ddf69859a1feecab681f54e3dabb87f57e19f59290c  sks_kenen.html
1dadf3cd0aedef41aa222bb442f68fdecb4d33fe59a6e94b073ee6355364e129  avoin45.xml
aa2b24531da1d90916644216f64eadc687f0e261427c3f055ae3bb0d13bdee4b  wiki_kolmi.html
1c82aceb19456a9ff6e0c290a1bb6b557003f384f6134a036d1e588032dd6e9e  parts2.json
```

The Finnish 1849 text and the Crawford translation were read from the committed copies in `data/reference_texts/`
(hashes in `kalevala_manifest.json`); the etext was not modified.

## Deleted

Nothing was deleted: the largest fetch is the 394 KB Piechnik PDF, far below the 1 GiB scratch threshold.
The ignored `generated/gather_2253/` cache is kept so the quotations can be re-checked; it is not committed.
