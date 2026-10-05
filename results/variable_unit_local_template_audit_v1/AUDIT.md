# Local regex-template audit v1

Audited frozen peer implementation: `scratch/variable_unit_local_template_v1/attempt_03/run.py`, SHA256 `f8fcd5bd3662b2a40e0e35cbb17c183cd448fca8867da4bc8610ab05810d1b69`. Synthetic test source is `audit_core.py`; Python ran with optimization disabled. No actual source text or corpus was read. The only fixture access was hashing the five paths named in STARTED.

The regex sieve and exact anchored parser passed independent checks: 9,630 tiny `(labels,text,start)` combinations matched the literal recursive oracle exactly; 52,920 planted templates over all binary units of lengths 1–2 and binary prefixes/suffixes of lengths 0–2 retained the planted start. Dot and backslash, DOTALL newline, a homophonic overlap case, final legal start, and out-of-range boundary cases also passed. The overlap case retained starts `[0, 1]` for `aaaa` against labels `[4,9,4]`. This supports the intended necessary-condition behavior on the tested domain; regex positives remain non-witnesses.

Template selection failed the advertised global shortest/earliest policy in at least five of the first 930 exhaustive body collections. Minimal counterexample: `[[0,1,0],[0,0]]` returns first body width 3, while a second body has a qualifying width-2 repeated-label window. The loop breaks on the first qualifying width while scanning the first body, so a shorter window in a later body is never considered. This can reduce sieve selectivity; it does not invalidate the regex superset proof. Correct the loop or revise the documented priority, then freeze and rerun selection tests.

The peer's saved result (hash-bound before read) reports 288,120 planted templates with zero false negatives and three synthetic source profiles retaining planted offsets. That result does not test the chooser counterexample above. Natural fixture templates were listed without source windows; no natural-source sieve test was possible here.

`STARTED.json` was created before synthetic tests and records the fixed menu and source SHA. Fixture hashes are in `corrected_source_freeze.json`; no fixture content was read for this audit.
