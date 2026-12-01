# Step 2233 — rows for the ledger (lane 3, gathering only)

Two-sentence summary for `notes/IDEAS.md`: I read the community export's own acceptance gate
(`solution_spec.txt`), its two statistical-pipeline posts with the 84-entry journal behind them, the 13
practice-cipher payloads and their published solutions, and the three 2025-06 papers, and found that the
gate tests only a nine-random-message round trip (so it cannot distinguish a solution from a lucky decoder),
that the two "verifiable" reports of 2025-06-22 contradict each other and each fails a checkable test, and
that the only practice instance with an independent exact re-encryption is Lymm/Torben's swap cipher at one
to three top-card swaps (2,439/2,439 letters); nothing was run and no readable text appeared.

## Tier 1 rows

| idea | one-line hypothesis | expected observation | test | result | one numerical line |
| --- | --- | --- | --- | --- | --- |
| 2233-1 | The export's acceptance gate is a round-trip test, not a readability test | A key with free per-symbol permutations passes the four-script protocol for any plaintext, so a pass carries no information about the eyes | Read `solution_spec.txt` whole; compare its four scripts with the two 2025-06-22 "solutions" | NOTHING (structural reading) | Gate: 4 scripts, script 1 = "9 random PT messages consisting of random characters"; neither 2025 report ships a re-encryption script |
| 2233-2 | The statistical pipeline's 34.4-billion-seed Tier 1 is not negative coverage | The filter rejects 100% by construction when its threshold sits below the realized noise floor | Read the two `eyestat_*_discord.md` posts; compare threshold 0.0015 with realized floor 0.00416 | NOTHING (already regraded at F2140-2) | 34,359,738,336 seeds, 0 survivors, 2.77× margin, author's own caveat "signal could sit in the 0.001 – 0.005 territory" |
| 2233-3 | The journal's two self-corrections show its own numbers are not stable enough to quote singly | Prose/evidence mismatches and a 40× spectral-gap error exist inside the same document set | Read entries 100, 101, 023, 052, 094 | NOTHING (documentation) | 023: `CT sequences identical: False` ×5 vs prose "identical"; 052→100: gap 2.4e-07 → 9.80e-06, adjacent-K 181/187 positions |
| 2233-4 | The practice corpus contains no solved instance resembling the eyes | Every solved practice had a crib, ≤12 CT symbols or parallel ciphertexts | Tabulate 14 instances from threads and payloads | NOTHING (gathering) | 4 solved end-to-end + 1 verified at ns=1/2/3; 6 unsolved; 0 with 83 symbols and no anchor |
| 2233-5 | The blind branch channel is dead at k≥2 in this cipher family | Any hypothesis scores zero branch violations without plaintext, so the channel carries no bits | Read `2-swap.md` theorem and its two-arm table | NOTHING (theorem, not run here) | Hypothesis "cancels exactly"; oracle arm 2–8/24 far swaps and 0/8 messages; blind ≤3/24 and 0/8 |
| 2233-6 | The two 2025-06-22 "verifiable" reports fail checkable tests | A quoted hash and a derived crib pattern should both be reproducible offline | Compute CRC-32 of `lumikki`; test the crib against `xx-yy---zzz` | NOTHING (contradiction found) | CRC-32 = 0x5bfc21b9, not 0xacf68674; crib runs TT@2–3, UU@6–7, KKK@18–20, spacings 2 and 10 not 1 and 3 |
| 2233-7 | The Karelian "~96% decoded" pipeline is fitted in-sample | The alphabet is chosen so the fixed difference stream spells Karelian, and the validation criterion is the same corpus | Read the math spec, the results post and the methodology post | NOTHING (method reading) | `pᵢ = cᵢ − cᵢ₋₁` fixed by CT; "76 of 83" mapped but the table sums to 76 → 7 unmapped vs 5 listed; 125 − 83 = 42 not "11 unused" |
| 2233-8 | The corpus's four alphabet-size claims cannot all hold | 19 / 26 / 29 / ~83 answers are mutually exclusive, and the ~83 inference presupposes per-block monoalphabeticity | Compare `CRYPTANALYSIS.md` §13 with the Karelian and English/Finnish reports | NOTHING (contradiction found) | Window IoC 0.0100–0.0119 vs uniform-83 0.012, English 0.067; four incompatible alphabet sizes |

## Continuation sitting (2026-12-01 21:46–22:49Z)

Revised two-sentence summary for `notes/IDEAS.md`: I read the community export's own acceptance gate, its
two statistical-pipeline posts and the 84-entry journal behind them, the 15 practice-cipher payloads,
the three 2025-06 papers, and — in the continuation — the export's March 2026 independent report, its four
browser tools, the 26 MB Lotron negative-results bundle and the July 2026 GAK/divergence sessions; the gate
turns out to test only a nine-random-message round trip (equivalence, not readability), the two "verifiable"
June reports contradict each other and each fails a checkable test, and the one solved instance with an
independent exact re-encryption is the Lymm/Torben swap practice at one to three top-card swaps
(2,439/2,439 letters). The continuation's load-bearing find is the Lotron bundle's own retraction: its
mid-row re-sync "keystone" does not exclude a low-diffusion deck (real 30 is reproduced within ~1σ by
28.2/26.9/25.2/23.4), one 137-symbol crib pins ~59/83 deck cells, the 36–37% anchor ceiling is an
in-sample overfit (held-out 17.7–25.9%), and the 812-anchor target is 41% self-contradictory at isomorph
positions; nothing was run, no readable text appeared, and no glyph was counted.

| idea | one-line hypothesis | expected observation | test | result | one numerical line |
| --- | --- | --- | --- | --- | --- |
| 2233-9 | The export's independent March report overstates its "proofs" | The affine "proof" should compare unrelated quantities; the multiplicative lemma should not imply what it claims | Read the docx report whole; check the three proofs against their premises | NOTHING (documentation; two defects) | Affine "consecutive diffs 30/39/40" are differences between four messages' first symbols (50/80/36/76); the multiplicative lemma is valid but the distance-peak conclusion is a non sequitur |
| 2233-10 | The Lotron bundle's "stateful excluded" keystone is an artefact of the wrong null | A low-diffusion deck should reproduce the real re-sync count, not the independent-bodies null | Read the keystone correction, the GAK validation and the MCMC reports | NOTHING (source's own retraction) | Real 30 vs 5.33 null z=+10.6, but low-diffusion decks give 28.2/26.9/25.2/23.4 (≤1σ) and only 2-swap 19.5 fails; one 137-symbol crib pins 59/83 cells |
| 2233-11 | The community's 36–37% "ceiling" is not a model limit | 80/20 cross-validation should show held-out accuracy falling as the model grows | Read the A83-MCMC and MCMC-multi held-out tables | NOTHING (overfitting shown) | Train 57.0% vs held-out 21.9% (4-swap); 2-swap held-out 25.9%; single-swap modal 20–26% |
| 2233-12 | The constraint set behind the anchor target is partly circular | Most cribs should come from the wheel decode rather than independent structure | Read the 749-crib provenance table and the structural assumptions | NOTHING (provenance count) | 428 `wheel_explicit` + 107 `wheel_merge_inferred` = 535 of 749; 214 catalog; 36/87 isomorph positions contradictory |
| 2233-13 | The community's plaintext alphabet claims cannot all be true | ASCII−32 cannot represent Finnish Ä/Ö, and A83 is contradicted by mixed parity | Read the final report, the constraint assumptions and journal entry 070 | NOTHING (contradictions found) | ASCII 32..114 excludes Ä/Ö (196/214); 12/19 partial perms even, 7/19 odd, "completion all-even 0.0" |
| 2233-14 | A "perfect" crib score does not imply a decode | The April A83 anneal should hit 180/180 on a guessed crib and then decode to nothing | Read `a83_solver.py` header and `a83_output.txt` | NOTHING (self-confirmation) | 180/180 on SNOWWHITE with two free decks + nine free perms; full decode returns empty letter sets at most positions |
| 2233-15 | The sigma-32 alphabet assumption can be tested against the observed prefix | If the first three plaintext characters are `1. `…`9. `, the set of representable characters is fixed | Compare the constraint report's structural assumptions with the final report | NOTHING (documentation) | 27 cells / positions 0–2 = `1. `…`9. `; bodies assumed `&ABC…Z` (m0/m1/m2), `abc…z0-9` + `+%*/#!$.` (m6/m7/m8) |

## Third sitting (2026-12-01 22:53Z–23:0xZ)

Revised two-sentence summary for `notes/IDEAS.md`: I read the community export's own acceptance gate, its
statistical pipeline and the 84-entry journal behind it, the pipeline's executed scan logs, the practice
ciphers and their published solutions, and the three 2025-06 papers. The gate is only a nine-random-message
round-trip test, the practice corpus's one independently re-encrypted solve is a 83-symbol swap cipher with
a crib at one to three top-card swaps, and the pipeline's own K estimators put the plaintext alphabet at
24–34 letters while its final report assumes 83; nothing was run and nothing readable appeared.

| idea | one-line hypothesis | expected observation | test | result | one numerical line |
| --- | --- | --- | --- | --- | --- |
| 2233-16 | The "base = affine step over glyph geometry" prior is closed | A geometry-derived base should score at plant scale (~1,600), not at the overfit plateau | Read the 2026-07-12 geometry session; compare its scores with its own plant and null | NOTHING (family closed by the source) | 384 × 6,806 = 2,613,504 bases, best 159.70 vs plant ~1,600 and overfit 185.43; 13.5% of random bases also pass 266/266 |
| 2233-17 | The plaintext alphabet is letter-scale, not 83 | Three K estimators should converge on 20–40 on 1,027 transitions | Read entries 045 and 047 | NOTHING (documentation; contradicts F2233-33) | birthday 24.1, coupon 30.4, density 33.5, jackknife 18–25, capture-recapture 27–34; all z ≈ −1.0 |
| 2233-18 | The pipeline's zero hits is a filter property, not a near miss | The realised chi² minimum should stay far above the declared threshold | Read `eyestat/scans/queue.log` and one run log | NOTHING (documentation) | 8/8 scans, 17 h 09 m 37 s, 0 hits; threshold 0.0015 vs realised min 0.0047–0.0049 (3.2×) |
