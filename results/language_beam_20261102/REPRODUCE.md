# Reproduce step883

Use macOS Apple Silicon, clang++, Python3.12 and NumPy. No packages installed. Set numerical library thread counts to1 as `common883.py` does. Absolute interpreter `/Users/vycdev/eyeloop/venv/bin/python`; task-local tmp/cache/generated output. Historical880/874/867files read-only; pins in `INPUT_PINS.json`, public book/model provenance in `PILOT_INPUTS.json`. Do not read Eye inputs or881/882results; do not touch870generated.

From repository root run serially:

```sh
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/key_selected_return_20261031/boot754.py results/language_beam_20261102/build883.py
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/key_selected_return_20261031/boot754.py results/language_beam_20261102/pilot883.py
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/key_selected_return_20261031/boot754.py results/language_beam_20261102/verify883.py
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/key_selected_return_20261031/boot754.py results/language_beam_20261102/recount883.py
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/key_selected_return_20261031/boot754.py results/language_beam_20261102/memory883.py
```

For the descriptive post-decision table, run `local_drift883.py` with the same launcher, then `finish883.py` only when intentionally regenerating the report and manifest. The latter updates documentation and is not a search stage.

The original absolute start/deadline is retained; a future authorized regeneration needs a fresh time budget. The close script updates the ledger/report and must not be replayed as a numerical regeneration command. Tracer source is derived from unchanged880PI by `build883.py`; binary/source in ignored generated. No BM/PILbinary was built because the pilot gate fails. Decoder and numerical recount are separate scripts. Bulk includes complete source packets, decision traces, counterfactual keys and score arrays, curves and logs. `GENERATED_MANIFEST.json` gives exact hashes/sizes of own generated files; no archives or executables are committed.
