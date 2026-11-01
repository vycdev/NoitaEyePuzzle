# Retained pre-pilot failure and repair

Original pre-candidate freeze:70dde81da60c98874a4ee3237b329189fe4b2819.
The controls worker launched12:18:55.806461Z and exited1 at12:18:56.842931Z,
using1.019954CPU seconds. Supervisor collected it; no replacement began before
collection. Full traceback/log and runtime row are retained. No pilot or main
had run. The initial production.py and SOURCE_SEAL.json are also retained in
ignored generated/prepilot_v1/, in addition to the original Git freeze.

The reversed-conflict fixture produced a graph-authentication error in both
observers. Producer additionally rejected the menu against the corrupted graph;
consumer correctly checked that menu against its independent authentic graph.
Exact diagnostic-list equality failed, which the sensitivity harness correctly
treated as an unexpected exception rather than crediting a detected fault.

Repair: in BOTH routes, graph-authentication failure takes diagnostic precedence
over a certificate verdict derived from an unauthenticated graph. The invalid
status and rejection remain intact. No arithmetic, graph, candidate witness,
bound, accepted output or inverse logic changes. This is a pre-pilot instrument
repair, not a historical correction or production result regrade. Reseal in Git,
then repeat ALL controls and pilot. No821 graph or source has been opened.
The runtime seal metadata now distinguishes the initial pre-candidate seal from
the repaired seal after candidate/failed-control access; runtime science is unchanged.
