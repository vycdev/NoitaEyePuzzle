# Replay step 1997

Use a replay checkout with Python 3.12, SciPy and Apple Clang. Provide the
synthetic archives pinned by [intake](STAGE0.json), the
[step 1994 oracle](../siteround_1994_20261128/TRACE_ORACLE.json) and the
[step 1992 toy roster](../spaces12_1992_20261128/TOY_ORACLE.json). These
archives are read-only. The two development cases already have their space
moves and sites set in their wires. The runner keeps ordinary reader sites
and reset decks hidden.

In a separate replay checkout, back up the step 1997 clock and receipts
before starting a new clock. Use a new step 1997 generated directory.

```sh
py=~/eyeloop/venv/bin/python
"$py" -B scripts/so1997_run.py intake --started-utc "$(date -u '+%Y-%m-%dT%H:%M:%S+00:00')"
"$py" -B scripts/so1997_oracle.py
"$py" -B scripts/so1997_run.py freeze
```

Intake verifies the archived builds and the English K12 witness before
independently re-encrypting all nine messages. The oracle applies
[the search-order patch](../../scripts/so1997_order.patch) to a staged copy
of the diagnostic reader in this step's ignored generated directory. It checks
all emitted witnesses and compares the complete mechanical key sets and
ordinary-letter renaming classes. The compiler, flags, binary hashes and
checked counts are in [ORACLE.json](ORACLE.json). A changed compiler or source
path can change the binary hash.

Commit and publish the freeze before starting the pilot. The pilot checks that
its freeze commit is on origin main, then runs this command with at most two
single-threaded readers.

```sh
"$py" -B scripts/so1997_run.py pilot
```

A passing pilot allows `so1997_run.py draw` to release the frozen seeds.
Publish that seed receipt before `so1997_run.py fresh` generates the cohort.
The [step 1976 reproduction guide](../cribcontent_1976_20261128/REPRODUCE.md)
lists the inherited generator and book sources. Only a successful fresh
panel and passing price gate allow `so1997_round.py run`. Repeating that last
command after a restart reopens each rotation checkpoint and retains already
committed slices and verified witnesses. Each next slice starts from the same
root using its new allowance.
