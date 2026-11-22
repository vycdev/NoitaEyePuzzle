"""Refine the exact W4 prefix formula one dormant letter row at a time."""
from collections import Counter
from contextlib import ExitStack
import ctypes
from pathlib import Path
import sys
from time import process_time
from unittest.mock import patch

import cf1583_worker as stock
from cg1426_pool import MeteredFormula, ProjectedModel
from ck1571_transport import CheckedCadical
from cl1466_engine import load_case
from fm1577_common import awake, read, write
from fm1577_encoding import MovePool, opening_root
from fm1577_worker import limit_reads
from sc1409_replay_sat import TRUE
from sc1409_sat import FixedValues


def trie(case):
    """First occurrence in packet body order, then left to right within a body."""
    edges = {}
    for crib, body in zip(case.crib, case.ciphertext, strict=True):
        assert None not in crib and len(crib) == len(body)
        parent = ()
        for letter, glyph in zip(crib[:-1], body[:-1], strict=True):
            child = parent + (glyph,)
            edges.setdefault(child, (parent, child, letter))
            parent = child
    return list(edges.values())


def row_plan(edges):
    counts = Counter(letter for _, _, letter in edges)
    cap = len(edges) // 10
    rows, total = [], 0
    for letter in sorted(counts, key=lambda x: (counts[x], x)):
        if total + counts[letter] > cap:
            break
        rows.append(letter)
        total += counts[letter]
    return dict(distinct_edges=len(edges), cap=cap, edge_counts=dict(sorted(counts.items())),
                selected_rows=rows, selected_edges=total)


class RowPool(MovePool):
    def __init__(self, formula, case, root):
        self.edges = trie(case)
        self.plan = row_plan(self.edges)
        self.pending = {letter: [] for letter in self.plan["selected_rows"]}
        self.restored = []
        super().__init__(formula, case, root, "W4")
        self.plan["dormant_edges"] = sum(map(len, self.pending.values()))
        self.plan["dormant_by_row"] = {row: len(links) for row, links in self.pending.items()}

    def build_prefix(self, domains):
        self.row_by_move = {move: letter for letter, move in enumerate(self.moves)}
        super().build_prefix(domains)
        assert list(self.decks)[1:] == [child for _, child, _ in self.edges]
        # Each dormant edge starts a new component. Its target needs the
        # bijection that active transports would have inherited from reset.
        with self.formula.section("cut_state_bijections"):
            for links in self.pending.values():
                for _, deck, _ in links:
                    self.enforce_bijection(deck)

    def move_deck(self, source, destination, move):
        letter = self.row_by_move[move]
        if letter in self.pending:
            self.pending[letter].append((source, destination, move))
        else:
            super().move_deck(source, destination, move)

    def enforce_bijection(self, deck):
        formula = self.formula
        by_glyph = [[] for _ in range(self.n)]
        for slot in range(self.n):
            bits = deck.bits(slot)
            for glyph in range(1 << len(bits)):
                word = [bit if glyph >> i & 1 else -bit for i, bit in enumerate(bits)]
                if -TRUE in word:
                    continue
                terms = [lit for lit in word if lit != TRUE]
                if glyph >= self.n:
                    formula.add(*(-lit for lit in terms))
                elif len(terms) <= 1:
                    by_glyph[glyph].append(terms[0] if terms else TRUE)
                else:
                    at = formula.fresh()
                    formula.add(at, *(-lit for lit in terms))
                    by_glyph[glyph].append(at)
        for occurrences in by_glyph:
            formula.amo(occurrences)

    def first_violation(self, values):
        root = self.names.selected(values)
        decks = {}
        for path, deck in self.decks.items():
            if deck.permutation is self.names:
                decks[path] = [root[slot] for slot in deck.slots]
            else:
                assert deck.permutation is None
                decks[path] = [sum(1 << bit for bit, lit in enumerate(deck.bits(site)) if lit in values)
                               for site in range(self.n)]
        routes = [move.selected(values, inverse=True) for move in self.moves]
        first = None
        for index, (parent, child, letter) in enumerate(self.edges):
            if [decks[parent][old] for old in routes[letter]] != decks[child]:
                if letter not in self.pending or self.constant_route[letter] is not None:
                    raise AssertionError(f"Active transport violated at trie edge {index}, row {letter}")
                if first is None:
                    first = index, letter
        return first

    def restore(self, index, letter):
        links = self.pending.pop(letter)
        assert links
        before = self.formula.counts()
        with self.formula.section("prefix_transport"):
            for link in links:
                super().move_deck(*link)
        after = self.formula.counts()
        assert after["clauses"] > before["clauses"]
        self.restored.append(dict(row=letter, first_violated_edge=index, edges=len(links),
                                  clauses=after["clauses"]-before["clauses"]))


class RowCadical(CheckedCadical):
    def __init__(self, *args, **kwargs):
        self.proposals = 0
        self.first_proposal = None
        self.began = awake()
        super().__init__(*args, **kwargs)

    def check(self):
        if self.projected is None:
            self.projected = ProjectedModel(FixedValues(self))
        self.proposals += 1
        if self.first_proposal is None:
            self.first_proposal = awake() - self.began
        violation = self.encoding.first_violation(self.projected)
        if violation is None:
            return True
        self.encoding.restore(*violation)
        self.encoding.restored[-1].update(proposal=self.proposals, awake_seconds=awake()-self.began)
        return False


def build(solver, case, law):
    assert law == "W4"
    pool = RowPool(MeteredFormula(solver), case, opening_root(case, law))
    solver.attach(pool)
    return pool


def main(output, stop, mode, path):
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    limit_reads([path, output, output.with_suffix(".json.tmp")])
    packet, case = read(path), load_case(path)
    original = stock.build
    constructor = original if mode == "stock" else build
    pool, solve_started_cpu = None, None
    assert mode in {"stock", "refine"}

    def capture(solver, case, law):
        nonlocal pool
        pool = constructor(solver, case, law)
        return pool

    def publish(result):
        nonlocal solve_started_cpu
        cpu = process_time()
        if solve_started_cpu is None:
            solve_started_cpu = cpu
        solver = pool.formula.solver
        result.update(build_cpu_seconds=solve_started_cpu-began_cpu,
                      solve_cpu_seconds=cpu-solve_started_cpu,
                      solve_seconds=result["elapsed_seconds"]-result["build_seconds"],
                      first_prefix_witness_seconds=result["first_candidate_seconds"],
                      candidates=(solver.proposals if mode == "refine"
                                  else int(result["first_candidate_seconds"] is not None)),
                      first_relaxed_proposal_seconds=(solver.first_proposal if mode == "refine" else None),
                      restorations=pool.restored if mode == "refine" else [],
                      row_plan=pool.plan if mode == "refine" else None)
        write(output, result)

    with ExitStack() as stack:
        stack.enter_context(patch.object(stock, "build", capture))
        if mode == "refine":
            stack.enter_context(patch.object(stock, "CheckedCadical", RowCadical))
        began_cpu = process_time()
        # Preserve the stock solver, phases, budgets and independent crop replay.
        stock.search("prefix", packet, case, deadline=stop, publish=publish)


if __name__ == "__main__":
    out, stop, mode, path = sys.argv[1:]
    main(Path(out), float(stop), mode, Path(path))
