# Reproduce the step 1530 Finnish practice panel

Run from the lane 2 repository root with Python 3.12 in `~/eyeloop/venv`. The development [plan](PLAN.json) pins the source audit, seeds, three rung packets and roots, the archived 1528 commitments, and the untouched 1525 pipeline. The [source audit](SOURCE_RESERVATION.json) pins the two public bodies, their Project Gutenberg locations, and the title, author, edition and body checks.

Rebuild the development packets from the opened Finnish sources, the new body pins and the committed seeds. This command regenerates the key material in a task-local directory and verifies the retained packet hashes and all four answer commitments.

```sh
PYTHONPATH=scripts ~/eyeloop/venv/bin/python -B - <<'PY'
import fd1530_run as job

job.setup()
plan = job.read(job.PLAN)
packets, keys, _, _ = job.opened()
books = job.read(job.OUT / "SOURCE_RESERVATION.json")["books"]
(new, answers, _, _), _ = job.plants.build(
    {tag: books[label] for tag, label in job.NEW_TAGS.items()},
    dict(plan["dev_seeds"], shuffle=plan["shuffle_seed"]),
    job.frozen.EXPECTED_PREFIXES, job.NULL, "P3",
    job.WORK / "answers" / "reproduce_seeds.json",
)
packets.update({tag: new[tag] for tag in job.NEW_TAGS})
keys.update(answers)
assert {tag: job.sampler.digest(key) for tag, key in keys.items()} == plan["answer_sha256"]
for known, rung in plan["rungs"].items():
    cases = {tag: job.reframe(packet, rung["prefixes"]) for tag, packet in packets.items()}
    cases[job.NULL], attempts = job.match_null(cases["P3"], plan["shuffle_seed"])
    expected = {f"{tag}_{known}": packet for tag, packet in cases.items()}
    assert attempts == rung["shuffle_attempts"]
    assert job.read(job.verify(rung["packets"])["path"]) == expected
    assert all(
        len(job.replay(cases[tag], key)) == 1027 for tag, key in keys.items()
    )
print("Verified all three rung packets and four answers.")
PY
```

Each case's union and pin seals carry the original child commands, budgets and snapshot hashes. Run the pinned scripts with the original commands and a new awake start and destination to reproduce the settings. A new timed run can reach a different cutoff snapshot. The original snapshots support exact grade replay.

When `FRESH_PACKET.json` exists, verify the five inputs and frozen dependencies with the evaluator unopened.

```sh
~/eyeloop/venv/bin/python -B scripts/fd1530_handoff.py verify
```

The next directed run can use `run` in place of `verify`. It publishes the union and pin output seals before it opens the evaluator, then regenerates the answers and grades exact ciphertext replay.
