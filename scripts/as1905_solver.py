"""Exact reader for the shared arc puzzle using a delayed six-cell circuit."""

from collections import defaultdict
from itertools import combinations
from time import process_time

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Cadical195

from ab1904_model import lift_row, local_menu, sites
from fm1577_common import decrypt, encrypt


class Impossible(Exception):
    """A sound finite-domain contradiction."""


class Capped(Exception):
    """The case reached its CPU allowance."""


def members(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def restrict(domains, index, mask):
    left = domains[index] & mask
    if not left:
        raise Impossible
    if left == domains[index]:
        return False
    domains[index] = left
    return True


def matching_support(domains):
    """Keep exactly the edges belonging to a square perfect matching."""
    count = len(domains)
    right = [-1] * count

    def augment(left, visited):
        for neighbor in members(domains[left]):
            if neighbor in visited:
                continue
            visited.add(neighbor)
            if right[neighbor] == -1 or augment(right[neighbor], visited):
                right[neighbor] = left
                return True
        return False

    for left in sorted(range(count), key=lambda i: domains[i].bit_count()):
        if not augment(left, set()):
            raise Impossible

    reach = [sum(1 << right[r] for r in members(domain)) for domain in domains]
    for middle in range(count):
        bit = 1 << middle
        for left in range(count):
            if reach[left] & bit:
                reach[left] |= reach[middle]
    return [sum(1 << r for r in members(domain) if reach[right[r]] & (1 << l))
            for l, domain in enumerate(domains)]


class Circuit:
    """A glyph-prefix trie with six arc wires per live state and shared reset wires."""

    def __init__(self, packet):
        self.n = packet["n"]
        self.w = packet["width"]
        self.k = packet["alphabet"]
        self.glyph_mask = (1 << self.n) - 1
        self.menu = local_menu(self.w)
        self.row_mask = (1 << len(self.menu)) - 1
        self.pair_menu = [[0] * self.w for _ in range(self.w)]
        for index, row in enumerate(self.menu):
            for dst, src in enumerate(row):
                self.pair_menu[dst][src] |= 1 << index

        children = [{}]
        glyphs, letters = [None], [None]
        paths = []
        for ciphertext, crib in zip(packet["glyphs"], packet["crib"], strict=True):
            node = 0
            path = [node]
            for glyph, letter in zip(ciphertext, crib, strict=True):
                if glyph not in children[node]:
                    children[node][glyph] = len(children)
                    children.append({})
                    glyphs.append(glyph)
                    letters.append(None)
                node = children[node][glyph]
                if letter is not None:
                    if letters[node] not in (None, letter):
                        raise Impossible
                    letters[node] = letter
                path.append(node)
            paths.append(path)

        self.paths = paths
        self.glyphs = glyphs
        self.letters = letters
        self.positions = [None] * len(children)
        self.positions[0] = tuple(range(self.n))
        self.inputs = [None] * len(children)
        self.outputs = [None] * len(children)
        self.wire_count = self.n
        for path in paths:
            for t, node in enumerate(path[1:-1], 1):
                if self.positions[node] is not None:
                    continue
                self.outputs[node] = tuple(range(self.wire_count, self.wire_count + self.w))
                self.wire_count += self.w
                # Exit at tick e is the final arc cell at tick e-1.
                def corridor(r):
                    lag = r - self.w
                    if t <= lag:
                        return r - t
                    return self.positions[path[t - lag - 1]][self.w - 1]
                parent = self.positions[path[t - 1]]
                self.inputs[node] = (parent[-1], *parent[:self.w - 1])
                self.positions[node] = (*self.outputs[node],
                                        *(corridor(r) for r in range(self.w, self.n)))
        self.edges = [(child, self.positions[parent]) for parent, outgoing in enumerate(children)
                      for child in outgoing.values()]
        self.path_edges = [list(zip(path[1:], path[:-1])) for path in paths]
        assert all(parent is not None for _, parent in self.edges)


def directed(anchor, physical, n):
    return (anchor - physical) % n


def quick_domains(circuit, packet, anchor, fixed):
    """Bind the observed named reads to their reset, exit, or arc wires."""
    n, w, k = circuit.n, circuit.w, circuit.k
    domains = [circuit.glyph_mask] * circuit.wire_count
    readers = packet["readers"]
    if readers is not None and fixed.get("readers") is not None:
        if tuple(readers) != tuple(fixed["readers"]):
            raise Impossible
    readers = readers if readers is not None else fixed.get("readers")
    if readers is not None:
        rr = [directed(anchor, site, n) for site in readers]
        if len(set(rr)) != k or any((site + 1) % n in rr for site in rr):
            raise Impossible
        reader_domains = [1 << site for site in rr]
        for child, parent in circuit.edges:
            letter = circuit.letters[child]
            if letter is not None:
                restrict(domains, parent[rr[letter]], 1 << circuit.glyphs[child])
    else:
        reader_domains = [circuit.glyph_mask] * k

    if "reset" in fixed:
        for pos in range(n):
            restrict(domains, pos, 1 << fixed["reset"][(anchor - pos) % n])
    singleton = [domain for domain in domains[:n] if domain.bit_count() == 1]
    if len(set(singleton)) != len(singleton):
        raise Impossible

    row_domains = [circuit.row_mask] * k
    for letter in range(k):
        if "moves" in fixed:
            row = fixed["moves"][letter]
            arc = sites(n, anchor, w)
            try:
                small = tuple(arc.index(row[d]) for d in arc)
                index = circuit.menu.index(small)
            except ValueError as exc:
                raise Impossible from exc
            if tuple(row) != tuple(lift_row(n, arc, small)):
                raise Impossible
            restrict(row_domains, letter, 1 << index)
        if readers is not None:
            src = (rr[letter] + 1) % n
            if src < w:
                forbidden = 0
                for dst in rr:
                    if dst < w:
                        forbidden |= circuit.pair_menu[dst][src]
                restrict(row_domains, letter, circuit.row_mask ^ forbidden)
    return domains, reader_domains, row_domains


def project_corridors(circuit, domains, readers):
    """Follow each glyph independently, allowing any permutation during each arc visit."""
    n, w = circuit.n, circuit.w
    full = circuit.glyph_mask
    arc = (1 << w) - 1
    bank = sum(readers)
    starts = [sum(1 << r for r in range(n) if domains[r] & (1 << g)) for g in range(n)]
    histories = [[] for _ in range(n)]

    def step(mask):
        advanced = ((mask << 1) & full) | (mask >> (n - 1))
        return advanced | arc if advanced & arc else advanced

    def prior(mask):
        mask = (mask | arc) if mask & arc else mask
        return (mask >> 1) | ((mask & 1) << (n - 1))

    for path in circuit.path_edges:
        observations = [(circuit.glyphs[child], bank if circuit.letters[child] is None
                         else readers[circuit.letters[child]]) for child, _ in path]
        for glyph in range(n):
            live = full
            reverse = []
            for observed, requirement in reversed(observations):
                if observed == glyph:
                    live &= requirement
                elif requirement.bit_count() == 1:
                    live &= full ^ requirement
                if not live:
                    raise Impossible
                reverse.append(live)
                live = prior(live)
            if reverse:
                starts[glyph] &= reverse[-1]
                if not starts[glyph]:
                    raise Impossible
            histories[glyph].append(reverse)

    starts = matching_support(starts)
    result = [0] * circuit.wire_count
    path_domains = [[None if node == 0 else [0] * w for _, node in path]
                    for path in circuit.path_edges]
    for glyph, start in enumerate(starts):
        bit = 1 << glyph
        for position in members(start):
            result[position] |= bit
        for masks_at_time, reverse in zip(path_domains, histories[glyph], strict=True):
            live = start
            for masks, future in zip(masks_at_time, reversed(reverse), strict=True):
                live &= future
                if masks is not None:
                    for pos in members(live & arc):
                        masks[pos] |= bit
                live = step(live)
    result[n:] = [full] * (circuit.wire_count - n)
    for path, masks_at_time in zip(circuit.path_edges, path_domains, strict=True):
        for (_, node), masks in zip(path, masks_at_time, strict=True):
            if masks is not None:
                for ref, mask in zip(circuit.outputs[node], masks, strict=True):
                    result[ref] &= mask
    for index, mask in enumerate(result):
        restrict(domains, index, mask)


def propagate(circuit, domains, readers, rows, budget):
    """Alternate observation, local row, and arc-wire support overapproximations."""
    options = [(1 << circuit.letters[child] if circuit.letters[child] is not None
                else (1 << circuit.k) - 1) for child, _ in circuit.edges]
    fixed_sites = all(mask.bit_count() == 1 for mask in readers)
    w = circuit.w
    for sweep in range(12):
        budget()
        changed = False
        for ix, (child, parent) in enumerate(circuit.edges):
            g = 1 << circuit.glyphs[child]
            viable_sites = sum(1 << pos for pos, ref in enumerate(parent) if domains[ref] & g)
            valid = sum(1 << letter for letter in members(options[ix])
                        if readers[letter] & viable_sites)
            changed |= restrict(options, ix, valid)
            if valid.bit_count() == 1:
                letter = valid.bit_length() - 1
                if not fixed_sites:
                    changed |= restrict(readers, letter, viable_sites)
                if readers[letter].bit_count() == 1:
                    changed |= restrict(domains, parent[readers[letter].bit_length() - 1], g)

            output = circuit.outputs[child]
            if output is None:
                continue
            inputs = circuit.inputs[child]
            overlap = [[domains[y] & domains[x] for x in inputs] for y in output]
            allowed = circuit.row_mask
            for dst, line in enumerate(overlap):
                pair = circuit.pair_menu[dst]
                allowed &= sum(mask for mask, common in zip(pair, line, strict=True) if common)
            valid = sum(1 << letter for letter in members(valid) if rows[letter] & allowed)
            changed |= restrict(options, ix, valid)
            if valid.bit_count() == 1:
                changed |= restrict(rows, valid.bit_length() - 1, allowed)
            used = 0
            for letter in members(valid):
                used |= rows[letter] & allowed
            outgoing, incoming = [0] * w, [0] * w
            for dst, line in enumerate(overlap):
                for src, common in enumerate(line):
                    if common and used & circuit.pair_menu[dst][src]:
                        outgoing[dst] |= common
                        incoming[src] |= common
            for ref, mask in zip((*output, *inputs), (*outgoing, *incoming), strict=True):
                changed |= restrict(domains, ref, mask)

        fixed = [mask for mask in rows if mask.bit_count() == 1]
        if len(set(fixed)) != len(fixed):
            raise Impossible
        fixed_mask = sum(fixed)
        for letter, mask in enumerate(rows):
            if mask.bit_count() > 1:
                changed |= restrict(rows, letter, circuit.row_mask ^ fixed_mask)
        if not changed:
            break
    return options, sweep + 1


class Formula:
    """Bit-coded wire names and shared, distinct permutation selectors."""

    def __init__(self, circuit, domains, reader_domains, row_domains, options, budget):
        self.vars = IDPool()
        self.true = self.vars.id()
        self.clauses = 0
        self.sat = Cadical195()
        try:
            self.sat.add_clause([self.true])
            self.glyph_bits = (circuit.n - 1).bit_length()
            self.domains = domains
            self.wires = [self.make_wire(domain) for domain in domains]
            self.equalities = {}
            by_name = [[] for _ in range(circuit.n)]
            for ref, domain in enumerate(domains[:circuit.n]):
                for glyph in members(domain):
                    by_name[glyph].append(self.glyph(ref, glyph))
            for uses in by_name:
                self.one(uses)

            self.readers = [self.choices(tuple(members(domain))) for domain in reader_domains]
            by_site = [[choices[site] for choices in self.readers if site in choices]
                       for site in range(circuit.n)]
            for choices in by_site:
                self.at_most_one(choices)
            occupied = [self.disjoin(uses) for uses in by_site]
            for site, var in enumerate(occupied):
                self.add(-var, -occupied[(site + 1) % circuit.n])

            self.rows = [self.choices(tuple(members(domain))) for domain in row_domains]
            for index in range(len(circuit.menu)):
                self.at_most_one([choices[index] for choices in self.rows if index in choices])
            matrices = [[[self.disjoin([var for index, var in choices.items()
                                        if circuit.menu[index][dst] == src])
                          for src in range(circuit.w)] for dst in range(circuit.w)]
                        for choices in self.rows]
            for letter, choices in enumerate(self.readers):
                for site, var in choices.items():
                    next_site = (site + 1) % circuit.n
                    if next_site < circuit.w:
                        for dst in range(circuit.w):
                            self.add(-var, -matrices[letter][dst][next_site], -occupied[dst])

            for ix, (child, parent) in enumerate(circuit.edges):
                if ix % 64 == 0:
                    budget()
                glyph = circuit.glyphs[child]
                labels = self.choices(tuple(members(options[ix])))
                for letter, select in labels.items():
                    for pos, reader in self.readers[letter].items():
                        self.add(-select, -reader, self.glyph(parent[pos], glyph))

                output = circuit.outputs[child]
                if output is None:
                    continue
                for dst, target in enumerate(output):
                    possible = []
                    for src, source in enumerate(circuit.inputs[child]):
                        available = [(selected, matrices[l][dst][src])
                                     for l, selected in labels.items()
                                     if matrices[l][dst][src] != -self.true]
                        if not available:
                            continue
                        if not domains[target] & domains[source]:
                            for label, row in available:
                                self.add(-label, -row)
                            continue
                        if len(labels) == 1:
                            condition = available[0][1]
                        else:
                            condition = self.vars.id()
                            for label, row in available:
                                self.add(-label, -row, condition)
                        possible.append(condition)
                        for x, y in zip(self.wires[target], self.wires[source], strict=True):
                            if x != y:
                                self.add(-condition, -x, y)
                                self.add(-condition, x, -y)
                    self.one(possible)
        except BaseException:
            self.sat.delete()
            raise

    def add(self, *clause):
        unique = set(clause)
        if self.true in unique or any(-x in unique for x in unique):
            return
        self.sat.add_clause(sorted(unique - {-self.true}))
        self.clauses += 1

    def at_most_one(self, choices):
        choices = [v for v in choices if v != -self.true]
        if self.true in choices:
            count = choices.count(self.true)
            if count > 1:
                self.add()
            for v in choices:
                if v != self.true:
                    self.add(-v)
        elif len(choices) <= 6:
            for a, b in combinations(choices, 2):
                self.add(-a, -b)
        else:
            for clause in CardEnc.atmost(choices, vpool=self.vars, encoding=EncType.seqcounter):
                self.add(*clause)

    def one(self, choices):
        self.add(*choices)
        self.at_most_one(choices)

    def choices(self, ids):
        if len(ids) == 1:
            return {ids[0]: self.true}
        choices = {index: self.vars.id() for index in ids}
        self.one(list(choices.values()))
        return choices

    def disjoin(self, literals):
        if not literals:
            return -self.true
        if len(literals) == 1:
            return literals[0]
        out = self.vars.id()
        self.add(-out, *literals)
        for lit in literals:
            self.add(-lit, out)
        return out

    def make_wire(self, domain):
        glyphs = list(members(domain))
        wire, varying = [], []
        for bit in range(self.glyph_bits):
            seen = {(glyph >> bit) & 1 for glyph in glyphs}
            if len(seen) == 1:
                wire.append(self.true if 1 in seen else -self.true)
            else:
                wire.append(self.vars.id())
                varying.append(bit)
        codes = {sum(((glyph >> bit) & 1) << i for i, bit in enumerate(varying))
                 for glyph in glyphs}
        full = 1 << len(varying)
        if len(codes) < full // 2:
            picks = self.choices(sorted(codes))
            for code, pick in picks.items():
                for i, bit in enumerate(varying):
                    self.add(-pick, wire[bit] if (code >> i) & 1 else -wire[bit])
        else:
            for code in set(range(full)) - codes:
                self.add(*(wire[bit] if not (code >> i) & 1 else -wire[bit]
                           for i, bit in enumerate(varying)))
        return wire

    def glyph(self, ref, glyph):
        if not self.domains[ref] & (1 << glyph):
            return -self.true
        conditions = [v if (glyph >> bit) & 1 else -v for bit, v in enumerate(self.wires[ref])]
        conditions = [v for v in conditions if v != self.true]
        if not conditions:
            return self.true
        if len(conditions) == 1:
            return conditions[0]
        key = (ref, glyph)
        if key not in self.equalities:
            var = self.vars.id()
            self.add(var, *(-v for v in conditions))
            for lit in conditions:
                self.add(-var, lit)
            self.equalities[key] = var
        return self.equalities[key]

    def solution(self, circuit, anchor):
        enabled = {x for x in self.sat.get_model() if x > 0}
        n = circuit.n
        reset = [None] * n
        blockers = []
        for pos, wire in enumerate(self.wires[:n]):
            glyph = sum(1 << i for i, lit in enumerate(wire)
                        if (abs(lit) in enabled) == (lit > 0))
            reset[(anchor - pos) % n] = glyph
            blockers.append(-self.glyph(pos, glyph))
        readers, rows = [], []
        arc = sites(n, anchor, circuit.w)
        for locations, choices in zip(self.readers, self.rows, strict=True):
            pos, read_lit = next((i, v) for i, v in locations.items() if v in enabled)
            index, row_lit = next((i, v) for i, v in choices.items() if v in enabled)
            readers.append((anchor - pos) % n)
            rows.append(lift_row(n, arc, circuit.menu[index]))
            blockers.extend((-read_lit, -row_lit))
        return dict(anchor=anchor, reset=reset, readers=readers, moves=rows), blockers


def replay(packet, key):
    """Replay using both physical implementations, independent of the circuit."""
    n, w = packet["n"], packet["width"]
    bank, reset, rows = key["readers"], key["reset"], key["moves"]
    assert sorted(reset) == list(range(n))
    assert len(set(bank)) == len(bank) == packet["alphabet"]
    if packet["readers"] is not None:
        assert list(packet["readers"]) == bank
    assert all((r + 1) % n not in bank for r in bank)
    assert len(set(map(tuple, rows))) == len(bank)
    support = set(sites(n, key["anchor"], w))
    for letter, row in enumerate(rows):
        assert sorted(row) == list(range(n))
        changed = {i for i, old in enumerate(row) if i != old}
        assert len(changed) <= 4 and changed <= support
        assert all((row[dst] + 1) % n != bank[letter] for dst in bank)
    text = decrypt(packet["glyphs"], reset, rows, bank)
    assert text is not None and encrypt(text, reset, rows, bank) == packet["glyphs"]
    assert all(known is None or known == value
               for crib, row in zip(packet["crib"], text, strict=True)
               for known, value in zip(crib, row, strict=True))
    return text


def solve(packet, seconds, *, fixed=None, exhaustive=False, record=lambda _: None):
    """Enumerate anchor support and solve each surviving exact circuit."""
    start = process_time()
    stats = dict(quick_rejected=0, path_rejected=0, arc_rejected=0, anchor_cases=[],
                 conflicts=0, phase="building_trie")
    found = []

    def check(deadline=start + seconds):
        if process_time() >= deadline:
            raise Capped

    def update():
        stats["search_cpu_seconds"] = round(process_time() - start, 6)
        record(stats)

    verdict = "KEYLESS"
    try:
        fixed = fixed or {}
        c = Circuit(packet)
        if "anchor" in fixed:
            anchors = [fixed["anchor"]]
        elif packet["readers"] is None and "readers" not in fixed and "reset" not in fixed and "moves" not in fixed:
            anchors = [0]  # Whole-deck rotation gauge with hidden coordinates.
        else:
            anchors = range(c.n)
        stats["anchors"] = len(anchors)
        stats["transition_states"] = (c.wire_count - c.n) // c.w
        stats["phase"] = "corridor_filter"
        survivors = []
        for anchor in anchors:
            check()
            try:
                domains, reader_domains, row_domains = quick_domains(c, packet, anchor, fixed)
            except Impossible:
                stats["quick_rejected"] += 1
                continue
            if all(mask.bit_count() == 1 for mask in reader_domains):
                try:
                    project_corridors(c, domains, reader_domains)
                except Impossible:
                    stats["path_rejected"] += 1
                    continue
            try:
                options, sweeps = propagate(c, domains, reader_domains, row_domains, check)
            except Impossible:
                stats["arc_rejected"] += 1
                continue
            weight = sum(x.bit_count() for x in options + domains + row_domains)
            survivors.append((weight, anchor, domains, reader_domains, row_domains, options, sweeps))
        stats["filter_cpu_seconds"] = round(process_time() - start, 6)
        survivors.sort()
        stats["candidate_anchors"] = [item[1] for item in survivors]
        update()

        for i, (_, anchor, domains, readers, rows, options, sweeps) in enumerate(survivors):
            check()
            now = process_time()
            remaining = start + seconds - now
            deadline = now + remaining / (len(survivors) - i)

            def anchor_check():
                check(deadline)

            case = dict(anchor=anchor, sweeps=sweeps, status="building", conflicts=0,
                        unknown_or_choice_edges=sum(mask.bit_count() > 1 for mask in options),
                        row_domain_sizes=[x.bit_count() for x in rows],
                        reset_domain_sizes=[x.bit_count() for x in domains[:c.n]])
            stats["anchor_cases"].append(case)
            stats["phase"] = "sat_build"
            update()
            anchor_start = process_time()
            formula = None
            try:
                formula = Formula(c, domains, readers, rows, options, anchor_check)
                case.update(variables=formula.vars.top, clauses=formula.clauses,
                            build_cpu_seconds=round(process_time() - anchor_start, 6), status="searching")
                stats["phase"] = "sat_search"
                update()
                last_snapshot = process_time()
                while True:
                    anchor_check()
                    formula.sat.conf_budget(8192)
                    sat = formula.sat.solve_limited()
                    case.update(formula.sat.accum_stats())
                    stats["conflicts"] = sum(a["conflicts"] for a in stats["anchor_cases"])
                    if process_time() - last_snapshot >= 2 or sat is not None:
                        update()
                        last_snapshot = process_time()
                    if sat is False:
                        case["status"] = "exhausted"
                        break
                    if sat:
                        key, blockers = formula.solution(c, anchor)
                        text = replay(packet, key)
                        found.append(dict(key=key, text=text))
                        if not exhaustive:
                            case["status"] = "key"
                            break
                        formula.add(*blockers)
            except Capped:
                case["status"] = "cap"
                case["cap_phase"] = stats["phase"]
                verdict = "CAP"
            finally:
                if formula is not None:
                    formula.sat.delete()
                case["cpu_seconds"] = round(process_time() - anchor_start, 6)
                update()
            if found and not exhaustive:
                break
    except Impossible:
        stats["trie_contradiction"] = True
    except Capped:
        verdict = "CAP"
        stats["cap_phase"] = stats["phase"]
    if found:
        verdict = "KEY" if not exhaustive or verdict == "KEYLESS" else "CAP"
    stats["phase"] = "complete"
    stats["verdict"] = verdict
    update()
    return verdict, found, stats
