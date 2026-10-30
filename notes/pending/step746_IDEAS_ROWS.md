# Step 746 — lane 3 handoff

The independent instrument recounted all 61,440 saved rows with 0 discrepancies and replication label AGREES_ALL; no readable unknown text appeared. The task conflates the archived 45–95 floor/occupancy corner with the older b/≤66 scalar corner, so both band labels, the detector sensitivity and the class census are explicitly separated for lead review.

|Tier|ID|Idea / scope|Result|Evidence / limits|
|---|---|---|---|---|
|1|746.1|Independent661/644 repeat-map instrument; existing saved cohorts only|AGREES_ALL; 0 discrepancies; all43E physical, 111 slow audits,40 seed blocks|notes/REPEAT_MAP_INSTRUMENT_REDTEAM_20261030.md; exposed-data instrument check, no new evidence|
|1|746.2|Posthoc S2-band split, both explicit corner conventions|Archived: EDGE_HOLDS; inferred scalar/floors: K0_EDGE_LOST|Definition conflict requires lead review; no automatic weights applied; K0 own-null absent644|
|1|746.3|Independent detector minima22..26 on published bodies and512 existing common blocks|DEFINITION_SENSITIVE; broken L=['24', '25', '26']|One authorized raw read, no fit; report-only, no automatic scoreboard change|
|1|746.4|Per-packet class-size census, five arms plus644nulls|Eye mean3.27027/max5 compared with full marginal/corner/E distributions|Exact event and median intervals; empty maps explicit; no causal claim or key-bit reduction|

NEXT: Audit the committed corner-definition lineage and resolve which gate the Context scoreboard intends.
