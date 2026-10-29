| Tier | Item | Result | Evidence |
| --- | --- | --- | --- |
| 1 | Independent same-offset census rebuild | DISCREPANCY: 384 identity/hit lists, 327 conflict-positive packets, 2,521 exact map bounds and 2,032 direct events agree; historical six “strict nonoverlap” events include two touches, leaving four positive-gap events in three packets. 36 direct recounts, 2,521 certificates and 12 codec packets pass. | notes/SAME_OFFSET_CHART_CENSUS_REDTEAM_20261029.md |

The independent rebuild confirms the main synthetic conflict and graph counts but corrects the strict-gap count from six events in four packets to four events in three packets. Touching and overlapping maximal windows are selection-dependent, and the seven both-equal TS4 event pairs retain unknown source-copy provenance.
