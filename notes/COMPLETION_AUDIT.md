# Objective completion audit

**Historical milestone only.** The user subsequently required a full solve
and asked work to continue until all nine messages are decoded. The earlier
fallback completion described below does not meet the active stopping
condition. No solution has been found, and the full-solve goal is active.

The original [objective](OBJECTIVE.md) permits an unsolved outcome when the
repository contains substantial, reproducible progress and an honest report.
That is the outcome of this investigation. No full solution was found.

| Requirement | Deliverable and qualification |
|---|---|
| Inspect and preserve the existing workspace | The folder began empty; work used `main` and the configured remote. The investigation log records the starting state. No unrelated work or shared history was overwritten. |
| Research known observations, attempts, mechanics and lore | [Source inventory](SOURCES.md), 21 snapshots and URL/revision/hash provenance. Researcher documents, published decompilation and community lore are distinguished from authenticated game assets. |
| Preserve lossless source data | `data/raw/`, `data/derived/messages.json`, coordinate/trigram CSVs and cross-source audit. Every eye is used once; source bytes and all150 storage constants are checked. |
| Automate reproducible experiments | Standard-library Python scripts, explicit seeds/parameters, full-resolution JSON results, SHA-256 verification and 18 tests including positive controls and algebraic witnesses. |
| Test competing hypotheses and multiple structural levels | Eye geometry, orientation permutations, row/column traversals, numerical readings, sequence/null statistics, repeated patterns, binary ASCII, modular cipher families, arbitrary cyclic wheels, synthetic deck actions, packing and checksum construction. |
| Investigate coordinates and seeds | Relative eye coordinates and direction paths are exported. Published world-coordinate examples and spawning/rendering distinctions are documented; no unsupported multi-seed inference is made. |
| Preserve failures and separate claims from evidence | [Methods and bounds](METHODS.md), [log](INVESTIGATION_LOG.md), result files and [report](../REPORT.md). Finite exclusions, conditional contradictions and speculative hypotheses have explicit limits. |
| Independently verify external leads | Cross-source reconstruction, greedy packing, CRC variant/byte-order match and mod101 closures reproduced with new code. Neither checksum arithmetic nor researcher speculation is presented as a decode. |
| Commit and push periodically | Research checkpoints `f81a0c5`, `065de12`, `244d8ce`, followed by final documentation. Pushes use the existing `main`; no force-push or history rewrite. |
| Deliver discoveries, exclusions, surviving hypotheses and next steps | [Research report](../REPORT.md) and root README. Strongest leads: a construction/checksum rule and non-cyclic permutation actions. Missing rules, keys, correspondences and authenticated binary checks are explicit. |
| Avoid GUI and computer-use tools | Investigation used command-line Git/Python and programmatic web research only. |

## Final reproducibility gate

A fresh clone from the GitHub remote at `244d8ce` ran:

```text
python scripts/run_all.py
python scripts/verify_reproduction.py --git-snapshot
```

Python3.12.10: **18/18 tests pass**, **21/21 raw-source hashes match**, and
**13/13 generated-artifact hashes match the committed Git blobs**. Rebuilding
left that checkout clean. The final documentation checkpoint does not change
analysis code or data. Source downloads are unnecessary for reproduction.

## Remaining unknowns

There is no verified plaintext, generating cipher, key, language or role for
unused mod101 residues. The CRC match has unquantified historical search
selection. Equality patterns do not guarantee equal plaintext; the cyclic
wheel contradiction depends on that correspondence assumption. The synthetic
deck is an existence witness, not a fitted explanation. Published source
lineage may overlap, and no authenticated executable was inspected.

A future solve must explain and reproducibly decode all nine messages. The
report prioritizes a frozen construction rule, authenticated-build checks,
precise motif constraints, and compact permutation actions tested against
all relevant structure with matched controls.
