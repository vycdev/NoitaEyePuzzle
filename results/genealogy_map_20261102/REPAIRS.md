# Pre-census build review, round 1

Before any census, MAPW count or comparison, static review found that removing
an empty Yule leaf dictionary by equality can remove another empty leaf while
retaining the selected object, corrupting the tree. Fix: select and pop a leaf
by its random list index. This implements the stated uniform-leaf law. All
production draws use fresh 893|r1 namespaces; no comparison from a previous
build exists. One repair round remains.

The shell did not provide a `python` alias; all scripts use the existing
/Users/vycdev/eyeloop/venv/bin/python. No package installation was needed.

## Receipt serialization correction after pilot computation

The pilot source rows all completed. POWER.json writing then rejected a NumPy
boolean (`total >= .9`), before any power receipt was written. Cast this
receipt-only flag to the built-in bool. No generator, counter, decision rule,
seed, control value or pilot row changes; finish the same pilot from saved
tables, without selecting or replacing any draw. This is a reporting adapter
fix, not a model repair or a failed numeric control. The original partial
pilot tables are preserved under generated/pilot_before_receipt_fix.json.

## Final reporting audit: capacity upper bound

The conservative witness uses leaf post-opening capacity, which is valid for
its explicit suffix construction. The initial *upper* relaxation also used
that cut, but a cross-child repeat can use positions before the leaf's deepest
opening. Correct the necessary capacity upper bound to the frontier node's
minimum fork depth. Recount it on the saved unconditional census trees; preserve
the initial table under generated/TREE_CENSUS_before_upper_bound_audit.json.
No tree draw, certificate, reachability decision, source/null, MAPW value,
selection or final label changes. This is a report-only arithmetic correction;
no previously compared trial is replaced or regraded and no fresh sample is
substituted for a result. Construction remains round 1; both receipt fixes
are recorded separately from source/counter build repairs.
