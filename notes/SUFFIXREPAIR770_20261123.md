# Suffix-driven two-row repair at 770 letters

**EN0 produced no readable pick.** One suffix-driven search certified 200,001 distinct legal EN0 readings in 19.331 awake seconds. Its first matched null also reached 200,001 in 20.218 seconds. Both overflowed the frozen 200,000-reading cap and abstained. The EN0 answer stayed closed, so the run has no plaintext grade. The tracked sealed threshold remains 899 supplied letters. [Pilot seal](../results/suffixrepair770_1664_20261123/PILOT_SEAL.json) · [Pilot gate](../results/suffixrepair770_1664_20261123/STAGE2.json)

The preflight matched 26 direct pins, four source hashes and 87 prefix script pins. The retained 1660 prefix key independently reproduced all 770 supplied letters across the nine resets. Ten tiny cases matched literal enumeration at each of the zero-, one- and two-repair limits, covering 30 reading-set comparisons and 340,510 legal key assignments. These include all six retained 1663 streams, two new cases with both wrong rows absent from the crop, and two with both rows used at crop boundaries. Twenty overflow checks, ten exactly-at-cap checks and ten expired-deadline checks passed. [Preflight](../results/suffixrepair770_1664_20261123/STAGE0.json) · [Tiny checks](../results/suffixrepair770_1664_20261123/TOYS.json)

The search interleaved the nine suffixes and traced each ciphertext glyph from its previous known reader site or its reset position. It opened a row on the first lookup that differed from stock and narrowed its width-four candidate set on later lookups. Crop constraints ruled out incompatible partners up front. At a full reading, the search independently replayed all nine bodies with a legal key. It kept one witness per distinct reading, with unused rows free to remain stock. The committed protocol sent only complete pools to the unchanged 1648 selector and 1652 singleton rule. [Frozen protocol](../results/suffixrepair770_1664_20261123/PROTOCOL.json)

| Input | Verified readings reached | Awake seconds | Crop filter | Suffix search and replay | Decision |
| --- | ---: | ---: | ---: | ---: | --- |
| EN0 | 200,001 | 19.331 | 0.546 s | 15.583 s | Overflow, abstained. No grade. |
| EN0 matched null 0 | 200,001 | 20.218 | 0.551 s | 15.999 s | Overflow, silent. Cost check passed. |
| EN0 matched null 1 | — | — | — | — | Unrun after the pilot failed. |
| EN0 full shuffle and its two matched nulls | — | — | — | — | Unrun. |
| Twelve 1652 trial nulls from FI0, EN1, FI1 and their full shuffles | — | — | — | — | Unrun. The three prior one-row picks were not rechecked. |

The shared crop filter left six compatible pairs among the projected candidates. EN0 explored 323,532 domain branches and discarded 28,692 duplicate full readings before overflow. No pool entered scoring. The null cost extrapolates to 60.653 seconds for three pools that each overflow at the same rate. No fallback was frozen, and no sealed-panel time was projected. [Worker timings](../results/suffixrepair770_1664_20261123/WORKERS.jsonl)

The run started at 05:18:21 UTC with 163 GiB available. The pilot closed at 625.881 measured awake seconds. Logged stages used 49.352 CPU seconds, including 38.141 seconds across the two sequential pilot workers. The 1652 and 1660 generated directories and the 1663 library and streams were preserved. This step kept about 418 MiB of ignored material, including the pinned library, tiny outputs, two capped streams and their requests. All inputs were synthetic practice packets. [Closeout](../results/suffixrepair770_1664_20261123/CLOSEOUT.json) · [Reproduction](../results/suffixrepair770_1664_20261123/REPRODUCE.md)

NEXT: Test whether a shared suffix graph can compute the frozen selector's exact score summaries without materializing all EN0 readings.
