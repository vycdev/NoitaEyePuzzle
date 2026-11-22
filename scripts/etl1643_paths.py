"""Joint edge/glyph touch placement for the Noita card puzzle."""

from collections import Counter
from dataclasses import dataclass
from itertools import combinations

from ct1616_proof import raw_from_cipher, require
from tr1611_clauses import edge_ids, scan

MAX_NODES = 5000
MAX_DEPTH = 160


@dataclass(frozen=True)
class Paths:
    clauses: tuple
    literals: frozenset

    @classmethod
    def build(cls, clauses):
        unique = tuple(sorted({(g, tuple(sorted(path))) for g, path in clauses}))
        return cls(unique, frozenset((e, g) for g, path in unique for e in path))


def from_trie(cipher, n, readers, cutoff):
    """Use step 1616's indexed trie and bitmask scan."""
    trie = scan(cipher, n, readers, cutoff)
    clauses = Paths.build((g, edge_ids(mask)) for g, _, mask, _ in trie["pairs"])
    candidate = set()
    for glyph, nodes, mask, _ in trie["pairs"]:
        # A deepest endpoint is strictly below the lowest common ancestor.
        edge = max(nodes, key=lambda v: (trie["depths"][v], -v))
        require(mask & (1 << edge), "Endpoint edge is outside the path")
        candidate.add((edge, glyph))
    return trie, clauses, candidate


def reconstruct(cipher, n, readers, cutoff, trie, paths):
    """Rebuild all path clauses through step 1616's independent prefix-tuple scan."""
    raw, incoming, pairs = raw_from_cipher(cipher, n, readers, cutoff)
    checked = Paths.build((g, p) for g, family in raw.items() for p in family)
    require(checked == paths, "The independent path clauses disagree")
    require(pairs == len(trie["pairs"]), "The independent sighting-pair counts disagree")
    require(incoming == [[p, g] for p, g in zip(trie["parents"][1:], trie["labels"][1:], strict=True)],
            "The independent prefix IDs disagree")
    return checked, incoming


def witness(paths, chosen, width):
    """Check both the positive clauses and the shared per-edge cardinalities."""
    require(isinstance(chosen, list) and all(
        isinstance(row, list) and len(row) == 2 and all(type(i) is int for i in row) for row in chosen),
        "Malformed touch witness")
    mask = {tuple(row) for row in chosen}
    require(chosen == [list(row) for row in sorted(mask)] and mask <= paths.literals,
            "Repeated, unordered or out-of-scope touch")
    require(all(any((edge, glyph) in mask for edge in path) for glyph, path in paths.clauses),
            "Touch assignment misses a path")
    counts = Counter(edge for edge, _ in mask)
    peak = max(counts.values(), default=0)
    require(width is None or peak <= width, "Touch assignment exceeds edge capacity")
    return {"chosen": len(mask), "peak": peak}


def solve(paths, width, candidate=None, check=lambda: None):
    """Assign one Boolean per incidence. A proof exhausts every choice on an unhit path."""
    def sat(chosen):
        return {"status": "SAT", "witness": [list(row) for row in sorted(chosen)]}

    if candidate is None and width is None:
        candidate = frozenset((path[0], g) for g, path in paths.clauses)
    if candidate is not None:
        loads = Counter(e for e, _ in candidate)
        if width is None or max(loads.values(), default=0) <= width:
            return sat(candidate)

    visited = 0
    chosen = set()
    loads = Counter()

    def visit(active, depth):
        nonlocal visited
        check()
        if visited >= MAX_NODES or depth > MAX_DEPTH:
            raise TimeoutError("Joint branch cap")
        visited += 1
        if not active:
            return None
        possibilities = (([e for e in paths.clauses[i][1] if loads[e] < width], i) for i in active)
        choices, index = min(possibilities, key=lambda row: (len(row[0]), row[1]))
        glyph = paths.clauses[index][0]
        branches = []
        for edge in choices:
            chosen.add((edge, glyph))
            loads[edge] += 1
            remaining = [i for i in active if not (paths.clauses[i][0] == glyph and edge in paths.clauses[i][1])]
            child = visit(remaining, depth + 1)
            if child is None:
                return None
            loads[edge] -= 1
            chosen.remove((edge, glyph))
            branches.append([edge, child])
        return [index, branches]

    try:
        proof = visit(list(range(len(paths.clauses))), 0)
    except TimeoutError as exc:
        return {"status": "UNKNOWN", "reason": str(exc), "visited": visited}
    return sat(chosen) if proof is None else {"status": "UNSAT", "proof": proof}


def verify(paths, width, result, check=lambda: None):
    """Replay from the unmodified clauses, deriving every branch from the selected literals."""
    if result["status"] == "SAT":
        return witness(paths, result["witness"], width)
    if result["status"] == "UNKNOWN":
        return None
    require(result["status"] == "UNSAT" and width is not None, "Invalid status or uncapped refutation")
    nodes = 0
    used = set()

    def replay(node, depth):
        nonlocal nodes
        check()
        nodes += 1
        require(nodes <= MAX_NODES and depth <= MAX_DEPTH, "Refutation exceeds frozen node or depth budget")
        require(isinstance(node, list) and len(node) == 2, "Malformed refutation node")
        index, children = node
        require(type(index) is int and 0 <= index < len(paths.clauses), "Invalid clause index")
        glyph, path = paths.clauses[index]
        require(not any((e, glyph) in used for e in path), "Branch clause already hit")
        allowed = [e for e in path if sum(u == e for u, _ in used) < width]
        require(isinstance(children, list) and all(isinstance(row, list) and len(row) == 2
                and type(row[0]) is int for row in children), "Malformed edge branch")
        require([edge for edge, _ in children] == allowed, "Branch omits or adds an available edge")
        for edge, child in children:
            used.add((edge, glyph))
            replay(child, depth + 1)
            used.remove((edge, glyph))

    replay(result["proof"], 0)
    return {"proof_nodes": nodes}


def prune_conflict(paths, width, result, reserve_seconds, now, verify_result):
    """Attempt a deletion-minimal path conflict, keeping the last independently checked proof."""
    require(result["status"] == "UNSAT", "Conflict extraction requires an initial refutation")
    best, proof = paths, result
    deadline = now() + reserve_seconds
    unresolved = 0
    for clause in paths.clauses:
        if now() >= deadline:
            break
        trial = Paths.build(c for c in best.clauses if c != clause)
        outcome = solve(trial, width, check=lambda: check_deadline(now, deadline))
        if outcome["status"] == "UNKNOWN":
            unresolved += 1
            continue
        verify_result(trial, width, outcome)
        if outcome["status"] == "UNSAT":
            best, proof = trial, outcome
    else:
        return best, proof, unresolved == 0
    return best, proof, False


def check_deadline(now, deadline):
    if now() >= deadline:
        raise TimeoutError("Conflict minimization cap")
