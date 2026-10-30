| Tier | Direction | Result | Scope |
|---|---|---|---|
| 1 | Independently rebuild fixed-book English C6 and EW_bc placement | **FAILED_CONTROL**: pilot JSON zero-tie serialization mismatch recurred before repair; no main census or independent rank/deletion result. | 4,096 paired inputs authenticated; 18-block pilot assertions and synthetic harness tests only. [Report](../R63_ENGLISH_OUTLIER_LEVERAGE_REDTEAM_20261030.md). |

The independent check authenticated the paired inputs and exercised the measurement tools, but stopped before the full analysis because its two report writers disagreed on how to serialize a zero tie mass. The later local repair and eight-block seed replay do not turn this stopped run into independent confirmation of the published ranks.
