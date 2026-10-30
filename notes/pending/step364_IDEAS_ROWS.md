# Step 364 pending Tier 1 rows

| Tier | Task | Outcome | Evidence |
|---|---|---|---|
| 1 | F2 partial fixed-action known-text capability, synthetic only | Pilot SAT; three paired plants: 1 unknown 3/3, 2 unknown 0/3, 4 unknown 0/3 at 300 s; capped cases UNKNOWN. | notes/F2_UNKNOWN_ACTION_CAPABILITY_20261030.md; results/f2_unknown_action_capability_20261030/ |
| 1 | Partial-action correctness and replay | 30/30 tiny projected sets, 8/8 fresh toy cases, 4/4 full-size controls, independent replay and closed-receipt rebuild passed; a supplemental fresh toy excess-distance check passed only after main outputs were sealed, violating its prescribed pre-main ordering. | results/f2_unknown_action_capability_20261030/BINDING_TINY.json, FRESH_TOYS.json, BINDING_FULL.json, DISTANCE_TOY.json, VALIDATION.json |

Supplying the shuffle, readers and 26 action tables let the solver fit all three synthetic known-text plants with one unknown action, while none of the six two- and four-action runs finished within five minutes. The missing pre-main toy distance check is a protocol deviation, so the measurements are descriptive and do not establish a fully compliant binding gate or say anything about the Eye messages.
