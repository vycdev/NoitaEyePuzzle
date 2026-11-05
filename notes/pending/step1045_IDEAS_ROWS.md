The 1015 runner reproduces all puzzle results, but its strict replay control fails because measured times change the raw output hashes, so no new request was written. The 964 handover verdict is ALL_CAP; the 1009 package passes its hash-only readiness check and remains unsubmitted.

|Date/tier/ID|Hypothesis and expected observation|Test|Result and limits|
|---|---|---|---|
|2026-11-05 / Tier 1 / 1045-1015runner|The frozen 3,904-call remainder can run durably without changing the puzzle search.|24 historical replays; wrong-cap refusal; 180-second kill/resume on 512 gate-null calls versus 512 uninterrupted calls.|FAILED_CONTROL: 24/24 status/key/text/deterministic hashes match; 0/24 raw hashes match because measured times differ; 8 planted keys; 8 empty nulls; restart passes; no new Eye call or request.|
|2026-11-05 / Tier 1 / 1045-964handover|The terminal joint passage search can certify exact synthetic solutions or price finite UNKNOWN coverage.|Read-only frozen collector after terminal status; exact planted text and independent nine-body replay required.|ALL_CAP; 302 completed calls, zero keys; per-arm counts, costs and root fractions are in LONGJOB_HANDOVER_20261105.md.|
|2026-11-05 / Tier 1 / 1045-1009readiness|The offline Finnish package remains hash-identical and ready for separate submission direction.|Hash-only checks of 75 files and 42 shards, bundle, dependencies and validation receipts; no execution.|READY = True; 2,079,771 packaged calls; not submitted.|

[Report](../LONGJOB_HANDOVER_20261105.md); compact receipts: results/longjob_handover_1045_20261105/. No readable Eye text, new gate credit or family exclusion.
