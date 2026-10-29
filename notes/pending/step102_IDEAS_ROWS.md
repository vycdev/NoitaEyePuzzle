The Eye totals reproduce exactly, and E1/W1/E2 carries the largest descriptive S2 and C6 shares. The binding pilot falsely localises8/16 controls despite7/8 positive naming successes, so the reading is too weak to tell and main Eye comparisons were stopped.

| ID | Tier | Idea/test | Result | Verdict | Receipt |
| --- | --- | --- | --- | --- | --- |
| 102a | 1 | Mechanically frozen message/cluster cuts and authorized total reconciliation | b110.9041095890411, C632.50913242009129, S266/1152; drop only E1/W1 pair48/1120; all pass | arithmetic PASS, no SIGNAL | [Eye cuts](../results/corner_localisation_20261029/EYE_CUTS.json) |
| 102b | 1 | Authenticate and rescore saved finite-m/fresh/C3 plants | 3,840 packets,15 separate cohorts,60/60 exact oracle checks; all cuts computed, no new base plants | PASS controls | [Oracles](../results/corner_localisation_20261029/ORACLES.json) |
| 102c | 1 | Does existential LOCALISED survive selection of corner-like pseudo-Eyes? | 8/16 false positives versus allowed≤2/16 | FAIL; too weak to tell | [Pilot](../results/corner_localisation_20261029/PILOT.json) |
| 102d | 1 | Shuffled sibling-tail positive controls name injected target/cluster | 7/8 naming successes versus required≥6/8; all8 C6 increases,6/8 full LOCALISED decisions | positive control PASS; does not override102c | [Pilot](../results/corner_localisation_20261029/PILOT.json) |
| 102e | 1 | Is Eye corner local or global? | E1/W1/E2 shares29.5/66 returns and20.342465753/32.509132420 C6; main counts/ranks withheld by binding stop | UNKNOWN, neither interpretation promoted | [Report](CORNER_LOCALISATION_20261029.md) |
| 102f | 1 | Fresh direct arithmetic and pin audit | 16 saved plants+cached Eye,14 definitions each, max error3.87245790989e-13; exact S2; frozen pins unchanged | PASS | [Validation](../results/corner_localisation_20261029/VALIDATION.json) |

Implementation correction: the frozen diagnostic prefix field was overwritten by a cohort string; derive it from the unchanged frozen opening matrix using a separately pinned driver. Original protocol/code, statistical definitions, seeds, selection and all existing scores remain unchanged; replayed selection is byte-identical.

NEXT: Calibrate the full cut-localisation rule on saved, corner-selected pseudo-Eyes to control existential false positives before another Eye comparison.
