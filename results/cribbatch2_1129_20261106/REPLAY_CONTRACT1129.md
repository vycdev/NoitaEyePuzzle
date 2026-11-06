# REPLAY_CONTRACT1129 — before replay

Compare canonical verdict and complete key set (including exact unused-entry multiplicities), with timing excluded, for exactly 2,005 distinct completed1122 synthetic calls:992 at151,663 at52,350 at18. The completion seal already includes the initial pilot; use it alone. Assert distinct labels and counts before materializing. No state carries between cribs.

Both engines complete: a verdict or canonical key-set disagreement is FAILED_CONTROL and stops at that call. One side capped: rerun that call alone with 10x caps (600s true,100s wrong/null,100million nodes); if complete, it must agree. Still capped is SPEED_GAP, never an alternate key or exclusion. All992 at151 must complete and agree; any151SPEED_GAP is REPLAY_SLOW1129 and stops before any Eye access. Short-rung SPEED_GAPs are disclosed and do not stop. A partial capped key set never counts as the complete set. No timing comparison itself is a soundness verdict.

The batch may materialize later results before comparison; if a completed disagreement occurs, stop new search immediately and audit only existing outputs. Every reported key is independently replayed at closeout. The same one-capped rerun rule applies to the frozen1122Eye replay only after fresh-gate pass and pushedFREEZE1129.
