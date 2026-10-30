The public-geometry exhaustive solver returned GATE_PASS, with 4/4 planted recovery successes and 0 accepted null keys across 48 groups. The Eye arrays were not read; this is a zero-weight solver result and all coverage caps remain UNKNOWN.

|Tier|Step|Idea /test|Result|Evidence|
|---|---|---|---|---|
|1|725|Exhaustive affine-deck / first-use selector search over 40 public WF geometries, alphabets 1–41|GATE_PASS; 72 complete brute comparisons / 5,145,336 tuples; 4/4 gate; 0 Eye bits|[report](../WF_PUBLIC_GEOMETRY_EXHAUSTIVE_20261030.md)|
|1|725-R|Wider WF dials and arbitrary-deck lazy search|Report-only; no gate or Eye weight|Same report, Stage5 receipts|

NEXT: Run the single frozen Eye catalogue search specified by FROZEN_EYE_PROTOCOL.json in a new lane 3 task.
