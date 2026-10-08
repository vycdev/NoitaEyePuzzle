import json
from collections import Counter
from pathlib import Path

P = 83

def order(a):
    if a % P == 0:
        return 0
    x, k = 1, 0
    while True:
        x = (x * a) % P
        k += 1
        if x == 1:
            return k

def cycle_lengths(images):
    seen = set()
    lengths = []
    for x in range(len(images)):
        if x in seen:
            continue
        y, n = x, 0
        while y not in seen:
            seen.add(y)
            y = images[y]
            n += 1
        lengths.append(n)
    return sorted(lengths)

all_affine = []
shapes = Counter()
for a in range(1, P):
    for b in range(P):
        images = [(a*x + b) % P for x in range(P)]
        lengths = cycle_lengths(images)
        mult_order = order(a)
        if a == 1:
            predicted = [P] if b else [1] * P
        else:
            predicted = sorted([1] + [mult_order] * ((P-1)//mult_order))
        assert lengths == predicted, (a,b,lengths,predicted)
        assert len(set(images)) == P
        shapes[tuple(Counter(lengths).items())] += 1
        all_affine.append((a,b,lengths,mult_order))

# Locate concrete positive controls for the requested order classes.
positives = {"identity": next(x for x in all_affine if x[0] == 1 and x[1] == 0),
             "translation_83": next(x for x in all_affine if x[0] == 1 and x[1] == 1)}
for d in (2,41,82):
    positives[f"multiplier_order_{d}"] = next(x for x in all_affine if x[0] != 1 and x[3] == d)

# This permutation has a 3-cycle; it cannot be an affine context action on 83 cosets.
null_images = list(range(P))
null_images[0], null_images[1], null_images[2] = 1, 2, 0
null_lengths = cycle_lengths(null_images)
allowed_cycle_lengths = {1,2,41,82,83}
null_rejected = any(n not in allowed_cycle_lengths for n in null_lengths)
assert null_lengths == [1] * 80 + [3]
assert null_rejected

result = {
    "field_order": P,
    "affine_maps_checked": len(all_affine),
    "cycle_type_formula_matches_all": True,
    "cycle_length_union": sorted({n for _,_,ls,_ in all_affine for n in ls}),
    "positive_witnesses": {
        name: {"a": a, "b": b, "cycle_histogram": dict(sorted(Counter(ls).items())), "multiplier_order": d}
        for name, (a,b,ls,d) in positives.items()
    },
    "null_control": {"cycle_histogram": dict(sorted(Counter(null_lengths).items())), "contains_forbidden_3_cycle": True, "rejected": null_rejected},
    "scope": "Synthetic group-action control only. No Eye data, corpus, raw messages, protected fixtures or ninth message read."
}
Path("results/stateful_next_invariant_v1/SYNTHETIC_RESULT.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(json.dumps(result, indent=2))
