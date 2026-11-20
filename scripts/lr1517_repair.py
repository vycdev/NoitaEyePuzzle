"""Re-solve small plaintext windows under the unmodified L1249 formula."""
from collections import Counter
from contextlib import contextmanager
from itertools import islice
import json
import resource

from pysat.solvers import Cadical300

from cg1426_pool import ProjectedModel
from kn25_1493_checks import assumptions as key_literals
from lr1434_score import Model
import ro25b_eager as eager
from sc1409_replay_io import text_hash, write
from sc1409_replay_sat import FALSE, TRUE, awake
from sc1409_sat import FixedValues, SEED

SEEDS = 6
WINDOW = 48
SCATTER = 60
STRIDE = 24
ALTERNATIVES = 8
QUERY_SECONDS = 11
LAYOUT_SECONDS = 1800
FLOOR = -2.46


class ExactWindows:
    def __init__(self, solver, case, root):
        self.solver = solver
        solver.configure({"seed": SEED})
        self.encoding = eager.build(solver, case, root, "E+P")
        assert self.encoding.names is not None and not hasattr(self.encoding, "empty_emission")
        self.formula = self.encoding.formula
        self.values = ProjectedModel(FixedValues(solver))
        self.hidden = {
            (j, i): self.encoding.letters[edge]
            for j, (crib, path) in enumerate(zip(case.crib, self.encoding.paths, strict=True))
            for i, (known, edge) in enumerate(zip(crib, path[1:], strict=True))
            if known is None
        }
        solver.set_phases(self.formula.phases)

    def literals(self, text, positions):
        return [self.hidden[j, i][text[j][i]] for j, i in positions]

    def pins(self, text, window):
        return list(dict.fromkeys(
            lit for lit in self.literals(text, sorted(self.hidden.keys() - window)) if lit != TRUE
        ))

    def decode(self):
        return eager.decode(self.encoding, self.values)[0]

    @contextmanager
    def temporary_blocker(self, window):
        # A block compares only the free letters, because all other letters
        # are fixed by the same query. Inactive guards leave later queries free.
        guard = self.formula.fresh()

        def block(text):
            self.formula.add(-guard, *(-lit for lit in self.literals(text, sorted(window))))

        try:
            yield guard, block
        finally:
            self.formula.add(-guard)

    def neighbors(self, seed, window, seconds, limit):
        text = seed["plaintext"]
        fixed = self.pins(text, window)
        phases = key_literals(self.encoding, seed)
        assert FALSE not in phases
        self.solver.set_phases([*phases, *(lit for lit in self.literals(text, sorted(window)) if lit != TRUE)])
        deadline = None if seconds is None else awake() + seconds
        with self.temporary_blocker(window) as (guard, block):
            block(text)
            found = 0
            while deadline is None or awake() < deadline:
                if deadline is None:
                    result = self.solver.solve(assumptions=[guard, *fixed])
                else:
                    self.solver.conf_budget(120)
                    self.solver.dec_budget(12000)
                    result = self.solver.solve_limited(assumptions=[guard, *fixed])
                if result is False:
                    return "exhausted"
                if result is True:
                    key = self.decode()
                    candidate = key["plaintext"]
                    assert all(candidate[j][i] == text[j][i] for j, i in self.hidden.keys() - window)
                    assert any(candidate[j][i] != text[j][i] for j, i in window)
                    yield key
                    found += 1
                    if limit and found == limit:
                        return "text_limit"
                    block(candidate)
            return "query_cap"


def windows(model, text, reference):
    """Rank overlapping runs and scattered groups by frozen five-gram terms."""
    hidden = [(j, i) for j, line in enumerate(model.hidden) for i in line]
    terms = {j: model.terms(line, 5) for j, line in enumerate(text)}
    surprise = {p: min(terms[p[0]][p[1]:p[1]+5]) for p in hidden}
    votes = {p: sum(key["plaintext"][p[0]][p[1]] != text[p[0]][p[1]]
                    for key in reference) for p in hidden}
    worst = sorted(hidden, key=lambda p: (surprise[p], p))
    dispute = sorted(hidden, key=lambda p: (-votes[p], surprise[p], p))

    def filled(must, order):
        return frozenset(islice(dict.fromkeys((*must, *order)), SCATTER))

    sparse = [filled((), worst), filled((), dispute)]
    for key in reference[:SEEDS]:
        delta = tuple(p for p in hidden if key["plaintext"][p[0]][p[1]] != text[p[0]][p[1]])
        if 0 < len(delta) <= SCATTER:
            sparse.append(filled(delta, worst))
    balanced = []
    groups = by_message(worst, len(model.hidden))
    for per_message in range(max(map(len, model.hidden), default=0)):
        for group in groups:
            if per_message < len(group):
                balanced.append(group[per_message])
        if len(balanced) >= SCATTER:
            break
    sparse.insert(2, filled((), balanced))
    runs = []
    for j, line in enumerate(model.hidden):
        if not line:
            continue
        end = max(0, len(line) - WINDOW)
        for start in sorted({*range(0, end, STRIDE), end}):
            runs.append(frozenset((j, i) for i in line[start:start+WINDOW]))
    runs.sort(key=lambda w: (sum(surprise[p] for p in sorted(w)) / len(w), sorted(w)))
    return list(dict.fromkeys([*sparse, *runs]))


def by_message(positions, count):
    groups = [[] for _ in range(count)]
    for j, i in positions:
        groups[j].append((j, i))
    return groups


def drive(case, root, original, folder, deadline, invoked):
    """Use only a scored certificate pool and the released puzzle packet."""
    scorer = Model(case)
    ranked = sorted(original, key=lambda r: (-r["S"], r["rank"]))
    seeds = ranked[:SEEDS]
    original_ids = {r["text_sha256"] for r in original}
    known_repair_ids = set()
    done = {}
    query_log = []
    accepted = []
    totals = Counter()
    state = dict(seeds=[r["text_sha256"] for r in seeds], original_texts=len(original),
                 status="EMPTY", finished_passes=0)

    def snapshot(status):
        state.update(status=status, accepted=accepted, queries=query_log, totals=dict(totals),
                     awake_seconds=awake()-invoked)
        write(folder / "repair.json", state)

    with (folder / "alternatives.jsonl").open("w", buffering=1) as stream:
        snapshot("BUILDING" if seeds else "EMPTY")
        if not seeds:
            return
        with Cadical300() as solver:
            model = ExactWindows(solver, case, root)
            state.update(cnf=model.formula.counts(), build_seconds=awake()-invoked)
            snapshot("RUNNING")
            current = [(row["witness"], row["S"], row["text_sha256"]) for row in seeds]
            references = [row["witness"] for row in ranked[:20]]
            while awake() < deadline:
                schedules = [windows(scorer, key["plaintext"], references) for key, _, _ in current]
                pass_improved = False
                for index in range(max(map(len, schedules))):
                    for seed_index, schedule in enumerate(schedules):
                        if index >= len(schedule) or awake() >= deadline:
                            continue
                        window = schedule[index]
                        key, score, digest = current[seed_index]
                        cache_key = (digest, window)
                        start = awake()
                        status = "cached"
                        best = None
                        count = 0
                        if cache_key in done:
                            best = done[cache_key]
                        else:
                            search = model.neighbors(key, window, min(QUERY_SECONDS, deadline-start), ALTERNATIVES)
                            while True:
                                try:
                                    other = next(search)
                                except StopIteration as result:
                                    status = result.value
                                    break
                                count += 1
                                text = other["plaintext"]
                                row = (other, scorer.score(text), text_hash(text))
                                if best is None or (row[1], row[2]) > (best[1], best[2]):
                                    best = row
                                if row[2] not in original_ids and row[2] not in known_repair_ids:
                                    known_repair_ids.add(row[2])
                                    old4 = scorer.score(text, 4)
                                    stream.write(json.dumps(dict(witness=other, S=row[1], old4=old4,
                                                                 text_sha256=row[2], seed_sha256=digest,
                                                                 awake_seconds=awake()-invoked,
                                                                 peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),
                                                            separators=(",", ":")) + "\n")
                                    totals["new_texts"] += 1
                                    totals["new_above_floor"] += old4 >= FLOOR
                            if status == "exhausted":
                                done[cache_key] = best
                        totals[status] += 1
                        totals["certified_neighbors"] += count
                        if best is not None and best[1] > score:
                            current[seed_index] = best
                            pass_improved = True
                            accepted.append(dict(seed=seed_index, before=digest,
                                                 after=best[2], before_S=score, after_S=best[1]))
                        query_log.append(dict(seed=seed_index, anchor=digest, window=len(window),
                                              status=status, alternatives=count,
                                              best_S=best[1] if best else None, anchor_S=score,
                                              elapsed=awake()-start))
                        snapshot("RUNNING")
                    if awake() >= deadline:
                        break
                else:
                    state["finished_passes"] += 1
                    if not pass_improved:
                        snapshot("NO_IMPROVEMENT")
                        return
            snapshot("LAYOUT_CAP")
