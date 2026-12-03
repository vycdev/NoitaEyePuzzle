"""Follow-up C projected head/tail transfer with one omitted cell apiece."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, product
import json
from random import Random
from time import perf_counter

from plant_nulls import pack, passes_tails
from plants import (BACKGROUND_WORDS, BODY_WORDS, COUNTS, PLANTS, decoy_packet,
                    generate_packet, verse_words, verify_plant)
from replay import check_geometry, independent_stats, load_physical, route
from screen import (DRAWS, ORDER, OUT, TRAIN, atlas_masks, free_positions, geometry, grade,
                    inclusive_tail, no_doubles, read_eye_bodies, rebuild, rotations, save,
                    shuffle_body, utc)


ARMS = tuple((w, h, t) for w in (2, 3) for h in range(2) for t in range(w))
OMISSIONS = tuple(product(range(2), range(3)))
SOURCE_SEEDS = (14220263000, 14220263001, 14220263002)
NULL_SEED_BASE = 14220264000
EYE_SEEDS = (14220265000, 14220265001)
PACKETS = 24
FULL_NULL_PAIRS = 6
BIT_COUNTS = tuple(bin(n).count("1") for n in range(1 << 9))


def arm_name(arm):
    w, h, t = arm
    return f"{w}/{h}/{t}"


def project_windows(bodies, positions, h, t, w):
    kept = tuple(k for k in range(w) if k != t)
    for body, allowed in zip(bodies, positions):
        head = 1 - h
        tails = {b: tuple(body[b + k] for k in kept) for b in {b for _, b in allowed}}
        yield tuple((a, b, (body[a + head],) + tails[b]) for a, b in allowed)


def evaluate_arm(bodies, allowed, arm, exhaustive):
    w, h, t = arm
    panels = tuple(project_windows(bodies, allowed, h, t, w))
    early = {}
    for i, entries in enumerate(panels[:TRAIN]):
        for a, b, key in entries:
            observed = early.setdefault(key, [0, 0])
            observed[0] |= 1 << i
            observed[1] |= 1 << (b - a - 4)
    selected = min(early, key=lambda x: (-BIT_COUNTS[early[x][0]],
                                         -BIT_COUNTS[early[x][1]], x))
    hits = tuple(tuple((a, b) for a, b, key in panel if key == selected)
                 for panel in panels)
    score, parts = grade(hits[TRAIN:], w)
    result = {"key": selected, "hits": hits, "score": score, "participating": parts,
              "training_menu": len(early)}
    if exhaustive:
        candidates = defaultdict(lambda: [list() for _ in panels[TRAIN:]])
        for i, entries in enumerate(panels[TRAIN:]):
            for a, b, key in entries:
                candidates[key][i].append((a, b))
        counts = Counter()
        for key, candidate in candidates.items():
            qualified = grade(candidate, w)[0][0]
            counts[qualified] += 1
        result["all_held_out"] = {
            "qualifying_panel_counts": dict(sorted(counts.items())),
            "shared_with_training": sum(key in early for key in candidates),
        }
    return result


def evaluate(bodies, windows, exhaustive=False):
    return {arm_name(arm): evaluate_arm(bodies, windows[arm[0]], arm, exhaustive)
            for arm in ARMS}


def independent_arm(texts, arm, exhaustive=False):
    w, h, t = arm
    map_positions = {}
    pool = {}
    for i, text in enumerate(texts):
        if i >= TRAIN and not exhaustive:
            continue
        spotted = defaultdict(list)
        for start, tail_positions in route(w, i).items():
            hd = text[start + 1 - h]
            for end in tail_positions:
                suffix = text[end:end + w]
                key = hd + suffix[:t] + suffix[t + 1:]
                spotted[key].append((start, end))
        map_positions[i] = spotted
        if i < TRAIN:
            for key, hit in spotted.items():
                support = pool.setdefault(key, [0, set()])
                support[0] += 1
                support[1].update(end - start for start, end in hit)
    top = max((a, len(ds)) for a, ds in pool.values())
    key = min(k for k, (a, ds) in pool.items() if (a, len(ds)) == top)
    hits = []
    for i, text in enumerate(texts):
        if i in map_positions:
            hits.append(tuple(sorted(map_positions[i].get(key, ()))))
            continue
        matches = []
        for start, tails in route(w, i).items():
            if text[start + 1 - h] != key[0]:
                continue
            for end in tails:
                suffix = text[end:end + w]
                if suffix[:t] + suffix[t + 1:] == key[1:]:
                    matches.append((start, end))
        hits.append(tuple(sorted(matches)))
    parts = tuple(independent_stats(b, w) for b in hits[TRAIN:])
    score = (sum(bool(part) for part, _ in parts), sum(len(part) for part, _ in parts),
             sum(bool(n) for _, n in parts), sum(n for _, n in parts))
    result = {"key": tuple(map(ord, key)), "hits": tuple(hits), "score": score,
              "participating": tuple(part for part, _ in parts), "training_menu": len(pool)}
    if exhaustive:
        keys = set().union(*(set(map_positions[i]) for i in range(TRAIN, len(texts))))
        qualified = Counter(sum(bool(independent_stats(map_positions[i].get(k, ()), w)[0])
                                for i in range(TRAIN, len(texts))) for k in keys)
        result["all_held_out"] = {
            "qualifying_panel_counts": dict(sorted(qualified.items())),
            "shared_with_training": len(keys & pool.keys()),
        }
    return result


def replay_projected(bodies, observed, exhaustive=False):
    texts = tuple("".join(map(chr, body)) for body in bodies)
    for arm in ARMS:
        name = arm_name(arm)
        assert observed[name] == independent_arm(texts, arm, exhaustive), name


def project_score(observed):
    return max(arm["score"] for arm in observed.values())


def varied_packet(planted, decoys, marker, layouts, moves, chart, omission, rng, masks):
    h, t = omission
    head, tail = marker
    used = {*head, *tail, *(glyph for slots in chart.values() for glyph in slots)}
    extra = rng.sample(sorted(set(range(83)) - used), 6)
    head_alias = (head[h], *extra[:3])
    tail_alias = (tail[t], *extra[3:])
    inverse = dict.fromkeys(head_alias, head[h]) | dict.fromkeys(tail_alias, tail[t])
    plants_out = []
    decoys_out = []
    used_aliases = []
    for raw, control, layout, movement, mask in zip(planted, decoys, layouts, moves, masks):
        starts = (rng.randrange(4), rng.randrange(4))
        plant = list(raw)
        decoy = list(control)
        for j, ((a, b, _), moved) in enumerate(zip(layout, movement["destinations"])):
            assert raw[a + h] == control[a + h] == head[h]
            assert raw[b + t] == control[moved + t] == tail[t]
            plant[a + h] = decoy[a + h] = head_alias[(starts[0] + j) % 4]
            plant[b + t] = decoy[moved + t] = tail_alias[(starts[1] + j) % 4]
        assert len(raw) == len(control) == len(plant) == len(decoy)
        assert Counter(plant) == Counter(decoy) and no_doubles(plant) and no_doubles(decoy)
        assert all(plant[cell] == decoy[cell] == raw[cell] for cell in mask)
        assert tuple(inverse.get(g, g) for g in plant) == raw
        assert tuple(inverse.get(g, g) for g in decoy) == control
        used_aliases.append(starts)
        plants_out.append(tuple(plant))
        decoys_out.append(tuple(decoy))
    return tuple(plants_out), tuple(decoys_out), (head_alias, tail_alias), used_aliases


def genuine(observed, layouts, marker, omission):
    head, tail = marker
    h_variable, t_variable = omission
    for arm in ARMS:
        w, h, t = arm
        if h != h_variable:
            continue
        selected = observed[arm_name(arm)]
        if selected["score"][0] < 3:
            continue
        for offset in range(4 - w):
            tail_slots = [offset + l for l in range(w) if l != t]
            if t_variable in tail_slots:
                continue
            true_key = (head[1 - h],) + tuple(tail[l] for l in tail_slots)
            if selected["key"] != true_key:
                continue
            hits = tuple(tuple((a, b + offset) for a, b, _ in layout if (a, b + offset) in reported)
                         for layout, reported in zip(layouts[TRAIN:], selected["hits"][TRAIN:]))
            if grade(hits, w)[0][0] >= 3:
                return True
    return False


def unsupported_panels(words, packet_index, windows):
    unavailable = []
    for i, (count, allowed) in enumerate(zip(COUNTS, windows[3])):
        a = (packet_index * len(ORDER) + i) * BODY_WORDS
        token_lengths = {len(word) for word in words[a + BACKGROUND_WORDS:a + BODY_WORDS]}
        candidates = [(a, b) for a, b in allowed if 4 <= b - a - 2 <= 9
                      and b - a - 2 in token_lengths]
        if not candidates or count == 2 and not any(
                b + 3 <= c and b - a != d - c for (a, b), (c, d) in combinations(candidates, 2)):
            unavailable.append({"panel": ORDER[i],
                                "available_lengths": sorted(token_lengths.intersection(range(4, 10)))})
    return unavailable


def fixture_stream(masks, windows, count, source_first=PLANTS, seeds=SOURCE_SEEDS,
                   words=None):
    if words is None:
        words = verse_words()
    rng, decoy_rng, aliases = map(Random, seeds)
    for j in range(count):
        omission = OMISSIONS[j % len(OMISSIONS)]
        unavailable = unsupported_panels(words, source_first + j, windows)
        try:
            raw, layouts, marker, chart = generate_packet(words, source_first + j, windows, rng)
        except IndexError:
            if not unavailable:
                raise
            yield None, None, {"packet": j + 1, "omission": omission, "unavailable": unavailable}
            continue
        assert not unavailable
        control, moves = decoy_packet(raw, layouts, marker, masks, decoy_rng)
        checks = verify_plant(raw, chart, marker, layouts)
        plant, decoy, slots, starts = varied_packet(raw, control, marker, layouts, moves,
                                                    chart, omission, aliases, masks)
        yield plant, decoy, {"packet": j + 1, "layouts": layouts, "marker": marker,
                             "chart": chart, "omission": omission, "alias_slots": slots,
                             "alias_starts": starts, "moves": moves,
                             "original_transforms_replayed": checks}


def new_nulls(bodies, masks, windows, observed, seeds):
    free = free_positions(masks)
    source = [tuple(body[c] for c in cells) for body, cells in zip(bodies, free)]
    counts = [Counter(body) for body in bodies]
    offsets = [rotations(body, cells, vec) for body, cells, vec in zip(bodies, free, source)]
    result = {"rotation_legal_offset_counts": list(map(len, offsets))}
    for kind, seed in zip(("shuffle", "rotation"), seeds):
        rng = Random(seed)
        scores = []
        cap = None
        for j in range(DRAWS):
            packet = []
            for i, body in enumerate(bodies):
                cells, vec = free[i], source[i]
                if kind == "shuffle":
                    try:
                        move, _ = shuffle_body(body, cells, vec, rng)
                    except RuntimeError as error:
                        cap = {"draw": j + 1, "panel": ORDER[i], "error": str(error)}
                        break
                else:
                    shift = rng.choice(offsets[i])
                    move = rebuild(body, cells, vec[shift:] + vec[:shift])
                assert len(move) == len(body) and no_doubles(move) and Counter(move) == counts[i]
                assert all(move[cell] == body[cell] for cell in masks[i])
                packet.append(move)
            if cap:
                break
            selected = evaluate(packet, windows)
            replay_projected(packet, selected)
            scores.append(project_score(selected))
        result[kind] = {"seed": seed, "scores": scores,
                        "tail": None if cap else inclusive_tail(observed, scores)}
        if cap:
            result[kind]["cap"] = cap
    return pack(result)


def calibration(masks, windows):
    rows = []
    for plant, decoy, row in fixture_stream(masks, windows, PACKETS):
        if "unavailable" in row:
            rows.append(row)
            continue
        for name, bodies in (("plant", plant), ("decoy", decoy)):
            selected = evaluate(bodies, windows)
            replay_projected(bodies, selected)
            score = project_score(selected)
            row[name] = {"score": score, "structural_call": score[0] >= 3, "selected": selected}
            if name == "plant":
                row[name]["true_call"] = genuine(selected, row["layouts"], row["marker"],
                                                  row["omission"])
        rows.append(row)
    return rows


def sensitivity(start, stop, masks, windows):
    previous = json.loads((OUT / "exposure_calibration.json").read_text(encoding="utf-8"))["rows"]
    started = utc()
    timer = perf_counter()
    rows = []
    for j, (plant, decoy, fixture) in enumerate(fixture_stream(masks, windows, stop)):
        if j < start:
            continue
        row = {"packet": j + 1, "omission": fixture["omission"]}
        if "unavailable" in fixture:
            row["unavailable"] = fixture["unavailable"]
        else:
            for a, (name, bodies) in enumerate((("plant", plant), ("decoy", decoy))):
                selected = evaluate(bodies, windows)
                assert json.loads(json.dumps(selected)) == previous[j][name]["selected"]
                score = project_score(selected)
                seed = NULL_SEED_BASE + 4 * j + 2 * a
                nulls = new_nulls(bodies, masks, windows, score, (seed, seed + 1))
                row[name] = {
                    "score": score, "structural_call": score[0] >= 3, "p_pass": passes_tails(nulls),
                    "true_call": previous[j][name].get("true_call", False), "nulls": nulls,
                }
        rows.append(row)
        print(f"{utc()} projected sensitivity packet {j + 1}: "
              f"{row.get('plant', {}).get('p_pass')}", flush=True)
        save(f"exposure_nulls_{start:02}_{stop:02}.json", {
            "started_utc": started, "last_completed_utc": utc(),
            "elapsed_seconds": perf_counter() - timer, "rows": rows,
        })


def eye(masks, windows):
    bodies = read_eye_bodies()
    physical, coordinates = load_physical()
    assert physical == bodies
    selected = evaluate(bodies, windows, exhaustive=True)
    replay_projected(physical, selected, exhaustive=True)
    records = {}
    for arm in ARMS:
        name = arm_name(arm)
        w, h, t = arm
        records[name] = []
        for i, hits in enumerate(selected[name]["hits"]):
            for a, b in hits:
                head = a + 1 - h
                tail = tuple(b + k for k in range(w) if k != t)
                coords = [coordinates[i][cell] for cell in (head, *tail)]
                assert selected[name]["key"] == tuple(physical[i][cell] for cell in (head, *tail))
                records[name].append((i, a, b, coords))
    score = project_score(selected)
    return {"selected": selected, "score": score, "selected_physical_coordinates": records,
            "nulls": new_nulls(bodies, masks, windows, score, EYE_SEEDS)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("calibration", "sensitivity", "eye"))
    parser.add_argument("start", type=int, nargs="?", default=0)
    parser.add_argument("stop", type=int, nargs="?", default=FULL_NULL_PAIRS)
    args = parser.parse_args()
    started = utc()
    timer = perf_counter()
    masks = atlas_masks()
    windows = geometry(masks)
    check_geometry(masks, windows)
    if args.mode == "sensitivity":
        assert 0 <= args.start < args.stop <= FULL_NULL_PAIRS
        sensitivity(args.start, args.stop, masks, windows)
        return
    if args.mode == "calibration":
        rows = calibration(masks, windows)
        supported = [row for row in rows if "unavailable" not in row]
        result = {"rows": rows, "seeds": SOURCE_SEEDS,
                  "unsupported": len(rows) - len(supported),
                  "true_calls": sum(row["plant"]["true_call"] for row in supported),
                  "plant_structural_calls": sum(row["plant"]["structural_call"] for row in supported),
                  "decoy_structural_calls": sum(row["decoy"]["structural_call"] for row in supported)}
    else:
        result = eye(masks, windows)
    save(f"exposure_{args.mode}.json", {"started_utc": started, "finished_utc": utc(),
                                       "elapsed_seconds": perf_counter() - timer, **result})
    print(f"{utc()} completed projected {args.mode}", flush=True)


if __name__ == "__main__":
    main()
