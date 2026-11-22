# Replay of step 1633

Run from the repository root with Python 3.12.15. This command replays the toy precheck, both frozen practice panels and the public certificate in memory. It uses the four exact local prose copies pinned in `FREEZE.json` and the already-recorded public windows. The recorded run used the awake clock and exclusive markers; this replay verifies sealed receipts without writing stage markers or reopening the public puzzle input.

```sh
python -B - <<'PY'
import sys
sys.path.insert(0, "scripts")
import forkdifferences83_1633 as step

precheck = step.precheck()
assert step.digest(precheck) == step.digest(step.read("PRECHECK")["data"])

for stage, (base, count, span_offset) in step.STAGES.items():
    recorded = step.read(stage.upper())["data"]
    for lang_index, (language, sources) in enumerate(step.BOOKS.items()):
        books = [step.read_book(source) for source in sources]
        for index, record in enumerate(recorded["languages"][language]["cases"]):
            seed = base + 1000 * lang_index + index
            span = span_offset + index // 2
            book, prose = books[index % 2]
            words, reset, offsets = step.material(prose, seed, span)
            assert (book, span, seed, list(offsets)) == (
                record["book"], record["span"], record["seed"], record["root_offsets"]
            )
            assert step.digest(words) == record["text_sha256"]
            assert step.digest(reset) == record["reset_sha256"]
            for arm in ("W4", "FREE"):
                assert step.digest(step.plant(words, reset, seed, arm)) == step.digest(record[arm])
    print(stage, "matched all frozen plants")

print(step.verify_public_receipt())
PY
```

The two body arrays in each public receipt window are sufficient to rerun the dynamic program, exhaustive checker, and range comparison. The absolute zero-based fork coordinate refers to the published frame with its marker removed.
