"""Certify the maximum number of disjoint strict Grimm validation pairs."""

from collections import defaultdict
from functools import lru_cache
import heapq
from itertools import combinations, groupby, product
import time
import unicodedata

from enroll import catalog, sections
from protocol import NOTE, OUT, PHASES, ROOT, SOURCE_PATHS, digest, pins, utc, verify_freeze, write
from replay import shape

SOURCE = "tales_fi"
CPU_LIMIT = 60
POP = getattr(int, "bit_count", lambda i: bin(i).count("1"))


def overlaps(a, b):
    return a[0] == b[0] and a[1] < b[2] and b[1] < a[2]


def indexed_candidates(book):
    roots, donors = catalog(book, PHASES["validation"])
    groups = defaultdict(list)
    for root in roots:
        groups[root.signature].append(root)
    natural, controlled = [], []
    for signature, group in groups.items():
        for a, b in combinations(group, 2):
            if a.section == b.section or a.opening_letters == b.opening_letters or a.tail_letters == b.tail_letters:
                continue
            arms = tuple((w.section, w.start, w.start + 32) for w in (a, b))
            natural.append(arms)
            possible = []
            for root in arms:
                section = root[0]
                options = []
                for start in donors[section, signature[-1]]:
                    span = section, start, start + 20
                    tail = "".join(book[section][start:start + 20])
                    if not overlaps(root, span) and tail not in (a.tail_letters, b.tail_letters):
                        options.append((span, tail))
                possible.append(options)
            for left, right in product(*possible):
                if left[1] != right[1]:
                    controlled.append((*arms, left[0], right[0]))
    return tuple(sorted(natural)), tuple(sorted(controlled))


def literal_candidates(book):
    groups, tails = defaultdict(list), defaultdict(list)
    for n in range(34, 51):
        body = book[n]
        for end in range(20, len(body) + 1):
            first = end - 20
            tail = body[first:end]
            key = (tail[0][0], shape(tail))
            tails[n, key].append((first, "".join(tail)))
            if first >= 12:
                opener = body[first - 12:first]
                letters = "".join(opener)
                groups[letters[-3:], shape(opener), key].append(
                    ((n, first - 12, end), letters, "".join(tail))
                )
    natural, controlled = [], []
    for (_, _, tail_key), entries in groups.items():
        for i, (start, opener, tail) in enumerate(entries):
            a, lo, hi = start
            for other, other_opener, other_tail in entries[i + 1:]:
                b, other_lo, other_hi = other
                if a == b or (opener == other_opener or tail == other_tail):
                    continue
                natural.append((start, other))
                for x, x_tail in tails[a, tail_key]:
                    if (x + 20 > lo and x < hi) or x_tail in (tail, other_tail):
                        continue
                    for y, y_tail in tails[b, tail_key]:
                        if (y + 20 > other_lo and y < other_hi) or y_tail in (tail, other_tail, x_tail):
                            continue
                        controlled.append((start, other, (a, x, x + 20), (b, y, y + 20)))
    return tuple(sorted(natural)), tuple(sorted(controlled))


def parse_grimm_validation():
    lines = (ROOT / SOURCE_PATHS[SOURCE]).read_bytes().decode("utf-8-sig").splitlines()
    footer = next(i for i, line in enumerate(lines) if line.startswith("End of Project Gutenberg's "))
    marks = [lines.index(f"{i}.", 0, footer) for i in range(34, 51)]
    sections = {}
    for n, (lo, hi) in enumerate(zip(marks, marks[1:] + [footer]), 34):
        nonblank = next(i for i in range(lo + 1, hi) if lines[i].strip())
        first = next(i for i in range(nonblank + 1, hi) if not lines[i].strip())
        text = unicodedata.normalize("NFC", "\n".join(lines[first:hi]))
        normalized = unicodedata.normalize("NFC", text.upper())
        sections[n] = ["".join(run) for is_letter, run in groupby(
            normalized, lambda c: unicodedata.category(c).startswith("L")
        ) if is_letter]
    return sections


def bits(mask):
    while mask:
        last = mask & -mask
        yield last.bit_length() - 1
        mask ^= last


def interval_graph(vertices):
    events = defaultdict(list)
    for i, spans in enumerate(vertices):
        for section, lo, hi in spans:
            events[section].append((lo, hi, i))
    graph = [0] * len(vertices)
    for section in events.values():
        active = []
        for lo, hi, i in sorted(section):
            while active and active[0][0] <= lo:
                heapq.heappop(active)
            for _, j in active:
                assert i != j
                graph[i] |= 1 << j
                graph[j] |= 1 << i
            heapq.heappush(active, (hi, i))
    return tuple(graph)


def cell_incidence(vertices):
    by_cell = defaultdict(int)
    for i, spans in enumerate(vertices):
        cells = {(section, word) for section, lo, hi in spans for word in range(lo, hi)}
        assert len(cells) == sum(hi - lo for _, lo, hi in spans)
        for cell in cells:
            by_cell[cell] |= 1 << i
    return tuple(sorted(set(by_cell.values())))


def incidence_graph(groups, size):
    graph = [0] * size
    for group in groups:
        for i in bits(group):
            graph[i] |= group ^ (1 << i)
    return tuple(graph)


def greedy(graph, candidates):
    result = 0
    while candidates:
        next_node = min(bits(candidates), key=lambda i: POP(graph[i] & candidates))
        flag = 1 << next_node
        result |= flag
        candidates &= ~(flag | graph[next_node])
    return result


def cliques(graph, candidates):
    count = 0
    while candidates:
        eligible = candidates
        while eligible:
            next_node = max(bits(eligible), key=lambda i: POP(graph[i] & eligible))
            candidates ^= 1 << next_node
            eligible &= graph[next_node]
        count += 1
    return count


def component(graph, candidates):
    found = 0
    queue = candidates & -candidates
    while queue:
        element = queue & -queue
        queue ^= element
        found |= element
        queue |= graph[element.bit_length() - 1] & candidates & ~found
    return found


class Capped(Exception):
    pass


def graph_search(graph, limit):
    cpu_start = time.process_time()

    @lru_cache(maxsize=None)
    def search(active):
        if time.process_time() - cpu_start > limit:
            raise Capped
        if not active:
            return 0
        apart = component(graph, active)
        if apart != active:
            return search(apart) | search(active ^ apart)
        lower = greedy(graph, active)
        upper = cliques(graph, active)
        if POP(lower) == upper:
            return lower
        pivot = max(bits(active), key=lambda i: POP(graph[i] & active))
        flag = 1 << pivot
        yes = search(active & ~(flag | graph[pivot])) | flag
        if POP(yes) > POP(lower):
            lower = yes
        without = active ^ flag
        if POP(lower) < upper and cliques(graph, without) > POP(lower):
            no = search(without)
            if POP(no) > POP(lower):
                return no
        return lower

    universe = (1 << len(graph)) - 1
    try:
        optimum = search(universe)
        status = "complete"
    except Capped:
        optimum = greedy(graph, universe)
        status = "capped"
    stats = {"status": status, "states": search.cache_info().misses,
             "initial_clique_upper": cliques(graph, universe),
             "cpu_seconds": time.process_time() - cpu_start}
    return optimum, stats


def cell_search(groups, graph, limit):
    cpu_start = time.process_time()

    @lru_cache(maxsize=None)
    def search(active):
        if time.process_time() - cpu_start > limit:
            raise Capped
        if not active:
            return 0
        busy = max((group & active for group in groups), key=POP, default=0)
        if POP(busy) < 2:
            return active
        isolated = sum(1 << i for i in bits(active) if not graph[i] & active)
        if isolated:
            return isolated | search(active ^ isolated)
        subgraph = component(graph, active)
        if subgraph != active:
            return search(subgraph) | search(active ^ subgraph)
        options = [active ^ busy]
        payload = [0]
        for i in bits(busy):
            flag = 1 << i
            options.append(active & ~(graph[i] | flag))
            payload.append(flag)
        result = max((search(remaining) | chosen for remaining, chosen in zip(options, payload)), key=POP)
        return result

    active = (1 << len(graph)) - 1
    try:
        optimum = search(active)
        status = "complete"
    except Capped:
        optimum = greedy(graph, active)
        status = "capped"
    return optimum, {"status": status, "states": search.cache_info().misses,
                     "cpu_seconds": time.process_time() - cpu_start}


def tiny():
    tests = 0
    for size in range(6):
        pairs = list(combinations(range(size), 2))
        for sample in range(1 << len(pairs)):
            active_edges = [(i, j) for bit, (i, j) in enumerate(pairs) if sample & (1 << bit)]
            groups = tuple((1 << i) | (1 << j) for i, j in active_edges)
            graph = incidence_graph(groups, size)
            brute = max(POP(s) for s in range(1 << size) if all(POP(s & cell) < 2 for cell in groups))
            a, a_status = graph_search(graph, CPU_LIMIT)
            b, b_status = cell_search(groups, graph, CPU_LIMIT)
            assert POP(a) == POP(b) == brute and a_status["status"] == b_status["status"] == "complete"
            tests += 1
    return tests


def replay_witness(ids, vertices):
    selected = [vertices[i] for i in bits(ids)]
    spans = [span for packet in selected for span in packet]
    assert not any(overlaps(a, b) for a, b in combinations(spans, 2))
    return selected


def main():
    wall = time.perf_counter()
    verify_freeze()
    protocol = (NOTE.read_text().split("### Follow-up 1", 1)[1]
                .split("\n### Follow-up ", 1)[0].split("\n## Results\n", 1)[0].strip())
    write(OUT / "capacity_freeze.json", {
        "utc": utc(), "protocol_sha256": digest(protocol.encode()),
        "inputs_and_code": pins([OUT / "freeze.json", OUT / "input_seal.json",
                                 ROOT / "scripts/work/W421/capacity.py"]),
    })
    small_graphs = tiny()
    books = sections(SOURCE, SOURCE_PATHS[SOURCE])
    indexed = indexed_candidates(books)
    literal = literal_candidates(parse_grimm_validation())
    assert indexed == literal
    result = {}
    for name, packings in zip(("natural", "fully_controlled"), indexed):
        graph_a = interval_graph(packings)
        by_cell = cell_incidence(packings)
        graph_b = incidence_graph(by_cell, len(packings))
        assert graph_a == graph_b
        first, a_stats = graph_search(graph_a, CPU_LIMIT)
        second, b_stats = cell_search(by_cell, graph_b, CPU_LIMIT)
        exact = a_stats["status"] == b_stats["status"] == "complete"
        if exact:
            assert POP(first) == POP(second)
        result[name] = {
            "candidate_packets": len(packings),
            "conflicts": sum(POP(g) for g in graph_a) // 2, "distinct_collision_cell_masks": len(by_cell),
            "interval_search": dict(a_stats, witness=replay_witness(first, packings), size=POP(first)),
            "cell_search": dict(b_stats, witness=replay_witness(second, packings), size=POP(second)),
            "certified_max": POP(first) if exact else None,
        }
    write(OUT / "capacity.json", {
        "utc": utc(), "freeze": pins([OUT / "capacity_freeze.json"]), "tiny_graph_checks": small_graphs,
        "result": result, "wall_seconds": time.perf_counter() - wall,
        "regenerate": "python3 -B scripts/work/W421/capacity.py",
    })


if __name__ == "__main__":
    main()
