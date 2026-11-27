"""Exact unknown-reader CP-SAT model for Noita words with a reset at each space."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from threading import Event, Thread
from time import monotonic, process_time

from ortools.sat.python import cp_model


@dataclass(frozen=True)
class Rules:
    cards: int = 83
    readers: int = 27
    max_word: int = 12


@dataclass(frozen=True)
class Key:
    deck: tuple
    readers: tuple


def legal(key, rules):
    n = rules.cards
    return (sorted(key.deck) == list(range(n)) and
            len(set(key.readers)) == len(key.readers) == rules.readers and
            all(0 <= site < n and (site + 1) % n not in key.readers
                for site in key.readers))


def physical(body, key, *, decrypt=False):
    """Read the literal deck, then rotate or reset. Rank zero is space."""
    deck = key.deck
    reverse_readers = {site: rank for rank, site in enumerate(key.readers)}
    output = []
    for token in body:
        rank = reverse_readers[deck.index(token)] if decrypt else token
        output.append(rank if decrypt else deck[key.readers[rank]])
        deck = key.deck if rank == 0 else deck[1:] + deck[:1]
    return output


def verify(bodies, coords, readers, rules, *, ranks=None, ages=None):
    """Validate a complete equivalence witness independently of CP variables."""
    assert sorted(coords) == list(range(rules.cards))
    deck = tuple(sorted(range(rules.cards), key=coords.__getitem__))
    key = Key(deck, tuple(readers))
    assert readers[0] == 0 and legal(key, rules)
    text = []
    for i, body in enumerate(bodies):
        decoded = physical(body, key, decrypt=True)
        assert decoded and decoded[-1] != 0
        assert physical(decoded, key) == list(body)
        age = 0
        for t, (glyph, rank) in enumerate(zip(body, decoded, strict=True)):
            assert coords[glyph] == (readers[rank] + age) % rules.cards
            if ages is not None:
                assert age == ages[i][t]
            if rank:
                age += 1
                assert age <= rules.max_word
            else:
                assert 1 <= age <= rules.max_word
                age = 0
        assert 1 <= age <= rules.max_word
        if ranks is not None:
            assert decoded == list(ranks[i])
        text.append(decoded)
    return text


class PrefixTree:
    """An age belongs to a state before reading a glyph. Equal prefixes share it."""

    def __init__(self, bodies, rules):
        self.edges = []
        self.children = [{}]
        self.paths = []
        self.terminals = set()
        for body in bodies:
            path = [0]
            for glyph in body:
                assert 0 <= glyph < rules.cards
                parent = path[-1]
                child = self.children[parent].get(glyph)
                if child is None:
                    child = len(self.children)
                    self.children[parent][glyph] = child
                    self.children.append({})
                    self.edges.append((parent, glyph, child))
                path.append(child)
            assert len(path) > 1
            self.terminals.add(path[-1])
            self.paths.append(path)


class Encoding:
    def __init__(self, bodies, rules, *, full):
        self.bodies = bodies
        self.rules = rules
        self.tree = PrefixTree(bodies, rules)
        self.full = full
        self.model = model = cp_model.CpModel()
        self.age = age = []
        n, limit = rules.cards, rules.max_word
        for node in range(len(self.tree.children)):
            row = [model.new_bool_var(f'age_{node}_{a}') for a in range(limit + 1)]
            age.append(row)
            model.add_exactly_one(row)
        model.add(age[0][0] == 1)
        for node in self.tree.terminals:
            model.add(age[node][0] == 0)

        locations = range(n) if full else range(1, limit + 1)
        self.coord = coord = [{q: model.new_bool_var(f'g_{g}_at_{q}') for q in locations}
                              for g in range(n)]
        for row in coord:
            (model.add_exactly_one if full else model.add_at_most_one)(row.values())
        for q in locations:
            model.add_exactly_one(row[q] for row in coord)

        observed = defaultdict(dict)
        for parent, glyph, child in self.tree.edges:
            for a, before in enumerate(age[parent]):
                zero = age[child][0]
                after = age[child][a + 1] if a < limit else zero
                model.add_bool_or([~before, zero, after])
                if a == 0:
                    model.add_bool_or([~before, ~zero])
                else:
                    match = coord[glyph][a]
                    model.add_bool_or([~before, ~zero, match])
                    model.add_bool_or([~before, zero, ~match])
                if full:
                    observed[glyph, a][parent] = before

        # If a word cannot run through the end, one of its remaining cells must
        # match the space coordinate at the projected age. These redundant
        # clauses expose up to twelve transitions directly to propagation.
        for path, body in zip(self.tree.paths, bodies, strict=True):
            end = len(body)
            for t, node in enumerate(path[:-1]):
                for a in range(max(0, limit - (end - t) + 1), limit + 1):
                    last = min(limit - a, end - t - 2)
                    candidates = [coord[body[t + d]][a + d]
                                  for d in range(1 if a == 0 else 0, last + 1)]
                    model.add_bool_or([~age[node][a], *candidates])

        # Two consecutive ages for one glyph require adjacent occupied readers.
        self.reader = None
        if full:
            self.reader = reader = [model.new_bool_var(f'reader_{r}') for r in range(n)]
            model.add(reader[0] == 1)
            model.add(sum(reader) == rules.readers)
            for r in range(n):
                model.add_at_most_one(reader[r], reader[(r + 1) % n])
            usage = {}
            for (g, a), cells in observed.items():
                used = usage[g, a] = model.new_bool_var(f'g_{g}_age_{a}')
                for before in cells.values():
                    model.add_implication(before, used)
                model.add_bool_or([~used, *cells.values()])
                for q, at in coord[g].items():
                    if a == 0 and q == 0:
                        model.add_bool_or([~used, ~at])
                    else:
                        model.add_bool_or([~used, ~at, reader[(q - a) % n]])
            for (g, a), used in usage.items():
                if (g, a + 1) in usage:
                    model.add_at_most_one(used, usage[g, a + 1])

    def witness(self, value):
        assert self.full
        coords = [next(q for q, at in row.items() if value(at)) for row in self.coord]
        readers = [r for r, at in enumerate(self.reader) if value(at)]
        ages = [[next(a for a, at in enumerate(self.age[node]) if value(at)) for node in path[:-1]]
                for path in self.tree.paths]
        text = verify(self.bodies, coords, readers, self.rules, ages=ages)
        return dict(coordinates=coords, readers=readers, ages=ages, transcript=text)

    def check_known(self, witness, clock_stop):
        for g, at in enumerate(witness['coordinates']):
            self.model.add(self.coord[g][at] == 1)
        selected = set(witness['readers'])
        for r, at in enumerate(self.reader):
            self.model.add(at == (r in selected))
        for path, ages in zip(self.tree.paths, witness['ages'], strict=True):
            for node, age in zip(path[:-1], ages, strict=True):
                self.model.add(self.age[node][age] == 1)
        return native(self, process_time() + 20, clock_stop)[0]

    def verify_projection(self, value):
        assert not self.full
        allowed = {a: next(g for g, row in enumerate(self.coord) if value(row[a]))
                   for a in range(1, self.rules.max_word + 1)}
        for path, body in zip(self.tree.paths, self.bodies, strict=True):
            age = 0
            for node, glyph in zip(path[:-1], body, strict=True):
                assert value(self.age[node][age])
                age = 0 if allowed.get(age) == glyph else age + 1
                assert age <= self.rules.max_word
            assert age > 0 and value(self.age[path[-1]][age])


def repetition_hint(bodies, limit):
    """Guess likely length-specific separator glyphs from periodic repeats."""
    strength = Counter()
    for body in bodies:
        for span in range(2, limit + 2):
            strength.update((left, span - 1) for left, right in zip(body, body[span:])
                            if left == right)
    if not strength:
        return {}, None
    (dominant, length), evidence = min(strength.items(), key=lambda item: (-item[1], item[0][1], item[0][0]))
    if evidence < 3:
        return {}, None
    span = length + 1
    proposals = Counter()
    for body in bodies:
        anchors = [t for t, g in enumerate(body) if g == dominant and (
            (t >= span and body[t - span] == g) or
            (t + span < len(body) and body[t + span] == g))]
        for p, q in zip(anchors, anchors[1:]):
            other = q - p - span - 1
            if 1 <= other <= limit and other != length and body[q - span] != dominant:
                proposals[other, body[q - span]] += 1
    result = {length: dominant}
    used = {dominant}
    for (a, g), count in sorted(proposals.items(), key=lambda item: (-item[1], item[0])):
        if count >= 2 and a not in result and g not in used:
            result[a] = g
            used.add(g)
    return result, (dominant, length)


def best_path(body, separator, limit):
    """Find a hint by maximizing known separator hits in a single body."""
    n = len(body)
    score = [-float('inf')] * (n + 1)
    back = [None] * (n + 1)
    score[0] = 0
    for start in range(n):
        if n - start <= limit and score[start] > score[n]:
            score[n], back[n] = score[start], start
        for a in range(1, min(limit, n - start - 2) + 1):
            t = start + a
            match = separator.get(a)
            gain = 20 if body[t] == match else (-9 if match is not None else -4)
            if score[start] + gain > score[t + 1]:
                score[t + 1], back[t + 1] = score[start] + gain, start
    ages = []
    end = n
    while end:
        start = back[end]
        ages.extend(range(end - start - 1, -1, -1))
        end = start
    return ages[::-1]


def add_hint(encoding, separator):
    if not separator:
        return
    for a, g in separator.items():
        encoding.model.add_hint(encoding.coord[g][a], 1)
    votes = defaultdict(Counter)
    for path, body in zip(encoding.tree.paths, encoding.bodies, strict=True):
        for node, age in zip(path[:-1], best_path(body, separator, encoding.rules.max_word), strict=True):
            votes[node][age] += 1
    for node, ages in votes.items():
        if len(ages) == 1:
            encoding.model.add_hint(encoding.age[node][next(iter(ages))], 1)


def frequency_assumptions(encoding, glyph, length):
    """In a short witness search, also assume uniform runs of four spacers."""
    span = length + 1
    chosen = {encoding.coord[glyph][length].index: encoding.coord[glyph][length]}
    for path, body in zip(encoding.tree.paths, encoding.bodies, strict=True):
        for t in range(len(body) - 3 * span):
            if all(body[t + k * span] == glyph for k in range(4)):
                for k in range(4):
                    sep = encoding.age[path[t + k * span + 1]][0]
                    chosen[sep.index] = sep
    return list(chosen.values())


def native(encoding, cpu_stop, clock_stop, *, callback=None, hints=False):
    """One CP-SAT worker, with a stop monitor using process CPU and awake time."""
    solver = cp_model.CpSolver()
    params = solver.parameters
    params.num_workers = 1
    params.random_seed = 1964
    params.linearization_level = 0
    params.enumerate_all_solutions = callback is not None
    params.repair_hint = hints
    params.hint_conflict_limit = 1000
    params.max_time_in_seconds = max(0, clock_stop - monotonic())
    done = Event()

    def monitor():
        while not done.wait(0.10):
            if process_time() >= cpu_stop - 0.20 or monotonic() >= clock_stop:
                solver.stop_search()
                return

    start = process_time()
    if start >= cpu_stop or monotonic() >= clock_stop:
        return 'CAPPED', None, dict(cpu_seconds=0.0, status='NOT_STARTED', conflicts=0, branches=0)
    watchdog = Thread(target=monitor, name='sr1964-cpu-stop', daemon=True)
    watchdog.start()
    try:
        status = solver.solve(encoding.model, callback)
    finally:
        done.set()
        watchdog.join()
    name = solver.status_name(status)
    assert status != cp_model.MODEL_INVALID, encoding.model.validate()
    verdict = ('UNSAT' if status == cp_model.INFEASIBLE else
               'SAT' if status in (cp_model.FEASIBLE, cp_model.OPTIMAL) else 'CAPPED')
    row = dict(cpu_seconds=round(process_time() - start, 6), status=name,
               conflicts=solver.num_conflicts, branches=solver.num_branches)
    return verdict, solver, row


def solve(bodies, rules, budget, clock_stop, *, relax_budget=0, shortcut_budget=0):
    start = process_time()
    deadline = start + budget
    phases = []
    separator, dominant = repetition_hint(bodies, rules.max_word)
    if relax_budget:
        projection = Encoding(bodies, rules, full=False)
        add_hint(projection, separator)
        verdict, solver, stats = native(projection, min(deadline, start + relax_budget), clock_stop, hints=True)
        if verdict == 'SAT':
            projection.verify_projection(solver.value)
        phases.append(dict(phase='space_only', verdict=verdict, **stats))
        if verdict == 'UNSAT':
            return dict(verdict=verdict, phases=phases, cpu_seconds=round(process_time() - start, 6)), None
    full = Encoding(bodies, rules, full=True)
    add_hint(full, separator)
    if shortcut_budget and dominant:
        g, a = dominant
        assumptions = frequency_assumptions(full, g, a)
        full.model.add_assumptions(assumptions)
        verdict, solver, stats = native(full, min(deadline, process_time() + shortcut_budget), clock_stop,
                                        hints=True)
        phases.append(dict(phase='full_with_frequency_assumption', glyph=g, age=a,
                           assumptions=len(assumptions), verdict=verdict, **stats))
        if verdict == 'SAT':
            witness = full.witness(solver.value)
            return dict(verdict=verdict, phases=phases, cpu_seconds=round(process_time() - start, 6)), witness
        full.model.clear_assumptions()
    verdict, solver, stats = native(full, deadline, clock_stop, hints=bool(separator))
    phases.append(dict(phase='full', verdict=verdict, **stats))
    witness = full.witness(solver.value) if verdict == 'SAT' else None
    return dict(verdict=verdict, phases=phases, cpu_seconds=round(process_time() - start, 6)), witness


def enumerate_solutions(bodies, rules, budget, clock_stop, save):
    start = process_time()
    encoding = Encoding(bodies, rules, full=True)

    class Collector(cp_model.CpSolverSolutionCallback):
        count = 0

        def on_solution_callback(self):
            self.count += 1
            save(self.count, encoding.witness(self.value))

    collector = Collector()
    _, _, stats = native(encoding, start + budget, clock_stop, callback=collector)
    return dict(count=collector.count, complete=stats['status'] == 'OPTIMAL',
                cpu_seconds=round(process_time() - start, 6), search=stats)
