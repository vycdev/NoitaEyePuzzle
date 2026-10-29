| Tier | Idea | Result | Evidence |
|---|---|---|---|
| 1 | Third physical oracle for compact F1/F2 projected-key semantics | Pilot failed: F2 loses legal N4 keys; F1 agrees with the physical oracle on four completed pilot/control cases. The census is gated off. | notes/COMPACT_ACTION_GATE_THIRD_ORACLE_20261030.md |

A fresh four-site synthetic case exposed an F2 sentinel collision that makes it reject a legal key, while F1 matched the independent physical enumeration. The required pilot equality failed, so the ten-fixture and eight-pair census did not run and no Eye inference follows.
