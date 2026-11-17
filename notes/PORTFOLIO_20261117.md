# PORTFOLIO — step 1360, November 17, 2026

**Readable synthetic Finnish appeared, but the three-of-four gate remains undecided at two exact plants.** Neither English plant was accepted; both answers remain sealed. The null was unaccepted and unreadable in all three restarts. This is a 29-card practice result; the Eye input was untouched.

Family L1249: 29 cards, 27 letters including space, supplied readers floor(29x/27), reset per message, names and moves unknown, **449/1027 characters supplied (7/16)**. Calls use the byte-identical 1298 binary `a90c4657…4540fba`, original preparation and search, independent initialization and a 1,200-second inclusive budget. Only final endpoints enter selection.

**Pilot GO:** all 75 saved endpoint rows separate: 28 recover at least 1007 characters, and 47 are lower-accuracy outputs or controls, including four null outputs. These rows include reused and duplicate witnesses, and are not independent trials. [DEV_STATES.tsv](../results/portfolio_1360_20261117/DEV_STATES.tsv) gives every score and accuracy; `DEV_SEPARATION.json` adds pins. Accept a legal key only when all nine messages decode and re-encrypt exactly and the frozen conditional four-character language score over the 578 unknown characters has mean **≥−2.46**. Good minimum: −2.37748663; bad maximum: −2.55095055; gap: **0.17346392**; minimum cutoff margin: **0.08251337 nats/character**. The initial −3.5 candidate accepted two 986-character outputs; its premature STOP label is preserved and corrected within development, before fresh calls.

The allocation and all seeds were committed before fresh search: round-robin over unresolved plants, at most two numerical workers with one thread each, stopping accepted plants. The null gets exactly three calls, in waves 1, 3 and 5. Each wave’s outputs and input-only decisions are committed before accepted answers are opened. Unresolved answers stay sealed at an undecided close.

|Fresh case|Restarts|Allocated worker-seconds|Accepted accuracy / status|
|---|---:|---:|---|
|fresh0_en|8|9600|unresolved; answer sealed|
|fresh1_en|7|8400|unresolved; answer sealed|
|fresh2_fi|1|1200|1027/1027 (100%); legal exact re-encryption|
|fresh3_fi|1|1200|1027/1027 (100%); legal exact re-encryption|
|fresh_null_en|3|3600|unaccepted/unreadable|

Both accepted outputs are exact, and their legal keys re-encrypt every message independently. There are no residual plaintext differences. Fresh calls: **20**; allocated **24,000 worker-seconds**, measured **23,942.19**. Capped heuristic searches do not exclude the family.

Correctness PASS: saved 1027/1027 certificate and native zero-search replay; seven-card, three-letter known-key round trip over 13 characters; all five input and four answer seals intact; development scores and every fresh endpoint replayed; all children timed and reaped; maximum two workers. Disk was checked before each wave, starting at 93.84 GiB free. Only accepted answers were opened. Frozen solver, rule, preparation and language-table pins match.

**Continuation ready:** [LONGJOB_HANDOFF.json](../results/portfolio_1360_20261117/LONGJOB_HANDOFF.json) preserves next seeds and a cap of 30 total restarts per unresolved plant at two workers. English next seeds are **136000009** and **136010008**, with 22 and 23 calls remaining. It launches nothing. Another full 1,200-second wave cannot fit before the 25-minute close reserve; unresolved answers remain sealed.

|Date|Step|Solver|Version|Known|Result|Budget/case|
|---|---|---|---|---|---|---|
|2026-11-17|1360|unchanged 1298 restart portfolio plus frozen accept rule|names unknown, 29|7/16 (449/1027)|UNDECIDED_TIME_LIMIT: 2/4; null 0/3 accepted|1200 × restarts worker-seconds; case totals above|

Start **2026-11-17T07:15:33Z**; report checkpoint **12575.2/14400 awake seconds**. Bulk, temporary files and cache: `generated/pf1360/`; compact receipts: `results/portfolio_1360_20261117/`. Historical artifacts, AGENTS and the owner’s 98% plus equivalence gate are preserved. No Eye read, hash or fit, private fixture, protected lane data, other clone write, external post, contact, game or system change.

NEXT: Request the frozen English continuation after the current long job ends, up to 30 total restarts per plant at two workers.
