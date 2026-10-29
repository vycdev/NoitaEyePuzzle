# Reproduce step105

Original start: 2026-10-29T12:29:08Z; protocol SHA `cb2baf7ca6f63518ce00c3dfd43cefe31b6d3a17a71cbb18684d4ef75e48f0c3`.

Run from this lane’s repository with Python at `/Users/vycdev/eyeloop/venv/bin/python`, Node on PATH and the exact read-only input paths pinned in PROTOCOL.json. Use a clean task output directory for a full replay: writers use exclusive creation and will preserve existing outputs by failing. Preserve the frozen protocol bytes and verify all pins before generation. A fresh authorised run would use a new namespace; do not present reseeded plants as this frozen run.

Original stage commands (sequential, one controller plus one Node child):

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/static_label_bias_20261029/run.py freeze
/Users/vycdev/eyeloop/venv/bin/python -B results/static_label_bias_20261029/run.py eye
/Users/vycdev/eyeloop/venv/bin/python -B results/static_label_bias_20261029/run.py discriminator
/Users/vycdev/eyeloop/venv/bin/python -B results/static_label_bias_20261029/run.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B results/static_label_bias_20261029/run.py screen
/Users/vycdev/eyeloop/venv/bin/python -B results/static_label_bias_20261029/run.py confirm
/Users/vycdev/eyeloop/venv/bin/python -B results/static_label_bias_20261029/aggregate_confirm.py
/Users/vycdev/eyeloop/venv/bin/python -B results/static_label_bias_20261029/run.py tbcheck
node --single-threaded --v8-pool-size=1 results/static_label_bias_20261029/tb_detector_check.cjs
/Users/vycdev/eyeloop/venv/bin/python -B results/static_label_bias_20261029/run.py validation
/Users/vycdev/eyeloop/venv/bin/python -B results/static_label_bias_20261029/deliver.py
```

The Eye command is the sole originally authorised new Eye computation; it must not be rerun as part of synthetic rescoring. The saved synthetic packet files permit independent verification with `independent.py` without any Eye access. Runtime pins and input paths are frozen in PROTOCOL.json; PROVENANCE.json includes documentation and consumed file hashes.

Balanced allocation iterates trial IDs from each fixed base and interleaves equal English/Finnish counts according to trial%9. There are no replacements. Cell definitions and all controls are fixed in PROTOCOL. Temporary/cache paths are task-local generated/tmp, generated/cache and generated/pycache. Numerical and libuv pools=1; node uses --single-threaded --v8-pool-size=1.

Runtime versions:

```json
{
  "python": "3.12.15 (main, Sep 30 2026, 22:04:19) [Clang 21.1.8 ]",
  "numpy": "2.5.4",
  "scipy": "1.18.1",
  "node": "v24.21.0",
  "platform": "macOS-27.0.1-arm64-arm-64bit"
}
```

Known frozen-code summary exception: `run.py confirm` completes all generation and full scoring, then raises `TypeError: unhashable type: dict` in LOBO aggregation. The next command, `aggregate_confirm.py`, groups metadata by book.id and completes the original frozen summaries without rescoring or regeneration. It authenticates the original 512-row score file at SHA256 d5fa80f17e1a98a2aaa2b4eb46e4ae63d5b65f72f7b11e0c6f1025f4da49157d. Preserve this failure receipt; do not edit the frozen run.py.
