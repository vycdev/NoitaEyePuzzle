# Step936 reproduction and future handoff

Python: `/Users/vycdev/eyeloop/venv/bin/python` (3.12), standard library only;
clang++ C++17/O3/dynamiclib on Apple Silicon. No package installation occurred.
All generated files are ignored beneath this result directory; the committed
GENERATED_MANIFEST.json supplies SHA256/size commitments. No Eye data is needed
or permitted for any engineering command below.

The research controller clock is intentionally the original step936 clock.
For a later engineering replay, use a new authorized clock/budget by setting the
common module's START in memory before importing the research driver. For example:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B -c 'import sys,datetime; sys.path.insert(0,"scripts"); import a30_legal_gate936_common as c; c.START=datetime.datetime.now(datetime.timezone.utc); import a30_legal_gate936_run as r; r.stage("replay",r.replay)'
```

This changes accounting only, not the frozen model, source, search or acceptance.
The original commands were `a30_legal_gate936_run.py` modes build, controls,
replay, sources, freeze, timing, shards; `a30_legal_gate936_pilot.py freeze`;
`a30_legal_gate936_run.py pilot_generate`; then `a30_legal_gate936_pilot.py solve`.
After all eight outputs sealed: `a30_legal_gate936_verify.py forecast`,
`a30_legal_gate936_collect.py`, `a30_legal_gate936_resume_test.py`,
`a30_legal_gate936_verify.py nulls`, package.py sources, verify.py pins, package.py
freeze. Timing results depend on current load and cannot reproduce exact seconds.
The final replacement pilot seed namespace is explicitly in PILOT_FREEZE.json;
the earlier unsearched preparation and two slower timing versions remain ignored.

The exact final32rank ranges and input hashes are SHARD_PLAN.json. Controls use
binary six-symbol words * two multipliers * three offsets =384keys/rule. The
pilot uses one supplied first keyword symbol; the second value in each input is
only for paired subset reporting. All truth files are separate from solve inputs.
Read PILOT_SEAL.json before any pilot answer, authenticate all hashes, then use
the independent collector. No full gate case is present.

For lane3 ONLY, after the existing small_key_gate, b2_eye_a27 if earned, and
h3_key_gate queue, authenticate PACKAGE_FREEZE_RULE.json and the corresponding
draft, then use its single command:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/a30_legal_gate936_longjob.py --rule H3 --mode all --resume
```

Use B2 as the frozen alternative argument for its separate gate. The future
program starts its own44hour charged clock; it does not inherit this engineering
step's3.5hour clock. Missing ignored libraries/public books are rebuilt/downloaded
from exact pinned sources; no login or cross-clone write is needed. Actual future
workers default2; this step tested only1. `--mode prepare`, `--mode run`, and
`--mode collect` are also available separately. Rerunning run/all resumes completed
rank chunks without changing budget or inputs. Graceful SIGTERM writes INCOMPLETE
and retains complete hashed chunks. A600second chunk cap is unresolved, never zero.

Both REQUEST_DRAFT_RULE.json files are drafts under results only. No live request
was written. A future Eye run requires that rule's independent full gate pass and
the separate EYE_RUN_A30_LEGAL.md protocol; no Eye command was executed here.
