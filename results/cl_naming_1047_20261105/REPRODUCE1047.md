# Step1047 reproduction

All work runs from this repository with `/Users/vycdev/eyeloop/venv/bin/python`, one serial numerical worker and library thread limits set by `cn1047_common.py`. DEPENDENCIES1047 records the actual interpreter/compiler/platform. BUILD1047 pins compiled search sources/binaries and models; PINS1047 pins the immutable exposed synthetic packets, answers and historical streams. Source-clone generated data is read-only. No Eye payload is needed.

Run in a separate archival checkout/output directory with no existing1047ignored outputs; existing output paths deliberately refuse overwrite. Do not rerun historical task controllers or write another clone. The original run order was:

```sh
/Users/vycdev/eyeloop/venv/bin/python scripts/cn1047_stage0.py
/Users/vycdev/eyeloop/venv/bin/python scripts/cn1047_build.py
/Users/vycdev/eyeloop/venv/bin/python scripts/cn1047_controls.py
/Users/vycdev/eyeloop/venv/bin/python scripts/cn1047_pilot.py prepare
# Publish the frozen sources, controls and PILOT_PROTOCOL1047 before solving.
/Users/vycdev/eyeloop/venv/bin/python scripts/cn1047_pilot.py run
# The controller seals every output before answer-based grading.
/Users/vycdev/eyeloop/venv/bin/python scripts/cn1047_closeout.py recount
# On NAMING_NO_GAIN only: publish administrative stop receipts and ledger.
/Users/vycdev/eyeloop/venv/bin/python scripts/cn1047_report.py
/Users/vycdev/eyeloop/venv/bin/python scripts/build_research_map.py
node tests/test_research_map.cjs
/Users/vycdev/eyeloop/venv/bin/python scripts/cn1047_closeout.py manifest
```

CLOCK1047 and the common start constant belong to this measured run; a separately authorized reproduction must record its own clock without extending this run. The actual pilot protocol fully fixes input paths/hashes, arm order, algorithm settings, seeds and caps. CALLS1047 and all native streams stay ignored and are authenticated by GENERATED_MANIFEST1047. The one-replica/no-exchange reduction must reproduce the same physical witness and150804evaluations; tiny controls compare complete physical key/plaintext sets. Raw output hashes also contain timing fields and authenticate this archived run, rather than promising byte-identical runtimes on a later machine.

Downstream full-domain ladder, fresh owner gate and executable Eye request require the frozen short32power threshold. Failure stops them; no extra seeds, trial extensions or Eye calls are part of reproduction. The ordinary report has no owner-gate credit.
