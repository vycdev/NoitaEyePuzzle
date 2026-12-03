"""Finite line/plane coverage proofs for small cyclic-isotope parameter spaces."""

from collections import Counter
from itertools import combinations, product
from time import perf_counter, process_time

from common import ORDER, RESULTS, digest, read_json, write_json
from cyclic_fixture import restore_traces
from cyclic_solver import reduce_packet, rotate
from dose import ARMS, load_templates
from prepare import BOOKS, read_runes, rng_for

from linear import add_scaled, echelon, graph_equalities, reduce_coefficients, row_equations


DOSES = (144, 152, 160, 168, 176, 184, 192)
CPU_LIMIT = 360
MAX_PARAMETERS = 3


def normalized(values, p):
    first = next((value for value in values[:-1] if value), None)
    if first is None:
        assert values[-1]
        return None
    scale = pow(first, -1, p)
    return tuple(value * scale % p for value in values)


def same_component_groups(cells, letters, p):
    parents = {v: v for x, _, y in cells for v in (x, p + y)}

    def find(v):
        while parents[v] != v:
            v = parents[v]
        return v

    for x, _, y in cells:
        parents[find(x)] = find(y + p)
    grouped = {}
    for vertex in sorted(parents):
        grouped.setdefault((find(vertex), vertex < p), []).append(vertex)
    grouped["letters"] = list(range(2 * p, 2 * p + len(letters)))
    return list(grouped.values())


def derive_forms(cells, p):
    letters = sorted({b for _, b, _ in cells})
    dense = [(x, letters.index(b), y) for x, b, y in cells]
    if graph_equalities(dense, p, len(letters)):
        return None
    equations = row_equations(dense, p)
    constant = 2 * p + len(letters)
    if letters:
        equations.append({2 * p: 1})
    if len(letters) > 1:
        equations.append({2 * p + 1: 1, constant: p - 1})
    basis, _ = echelon(equations, p)
    assert constant not in basis
    free = sorted(set(range(2 * p, constant)) - basis.keys())
    if len(free) > MAX_PARAMETERS:
        return len(free), None, None, None
    groups = same_component_groups(dense, letters, p)
    signs = {
        label: reduce_coefficients({label: 1}, basis, p)
        for group in groups for label in group
    }
    forms = {}
    for group in groups:
        for i, j in combinations(group, 2):
            diff = dict(signs[i])
            add_scaled(diff, signs[j], -1, p)
            assert diff and diff.keys() <= set(free) | {constant}
            key = normalized(tuple(diff.get(b, 0) for b in (*free, constant)), p)
            if key is not None:
                forms.setdefault(key, (i, j))

    forest = reduce_packet(cells, p, False)
    assert forest is not None
    _, _, _, inequalities, orbit_basis = forest
    assert [letters[i - 2 * p] for i in free] == orbit_basis
    orbit_forms = {
        normalized(tuple(expression.get(b, 0) for b in orbit_basis) + (offset,), p)
        for expression, offset in inequalities
    }
    assert forms.keys() == orbit_forms
    return len(free), forms, signs, (groups, free, constant)


def grouped_forms(forms, p):
    groups, unconditional = {}, []
    for form in sorted(forms):
        leading, coefficient, constant = form[:-2], form[-2], form[-1]
        if not coefficient:
            unconditional.append(form)
            continue
        inverse = pow(coefficient, -1, p)
        signature = tuple(-value * inverse % p for value in leading)
        root = -constant * inverse % p
        bits, records = groups.setdefault(signature, (0, []))
        records.append(form)
        groups[signature] = (bits | (1 << root), records)
    return groups, unconditional


def count_points(forms, dimension, p, proof=False):
    if not dimension:
        assert not forms
        return 1, []
    heads = list(product(range(p), repeat=dimension - 1))
    unblocked = [(1 << p) - 1] * len(heads)
    groups, unconditional = grouped_forms(forms, p)
    cover = []
    for form in unconditional:
        contributed = False
        for i, head in enumerate(heads):
            if unblocked[i] and (sum(a * x for a, x in zip(form[:-2], head)) + form[-1]) % p == 0:
                unblocked[i] = 0
                contributed = True
        if proof and contributed:
            cover.append(form)
    for signature, (bits, records) in groups.items():
        contributed = False
        for i, head in enumerate(heads):
            if not unblocked[i]:
                continue
            offset = sum(a * x for a, x in zip(signature, head)) % p
            remaining = unblocked[i] & ~rotate(bits, offset, p)
            contributed |= remaining != unblocked[i]
            unblocked[i] = remaining
        if proof and contributed:
            cover.extend(records)
        if not any(unblocked):
            break
    return sum(bin(mask).count("1") for mask in unblocked), cover


def literal_count(dimension, signatures, parameters, p):
    groups, free, constant = parameters
    remaining = 0
    for point in product(range(p), repeat=dimension):
        values = {constant: 1}
        values.update(zip(free, point))
        distinct = True
        for group in groups:
            coordinates = {
                sum(weight * values.get(label, 0) for label, weight in signatures[i].items()) % p
                for i in group
            }
            if len(coordinates) != len(group):
                distinct = False
                break
        remaining += distinct
    return remaining


def radix_check():
    counts = Counter()
    rng = rng_for("cover", "tiny", 1, "forms")
    for p, dimension in product((3, 5, 7), (1, 2, 3)):
        for _ in range(32):
            forms = {tuple(rng.randrange(p) for _ in range(dimension + 1)) for _ in range(rng.randrange(24))}
            forms = {form for form in forms if any(form[:-1])}
            expected = sum(
                all((sum(a * x for a, x in zip(form[:-1], point)) + form[-1]) % p for form in forms)
                for point in product(range(p), repeat=dimension)
            )
            observed, proof = count_points(forms, dimension, p, proof=True)
            assert expected == observed
            if observed == 0:
                assert count_points(proof, dimension, p)[0] == 0
            counts["menus"] += 1
            counts["points"] += p ** dimension
    return counts


def pack_proof(forms, cover):
    return bytes(number for form in cover for number in (*forms[form], *form)).hex()


def one_packet(cells, arm, case, language, dose, deadline):
    if process_time() >= deadline:
        return {"status": "UNKNOWN_CPU"}
    found = derive_forms(cells, ORDER)
    if found is None:
        return {"status": "LINEAR_HIT"}
    dimension, forms, signatures, parameters = found
    if forms is None:
        return {"status": "UNKNOWN_DIMENSION", "parameters": dimension}
    remaining, cover = count_points(forms, dimension, ORDER, proof=True)
    flipped = {tuple(reversed(form[:-1])) + (form[-1],) for form in forms}
    assert remaining == count_points(flipped, dimension, ORDER)[0]
    if remaining:
        return {"status": "UNKNOWN_UNBLOCKED", "parameters": dimension, "unblocked": remaining,
                "affine_forms": len(forms)}
    assert count_points(cover, dimension, ORDER)[0] == 0
    replayed = None
    if (language, case, arm, dose) == ("en", 6, "sparse", 144):
        assert dimension == 2
        replayed = ORDER ** dimension
        assert literal_count(dimension, signatures, parameters, ORDER) == 0
    return {
        "status": "NEW_UNSAT", "parameters": dimension, "affine_forms": len(forms),
        "proof_forms": len(cover), "proof_hex": pack_proof(forms, cover), "literal_points": replayed,
    }


def main():
    before, cpu = perf_counter(), process_time()
    tiny = radix_check()
    stats = {arm: {dose: Counter() for dose in DOSES} for arm in ARMS}
    templates = load_templates()
    original_proof = None
    for language in BOOKS:
        runes, _ = read_runes(language)
        selected = read_json(RESULTS / f"dose_cases_{language}.json")
        cases = []
        for record in selected:
            case = record["case"]
            traces = restore_traces(record, runes, templates)
            report = {"case": case, "arms": {}}
            for arm, trace in traces.items():
                status_rows = {}
                for dose in DOSES:
                    cells = sorted(set(trace[:dose]))
                    status = one_packet(cells, arm, case, language, dose, cpu + CPU_LIMIT)
                    status_rows[dose] = status
                    stats[arm][dose][status["status"]] += 1
                    if status.get("literal_points"):
                        original_proof = status
                report["arms"][arm] = status_rows
            cases.append(report)
        write_json(RESULTS / f"cover_{language}.json", cases)
        print(f"completed {language} at {perf_counter() - before:.2f}s", flush=True)
    controls_clean = all(
        not row["NEW_UNSAT"] and not row["LINEAR_HIT"]
        for arm in ("cyclic", "affine") for row in stats[arm].values()
    )
    receipt = {"tiny": tiny, "summary": stats, "all_quiet_original_replayed": original_proof is not None,
               "controls_clean": controls_clean, "seconds": perf_counter() - before,
               "cpu_seconds": process_time() - cpu}
    write_json(RESULTS / "cover_summary.json", receipt)
    for arm in ARMS:
        print(arm, [[dose, dict(counts)] for dose, counts in stats[arm].items()])
    print(f"original replayed={bool(original_proof)}, controls clean={controls_clean}, {receipt['seconds']:.3f}s")


if __name__ == "__main__":
    main()
