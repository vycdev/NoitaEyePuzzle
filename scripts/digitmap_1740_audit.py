"""Independently check the DIGITMAP1740 observed and planted membership receipts."""
import ctypes
from itertools import permutations, product
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/digitmap_1740_20261124"
GEN = ROOT / "generated/digitmap_1740"
AXES = tuple(permutations(range(3)))
VECTORS = tuple(product(range(5), repeat=3))


def read(name):
    return json.loads((OUT / f"{name}.json").read_bytes())


def determinant(a, b, c):
    return (a[0] * (b[1]*c[2] - b[2]*c[1])
            - a[1] * (b[0]*c[2] - b[2]*c[0])
            + a[2] * (b[0]*c[1] - b[1]*c[0])) % 5


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def in_group(group, arrows):
    if not arrows:
        return True
    if group == "G4-125":
        a, b = arrows[0]
        return any(all((m*(x-a) + b-y) % 125 == 0 for x, y in arrows)
                   for m in range(1, 125) if math.gcd(m, 125) == 1)

    left, right = zip(*((VECTORS[x], VECTORS[y]) for x, y in arrows))
    src, dst = list(zip(*left)), list(zip(*right))
    if group == "G1":
        return any(all(len({(x-y) % 5 for x, y in zip(src[j], dst[i])}) == 1
                       for i, j in enumerate(axis)) for axis in AXES)
    if group == "G2":
        return any(all(len(set(zip(src[j], dst[i]))) == len(set(src[j])) == len(set(dst[i]))
                       for i, j in enumerate(axis)) for axis in AXES)
    if group == "G2S":
        # Fiber sizes forbid any axis reordering. The truncated a=3 plane is
        # b=0 in full and b=1 at c<3, which describes every permissible block.
        fibers = [(0, 0, 0, 1, 2), (0, 1, 2, 2, 2), (0, 0, 0, 1, 1)]
        return all(len(set(zip(x, y))) == len(set(x)) == len(set(y))
                   and all(fibers[i][a] == fibers[i][b] for a, b in zip(x, y))
                   for i, (x, y) in enumerate(zip(src, dst)))

    assert group == "G3"
    differences = [tuple((a-b) % 5 for a, b in zip(x, left[0])) for x in left[1:]]
    choices = []
    for col in dst:
        choices.append([
            v for v in VECTORS[1:]
            if all((dot(v, d) - y + col[0]) % 5 == 0 for d, y in zip(differences, col[1:]))
        ])
    return any(determinant(*rows) != 0 for rows in product(*choices))


def main():
    footprint = ctypes.CDLL(str(GEN / "footprint.dylib")).sh1723_footprint_limit
    footprint.restype = ctypes.c_uint64
    assert footprint() == 5 * 2**30
    pilot = read("PILOT")
    measured = read("EYE")
    stage0 = read("STAGE0")
    counts = dict(full_eye_maps=0, minimal_rejections=0, strict_subsets=0, pilot_maps=0)
    for group, result in measured["groups"].items():
        observed = []
        for w in stage0["candidates"]:
            fits = in_group(group, w["arrows"])
            counts["full_eye_maps"] += 1
            if fits:
                observed.append(w["id"])
                continue
            witness = result["minimal_rejections"][str(w["id"])]
            assert all(arrow in w["arrows"] for arrow in witness) and not in_group(group, witness)
            counts["minimal_rejections"] += 1
            for i in range(len(witness)):
                assert in_group(group, witness[:i] + witness[i+1:])
                counts["strict_subsets"] += 1
        assert observed == result["eye_fit_ids"]
        for w in pilot[group]["plant_rows"]:
            for row in w["trials"]:
                assert (bool(row["arrows"]) and in_group(group, row["arrows"])) == row["draw"]["fits"][group]
                counts["pilot_maps"] += 1
        n = measured["replicates_per_null"]
        for field, eye in (("common_null", result["eye_fit_count"]),
                           ("common_backbone_null", result["backbone_fit_count"])):
            entry = result[field]
            histogram = entry["histogram"]
            assert sum(histogram.values()) == n
            assert entry["ties"] == histogram.get(str(eye), 0)
            exceedances = sum(c for k, c in histogram.items() if int(k) >= eye)
            assert entry["at_least"] == exceedances
            assert entry["p"] == (1 + exceedances) / (1 + n)
            assert entry["bonferroni_p"] == min(1, entry["p"]*len(measured["powered"]))
    print(json.dumps(counts, sort_keys=True))


if __name__ == "__main__":
    main()
