"""Audit the hidden-interval search, synthetic controls and true holdout positions."""

from collections import Counter, defaultdict
from itertools import combinations
import json
import time

from common import CASES, LABELS, LENGTHS, OUTPUT, case_directory, dump, load, sha
from offset import ARM_NAMES, BASE, EXPERIMENT, PREDICTION_SEAL, TRAINING_SEAL, projected
from replay import CONFLICT_GRAPH, mask_parser, normalized_runes, replay_encoding


def predecessor_distances(values):
    positions = {}
    code = []
    for i, glyph in enumerate(values):
        code.append(i - positions[glyph] if glyph in positions else 0)
        positions[glyph] = i
    return tuple(code)


def possible_triples(panel):
    bodies = []
    for body in panel[:6]:
        words = [0] * len(LABELS)
        for i, glyph in enumerate(body["glyphs"]):
            words[glyph] |= 1 << i
        bodies.append((words, body["width"], len(body["glyphs"])))
    found = []
    for pool in combinations(LABELS, 3):
        a, b, c = pool
        for indices, width, n in bodies:
            bits = indices[a] | indices[b] | indices[c]
            if bits == 0 or bits & 1 or bits >= 1 << (n - 2):
                break
            first_position = (bits & -bits).bit_length() - 1
            right = bits.bit_length()
            if right - first_position + 3 - 2 * bin(bits).count("1") > width:
                break
        else:
            found.append(pool)
    return found


def enumerate_windows(body, pool, mode):
    glyphs = body["glyphs"]
    dead = mask_parser(glyphs, pool, mode, None)
    if dead is None:
        return None
    if not body["width"]:
        return {}
    if not dead:
        return None
    kept = [i for i in range(len(glyphs)) if i not in dead]
    first, last = min(dead), max(dead)
    windows = defaultdict(list)
    width = body["width"]
    for start in range(len(kept) - width + 1):
        segment = kept[start:start + width]
        if segment[0] < first and segment[-1] > last:
            code = predecessor_distances([glyphs[pos] for pos in segment])
            windows[code].append(segment)
    return windows or None


def audit_training(panel, result):
    possible = possible_triples(panel)
    assert len(possible) == result["shortlist"]
    feasible = []
    scores = []
    for pool in possible:
        windows = [enumerate_windows(body, set(pool), "linked") for body in panel]
        if None in windows:
            continue
        feasible.append(list(pool))
        best_arrows = [max((key.count(0) for key in windows[i].keys() & windows[i + 1].keys()),
                           default=0) for i in (0, 2, 4)]
        exact_pairs = sum(bool(arrow) for arrow in best_arrows)
        if exact_pairs:
            scores.append([list(pool), [exact_pairs, sum(best_arrows)]])
    assert feasible == result["geometry_feasible"]
    assert scores == result["scores"]
    assert (feasible[0] if len(feasible) == 1 else None) == result["geometry_winner"]
    best = max((value for _, value in scores), default=[0, 0])
    top = [pool for pool, value in scores if value == best]
    assert best == result["copy_best"]
    assert len(top) == result["copy_top_count"]
    assert (top[0] if len(top) == 1 else None) == result["copy_winner"]


def independent_matches(panel, pool, mode):
    if pool is None:
        return []
    windows = [enumerate_windows(body, set(pool), mode) for body in panel]
    if None in windows:
        return []
    left, right = windows
    matches = []
    for key in left.keys() & right.keys():
        for i in left[key]:
            for j in right[key]:
                x = [panel[0]["glyphs"][pos] for pos in i]
                y = [panel[1]["glyphs"][pos] for pos in j]
                conflicts, _ = CONFLICT_GRAPH(x, y)
                assert not conflicts
                matches.append([i, j])
    return matches


def audit_scramble(original, observed, raw_truth, log):
    correct = original["glyphs"][:]
    positions = raw_truth["linked"]["copy_positions"]
    order, movable = log["order"], log["movable"]
    immovable = {0, len(positions) - 1} | {event["gap"] for event in raw_truth["bursts"]}
    assert movable == [i for i in range(len(positions)) if i not in immovable]
    assert sorted(order) == movable
    assert 1 <= log["attempt"] <= 1000
    for target, source in zip(movable, order):
        correct[positions[target]] = original["glyphs"][positions[source]]
    assert correct == observed["glyphs"]
    assert Counter(correct) == Counter(original["glyphs"])
    assert all(a != b for a, b in zip(correct, correct[1:]))
    remade = [correct[pos] for pos in positions]
    assert all(a != b for a, b in zip(remade, remade[1:]))
    original_copy = [original["glyphs"][pos] for pos in positions]
    conflicts, _ = CONFLICT_GRAPH(original_copy, remade)
    assert conflicts


def audit():
    start = time.monotonic()
    learned = load(TRAINING_SEAL)
    predicted = load(PREDICTION_SEAL)
    assert predicted["learned_sha256"] == sha(TRAINING_SEAL)
    raw_manifest = load(BASE / "manifest.json")
    projection_manifest = load(BASE / "projection_manifest.json")
    for item in (raw_manifest["files_sha256"], projection_manifest):
        for path, digest in item.items():
            assert sha(BASE / path) == digest
    runes = normalized_runes()
    rows = []
    for case in range(CASES):
        raw = load(case_directory(EXPERIMENT, "truth", case) / "key.json")
        scramble_log = load(case_directory(EXPERIMENT, "truth", case) / "scramble.json")
        pool = raw["pool"]
        case_result = {"pool": pool}
        for arm in ARM_NAMES:
            raw_arm = arm if arm != "scrambled" else "linked"
            full = [body for split in ("training", "withheld") for body in
                    load(case_directory(EXPERIMENT, split, case) / f"{raw_arm}.json")]
            blind = [load(projected(split, case, arm)) for split in ("training", "withheld")]
            restored = []
            for i, (body, observed, key) in enumerate(zip(full, blind[0] + blind[1], raw["bodies"])):
                assert observed.keys() == {"glyphs", "width"}
                assert observed["width"] == body["width"]
                if arm == "scrambled" and str(i) in scramble_log:
                    audit_scramble(body, observed, key, scramble_log[str(i)])
                else:
                    assert observed["glyphs"] == body["glyphs"]
                if i >= 7:
                    restored.append(key[raw_arm]["copy_positions"])
                if arm != "scrambled":
                    replay_encoding(body, key, arm, {"body": i, "pool": pool}, runes, raw_manifest)
            fit = learned[case][arm]
            audit_training(blind[0], fit)
            case_result[arm] = {"geometry_feasible": len(fit["geometry_feasible"]),
                                "copy_ties": fit["copy_top_count"], "score": fit["copy_best"]}
            for method, mode in (("copies", "linked"), ("geometry", "linked"), ("constant", "constant")):
                guess = fit["geometry_winner" if method == "geometry" else "copy_winner"]
                matches = independent_matches(blind[1], guess, mode)
                observed = predicted["cases"][case][arm][method]
                expected_choice = matches[0] if len(matches) == 1 else None
                assert observed == {"pool": guess, "matches": len(matches), "chosen": expected_choice}
                exact = guess == pool and expected_choice == restored
                case_result[arm][method] = {"exact": exact, "anonymous": len(matches) == 1,
                                             "matches": len(matches), "recovered_pool": guess == pool}
            oracle = independent_matches(blind[1], pool, "linked")
            case_result[arm]["oracle"] = {"true_pair_in_menu": restored in oracle,
                                         "unique": len(oracle) == 1,
                                         "matches": len(oracle)}
        rows.append(case_result)
    summary = {}
    for arm in ARM_NAMES:
        summary[arm] = {}
        for method in ("copies", "geometry", "constant"):
            chosen = [row[arm][method] for row in rows]
            summary[arm][method] = {field: sum(row[field] for row in chosen)
                                    for field in ("exact", "anonymous", "recovered_pool")}
            summary[arm][method]["ambiguous"] = sum(row["matches"] > 1 for row in chosen)
        summary[arm]["oracle_true_in_menu"] = sum(row[arm]["oracle"]["true_pair_in_menu"] for row in rows)
        summary[arm]["oracle_unique"] = sum(row[arm]["oracle"]["unique"] for row in rows)
    wins = [i for i, row in enumerate(rows)
            if row["linked"]["copies"]["exact"] and not row["linked"]["constant"]["exact"]]
    summary["linked_wins"] = wins
    summary["qualified"] = (summary["linked"]["copies"]["exact"] >= 18 and len(wins) >= 12
                            and all(summary[arm]["copies"]["anonymous"] <= 2 for arm in ARM_NAMES[1:]))
    summary["net_copy_gain_over_geometry"] = summary["linked"]["copies"]["exact"] - summary["linked"]["geometry"]["exact"]
    result = {"summary": summary, "rows": rows, "seconds": time.monotonic() - start,
              "fragments": raw_manifest["fragments"], "triple_checks": CASES * len(ARM_NAMES) * 91881,
              "raw_manifest_sha256": sha(BASE / "manifest.json"),
              "projection_sha256": sha(BASE / "projection_manifest.json"),
              "training_sha256": sha(TRAINING_SEAL), "predicted_sha256": sha(PREDICTION_SEAL)}
    dump(OUTPUT / "offset.json", result)
    print(json.dumps({**summary, "seconds": result["seconds"]}, sort_keys=True))


if __name__ == "__main__":
    audit()
