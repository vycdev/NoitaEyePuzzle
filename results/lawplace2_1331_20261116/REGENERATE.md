# LAWPLACE2 regeneration

Run from the repository root, with one worker. Python 3.12 and NumPy suffice;
the exact installed versions are in MANIFEST.json. All numerical thread limits
are set to one by lp1331_common.py. The archived generated/lp1329 packets,
metrics, and the exact source bodies named in its protocol must be present.
The archived generated/eg1279/source_audit.json supplies the historical title
and provider alias exclusions. No other clone or job is consulted.

These are stage arguments, each executed separately in this order:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/lp1331_run.py stage0
/Users/vycdev/eyeloop/venv/bin/python -B scripts/lp1331_run.py diagnose
/Users/vycdev/eyeloop/venv/bin/python -B scripts/lp1331_sources.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/lp1331_run.py plan
/Users/vycdev/eyeloop/venv/bin/python -B scripts/lp1331_run.py calibration
/Users/vycdev/eyeloop/venv/bin/python -B scripts/lp1331_run.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B scripts/lp1331_run.py eye
/Users/vycdev/eyeloop/venv/bin/python -B scripts/lp1331_audit.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/lp1331_report.py
```

Existing outputs deliberately prevent retries/overwrites. Historical receipts
must be preserved: use a clean experimental checkout/output location for a
new reproduction, with a newly recorded start clock. Do not rerun the Eye stage
on the original run: its one-read marker is final. A reproduction of the
synthetic results can stop after pilot and compare with the committed grades;
the audit's Eye branch uses saved count receipts and never reads raw Eyes.
The report writer is single-use and refuses to replace an existing fact65.

The original sealed auditor compared Python tuple move rows with their JSON
list representations. The additive lp1331_audit.py wrapper checks an exact
JSON-normalized witness and changes only that one comparison in the auditor's
syntax tree. All frozen source files, packets, intervals and pilot grades stay
unchanged. AUDIT_CORRECTION.json preserves the initial failure and correction.

RULE.json freezes the seeds, sample sizes, quantiles, gates and verdict before
new plants; PROTOCOL.json additionally freezes numerical interval endpoints
before the fresh pilot. No seed is retried. SOURCE_STOP.json is an explicitly
marked, superseded internal candidate-menu checkpoint; it is not a scientific
gate failure. SOURCE_SEARCH_INCOMPLETE.json retains the HTTP503 failures from
the attempted Gutenberg menu. SOURCES.json records the successful public
Wikisource fallback and its body hashes. Fresh sources were chosen before any
new packet was generated. Source availability or page changes cannot justify
silently substituting bodies under the sealed protocol.

Bulk packets, source downloads and the full per-file SHA256/byte manifest are
ignored under generated/lp1331. MANIFEST.json seals that manifest, reports its
total size, and pins every metric file. The compact diagnosis TSV files expose
all nine prior misses, every held-book coverage result, and all 48 median/IQR
comparisons. STAGE2.json contains all 120 fresh grades and both confusion tables.
