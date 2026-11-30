"""Share one exact Separator opening formula across move sizes."""
from collections import defaultdict

from cc2123_opening import LegalOpening, make_case, verify_opening
from cm1959_model import Contradiction, move_domains, trie_crib
from jc1962_model import crib_geometry, crib_sites
from mf1956_model import opening_tree


def threshold_literals(formula, inputs, maximum):
    """Produce equivalent literals for sums >= 0 through >= maximum."""
    yes = formula.new()
    formula.add([yes])
    previous = [yes] + [-yes] * maximum
    for index, lit in enumerate(inputs, 1):
        row = [yes]
        for count in range(1, min(index, maximum)+1):
            older, smaller = previous[count], previous[count-1]
            current = formula.new()
            formula.add([-older,current])
            formula.add([-smaller,-lit,current])
            formula.add([-current,older,smaller])
            formula.add([-current,older,lit])
            row.append(current)
        previous = row + [-yes] * (maximum+1-len(row))
    return previous


class SharedJoin(LegalOpening):
    def __init__(self, case, geometry, preparation, per_width):
        self.per_width = per_width
        super().__init__(case, geometry, preparation, 'second')
        self.add_width_specific_cards()

    def add_move_domains(self):
        f = self.f
        arcs = [{next(iter(row)):None} if len(row)==1 else {source:f.new() for source in sorted(row)}
                for row in self.move_domains]
        by_source = defaultdict(list)
        pinned = set()
        variable_diagonals = []
        always_moved = 0
        for dest, row in enumerate(arcs):
            if len(row)==1:
                pinned.add(next(iter(row)))
            else:
                f.exactly_one(list(row.values()))
                for source, flag in row.items():
                    by_source[source].append(flag)
                if dest in row:
                    variable_diagonals.append(-row[dest])
            always_moved += dest not in row
        assert not pinned.intersection(by_source)
        for source in range(self.n):
            if source not in pinned:
                f.exactly_one(by_source[source])

        self.selectors = {width:f.new() for width in self.per_width}
        f.exactly_one(list(self.selectors.values()))
        counter = threshold_literals(f, variable_diagonals, max(self.selectors)-always_moved+1)
        for width,sel in self.selectors.items():
            needed = width-always_moved
            assert needed >= 0
            f.add([-sel,counter[needed]])
            f.add([-sel,-counter[needed+1]])
            domains, _ = self.per_width[width]
            for options,row in zip(domains,arcs,strict=True):
                for source in row.keys()-options:
                    assert row[source] is not None
                    f.add([-sel,-row[source]])
        return arcs

    def add_width_specific_cards(self):
        for width,sel in self.selectors.items():
            _, fixed = self.per_width[width]
            for board,cards in fixed.items():
                if board in self.decks:
                    for pos,glyph in cards.items():
                        self.require_glyph(sel,self.decks[board][pos],glyph)


class SelectorFormula:
    """Opening geometry and clauses are shared. Width-specific deductions are guarded."""
    def __init__(self, case, widths):
        self.case = case
        self.widths = tuple(widths)
        self.model = None
        self.rejected = {}
        self.calls = 0
        self.known_case = make_case(case['ciphertext'], case['prefixes'], case['n'], case['reader_count'], 0)
        cells, paths, internals = opening_tree(case['ciphertext'])
        try:
            labels = trie_crib(case | {'sites':range(case['reader_count'])}, paths)
            boards, edges = crib_geometry(cells, labels, case['reader_count']-1)
            domains, origin, delta, cards = crib_sites(case, boards)
        except Contradiction as error:
            self.rejected = dict.fromkeys(self.widths,str(error))
            return
        per_width = {}
        for width in self.widths:
            fixed = defaultdict(dict,{board:row.copy() for board,row in cards.items()})
            try:
                moves = move_domains(case | {'width':width,'move':[]},fixed,edges)
            except Contradiction as error:
                self.rejected[width] = str(error)
            else:
                per_width[width] = moves,fixed
        if not per_width:
            return
        union = [set.union(*rows) for rows in zip(*(moves for moves,_ in per_width.values()),strict=True)]
        self.model = SharedJoin(case | {'width':max(per_width)}, (cells,paths,internals,labels,boards,edges),
                                (domains,origin,delta,cards,union),per_width)

    def close(self):
        if self.model is not None:
            self.model.solver.delete()

    def query(self, width, conflicts, fixed=()):
        if self.model is None or width in self.rejected:
            return False,None
        m = self.model
        assumptions = list(fixed)
        if width is not None:
            assumptions.insert(0,m.selectors[width])
        self.calls += 1
        m.solver.conf_budget(conflicts)
        status = m.solver.solve_limited(assumptions=assumptions)
        if status is not True:
            return status,None
        raw = m.solver.get_model()
        values = set(lit for lit in raw if lit > 0)
        deck = tuple(next(glyph for glyph,flag in row.items() if flag in values) for row in m.reset_map)
        move = tuple(next(src for src,flag in row.items() if flag is None or flag in values) for row in m.moves)
        sites = tuple(next(pos for pos,flag in row.items() if flag in values) for row in m.site)
        assignment = bytearray(v > 0 for v in [0,*raw])
        if m.complete(assignment,move):
            return None,None
        if width is None:
            width = next(w for w,selector in m.selectors.items() if selector in values)
        verify_opening(self.known_case | {'width':width},deck,sites,move)
        return True,(deck,sites,move)

    def block(self, width, move):
        m = self.model
        guards = [-m.selectors[width]]
        guards += [-row[s] for row,s in zip(m.moves,move,strict=True) if row[s] is not None]
        m.f.add(guards)

    def retire(self, width):
        self.model.f.add([-self.model.selectors[width]])

    def pins(self, deck, sites, move):
        m = self.model
        result = [row[g] for row,g in zip(m.reset_map,deck,strict=True)]
        result += [row[p] for row,p in zip(m.site,sites,strict=True)]
        result += [row[s] for row,s in zip(m.moves,move,strict=True) if row[s] is not None]
        return result

    def shape(self):
        if self.model is None:
            return dict(selectors=0, variables=0,clauses=0)
        return dict(selectors=len(self.model.selectors), variables=self.model.f.variables,
                    clauses=self.model.f.clauses)
