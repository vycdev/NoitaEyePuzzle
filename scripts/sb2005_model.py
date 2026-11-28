"""Encode the Separator16 anonymous-reader order with cumulative site bounds."""
from cm1959_model import Contradiction, ImpossibleCrib, move_domains, trie_crib
from jl1966_model import IncrementalJoin
from jc1962_model import crib_geometry, crib_sites
from mf1956_model import opening_tree


def cumulative_bounds(formula, row, n):
    """At each threshold p, return the literal for reader site <= p."""
    bounds = []
    last = None
    for p in range(n):
        site = row.get(p)
        if site is not None:
            if last is None:
                last = site
            else:
                earlier = last
                last = formula.new()
                formula.add([-earlier, last])
                formula.add([-site, last])
                formula.add([-last, earlier, site])
        bounds.append(last)
    return bounds


class BoundJoin(IncrementalJoin):
    def add_sites(self, domains, origin, delta, order_absent):
        site = super().add_sites(domains, origin, delta, False)
        f = self.f
        variables, clauses = f.variables, f.clauses
        if order_absent and len(self.absent) > 1:
            bounds = [cumulative_bounds(f, site[a], self.n) for a in self.absent]
            for earlier, later in zip(bounds, bounds[1:]):
                for smaller, bigger in zip([None, *earlier[:-1]], later, strict=True):
                    if bigger is not None:
                        f.add([-bigger, smaller] if smaller is not None else [-bigger])
        self.order_counts = dict(variables=f.variables - variables, clauses=f.clauses - clauses)
        return site

    def shape(self):
        return dict(super().shape(), engine="js2005-v1", cumulative_reader_order=self.order_counts)


class UnorderedJoin(IncrementalJoin):
    """Oracle-only model, evaluated exhaustively at every possible space site."""

    def add_sites(self, domains, origin, delta, order_absent):
        return super().add_sites(domains, origin, delta, False)


def build(case, mode="first", *, model_type=BoundJoin):
    cells, paths, internal = opening_tree(case["ciphertext"])
    try:
        labels = trie_crib(dict(case, sites=range(case["reader_count"])), paths)
        boards, edges = crib_geometry(cells, labels, case["reader_count"] - 1)
        domains, origin, delta, fixed = crib_sites(case, boards)
        moves = move_domains(dict(case, move=[]), fixed, edges)
        return model_type(case, (cells, paths, internal, labels, boards, edges),
                          (domains, origin, delta, fixed, moves), mode)
    except Contradiction as error:
        return ImpossibleCrib(error)
