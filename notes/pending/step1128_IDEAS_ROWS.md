# Step1128 lane2 handoff

The corrected derived-chart master has qualification DERIVE2_MASTER_WALL, with four matching replay premises and a separate positive GRAY_JUMP transfer control. The core-union and sealed-pilot outcome is DERIVE2_MASTER_WALL; readable Eye text: False.

|Tier|Idea|Status|Evidence|Scope|
|---|---|---|---|---|
|1|Unknown27step codebook with its derived chart powers, G1ordered/G2free tail|DERIVE2_MASTER_WALL|[DERIVE2](../DERIVE2_20261106.md),[controls](../../results/derive2_1128_20261106/CONTROLS1128.json)|24 reduced comparisons;4supplied-codebook controls;4proven faults; Eye imports0; gateNOT_RUN. Capped calls remain UNKNOWN.|
|1|Correct replay-premise transfer|Four UNSAT premises match; GRAY_JUMP is positive-only|[PREMISE_MATCH1128](../../results/derive2_1128_20261106/PREMISE_MATCH1128.json)|105GRAY_JUMP facts; no full packet inference from core SAT.|

NEXT: Build a proof-producing literal core solver that exports independently checked coordinate nogoods to the unknown-codebook master.
