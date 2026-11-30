"""Exact two-mover Separator constraints for synthetic Noita puzzle sheets."""

from collections import defaultdict
from itertools import combinations

from cm1959_model import Contradiction, pin_card, trie_crib
from mf1956_model import Formula, Solver, decode_root, opening_tree
from sb2005_model import BoundJoin
from ws1993_model import WidenedJoin

SPACE_ROW, EXTRA_ROW = range(2)
EAGER_CRIB_EDGES = 6


def support(row):
    return sum(p != q for p, q in enumerate(row))


def shift(view):
    return view[1:] + view[:1]


def crib_tree(packet):
    cells, paths, internal = opening_tree(packet["ciphertext"])
    labels = trie_crib(dict(packet, sites=range(packet["reader_count"])), paths)
    return cells, paths, internal, labels


def roles(count, labels):
    seen = set(labels.values())
    ordinary = range(count - 1)
    absent = [a for a in ordinary if a not in seen]
    # Any unnamed mover can be renamed to the first unused letter.
    return [a for a in ordinary if a in seen] + absent[:1]


def make_boards(n, cells, labels, movers, extra_row):
    """Track known permutations as coordinate views on an existing board."""
    identity = tuple(range(n))
    views = {-1: (-1, identity)}
    boards = defaultdict(list)
    edges = {}
    for i, (parent, glyph) in enumerate(cells):
        if i not in labels:
            continue
        b, view = views[parent]
        label = labels[i]
        boards[b].append((label, view, glyph))
        base = shift(view)
        if label == movers[EXTRA_ROW] and extra_row is not None:
            views[i] = (b, tuple(base[p] for p in extra_row))
        elif label in movers:
            views[i] = (i, identity)
            edges[i] = (b, base, movers.index(label))
        else:
            views[i] = (b, base)
    return boards, edges


def site_domains(n, count, boards, domains):
    """Project same-board glyph equality and bank spacing onto the sites."""
    compat = {}
    all_sites = (1 << n) - 1
    spacing = [all_sites ^ sum(1 << q for q in (p, (p - 1) % n, (p + 1) % n))
               for p in range(n)]
    for a, b in combinations(range(count), 2):
        compat[a, b] = spacing[:]
    for reads in boards.values():
        for (a, x, g), (b, y, h) in combinations(reads, 2):
            if a == b:
                domains[a].intersection_update(p for p in range(n) if (x[p] == y[p]) == (g == h))
                continue
            if a > b:
                a, b, x, y = b, a, y, x
            inv_y = {q: p for p, q in enumerate(y)}
            rows = compat[a, b]
            for p, board_spot in enumerate(x):
                q = inv_y[board_spot]
                if g == h:
                    rows[p] &= 1 << q
                else:
                    rows[p] &= ~(1 << q)
    while True:
        size = sum(map(len, domains))
        for (a, b), rows in compat.items():
            if len(domains[a]) == len(domains[b]) == n and rows == spacing:
                continue
            mask = sum(1 << q for q in domains[b])
            kept_a = {p for p in domains[a] if rows[p] & mask}
            union = 0
            for p in kept_a:
                union |= rows[p]
            kept_b = {q for q in domains[b] if union & (1 << q)}
            if not kept_a or not kept_b:
                raise Contradiction("No compatible crib reader sites")
            domains[a], domains[b] = kept_a, kept_b
        if sum(map(len, domains)) == size:
            return {pair: rows for pair, rows in compat.items() if rows != spacing}


def arc_domains(n, bounds, boards, edges, fixed_cards, extra_row):
    """Propagate fixed card wires, injectivity, and both hard support ranges."""
    slots = set(range(n))
    domains = [[slots.copy() for _ in slots] for _ in bounds]
    if extra_row is not None:
        domains[EXTRA_ROW] = [{p} for p in extra_row]
    while True:
        previous = sum(len(row) for move in domains for row in move)
        for dboard, (sboard, base, m) in edges.items():
            before, after = fixed_cards[sboard], fixed_cards[dboard]
            from_source = {s: before[p] for s, p in enumerate(base) if p in before}
            by_glyph = {g: s for s, g in from_source.items()}
            for d, g in after.items():
                if g in by_glyph:
                    domains[m][d].intersection_update((by_glyph[g],))
                else:
                    domains[m][d].difference_update(from_source)

        for (low, high), rows in zip(bounds, domains, strict=True):
            for d, options in enumerate(rows):
                if not options:
                    raise Contradiction("No source for a move destination")
                if len(options) == 1:
                    source = next(iter(options))
                    for other in slots - {d}:
                        rows[other].discard(source)
            eligible = [[] for _ in slots]
            for d, options in enumerate(rows):
                for s in options:
                    eligible[s].append(d)
            for s, possible in enumerate(eligible):
                if not possible:
                    raise Contradiction("No destination for a move source")
                if len(possible) == 1:
                    rows[possible[0]].intersection_update((s,))
            forced = {d for d, options in enumerate(rows) if d not in options}
            possible = {d for d, options in enumerate(rows) if options - {d}}
            if len(forced) > high or len(possible) < low:
                raise Contradiction("Move wires violate the support bounds")
            if len(forced) == high:
                for d in slots - forced:
                    rows[d].intersection_update((d,))
            if len(possible) == low:
                for d in possible:
                    rows[d].discard(d)

        added = False
        for db, (sb, base, m) in edges.items():
            before, after = fixed_cards[sb], fixed_cards[db]
            for d, options in enumerate(domains[m]):
                if len(options) != 1:
                    continue
                p = base[next(iter(options))]
                if p in before:
                    added |= pin_card(after, d, before[p])
                if d in after:
                    added |= pin_card(before, p, after[d])
        if previous == sum(len(row) for move in domains for row in move) and not added:
            return domains


def prepare(packet, tree, extra):
    cells, _, _, labels = tree
    n, count = packet["n"], packet["reader_count"]
    movers = (count - 1, extra)
    extra_row = packet.get("extra_row")
    bounds = [tuple(packet["space_width"]), tuple(packet["extra_width"])]
    boards, edges = make_boards(n, cells, labels, movers, extra_row)
    domains = [set(range(n)) for _ in range(count)]
    domains[-1] = {0}
    if "extra_site" in packet:
        domains[extra] = {packet["extra_site"]}
        # Every read site must avoid the supplied row's destination that
        # would keep the just-emitted glyph at a reader after the tick.
        forbidden = extra_row.index((packet["extra_site"] - 1) % n)
        for domain in domains:
            domain.discard(forbidden)
    if "pinned_sites" in packet:
        for domain, p in zip(domains, packet["pinned_sites"], strict=True):
            domain.intersection_update((p,))
    if any(not d for d in domains):
        raise Contradiction("Empty pinned reader domain")
    compat = site_domains(n, count, boards, domains)
    fixed = defaultdict(dict)
    for b, reads in boards.items():
        for a, view, g in reads:
            if len(domains[a]) == 1:
                pin_card(fixed[b], view[next(iter(domains[a]))], g)
    arcs = arc_domains(n, bounds, boards, edges, fixed, extra_row)
    return domains, compat, boards, edges, fixed, arcs


class CribJoin(BoundJoin, WidenedJoin):
    """Extend the js2005-v1 joins with a separate legal row per moving label."""

    def __init__(self, packet, tree, extra, prepared, horizon, symmetry=True):
        self.n = n = packet["n"]
        self.space = packet["reader_count"] - 1
        self.space_site = 0
        self.movers = (self.space, extra)
        self.bits = (n - 1).bit_length()
        self.cells, self.paths, self.internal, self.labels = tree
        self.fixed_extra = packet.get("extra_row")
        domains, compat, self.boards, self.edges, self.fixed_cards, arcs = prepared
        self.solver = Solver(name="cadical195")
        self.f = f = Formula(self.solver)
        self.absent = tuple(a for a in range(self.space)
                            if a not in self.labels.values() and a != extra)
        self.site = self.add_sites(domains, {}, {}, symmetry and "pinned_sites" not in packet)
        for (a, b), rows in compat.items():
            for p, left in self.site[a].items():
                allowed = [v for q, v in self.site[b].items() if rows[p] & (1 << q)]
                denied = [v for q, v in self.site[b].items() if not rows[p] & (1 << q)]
                if len(allowed) <= len(denied):
                    f.add([-left, *allowed])
                else:
                    for right in denied:
                        f.add([-left, -right])

        self.move_rows = []
        for bound, options in zip((packet["space_width"], packet["extra_width"]), arcs, strict=True):
            self.width = bound
            self.move_domains = options
            self.move_rows.append(self.add_move_domains())
        self.moves = self.move_rows[SPACE_ROW]
        self.inverse_fixed = []
        for matrix in self.move_rows:
            self.inverse_fixed.append({s: d for d, row in enumerate(matrix)
                                       for s, arc in row.items() if arc is None})
        self.add_no_double()
        self.root = self.new_deck()
        self.reset_map = []
        for bits in self.root:
            row = {g: f.new() for g in range(n)}
            self.reset_map.append(row)
            f.exactly_one(list(row.values()))
            for g, v in row.items():
                self.require_glyph(v, bits, g)
        for g in range(n):
            f.exactly_one([row[g] for row in self.reset_map])
        if "pinned_deck" in packet:
            for row, g in zip(self.reset_map, packet["pinned_deck"], strict=True):
                f.add([row[g]])
        self.decks = {-1: self.root}
        self.eager = {i for m in range(len(self.move_rows))
                      for i in [k for k, (_, _, role) in self.edges.items() if role == m][:EAGER_CRIB_EDGES]}
        self.hits = {}
        self.triggers = {}
        self.transitions = []
        self.grounded = set()
        self.suffix_relations = set()
        self.active = 0
        self.extend(horizon)
        self.add_board_links()
        self.solver.set_phases(self.diagonals())

    def diagonals(self):
        return [row[d] for move in self.move_rows for d, row in enumerate(move)
                if row.get(d) is not None]

    def add_no_double(self):
        for p, bank in self.bank.items():
            if (p + 1) % self.n in self.bank:
                self.f.add([-bank, -self.bank[(p + 1) % self.n]])
        for a, matrix in zip(self.movers, self.move_rows, strict=True):
            for p, trigger in self.site[a].items():
                for d, bank in self.bank.items():
                    row = matrix[d]
                    source = (p - 1) % self.n
                    if source in row:
                        arc = row[source]
                        self.f.add([-trigger, -bank] if arc is None else [-trigger, -bank, -arc])

    def make_triggers(self, hits):
        result = []
        for label in self.movers:
            if len(self.site[label]) == 1:
                result.append(hits[next(iter(self.site[label]))])
                continue
            trigger = self.f.new()
            result.append(trigger)
            for p, hit in hits.items():
                selected = self.site[label].get(p)
                if selected is None:
                    self.f.add([-hit, -trigger])
                else:
                    self.f.add([-hit, -trigger, selected])
                    self.f.add([-hit, -selected, trigger])
        return result

    def extend(self, horizon):
        active = {i for path in self.paths for i in path[:horizon]}
        pending = active - self.hits.keys()
        if not self.active:
            self.pin_board(-1)
        for i in sorted(pending):
            parent, glyph = self.cells[i]
            deck = self.decks[parent]
            known = self.labels.get(i)
            if known is None:
                hits = {p: self.f.new() for p in self.bank}
                self.f.exactly_one(list(hits.values()))
                for p, hit in hits.items():
                    self.f.add([-hit, self.bank[p]])
                self.triggers[i] = self.make_triggers(hits)
            else:
                hits = self.site[known]
                self.triggers[i] = [known == a for a in self.movers]
            self.hits[i] = hits
            for p, hit in hits.items():
                self.require_glyph(hit, deck[p], glyph)
            if i in self.internal:
                self.decks[i] = self.advance(i, shift(deck))
                self.pin_board(i)
        self.active = horizon
        self.add_short_relations()

    def pin_board(self, i):
        for p, glyph in self.fixed_cards.get(i, {}).items():
            for digit, bit in enumerate(self.decks[i][p]):
                self.f.add([bit if glyph >> digit & 1 else -bit])

    def advance(self, i, base):
        triggers = self.triggers[i]
        active = [(m, [] if t is True else [-t]) for m, t in enumerate(triggers) if t is not False]
        if not active:
            return base
        if triggers[EXTRA_ROW] is True and self.fixed_extra is not None:
            return [base[s] for s in self.fixed_extra]
        ordinary = list(triggers) if all(type(t) is int for t in triggers) else None
        out = []
        for d in range(self.n):
            rows = [(m, guards, self.move_rows[m][d]) for m, guards in active]
            if all(row == {d: None} for _, _, row in rows):
                out.append(base[d])
                continue
            if ordinary is None and len(rows[0][2]) == 1:
                row = rows[0][2]
                if next(iter(row.values())) is None:
                    out.append(base[next(iter(row))])
                    continue
            bits = self.f.new(self.bits)
            out.append(bits)
            if ordinary is not None:
                self.f.equal_bits(bits, base[d], ordinary)
            for m, guards, row in rows:
                for s, arc in row.items():
                    if arc is None or s == d or i in self.eager:
                        self.f.equal_bits(bits, base[s], guards if arc is None else [*guards, -arc])
                        self.grounded.add((i, m, d, s))
        self.transitions.append((i, active, base, out))
        return out

    def add_short_relations(self):
        for path in self.paths:
            for t, i in enumerate(path[:self.active]):
                for end in range(t + 1, min(len(path), t + 5, self.active)):
                    j = path[end]
                    if j in self.labels or (i, j) in self.suffix_relations:
                        continue
                    self.suffix_relations.add((i, j))
                    same = self.cells[i][1] == self.cells[j][1]
                    moves = [(offset, m, trigger) for offset, c in enumerate(path[t:end])
                             for m, trigger in enumerate(self.triggers[c]) if trigger is not False]
                    certain = sum(trigger is True for _, _, trigger in moves)
                    if not certain:
                        self.position_relation(self.hits[i], self.hits[j], t - end, same,
                                               [trigger for _, _, trigger in moves])
                    if same and certain <= 1:
                        self.add_single_move_repeat(i, j, end - t, moves, certain)

    def add_single_move_repeat(self, i, j, gap, moves, certain):
        """A lone mover's fixed wire also determines a nearby repeated card."""
        for offset, m, trigger in moves:
            if certain and trigger is not True:
                continue
            guards = [other for h, k, other in moves if (h, k) != (offset, m)]
            if trigger is not True:
                guards.append(-trigger)
            for p, left in self.hits[i].items():
                source = (p - offset - 1) % self.n
                d = self.inverse_fixed[m].get(source)
                why = [*guards, -left]
                if d is None:
                    row = self.move_rows[m][source]
                    if source not in row:
                        continue
                    d = source
                    if row[source] is not None:
                        why.append(-row[source])
                right = self.hits[j].get((d - (gap - offset - 1)) % self.n)
                self.f.add(why if right is None else [*why, right])

    def add_board_links(self):
        """Channel repeats across one unknown move and diagonals across up to four."""
        f = self.f
        processed = set()
        for end, reads in self.boards.items():
            start = end
            route = []
            while start in self.edges and len(route) < 4:
                start, base, mover = self.edges[start]
                inverse = [base.index(p) for p in range(self.n)]
                route.insert(0, (inverse, mover))
                for a, x, g in self.boards.get(start, ()):
                    for b, y, h in reads:
                        for p, left in self.site[a].items():
                            d = x[p]
                            guards = []
                            for inv, m in route:
                                d = inv[d]
                                row = self.move_rows[m][d]
                                if d not in row:
                                    break
                                if row[d] is not None:
                                    guards.append(-row[d])
                            else:
                                right = self.site[b].get(y.index(d))
                                if right is not None or g == h:
                                    clause = [-left, *dict.fromkeys(guards)]
                                    if right is not None:
                                        clause.append(right if g == h else -right)
                                    signature = tuple(clause)
                                    if signature not in processed:
                                        f.add(clause)
                                        processed.add(signature)
                            if len(route) != 1 or (g != h and len(self.site[a]) * len(self.site[b]) > 2 * self.n):
                                continue
                            s = inverse[x[p]]
                            for q, right in self.site[b].items():
                                row = self.move_rows[mover][y[q]]
                                arc = row.get(s)
                                clause = [-left, -right]
                                if g == h:
                                    if s in row:
                                        if arc is None:
                                            continue
                                        clause.append(arc)
                                elif s not in row:
                                    continue
                                elif arc is not None:
                                    clause.append(-arc)
                                signature = tuple(clause)
                                if signature not in processed:
                                    f.add(clause)
                                    processed.add(signature)

    def selected(self, assignment):
        deck = decode_root(self.reset_map, assignment)
        moves = [[next(s for s, v in row.items() if v is None or assignment[v])
                  for row in matrix] for matrix in self.move_rows]
        sites = [next(p for p, v in row.items() if assignment[v]) for row in self.site]
        names = {p: a for a, p in enumerate(sites)}
        text = [[names[next(p for p, v in self.hits[i].items() if assignment[v])]
                 for i in path[:self.active]] for path in self.paths]
        return dict(deck=deck, moves=moves, sites=sites, movers=list(self.movers), plaintext=text)

    def ground(self, assignment, moves):
        changed = 0
        for i, active, base, out in self.transitions:
            for m, guards in active:
                if guards and not assignment[-guards[0]]:
                    continue
                for d, s in enumerate(moves[m]):
                    signature = i, m, d, s
                    arc = self.move_rows[m][d][s]
                    if arc is None or s == d or signature in self.grounded:
                        continue
                    if any(assignment[a] != assignment[b] for a, b in zip(base[s], out[d], strict=True)):
                        self.f.equal_bits(out[d], base[s], [*guards, -arc])
                        self.grounded.add(signature)
                        changed += 1
        return changed

    def next_key(self, tick):
        while True:
            tick()
            self.solver.conf_budget(500)
            result = self.solver.solve_limited()
            if result is None:
                continue
            if not result:
                return None
            assignment = bytearray(v > 0 for v in [0, *self.solver.get_model()])
            key = self.selected(assignment)
            if not self.ground(assignment, key["moves"]):
                return key

    def block(self, key):
        self.f.add([-row[g] for row, g in zip(self.reset_map, key["deck"], strict=True)]
                   + [-row[p] for row, p in zip(self.site, key["sites"], strict=True)]
                   + [-row[s] for matrix, move in zip(self.move_rows, key["moves"], strict=True)
                      for row, s in zip(matrix, move, strict=True) if row[s] is not None])

    def hint(self, key):
        if key is None:
            return
        self.solver.set_phases(
            [row[g] for row, g in zip(self.reset_map, key["deck"], strict=True)]
            + [row[p] for row, p in zip(self.site, key["sites"], strict=True)]
            + [row[s] for matrix, move in zip(self.move_rows, key["moves"], strict=True)
               for row, s in zip(matrix, move, strict=True) if row[s] is not None]
        )


def replay(key, text=None, *, cipher=None):
    """Independent physical reset, read, rotate, and simultaneous pull."""
    assert (text is None) != (cipher is None)
    sites = key["sites"]
    names = {p: a for a, p in enumerate(sites)}
    moves = dict(zip(key["movers"], key["moves"], strict=True))
    result = []
    for line in text if text is not None else cipher:
        deck = key["deck"][:]
        body = []
        for value in line:
            if text is None:
                a = names.get(deck.index(value))
                if a is None:
                    return None
                body.append(a)
            else:
                a = value
                body.append(deck[sites[a]])
            deck = shift(deck)
            if a in moves:
                deck = [deck[p] for p in moves[a]]
        result.append(body)
    return result


def verify_key(packet, key, horizon):
    n = packet["n"]
    sites, deck = key["sites"], key["deck"]
    assert sorted(deck) == list(range(n))
    assert sites[-1] == 0 and len(sites) == len(set(sites)) == packet["reader_count"]
    assert all(0 <= p < n and (p + 1) % n not in sites for p in sites)
    assert key["movers"][0] == packet["reader_count"] - 1
    assert 0 <= key["movers"][1] < key["movers"][0]
    for label, row, (lo, hi) in zip(key["movers"], key["moves"],
                                   (packet["space_width"], packet["extra_width"]), strict=True):
        assert sorted(row) == list(range(n)) and lo <= support(row) <= hi
        assert all((row[d] + 1) % n != sites[label] for d in sites)
    if "extra_site" in packet:
        assert sites[key["movers"][1]] == packet["extra_site"] and key["moves"][1] == packet["extra_row"]
    cipher = [body[:horizon] for body in packet["ciphertext"]]
    text = key["plaintext"]
    assert all(row[:len(prefix)] == prefix for row, prefix in zip(text, packet["prefixes"], strict=True))
    assert replay(key, text) == cipher and replay(key, cipher=cipher) == text
