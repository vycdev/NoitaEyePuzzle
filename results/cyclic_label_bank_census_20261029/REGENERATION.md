# Regeneration

The frozen manifest pins definitions, inputs, code, controls and pilot before the main. Paths refer to pinned lane2/lane3 public factory code and original saved synthetic packets; those files must retain the recorded hashes. The new output is independent of old step 216/232 output files. Do not overwrite historical outputs or this study's sealed full.jsonl.

From repository root, with one worker:

```
node results/cyclic_label_bank_census_20261029/exporter.cjs run results/cyclic_label_bank_census_20261029/generated/replay_full.jsonl full
node results/cyclic_label_bank_census_20261029/aggregate.cjs results/cyclic_label_bank_census_20261029/generated/replay_full.jsonl results/cyclic_label_bank_census_20261029/generated/replay_aggregate.json
```

The writer closes before hashing; the run command requires successful independent validation before creating its seal. Compare the replay hash to FULL_SEAL.json. `postseal.py` reads only the exact historical paths named in the earlier manifests and produces historical comparison plus an independent clean Python aggregate. The pilot and development outputs are ignored bulk; full per-tick output is 33,205,858 bytes with SHA-256 `41a7a8c49a8f637385c0a84819a562421a5277f8cdbc6d9d07eef335861003d6`. Pilot is 2,547,694 bytes with SHA-256 `34f4950a69dd58ab1053681c1ef182a359a450f53cd1d888e8c3b3a49b5fb05d`. Historical comparison requires the exact files in lane11/lane14. The historical prediction files are not to be regenerated or overwritten.
