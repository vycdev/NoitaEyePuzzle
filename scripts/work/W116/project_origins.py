#!/usr/bin/env python3
"""Cache exact affine glyph differences, then complete the independent-reset screen."""

from collections import Counter, defaultdict
import gzip
from itertools import product
import json
from random import Random
from time import process_time

import closure
import graph
import main
import outer_origins
import replay
import resets
import schedules
import variable


N = main.N


class Projection:
    def __init__(self, equations, modulus):
        self.labels = sorted({g for _, a, b, _ in equations for g in (a, b)})
        self.index = {g: i for i, g in enumerate(self.labels)}
        self.modulus = modulus
        self.width = len(self.labels) + len(equations[0][3]) if equations else len(self.labels) + 1
        self.basis = {}
        for idx, a, b, shift in equations:
            row = variable.field_row(a, b, shift, self.index)
            remainder, used = self.reduce(row, proof=True)
            pivot = next((p for p, v in enumerate(remainder) if v), None)
            if pivot is None:
                continue
            inv = pow(remainder[pivot], -1, modulus)
            coefficients = {j: -scale * inv % modulus for j, scale in used.items()}
            coefficients[idx] = inv
            self.basis[pivot] = (tuple(v * inv % modulus for v in remainder), coefficients)

    def reduce(self, terms, proof=False):
        row = [v % self.modulus for v in terms]
        combination = defaultdict(int)
        for pivot, (basis, past) in sorted(self.basis.items()):
            value = row[pivot]
            if not value:
                continue
            for i in range(pivot, self.width):
                row[i] = (row[i] - basis[i] * value) % self.modulus
            if proof:
                for i, scale in past.items():
                    combination[i] += value * scale
        return row, {i: scale % self.modulus for i, scale in combination.items() if scale % self.modulus}

    def star_constraints(self):
        scale = [0] * self.width
        scale[len(self.labels)] = 1
        multiplier, _ = self.reduce(scale)
        k = next((i for i, p in enumerate(multiplier) if p), None)
        if k is None:
            return None
        inv = pow(multiplier[k], -1, self.modulus)
        components = defaultdict(list)
        for i, glyph in enumerate(self.labels):
            if glyph < 0:  # auxiliary labels are a scale identity only
                continue
            term = [0] * self.width
            term[i] = 1
            row, _ = self.reduce(term)
            value = row[k] * inv % self.modulus
            quotient = tuple((a - value * b) % self.modulus for a, b in zip(row, multiplier))
            components[quotient].append((glyph, value))
        records = []
        for group in components.values():
            (a, left), *other = group
            for b, right in other:
                delta = (right - left) % self.modulus
                assert delta
                row = [0] * self.width
                row[self.index[a]], row[self.index[b]], row[len(self.labels)] = -1, 1, -delta
                reduced, proof = self.reduce(row, proof=True)
                assert not any(reduced) and proof
                records.append({"a": a, "b": b, "delta": delta, "proof": sorted(proof.items())})
        return records


def verify_edge(row, literal, modulus):
    glyphs = Counter()
    position = None
    for i, scale in row["proof"]:
        a, b, increments = literal(i)
        glyphs[a] -= scale
        glyphs[b] += scale
        if position is None:
            position = [0] * len(increments)
        for j, increment in enumerate(increments):
            position[j] += scale * increment
    assert {g: v % modulus for g, v in glyphs.items() if v % modulus} == {row["a"]: modulus - 1, row["b"]: 1}
    assert tuple(value % modulus for value in position) == (row["delta"],) + (0,) * (len(position) - 1)


def tiny():
    rng = Random("W116/L/tiny")
    totals = Counter()
    for i in range(144):
        edges = [(j, rng.randrange(3), rng.randrange(3), (rng.randrange(5), rng.randrange(5)))
                 for j in range(i % 11)]
        equations = [outer_origins.scale_identity(1), *edges]
        actual = []
        for alpha in range(5):
            for x in product(range(5), repeat=3):
                if all((x[b] - x[a] - c - d * alpha) % 5 == 0 for _, a, b, (c, d) in edges):
                    actual.append(x)
        state, _, _ = outer_origins.classify(equations, 5)
        if state != "UNKNOWN":
            totals[state] += 1
            continue
        assert actual
        projected = Projection(equations, 5).star_constraints()
        assert projected is not None
        literal = {i: (a, b, row) for i, a, b, row in equations}
        for row in projected:
            verify_edge(row, literal.__getitem__, 5)
            assert all((x[row["b"]] - x[row["a"]]) % 5 == row["delta"] for x in actual)
        active = [graph.Edge(k, row["a"], row["b"], row["delta"]) for k, row in enumerate(projected)]
        proof, groups = graph.traverse(active, 5)
        assert proof is None
        glyphs = {g for _, a, b, _ in edges for g in (a, b)}
        relative = {g: (g, 0) for g in glyphs}
        for group in groups:
            for g, value in group.items():
                relative[g] = (min(group), value)
        for a in glyphs:
            for b in glyphs:
                deltas = {(x[b] - x[a]) % 5 for x in actual}
                root_a, value_a = relative[a]
                root_b, value_b = relative[b]
                assert (len(deltas) == 1) == (root_a == root_b)
                if len(deltas) == 1:
                    assert (value_b - value_a) % 5 == next(iter(deltas))
        totals["UNKNOWN"] += 1
        totals["verified_fixed_differences"] += len(projected)
    totals["literal_assignment_menu"] = 144 * 5 ** 4
    return dict(totals)


def known_plants(pairs, closed, i_rows):
    for i, row in enumerate(i_rows):
        s, outer = row["inner_origins"], row["outer_origins"]
        seed = f"W116/I/plant/{i}"
        h = resets.literal_clocks(s, main.LENGTHS, 5, 3)
        base, _ = schedules.make_plant(pairs, h, seed)
        source = Random(seed)
        for _ in range(3):
            source.sample(range(N), N)
        perm = source.sample(range(N), N)
        x = {g: k for k, g in enumerate(perm)}
        labels = tuple(tuple(perm[(x[g] + d) % N] for g in panel) for d, panel in zip(outer, base))
        active = [outer_origins.scale_identity(len(main.LENGTHS))]
        for j, (a, b, _) in enumerate(closed):
            if h[a[0]][a[1]] == h[b[0]][b[1]]:
                active.append((j, labels[a[0]][a[1]], labels[b[0]][b[1]], outer_origins.time_row(a, b, len(main.LENGTHS))))
        projected = Projection(active, N).star_constraints()
        assert projected is not None
        cells = {j: (a, b, terms) for j, a, b, terms in active}
        for relation in projected:
            assert (x[relation["b"]] - x[relation["a"]]) % N == relation["delta"]
            verify_edge(relation, cells.__getitem__, N)
        yield len(projected)


def load_i():
    data = json.loads((main.OUT / "outer_origins.json").read_bytes())
    descriptor = data["details"]
    assert descriptor["path"] == "generated/work_W116/outer_origins_detail.json"
    artifact = (main.ROOT / descriptor["path"]).read_bytes()
    assert len(artifact) == descriptor["bytes"] and main.digest(artifact) == descriptor["sha256"]
    return data, json.loads(artifact)


def experiment(pairs, closed, regmap, bodies, physical, history, previous, deadline):
    group_tags = [tuple(row["bodies"]) for row in history["local"]]
    scale = outer_origins.scale_identity(len(main.LENGTHS))
    term_count = len(main.LENGTHS)
    cells = tuple((i, bodies[a[0]][a[1]], bodies[b[0]][b[1]], outer_origins.time_row(a, b, term_count))
                  for i, (a, b, _) in enumerate(closed))
    direct = {tuple(sorted((a, b))) for a, b, _ in pairs}

    def physical_row(i, mask):
        if i == -1:
            return scale[1:]
        assert (mask >> i) & 1
        a, b, _ = closed[i]
        closure.check_physical_path(closed[i], pairs, regmap)
        coefficient = (b[1] - a[1], *(int(b[0] == k) - int(a[0] == k) for k in range(term_count)))
        return physical[a[0]][a[1]], physical[b[0]][b[1]], coefficient

    def equations(mask):
        return [scale, *(cells[i] for i in resets.bit_indices(mask))]

    library, mask_edges, local = [], {}, []
    for group, archive in zip(group_tags, previous["local"]):
        choices = []
        for mask, (origins, multiple) in resets.schedules_by_mask(closed, group, 5, 3).items():
            if str(mask) in archive:
                continue
            if process_time() >= deadline:
                return {"status": "CAP_PROJECTIONS"}
            s = resets.expand_offsets(group, origins, term_count)
            assert resets.independently_selected(closed, s, group, main.LENGTHS, 5, 3) == mask
            edges = Projection(equations(mask), N).star_constraints()
            assert edges is not None
            compiled = []
            for row in edges:
                verify_edge(row, lambda i: physical_row(i, mask), N)
                j = len(library)
                library.append({"mask": mask, **row})
                compiled.append(graph.Edge(j, row["a"], row["b"], row["delta"]))
            eligible = tuple(resets.bit_indices(mask))
            direct_count = sum(tuple(sorted(closed[i][:2])) in direct for i in eligible)
            choices.append((direct_count, len(eligible), mask, origins, multiple))
            mask_edges[mask] = compiled
        choices.sort(key=lambda row: (-row[0], -row[1], row[2]))
        local.append(choices)
    previous_masks = {row["mask"] for row in previous["joint"]} | {history["last_joint"]["mask"]}
    assert len(previous_masks) == history["tested_joint_masks"]
    assert len(local[0]) * len(local[1]) - len(previous_masks) == history["untested_joint_masks"]
    counts = Counter()
    hidden = main.ROOT / "generated/work_W116/projected_resets.jsonl.gz"
    preview = None
    last_front = None
    with hidden.open("xb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as writer:
            writer.write(json.dumps({"library": library}, separators=(",", ":")).encode("utf-8") + b"\n")
            for direct_count, edge_count, mask, left, right in resets.joint_candidates(*local):
                if process_time() >= deadline:
                    break
                cached = mask_edges[left[2]] + mask_edges[right[2]]
                proof, _ = graph.traverse(cached, N)
                if mask in previous_masks:
                    if proof:
                        graph.replay_graph(cached, proof, N)
                        counts["I_replayed_by_projection"] += 1
                    else:
                        counts["I_projection_inconclusive"] += 1
                    continue
                if proof:
                    value = graph.replay_graph(cached, proof, N)
                    assert graph.union_status(cached, N) == proof["kind"]
                    counts["PROJECTION_" + proof["kind"]] += 1
                    record = {"parts": (left[2], right[2]), "mask": mask, "projection": proof, "sum": value}
                else:
                    active = equations(mask)
                    status, rank, forced = outer_origins.classify(active, N)
                    proof = outer_origins.check_proof(active, rank, forced, lambda p: {
                        i: physical_row(i, mask) for i, _ in p["equation_terms"]}, N)
                    counts["AFFINE_" + status] += 1
                    record = {"parts": (left[2], right[2]), "mask": mask, "status": status, "proof": proof}
                    if status == "UNKNOWN" and preview is None:
                        preview = {"direct": direct_count, "closure": edge_count, "record": record}
                writer.write(json.dumps(record, separators=(",", ":")).encode("utf-8") + b"\n")
                last_front = {"direct": direct_count, "closure": edge_count}
    new = sum(value for key, value in counts.items() if not key.startswith("I_"))
    unrun = history["untested_joint_masks"] - new
    data = hidden.read_bytes()
    return {"status": "CAP_JOINT" if unrun else "UNKNOWN" if preview is not None else "IMPOSSIBLE",
            "counts": dict(counts), "unrun": unrun, "cached_differences": len(library),
            "local_masks": [len(x) for x in local], "first_uncertified": preview, "last_front": last_front,
            "details": {"path": str(hidden.relative_to(main.ROOT)), "bytes": len(data), "sha256": main.digest(data)}}


def run():
    start = process_time()
    atlas, pairs, _, regmap, _ = main.load_geometry()
    closed, _ = closure.closed_pairs(pairs, regmap)
    source, history = load_i()
    toy = tiny()
    plants = list(known_plants(pairs, closed, source["controls"]))
    raw, bodies, physical = main.load_eye()
    assert source["input_sha256"] == {path: main.digest(data) for path, data in raw.items()}
    result = experiment(pairs, closed, regmap, bodies, physical, source, history, process_time() + 600)
    result.update(tiny=toy, plant_fixed_differences=plants, atlas_sha256=main.digest(atlas),
                  code_sha256=main.digest(main.Path(__file__).read_bytes()), cpu_s=process_time() - start)
    main.dump("project_origins.json", result)
    print(f"project origins: {result['status']}; {result['cpu_s']:.3f} CPU s")


if __name__ == "__main__":
    run()
