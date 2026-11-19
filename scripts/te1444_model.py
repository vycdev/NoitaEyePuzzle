"""Exact integer deck transport for one released synthetic puzzle tail."""
from collections import Counter
from itertools import combinations

from ortools.sat.python import cp_model

from nm1399_run import legal_row
from to1442_model import scoped, solver


def values(mask):
    return [i for i in range(mask.bit_length()) if mask & (1 << i)]


def mask_of(items):
    return sum(1 << i for i in set(items))


def fixed(value):
    return isinstance(value, int)


def deck_after(deck, row, n):
    return [deck[(old + 1) % n] for old in row]


class CompactTail:
    """Track the glyph at each position, sharing states on common prefixes."""

    def __init__(self, case, root, message, start, bigrams):
        self.case, self.message, self.start = case, message, start
        self.bigrams = bigrams
        self.n, self.a = case.n, case.a
        self.model = cp_model.CpModel()
        self.domains = {}
        self.hints = {}
        self.decks, self.links, self.letters, self.routes, self.score_variables = {}, {}, {}, {}, {}
        self.row_support = {}
        self.paths, known = [], {}
        for crib, cipher in zip(case.crib, case.ciphertext, strict=True):
            path = [tuple(cipher[:i]) for i in range(len(cipher) + 1)]
            self.paths.append(path)
            for edge, letter in zip(path[1:], crib, strict=True):
                if letter is not None:
                    if known.setdefault(edge, letter) != letter:
                        self.model.add(False)
        self.path = self.paths[message]

        domains = root["root_domains"]
        self.rows = []
        for x in range(self.a):
            can_use = []
            for dest, domain in enumerate(domains[x*self.n:(x+1)*self.n]):
                can_use.append([(old - 1) % self.n for old in values(domain)
                                if dest not in case.readers or old != case.readers[x]])
                if x == 0:
                    assert dest in can_use[-1]
                    can_use[-1] = [dest]
                elif x in case.moves:
                    old = case.moves[x][dest]
                    assert old in can_use[-1]
                    can_use[-1] = [old]
            row = self.make_row(x, can_use)
            self.rows.append(row)

        # Native domain blocks follow first-occurrence order in the fixed text
        # trie. Intersect the masks through aliases before creating variables.
        names = domains[self.a*self.n:(self.a+1)*self.n]
        names = [mask & (1 << case.names[i]) if i in case.names else mask for i, mask in enumerate(names)]
        bases = {(): ((), tuple(range(self.n)))}
        masks = {(): names}
        text_paths = {(): ()}
        links = {}
        offset = self.n * (self.a + 1)
        for crib, path in zip(case.crib, self.paths, strict=True):
            text = ()
            length = crib.index(None) if None in crib else len(crib)
            for t, x in enumerate(crib[:max(0, length-1)]):
                before, after = path[t:t+2]
                text += (x,)
                if text in text_paths:
                    assert text_paths[text] == after
                    continue
                text_paths[text] = after
                local = domains[offset:offset+self.n]
                assert len(local) == self.n
                offset += self.n
                row = self.rows[x]
                if all(map(fixed, row)):
                    base, indexes = bases[before]
                    indexes = tuple(deck_after(indexes, row, self.n))
                    for i, index in enumerate(indexes):
                        masks[base][index] &= local[i]
                else:
                    base, indexes = after, tuple(range(self.n))
                    masks[base] = local
                    links[after] = x
                bases[after] = base, indexes
        assert offset == len(domains)
        vectors = {edge: self.deck(mask) for edge, mask in masks.items()}
        self.decks = {edge: [vectors[base][i] for i in indexes]
                      for edge, (base, indexes) in bases.items()}
        self.q = self.decks[()]
        for edge, letter in links.items():
            self.transport(edge, self.rows[letter], self.decks[edge])

        for path in self.paths:
            for edge in path[1:]:
                if edge in self.letters:
                    continue
                state = edge[:-1]
                if state not in self.decks:
                    self.release_transition(state)
                deck = self.decks[state]
                glyph = edge[-1]
                candidates = ([known[edge]] if edge in known else
                              [x for x, r in enumerate(case.readers) if glyph in self.domain(deck[r])])
                letter = self.var(candidates)
                self.letters[edge] = letter
                self.element(letter, [deck[r] for r in case.readers], glyph)

        self.groups = [self.letters[edge] for edge in self.path[start+1:]]

    def var(self, options):
        domain = tuple(sorted(set(options)))
        if not domain:
            self.model.add(False)
            return 0
        if len(domain) == 1:
            return domain[0]
        v = self.model.new_int_var_from_domain(cp_model.Domain.from_values(domain), "")
        self.domains[v.index] = domain
        return v

    def bool(self):
        v = self.model.new_bool_var("")
        self.domains[v.index] = (0, 1)
        return v

    def domain(self, variable):
        return (variable,) if fixed(variable) else self.domains[variable.index]

    def element(self, index, row, target):
        if fixed(index):
            self.model.add(row[index] == target)
        else:
            self.model.add_element(index, row, target)

    def deck(self, masks):
        row = [self.var(values(mask)) for mask in masks]
        if any(not fixed(glyph) for glyph in row):
            self.model.add_all_different(row)
        else:
            assert len(set(row)) == self.n
        return row

    def make_row(self, x, domains):
        row = [self.var(options) for options in domains]
        if all(map(fixed, row)):
            assert legal_row(row, self.n, self.case.readers, x)
            return row
        # A sparse menu row is represented by its numbered endpoints. The
        # element channels force their permutation, and the Hamming weight
        # forbids any extra moved positions. The endpoint ordering is canonical.
        moved = []
        for site, old in enumerate(row):
            if fixed(old):
                moved.append(int(old != site))
            else:
                flag = self.bool()
                self.model.add(old != site).only_enforce_if(flag)
                self.model.add(old == site).only_enforce_if(~flag)
                moved.append(flag)
        triangle, swaps = self.bool(), self.bool()
        self.model.add(triangle + swaps <= 1)
        self.model.add(sum(moved) == 3 * triangle + 4 * swaps)
        support = [i for i, options in enumerate(domains) if any(old != i for old in options)]
        endpoints = [self.var([0, *support]) for _ in range(4)]
        image = [self.var(range(self.n)) for _ in range(4)]
        for index, target in zip(endpoints, image, strict=True):
            self.element(index, row, target)
        for enable, pattern in ((triangle, (1, 2, 0)), (swaps, (1, 0, 3, 2))):
            active = endpoints[:len(pattern)]
            for i, j in combinations(range(len(active)), 2):
                self.model.add(active[i] != active[j]).only_enforce_if(enable)
            for i, j in enumerate(pattern):
                self.model.add(image[i] == active[j]).only_enforce_if(enable)
        u, v, w, z = endpoints
        self.model.add(u < v).only_enforce_if(triangle)
        self.model.add(u < w).only_enforce_if(triangle)
        self.model.add(z == 0).only_enforce_if(triangle)
        self.model.add(u < v).only_enforce_if(swaps)
        self.model.add(w < z).only_enforce_if(swaps)
        self.model.add(u < w).only_enforce_if(swaps)
        for endpoint in endpoints:
            self.model.add(endpoint == 0).only_enforce_if([~triangle, ~swaps])
        self.row_support[x] = moved, triangle, swaps, endpoints, image
        return row

    def transport(self, edge, route, after):
        before = self.decks[edge[:-1]]
        advanced = [*before[1:], before[0]]
        for index, glyph in zip(route, after, strict=True):
            self.element(index, advanced, glyph)
        self.links[edge] = after

    def release_transition(self, edge):
        letter = self.letters[edge]
        options = self.domain(letter)
        if fixed(letter):
            route = self.rows[letter]
        else:
            route = []
            for dest in range(self.n):
                column = [row[dest] for row in self.rows]
                index = self.var(old for x in options for old in self.domain(column[x]))
                legal = set(options)
                self.element(letter, [value if x in legal else column[options[0]]
                                      for x, value in enumerate(column)], index)
                route.append(index)
            self.routes[edge] = route
        before = self.decks[edge[:-1]]
        if all(map(fixed, route)):
            self.decks[edge] = deck_after(before, route, self.n)
            return

        # Project domains along all permitted last-letter and row options.
        # At emission the glyph is at its reader and nowhere else.
        glyph = edge[-1]
        masks = []
        for dest in range(self.n):
            possible = set()
            for x in options:
                reader = self.case.readers[x]
                for old in self.domain(self.rows[x][dest]):
                    source = (old + 1) % self.n
                    if source == reader:
                        possible.add(glyph)
                    else:
                        possible.update(v for v in self.domain(before[source]) if v != glyph)
            masks.append(mask_of(possible))
        after = self.deck(masks)
        self.decks[edge] = after
        self.transport(edge, route, after)

    def objective(self):
        terms = []
        for i in range(self.start, len(self.path)-1):
            left, right = (self.letters[edge] for edge in self.path[i:i+2])
            pairs = [(x, y, self.bigrams[x][y]) for x in self.domain(left) for y in self.domain(right)]
            score = self.var(weight for _, _, weight in pairs)
            if not fixed(left) and not fixed(right) and not fixed(score):
                self.model.add_allowed_assignments([left, right, score], pairs)
            elif not fixed(left) and not fixed(score):
                self.element(left, [self.bigrams[x][right] for x in range(self.a)], score)
            elif not fixed(right) and not fixed(score):
                self.element(right, self.bigrams[left][:self.a], score)
            terms.append(score)
        self.score_variables = terms
        self.model.maximize(sum(terms))

    def score(self, tail):
        left = self.case.crib[self.message][self.start - 1]
        return sum(self.bigrams[x][y] for x, y in zip([left, *tail[:-1]], tail, strict=True))

    def size(self):
        kinds = ("all_diff", "bool_or", "element", "linear", "table")
        counts = Counter(next((kind for kind in kinds if getattr(c, "has_" + kind)()), "other")
                         for c in self.model.proto.constraints)
        return dict(total_variables=len(self.model.proto.variables), total_constraints=len(self.model.proto.constraints),
                    constraint_types=dict(counts), build_model_stats=self.model.model_stats(),
                    deck_states=len(self.decks),
                    dynamic_transports=len(self.links), mux_routes=len(self.routes),
                    open_names=sum(not fixed(g) for g in self.q), open_rows=len(self.row_support),
                    open_letter_positions=sum(not fixed(x) for x in self.groups))

    def block(self, tail):
        columns = [(x, value) for x, value in zip(self.groups, tail, strict=True) if not fixed(x)]
        if columns:
            variables, row = zip(*columns, strict=True)
            self.model.add_forbidden_assignments(variables, [row])
        else:
            self.model.add(False)

    def force_row(self, letter, row):
        for left, right in zip(self.rows[letter], row, strict=True):
            self.model.add(left == right)

    def extract(self, cp):
        def get(x):
            return x if fixed(x) else cp.value(x)

        line = self.case.crib[self.message][:self.start] + [get(x) for x in self.groups]
        text = [line if i == self.message else crib.copy() for i, crib in enumerate(self.case.crib)]
        return dict(q=list(map(get, self.q)), T=[list(map(get, row)) for row in self.rows], plaintext=text)

    def hint(self, key):
        """Fill every variable from a directly replayed key, with no search."""
        self.model.clear_hints()
        self.hints.clear()

        def put(variable, value):
            if fixed(variable):
                assert variable == value
            else:
                assert value in self.domain(variable)
                old = self.hints.setdefault(variable.index, value)
                assert old == value

        def put_row(variables, row):
            for v, value in zip(variables, row, strict=True):
                put(v, value)

        q, rows = key["q"], key["T"]
        put_row(self.q, q)
        for x, row in enumerate(rows):
            put_row(self.rows[x], row)
            if x not in self.row_support:
                continue
            changed = [i for i, value in enumerate(row) if i != value]
            moved, triangle, swaps, endpoints, image = self.row_support[x]
            put_row(moved, [int(i in changed) for i in range(self.n)])
            put(triangle, int(len(changed) == 3))
            put(swaps, int(len(changed) == 4))
            sites = [0, 0, 0, 0]
            if changed:
                u = min(changed)
                v = row[u]
                w = row[v] if len(changed) == 3 else min(set(changed) - {u, v})
                sites = [u, v, w, 0 if len(changed) == 3 else row[w]]
            put_row(endpoints, sites)
            put_row(image, [row[site] for site in sites])

        seen = set()
        for path, line in zip(self.paths, key["plaintext"], strict=True):
            deck = q
            for edge, x in zip(path[1:], line, strict=True):
                if edge not in seen:
                    seen.add(edge)
                    put_row(self.decks[edge[:-1]], deck)
                    put(self.letters[edge], x)
                    if edge in self.routes:
                        put_row(self.routes[edge], rows[x])
                deck = deck_after(deck, rows[x], self.n)
        if self.score_variables:
            line = key["plaintext"][self.message]
            put_row(self.score_variables, [self.bigrams[x][y] for x, y in
                    zip(line[self.start-1:-1], line[self.start:], strict=True)])
        assert self.hints.keys() == self.domains.keys()
        for index, value in self.hints.items():
            self.model.add_hint(self.model.get_int_var_from_proto_index(index), value)
        return len(self.hints)


def make_fill(rooter, case, leader, message, start, bigrams, stem, seconds):
    case = scoped(case, leader, message, start)
    root = rooter(case, stem, seconds)
    return (CompactTail(case, root, message, start, bigrams)
            if root["status"] == "ROOT_COMPLETE" else None), root


def cp_solver(seconds, **options):
    cp = solver(seconds, **options)
    cp.parameters.linearization_level = 0
    return cp
