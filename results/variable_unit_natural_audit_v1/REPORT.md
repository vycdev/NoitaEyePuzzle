# Variable-unit matcher controls: independent audit

Status: PASS, source and named synthetic controls only. The frozen control receipt hashes match both the adversarial-control source and the solver source.

The odd-cycle fixture has three two-label bodies `[0,1]`, `[1,2]`, `[2,0]`, each against `ABA`. Repeated emissions separated by one unknown label cannot use a token of width 2 or 3 inside a three-character source; each label's surviving local domain is therefore `{A,B}`. Each adjacent pair must differ, which gives an impossible odd cycle. The saved solver result correctly exhausts the shared-key search after 18 nodes while retaining domain size 2 for all labels.

For `[0,0]` against `ABCDEFF`, independent enumeration of widths 1–3 finds exactly one repeated-token witness: `F` at `[5,7)`. The saved key and placement match it, including the final legal source offset.

Source review: the solver uses finite literal substring domains, a shared key across bodies, contiguous per-body placements, and explicit `UNKNOWN_NODE_CAP` handling. The calibrator uses a tiny brute-force oracle and verifies planted witnesses/offsets before accepting full-size positives. This audit does not read Eye data or natural-reference calibration inputs and makes no natural-source fit claim.

Artifacts: `audit.py`, `result.json` in this directory.
