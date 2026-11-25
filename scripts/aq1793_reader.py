"""Per-occurrence L1249 transport and exact shared-row rebuild for practice decks."""

from collections import Counter
from itertools import combinations
from math import comb
from time import process_time

from cg1426_pool import MeteredFormula, ProjectedModel, ThinPool
from dc1483_lean import CompactTransport, Endpoint
from sc1409_replay_sat import FALSE, TRUE, Permutation
from sc1409_sat import Deck, FixedValues
from sd1786_rule import certify, legal, observations
from sy1785_symbolic import strictly_ordered


def rare_letters(packet, threshold):
    counts = Counter(x for body in packet["crib"] for x in body if x is not None)
    fixed = set(dict(packet["moves"])) | {0}
    eligible = sorted(set(range(packet["a"])) - fixed, key=lambda x: (counts[x], x))
    return tuple(sorted(set(eligible[:3]) | {x for x in eligible if counts[x] <= threshold}))


def endpoints(row):
    changed = [site for site, image in enumerate(row) if site != image]
    if not changed:
        return (0, 0, 0, 0)
    remain = row[:]
    d = max(changed)
    c = remain.index(d)
    remain[c], remain[d] = remain[d], remain[c]
    a, b = (i for i, current in enumerate(remain) if i != current)
    assert a < b < d and c < d
    return a, b, c, d


def pull(n, corners):
    row = list(range(1, n)) + [0]
    a, b, c, d = corners
    row[a], row[b] = row[b], row[a]
    row[c], row[d] = row[d], row[c]
    return row


def row_count(n, requirements):
    """Count legal rows in the intersection of partial pull constraints."""
    if requirements is None:
        return 0
    fixed = {i for i, j in requirements.items() if i == j}
    moving = {i: j for i, j in requirements.items() if i != j}
    forced = set(moving) | set(moving.values())
    if fixed & forced or len(set(moving.values())) != len(moving) or len(forced) > 4:
        return 0
    if not forced:
        available = n - len(fixed)
        return 1 + 2 * comb(available, 3) + 3 * comb(available, 4)
    optional = set(range(n)) - fixed - forced
    count = 0
    for size in (3, 4):
        if size < len(forced):
            continue
        for extra in combinations(sorted(optional), size - len(forced)):
            u, v, w, *tail = sorted(forced.union(extra))
            if tail:
                z, = tail
                options = ((v, u, z, w), (w, z, u, v), (z, w, v, u))
                sites = (u, v, w, z)
            else:
                options = ((v, w, u), (w, u, v))
                sites = (u, v, w)
            for images in options:
                pairs = dict(zip(sites, images, strict=True))
                count += all(pairs[i] == j for i, j in moving.items())
    return count


def intersection(packet, q, rows, text, rare):
    """Use only card positions anchored within adjacent common-row segments.

    A glyph seen on both sides of a rare step fixes one pull of that step.
    Each message's first segment also starts with every reset glyph anchored.
    Unseen glyphs can couple separated segments, so this projection is followed
    by an exact transport solve with one shared row per rare letter.
    """
    n, readers = packet["n"], packet["sites"]
    forward = {x: pull(n, endpoints(row)) for x, row in rows.items()}
    required = {x: {} for x in rare}
    for body, glyphs in zip(text, packet["ciphertext"], strict=True):
        mapping = list(range(n))
        anchors = {glyph: site for site, glyph in enumerate(q)}
        pending = None

        def finish():
            if pending is None:
                return
            letter, before = pending
            found = required[letter]
            if found is None:
                return
            for glyph in anchors.keys() & before.keys():
                new, old = anchors[glyph], before[glyph]
                unadvanced = (old - 1) % n
                if found.setdefault(new, unadvanced) != unadvanced:
                    required[letter] = None
                    break

        for at, (letter, glyph) in enumerate(zip(body, glyphs, strict=True)):
            site = mapping[readers[letter]]
            assert anchors.setdefault(glyph, site) == site
            if at == len(body) - 1:
                break
            if letter in rare:
                finish()
                inverse = {old: new for new, old in enumerate(mapping)}
                pending = letter, {g: inverse[s] for g, s in anchors.items()}
                mapping = list(range(n))
                anchors = {}
            else:
                mapping = [mapping[old] for old in forward[letter]]
        finish()
    return {x: row_count(n, required[x]) for x in rare}


class AnonymousPool(CompactTransport):
    """The reset and common rows are shared. Every rare-capable step is local."""

    route_guards = ThinPool.route_guards

    def __init__(self, formula, packet, menus, proposal, rare):
        # CompactTransport supplies bit-deck swaps and route decoding.
        self.formula = formula
        self.n, self.a, self.readers = (packet[k] for k in ("n", "a", "sites"))
        self.rare = frozenset(rare)
        self.topology = Counter()
        self.local = {}
        self.shared = {}
        self.rebuild_gate = None
        self.fix = dict(packet["moves"]) | {0: list(range(self.n))}
        self.menu_select = {}
        self.common_factors = {}
        self.common_pull = {}
        self.proposal = proposal
        self.pref = [endpoints(row) for row in proposal["T"]]
        full = (1 << self.n) - 1
        name_domains = [full] * self.n
        for site, glyph in packet["names"]:
            name_domains[site] &= 1 << glyph
        for crib, glyphs in zip(packet["crib"], packet["ciphertext"], strict=True):
            if crib[0] is not None:
                name_domains[self.readers[crib[0]]] &= 1 << glyphs[0]
        self.names = Permutation(formula, name_domains)
        self.root = Deck(formula, self.n, self.names)
        self.choices = []
        self.paths = []
        self.decks = {(): self.root}
        self.emissions = {}
        pairs = observations(packet["crib"], packet["ciphertext"], self.a)
        self.empty_menu = False
        for x, menu in enumerate(menus):
            if x in self.rare:
                continue
            admitted = [self.fix[x]] if x in self.fix else [
                row for row in menu if legal(row, x, self.readers, self.n, pairs)]
            if not admitted:
                self.empty_menu = True
                formula.add()
                continue
            self.make_common(x, admitted)

    def make_common(self, x, rows):
        formula = self.formula
        if len(rows) == 1:
            factor = self.pref[x] if rows[0] == self.proposal["T"][x] else endpoints(rows[0])
            self.menu_select[x] = [(TRUE, rows[0])]
            self.common_factors[x] = [self.constant_endpoint(site) for site in factor]
            self.common_pull[x] = pull(self.n, factor)
            return
        selectors = [formula.fresh() for _ in rows]
        formula.exactly_one(selectors)
        formula.phases.extend([selectors[0], *(-lit for lit in selectors[1:])])
        self.menu_select[x] = list(zip(selectors, rows, strict=True))
        pivots = list(map(endpoints, rows))
        factors = []
        for column in zip(*pivots, strict=True):
            possible = sorted(set(column))
            bits = self.mux_bits(zip(selectors, (self.constant_endpoint(site).bits for site in column), strict=True))
            factors.append(self.decode_endpoint(bits, possible))
        self.common_factors[x] = factors

    def decode_endpoint(self, bits, sites):
        guards = dict(self.route_guards(bits, sites, TRUE, len(bits) - 1))
        return Endpoint(guards, bits)

    def mux_bits(self, selected):
        pairs = list(selected)
        guards = [guard for guard, _ in pairs]
        bits = []
        for column in zip(*(bits for _, bits in pairs), strict=True):
            unique = set(column)
            if len(unique) == 1:
                bits.append(column[0])
            else:
                bit = self.formula.fresh()
                for guard, value in zip(guards, column, strict=True):
                    self.formula.equality(guard, bit, value)
                bits.append(bit)
        return bits

    def free_factors(self, phase):
        """Inactive identity, or swaps a<b and c<d with b<d."""
        formula = self.formula
        active = formula.fresh()
        factors = []
        for preferred in phase:
            guards = {site: formula.fresh() for site in range(self.n)}
            formula.exactly_one(list(guards.values()))
            formula.add(active, guards[0])
            factors.append(Endpoint(guards, formula.bits(guards, self.label_width)))
            formula.phases.extend(lit if site == preferred else -lit for site, lit in guards.items())
        for left, right in ((0, 1), (2, 3), (1, 3)):
            strictly_ordered(formula, factors[left], factors[right], active)
        formula.phases.append(active if any(phase) else -active)
        return factors

    def observe(self, source, glyph, known, hint):
        available = self.readers if source.permutation is None else source.positions_for(glyph)
        letters = ([known] if known is not None else
                   [x for x, site in enumerate(self.readers) if site in available])
        choices = {x: TRUE if len(letters) == 1 else self.formula.fresh() for x in letters}
        if len(choices) != 1:
            self.formula.exactly_one(list(choices.values()))
            self.formula.phases.extend(lit if x == hint else -lit for x, lit in choices.items())
        for x, guard in choices.items():
            source.observe(self.readers[x], glyph, guard)
        return choices

    def advance(self, edge, source, choices, hint, next_read):
        x = next(iter(choices), None)
        if len(choices) == 1 and x in self.common_pull:
            self.topology["collapsed"] += 1
            return source.permuted(self.common_pull[x])
        free = choices.keys() & self.rare
        if free:
            local = self.free_factors(self.pref[hint] if hint in free else (0, 0, 0, 0))
            self.local[edge] = (local, {r: choices[r] for r in sorted(free)})
        if len(choices) == 1:
            factors = local if free else self.common_factors[x]
        else:
            # All rare branches use this occurrence's same independent row
            # variable. The chosen reader still comes from the letter branch.
            selected = [(guard, self.common_factors[letter])
                        for letter, guard in choices.items() if letter not in free]
            if free:
                rare_gate = self.formula.fresh()
                for r in sorted(free):
                    self.formula.add(-choices[r], rare_gate)
                self.formula.add(-rare_gate, *(choices[r] for r in sorted(free)))
                selected.append((rare_gate, local))
            factors = []
            for index in range(4):
                options = [(guard, pivots[index]) for guard, pivots in selected]
                sites = sorted(set().union(*(endpoint.guards for _, endpoint in options)))
                factors.append(self.decode_endpoint(
                    self.mux_bits((guard, endpoint.bits) for guard, endpoint in options), sites))
        if next_read is None:
            target = Deck(self.formula, self.n)
        else:
            site, glyph = next_read
            bits = [[self.formula.fresh() for _ in range(self.label_width)] if i != site
                    else [TRUE if glyph & (1 << b) else FALSE for b in range(self.label_width)]
                    for i in range(self.n)]
            target = Deck(self.formula, self.n, bits=bits)
        self.transfer(self.rotated(source), self.deck_bits(target), factors)
        self.topology["transports"] += 1
        return target

    def build(self, packet):
        if self.empty_menu:
            return
        for message, (crib, glyphs) in enumerate(zip(packet["crib"], packet["ciphertext"], strict=True)):
            previous, path, all_choices = (), [], []
            hint_deck = self.proposal["q"][:]
            hint_pulls = [pull(self.n, corners) for corners in self.pref]
            read_at = {site: x for x, site in enumerate(self.readers)}
            for i, (known, glyph) in enumerate(zip(crib, glyphs, strict=True)):
                # An entirely known common prefix can share deck wires. A
                # rare-capable action always gets a message-specific edge.
                stable = known is not None and known not in self.rare
                edge = (previous, glyph, known, None if stable else message)
                hint = known if known is not None else read_at.get(hint_deck.index(glyph))
                source = self.decks[previous]
                if edge not in self.emissions:
                    self.emissions[edge] = self.observe(source, glyph, known, hint)
                choices = self.emissions[edge]
                path.append(edge)
                all_choices.append(choices)
                if not choices:
                    self.empty_menu = True
                    return
                if i + 1 < len(crib) and edge not in self.decks:
                    after = crib[i + 1]
                    # Only message-specific wires can safely assume the next read.
                    anchor = (self.readers[after], glyphs[i + 1]) if not stable and after is not None else None
                    self.decks[edge] = self.advance(edge, source, choices, hint, anchor)
                if hint is not None:
                    hint_deck = [hint_deck[old] for old in hint_pulls[hint]]
                previous = edge
            self.choices.append(all_choices)
            self.paths.append(path)
        self.topology.update(emissions=len(self.emissions), local_moves=len(self.local))

    def preferred(self):
        return [self.names.forward[site].get(glyph, FALSE)
                for site, glyph in enumerate(self.proposal["q"])]

    def assumptions(self, key):
        q = [self.names.forward[site].get(glyph, FALSE) for site, glyph in enumerate(key["q"])]
        common = [next((lit for lit, row in bank if row == key["T"][x]), FALSE)
                  for x, bank in self.menu_select.items()]
        text = [choices.get(x, FALSE)
                for line, known in zip(key["plaintext"], self.choices, strict=True)
                for x, choices in zip(line, known, strict=True)]
        return q + common + text

    def read_corners(self, factors, values):
        return tuple(next(site for site, lit in endpoint.guards.items() if lit in values)
                     for endpoint in factors)

    def occurrence_assumptions(self, rows):
        required = []
        for edge, (factors, branches) in self.local.items():
            if edge not in rows:
                continue
            letter, row = rows[edge]
            required.append(branches[letter])
            required.extend(factor.guards[site] for factor, site in zip(factors, endpoints(row), strict=True))
        return required

    def occurrences(self, key):
        return {edge: (letter, key["T"][letter])
                for path, line in zip(self.paths, key["plaintext"], strict=True)
                for edge, letter in zip(path[:-1], line[:-1], strict=True) if letter in self.rare}

    def rebuild_constraints(self):
        if self.rebuild_gate is not None:
            return
        formula = self.formula
        self.rebuild_gate = formula.fresh()
        self.shared = {x: self.free_factors(self.pref[x]) for x in sorted(self.rare)}
        for local, branches in self.local.values():
            for x, chosen in branches.items():
                for occurrence, shared in zip(local, self.shared[x], strict=True):
                    for lbit, sbit in zip(occurrence.bits, shared.bits, strict=True):
                        formula.add(-self.rebuild_gate, -chosen, -lbit, sbit)
                        formula.add(-self.rebuild_gate, -chosen, lbit, -sbit)

    def candidate(self, values):
        q = self.names.selected(values)
        common = {x: next(row for lit, row in bank if lit in values)
                  for x, bank in self.menu_select.items()}
        text = [[next(x for x, lit in choices.items() if lit in values) for choices in line]
                for line in self.choices]
        return q, common, text

    def model_key(self, q, common, text, values):
        rows = [common[x] if x in common else [(old - 1) % self.n
                for old in pull(self.n, self.read_corners(self.shared[x], values))]
                for x in range(self.a)]
        return dict(q=q, T=rows, plaintext=text)


def solve(packet, proposal, rare, output, bridge, stop, end, policy):
    from ft1578_runtime import awake, write
    from cw1656_worker import timed_solver
    from wt1694_solver import solver_for

    started = process_time()
    counts = Counter()
    report = dict(rare=list(rare), rows_left=None, projected_text=None)
    with solver_for("stock") as solver:
        formula = MeteredFormula(solver)
        pool = AnonymousPool(formula, packet, proposal["rankings"], proposal, rare)

        def save(status, **fields):
            write(output, dict(status=status, cpu_seconds=process_time() - started,
                               counts=dict(counts), topology=dict(pool.topology),
                               formula=formula.counts(), sat=solver.accum_stats(), **(report | fields)))

        save("BUILDING")
        pool.build(packet)
        if pool.empty_menu:
            save("RESTRICTED_UNSAT")
            return
        solver.set_phases([lit for lit in formula.phases + pool.preferred() if abs(lit) > 1])
        values = ProjectedModel(FixedValues(solver))
        save("SEARCHING")
        last_report = process_time()

        def search(pins, until):
            nonlocal last_report
            pins = list(dict.fromkeys(lit for lit in pins if lit != TRUE))
            if FALSE in pins:
                return False
            while process_time() < until and awake() < end:
                timer(min(end, awake() + max(.05, min(4., until - process_time()))))
                solver.conf_budget(480)
                solver.dec_budget(max(12000, 2 * formula.variables))
                verdict = solver.solve_limited(assumptions=pins)
                counts["calls"] += 1
                if verdict is not None:
                    return verdict
                if process_time() - last_report >= 8:
                    last_report = process_time()
                    save("SEARCHING")
            return None

        fixed = [bank[0][0] for bank in pool.menu_select.values()]
        preferred = pool.preferred()
        phases = [(preferred + fixed, started + policy["incumbent_cpu_seconds"]),
                  ([], stop)]
        parked = []

        def exact(pins, q, common, text, allowance):
            if pool.rebuild_gate is None:
                phase_start = len(formula.phases)
                pool.rebuild_constraints()
                solver.set_phases(formula.phases[phase_start:])
            verdict = search(pins + [pool.rebuild_gate], min(stop, process_time() + allowance))
            if verdict is True:
                key = pool.model_key(q, common, text, values)
                save("LEGAL_KEY", key=key, replay=certify(packet, key, "sound"),
                     one_chosen_row_per_rare_letter=True)
            return verdict

        with timed_solver(solver, bridge) as (timer, _hit):
            for model_pins, phase_end in phases:
                exhausted = False
                while process_time() < phase_end and awake() < end:
                    gate = [] if pool.rebuild_gate is None else [-pool.rebuild_gate]
                    verdict = search(model_pins + gate + [item[0] for item in parked], phase_end)
                    if verdict is not True:
                        exhausted = verdict is False
                        break
                    counts["relaxed_models"] += 1
                    q, common, text = pool.candidate(values)
                    rows_left = intersection(packet, q, common, text, rare)
                    report.update(rows_left=rows_left, projected_text=text)
                    candidate_key = dict(q=q, T=[common.get(x) for x in range(pool.a)], plaintext=text)
                    witness_pins = pool.assumptions(candidate_key)
                    save("SEARCHING")
                    if all(rows_left.values()):
                        repair = exact(witness_pins, q, common, text, policy["rebuild_cpu_seconds"])
                        if repair is True:
                            return
                        if repair is None:
                            counts["rebuild_caps"] += 1
                            # Park unresolved candidates only during the
                            # loose search. Keep exact retry assumptions.
                            skip = formula.fresh()
                            formula.add(-skip, *(-lit for lit in set(witness_pins) if lit != TRUE))
                            parked.append((skip, witness_pins, q, common, text, rows_left))
                            save("SEARCHING")
                            continue
                        counts["exact_rebuild_unsat"] += 1
                    else:
                        counts["empty_intersections"] += 1
                    formula.add(*(-lit for lit in set(witness_pins) if lit != TRUE))
                if not model_pins and exhausted and not parked:
                    save("RELAXATION_EXHAUSTED" if counts["relaxed_models"] else "RESTRICTED_UNSAT")
                    return
            unresolved = 0
            for _, pins, q, common, text, rows_left in parked:
                report.update(rows_left=rows_left, projected_text=text)
                repair = exact(pins, q, common, text, max(0., stop - process_time()))
                if repair is True:
                    return
                if repair is None:
                    unresolved += 1
                else:
                    counts["exact_rebuild_unsat"] += 1
            if unresolved:
                save("REBUILD_CAP", unresolved_rebuilds=unresolved)
                return
            if parked and exhausted:
                save("RELAXATION_EXHAUSTED")
                return
        save("AWAKE_CAP" if awake() >= end else "TIME_CAP")
