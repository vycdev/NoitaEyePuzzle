# Implementation and allocation notes

The code/instrumentation factorial has six distinct matched packet blocks per
cell, alternating the frozen four-cell order and its reverse. Its original
controller stopped with21/24 rows at2542.576 measured seconds, preserving the
45-minute Stage1 cap through a conservative200-second run reserve. Three
missing repetitions were completed as delayed preproduction controls; all24
complete rows identify the same fixed cause rule. Stage1's requested full
factorial is therefore explicitly late, rather than credited as on-time.
The loop restart lost the tool session but did not erase the old controller's
completed work. No replacement worker was started while it continued running.

The direct CNF builder and six-packet blocking plan are post hoc choices, made
before fresh production inputs. Labels, thresholds, model/source semantics,
read horizon and seeds are unchanged. Original code files are byte-pinned;
common exclusive measurement wrappers are applied in every factorial cell.
The on/off factor refers to738's counters and progress writes.

Two preproduction logic fixes are recorded. The F-cardinality validator is
parameterized to the packet; the original555 post-SAT helper hardcodes n//2,
while the saved732 N9 inputs declare f=A=3. The validator control then selects
its positive-source catalogue row, rather than a legal zero-source row, so the
admission statement is scoped correctly. No production value was changed, and
no legal assignment was excluded by the finite CNF emitter. The general model
and independent physical/source witness certify the corrected adapter scope.

The remaining1.4-fold adapter-associated CPU difference is observed, not
explained by an identified import or native-state mechanism. LOAD_OR_CORE is
the specified threshold label; it does not prove that the code path has zero
runtime effect or reveal555's historical core residency. Both matched paths
inherit nice10 in this run. No priority or affinity change is attempted.
