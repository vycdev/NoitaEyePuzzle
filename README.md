# Noita Eye Messages investigation

Reproducible research into the nine Eye Messages. **No solution is claimed.**

The investigation cross-checks 3,108 eyes / 1,036 trigrams against reported
game constants, preserves 21 source snapshots, and tests spatial readings,
statistics, numeric ciphers, cyclic-wheel constraints, storage packing and
construction clues. All tools run headlessly with the Python standard library.

Read [the research report](REPORT.md), [experiment log](notes/INVESTIGATION_LOG.md),
[source inventory](notes/SOURCES.md), and [data conventions](data/README.md).

The strongest leads are a possible mod-101 construction/checksum and a
nonlinear permutation-action body cipher. They are hypotheses, not decodings.
Straight mod-83 small-alphabet models fail explicit tests. An unknown cyclic
wheel fails only under specified identical-plaintext motif assumptions.

## Reproduce

Python 3.10+; reference run: 3.12.10. No third-party packages or GUI required.
Run from this repository's root:

```text
python scripts/run_all.py
python scripts/verify_reproduction.py --git-snapshot
```

The first command rebuilds derived data and results offline and runs 18 tests.
Fixed parameters: 5,000 lag nulls, 300 row-shuffle nulls, 500 isomorph nulls,
20,000 checksum relabelings per null policy. Seeds and settings live in JSON.
`results/reproduction.json` records commands, Python version, and SHA-256
hashes of 13 generated artifacts. The second command checks filesystem bytes
and committed Git blobs.

`python scripts/run_all.py --quick` is a smoke run and **replaces statistical
results with lower-resolution results**. Use a disposable checkout or rerun
the full command before interpreting or committing results.

Optional source download: `python scripts/fetch_sources.py`. Existing
snapshots stay unchanged unless `--refresh` is explicitly requested.
`data/raw/manifest.json` records URLs, revisions, retrieval times and hashes.
`.gitattributes` preserves raw bytes and gives generated text LF newlines.
Source refreshes change evidence and require a new investigation.

## Workspace

| Path | Purpose |
|---|---|
| `data/raw/` | Unchanged evidence, revisions and provenance |
| `data/derived/` | Lossless rows, coordinates, trigram membership, source audit |
| `scripts/` | Reproducible extraction and competing-hypothesis experiments |
| `results/` | Findings, nulls, witnesses and CSV spatial data |
| `tests/` | Roundtrips, coverage, positive controls and algebra certificates |
| `notes/` | Original objective, assumptions, failures and remaining work |

This workspace began empty on 2026-10-01 on `main`, with remote
`https://github.com/vycdev/NoitaEyePuzzle.git`. Research is periodically
committed and pushed without rewriting history. Starting overview:
<https://noita.wiki.gg/wiki/Eye_Messages>.
