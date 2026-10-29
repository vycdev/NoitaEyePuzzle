# Reproduction and exposure

Run from the repository root with one worker:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/marathon19_saved_shape_census_20261029/inventory.py
/Users/vycdev/eyeloop/venv/bin/python results/marathon19_saved_shape_census_20261029/census.py
```

The inventory reads only the four lane-1 packet streams, their job and IO manifests and the six version-controlled metadata/seal files; the Python JSON parser materializes each carrier, but inventory exports identities and selected metadata only. It compares metadata to `git show 7af831e9:<path>` and file sizes and SHA-256 to the committed manifest and original packet seals. The second command runs partial synthetic unit checks only, not a packet census. `detect.cjs` is an unexecuted draft wrapper. The earlier exploratory schema inspection displayed lengths of historical H arrays and therefore broke the required blinding; do not use this attempt as a sealed pilot or main result. No historical score stream or numerical aggregate export was read. `INVENTORY.json` records the allowed data hashes and all identities. No scientific data was written to lane 1.
