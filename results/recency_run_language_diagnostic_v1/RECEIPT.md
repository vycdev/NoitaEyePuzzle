# Training-prefix run-count diagnostic

The frozen protocol enumerated every contiguous 914-character window of the first 60% of each normalized Kalevala source, split each window into body lengths `[98, 102, 117, 101, 136, 123, 118, 119]`, and counted overlapping `XXX` starts wholly inside bodies. The optimized interval/difference-array scanner matched a literal toy scan across all 24 toy windows and every per-letter count; a deliberately boundary-crossing `AAA` was excluded. See `SOURCE_FREEZE.json` for the pre-scan hashes and `RESULT.json` for complete histograms and letter totals.

| Training source | Prefix characters | 914-character windows | Windows with ≥5 internal `XXX` | Fraction | Maximum |
|---|---:|---:|---:|---:|---:|
| English | 385,815 | 384,902 | 1,198 | 0.00311248 (0.3112%) | 19 |
| Finnish | 271,785 | 270,872 | 0 | 0 | 3 |

The English threshold windows are accounted for by `I` and `X`: all 1,198 contain an `I` triple and 1,154 contain an `X` triple; their aggregate counts within threshold windows are 8,333 `III` starts and 8,948 `XXX` starts. Across all English windows, the most frequent triple starts are `SSS` (26,940), `LLL` (14,368), `III` (13,234), `XXX` (8,980), and `OOO` (3,592). Finnish has no threshold window; its all-window counts are led by `AAA` (31,430), `ÄÄÄ` (5,388), and `YYY` (3,592).

This is a post-hoc descriptive check on sources already used in related model/control work. The windows overlap heavily, so 0.3112% is not a binomial proportion or a language p-value. It does not establish independent plaintext, exclude other languages, or provide independent evidence about the actual representation. The diagnostic read only the pinned public source references plus the two source-definition scripts; it did not inspect target/candidate/truth artifacts.
