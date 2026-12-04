"""Re-derive W203 edges and validate exact graph decisions independently."""

import argparse
import csv
import itertools
import json
from collections import Counter
from pathlib import Path
from time import perf_counter

import screen

POPCOUNT = (0, 1, 1, 2, 1, 2, 2, 3)

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W203"
GENERATED = ROOT / "generated/work_W203"


def read(path):
    return json.loads(path.read_text())


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def literal_edges(bodies, phase, extended, trim=24):
    """Use whole triples and asynchronous implication, without primary graph helpers."""
    seeds = set()
    gaps = {}
    for message, values in enumerate(bodies):
        starts = list(range(phase + trim, len(values) - 2, 3))
        triples = [tuple(values[start:start + 3]) for start in starts]
        forced = [len(set(triplet)) == 2 and triplet[0] == triplet[2] for triplet in triples]
        for i, (a, b, _) in enumerate(triples):
            if not forced[i]:
                continue
            start = starts[i]
            seeds.add((tuple(sorted((a, b))), "aba", message, start, start))
            if i + 1 < len(triples) and forced[i + 1]:
                d = triples[i + 1][0]
                seeds.update((tuple(sorted((prior, d))), "adjacent", message, start, starts[i + 1])
                             for prior in (a, b))
            if extended and i + 2 < len(triples) and forced[i + 2]:
                middle = triples[i + 1]
                if len(set(middle)) == 3:
                    d = triples[i + 2][0]
                    gaps[(message, start, starts[i + 2])] = (
                        set(itertools.combinations(sorted(middle), 2)),
                        {tuple(sorted((a, d))), tuple(sorted((b, d)))},
                    )
    known = {pair for pair, *_ in seeds}
    justified = set(seeds)
    waiting = dict(gaps)
    while waiting:
        applied = []
        for location, (requires, implies) in waiting.items():
            if requires.issubset(known):
                justified.update((pair, "one_perfect", *location) for pair in implies)
                known.update(implies)
                applied.append(location)
        if not applied:
            break
        for location in applied:
            del waiting[location]
    return known, justified, gaps


def correct_color(edges, witness):
    return all(a in witness and b in witness and witness[a] != witness[b] for a, b in edges)


def replay_certificate(edges, result):
    if result["status"] == "SAT":
        witness = dict(result["witness"])
        need(set(witness.values()) <= {0, 1, 2}, "witness has too many colors")
        need(correct_color(edges, witness), "witness violates an edge")
        return 0
    if result["status"] != "UNSAT":
        return 0
    proof = result["proof"]
    if "loop" in proof:
        need((proof["loop"], proof["loop"]) in edges, "invented loop")
        return 1
    vertices = {v for pair in edges for v in pair}
    need(all(a != b for a, b in edges), "unexpected loop in branch proof")

    def visit(node, colors):
        v = node["vertex"]
        need(v in vertices and v not in colors, "invalid split vertex")
        candidates = set(range(min(3, len(set(colors.values())) + 1)))
        for left, right in edges:
            if left == v and right in colors:
                candidates.discard(colors[right])
            if right == v and left in colors:
                candidates.discard(colors[left])
        branches = node["branches"]
        supplied = {color for color, _ in branches}
        need(len(branches) == len(supplied) and supplied == candidates, "missing or extra branch")
        return 1 + sum(visit(child, {**colors, v: color}) for color, child in branches)

    return visit(proof, {})


def independent_color(edges):
    """Three-domain propagation, low-degree deletion and independent exact branching."""
    adjacency = {x: set() for pair in edges for x in pair}
    for a, b in edges:
        if a == b:
            return False
        adjacency[a].add(b)
        adjacency[b].add(a)
    for vertex in list(adjacency):
        todo = [vertex]
        while todo:
            candidate = todo.pop()
            if candidate in adjacency and len(adjacency[candidate]) < 3:
                for neighbor in adjacency.pop(candidate):
                    adjacency[neighbor].remove(candidate)
                    todo.append(neighbor)

    def visit(domains):
        if not all(domains.values()):
            return False
        open_vertices = [v for v in domains if POPCOUNT[domains[v]] != 1]
        if not open_vertices:
            return all(domains[v] != domains[n] for v in adjacency for n in adjacency[v])
        vertex = min(open_vertices, key=lambda v: (POPCOUNT[domains[v]], -len(adjacency[v]), v))
        for bit in (1, 2, 4):
            if not domains[vertex] & bit:
                continue
            revised = dict(domains)
            revised[vertex] = bit
            todo = [vertex]
            while todo:
                fixed = todo.pop()
                for neighbor in adjacency[fixed]:
                    before = revised[neighbor]
                    after = before & ~revised[fixed]
                    if after != before:
                        revised[neighbor] = after
                        if POPCOUNT[after] == 1:
                            todo.append(neighbor)
            if visit(revised):
                return True
        return False

    masks = {v: 7 for v in adjacency}
    if masks:
        masks[next(iter(masks))] = 1
        for neighbor in adjacency[next(iter(masks))]:
            masks[neighbor] &= ~1
    return visit(masks)


def verify_result(bodies, row, trim=24):
    edges, origins, gaps = literal_edges(bodies, row["phase"], row["arm"] == "gap1", trim)
    need(row["unique_edges"] == len(edges), "edge count changed under independent closure")
    if row["status"] != "UNKNOWN":
        need(independent_color(edges) == (row["status"] == "SAT"), "colorability disagreement")
    graph = row.get("graph")
    if graph is None:
        # Compact SAT rows store no coloring or edge inventory. Rebuild the primary
        # edge origins and compare them with the independent derivation below.
        primary, _ = screen.build_graph(bodies, row["phase"], row["arm"] == "gap1", trim)
        graph = list(primary.items())
    seen = set()
    first_round = {tuple(pair): min(origin[0] for origin in sources) for pair, sources in graph}
    for pair, locations in graph:
        for round_number, kind, message, start, end in locations:
            fact = (tuple(pair), kind, message, start, end)
            need(fact not in seen and fact in origins, "wrong or duplicated edge origin")
            if kind == "one_perfect":
                prerequisite, _ = gaps[(message, start, end)]
                need(all(first_round[p] < round_number for p in prerequisite), "circular gap proof")
            else:
                need(round_number == 0, "seed edge listed in wrong round")
            seen.add(fact)
    need(seen == origins, "listed provenance incomplete")
    need(set(first_round) == edges, "listed edges incomplete")
    proof_nodes = replay_certificate(edges, row["decision"]) if "decision" in row else 0
    if "obstruction" in row:
        obstruction = {tuple(pair) for pair in row["obstruction"]["edges"]}
        need(obstruction <= edges, "obstruction contains extraneous edge")
        proof_nodes += replay_certificate(obstruction, row["obstruction"]["decision"])
        need(not independent_color(obstruction), "obstruction is colorable")
    return len(edges), len(origins), proof_nodes


def profile_trace(values, phase, trim=0):
    profiles = []
    last = None
    breaks = 0
    for start in range(phase + trim, len(values) - 2, 3):
        part = values[start:start + 3]
        counts = Counter(part)
        if len(counts) == 1:
            return None, None
        shape = tuple(part.index(item) for item in part)
        profiles.append(shape)
        if len(counts) == 2:
            double = next(c for c, count in counts.items() if count == 2)
            if last is not None and last != double:
                breaks += 1
            last = ({0, 1, 2} - counts.keys()).pop()
    return profiles, breaks


def replay_synthetic():
    start = perf_counter()
    packets = read(GENERATED / "primary_packets.json")
    rows = read(RESULTS / "synthetic.json")
    need(len(packets) == len(rows["pairs"]) == 48, "wrong synthetic packet count")
    counts = Counter()
    control_breaks = []
    for packet, summary in zip(packets, rows["pairs"]):
        need(packet["index"] == summary["index"], "packet order differs")
        chart = packet["chart"]
        need(sorted(Counter(chart).values()) == [27, 28, 28], "unbalanced plant chart")
        phase = packet["phase"]
        trace_sets = {}
        for arm in ("plant", "null"):
            trace_sets[arm] = []
            for labels, classes in zip(packet[arm]["bodies"], packet[arm]["classes"]):
                need(classes == [chart[label] for label in labels], "class trace differs")
                need(all(a != b for a, b in zip(labels, labels[1:])), "adjacent double")
                profiles, breaks = profile_trace(classes, phase)
                need(profiles is not None, "illegal true-phase class profile")
                if arm == "plant":
                    need(breaks == 0, "illegal plant recurrence")
                trace_sets[arm].append(profiles)
            for row in summary["arms"][arm]:
                edges, origins, proof = verify_result(packet[arm]["bodies"], row)
                counts.update(edges=edges, origins=origins, proof_nodes=proof, graphs=1)
                if row["phase"] == phase and arm == "plant":
                    need(row["status"] == "SAT", "true phase rejected")
                    graph, _, _ = literal_edges(packet[arm]["bodies"], phase, row["arm"] == "gap1")
                    need(correct_color(graph, dict(enumerate(chart))), "unsound plant edge")
        need(trace_sets["plant"] == trace_sets["null"], "matched control shape changed")
        control_breaks.append(sum(profile_trace(classes, phase, trim=24)[1]
                                  for classes in packet["null"]["classes"]))
    for row in rows["fixture"]:
        edges, origins, proof = verify_result(screen.FIXTURE, row, trim=0)
        counts.update(edges=edges, origins=origins, proof_nodes=proof, graphs=1)
    need([row["status"] for row in rows["fixture"]] == ["SAT", "UNSAT"], "gap fixture failed")
    screen.write_json(RESULTS, "synthetic_replay.json", {
        **counts, "control_passes_supplied_chart": control_breaks.count(0),
        "control_breaks": control_breaks, "seconds": perf_counter() - start,
    })


def physical_eyes():
    messages = read(ROOT / "data/derived/messages.json")["messages"]
    grouped = {name: [] for name in screen.NAMES}
    with (ROOT / "data/derived/trigrams.csv").open(newline="") as handle:
        for record in csv.DictReader(handle):
            grouped[record["message"]].append(record)
    bodies, physical = [], []
    for name in screen.NAMES:
        metadata = messages[name]
        frame = metadata["rendered_stream"].split("5")[:-1]
        need([list(map(int, row)) for row in frame] == metadata["rows"], "orientation rows differ")
        used = set()
        row_words = []
        for record, stored in itertools.zip_longest(grouped[name], metadata["trigrams"]):
            index = len(row_words)
            need(int(record["index"]) == stored["index"] == index, "CSV order differs")
            upper = 2 * int(record["row_pair"])
            group = sum(word["row_pair"] == upper // 2 and word["type"] == record["type"]
                        for word in row_words)
            col = 3 * group
            if record["type"] == "up":
                vertices = [[upper, col], [upper, col + 1], [upper + 1, col]]
            elif record["type"] == "down":
                vertices = [[upper + 1, col + 2], [upper + 1, col + 1], [upper, col + 2]]
            else:
                raise ValueError("unrecognized triangle")
            digits = "".join(frame[r][c] for r, c in vertices)
            value = int(digits, 5)
            need(vertices == stored["coordinates"], "physical coordinates differ")
            need(digits == record["digits_base5"] == "".join(map(str, stored["digits"])),
                 "physical digits differ")
            need(value == int(record["value"]) == stored["value"] == metadata["values"][index],
                 "physical values differ")
            for r, c in vertices:
                need((r, c) not in used, "overlapping physical triangles")
                used.add((r, c))
            row_words.append({"raw_index": index, "value": value, "coordinates": vertices,
                              "row_pair": upper // 2, "type": record["type"]})
        need(len(used) == sum(map(len, frame)), "incomplete physical triangle coverage")
        bodies.append([t["value"] for t in row_words][1:])
        physical.append(row_words)
    return bodies, physical


def replay_eyes():
    start = perf_counter()
    bodies, physical = physical_eyes()
    report = read(RESULTS / "eyes.json")
    need(list(map(len, bodies)) == report["lengths"], "body lengths differ")
    counts = Counter()
    certificates = []
    for row in report["menu"]:
        edges, origins, proof = verify_result(bodies, row)
        counts.update(edges=edges, origins=origins, proof_nodes=proof, graphs=1)
        if "obstruction" not in row:
            continue
        necessary = {tuple(pair) for pair in row["obstruction"]["edges"]}
        origins_by_edge = {tuple(pair): sources for pair, sources in row["graph"]}
        traced = []
        while necessary:
            pair = min(necessary)
            necessary.remove(pair)
            source = min(origins_by_edge[pair])
            _, kind, message, first, last = source
            if kind == "one_perfect":
                middle = sorted(bodies[message][first+3:first+6])
                necessary.update(itertools.combinations(middle, 2))
            traced.append({"edge": pair, "origin": source, "message": screen.NAMES[message],
                           "physical": physical[message][first+1:last+4]})
        certificates.append({"phase": row["phase"], "arm": row["arm"], "origins": traced})
    screen.write_json(RESULTS, "eye_replay.json", {
        **counts, "physical_trigrams": sum(len(body) + 1 for body in bodies),
        "contradictions": certificates, "seconds": perf_counter() - start,
    })


def no_adjacent_words(length):
    words = [(v,) for v in range(4)]
    for _ in range(length - 1):
        words = [(*word, v) for word in words for v in range(4) if v != word[-1]]
    return words


def tiny():
    start = perf_counter()
    all_charts = [(chart, {pair for pair in itertools.combinations(range(4), 2)
                           if chart[pair[0]] != chart[pair[1]]})
                  for chart in itertools.product(range(3), repeat=4)]
    counts = Counter()
    # Test every word and chart, caching literal traces shared by different words.
    legality = {}
    for length in (3, 6, 9):
        for word in no_adjacent_words(length):
            legal = []
            for chart, differences in all_charts:
                class_word = tuple(chart[v] for v in word)
                if class_word not in legality:
                    _, breaks = profile_trace(class_word, 0)
                    legality[class_word] = breaks == 0
                if legality[class_word]:
                    legal.append(differences)
            counts.update(words=1, word_chart_tests=len(all_charts), legal_word_charts=len(legal))
            for extended in (False, True):
                graph, _ = screen.build_graph([word], 0, extended, trim=0)
                oracle, _, _ = literal_edges([word], 0, extended, trim=0)
                need(set(graph) == oracle, "small edge sets differ")
                need(all(graph.keys() <= differences for differences in legal), "unsound graph edge")
                result = screen.color_graph(graph)
                need((result["status"] == "SAT") == any(graph.keys() <= differences
                                                         for _, differences in all_charts),
                     "graph decision differs from explicit chart")
                counts.update(word_graphs=1, word_proof_nodes=replay_certificate(oracle, result))
    edges = list(itertools.combinations(range(5), 2))
    universe = list(itertools.product(range(3), repeat=5))
    for mask in range(1 << len(edges)):
        graph = {pair for bit, pair in enumerate(edges) if (mask >> bit) & 1}
        oracle = sum(all(chart[a] != chart[b] for a, b in graph) for chart in universe) > 0
        result = screen.color_graph(graph)
        need((result["status"] == "SAT") == oracle == independent_color(graph),
             "five-vertex coloring disagreement")
        counts.update(graphs=1, graph_charts=len(universe), graph_proof_nodes=replay_certificate(graph, result))
    need(replay_certificate({(0, 0)}, screen.color_graph({(0, 0)})) == 1, "self-edge case failed")
    screen.write_json(RESULTS, "tiny.json", {**counts, "seconds": perf_counter() - start})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=("synthetic", "eyes", "tiny"))
    args = parser.parse_args()
    {"synthetic": replay_synthetic, "eyes": replay_eyes, "tiny": tiny}[args.target]()
