The 1015 runner reproduces all puzzle results, but its strict replay control fails because measured times change the raw output hashes, so no new request was written. The 964 handover verdict is STILL_RUNNING; the 1009 package passes its hash-only readiness check and remains unsubmitted.

|Date/tier/ID|Hypothesis and expected observation|Test|Result and limits|
|---|---|---|---|
|2026-11-05 / Tier1 / 1045-1015runner|The frozen3904-call remainder can be run durably without changing the puzzle search.|24historical replays; wrong-cap refusal;180second kill/resume on512gate-null calls versus512uninterrupted.|FAILED_CONTROL:24/24status/key/text/semantic hashes;0/24raw hashes due measured times;8planted keys;8empty nulls;restart passes;0newEye calls;no request.|
|2026-11-05 / Tier1 / 1045-964handover|Terminal joint-passage search can certify exact synthetic solutions or price its finite UNKNOWNcoverage.|Read-only frozen collector after terminal slot; exact plants and independent nine-body replay required.|STILL_RUNNING; see per-arm counts, costs and fractions in LONGJOB_HANDOVER_20261105.md.|
|2026-11-05 / Tier1 / 1045-1009readiness|The offline Finnish package remains hash-identical and ready for a separate authorized submission.|Hash-only75files/42shards, bundle/dependencies/validation receipts;no execution.|READY=True;2079771packaged calls;not submitted.|

[Report](../LONGJOB_HANDOVER_20261105.md); compact receipts: results/longjob_handover_1045_20261105/. No readable Eye text, new gate credit or family exclusion.
