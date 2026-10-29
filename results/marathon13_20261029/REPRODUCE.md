# Step148 reproduction

Python3.12 with scipy; Node.js; no new package, network or game dependency. Run from this repository. Restrict numerical pools to1 as common.py does. The nine public books and one C6 module are read through exact lane1 paths, as in steps121/140; they are byte-pinned in protocol.json. No Eye ciphertext or private fixture is required or permitted.

The immutable scientific implementation is encoders.cjs plus worker.cjs, run.py, shape.py, onset.py, independent.py and common.py. protocol.json/protocol.sha256 pin these, the four explicit hand fixtures, published card constants and source inputs. Two lazy source-module pins were omitted from this run's list; PROVENANCE_ADDENDUM.json records their exact equality to the historical step121 pins and committed bytes. Preserve that limitation. The requested nice+10 adjustment was denied with EPERM; this does not justify claiming below-normal scheduler priority.

Original stage order, all completed in the original four-hour cap:

1. catalog.py:20ideas,12scoped-new,4selected; no cohort draws.
2. worker.cjs hand and imports modes; split the combined fixed hand object into HAND_Q4.json,HAND_D4.json,HAND_TS4.json,HAND_HG4.json. Each fixed hand is checked by independent.physical. The generated combined hand file is only a redundant local working copy.
3. freeze.py commits protocol and implementation/fixture/input hashes; run.py check_saved verifies unchanged D66 hand and eight authenticated saved TB3 packets.
4. run.py pilot:32original+32alphabet-key-shuffle per4encoders. Binding result advancesQ4/TS4.
5. run.py screen:128original+128controls forQ4/TS4. Frozen onset+shape/triple order selectsTS4.
6. run.py confirm:256original+256controls forTS4; frozen readingWEAK.
7. run.py validate:all lengths/ranges/tree/doubles;80independent physical/numeric checks;16complete seedreplays.
8. finalize.py:compact summaries, source-import audit/addendum, generated manifest and lane1handoff. The first finalizer assertion detected the two lazy-import omissions; only the reporting script was amended. No scientific code, draw, score or decision changed.

Do not refreeze or overwrite the historical receipts. The original run.py clock expires at the historical deadline. Deterministic packet regeneration after that date has a separate one-hour operational deadline and writes to a new task-local generated subdirectory:

```
/Users/vycdev/eyeloop/venv/bin/python results/marathon13_20261029/reproduce.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/marathon13_20261029/reproduce.py screen
/Users/vycdev/eyeloop/venv/bin/python results/marathon13_20261029/reproduce.py confirm
```

Run these sequentially. Each reconstructs the exact jobs from the frozen namespace/balance/selection and asserts complete packet-file SHA256 and size against GENERATED_MANIFEST.json. No new result credit attaches to replay. Existing generated directories are never overwritten. Full packet JSON contains every plaintext/key/output/source edit and detector passage, so the unchanged card.score, onset.recount and shape.from_lags functions can rescore it. PILOT.json,SCREEN.json,CONFIRM.json contain compact aggregate distributions and decisions; all bulk jobs, packets, scores and logs remain ignored.

The saved TB3 reference comes from step121's full confirmation packet/score files and step140's authenticated saved_shape_scores.jsonl. If these ignored historical files are unavailable, saved-oracle verification is unavailable: do not replace them with another cohort and call it the same experiment.
