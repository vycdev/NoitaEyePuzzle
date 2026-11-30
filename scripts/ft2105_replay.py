"""Regenerate and verify all completed synthetic framing pairs."""

from collections import Counter
from time import monotonic, process_time
from unittest.mock import patch

from ft2105_model import LANGUAGES, SIZES, book, enumerate_support, paired_sheet, use_book_inputs
from ft2105_run import planted_effect, validate_freeze
from ft2105_runtime import OUT, ROOT, WORK, checkpoint, pin, read, write
from ft2105_stat import frame_rank


def replay(record=False):
    start = process_time()
    deadline = monotonic() + 180
    frozen = validate_freeze()
    assert use_book_inputs() == frozen["books"]
    books = {tag: book(spec) for tag, spec in frozen["books"].items()}
    pilot = read(OUT / "STAGE2.json")
    totals = Counter()
    inventory_attempts = Counter()
    with patch("ft2105_model.remaining", side_effect=lambda: 90 + deadline - monotonic()):
        for entry in pilot["scores"]:
            lang, size, i = (entry[field] for field in ("language", "size", "i"))
            pair = paired_sheet("pilot-v2", lang, size, i, books[f"{lang}{i % 2}"])
            artifact = ROOT / entry["sheet"]["path"]
            if not artifact.exists():
                write(artifact, pair)
            assert pin(artifact) == entry["sheet"] and read(artifact) == pair
            assert enumerate_support(pair["known_key"]) == size
            inventory_attempts[pair["inventory_key_attempts"]] += 1
            for arm in ("inside", "outside"):
                score = frame_rank(pair[arm])
                assert score == entry[arm]
                totals[lang, size, arm] += score["call"] == arm.upper()
    for lang in LANGUAGES:
        for size in SIZES:
            cell = pilot["counts"][f"{lang}-{size}"]
            assert all(cell[arm] == totals[lang, size, arm] for arm in ("inside", "outside"))
    effect_path = WORK / "effect.json"
    if not effect_path.exists():
        assert planted_effect() == pilot["effect"]
    effect = read(effect_path)
    assert all(frame_rank(effect[arm]) == pilot["effect"][arm] for arm in ("inside", "outside"))
    result = dict(status="PASS", regenerated_in_memory=len(pilot["scores"]),
                  inventory_attempts=inventory_attempts, cpu_s=process_time() - start)
    if record:
        checkpoint("REPLAY", **result)
    else:
        print(result)


if __name__ == "__main__":
    import sys

    replay(record="--record" in sys.argv[1:])
