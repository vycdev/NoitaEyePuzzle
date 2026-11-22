"""Step 1603 ending search with guarded reader clauses at two timings."""

from pathlib import Path
import sys

import pf1474_select as c1
from cg1426_pool import ProjectedModel, peak_rss
from cl1466_engine import LayoutCase
from earlycopyletters1640_rules import CopyRules, at
from lg1603_worker import Cadical300, FixedValues, K, Model, initialize, replay, restrict
from lg1603_worker import solve, text_hash, text_id, transfer
from fm1577_common import awake, read, write
from sc1409_replay_sat import FALSE


class ReaderClauses:
    def __init__(self, pool, rules, enabled):
        self.pool = pool
        with pool.formula.section("copy_guards"):
            self.guards = {guard: pool.formula.fresh() for guard in rules.guards}
        self.assumptions = [lit if guard in enabled else -lit for guard, lit in self.guards.items()]
        self.choices = {
            cell: pool.letters[pool.paths[cell[0]][cell[1]+1]]
            for rule in (*rules.ties, *rules.projected) for cell in (rule.left, rule.right)
        }

    def install(self, rule):
        left, right = self.choices[rule.left], self.choices[rule.right]
        guard = [-self.guards[name] for name in sorted(rule.guards)]
        before = self.pool.formula.clauses
        if rule.equal:
            for x in sorted(left.keys() | right.keys()):
                lvalue, rvalue = left.get(x, FALSE), right.get(x, FALSE)
                if lvalue != rvalue:
                    self.pool.formula.add(*guard, -lvalue, rvalue)
                    self.pool.formula.add(*guard, lvalue, -rvalue)
        else:
            for x in sorted(left.keys() & right.keys()):
                self.pool.formula.add(*guard, -left[x], -right[x])
        return self.pool.formula.clauses - before

    def violations(self, rules, values):
        letters = {}
        for rule in rules:
            for cell in (rule.left, rule.right):
                if cell not in letters:
                    letters[cell] = next(x for x, lit in self.choices[cell].items() if lit in values)
        return [rule for rule in rules if not rule.holds(letters.__getitem__)]


def key_stream(packet, case, rules, arm, metrics, stop=None, projection="text",
               enabled=None, heartbeat=lambda: None):
    assert projection in ("key", "text") and arm in ("lazy", "early")
    began = awake()
    enabled = set(rules.guards) if enabled is None else set(enabled)
    terminals = [rule for rule in rules.projected if rule.guards <= enabled]
    ties = [rule for rule in rules.ties if rule.guards <= enabled]
    metrics.update(complete_sat_assignments=0, terminal_rejections=0,
                   terminal_installed=0, terminal_clauses=0, refinements=0, tie_clauses=0)
    with Cadical300() as solver:
        pool = initialize(solver, case)
        if pool.names is None:
            metrics["build_seconds"] = awake()-began
            return "UNSAT"
        reader = ReaderClauses(pool, rules, enabled)
        with pool.formula.section("direct_source_ties"):
            metrics["tie_clauses"] = sum(reader.install(rule) for rule in rules.ties)
        installed = set()

        def install(items):
            with pool.formula.section("terminal_projection"):
                for rule in items:
                    metrics["terminal_clauses"] += reader.install(rule)
                    installed.add(rule)
            metrics["terminal_installed"] = len(installed)

        if arm == "early":
            install(rules.projected)
        pool.register_bits()
        values = ProjectedModel(FixedValues(solver))
        metrics["build_seconds"] = awake()-began
        metrics["initial_cnf"] = pool.formula.counts()
        heartbeat()
        while stop is None or awake() < stop-.55:
            found = solve(solver, pool, reader.assumptions, stop)
            metrics["sat"] = solver.accum_stats()
            heartbeat()
            if found is False:
                return "UNSAT"
            if found is not True:
                continue
            metrics["complete_sat_assignments"] += 1
            # A complete SAT assignment has a reader at every emission.
            # Some deferred deck transitions can still disagree with it.
            wrong = reader.violations(terminals, values)
            if wrong:
                assert arm == "lazy" and not installed.intersection(wrong)
                metrics["terminal_rejections"] += 1
                install(wrong)
                continue
            key = pool.check(values)
            metrics["refinements"] = len(pool.rounds)
            if key is None:
                continue
            assert replay(packet, key, "W4") == len(case.ciphertext)
            assert all(rule.holds(at(key["plaintext"])) for rule in (*ties, *terminals))
            yield key
            if projection == "key":
                pool.formula.add(*(-lit for lit in transfer(pool, key)))
            else:
                pool.block_text(key["plaintext"])
                assert not any(pool.blocked.values())
        return "TIME_CAP"


def search(packet_path, copy_path, output, launched, stop, language, arm):
    packet = read(packet_path)
    case = LayoutCase(**(packet | {field: dict(packet[field]) for field in ("moves", "names")}))
    case.lm, case.source_model = c1.paths(language)
    rules = CopyRules(case.ciphertext, read(copy_path))
    model = Model(case)
    entries, counts, selected = [], 0, None
    first, rule, last = None, "abstain", 0
    metrics = {}
    summary = {k: v for k, v in rules.summary(case.crib).items() if k != "useful"}

    def publish(status):
        nonlocal last
        last = awake()
        write(output, dict(status=status, arm=arm, elapsed_seconds=last-launched,
                           first_seconds=first, endings_found=counts, counters=metrics,
                           relations=summary, exhausted=status == "UNSAT", rule=rule,
                           certificate=selected["witness"] if selected is not None else None,
                           witness=entries[0]["witness"] if entries else None,
                           pool=[{k: v for k, v in row.items() if k not in ("flat", "witness")}
                                 for row in entries], peak_rss_bytes=peak_rss()))

    def heartbeat():
        if awake() - last >= 5:
            publish("RUNNING")

    publish("RUNNING")
    stream = key_stream(packet, case, rules, arm, metrics, stop=stop, heartbeat=heartbeat)
    try:
        while True:
            try:
                key = next(stream)
            except StopIteration as done:
                publish(done.value)
                return
            counts += 1
            if first is None:
                first = awake()-launched
            text = key["plaintext"]
            entries.append(dict(rank=counts, flat=text_id(text), witness=key,
                                text_sha256=text_hash(text), old4=model.score(text, 4),
                                S=model.score(text)))
            entries.sort(key=lambda row: (-row["S"], row["flat"]))
            del entries[K:]
            for rank, row in enumerate(entries, 1):
                row["rank"] = rank
            pool = c1.Pool(packet_path, case, entries, {})
            selected, rule = c1.choose_c1(pool, c1.ranked(pool))
            publish("C1_PICK" if selected is not None else "RUNNING")
            if selected is not None:
                return
    finally:
        stream.close()


if __name__ == "__main__":
    from ctypes import CDLL

    CDLL(None).pthread_set_qos_class_self_np(9, 0)
    packet, copies, output, assets, language, arm, launched, stop = sys.argv[1:]
    packet, copies, output, assets = map(Path, (packet, copies, output, assets))
    c1.ASSETS = assets
    restrict([packet, copies, output, output.with_suffix(".json.tmp"), Path(c1.GUARDS),
              *map(Path, c1.paths(language))])
    search(packet, copies, output, float(launched), float(stop), language, arm)
