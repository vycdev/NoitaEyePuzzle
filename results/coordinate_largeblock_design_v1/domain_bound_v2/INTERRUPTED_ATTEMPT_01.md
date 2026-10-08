# Interrupted before controls completed

The frozen v2 full-control runner was started, then interrupted immediately after root narrowed the next diagnostic to tiny-prefix validation plus four endpoint pilot cases. The process exited by explicit interrupt and did not write `CONTROL_RESULTS.json`. Its source/menu pins remain unchanged in `STARTED.json`. No result from this incomplete process is used. The narrower follow-up is separately frozen under `pilot_v1` and reuses only the already-declared seeds.
