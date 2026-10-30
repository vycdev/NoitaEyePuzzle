| Step | Tier | Test | Result | Receipt |
|---|---|---|---|---|
| 418 | 1 | Fresh independent N9 frozen-v4 replication | DOES_NOT_REPLICATE: 6/8 at 98%, both misses NOISE; 0/4 nulls accepted, all completed. Eight legal residual certificates and full input/catalogue reconstruction pass; shared solver and procedural separation only. | [report](../N9_V4_FRESH_INDEPENDENT_REPLICATION_20261030.md) |

Six of eight synthetic packets reached 98%, but both other cases received the shared NOISE diagnostic, so the predeclared replication rule failed. All four nulls completed without an accepted witness, and independent physical and sealed-catalogue replay passed.
