# step 1370 — lane 2 pending rows

The true text ranks first under both scores on both Stage 0 sets, and best-first returns both oracle texts exactly. Both DFS controls also pass the 98% rule, so the differential gate fails and full-bank recovery remains untested; no Eye input or fresh plant was accessed.

|Tier|Hypothesis|Expected observation|Test / numerical result|Result|
|---|---|---|---|---|
|1|A stronger input-only language score separates the planted text from certified wrong alternatives at 3/8.|True text ranks first with positive margin.|EN1 152,767 and FI_a 165,800 alternatives; old/S margins 0.335773/0.433869 and 0.127512/0.159251; zero wrong texts above either truth.|UNCLEAR: finite synthetic selection support; no cipher SIGNAL|
|1|Global best-first exact refill escapes DFS wrong neighbourhoods.|At least one returned≥1,007/1,027 where paired DFS does not.|Best-first EN1/FI_a=1,027/1,027; DFS=1,027/1,010; Stage 1 STOP; Stage 2 NOT_RUN. See notes/LMBEST_20261117.md and compact receipts.|NOTHING: frozen 98% differential gate not met; exact recovery improves, no exclusion|

NEXT: Test the frozen best-first method on the full 1358 banks at 3/8 with the matched null under new orchestrator direction.
