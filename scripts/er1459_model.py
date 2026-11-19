"""Exact sparse transport for one synthetic puzzle message.

A full deck at any checkpoint is a permutation by induction. Each step
aliases the common rotation and writes at the endpoints of the selected
permutation. Endpoint reads all refer to the state before the writes.
"""
from te1444_model import CompactTail, deck_after, fixed, mask_of, values
from to1442_model import scoped, solver


def endpoints(row):
    changed = [i for i, old in enumerate(row) if old != i]
    n = len(row)
    if not changed:
        return n, n, n, n, 0
    u = min(changed)
    v = row[u]
    if len(changed) == 3:
        return u, v, row[v], n, 1
    w = min(set(changed) - {u, v})
    return u, v, w, row[w], 2


def sources(inputs, choose):
    return [inputs[1], choose(inputs[2], inputs[0]), choose(inputs[0], inputs[3]), inputs[2]]


class EndpointTail(CompactTail):
    def __init__(self, case, root, message, start, bigrams):
        self.derived = {}
        self.profiles = {}
        self.channels = {}
        self.row_letters = {}
        self.deck_count = 0
        self.sparse_writes = 0
        super().__init__(case, root, message, start, bigrams)

    def derived_var(self, options, hint):
        variable = self.var(options)
        if not fixed(variable):
            self.derived[variable.index] = hint
        return variable

    def make_row(self, x, domains):
        row = super().make_row(x, domains)
        self.row_letters[id(row)] = x
        return row

    def deck(self, masks):
        self.deck_count += 1
        if self.deck_count == 1:
            return super().deck(masks)
        # The initial deck is AllDifferent. Rotation and a simultaneous legal
        # permutation preserve it, so no other AllDifferent is necessary.
        return [self.var(values(mask)) for mask in masks]

    @staticmethod
    def force(model, left, right, flags):
        if left is right or (fixed(left) and fixed(right) and left == right):
            return
        equality = model.add(left == right)
        if flags:
            equality.only_enforce_if(flags)

    def profile(self, x):
        if x in self.profiles:
            return self.profiles[x]
        if x not in self.row_support:
            return endpoints(self.rows[x])
        _, triangle, swaps, sites, _ = self.row_support[x]
        profile = []
        for i, site in enumerate(sites):
            switches = [triangle, swaps] if i < 3 else [swaps]
            out = self.derived_var([*self.domain(site), self.n],
                                   lambda get, p=site, fs=switches: get(p) if any(map(get, fs)) else self.n)
            for flag in switches:
                self.force(self.model, out, site, [flag])
            self.force(self.model, out, self.n, [~flag for flag in switches])
            profile.append(out)
        kind = self.derived_var([0, 1, 2], lambda get: get(triangle) + 2 * get(swaps))
        self.model.add(kind == triangle + 2 * swaps)
        profile.append(kind)
        self.profiles[x] = tuple(profile)
        return self.profiles[x]

    def mux_profile(self, letter):
        if fixed(letter):
            return self.profile(letter)
        options = self.domain(letter)
        profiles = {x: self.profile(x) for x in options}
        result = []
        for column in zip(*(profiles.get(x, profiles[options[0]]) for x in range(self.a)), strict=True):
            out = self.derived_var((v for x in options for v in self.domain(column[x])),
                                   lambda get, row=column: get(row[get(letter)]))
            if not fixed(out):
                self.element(letter, column, out)
            result.append(out)
        return result

    def site_flags(self, site):
        if fixed(site):
            return {site: 1}
        if site.index not in self.channels:
            flags = {}
            for i in self.domain(site):
                flag = self.bool()
                self.derived[flag.index] = lambda get, u=site, j=i: int(get(u) == j)
                self.model.add(site == i).only_enforce_if(flag)
                self.model.add(site != i).only_enforce_if(~flag)
                flags[i] = flag
            self.model.add_exactly_one(flags.values())
            self.channels[site.index] = flags
        return self.channels[site.index]

    def take(self, deck, flags):
        result = self.derived_var(
            (value for i in flags for value in self.domain(deck[i])),
            lambda get: get(next(deck[i] for i, flag in flags.items() if get(flag))),
        )
        for i, flag in flags.items():
            self.force(self.model, result, deck[i], [] if fixed(flag) else [flag])
        return result

    def sparse_transport(self, edge, profile, after):
        before = self.decks[edge[:-1]]
        advanced = [*before[1:], before[0]]
        flags = [self.site_flags(site) for site in profile[:4]]
        inputs = [self.take([*advanced, 0], row) for row in flags]
        kind = profile[4]
        triangle = self.site_flags(kind).get(1, 0)

        def choose(when_triangle, when_swaps):
            if fixed(triangle):
                return when_triangle if triangle else when_swaps
            result = self.derived_var([*self.domain(when_triangle), *self.domain(when_swaps)],
                                      lambda get: get(when_triangle if get(triangle) else when_swaps))
            self.force(self.model, result, when_triangle, [triangle])
            self.force(self.model, result, when_swaps, [~triangle])
            return result

        outputs = sources(inputs, choose)
        for i, (prior, now) in enumerate(zip(advanced, after, strict=True)):
            index = next((k for k, row in enumerate(flags) if i in row and fixed(row[i])), None)
            if index is not None:
                self.force(self.model, now, outputs[index], [])
                self.sparse_writes += 1
                continue
            hits = []
            for row, value in zip(flags, outputs, strict=True):
                flag = row.get(i)
                if flag is not None:
                    self.force(self.model, now, value, [flag])
                    hits.append(flag)
                    self.sparse_writes += 1
            self.force(self.model, now, prior, [~flag for flag in hits])
        self.links[edge] = after

    def transport(self, edge, route, after):
        self.sparse_transport(edge, self.profile(self.row_letters[id(route)]), after)

    def release_transition(self, edge):
        letter = self.letters[edge]
        before = self.decks[edge[:-1]]
        options = self.domain(letter)
        rows = [self.rows[x] for x in options]
        if all(all(map(fixed, row)) and row == rows[0] for row in rows):
            self.decks[edge] = deck_after(before, rows[0], self.n)
            return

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
        profile = self.mux_profile(letter)
        touched = {p for endpoint in profile[:4] for p in self.domain(endpoint)}
        after = [self.var(values(mask)) if i in touched else before[(i + 1) % self.n]
                 for i, mask in enumerate(masks)]
        self.decks[edge] = after
        self.sparse_transport(edge, profile, after)
        # A redundant propagation aid on the short released path only.
        if any(not fixed(glyph) for glyph in after):
            self.model.add_all_different(after)

    def hint(self, key):
        # The inherited replay fills the common variables. Then evaluate the
        # sparse auxiliary channels in their dependency order.
        all_domains = self.domains
        self.domains = {i: domain for i, domain in all_domains.items() if i not in self.derived}
        try:
            super().hint(key)
        finally:
            self.domains = all_domains

        def get(variable):
            return variable if fixed(variable) else self.hints[variable.index]

        for i, evaluate in self.derived.items():
            value = evaluate(get)
            assert value in self.domains[i]
            self.hints[i] = value
            self.model.add_hint(self.model.get_int_var_from_proto_index(i), value)
        assert self.hints.keys() == self.domains.keys()
        return len(self.hints)

    def size(self):
        return super().size() | dict(endpoint_channels=len(self.channels),
                                     conditional_endpoint_writes=self.sparse_writes,
                                     sparse_auxiliaries=len(self.derived))


def make_fill(rooter, case, leader, message, start, bigrams, stem, seconds):
    case = scoped(case, leader, message, start)
    root = rooter(case, stem, seconds)
    return (EndpointTail(case, root, message, start, bigrams)
            if root["status"] == "ROOT_COMPLETE" else None), root


def cp_solver(seconds, **options):
    cp = solver(seconds, **options)
    cp.parameters.linearization_level = 0
    cp.parameters.max_presolve_iterations = 1
    return cp
