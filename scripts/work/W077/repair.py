"""One-row localization, correction and exact-completion tests for W077."""

from collections import Counter
import json
from time import perf_counter

from coverage import witness_degrees_raw
from screen import CASES, DOSES, P, RECEIPTS, SEED, corruption, difference_audit, pairwise_audit, plants, prefixes
from qualify import NODE_LIMIT, orthomorphism_completion


FRESH_SEED = 20261203277
FRESH_CASES = 16
TOTAL_LIMIT_SECONDS = 12 * 60


def locally_legal(rows, p=P):
    table, audit = difference_audit(rows, p)
    return table if not any(item["count"] for item in audit.values()) else None


def replace_letter(rows, index, letter, p=P):
    s, _, t = rows[index]
    changed = rows.copy()
    changed[index] = (s, letter % p, t)
    return changed


def possible_repairs(rows, letters, edges, p=P):
    candidates = set(range(len(rows)))
    for pair in edges:
        candidates.intersection_update(pair)

    repairs = []
    for i in sorted(candidates):
        clean = rows[:i] + rows[i + 1:]
        table = locally_legal(clean, p)
        assert table is not None
        y_to_d = {y: d for d, y in table.items()}
        used_z = {(y - d) % p for d, y in table.items()}
        s, reported_letter, t = rows[i]
        y = (t - s) % p
        for letter in letters:
            if letter == reported_letter:
                continue
            d, z = (letter - s) % p, (t - letter) % p
            if (y in y_to_d and d == y_to_d[y]) or (y not in y_to_d and d not in table and z not in used_z):
                repairs.append((i, letter))
    return repairs


def brute_repairs(rows, letters, p=P):
    found = []
    for i, (_, reported, _) in enumerate(rows):
        for letter in letters:
            if letter != reported and locally_legal(replace_letter(rows, i, letter, p), p) is not None:
                found.append((i, letter))
    return found


def independent_completion(partial, p=P):
    """Independent exact search using free coordinate masks and reverse option order."""
    available = (1 << p) - 1
    filled = (set(partial), set(partial.values()), {(y - d) % p for d, y in partial.items()})
    masks = tuple(available ^ sum(1 << v for v in group) for group in filled)
    nodes = 0

    def values(mask):
        while mask:
            value = mask.bit_length() - 1
            yield value
            mask ^= 1 << value

    def search(free_d, free_y, free_z):
        nonlocal nodes
        nodes += 1
        if nodes > NODE_LIMIT:
            raise TimeoutError
        if not free_d:
            return ()
        columns = [[[] for _ in range(p)] for _ in range(3)]
        for d in values(free_d):
            for y in values(free_y):
                z = (y - d) % p
                if free_z & (1 << z):
                    for column, value in zip(columns, (d, y, z)):
                        column[value].append((d, y, z))
        options = min((column[v] for column, mask in zip(reversed(columns), (free_z, free_y, free_d))
                       for v in values(mask)), key=len)
        for d, y, z in options:
            tail = search(free_d ^ (1 << d), free_y ^ (1 << y), free_z ^ (1 << z))
            if tail is not None:
                return ((d, y),) + tail
        return None

    try:
        assignments = search(*masks)
    except TimeoutError:
        return "UNKNOWN", None, NODE_LIMIT
    if assignments is None:
        return "UNSAT", None, nodes
    solution = {**partial, **dict(assignments)}
    return "SAT", tuple(solution[d] for d in range(p)), nodes


def replays(rows, key, p=P):
    assert sorted(key) == list(range(p))
    inverse_base = {(d - y) % p: d for d, y in enumerate(key)}
    assert len(inverse_base) == p
    return all((b - inverse_base[(b - t) % p]) % p == s for s, b, t in rows)


def complete(rows, planted, should_match, deadline):
    assert replays(rows, planted) == should_match
    partial = locally_legal(rows)
    assert partial is not None
    if perf_counter() >= deadline:
        return {"status": "NOT_RUN"}
    status, key, nodes = orthomorphism_completion(partial, P)
    result = {"status": status, "nodes": nodes}
    if status == "UNSAT":
        again, other_key, other_nodes = independent_completion(partial)
        result.update(confirmation=again, confirmation_nodes=other_nodes)
        if again == "SAT":
            assert replays(rows, other_key)
            raise AssertionError("completion backends disagree on feasibility")
        if again != "UNSAT":
            result["status"] = "UNKNOWN"
    if status == "SAT":
        assert replays(rows, key)
        result["key_hex"] = bytes(key).hex()
    return result


def edges_in(rows):
    return sorted(pair for witnesses in pairwise_audit(rows).values() for pair in witnesses)


def fresh_case(case_number, theta, trace, letters, deadline):
    _, rows = next(prefixes(trace, (24,)))
    control = complete(rows, theta, True, deadline)
    assert control["status"] in {"SAT", "UNKNOWN", "NOT_RUN"}
    counts = Counter()
    escapes, selected = [], {}
    for index, (_, true_letter, _) in enumerate(rows):
        raw_degrees = witness_degrees_raw(rows, index)
        for letter in letters:
            if letter == true_letter:
                continue
            trial = replace_letter(rows, index, letter)
            counts["tested"] += 1
            witnesses = edges_in(trial)
            assert len(witnesses) == raw_degrees[(letter - true_letter) % P - 1]
            if witnesses:
                counts["detected"] += 1
                repairs = possible_repairs(trial, letters, witnesses)
                assert (index, true_letter) in repairs
                assert all(locally_legal(replace_letter(trial, i, b)) is not None for i, b in repairs)
                counts["unique_row"] += len({i for i, _ in repairs}) == 1
                counts["unique_edit"] += len(repairs) == 1
                counts["alternative_repairs"] += len(repairs) - 1
                selections = ("detected", "ambiguous") if len(repairs) > 1 else ("detected",)
                for name in selections:
                    if name not in selected:
                        assert brute_repairs(trial, letters) == repairs
                        example = {"row_index": index, "wrong": letter, "planted": true_letter,
                                   "edges": witnesses, "repairs": repairs}
                        if name == "ambiguous":
                            example["completion"] = [complete(replace_letter(trial, i, b), theta,
                                                              (i, b) == (index, true_letter), deadline)
                                                     for i, b in repairs]
                        selected[name] = example
            else:
                result = complete(trial, theta, False, deadline)
                counts[f"escape_{result['status']}"] += 1
                escapes.append({"row_index": index, "wrong": letter, **result})
                if "unflagged" not in selected:
                    repairs = possible_repairs(trial, letters, witnesses)
                    assert brute_repairs(trial, letters) == repairs
                    assert (index, true_letter) in repairs
                    selected["unflagged"] = {"row_index": index, "wrong": letter,
                                            "planted": true_letter, "repairs": repairs}
    assert counts["tested"] == len(rows) * 5
    return {"case": case_number, "length": len(rows), "counts": counts, "control": control,
            "unflagged_completions": escapes, "crosschecked_examples": selected}


def run():
    started = perf_counter()
    deadline = started + TOTAL_LIMIT_SECONDS
    primary = []
    for case_number, (_, theta, trace) in enumerate(plants(SEED, CASES), start=1):
        for k, rows in prefixes(trace, DOSES):
            index = (len(rows) - 1) // 2
            trial = corruption(rows, index, 1)
            if locally_legal(trial) is not None:
                primary.append({"case": case_number, "dose": k, "row_index": index, "row": trial[index],
                                **complete(trial, theta, False, deadline)})
    reports = []
    total = Counter()
    for case_number, (metadata, theta, trace) in enumerate(plants(FRESH_SEED, FRESH_CASES), start=1):
        report = fresh_case(case_number, theta, trace, metadata["letters"], deadline)
        total.update(report["counts"])
        reports.append(report)
        print(f"Fresh case {case_number}: {dict(report['counts'])}", flush=True)
    ambiguous = Counter()
    for report in reports:
        example = report["crosschecked_examples"].get("ambiguous")
        if example:
            ambiguous.update(item["status"] for item in example["completion"])
    receipt = {"seed": FRESH_SEED, "dose": 24, "field": P, "node_limit": NODE_LIMIT,
               "total_limit_seconds": TOTAL_LIMIT_SECONDS, "primary_unflagged": primary, "fresh": reports,
               "totals": total, "fresh_clean": Counter(item["control"]["status"] for item in reports),
               "ambiguous_repair_completions": ambiguous, "seconds": perf_counter() - started}
    (RECEIPTS / "repair.json").write_text(json.dumps(receipt, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({key: receipt[key] for key in ("totals", "fresh_clean", "ambiguous_repair_completions", "seconds")},
                     indent=2))


if __name__ == "__main__":
    run()
