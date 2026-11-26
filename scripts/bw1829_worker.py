"""Observe and restore the frozen W4 puzzle reader inside the footprint guard."""

from collections import defaultdict
from contextlib import ExitStack
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from time import process_time
from unittest.mock import patch

from ft1578_runtime import GIB, ROOT, read, write
from bw1829_prepare import WORK, fixed_rows


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode()).hexdigest()


class Journal:
    """Portable proposals, proved conflicts and suffix explanations for one case."""

    def __init__(self, path, sample, case, parent):
        self.path, self.sample, self.case, self.parent = path, sample, case, parent
        self.packet = read(case)
        self.state = read(path) or dict(rows=[], proofs={}, suffix={}, candidate=None, fallback=None)
        self.saved_proofs = dict(self.state["proofs"])
        self.saved_suffix = {scope: tuple(items) for scope, items in self.state["suffix"].items()}
        self.suffix_ids = {scope: {digest(item) for item in items}
                           for scope, items in self.state["suffix"].items()}
        self.sat = 0
        self.replayed = 0
        self.last = -10
        self.dirty = False

    def publish(self, force=False):
        if os.getppid() != self.parent:
            raise InterruptedError("Puzzle controller exited")
        now = process_time()
        if not force and now - self.last < 3:
            return
        if self.dirty:
            write(self.path, self.state)
            self.dirty = False
        write(self.sample, dict(cpu_seconds=now, rows_fixed=len(self.state["rows"]),
                                conflicts_learned=len(self.state["proofs"]) + sum(map(len, self.suffix_ids.values())),
                                sat_conflicts=self.sat, replayed_suffix_explanations=self.replayed,
                                best_supplied_hits=(self.state["candidate"] or {}).get("hits"),
                                phase=(self.state["fallback"] or {}).get("phase", "repair")))
        self.last = now

    def proposal(self, key):
        from sx1825_loop import supplied_hits

        candidate = self.state["candidate"]
        key = {name: key[name] for name in ("q", "T")}
        if candidate and candidate["key"] == key:
            return
        score = supplied_hits(self.packet, key)
        if candidate is None or score > candidate["hits"]:
            self.state["candidate"] = dict(key=key, hits=score)
            self.dirty = True

    def proof(self, token, method):
        if token not in self.state["proofs"]:
            self.state["proofs"][token] = method
            self.dirty = True

    def explanation(self, pool, scope, key, pushes, path, index, text, glyph):
        previous = next((j for j in range(index - 1, -1, -1) if path[j + 1][-1] == glyph), None)
        start = 0 if previous is None else previous
        slot = key["q"].index(glyph) if previous is None else pool.readers[text[previous]]
        reset = slot if previous is None else None
        arcs = []
        for x in text[start:index]:
            following = pushes[x][slot]
            arcs.append([x, slot, following])
            slot = following
        record = [pool.paths.index(path), index, reset, arcs]
        token = digest(record)
        seen = self.suffix_ids.setdefault(scope, set())
        if token not in seen:
            seen.add(token)
            self.state["suffix"].setdefault(scope, []).append(record)
            self.dirty = True

    @staticmethod
    def restore(pool, record):
        message, index, reset, arcs = record
        path = pool.paths[message]
        glyph = path[index + 1][-1]
        q = list(range(pool.n))
        if reset is not None:
            q[glyph], q[reset] = q[reset], q[glyph]
        pushes = defaultdict(dict)
        for x, slot, following in arcs:
            previous = pushes[x].setdefault(slot, following)
            assert previous == following
        text = [None] * (index - len(arcs)) + [x for x, _, _ in arcs]
        pool.extend(path, index + 1)
        pool.explain({"q": q}, pushes, path, index, text, glyph)


def run(config):
    import fm1577_worker
    import sp1710_search as inherited
    import wr1784_repair as repair
    import wr1784_rule as rule
    import wr1784_worker as reader
    import wt1694_solver

    parent = config["parent"]
    assert os.getppid() == parent
    assets = ROOT / config["assets"]
    if config.get("phase") == "root":
        with patch.multiple(rule, WORK=WORK, ASSETS=assets, SOUND_ROOT=assets / "sound-root.dylib"):
            return reader.main(str(5 * GIB), "root", ROOT / config["packet"], ROOT / config["root"])
    paths = {name: ROOT / config[name]
             for name in ("packet", "root", "first", "inputs", "output", "journal", "sample")}
    journal = Journal(paths["journal"], paths["sample"], paths["packet"], parent)
    if not journal.state["rows"]:
        journal.state["rows"] = fixed_rows(journal.packet, read(paths["root"]))
        journal.dirty = True
    resume = journal.state["fallback"]
    fallback_end = None
    original_search = inherited.search
    repair_search = repair.search
    original_plan = repair.plan
    original_init = inherited.PrefixReplay.__init__
    original_test = inherited.PrefixReplay.test
    original_query = inherited.RepairPuzzle.query_rows
    original_cores = inherited.initial_cores
    file_reads = fm1577_worker.limit_reads
    search_reads = wt1694_solver.limit_search_reads
    extra = [x for p in (paths["journal"], paths["sample"])
             for x in (p, p.with_suffix(p.suffix + ".tmp"))]

    def plan(puzzle, first, menus):
        journal.proposal(puzzle.guess)
        answer = original_plan(puzzle, first, menus)
        fixed = sorted(set(journal.state["rows"]) | {x for x, _ in answer[0]})
        if fixed != journal.state["rows"]:
            journal.state["rows"] = fixed
            journal.dirty = True
        journal.publish(True)
        return answer

    def route_cores(puzzle):
        cores = original_cores(puzzle)
        for core in cores:
            token = digest(["route", sorted(core), [puzzle.guess["T"][x] for x in sorted(core)]])
            journal.proof(token, "certified prefix/hidden route core")
        journal.publish()
        return cores

    def query(puzzle, active, end, timer):
        token = digest(["query", sorted(active), [puzzle.guess["T"][x] for x in sorted(active)]])
        known = journal.saved_proofs.get(token)
        if known is not None:
            return "UNSAT", None, active, known
        verdict, key, actual, method = original_query(puzzle, active, end, timer)
        if verdict == "UNSAT":
            journal.proof(token, method)
        elif key:
            journal.proposal(key)
        journal.publish(True)
        return verdict, key, actual, method

    def initialize(replay, solver, case, root, guess, *, match=False):
        original_init(replay, solver, case, root, guess, match=match)
        replay.resume_scope = digest([match, root["root_domains"]])
        replay.restored = False

    def test(replay, active, end, timer, *, snapshot=lambda: None):
        pool = replay.pool
        scope = replay.resume_scope
        if pool.names is None:
            return original_test(replay, active, end, timer, snapshot=snapshot)
        if fallback_end is not None and end == fallback_end and not active:
            journal.state["fallback"]["phase"] = "unrestricted"
            journal.dirty = True
            journal.publish(True)
        if not replay.restored:
            for record in journal.saved_suffix.get(scope, ()):
                journal.restore(pool, record)
                journal.replayed += 1
                journal.publish()
            replay.restored = True
            # A saved candidate changes decision phases only, never the scope.
            if config["slice"] > 1 and journal.state["candidate"]:
                from wt1694_solver import key_phases

                replay.solver.set_phases(key_phases(pool, journal.state["candidate"]["key"]))
        initial_conflicts = replay.solver.accum_stats()["conflicts"]
        prior_sat = journal.sat
        trace, explain = pool.trace, pool.explain

        def candidate(key, pushes, values):
            journal.proposal(key)
            return trace(key, pushes, values)

        def learned(key, pushes, path, index, text, glyph):
            count = explain(key, pushes, path, index, text, glyph)
            journal.explanation(pool, scope, key, pushes, path, index, text, glyph)
            return count

        def heartbeat():
            journal.sat = prior_sat + replay.solver.accum_stats()["conflicts"] - initial_conflicts
            journal.publish()
            snapshot()

        with patch.multiple(pool, trace=candidate, explain=learned):
            result = original_test(replay, active, end, timer, snapshot=heartbeat)
        heartbeat()
        journal.publish(True)
        return result

    def fallback(case, root, first, mode, end, timer, output, native):
        nonlocal fallback_end
        fallback_end = end
        journal.state["fallback"] = dict(phase=(resume or {}).get("phase", "fallback"), guess=first["guess"])
        journal.dirty = True
        journal.publish(True)
        with ExitStack() as stack:
            if resume and resume["phase"] == "unrestricted":
                # The frozen fallback already reached its unrestricted query.
                stack.enter_context(patch.multiple(inherited, SHUFFLE_RADIUS_SECONDS=0,
                                                   SHUFFLE_RANKED_SECONDS=0))
            return original_search(case, root, first, mode, end, timer, output, native)

    def search(case, root, first, manifest, end, timer, output, native):
        if resume:
            return fallback(case, root, first | {"guess": resume["guess"]}, "shuffle", end, timer,
                            output.with_suffix(".fallback.json"), native)
        return repair_search(case, root, first, manifest, end, timer, output, native)

    from contextlib import nullcontext
    import lw1780_layout
    import nj1606_common

    # The archived production entry validates full-size packets. The tiny
    # control uses the same proof and replay with its own message dimensions.
    tiny = config.get("toy")
    dimensions = (patch.object(nj1606_common, "LENGTHS", tuple(map(len, journal.packet["ciphertext"])))
                  if tiny else nullcontext())
    check = patch.object(lw1780_layout, "check_packet", lambda packet: None) if tiny else nullcontext()
    with (dimensions, check, patch.multiple(rule, WORK=paths["output"].parent, ASSETS=assets,
                         SOUND_ROOT=assets / "sound-root.dylib"),
          patch.object(inherited.PrefixReplay, "__init__", initialize),
          patch.object(inherited.PrefixReplay, "test", test),
          patch.object(inherited.RepairPuzzle, "query_rows", query),
          patch.multiple(inherited, initial_cores=route_cores, search=fallback),
          patch.multiple(repair, plan=plan, search=search, initial_cores=route_cores),
          patch.object(wt1694_solver, "limit_search_reads", lambda items: search_reads([*items, *extra])),
          patch.object(fm1577_worker, "limit_reads", lambda items: file_reads([*items, *extra]))):
        journal.publish(True)
        reader.main(str(5 * GIB), "reader", paths["packet"], paths["root"], paths["first"],
                    paths["inputs"], paths["output"], str(config["deadline"]), str(parent))
        journal.publish(True)


def main():
    action, config_name, *args = sys.argv[1:]
    config = read(config_name)
    if action == "launch":
        (seconds,) = args
        guard = ROOT / config["assets"] / "footprint-2400"
        os.execv(guard, [str(guard), str(5 * GIB), seconds, sys.executable, "-B",
                         __file__, "work", config_name])
    if action != "work":
        raise ValueError(action)
    run(config)


if __name__ == "__main__":
    main()
