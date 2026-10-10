# Import status: completed Tier1 result; original raw bytes preserved

Git normalizes these CRLF files to LF. Restoring every LF to CRLF reproduces
the original executed source/receipt bytes. No algorithm or result changed.

| File | Raw SHA-256 | Git LF SHA-256 |
| --- | --- | --- |
| scripts/tier1_keyword_mixed_radix.py | a4670b194578c2e93e0193717844ce96358bb950cd75c548aff92d2f072ea027 | f419f1ce178a9b84577c443a53895e102c295ad916ba695b5fb713bac6e88733 |
| results/tier1_keyword_mixed_radix_20261010/INPUTS.json | 454cd8e0b9ef76be3b857c4ddca42876fea1ac5610943233bfa720f4bfaee418 | e38d024e9aacc0da988e4d85c8d94d7f9a92bff5300b91f0286327bae0accab3 |
| results/tier1_keyword_mixed_radix_20261010/RESULT.json | a9a773249cf8f331b9cffcd63d9a807ac053274ec720c157b18496b4f45eaf6a | 6b09f8d94180cac4c495bcd5be8b96e47587677030cef0b2145a3b97f477aeb8 |
| results/tier1_keyword_mixed_radix_20261010/KEY_TRIAL_ROWS.md | 956ee1533e5a479e2f87527ec67d3d9afd170814116c61824fb52cf0d1e5b7c9 | d3e42cec1b6b599a40cabce27008d1ba60be0fcf0b8d5dc178aa7fc6e9def362 |

Terminology correction: the fixture-checklist shorthand "q0 original numeric
wire replay" means an unsupported channel distance d=0, represented by q=None.
A legal transformed digit q=0 encodes distance1. The explicit formula, fixed
vector [1,41] -> [21,0], fixtures and original numerical results use that rule.

The preparation reader repair occurred before Eye decoding; only the original
eight starter objects supplied trial keys. No later keys were tried.
