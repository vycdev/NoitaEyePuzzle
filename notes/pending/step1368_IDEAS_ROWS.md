# Step 1368 — Tier 1 pending row

Short random restarts failed to decode either synthetic practice set, while language-guided search recovered the Finnish pilot exactly. The full development result does not pass the three-of-four rule, so no fresh handoff or Eye run is authorized.

|Step|Hypothesis / expected observation|Test|Result|Numerical evidence|
|---|---|---|---|---|
|1368 BLANKSEEDS|Short seeded restarts escape the early wrong-choice subtree and select a >=98% legal text under the frozen rule.|Toy set equality, four round trips, eight ×120 s seeded and 960 s language runs on en0/fi0; unchanged en0 960 s control.|UNCLEAR; dev pass failed|Toy 1 identical physical text for all orders; first default departure depth 85; seeded/en0: no text, 0 accepted; seeded/fi0: best 992/1027, 0 accepted; lm/en0: no text, 0 accepted; lm/fi0: best 1027/1027, 1 accepted; control/en0: no text, 0 accepted; Stage 2 1/4 correct, null 0 accepted. [Report](../BLANKSEEDS_20261117.md).|
