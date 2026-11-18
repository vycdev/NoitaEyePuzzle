"""Exact, assumption-scoped local repair of legal synthetic L1249 puzzle texts."""
from pathlib import Path
from random import Random
import sys

import cg1426_pool as engine
from lr1434_score import Model
from nm1399_run import physical
from sc1409_replay_io import parse, read, text_hash, write

RADII = (3, 6, 12)
CENTERS = 4
GROUPS = 8
WINDOW_SECONDS = 45
FILLINGS = 32
SEED_RANDOM = 1434


def key_phases(encoding, key):
    phases = [encoding.names.forward[i][glyph] for i, glyph in enumerate(key["q"])]
    for move, row in zip(encoding.moves, key["T"], strict=True):
        for new, previous in enumerate(row):
            phases.append(move.forward[(previous + 1) % encoding.n][new])
    return [lit for lit in phases if lit != engine.TRUE]


class Repair:
    def __init__(self, solver, case, root):
        pool, arguments, options, _, self.policy = engine.layout("adaptive", case, root)
        solver.configure({"seed": engine.SEED, **options})
        self.formula = engine.MeteredFormula(solver)
        self.encoding = pool(self.formula, case, root, *arguments)
        self.case = case
        self.solver = solver
        self.encoding.prepare("B")
        assert self.encoding.names is not None
        solver.set_phases(self.formula.phases)
        self.model = engine.ProjectedModel(engine.FixedValues(solver))
        self.positions = {}
        self.paths = []
        self.readers = case.readers
        by_edge = dict(self.encoding.letters)
        with self.formula.section("local_read_choices"):
            for path, crib, ciphertext in zip(self.encoding.paths, case.crib, case.ciphertext, strict=True):
                line, previous_at = [], {}
                for i, (edge, known, glyph) in enumerate(zip(path[1:], crib, ciphertext, strict=True)):
                    if edge not in by_edge:
                        if edge in self.encoding.known:
                            by_edge[edge] = {self.encoding.known[edge]: engine.TRUE}
                        else:
                            choices = {x: self.formula.fresh() for x in range(case.a)}
                            self.formula.exactly_one(list(choices.values()))
                            by_edge[edge] = choices
                    line.append((edge, by_edge[edge], previous_at.get(glyph), glyph))
                    previous_at[glyph] = i
                self.paths.append(line)
        for message, (line, crib) in enumerate(zip(self.paths, case.crib, strict=True)):
            for i, (edge, _, _, _) in enumerate(line):
                self.positions.setdefault(edge, []).append((message, i, crib[i] is None))
        self.cuts = 0
        self.models = 0

    def text(self):
        return [[next(x for x, lit in choices.items() if lit in self.model)
                 for _, choices, _, _ in line] for line in self.paths]

    def learn_paths(self, text, key, pushes, seed=False):
        """Constrain each glyph from its previous read (or reset) to its next reader.

        Given the chosen letters and intervening arcs, the last move must land
        at the current reader. These implications hold across every window.
        """
        names = [key["q"].index(glyph) for glyph in range(self.case.n)]
        before = self.cuts
        moves = self.encoding.moves
        readers = self.readers
        with self.formula.section("local_paths"):
            for path, line in zip(self.paths, text, strict=True):
                letter_lits = [step[1][x] for step, x in zip(path, line, strict=True)]
                for i, (_, _, last, glyph) in enumerate(path):
                    start = 0 if last is None else last
                    initial = names[glyph] if last is None else readers[line[last]]
                    target = readers[line[i]]
                    slot = initial
                    for j in range(start, i):
                        slot = pushes[line[j]][slot]
                    if (slot == target) != seed:
                        continue
                    support = {letter_lits[i]}
                    if last is None:
                        support.add(self.encoding.names.forward[initial][glyph])
                    if i == start:
                        # The reset must put the glyph at the current reader.
                        forced = self.encoding.names.forward[target].get(glyph, engine.FALSE)
                    else:
                        slot = initial
                        for j in range(start, i - 1):
                            letter = line[j]
                            following = pushes[letter][slot]
                            support.add(letter_lits[j])
                            support.add(moves[letter].forward[slot][following])
                            slot = following
                        support.add(letter_lits[i - 1])
                        forced = moves[line[i - 1]].forward[slot].get(target, engine.FALSE)
                    if forced not in support and forced != engine.TRUE:
                        self.formula.add(forced, *(-lit for lit in sorted(support)))
                        self.cuts += 1
        return self.cuts - before

    def fill(self, key, opened, deadline, cap, on_start, on_best, model):
        """Enumerate distinct window texts, excluding the already scored incumbent."""
        base = key["plaintext"]
        choices = {}
        for line, text in zip(self.paths, base, strict=True):
            for (edge, options, _, _), letter in zip(line, text, strict=True):
                choices[edge] = options[letter]

        # A shared ciphertext-prefix emission changes all of its occurrences.
        # Keep it fixed if any occurrence is outside the window or is supplied.
        allowed = {edge for edge, positions in self.positions.items()
                   if all(hidden and (message, i) in opened for message, i, hidden in positions)}
        released = sorted([message, i] for edge in allowed
                          for message, i, _ in self.positions[edge])
        on_start(released)
        if not allowed:
            return key, dict(stop="EMPTY", fillings=0, sat_models=0, path_cuts=0)
        guard = self.formula.fresh()
        fixed = sorted({lit for edge, lit in choices.items()
                        if edge not in allowed and lit != engine.TRUE})
        self.solver.set_phases(key_phases(self.encoding, key) +
                               sorted({lit for lit in choices.values() if lit != engine.TRUE}))
        # Stable traversal of the path creates the same blocking literal list on replay.
        free = [(line, i) for line, path in enumerate(self.paths)
                for i, (edge, _, _, _) in enumerate(path) if edge in allowed]
        self.block(guard, free, base)
        seen = {text_hash(base)}
        models, cuts = self.models, self.cuts
        best, best_score = key, model.score(base)
        alternate_score = None
        stop = "WINDOW_TIME"
        while awake() < deadline:
            delta = self.step(fixed, guard, free, seen)
            if delta is False:
                stop = "EXHAUSTED"
                break
            if delta is None:
                continue
            score = model.score(delta["plaintext"])
            alternate_score = score if alternate_score is None else max(alternate_score, score)
            if score > best_score:
                best, best_score = delta, score
                on_best(best, best_score)
            if len(seen) - 1 >= cap:
                stop = "FILLING_LIMIT"
                break
        self.formula.add(-guard)
        return best, dict(stop=stop, fillings=len(seen)-1, sat_models=self.models-models,
                          path_cuts=self.cuts-cuts, best_alternate_S=alternate_score)

    def block(self, guard, free, text):
        lits = {self.paths[m][i][1][text[m][i]] for m, i in free}
        self.formula.add(-guard, *(-lit for lit in sorted(lits)))

    def step(self, fixed, guard, free, seen):
        self.solver.conf_budget(240)
        self.solver.dec_budget(max(12_000, 2 * self.formula.variables))
        result = self.solver.solve_limited(assumptions=[guard, *fixed])
        if result is not True:
            return result
        self.models += 1
        key, pushes = self.encoding.candidate(self.model)
        text = self.text()
        if self.learn_paths(text, key, pushes):
            return None
        physical(self.case.packet(), key, text, self.case.names, self.case.moves)
        key["plaintext"] = text
        digest = text_hash(text)
        assert digest not in seen
        seen.add(digest)
        self.block(guard, free, text)
        return key


def awake():
    return engine.awake()


def repair(case, root, incumbent, mode, deadline, output=None, full_width=False):
    model = Model(case)
    physical(case.packet(), incumbent, incumbent["plaintext"], case.names, case.moves)
    initial = incumbent
    windows, accepted = [], []
    score = model.score(initial["plaintext"])
    status = "BUILD"
    active = None
    rng = Random(SEED_RANDOM)
    started = awake()
    last_rss = engine.peak_rss()

    def snapshot():
        row = dict(status=status, method=mode, start_sha256=text_hash(initial["plaintext"]),
                   start_S=model.score(initial["plaintext"]), final_S=score, witness=incumbent,
                   elapsed=awake()-started, witness_peak_bytes=last_rss, windows=windows,
                   active=active, accepted=accepted)
        if output is not None:
            write(output, row)
        return row

    snapshot()
    with engine.Cadical300() as solver:
        search = Repair(solver, case, root)
        q = incumbent["q"]
        pushes = [[row.index((previous - 1) % case.n) for previous in range(case.n)]
                  for row in incumbent["T"]]
        assert len(q) == case.n
        search.learn_paths(incumbent["plaintext"], incumbent, pushes, seed=True)
        status = "RUNNING"
        sweep = 0
        while awake() < deadline:
            changed = False
            sweep += 1
            for radius in ((0,) if full_width else RADII):
                ranked = model.surprise_order(incumbent["plaintext"])
                if mode == "RANDOM":
                    rng.shuffle(ranked)
                groups = [ranked] if full_width else [ranked[start:start+CENTERS]
                            for start in range(0, min(len(ranked), CENTERS*GROUPS), CENTERS)]
                for index, centers in enumerate(groups, 1):
                    if awake() >= deadline:
                        break
                    opened = {(msg, i) for msg, pos in centers for i in model.hidden[msg]
                              if abs(i - pos) <= radius}
                    active = dict(sweep=sweep, radius=radius, group=index,
                                  centers=centers, requested=len(opened),
                                  start_S=score, start_sha256=text_hash(incumbent["plaintext"]),
                                  start_elapsed=awake()-started, interim_improvements=0)

                    def on_start(released):
                        active["released"] = released
                        snapshot()

                    def on_best(best, best_score):
                        active.update(interim_improvements=active["interim_improvements"]+1,
                                      best_S=best_score, best_witness=best,
                                      best_witness_peak_bytes=engine.peak_rss())
                        snapshot()

                    best, summary = search.fill(incumbent, opened, min(deadline, awake()+WINDOW_SECONDS),
                                                FILLINGS, on_start, on_best, model)
                    active.pop("best_witness", None)
                    active.update(summary, end_elapsed=awake()-started,
                                  final_S=model.score(best["plaintext"]))
                    if best is not incumbent:
                        changed = True
                        incumbent, score = best, active["final_S"]
                        last_rss = active["best_witness_peak_bytes"]
                        accepted.append(dict(window=len(windows)+1, witness=best, S=score,
                                             witness_peak_bytes=last_rss))
                        active["accepted"] = True
                    windows.append(active)
                    active = None
                    snapshot()
                if awake() >= deadline:
                    break
            if full_width or not changed:
                status = "CASE_TIME" if awake() >= deadline else "NO_IMPROVEMENT"
                break
        if status == "RUNNING":
            status = "CASE_TIME"
    return snapshot()


def main():
    packet, root, seed, method, output, deadline = sys.argv[1:]
    repair(parse(packet), read(root), read(seed)["witness"], method,
           float(deadline), Path(output))


if __name__ == "__main__":
    main()
