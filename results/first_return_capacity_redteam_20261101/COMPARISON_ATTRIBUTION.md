# Retained comparison adapter failure: serialization scope

All independent outputs were sealed and compared by12:22:11.969613Z, BEFORE
historical graph/summary/source access. The first historical comparison at
12:23:57.672405Z found exact equality of all8300 map values,4950 records,
92540 complete GRAPH.json bytes, candidate, bounds, counts and report. Its
only failing check was the newly written administrative adapter's assumption
that summary.graph_sha256 hashes the entire GRAPH.json file.

Retain HISTORICAL_COMPARISON_ATTEMPT1.json, its exit1 runtime receipt/log,
and generated/history_adapter_v1.py. It conservatively emitted a discrepancy
stop rather than proceeding. No main/rebuild/inverse/checker rerun or change.

Only then inspect named core821.py summary lines152..186 and hash helpers9..10
(and targeted hash references in oracle821.py). The field is explicitly
digest(named_pairs), while maps/labels have their own hashes. This is an
adapter schema mistake, not a scientific discrepancy or historical fault.
Correct only the historical adapter's hash projection; additionally check
the separate maps and labels hashes. All preexisting scientific outputs stay
sealed/unchanged. No821 function is imported or executed. No capped tree read.
This attribution and retained failure prevent a silent scientific repair.
