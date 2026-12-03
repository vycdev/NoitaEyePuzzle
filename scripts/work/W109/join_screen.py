"""Enumerate the cross-window tuple menu from attributed prefixes only."""

from hashlib import sha256
from itertools import combinations, product
from time import perf_counter, process_time

from check import field_rows, transitions
from common import GENERATED, ORDER, RESULTS, digest, read_json, write_json
from complete import exact_decision, project_prefix

from screen import difference_audit


CPU_LIMIT = 300
WINDOWS = 4
DISCLOSE = 36


def local_partial(rows):
    partial, report = difference_audit(rows, ORDER)
    return partial if not any(issue["count"] for issue in report.values()) else None


def pair_compatible(left, right):
    if any(right.get(d, y) != y for d, y in left.items()):
        return False
    merged = left | right
    increments = set(merged.values())
    reduced = {(y - d) % ORDER for d, y in merged.items()}
    return len(merged) == len(increments) == len(reduced)


def candidate_tables(packet):
    chart = packet["chart"]
    rows, partials = [], []
    for window in packet["windows"]:
        options = {
            option: field_rows(transitions(window["glyphs"], attribution), chart)
            for option, attribution in window["options"].items()
        }
        assert all(len(trace) == DISCLOSE for trace in options.values())
        maps = {label: local_partial(trace) for label, trace in options.items()}
        assert all(partial is not None for partial in maps.values())
        rows.append(options)
        partials.append(maps)
    return rows, partials


def screen_packet(packet, deadline):
    rows, partials = candidate_tables(packet)
    admissible = {}
    for i, j in combinations(range(WINDOWS), 2):
        admissible[i, j] = {
            (left_id, right_id)
            for (left_id, left), (right_id, right) in product(partials[i].items(), partials[j].items())
            if pair_compatible(left, right)
        }

    subsets, exact_tuples = [], []
    for size in range(1, WINDOWS + 1):
        for subset in combinations(range(WINDOWS), size):
            survivors, tested = [], 0
            pairs = tuple(combinations(subset, 2))
            for options in product(*(sorted(rows[window]) for window in subset)):
                tested += 1
                chosen = dict(zip(subset, options))
                clique = all((chosen[i], chosen[j]) in admissible[i, j] for i, j in pairs)
                merged_rows = [row for window, option in chosen.items() for row in rows[window][option]]
                partial = local_partial(merged_rows)
                assert clique == (partial is not None)
                if clique:
                    survivors.append(options)
                    if size == WINDOWS:
                        status, key, nodes = exact_decision(merged_rows, partial, deadline)
                        exact_tuples.append({
                            "tuple": options, "status": status, "nodes": nodes,
                            "key_hex": bytes(key).hex() if key is not None else None,
                        })
            subsets.append({"windows": subset, "tested": tested, "survivors": survivors})

    complete_menu = all(len(options) == 3 for options in rows)
    found = [record["tuple"] for record in exact_tuples if record["status"] == "SAT"]
    resolved = all(record["status"] != "UNKNOWN" for record in exact_tuples)
    selected, projection = None, None
    if complete_menu and len(found) == 1 and resolved:
        selected = found[0]
        selected_rows = [row for window, option in enumerate(selected) for row in rows[window][option]]
        projection = project_prefix(selected_rows, deadline)
    return {
        "complete_menu": complete_menu, "subsets": subsets, "exact": exact_tuples,
        "resolved": resolved and complete_menu, "selected": selected, "projection": projection,
    }


def main():
    start, cpu = perf_counter(), process_time()
    packet = read_json(GENERATED / "join_packets.json")
    reports = {}
    for packet_id, disclosure in packet["packets"].items():
        reports[packet_id] = screen_packet(disclosure, cpu + CPU_LIMIT)
    result = {"input_sha256": digest(packet), "reports": reports}
    path = RESULTS / "join_sealed.json"
    write_json(path, result)
    print(f"sealed {len(reports)} join packets at {perf_counter() - start:.3f}s")
    print(f"seal file SHA-256 {sha256(path.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
