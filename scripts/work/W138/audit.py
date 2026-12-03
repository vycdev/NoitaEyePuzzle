"""Audit saved framing, receipts, and known limits of the copy relaxation."""

from hashlib import sha256
from itertools import accumulate, product
import json
from pathlib import Path

import joint_copies
import run
from space_distance import BOOKS, RuneStarts, full_controls, normalize, rune_segments
from random import Random


def fingerprint(path):
    data = path.read_bytes()
    return {"bytes": len(data), "sha256": sha256(data).hexdigest()}


def known_relaxation_failures():
    shapes = ({0, 1, 2}, {0, 2}, set(range(5)))
    graph = set()
    offset = 0
    for shape in shapes:
        assert 0 in shape
        graph.update((offset, node, (value,)) for node, value in
                     enumerate(sorted(shape - {0}), offset + 1))
        offset += len(shape)
    graph = frozenset(graph)

    def verify_projection(width, equations):
        joint_copies.FIELD = width
        joint_copies.forward_necessary.cache_clear()
        joint_copies.reverse_necessary.cache_clear()
        assert joint_copies.forward_necessary(equations)
        assert joint_copies.reverse_necessary(equations)

    verify_projection(5, graph)
    exact_packings = 0
    for placements in product(product(range(2), range(5)), repeat=len(shapes)):
        positioned = [(bank, (value + rotation) % 5)
                      for shape, (bank, rotation) in zip(shapes, placements) for value in shape]
        exact_packings += len(set(positioned)) == len(positioned)
    assert exact_packings == 0

    verify_projection(3, frozenset(((0, 1, (1, 0)), (0, 2, (2, 1)))))
    exact_starts = sum(len({0, start, (2 * start + 1) % 3}) == 3 for start in range(3))
    assert exact_starts == 0
    joint_copies.FIELD = 41
    joint_copies.forward_necessary.cache_clear()
    joint_copies.reverse_necessary.cache_clear()
    return {"bank_packing_counterexample": {"exact_legal_placements": exact_packings, "checked": 1000},
            "affine_collision_counterexample": {"exact_legal_starts": exact_starts, "checked": 3}}


def repeat_literal(destination):
    original_result, original_scratch = run.RESULT, run.SCRATCH
    destination.mkdir(parents=True, exist_ok=True)
    run.RESULT = destination
    run.SCRATCH = destination
    try:
        run.main()
    finally:
        run.RESULT, run.SCRATCH = original_result, original_scratch
    for filename, folder in (("copy_paths.json", original_result), ("reading.txt", original_scratch),
                             ("transcripts.json", original_scratch)):
        assert fingerprint(destination / filename) == fingerprint(folder / filename)
    original = json.loads((original_result / "receipt.json").read_text())
    repeated = json.loads((destination / "receipt.json").read_text())
    runtime_keys = {"start_utc", "plants_verified_utc", "input_verified_utc", "end_utc", "seconds"}
    assert {k: v for k, v in original.items() if k not in runtime_keys} == {
        k: v for k, v in repeated.items() if k not in runtime_keys
    }
    assert original["chart"]["IOVE"][:4] == [8, 14, 21, 4]
    assert original["chart"]["MAGNUMOPUS"][:8] == [12, 0, 6, 13, 20, 14, 15, 18]
    assert original["divider"] == 82
    primary = original["eye"]
    scores = original["null_scores"]
    assert sum(primary[name]["physical_eyes_replayed"] for name in primary) == 18648
    assert original["framed_null_glyphs_replayed"] == 484848

    return {
        "repeat_utc": repeated["start_utc"],
        "repeat_seconds": repeated["seconds"],
        "checked_files": ["copy_paths.json", "reading.txt", "transcripts.json"],
        "whole_menu_diagnostic": {
            family: {
                "minimum": min(maxima), "maximum": max(maxima),
                "equal_or_exceed_eye": sum(value >= max(cell["allowed"] for cell in primary.values())
                                           for value in maxima),
            } for family, group in scores.items()
            for maxima in [list(map(max, zip(*group.values())))]
        },
    }


def book_bank_checks():
    rng = Random(2026120313810)
    lengths = (98, 102, 117, 101, 136, 123, 118, 119, 113)
    checked = 0
    for language, path in BOOKS.items():
        segments = rune_segments(language, path.read_bytes())
        for punctuation in (False, True):
            pieces = [normalize(segment, punctuation) for segment in segments]
            offsets = tuple(accumulate(map(len, pieces), initial=0))
            starts = {width: RuneStarts(offsets, width) for width in lengths}
            results = full_controls(rng, b"".join(pieces), lengths, starts)
            checked += len(results) * len(lengths)
    return checked


def main():
    literal = repeat_literal(run.SCRATCH / "regenerated")
    manifests = {name: fingerprint(run.SCRATCH / name) for name in (
        "reading.txt", "transcripts.json", "prose_EN_prefix.txt", "prose_FI_prefix.txt",
        "prose_EN_url.txt", "prose_FI_url.txt",
    ) if (run.SCRATCH / name).exists()}
    run.dump(run.RESULT / "audit.json", {
        "checked_utc": run.now(), "literal_regeneration": literal,
        "additional_supplied_bank_check_bodies": book_bank_checks(),
        "known_relaxation_failures": known_relaxation_failures(),
        "retained_ignored_artifacts": manifests,
    })


if __name__ == "__main__":
    main()
