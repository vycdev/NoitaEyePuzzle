# Step 1648 handoff for lanes 1 and 2

Use `scripts/ps1648_selector.py` with the frozen settings and hash pins in
[FREEZE.json](FREEZE.json) and the tracked [English model](model_en.ngram.gz)
or [Finnish model](model_fi.ngram.gz). The [pool API example](REPRODUCE.md)
shows the supplied-letter mask and reference-null format.

Give the selector a complete deduplicated pool of legal readings and at
least two informative matched null pools built with the same crop and
solver. Keep a legal key for each reading and re-encrypt every body for
any pick. Carry abstentions through unchanged. The test covered 840
supplied letters with a one-row-reachable reading. Check the same rule on
pools from independently recovered starting keys before treating that
setting as validated. The owner recovery gate governs any Eye run.
