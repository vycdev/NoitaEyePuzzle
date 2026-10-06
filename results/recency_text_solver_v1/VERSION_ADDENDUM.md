# Solver version record

The six frozen synthetic recovery trials used the original `recency_text_solver_v1.exe` (SHA-256 `54B051DB38E08422467667213939A5A94B8A6F45D33DE40676CF879CBA3D4917`) with source SHA-256 `E5285440D1261EEBCE788528B1F3B1968EC60309582921A23060C8033F8DEDF9`. The post-freeze accounting repair in `attempt_02/` was built and exercised only by native synthetic controls; it was not used for recovery trials and was not run on natural data. It corrects repeated cap-exhaustion UNKNOWN accounting and skips DPLL split calls after the global cap. Preserve the v1 hashes as authoritative for the completed trials.

The v1 diagnostic counters may overcount UNKNOWN attempts after DPLL cap exhaustion. This reporting caveat does not change the returned legal maps, objective scores, or the cap-bounded node count. No plaintext truth was read for these controls; this addendum makes no recovery claim.
