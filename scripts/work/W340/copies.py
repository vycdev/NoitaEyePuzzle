"""Certify conditional exact atlas copies without assigning any chart ranks."""

import argparse
import itertools
import json
import random
import re
import signal
import subprocess
import sys
import time
from collections import Counter
from typing import NamedTuple

import replay
import trial

sys.path.insert(0, str(trial.ROOT / "scripts/work/W170"))
from chart_proofs import add_scaled, reduce_row

FIELD = 83
ATLAS = trial.ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
NAMES = trial.NAMES
ARMS = ("fixed", "free")
GROUPS = ("P01–P05", "P06–P18", "all")
WALL_LIMIT = 360
ALTERED_BODIES = ("west1", "east4")


class Routing(NamedTuple):
    route: str
    phase: int
    start: int
    shared: bool

    def bits(self):
        return {"printed": trial.PINS, "reversed": trial.PINS[::-1], "alternating": "01"}[self.route]


CONFIGS = tuple(
    Routing(route, phase, start, shared)
    for route in ("printed", "reversed", "alternating")
    for phase in range(2 if route == "alternating" else 30)
    for start in (1, 2)
    for shared in ((False,) if route == "alternating" else (False, True))
)


def atlas_windows():
    parser = re.compile(
        r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)"
        r" \| (-?\d+) \| (\d+) \| (\d+)/(\d+) \| (\d+) \|"
    )
    names = {name[0].upper() + name[-1]: name for name in NAMES}
    windows = {}
    metadata = {}
    for line in ATLAS.read_text(encoding="utf-8").splitlines():
        match = parser.match(line)
        if match:
            window, a, i, j, b, k, l, shift, length, distinct, repeats, equal = match.groups()
            i, j, k, l, shift, length, distinct, repeats, equal = map(
                int, (i, j, k, l, shift, length, distinct, repeats, equal)
            )
            assert j - i == l - k == length == distinct + repeats and k - i == shift
            windows[window] = tuple(((names[a], x), (names[b], y))
                                    for x, y in zip(range(i, j), range(k, l)))
            metadata[window] = (distinct, equal)
    assert tuple(windows) == tuple(f"P{i:02}" for i in range(1, 19))
    values = tuple(windows.values())
    for group, members in zip(GROUPS, (values[:5], values[5:], values)):
        windows[group] = tuple(dict.fromkeys(edge for window in members for edge in window))
    return windows, metadata


def routes(raw, config):
    info = {}
    bits = config.bits()
    for name, row in raw.items():
        next_k, previous = [0, 0], [None, None]
        for i in range(config.start, len(row)):
            j = int(bits[(i - config.start + config.phase) % len(bits)])
            h = 0 if config.shared else j
            info[name, i - 1] = (i, previous[h], j, next_k[j])
            previous[h] = i
            next_k[j] += 1
    return info


def reverse_endpoint(cell, config):
    name, body_index = cell
    bits = config.bits()
    t = body_index + 1 - config.start
    if t < 0:
        return None
    j = int(bits[(config.phase + t) % len(bits)])
    k = sum(bits[(config.phase + i) % len(bits)] == str(j) for i in range(t))
    previous = next((i + config.start for i in range(t - 1, -1, -1)
                     if config.shared or bits[(config.phase + i) % len(bits)] == str(j)), None)
    return t + config.start, previous, j, k


def observed_endpoint(cell, route, raw, layout, lookup):
    assert route is not None
    i, predecessor, j, k = route
    assert i == cell[1] + 1
    if predecessor is None:
        return None
    name = cell[0]
    if layout is None:
        current, prior = raw[name][i], raw[name][predecessor]
    else:
        current = replay.base5(layout[name][i][3])
        prior = replay.base5(layout[name][predecessor][3])
    return (lookup[current], lookup[prior], j, k, NAMES.index(name))


def equation(a, b, size, modulus, arm):
    if a is None or b is None:
        return None
    g, p, j, k, name = a
    h, q, m, l, other = b
    entries = [(g, 1), (p, -1), (h, -1), (q, 1)]
    rhs = ((1 + 2 * j) * k - (1 + 2 * m) * l) % modulus
    if arm == "free":
        entries += [(size + j, -k), (size + m, l),
                    (size + 2 + 2 * name + j, -1), (size + 2 + 2 * other + m, 1)]
        rhs = 0
    row = {}
    for c, v in entries:
        row[c] = (row.get(c, 0) + v) % modulus
    return {c: v for c, v in row.items() if v}, rhs


def independent_equation(left, right, size, modulus, arm):
    if left is None or right is None:
        return None
    counts = Counter()
    constant = 0
    for sign, (current, prior, rail, k, body) in zip((1, -1), (left, right)):
        counts[current] += sign
        counts[prior] -= sign
        if arm == "fixed":
            constant -= sign * (k if rail == 0 else 3 * k)
        else:
            counts[size + rail] -= sign * k
            counts[size + 2 + body * 2 + rail] -= sign
    return {col: value % modulus for col, value in counts.items() if value % modulus}, -constant % modulus


def build_systems(raw, layout, lookup, edges, config, modulus):
    by_cell = routes(raw, config)
    used = {c for edge in edges for c in edge}
    forward, reverse = {}, {}
    for cell in used:
        a = by_cell.get(cell)
        b = reverse_endpoint(cell, config)
        assert a == b
        forward[cell] = observed_endpoint(cell, a, raw, None, lookup) if a is not None else None
        reverse[cell] = observed_endpoint(cell, b, raw, layout, lookup) if b is not None else None
    systems = {}
    for arm in ARMS:
        producer, verifier = {}, {}
        for i, (a, b) in enumerate(edges):
            eq = equation(forward[a], forward[b], len(lookup), modulus, arm)
            ref = independent_equation(reverse[a], reverse[b], len(lookup), modulus, arm)
            assert eq == ref
            if eq is not None:
                producer[i], verifier[i] = eq, ref
        systems[arm] = producer, verifier
    return systems


def certify(equations, size, modulus):
    basis = {}
    for index, (vector, scalar) in equations.items():
        row, provenance = vector.copy(), {index: 1}
        rhs = reduce_row(row, scalar, provenance, basis, modulus)
        if not row:
            if rhs:
                return {"kind": "inconsistent", "terms": sorted(provenance.items())}
            continue
        column = min(row)
        inverse = pow(row[column], -1, modulus)
        basis[column] = ({c: v * inverse % modulus for c, v in row.items()}, rhs * inverse % modulus,
                         {c: v * inverse % modulus for c, v in provenance.items()})

    # Equal signatures imply an equality in every affine solution. No assignment
    # to the free variables or to any chart rank is made.
    seen = {}
    for label in range(size):
        row, provenance = {label: 1}, {}
        rhs = reduce_row(row, 0, provenance, basis, modulus)
        signature = tuple(sorted(row.items())), rhs
        if signature in seen:
            previous, proof = seen[signature]
            add_scaled(provenance, proof, -1, modulus)
            return {"kind": "tie", "columns": (previous, label), "terms": sorted(provenance.items())}
        seen[signature] = (label, provenance)
    return None


def verify(proof, equations, modulus):
    vector = Counter()
    rhs = 0
    indices = set()
    for index, factor in proof["terms"]:
        assert index not in indices and 0 < factor < modulus
        indices.add(index)
        row, value = equations[index]
        vector.update({c: v * factor for c, v in row.items()})
        rhs += value * factor
    residue = {k: v % modulus for k, v in vector.items() if v % modulus}
    assert indices
    if proof["kind"] == "inconsistent":
        assert not residue and rhs % modulus
    else:
        a, b = proof["columns"]
        assert a != b and residue == {a: 1, b: modulus - 1} and rhs % modulus == 0


def write_reference(out, equations, field, glyphs, arm):
    width = glyphs + (2 + 2 * len(NAMES) if arm == "free" else 0)
    print(field, len(equations), width, glyphs, file=out)
    for row, rhs in equations.values():
        print(len(row), *(v for item in row.items() for v in item), rhs, file=out)


def equation_value(row, solution, modulus):
    values, rhs = row
    return (sum(solution[c] * coeff for c, coeff in values.items()) - rhs) % modulus


def encode_source(source, inverse_chart, config, slopes, origins, modulus, headers):
    chart = {v: k for k, v in enumerate(inverse_chart)}
    bits = config.bits()
    encoded = {}
    for name, chars in source.items():
        payload = list(headers[name])
        previous, k = [0, 0], [0, 0]
        for t, plain in enumerate(chars):
            j = int(bits[(t + config.phase) % len(bits)])
            h = 0 if config.shared else j
            current = (plain + previous[h] + slopes[j] * k[j] + origins[name][j]) % modulus
            payload.append(chart[current])
            previous[h] = current
            k[j] += 1
        encoded[name] = payload
    return encoded


def tiny_controls(reference, expected):
    outcomes = Counter()
    for field in (3, 5):
        names = NAMES[:2]
        for case in range(120):
            rng = random.Random(f"W340/copy/tiny/{field}/{case}")
            config = rng.choice(CONFIGS)
            glyphs = range(field)
            length = rng.randrange(6, 12)
            lookup = dict(enumerate(glyphs))
            matching = case % 2 == 0
            if matching:
                plain = [rng.randrange(field) for _ in range(length)]
                chart = rng.sample(list(glyphs), field)
                raw = encode_source(dict.fromkeys(names, plain), chart, config, (1, 3),
                                    dict.fromkeys(names, (0, 0)), field, dict.fromkeys(names, [0] * config.start))
                edges = [((names[0], k), (names[1], k)) for k in range(config.start - 1, len(raw[names[0]]) - 1)]
            else:
                raws = [[rng.randrange(field) for _ in range(length)] for _ in names]
                raw = dict(zip(names, raws))
                left = range(config.start - 1, length - 1)
                right = rng.sample(list(left), len(left))
                edges = [((names[0], i), (names[1], j)) for i, j in zip(left, right)]
            systems = build_systems(raw, None, lookup, edges, config, field)
            primary, independent = systems["fixed"]
            proof = certify(primary, field, field)
            count = sum(all(equation_value(row, coords, field) == 0 for row in independent.values())
                        for coords in itertools.permutations(glyphs))
            assert not (proof and count)
            if matching:
                assert count > 0
            if proof:
                verify(proof, independent, field)
            kind = proof["kind"] if proof else "open"
            outcomes[("feasible" if count else "infeasible") + "/" + kind] += 1
            write_reference(reference, independent, field, field, "fixed")
            expected.append(kind)
    return dict(outcomes)


def copy_sources(lengths, edges, config, rng):
    parent = {}

    def root(cell):
        while cell in parent:
            cell = parent[cell]
        return cell

    for a, b in edges:
        x, y = root(a), root(b)
        if x != y:
            parent[y] = x
    plain = {}
    for name, length in lengths.items():
        row = []
        for t in range(length - config.start):
            cell = root((name, t + config.start - 1))
            if cell not in plain:
                plain[cell] = rng.randrange(30)
            row.append(plain[cell])
        yield name, row


def full_controls(edges, reference, expected):
    lengths = json.loads((trial.RESULTS / "trial.json").read_text(encoding="utf-8"))["raw_lengths"]
    lookup = dict(enumerate(range(FIELD)))
    results = []
    for case in range(24):
        rng = random.Random(f"W340/copy/positive/{case}")
        route = ("printed", "reversed", "alternating")[case % 3]
        config = Routing(route, rng.randrange(2 if route == "alternating" else 30),
                         1 + (case // 3) % 2, route != "alternating" and bool((case // 6) % 2))
        arm = "fixed" if case < 12 else "free"
        slopes = (1, 3) if arm == "fixed" else tuple(rng.sample(range(4, FIELD), 2))
        origins = {n: (0, 0) if arm == "fixed" else (rng.randrange(FIELD), rng.randrange(FIELD)) for n in NAMES}
        inverse = rng.sample(list(range(FIELD)), FIELD)
        text = dict(copy_sources(lengths, edges, config, rng))
        headers = {}
        first_j = int(config.bits()[config.phase])
        for i, name in enumerate(NAMES):
            headers[name] = [i] if config.start == 1 else [i, 66]
            if config.start == 1:
                text[name][0] = (inverse[66] - origins[name][first_j]) % FIELD
        raw = encode_source(text, inverse, config, slopes, origins, FIELD, headers)
        assert all(seq[1] == 66 for seq in raw.values())
        before = build_systems(raw, None, lookup, edges, config, FIELD)
        rng_bad = random.Random(f"W340/copy/negative/{case}")
        bad = {name: seq.copy() for name, seq in raw.items()}
        for name in ALTERED_BODIES:
            labels = [g for g in range(FIELD) if g != 66]
            wrong = dict(zip(labels, rng_bad.sample(labels, len(labels))))
            bad[name] = [raw[name][0]] + [wrong.get(g, g) for g in raw[name][1:]]
            assert bad[name] != raw[name]
        after = build_systems(bad, None, lookup, edges, config, FIELD)
        status = {}
        for relevant_arm in (("fixed", "free") if arm == "fixed" else ("free",)):
            equations, independent = before[relevant_arm]
            solution = inverse + list(slopes) + [entry for n in NAMES for entry in origins[n]]
            assert len(equations) == len(edges)
            assert all(equation_value(eq, solution, FIELD) == 0 for eq in independent.values())
            assert certify(equations, FIELD, FIELD) is None
            write_reference(reference, independent, FIELD, FIELD, relevant_arm)
            expected.append("open")
            equations, independent = after[relevant_arm]
            proof = certify(equations, FIELD, FIELD)
            if proof:
                verify(proof, independent, FIELD)
            kind = proof["kind"] if proof else "open"
            write_reference(reference, independent, FIELD, FIELD, relevant_arm)
            expected.append(kind)
            status[relevant_arm] = kind
        results.append({"case": case, "config": config, "plant_arm": arm, "negative": status})
    return results


def reference_check(path, expected, binary):
    with path.open(encoding="ascii") as file:
        got = subprocess.run([binary], stdin=file, capture_output=True, text=True, check=True).stdout.splitlines()
    assert got == expected, next(((i, a, b) for i, (a, b) in enumerate(zip(got, expected)) if a != b),
                                 (len(got), len(expected)))


def run(mode):
    start_utc, start = trial.utc(), time.perf_counter()
    signal.alarm(WALL_LIMIT)
    windows, metadata = atlas_windows()
    edges = windows["all"]
    assert len(edges) == 365 and len(CONFIGS) == 244
    reference_path = trial.BULK / f"copy_matrix_{mode}.txt"
    binary = trial.BULK / "copy_matrix"
    expected = []
    if mode == "controls":
        with reference_path.open("w", encoding="ascii") as file:
            tiny = tiny_controls(file, expected)
            full = full_controls(edges, file, expected)
        reference_check(reference_path, expected, binary)
        output = {"tiny": tiny, "full": full, "independent_cases": len(expected),
                  "mode": mode, "wall_seconds": time.perf_counter() - start}
        trial.save(trial.RESULTS / "copy_controls.json", output)
        print(json.dumps({k: output[k] for k in ("tiny", "independent_cases", "wall_seconds")}))
        return

    assert (trial.RESULTS / "copy_controls.json").is_file()
    raw, layout, chart = trial.read_eye()
    lookup = {value: i for i, value in enumerate(chart)}
    for key, (distinct, equal) in metadata.items():
        pairs = [(raw[a][i + 1], raw[b][j + 1]) for (a, i), (b, j) in windows[key]]
        assert len({a for a, _ in pairs}) == len({b for _, b in pairs}) == len(set(pairs)) == distinct
        assert sum(a == b for a, b in pairs) == equal
    edge_index = {e: i for i, e in enumerate(edges)}
    scopes = {k: [edge_index[e] for e in members] for k, members in windows.items()}
    counter = {arm: {k: Counter() for k in scopes} for arm in ARMS}
    proofs = {arm: [] for arm in ARMS}
    with reference_path.open("w", encoding="ascii") as file:
        for code, config in enumerate(CONFIGS):
            sys_by_arm = build_systems(raw, layout, lookup, edges, config, FIELD)
            for arm, (producer, verifier) in sys_by_arm.items():
                for key, indices in scopes.items():
                    eq = {i: producer[i] for i in indices if i in producer}
                    ref = {i: verifier[i] for i in indices if i in verifier}
                    proof = certify(eq, FIELD, FIELD)
                    kind = proof["kind"] if proof else "open"
                    if proof:
                        verify(proof, ref, FIELD)
                        proofs[arm].append([code, key, proof])
                    counter[arm][key][kind] += 1
                    write_reference(file, ref, FIELD, FIELD, arm)
                    expected.append(kind)
    reference_check(reference_path, expected, binary)
    proof_artifacts = []
    for arm in ARMS:
        path = trial.RESULTS / f"copy_proofs_{arm}.json"
        payload = json.dumps(proofs[arm], separators=(",", ":"), ensure_ascii=False) + "\n"
        if len(payload.encode("utf-8")) >= 1024 * 1024:
            path = trial.BULK / path.name
        path.write_text(payload, encoding="utf-8")
        proof_artifacts.append(trial.pin(path))
    controls = trial.pin(trial.RESULTS / "copy_controls.json")
    report = {
        "started_utc": start_utc, "finished_utc": trial.utc(), "wall_seconds": time.perf_counter() - start,
        "windows": {k: len(v) for k, v in windows.items()}, "configs": CONFIGS,
        "atlas": trial.pin(ATLAS), "unique_edge_order": edges, "counts": counter,
        "independent_cases": len(expected), "proofs": proof_artifacts, "controls": controls,
    }
    trial.save(trial.RESULTS / "copies.json", report)
    print(json.dumps({k: report[k] for k in ("wall_seconds", "counts", "proofs", "independent_cases")}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("controls", "eye"))
    run(parser.parse_args().mode)
