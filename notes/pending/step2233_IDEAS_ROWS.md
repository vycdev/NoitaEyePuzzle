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
