"""Find exactly which saved-map subsets can occupy an entire four-chart clique."""

import json
from collections import Counter
from itertools import combinations
from time import process_time

from run import load_eye, save
from seven import native
from triangles import RESULTS


def main():
    start = process_time()
    maps, hashes = load_eye()
    triples = [set(row["maps"]) for row in json.loads((RESULTS / "triangles.json").read_text())["triples"]]
    candidates = {}
    for family in combinations(triples, 4):
        counts = Counter(index for triple in family for index in triple)
        if len(counts) != 6 or set(counts.values()) != {2}:
            continue
        if any(len(left & right) != 1 for left, right in combinations(family, 2)):
            continue
        candidates.setdefault(tuple(sorted(counts)), []).append([sorted(triple) for triple in family])

    slots = tuple(combinations(range(4), 2))
    examined = []
    for indices, families in sorted(candidates.items()):
        row = native(83, 4, slots, [maps[index] for index in indices], 10)
        examined.append({"maps": indices, "triangle_families": families, **row})
        print(indices, row["status"], row.get("replayed_arrows"))
    save("four_chart_cliques.json", {"input_sha256": hashes, "four_face_subsets": 330, "rows": examined,
                                     "python_cpu_s": process_time() - start})


if __name__ == "__main__":
    main()
