# Step 339 sealed pre-comparison observations

Verdict: INCOMPLETE. The interval and spectrum statistics script was written after the main exporter began, violating the requested freeze of all code. The sealed exporter and counters were unchanged; no result is credited as a fully frozen replication. No Eye data or readable Eye plaintext was sought.

Each row is 2,000 matched pairs, 1,000 per language. Mask, any13 and return13 are distinct events; all k0 spectra are empty.

| Reader | Cell | Mask | Any13 | Return13 |
|---|---|---:|---:|---:|
| LF4 | k0 | 0 | 2000 | 0 |
| LF4 | k1 | 0 | 943 | 13 |
| LF4 | k2 | 0 | 440 | 3 |
| LF4 | k3 | 0 | 190 | 0 |
| LF4 | k4 | 0 | 83 | 0 |
| LF4 | fixed2 | 0 | 0 | 0 |
| LF4 | free_text | 0 | 0 | 0 |
| LF3 | k0 | 0 | 2000 | 0 |
| LF3 | k1 | 0 | 950 | 20 |
| LF3 | k2 | 0 | 441 | 4 |
| LF3 | k3 | 0 | 190 | 0 |
| LF3 | k4 | 0 | 83 | 0 |
| LF3 | fixed2 | 0 | 1 | 1 |
| LF3 | free_text | 0 | 0 | 0 |
| K0 | k0 | 0 | 2000 | 0 |
| K0 | k1 | 0 | 951 | 21 |
| K0 | k2 | 0 | 449 | 12 |
| K0 | k3 | 0 | 192 | 2 |
| K0 | k4 | 0 | 83 | 0 |
| K0 | fixed2 | 0 | 0 | 0 |
| K0 | free_text | 0 | 0 | 0 |

LF4 k2 any13: 440/2,000, balanced-mean conservative 95% interval [0.191228, 0.250878]. All cells have zero exact masks; the corresponding balanced conservative 95% upper bound is 0.00437244. This is weaker than the earlier 20,000-pair zero-count resolution. Full per-language tables, spectra and intervals are in MAIN_TABLE.json and INTERVALS.json.

Pilot: 128 matched replicates and 2,688 pairs; 1,000 stratified bootstrap trials, estimated power 1.000 for the predeclared LF4–LF3 length-4 contrast, 37 zero paired differences; the paired-sign null uses a normal approximation, not exact randomization. k0 passed. All 42,000 main pairs were independently decoded and re-emitted by an inverse-location representation; the clean stream and tables rebuilt byte for byte. Factory code is shared in both engine representations. Artificial carriers are counter controls, not physical rare-event power.
