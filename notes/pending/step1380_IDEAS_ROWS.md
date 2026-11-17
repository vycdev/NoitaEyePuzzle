# Step 1380 Tier 1 handoff

|Tier|Date / step|Hypothesis / test|Result|Numerical evidence / receipt|
|---|---|---|---|---|
|1|2026-11-17 /1380|PROBEBANK exact root singleton rows and name cells before frozen1370 search|UNCLEAR; mandatory Stage0 stop|7-card15/15 texts match brute force;36 known-key messages pass; EN1 oracle27/27 true rows and8,555 true cells survive. Deleted true-row23 toy is SAT:498,261 texts, independently replayed976/1,027-correct readable synthetic alternative. Main banks/null not run; no handoff. notes/PROBEBANK_20261117.md; results/probebank_1380_20261117/|

The deleted-row EN1 oracle is satisfiable, so the required UNSAT correctness check cannot pass for any sound probe. The mandatory Stage0 stop prevented the complete-bank/null benchmark; the frozen decoder abstained on the deletion replay, and no fresh or Eye run occurred.

|Date|Step|Solver|Setting|Known fraction|Dev result|Budget per call|
|---|---:|---|---|---|---|---|
|2026-11-17|1380|frozen1370 best-first plus exact root row/Q singleton probing|names unknown, 29 cards, L1249|385/1,027 (3/8);253/1,027 (25%) planned|Main0/3 measured; Stage0 deleted-bank UNSAT premise disproved; readable SAT counterexample976/1,027, no gate credit|Probe≤1,500 worker-s/bank planned; decode1,200s planned; controls60s; exact finite checks≤600s;≤2 native workers|

NEXT: Replace the impossible EN1 deletion-UNSAT prerequisite with a sound negative-control rule before rerunning PROBEBANK.
