# Replay step 2110

The archived synthetic packets are pinned in [Stage 0](STAGE0.json).
The source packet paths are relative to lane 1. The replay also accepts the
pinned copies in step 2106's local generated directory. Writes go to this
clone's ignored generated directory.

The model and one-worker run settings are pinned in [PREREG](PREREG.json).
The [toy adapter correction](TOY_ADAPTER_CORRECTION.json) supplies the
replay count expected by the historical toy harness. The encoding, native
options and gate decision rule were frozen before any W4 search.

The pinned [CaDiCaL 2.1.3 source](https://github.com/arminbiere/cadical/releases/tag/rel-2.1.3)
builds with `./configure && make -j1`. The pinned
[LRAT-Trim 0.2.0 checker](https://github.com/arminbiere/lrat-trim/releases/tag/rel-0.2.0)
builds with `clang -O3 lrat-trim.c -o lrat-trim`. Use the source and
binary hashes in the freeze. For an existing retained certificate, run
the rechecker from this clone with the Mac Python 3.12 environment.

```sh
~/eyeloop/venv/bin/python -B scripts/wp2110_recheck.py tree-shuffle 16
```

The rechecker reconstructs the precise DIMACS clause order from the
archived packet and the receipt's ordered extra anchors. It verifies
the CNF and trace hashes before invoking the independent forward
checker. Each reported keyless size checked its own proof. Larger
checked traces were discarded after hashing.
