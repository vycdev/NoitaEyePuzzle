# Reproduce step 1607

The [source receipts](STAGE0.json) identify the opened 1568 synthetic packets and keys, the 1578 long-job receipt, the 1606 decoder and 29-card control, and the 1603/1605 Finnish C1 tables. The prefixes and suffix shuffles use the masks and seeds in [PACKETS.json](PACKETS.json). All 27 floor readers are supplied. The 899-letter mask exactly matches the archived mask. Each shuffle keeps the known prefix, the frozen protected cells, each message's card counts, and the absence of adjacent equal cards.

Use the directory layout in the receipts, Apple Silicon macOS, and the pinned Python 3.12 and native PySAT build. Retain the old receipts, opened inputs and ignored table files at their listed paths. In a disposable reproduction checkout with empty step 1607 output paths and an empty index, run the following commands. The preparation command commits the regenerated packet and shuffle manifest before the ladder search.

```sh
mkdir -p generated/h43_1607 results/hidden43fi_1607_20261122 notes/pending
printf '*\n' > generated/h43_1607/.gitignore
/Users/vycdev/eyeloop/venv/bin/python -B scripts/h43_1607_run.py control --start-utc "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
/Users/vycdev/eyeloop/venv/bin/python -B scripts/h43_1607_ladder.py prepare
/Users/vycdev/eyeloop/venv/bin/python -B scripts/h43_1607_ladder.py ladder
/Users/vycdev/eyeloop/venv/bin/python -B scripts/h43_1607_ladder.py handoff
/Users/vycdev/eyeloop/venv/bin/python -B scripts/h43_1607_close.py
```

The original start resource sample in the closeout script is specific to this run. Compare the generated input and table hashes and the solver outcomes. UTC, process identifiers, awake times and uncached solver progress can vary. CPU time and peak RSS in the run receipts come from reaped children. Conflict counts come from the last saved solver snapshot. The [retention manifest](RETENTION.json) covers the locally retained synthetic input and replay files.
