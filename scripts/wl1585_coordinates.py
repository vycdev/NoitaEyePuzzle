"""R1: conjugate the fully known W4 packet into floor-reader coordinates."""
from collections import Counter, defaultdict
from dataclasses import replace

from cg1426_pool import MeteredFormula
from fm1577_common import legal
from fm1577_encoding import MovePool, keys as stock_keys, opening_root
from pysat.card import CardEnc, EncType
from sc1409_replay_sat import FALSE, Permutation, members
from w4r1482_paths import add_prefix_paths


def inverse(permutation):
    result = [None] * len(permutation)
    for old, new in enumerate(permutation):
        result[new] = old
    return result


def reposition(values, mapping):
    return [values[old] for old in inverse(mapping)]


def conjugate(row, mapping):
    return [mapping[value] for value in reposition(row, mapping)]


def floor_map(case):
    floor = [case.n * x // case.a for x in range(case.a)]
    old_holes = sorted(set(range(case.n)) - set(case.readers))
    new_holes = sorted(set(range(case.n)) - set(floor))
    mapping = inverse([*case.readers, *old_holes])
    targets = [*floor, *new_holes]
    return [targets[index] for index in mapping]


def relabel(case):
    p = floor_map(case)
    advance = conjugate(list(range(1, case.n)) + [0], p)
    assert all(legal(row, x, case.readers, "W4", case.n) for x, row in case.moves.items())
    moved = replace(case, names={p[site]: glyph for site, glyph in case.names.items()},
                    moves={x: conjugate(row, p) for x, row in case.moves.items()},
                    sites=[p[site] for site in case.readers])
    return moved, advance, p


def opening_with_advance(case, advance):
    if not case.moves:
        return opening_root(case, "W4")
    root = opening_root(replace(case, moves={}), "W4")
    if root["status"] == "UNSAT":
        return root
    domains = root["root_domains"]
    for x, row in case.moves.items():
        for dest, site in enumerate(row):
            domains[x * case.n + dest] &= 1 << advance[site]
    return root if all(domains) else {"status": "UNSAT"}


def keys(formula, case, domains, advance):
    """Step 1577 W4 key matrices, with the fixed advance as a parameter."""
    n, a = case.n, case.a
    names = Permutation(formula, domains[a*n:(a+1)*n])
    moves = []
    for x in range(a):
        masks = [0] * n
        for dest, mask in enumerate(domains[x*n:(x+1)*n]):
            for source in members(mask):
                masks[source] |= 1 << dest
        move = Permutation(formula, masks)
        moves.append(move)
        diagonal = [choices.get(old, FALSE) for choices, old in zip(move.inverse, advance, strict=True)]
        formula.phases.extend(lit for lit in diagonal if lit > 1)
        bound = 4 - diagonal.count(FALSE)
        displaced = [-lit for lit in diagonal if lit > 1]
        if bound < 0:
            formula.add()
        elif bound < len(displaced):
            cnf = CardEnc.atmost(displaced, bound=bound, top_id=formula.variables, encoding=EncType.seqcounter)
            formula.by_family[formula.family]["variables"] += max(0, cnf.nv-formula.variables)
            formula.variables = max(formula.variables, cnf.nv)
            for clause in cnf.clauses:
                formula.add(*clause)
    return names, moves


class CoordinatePool(MovePool):
    """The exact step 1577 known-prefix transport with conjugated key matrices."""

    def __init__(self, formula, case, root, advance):
        self.law = "W4"
        self.formula, self.case = formula, case
        self.n, self.a, self.readers = case.n, case.a, case.readers
        self.advance = advance
        self.factors, self.deferred_copies = {}, []
        self.topology = Counter()
        self.paths, self.known = [], {}
        self.blocked, self.deferred = {}, {}
        self.crib_phases, self.late_known, self.stock_links = None, set(), 0
        conflicting_cipher_history = False
        for crib, cipher in zip(case.crib, case.ciphertext, strict=True):
            assert None not in crib and len(crib) == len(cipher)
            path = [()]
            for x, glyph in zip(crib, cipher, strict=True):
                path.append(path[-1] + (glyph,))
                if self.known.setdefault(path[-1], x) != x:
                    conflicting_cipher_history = True
            self.paths.append(path)
        if root["status"] == "UNSAT" or conflicting_cipher_history:
            formula.add()
            self.names, self.moves, self.decks, self.letters = None, [], {}, {}
            return
        domains = root["root_domains"]
        self.names, self.moves = keys(formula, case, domains, advance)
        self.constant_route = [
            move.selected(set(), inverse=True)
            if all(len(row) == 1 for row in move.forward) and all(len(row) == 1 for row in move.inverse)
            else None
            for move in self.moves
        ]
        self.build_prefix(domains[self.a*self.n:])
        self.prepare("A")
        add_prefix_paths(self, root)
        assert not self.deferred_copies

    def candidate(self, values):
        retreat = inverse(self.advance)
        names = self.names.selected(values)
        rows = [[retreat[old] for old in move.selected(values, inverse=True)] for move in self.moves]
        return dict(q=names, T=rows), [move.selected(values) for move in self.moves]


def build(solver, original):
    case, advance, p = relabel(original)
    pool = CoordinatePool(MeteredFormula(solver), case, opening_with_advance(case, advance), advance)
    solver.attach(pool)
    return pool, p


def in_original(key, p):
    return key | {"q": reposition(key["q"], inverse(p)),
                  "T": [conjugate(row, inverse(p)) for row in key["T"]]}


def assumptions(pool, key, p):
    names = reposition(key["q"], p)
    rows = [conjugate(row, p) for row in key["T"]]
    result = [pool.names.forward[slot].get(glyph, FALSE) for slot, glyph in enumerate(names)]
    for move, row in zip(pool.moves, rows, strict=True):
        result.extend(move.inverse[dest].get(pool.advance[site], FALSE) for dest, site in enumerate(row))
    return result


class Occurrences:
    def __init__(self):
        self.incidence = defaultdict(Counter)

    def add_clause(self, clause):
        for lit in clause:
            self.incidence[abs(lit)][(lit > 0, len(clause))] += 1


class SelectedOccurrences(Occurrences):
    def __init__(self, literals):
        super().__init__()
        self.selected = set(literals)

    def add_clause(self, clause):
        for lit in clause:
            if abs(lit) in self.selected:
                self.incidence[abs(lit)][(lit > 0, len(clause))] += 1


def incidence_rows(incidence):
    return sorted([list(kind) + [count] for kind, count in incidence.items()])


def audit_order(original):
    moved, advance, p = relabel(original)
    old_root = opening_root(original, "W4")["root_domains"]
    new_root = opening_with_advance(moved, advance)["root_domains"]
    n, a = original.n, original.a
    for i in range(0, len(old_root), n):
        actual = reposition(old_root[i:i+n], p)
        if i < a*n:
            actual = [sum(1 << p[bit] for bit in members(mask)) for mask in actual]
        assert actual == new_root[i:i+n]
    old, new = Occurrences(), Occurrences()
    old_formula, new_formula = MeteredFormula(old), MeteredFormula(new)
    old_names, old_moves = stock_keys(old_formula, original, old_root, "W4")
    new_names, new_moves = keys(new_formula, moved, new_root, advance)
    differences = []
    for index, (before, after) in enumerate(zip([old_names, *old_moves], [new_names, *new_moves], strict=True)):
        for old_slot, choices in enumerate(before.forward):
            for old_value, literal in choices.items():
                value = p[old_value] if index else old_value
                mapped = after.forward[p[old_slot]][value]
                if literal == 1:
                    assert mapped == 1
                    continue
                assert mapped > 1
                if old.incidence[literal] != new.incidence[mapped]:
                    differences.append(dict(letter=index-1 if index else None, source_slot=old_slot,
                                            old_value=old_value, old_literal=literal, new_literal=mapped))
    examples = differences[:12]
    old_full = SelectedOccurrences(item["old_literal"] for item in examples)
    new_full = SelectedOccurrences(item["new_literal"] for item in examples)
    old_pool = MovePool(MeteredFormula(old_full), original,
                        {"status": "ROOT_COMPLETE", "root_domains": old_root}, "W4")
    new_pool = CoordinatePool(MeteredFormula(new_full), moved,
                              {"status": "ROOT_COMPLETE", "root_domains": new_root}, advance)
    for example in examples:
        example["old_key_incidence"] = incidence_rows(old.incidence[example["old_literal"]])
        example["new_key_incidence"] = incidence_rows(new.incidence[example["new_literal"]])
        example["old_full_incidence"] = incidence_rows(old_full.incidence[example["old_literal"]])
        example["new_full_incidence"] = incidence_rows(new_full.incidence[example["new_literal"]])
    different_full = [example for example in examples if
                      example["old_full_incidence"] != example["new_full_incidence"]]
    return dict(coordinate_map=p, advance=advance, matched_root_blocks=len(old_root)//n,
                old_key_cnf=old_formula.counts(), new_key_cnf=new_formula.counts(),
                old_full_cnf=old_pool.formula.counts(), new_full_cnf=new_pool.formula.counts(),
                differing_key_incidence=len(differences), checked_full_incidence=len(examples),
                differing_full_incidence=len(different_full), examples=examples)
