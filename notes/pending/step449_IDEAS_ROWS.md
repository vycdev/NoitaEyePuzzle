Step449 reproduced the frozen WF00, WF11 and K0 pilot packets and scores exactly on all eight historical groups, including physical decode and no-double controls. A malformed SHRINK rehearsal fixture returned EYE_CONSISTENT, triggering the mandatory FAILED_CONTROL stop before any WF-D or fresh main group was generated.

|Tier1 hypothesis|Test and result|
|---|---|
|WF449-R: frozen WF pilot replay|PASS:24 original and24 null packets/scores byte-identical;24,648 physical characters, zero doubles. Historical replay only.|
|WF449-C: near-corner confirmation with distinct-action control|FAILED_CONTROL in Stage0: E8 median.35 paired with interval[.18,.28] in the SHRINK fixture; the earlier EYE_CONSISTENT branch fires. All fresh stages gate-forbidden; no new cipher evidence or recovery credit. [Report](../WF_CORNER_CONFIRMATION_20261030.md).|
