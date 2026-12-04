"""Fixed adjacent and one-perfect-gap implications for W203."""

import argparse
import importlib.util
import itertools
import json
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W203"
GENERATED = ROOT / "generated/work_W203"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
FIXTURE = [[0, 1, 0, 2, 3, 4, 1, 5, 1], [2, 3, 2], [3, 4, 3], [2, 4, 2]]
NODE_CAP = 100_000


def write_json(directory, name, payload):
    (directory / name).write_text(json.dumps(payload, separators=(",", ":")) + "\n")


def edge(left, right):
    return min(left, right), max(left, right)


def build_graph(bodies, phase, extended, trim=24):
    """Keep (round, kind, message, first start, second start) for every edge origin."""
    origins = {}
    examined = []
    pending = []
    initial = []
    for message, body in enumerate(bodies):
        starts = range(trim + phase, len(body) - 2, 3)
        forced = {}
        for start in starts:
            first, single, last = body[start:start + 3]
            if first == last and first != single:
                forced[start] = (first, single)
        examined.append((len(starts), len(forced)))
        for start, (doubled, single) in forced.items():
            initial.append((edge(doubled, single), (0, "aba", message, start, start)))
            for distance in (3, 6):
                following = start + distance
                if following not in forced:
                    continue
                new_double = forced[following][0]
                required = (edge(doubled, new_double), edge(single, new_double))
                if distance == 3:
                    initial.extend((pair, (0, "adjacent", message, start, following))
                                   for pair in required)
                elif extended:
                    middle = body[start + 3:start + 6]
                    if len(set(middle)) == 3:
                        support = set(itertools.combinations(sorted(middle), 2))
                        pending.append((support, required, message, start, following))
    for pair, origin in initial:
        origins.setdefault(pair, []).append(origin)
    round_number = 1
    while pending:
        previous = set(origins)
        waiting = []
        for support, required, message, start, following in pending:
            if support <= previous:
                origin = (round_number, "one_perfect", message, start, following)
                for pair in required:
                    origins.setdefault(pair, []).append(origin)
            else:
                waiting.append((support, required, message, start, following))
        if origins.keys() == previous:
            break
        pending = waiting
        round_number += 1
    return origins, examined


def color_graph(edges, node_cap=NODE_CAP):
    """Exact 3-colorability and a restricted-growth branch proof on failure."""
    adjacency = {}
    for first, second in sorted(edges):
        if first == second:
            return {"status": "UNSAT", "proof": {"loop": first}, "nodes": 0}
        adjacency.setdefault(first, set()).add(second)
        adjacency.setdefault(second, set()).add(first)
    colors = {}
    nodes = 0

    class BudgetExhausted(Exception):
        pass

    def visit(names):
        nonlocal nodes
        nodes += 1
        if nodes > node_cap:
            raise BudgetExhausted
        if len(colors) == len(adjacency):
            return None
        forbidden = {v: {colors[n] for n in adjacency[v] if n in colors}
                     for v in adjacency if v not in colors}
        selected = max(forbidden, key=lambda v: (len(forbidden[v]), len(adjacency[v]), -v))
        branches = []
        for color in range(min(names + 1, 3)):
            if color in forbidden[selected]:
                continue
            colors[selected] = color
            child = visit(max(names, color + 1))
            if child is None:
                return None
            del colors[selected]
            branches.append((color, child))
        return {"vertex": selected, "branches": branches}

    try:
        proof = visit(0)
    except BudgetExhausted:
        return {"status": "UNKNOWN", "nodes": node_cap}
    if proof is not None:
        return {"status": "UNSAT", "proof": proof, "nodes": nodes}
    return {"status": "SAT", "witness": sorted(colors.items()), "nodes": nodes}


def reduce_conflict(edges):
    """Greedily minimize an Eye obstruction by edge deletion."""
    active = set(edges)
    for pair in sorted(edges):
        trial = active - {pair}
        if color_graph(trial)["status"] == "UNSAT":
            active = trial
    return sorted(active), color_graph(active)


def run_graph(bodies, phase, extended, trim=24, keep_graph=False):
    origins, examined = build_graph(bodies, phase, extended, trim)
    decision = color_graph(origins)
    result = {
        "phase": phase,
        "arm": "gap1" if extended else "adjacent",
        "triplets": sum(count for count, _ in examined),
        "aba": sum(count for _, count in examined),
        "origins": {kind: len({tuple(origin[2:]) for sources in origins.values()
                               for origin in sources if origin[1] == kind})
                    for kind in ("aba", "adjacent", "one_perfect")},
        "unique_edges": len(origins),
        "vertices": len(set(itertools.chain.from_iterable(origins))),
        "rounds": max((source[0] for sources in origins.values() for source in sources), default=0),
        "status": decision["status"],
        "nodes": decision["nodes"],
    }
    if keep_graph or decision["status"] == "UNSAT":
        result["decision"] = decision
        result["graph"] = [[list(pair), sorted(origins[pair])] for pair in sorted(origins)]
    if keep_graph:
        result["by_message"] = examined
        if decision["status"] == "UNSAT":
            edges, proof = reduce_conflict(origins)
            result["obstruction"] = {"edges": edges, "decision": proof}
    return result


def w049():
    path = ROOT / "scripts/work/W049/screen.py"
    spec = importlib.util.spec_from_file_location("w049_generator", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_synthetic():
    start = perf_counter()
    generator = w049()
    packets = [generator.generate_pair(index) for index in range(203_000, 203_048)]
    write_json(GENERATED, "primary_packets.json", packets)
    summaries = []
    for packet in packets:
        runs = {}
        for kind in ("plant", "null"):
            runs[kind] = [run_graph(packet[kind]["bodies"], phase, extended)
                          for phase in range(3) for extended in (False, True)]
        summaries.append({"index": packet["index"], "true_phase": packet["phase"], "arms": runs})
    fixtures = [run_graph(FIXTURE, 0, extended, trim=0, keep_graph=True)
                for extended in (False, True)]
    write_json(RESULTS, "synthetic.json", {"pairs": summaries, "fixture": fixtures,
                                         "seconds": perf_counter() - start})


def run_eyes():
    start = perf_counter()
    messages = json.loads((ROOT / "data/derived/messages.json").read_text())["messages"]
    bodies = [messages[name]["values"][1:] for name in NAMES]
    if sum(map(len, bodies)) != 1027:
        raise ValueError("unexpected body framing")
    menu = [run_graph(bodies, phase, extended, keep_graph=True)
            for phase in range(3) for extended in (False, True)]
    write_json(RESULTS, "eyes.json", {"messages": NAMES, "lengths": list(map(len, bodies)),
                                    "menu": menu, "seconds": perf_counter() - start})
    for row in menu:
        print({key: row[key] for key in ("phase", "arm", "triplets", "aba", "origins",
                                         "unique_edges", "status")})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=("synthetic", "eyes"))
    args = parser.parse_args()
    {"synthetic": run_synthetic, "eyes": run_eyes}[args.target]()
