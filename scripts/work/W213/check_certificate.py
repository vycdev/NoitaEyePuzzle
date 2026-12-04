"""Check the W213 Eyes certificates with the standard library only."""
import hashlib
from itertools import combinations
import json

import audit


def main():
    bodies = audit.csv_bodies()
    n = 83
    assert {a for body in bodies for a in body} == set(range(n))
    body_hash = hashlib.sha256(b"\xff".join(map(bytes, bodies))).hexdigest()
    main_eye = json.loads((audit.OUT / "packet_eye.json").read_text())
    priced_eye = json.loads((audit.OUT / "priced_panel.json").read_text())["rows"][0]
    cover = json.loads((audit.OUT / "anchored_cover.json").read_text())
    assert body_hash == main_eye["body_signature"] == priced_eye["body_signature"]
    levels = audit.projection_levels(bodies, n)
    clash = main_eye["bounds"]["whole"]["labels"]
    assert len(clash) == len(set(clash)) == 70
    assert all(levels[a][b] >= 2 for a, b in combinations(clash, 2))

    weights = priced_eye["price"]["certificate"]["weights"]
    candidates = [(a,) for a in range(n)]
    count, capacity = 0, 0
    for size in range(1, 6):
        count += len(candidates)
        capacity = max(capacity, max(sum(weights[a] for a in cls) for cls in candidates))
        if size < 5:
            candidates = [(*cls, b) for cls in candidates for b in range(cls[-1] + 1, n)
                          if all(levels[a][b] <= 2 for a in cls)]
    total = sum(weights)
    lower = -(-total // capacity)
    accepted = next(row for row in cover["rows"] if row.get("partition"))
    classes = accepted["class_count"]
    maxima = audit.replay_partition(bodies, accepted["partition"], n, classes, 5)
    assert max(maxima) <= 2 and lower == classes
    assert count == 187_224 and capacity == 101_000_000 and total == 2_859_300_000
    print(json.dumps({"strict_incompatibility_set": len(clash),
                      "class_floor_with_three_exceptions": len(clash) - 12,
                      "class_floor_with_four_exceptions": len(clash) - 16,
                      "lead_two_candidates_checked": count, "max_class_weight": capacity,
                      "sum_weight": total, "lead_two_exact_minimum": classes,
                      "witness_classes_requiring_lead_two": maxima.count(2)}, sort_keys=True))


if __name__ == "__main__":
    main()
