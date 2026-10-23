# Bounded public class-XGAK tool audit, 2026-10-23

Owner authorization: current orchestrator prompt, superseding the earlier scan-only
restriction for this task. Start 07:46:10 UTC; stop by 10:46:10 UTC (about three
hours), or when the task is complete. Tier 1, zero actual-input key recovery.

Owned paths: scripts/class_xgak.py, scripts/class_xgak_solver_audit.py,
notes/CLASS_XGAK_EVALUATION_20261023.md, this results directory; current-brief and
ledger updates in AGENTS.md/README.md/notes/IDEAS.md, followed by required map build/check.
One implementation worker, no concurrent agents/worktrees.

Input allowlist: AGENTS.md; notes/COMMUNITY_SCAN_20261023.md; notes/IDEAS.md;
REPORT.md; data/research-map.json; README.md; .gitignore; data/README.md;
data/derived/messages.json (structural command only); exact pinned public files
in SOURCE_MANIFEST.json; new public synthetic packets and this run's code/results;
scripts/check_artifact_budget.py, scripts/build_research_map.py and map test/assets.
No private fixture, broad scratch/results/raw/truth search, run_all.py, Steam,
login, outside post or historical receipt changes. No real plaintext assumptions.

Model: D_new[p]=D[s_class(a)[p]] after output D[k_a]. Deck is a permutation of
all N labels, k is injective, reset is common. c0 is external metadata with no
read or update; first synthetic body output is t=0 (real c1). Source's 36-letter
partitions and Q alternatives are controls, not an approved Eye alphabet. All
ordered consecutive plaintext pairs are allowed in synthetic controls.

Gauge declared before solver comparison: a position bijection h from returned
coordinates to planted coordinates must satisfy h(k_returned[a])=k_planted[a],
D_returned[p]=D_planted[h(p)], and
h(s_returned[c][p])=s_planted[c][h(p)] for every p,c. Letter names/card labels
are fixed. Given classes retain their names; unknown two-class control also
permits one global exchange of class names, recorded separately. Partial reset
deck entries are constraints, not recovered entries; any arbitrary completion
is labelled as a representative. Consistency, all-symbol replay, exact gauge
recovery, withheld prediction and global no-double legality are separate verdicts.

Audit uses only unmodified reviewed upstream function ASTs Pool/encode/
decode_sigma/check_full/solve and needed imports. Embedded Eye/corpus constants,
upstream generators and all CLI entry points are excluded from execution. Cipher
oracle and synthetic packets are independently written. No `eyes` invocation.

Bounded tests, fixed seeds: small N=13/A=6/3 known classes; medium
N=23/A=9/3 known classes; each full text, partial prefix and no plaintext.
Also one small two-class unknown-class control, unknown-three-class rejection,
one contradictory instance, one default-anchor counterexample plus stronger
anchoring, and one watchdog timeout on independently generated N=83/A=36 data.
Small/medium solve caps 120/300 seconds respectively, outer whole-worker caps
30 seconds larger. Partial text uses the first 20 letters; no plaintext means
zero plaintext symbols, explicitly testing the API's limitation. Strong version
anchors every supplied position; default version retains opening-only anchors.
Withheld messages are generated before solving and excluded from constraints.
No changes to seeds/budgets after viewing answers; timeout = UNKNOWN, not UNSAT.
Public known answers mean none of these controls are blind or gate credit.

Static-audit supplement, 07:57 UTC: repeat the deterministic omitted-anchor
counterexample at the actual upstream default distance 16 (18 repeated plaintext
letters; ciphertexts 0..17 versus 0..16,18), with and without full anchoring.
These add no seeded recovery attempts or budget tuning. Add an all-words
non-identifiability construction whose shuffles differ only on an unread orbit;
the altered generator has a different cycle type, excluding position conjugacy.

Scale supplement, after the initial controls and before its input generation:
N=41/A=15/three supplied source classes, alphabet MGICRABDEFSUVWX, seed
202610235, nine independently generated length-105 messages and three withheld
length-40 messages. Test full, first-20-letter and no plaintext with the same
constraints; 600-second solve cap each, outer cap 630 seconds. No seed selection,
budget extension, actual input or gate credit. This is a larger public tool probe,
not a rerun or retuning of a stopped campaign. Preserve all earlier receipts.

Source/library bytes, package version, options, timings and exact synthetic
packets/witnesses are retained in compact receipts or generated-file manifests.
No full-Eye-size benchmark or real-data runtime extrapolation is promised: cite
the source's 6.5-hour known-text/two-class result as such and report unknown-text
runtime as undemonstrated if no decoder exists.
