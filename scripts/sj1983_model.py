"""Clause-learning support and one-space returns for the Separator16 puzzle."""
from collections import defaultdict
from itertools import combinations, product

from cb1978_model import CrossBodyJoin, FAMILIES
from cm1959_model import Contradiction, ImpossibleCrib, move_domains, pin_card, trie_crib
from jc1962_model import crib_geometry, crib_sites
from mf1956_model import opening_tree
from ss1981_score import phases


class SupportJoin(CrossBodyJoin):
    def __init__(self, case, geometry, preparation, mode, families, supplied, relative_support, phase_boards):
        self.relative_support = relative_support
        self.supplied = supplied
        self.phase_boards = phase_boards
        self.components, self.offsets = preparation[1:3]
        self.bridge_groups = self.bridge_choices = self.bridge_factors = 0
        super().__init__(case, geometry, preparation, mode, families)

    def add_move_domains(self):
        moves = super().add_move_domains()
        f = self.f
        self.support = [f.new() for _ in range(self.n)]
        f.cardinality(self.support, self.width)
        for d, row in enumerate(moves):
            active = self.support[d]
            if d not in row:
                f.add([active])
            elif row[d] is None:
                f.add([-active])
            else:
                f.add([-active, -row[d]])
                f.add([active, row[d]])
            for src, arrow in row.items():
                if src == d:
                    continue
                for p in (src, d):
                    f.add([self.support[p]] if arrow is None else [-arrow, self.support[p]])
        if self.relative_support:
            for p in self.supplied[0]:
                f.add([self.support[p]])
            for p in self.supplied[1]:
                f.add([-self.support[p]])
        elif any(self.supplied):
            # An absolute support disclosure leaves the absolute space site free.
            # Translate through one shared offset without disclosing its value.
            offsets = f.new(self.n)
            f.exactly_one(offsets)
            for offset, selector in enumerate(offsets):
                for p in self.supplied[0]:
                    f.add([-selector, self.support[(p - offset) % self.n]])
                for p in self.supplied[1]:
                    f.add([-selector, -self.support[(p - offset) % self.n]])
        return moves

    def add_crib_relations(self):
        super().add_crib_relations()
        self.add_bridge_relations()

    def relative(self, reader, clock):
        return self.components[reader], (self.offsets[reader] + clock) % self.n

    def add_bridge_relations(self):
        """All boards with the same space history differ only by known rotation."""
        n = self.n
        aliases = {
            history: {glyph: self.relative(*cells[0]) for glyph, cells in observed.items()}
            for history, observed in self.phase_boards.items()
        }
        exclusions = defaultdict(set)
        groups = defaultdict(set)
        for history, after in sorted(aliases.items()):
            for (a, x), (b, y) in combinations(sorted(after.values()), 2):
                exclusions[a, b].add((x - y) % n)
            if not history:
                continue
            before = aliases[history[:-1]]
            shift = history[-1] + 1
            for glyph, (a, x) in sorted(before.items()):
                for other, (b, y) in sorted(after.items()):
                    if a <= b:
                        groups[a, b].add(((x - shift) % n, (y - shift) % n, glyph == other, False))
                    else:
                        groups[b, a].add(((y - shift) % n, (x - shift) % n, glyph == other, True))

        for (a, b), differences in sorted(exclusions.items()):
            for shift in sorted(differences):
                self.position_relation(self.site[a], self.site[b], shift, False)

        component_offsets = defaultdict(set)
        for a, component in self.components.items():
            component_offsets[component].add(self.offsets[a])
        for (a, b), factors in sorted(groups.items()):
            if a != b and not any(same for _, _, same, _ in factors):
                continue
            forbidden = exclusions[a, b]
            if a != b:
                forbidden = forbidden | {
                    (x - y) % n for x, y in product(component_offsets[a], component_offsets[b])
                }
            self.add_bridge_group(a, b, sorted(factors), forbidden)

    def bridge_requirements(self, p, q, factors):
        """Project one pair of reader placements to partial move constraints."""
        push, pull = {}, {}
        required, excluded, literals = set(), set(), set()
        for x, y, same, reversed_order in factors:
            src, dst = (p + x) % self.n, (q + y) % self.n
            if reversed_order:
                src, dst = dst, src
            if src == dst:
                (excluded if same else required).add(src)
            elif same:
                required.update((src, dst))
            row = self.moves[dst]
            if src in row:
                arrow = row[src]
                if arrow is None:
                    if not same:
                        return None
                else:
                    literals.add(arrow if same else -arrow)
            elif same:
                return None
            if same and (push.setdefault(src, dst) != dst or pull.setdefault(dst, src) != src):
                return None
        if (required & excluded or len(required) > self.width or
                self.n - len(excluded) < self.width or any(-lit in literals for lit in literals)):
            return None
        literals.update(self.support[p] for p in required)
        literals.update(-self.support[p] for p in excluded)
        return tuple(sorted(literals))

    def add_bridge_group(self, a, b, factors, forbidden):
        """A table selector makes failed arrow or support choices prune reader sites."""
        self.bridge_groups += 1
        self.bridge_factors += len(factors)
        f, n = self.f, self.n
        left, right = self.site[a], self.site[b]
        if a == b:
            for p, site in left.items():
                requirements = None if 0 in forbidden else self.bridge_requirements(p, p, factors)
                if requirements is None:
                    f.add([-site])
                else:
                    self.bridge_choices += 1
                    for lit in requirements:
                        f.add([-site, lit])
            return
        choices_left, choices_right = defaultdict(list), defaultdict(list)
        for p, q in product(left, right):
            if (q - p) % n in forbidden:
                continue
            requirements = self.bridge_requirements(p, q, factors)
            if requirements is None:
                continue
            option = f.new()
            choices_left[p].append(option)
            choices_right[q].append(option)
            f.add([-option, left[p]])
            f.add([-option, right[q]])
            for lit in requirements:
                f.add([-option, lit])
            self.bridge_choices += 1
        for sites, choices in ((left, choices_left), (right, choices_right)):
            for p, site in sites.items():
                f.add([-site, *choices[p]])

    def shape(self):
        return super().shape() | dict(engine="jc1983-v1", support_variables=len(self.support),
                                      bridge_groups=self.bridge_groups, bridge_choices=self.bridge_choices,
                                      bridge_factors=self.bridge_factors,
                                      supplied_in=len(self.supplied[0]), supplied_out=len(self.supplied[1]),
                                      relative_support=self.relative_support)


def build(case, mode="first", *, support_in=(), support_out=(), relative_support=True, families=""):
    if set(families) - set(FAMILIES):
        raise ValueError("Unknown opening-tree clause family")
    if (set(support_in) & set(support_out) or
            any(not 0 <= p < case["n"] for p in (*support_in, *support_out))):
        raise ValueError("Invalid support disclosure")
    if case["space_site"] != 0:
        raise ValueError("Support coordinates are relative to the space reader")
    cells, paths, internal = opening_tree(case["ciphertext"])
    try:
        labels = trie_crib(dict(case, sites=range(case["reader_count"])), paths)
        boards, edges = crib_geometry(cells, labels, case["reader_count"] - 1)
        phase_boards = phases(dict(a=case["reader_count"], ciphertext=case["ciphertext"],
                                  crib=[pre + [None] * (len(line) - len(pre))
                                        for pre, line in zip(case["prefixes"], case["ciphertext"], strict=True)]))
        merged = {
            history: [(a, t, glyph) for glyph, cells in observed.items() for a, t in cells]
            for history, observed in phase_boards.items()
        }
        domains, origin, offsets, _ = crib_sites(case, merged)
        fixed = defaultdict(dict)
        for i, rows in boards.items():
            for a, offset, glyph in rows:
                if len(domains[a]) == 1:
                    pin_card(fixed[i], (next(iter(domains[a])) + offset) % case["n"], glyph)
        moves = move_domains(dict(case, move=[]), fixed, edges)
        return SupportJoin(case, (cells, paths, internal, labels, boards, edges),
                           (domains, origin, offsets, fixed, moves), mode, families,
                           (support_in, support_out), relative_support, phase_boards)
    except Contradiction as error:
        return ImpossibleCrib(error)
