# Reproduce step 586

Run from repository root with the listed venv, one worker, and existing pinned public inputs. The freeze includes every trial ID, prototype, source rule, namespace, decision rule and input closure. Historical saved control comparison uses only the 523 pilot paths named in `run586.py`. The ignored bulk manifest identifies packets and scores. A complete regeneration compared with retained bulk is:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/dice24_language_split_20261030/replay586.py results/dice24_language_split_20261030/generated/new_replay
```

`fixture586.py` regenerates the return-shift control; `validate586.py` regenerates eight main blocks and rebuilds tables, but requires its replay directory to be absent. The archived `run586.py` initially hit the documented numpy-scalar serialization bug in the pilot gate; `finalize586.py` corrects that receipt using saved unchanged score rows. `main586.py` then executes the sealed main jobs. Table intervals use 10,000 whole-block resamples and the fixed seed in `validate586.py`. Protected-block null draws are feasibility-conditioned, not certified uniform.
