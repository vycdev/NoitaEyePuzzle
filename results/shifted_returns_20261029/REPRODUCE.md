# Reproduce step103

Use the repository Python venv (Python3.12,numpy,scipy) and Node;no new installation is needed. All numerical/UV/V8 thread pools are1. Frozen code is run.py and worker.cjs;historical dependencies,source books and saved input hashes are in PROTOCOL.json. Only the exact paths listed there may be read from other clones;never write there. Missing or bad-hash cohorts are skipped,never regenerated.

Original staged commands (from repository root):

```sh
/Users/vycdev/eyeloop/venv/bin/python results/shifted_returns_20261029/run.py freeze
/Users/vycdev/eyeloop/venv/bin/python results/shifted_returns_20261029/run.py references
/Users/vycdev/eyeloop/venv/bin/python results/shifted_returns_20261029/run.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/shifted_returns_20261029/run.py main
/Users/vycdev/eyeloop/venv/bin/python results/shifted_returns_20261029/run.py validate
```

The clock and output-exclusive writes intentionally prevent casual reruns in the completed output directory. For an explicitly authorized replay,use an isolated checkout with only step103-generated outputs absent,an updated declared start for the clock,and the same frozen namespaces/settings;retain the original protocol/receipts. Eye access is exactly one raw read after freeze and saved identities;only the frozen profile is computed. Validation recounts its saved sole-read arrays rather than rereading raw input. No new actual-input run or fitted-key attempt is authorized by this recipe.

Saved cohorts:92A m8/m16;94A m12/m16/m20;98A m8/m12/m16/m20;97B m8/m16;96main m8A0/A2;100C3-16. Every complete packet file authenticates against its prior committed manifest. Namespace103000000 contains64m8pilot draws,halfEN/FI,all9books;103100000/103200000main namespaces are unrun. Indel RNG103000000+trial*193. Validation seeds103900000/103900001. All64new packets round-trip;16same-seed replays are exact. Main is gated off by the Eye profile;do not generate main plants on replay.

After fetching origin/main,deliver.py creates the report,folds present pending handoffs,and updates IDEAS/the existing research-map node. It is a one-shot documentation mutation. Run the map builder/tests and staged artifact checker,then run `run.py provenance` to seal input hashes and the ignored bulk manifest. No other clone or step101/102 research output is written.
