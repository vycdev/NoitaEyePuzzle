# Long-job queue and lane3 recommendation — step939

No live job clone, process, REQUEST.json or Eye input was inspected. The current
small_key_gate remaining time is UNKNOWN; its full historical7.559682h forecast
is included as a conservative planning allowance, not an assertion of remaining
work. Every Eye row is conditional on that rule independently passing its gate.

|Queue item|Planning hours|Cap hours|Condition|
|---|---:|---:|---|
|small_key_gate (finishing; remaining UNKNOWN)|7.560|48|already requested|
|b2_eye_a27|4.994|10|HELD:937 PRUNE_UNSOUND; needs separate prune repair/revalidation AND a passing completed gate|
|h3_key_gate (A27)|36.833|48|earned926 draft|
|A30 H3 legality gate (936)|13.272|44|earned936 draft|
|A30 B2 legality gate (936)|21.872|44|earned936 draft|
|A30 L1 legality gate (939)|12.470|44|earned939 draft|
|A30 H2 legality gate (939)|14.486|44|earned939 draft|
|A30 T1 legality gate (939)|14.690|44|earned939 draft|
|A30 B3 legality gate (939)|25.117|44|earned939 draft|
|A30 H3 null-first Eye run|8.483|44|only after this exact rule passes its own full gate|
|A30 B2 null-first Eye run|13.858|44|only after this exact rule passes its own full gate|
|A30 L1 null-first Eye run|7.981|44|only after this exact rule passes its own full gate|
|A30 H2 null-first Eye run|9.241|44|only after this exact rule passes its own full gate|
|A30 T1 null-first Eye run|11.217|44|only after this exact rule passes its own full gate|
|A30 B3 null-first Eye run|15.886|44|only after this exact rule passes its own full gate|

All-listed serial planning total: **217.958hours (9.08days)**.
Total individual cap allowance if every conditional job is attempted: **634hours**.
This exceeds about a week; the queue must not be described as a one-week run.

Gate forecasts use the frozen empirical formulas and ideal future two-worker
scaling; they are extrapolations, not bounds. Eye costs are separate unmeasured
five-case planning proxies(P+4N) using synthetic maximum workloads only. Actual
Eye domains/rates remain unknown. Failed gates remove their Eye rows; caps remain
INCOMPLETE and confer no rejection or authorization. No H3 A27 Eye executor is
earned in926; any such future package needs its own direction and forecast and
is not silently included as already runnable work.

Folded937 reports PRUNE_UNSOUND: a4.55e-13floating-point boundary loses one legal final-rule-accepted B2 A27candidate. Its Eye request is HELD even if the current gate passes; no active job or frozen source was changed here. The4.994h Eye row is a conditional planning allowance only, not runnable authorization. This issue is specific to that language prune;939legality-only engines do not use language scores.

The table preserves the requested existing order: finishing small_key_gate,
b2_eye_a27 if earned, h3_key_gate,936A30H3/B2, then939gates cheapest first and
their conditional Eye runs. Recommendation: retain the active job and any earned
short B2 A27 Eye release only AFTER the937prune hold is independently cleared. Then give the shortest Finnish legality gate
priority over the slower unstarted English H3 upper forecast; legality bypasses
the failed Finnish reading scorer and expands language coverage. Sort all earned
A30gates by forecast, and place each passing rule’s null-first Eye run immediately
after its gate so a result arrives sooner. Keep other drafts queued, not submitted
in parallel. Lane3 owns the scheduling decision and verifies pins before launch.

Finnish gate order by current forecast: L1(12.470h), H3(13.272h), H2(14.486h), T1(14.690h), B2(21.872h), B3(25.117h).

No new full-width gate cases, Eye input packets, submissions or live requests
were generated here. Any future reshuffle is a recommendation, not a mutation.
