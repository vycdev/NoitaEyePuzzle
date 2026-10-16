"""Tier1 reachability check of94's exact first-pile-first riffle; no Eye input."""
import hashlib
import json
from datetime import datetime, timezone
from itertools import zip_longest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/tier1_variable_riffle_20261016"


def gather_for_rank(r):
    """Indices in the OLD deck after swap0/r and tail riffle."""
    deck = list(range(83))
    deck[0], deck[r] = deck[r], deck[0]
    first, second = deck[1:r + 1], deck[r + 1:]
    tail = [card for pair in zip_longest(first, second) for card in pair
            if card is not None]
    return [deck[0]] + tail


def pin(path):
    data = path.read_bytes()
    return {"path": path.relative_to(ROOT).as_posix(), "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest()}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    generated = OUT / "generated"
    generated.mkdir(exist_ok=True)
    (generated / "EXECUTED_SOURCE.py").write_bytes(Path(__file__).read_bytes())
    actions = {r: gather_for_rank(r) for r in range(1, 83)}
    for r, action in actions.items():
        assert sorted(action) == list(range(83)) and action[0] == r
        if r > 1:
            assert action[1] == 1
        if r <= 41:
            assert all(action[i] == i for i in range(2 * r + 1, 83))
    rows = []
    for name, n in (("EN27", 27), ("FI30", 30), ("EN31", 31), ("FI34", 34)):
        for v in range(1, 84 - n):
            ranks = list(range(v, v + n))
            assert all(1 <= r <= 82 for r in ranks)
            if v > 1:
                assert 1 not in ranks and all(actions[r][1] == 1 for r in ranks)
                reason, bound = "slot1_fixed_and_never_read", 82
            else:
                assert ranks == list(range(1, n + 1))
                assert all(actions[r][i] == i for r in ranks
                           for i in range(2 * n + 1, 83))
                reason, bound = "only_origin_slots0_through2N_can_emit", 2 * n + 1
            assert bound < 83
            rows.append({"inventory": name, "N": n, "v": v,
                         "reason": reason, "emittable_labels_upper_bound": bound})
    compact = []
    for name, n in (("EN27", 27), ("FI30", 30), ("EN31", 31), ("FI34", 34)):
        group = [row for row in rows if row["inventory"] == name]
        compact.append({"inventory": name, "N": n, "offsets": len(group),
                        "v1_label_bound": group[0]["emittable_labels_upper_bound"],
                        "v_gt1_label_bound": 82,
                        "v_gt1_offsets": sum(row["v"] > 1 for row in group)})
    result = {
        "status": "PRECLUDED_BEFORE_EYE_ACCESS", "utc": datetime.now(timezone.utc).isoformat(),
        "source": pin(Path(__file__)), "actions_checked": len(actions),
        "permutation_entries_checked": 83 * len(actions), "palettes_checked": len(rows),
        "by_inventory": compact, "common_initial_deck": "ANY permutation; same reset for all messages",
        "known_corpus_fact": "all83 labels occur in the exposed c1-text corpus; not recomputed here",
        "assumptions": "r=p+v,1<=v<=83-N; first-pile-first tail riffle; head swap; c0metadata/commonreset",
        "not_covered": "per-message distinct resets, wrapped1+((p+v)%82), arbitrary cuts, second-pile-first or other updates",
        "actual_inputs_opened": 0, "actual_cipher_batches": 0, "plaintexts": 0,
        "SIGNAL": False,
    }
    (generated / "PALETTE_CHECKS.json").write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8", newline="\n")
    (OUT / "RESULT.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    manifest = {"files": [pin(Path(__file__)), pin(generated / "EXECUTED_SOURCE.py"),
                          pin(generated / "PALETTE_CHECKS.json")],
                "command": "python scripts/variable_riffle_preflight.py", "dependencies": "Python3.12 standard library",
                "scope": "finite verification of written invariant; no numerical Eye/source packet"}
    (OUT / "MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
