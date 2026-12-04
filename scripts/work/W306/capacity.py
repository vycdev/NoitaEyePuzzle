"""Order-independent histogram support for the fixed source pair."""

from collections import Counter
import json
from itertools import permutations, product
import random
from time import perf_counter

from scripts.work.W306 import replay, screen as base

PLANT_SEED = 30610
SIDES = ("up", "down")


def hall(neighbors):
    """Enumerate all subsets and return the smallest deficient witness."""
    masks = [sum(1 << label for label in labels) for labels in neighbors]
    unions = [0] * (1 << len(masks))
    sizes = [0] * len(unions)
    smallest = None
    for subset in range(1, len(unions)):
        bit = subset & -subset
        remainder = subset ^ bit
        unions[subset] = unions[remainder] | masks[bit.bit_length() - 1]
        sizes[subset] = sizes[remainder] + 1
        if sizes[subset] > bin(unions[subset]).count("1"):
            if smallest is None or sizes[subset] < sizes[smallest]:
                smallest = subset
    if smallest is None:
        return None
    members = tuple(i for i in range(len(masks)) if smallest & (1 << i))
    labels = sorted(set().union(*(set(neighbors[i]) for i in members)))
    assert len(labels) < len(members)
    return members, labels


def maximum_matching(neighbors):
    owner = {}

    def augment(tag, seen):
        for glyph in neighbors[tag]:
            if glyph in seen:
                continue
            seen.add(glyph)
            previous = owner.get(glyph)
            if previous is None or augment(previous, seen):
                owner[glyph] = tag
                return True
        return False

    for tag in range(len(neighbors)):
        augment(tag, set())
    return {tag: glyph for glyph, tag in owner.items()}


def support(demand, supply):
    assert len(demand) == len(supply)
    tags = sorted(set().union(*(set(region) for region in demand)))
    compatible = [tuple(glyph for glyph in range(83)
                        if all(have[glyph] >= want[tag] for want, have in zip(demand, supply)))
                  for tag in tags]
    assignment = maximum_matching(compatible)
    deficient = hall(compatible)
    fits = len(assignment) == len(tags)
    assert fits == (deficient is None)
    if len(demand) == 1:
        required = sorted(demand[0].values(), reverse=True)
        available = sorted((*supply[0].values(), *([0] * (83 - len(supply[0])))), reverse=True)
        assert fits == all(a <= b for a, b in zip(required, available))
    result = {"compatible": fits, "matching_size": len(assignment), "tags": len(tags),
              "empty_candidate_tags": [tag for i, tag in enumerate(tags) if not compatible[i]]}
    if fits:
        assert len(set(assignment.values())) == len(tags)
        for i, glyph in assignment.items():
            assert all(have[glyph] >= want[tags[i]] for want, have in zip(demand, supply))
        result["matching"] = [[tags[i], glyph] for i, glyph in sorted(assignment.items())]
    else:
        subset, candidates = deficient
        recomputed = [glyph for glyph in range(83)
                      if any(all(have[glyph] >= want[tags[i]] for want, have in zip(demand, supply))
                             for i in subset)]
        assert recomputed == candidates and len(candidates) < len(subset)
        result["hall"] = {
            "tags": [tags[i] for i in subset], "labels": candidates,
            "deficit": len(subset) - len(candidates),
            "demands": [[want[tags[i]] for want in demand] for i in subset],
        }
    return result


def demands(source, law):
    tags = base.encode_tags(source, law)
    return tuple(Counter(line) for line in (tags[:base.HEAD_LENGTH], tags[base.HEAD_LENGTH:]))


def controls(source):
    rng = random.Random(PLANT_SEED)
    witnesses = []
    competing = ((3,), (3,))
    assert hall(competing) == ((0, 1), [3]) and len(maximum_matching(competing)) == 1
    for law, separate, i in product(base.LAWS, (False, True), range(4)):
        h, t = demands(source, law)
        demand = (h, t) if separate else (h + t,)
        tags = sorted(set(h) | set(t))
        labels = rng.sample(range(83), len(tags) + 10)
        plant = dict(zip(tags, labels))
        supply = [Counter({plant[tag]: count for tag, count in region.items()}) for region in demand]
        for have in supply:
            have.update(labels[len(tags):len(tags) + i])
        positive = support(demand, supply)
        assert positive["compatible"]
        altered = [region.copy() for region in supply]
        most_used = max(demand[0], key=demand[0].get)
        altered[0][plant[most_used]] -= 1
        negative = support(demand, altered)
        assert not negative["compatible"]
        assert most_used in negative["hall"]["tags"]
        witnesses.append({"law": law, "separate": separate, "modified_tag": most_used,
                          "positive": positive, "negative": negative})
    return witnesses


def main():
    start, begun = base.utc(), perf_counter()
    source = base.load_source((base.ROOT / base.SOURCE_PATH).read_bytes())
    plants = controls(source)
    bodies, starts, records = base.load_target((base.ROOT / base.TRIGRAMS).read_bytes())
    atlas = (base.ROOT / base.ATLAS).read_text()
    legs = base.atlas_rows(atlas)
    originals, _ = base.frames_for({p: len(bodies[p]) for p in base.NAMES}, starts, legs)
    geometry, _ = replay.audit_geometry(
        (base.ROOT / base.MESSAGES).read_bytes(), atlas, base.NAMES, records, starts, originals)
    post = {p: Counter(body[base.MASK:]) for p, body in bodies.items()}
    whole = {p: Counter(body) for p, body in bodies.items()}
    rails = {p: {side: Counter(cell.value for cell in cells[base.MASK:] if cell.orientation == side)
                 for side in SIDES} for p, cells in geometry.items()}
    origins = {(p, q): [] for p, q in permutations(base.NAMES, 2)}
    for label, (first, second) in legs:
        origins[first[0], second[0]].append(label + ".1")
        origins[second[0], first[0]].append(label + ".2")
    results = {}
    for law in base.LAWS:
        h, t = demands(source, law)
        full = (h + t,)
        local = []
        for panel in base.NAMES:
            for region, capacities in (("post_opening", post[panel]), ("full_body", whole[panel])):
                for contents, requirements in (("pair", full), ("head", (h,)), ("tail", (t,))):
                    local.append({"panel": panel, "inventory": region, "contents": contents,
                                  **support(requirements, (capacities,))})
        parallel = [{"panel": panel, "head_side": side,
                     **support((h, t), (rails[panel][side], rails[panel][opposite]))}
                    for panel in base.NAMES for side, opposite in (SIDES, SIDES[::-1])]
        remote = [{"head_panel": p, "tail_panel": q, "atlas": origins[p, q],
                   **support((h, t), (post[p], post[q]))} for p, q in origins]
        results[law] = {"local": local, "parallel": parallel, "remote": remote,
                        "demand": [sorted(h.items()), sorted(t.items())]}
    output = {"start_utc": start, "end_utc": base.utc(), "seconds": perf_counter() - begun,
              "plant_seed": PLANT_SEED, "controls": plants, "target": results}
    (base.RESULTS / "capacity.json").write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n")

    print(json.dumps({
        "seconds": output["seconds"],
        "counts": {law: {
            "local": dict(Counter(f"{row['inventory']}_{row['contents']}"
                                  for row in result["local"] if row["compatible"])),
            "parallel": sum(row["compatible"] for row in result["parallel"]),
            "remote": sum(row["compatible"] for row in result["remote"]),
            "atlas": sum(len(row["atlas"]) for row in result["remote"] if row["compatible"]),
        } for law, result in results.items()},
    }))


if __name__ == "__main__":
    main()
