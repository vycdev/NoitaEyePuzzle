"""Exact W4 transport through the four displaced-arc ports."""
from cg1426_pool import MeteredFormula
from fm1577_encoding import MovePool, opening_root
from sc1409_replay_sat import FALSE, TRUE
from sc1409_sat import Deck
from wd1579_lazy import LazyMovePool


class PortMovePool(MovePool):
    """Share the existing displaced-arc channels across known transitions."""

    make_port_rows = LazyMovePool.make_port_rows
    select_port = LazyMovePool.select_port
    copy_sparse_suffix = LazyMovePool.copy_sparse_suffix

    def __init__(self, solver, case, *, linked_plane=False):
        self.port_rows = None
        self.static_ports = {}
        self.linked_plane = linked_plane
        super().__init__(MeteredFormula(solver), case, opening_root(case, "W4"), "W4")
        solver.attach(self)

    def move_deck(self, source, destination, move):
        f, n = self.formula, self.n
        if move not in self.static_ports:
            if self.port_rows is None:
                with f.section("w4_displaced_arc_channels"):
                    self.port_rows = self.make_port_rows()
            letter = self.moves.index(move)
            with f.section("w4_known_port_guards"):
                self.static_ports[move] = [
                    (self.select_port({letter: TRUE}, port, 0),
                     self.select_port({letter: TRUE}, port, 1))
                    for port in range(min(4, n))
                ]
        before, after = self.deck_bits(source), self.deck_bits(destination)
        for targets, origins in self.static_ports[move]:
            carried = [f.fresh() for _ in range(self.label_width)]
            for site, guard in origins.items():
                if site < n:
                    for left, right in zip(before[site], carried, strict=True):
                        f.equality(guard, left, right)
            for site, guard in targets.items():
                if site < n:
                    for left, right in zip(carried, after[site], strict=True):
                        f.equality(guard, left, right)
        for site in range(n):
            original = (site+1) % n
            guard = move.inverse[site].get(original, FALSE)
            for left, right in zip(before[original], after[site], strict=True):
                f.equality(guard, left, right)
        if self.linked_plane:
            with f.section("direct_low_bit_plane"):
                for site, arcs in enumerate(move.inverse):
                    for old, arc in arcs.items():
                        if old != (site+1) % n:
                            f.equality(arc, before[old][0], after[site][0])
        self.topology["known_port_edges"] += 1

    def suffix_transport(self, edge, choices):
        if len(choices) == 1:
            self.compact_suffix(edge, choices)
            return
        # The known-letter ports and the hidden-letter multiplexer denote the
        # same direct matrices. Every glyph still has to land on a reader.

        with self.formula.section("suffix_port_transport"):
            target = Deck(self.formula, self.n)
            self.copy_sparse_suffix(self.decks[edge[:-1]], target, choices)
        self.decks[edge] = target
        self.topology.update(suffix_links=1, hidden_port_edges=1)
