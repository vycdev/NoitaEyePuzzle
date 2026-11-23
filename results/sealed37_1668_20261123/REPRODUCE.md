# Step 1668 practice-panel replay

Use the repository checkout at the frozen protocol commit and the owner’s Python 3.12 environment. Set the numeric libraries to one thread and place local caches under `generated/sealed37_1668/tmp`. The harness sets these for all child searches. Use `PACKETS.json` for the committed masks, seeds, source work identities, input and evaluator file hashes, and native exporter and language-table pins.

If the local source copies are missing, regenerate the source selection from the Git revision recorded in `SOURCES.json` with the following command. The pinned local caches include lane 3’s `generated/eg1279/books` and the public National Library corpus and Gutenberg index under `generated/fg1605/sources`.

```sh
python -B -c 'import sys; sys.path.insert(0, "scripts"); from hp1668_runtime import configure; from hp1668_sources import choose; configure(); result, _ = choose(sys.argv[1]); print([(k, v["id"], v["body"]["sha256"]) for k, v in result["works"].items()])' 8123f2795ec6029beb73757c17253b77a8e2415d
```

Run `python -B scripts/hp1668_packets.py` to build the inputs from the pinned work bodies. The exporter is the step 1607 binary copied from lane 3 into the task work directory. The timer is copied from the matching 1665 pin. Keep the evaluator directory outside the solver input allowlist. Each one-row negative preflight reuses the same supplied prefix as its corresponding shuffle. The planted key is expected to replay the plant’s full ciphertext, while the shuffle keys are withheld and searched independently.

Commit the packet manifest and preflight receipt before calling `python -B scripts/hp1668_run.py run`. The worker executes step 1665’s original solve path with no projection cutoff. It stops at the first legal nine-message replay. A shuffle with such a replay is scored using the unchanged C1 selector on that singleton pool. A bounded search with unresolved pieces remains unresolved. The controller commits each stage’s decision receipt before the evaluator verifies the committed input and candidate hashes, opens the required answer files and grades exact physical replays.

If the 899-letter extension runs, it reuses the four frozen practice plants and cut-specific matched shuffles. A valid result requires the same legal replay and accuracy checks. All inputs and answers are synthetic, and this test gives zero credit toward the owner’s actual-input recovery gate.
