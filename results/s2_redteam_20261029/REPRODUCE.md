# Independent reproduction

Run from the repository root with Python 3.12, NumPy and SciPy. The delivered run used Python 3.12.15, NumPy 2.5.4 and SciPy 1.18.1. No installation or download was needed. The script sets numerical thread pools to one before importing NumPy; it uses one process and no subprocesses. Temporary, bulk and cache files stay in this result's ignored `generated/` directory.

`PROTOCOL.json` and `PROTOCOL.sha256` were written before any plant or Eye read. The immutable SHA-256 is `653a953e3df7be93059df6e6f6322afd8dc05cd34c01b0bc7d6ee55f78718b77`. Do not edit it to reproduce a result. The independent implementation is `scripts/s2_redteam_20261029.py`; no step 82/83/86/88/90 executable code is read, imported or called.

Original execution, into initially absent outputs, was:

```sh
/Users/vycdev/eyeloop/venv/bin/python scripts/s2_redteam_20261029.py eye
/Users/vycdev/eyeloop/venv/bin/python scripts/s2_redteam_20261029.py eye-cached
/Users/vycdev/eyeloop/venv/bin/python scripts/s2_redteam_20261029.py pilot
/Users/vycdev/eyeloop/venv/bin/python scripts/s2_redteam_20261029.py reference
/Users/vycdev/eyeloop/venv/bin/python scripts/s2_redteam_20261029.py analysis
/Users/vycdev/eyeloop/venv/bin/python scripts/s2_redteam_20261029.py validate
/Users/vycdev/eyeloop/venv/bin/python scripts/s2_redteam_20261029.py manifest
```

The first `eye` command made the sole raw read and stopped at a schema assertion. The parser expected string trigrams; the file stores trigram objects containing a `digits` array. That representation fix was made before any statistic was inspected. `eye-cached` then computed every frozen Eye statistic from the saved sole read. There was no raw reread and no change to framing, first-mismatch or window rules. Production refuses a second raw read or overwriting synthetic packet files.

For a later **synthetic-only** replay, choose a new absent subdirectory. Replay mode preserves seeds and protocol, starts a fresh bounded replay clock, and refuses raw Eye access. It copies the committed recount only to select the already-frozen named pair removals:

```sh
/Users/vycdev/eyeloop/venv/bin/python scripts/s2_redteam_20261029.py pilot --replay-dir results/s2_redteam_20261029/generated/replay_run
/Users/vycdev/eyeloop/venv/bin/python scripts/s2_redteam_20261029.py reference --replay-dir results/s2_redteam_20261029/generated/replay_run
/Users/vycdev/eyeloop/venv/bin/python scripts/s2_redteam_20261029.py analysis --replay-dir results/s2_redteam_20261029/generated/replay_run
```

The nine exact public-book paths, hashes, normalization and seed allocation are in the protocol and `SOURCE_PINS.json`. Supply those pinned public files read-only if absent. Every cell cycles all nine books with 200 English and 200 Finnish packets; first64 pilot packets count once. Source seed is trial*1009+1, independent key seeds add101/202/303 for V1/V2/P. B trials start91,000,000; E91,010,000; controls91,900,000. No ciphertext-based selection, repair, replacement or tuning occurs.

KS comparison additionally needs the four exact old **synthetic scalar** packet files listed in `RANKS.json`'s `step90_scalar_file_pins`, authenticated by the committed step90 manifest. Only their saved `values.S2` fields are used; no old encoder is run and no old plant counts as a new reference. If those ignored files are missing, the committed summary receipts can verify median/upper95/maximum and tail counts but cannot reconstruct a KS statistic. Report that comparison blocked rather than inventing samples or invoking the prohibited encoders.

V2 is intentionally the literal requested left law, without a previous-output patch or packet filtering. It violates the doubles-free condition, as proved before outcomes in the frozen protocol. Its diagnostic numbers remain reproducible, but do not supply the requested valid no-double-model secondary verdict.

`VALIDATION.json` records two complete 64-packet byte replays, every production roundtrip/geometry/double audit, balanced sources, unique keys, source pairing and independent NumPy S2 checks. `GENERATED_MANIFEST.json` gives sizes and SHA-256 hashes for all task-owned ignored bulk files. `PILOT_VALUES.tsv` and `REFERENCES.json` retain all compact score values. Historical inputs and AGENTS.md remain unchanged.
