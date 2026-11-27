"""Run the frozen synthetic most-constrained-first reader, two workers at a time."""

import json
import subprocess
import sys

from cd1917_intake import ROOT, audit, awake, pin, read, write
from lf1927_inputs import policy_for, same_bytes
from lf1927_run import grade
from lw1929_freeze import ARMS, CAPS, DRAWS, ENGINE, RUNGS, cipher_ties, tie_grade
from lw1929_intake import ENGLISH, OUT, PLANTS, PRIOR, WORK, begin, checkpoint, local_env, materials


STAT_FIELDS = (
    "status", "keys", "nodes", "letter_trials", "solver_cpu_seconds", "awake_seconds",
    "max_reads", "unique_reads", "max_read_clock", "peak_bound_slots", "witness_bound_slots",
    "static_routes", "max_static_routes_matched", "forward_sweeps", "global_states",
    "domain_rejects", "tie_merges_beyond_trie", "first_arc_at_177_reads",
)


class Campaign:
    def __init__(self):
        self.freeze = read(OUT / "FREEZE.json")
        pushed = read(OUT / "FREEZE_PUSHED.json")
        assert pushed["status"] == "ON_ORIGIN_MAIN" and pushed["protocol"] == pin(OUT / "FREEZE.json")
        for spec in (self.freeze["source"], self.freeze["include"], self.freeze["binary"],
                     self.freeze["ties"], *self.freeze["code"]):
            same_bytes(pin(ROOT / spec["path"]), spec)
        self.clock = read(OUT / "START.json")
        self.intake_cpu = sum(row["stats"]["solver_cpu_seconds"]
                              for row in read(OUT / "STAGE0.json")["attempts"].values())
        self.toy_cpu = read(OUT / "TOYS.json")["cpu_seconds"]
        self.attempts_dir = WORK / "runs"
        self.attempts_dir.mkdir(exist_ok=True)
        self.deadline = None

    def cpu(self):
        return self.intake_cpu + self.toy_cpu + sum(
            read(path)["solver_cpu_seconds"] for path in self.attempts_dir.glob("*/search.json")
        )

    def spec(self, case, draw, rung, arm, kind, mode, cap):
        return (case, draw, rung, arm, kind, mode, cap)

    def batch(self, specs):
        assert len(specs) <= 2
        work = []
        try:
            pending = 0
            measured = self.cpu()
            for case, draw, rung, arm, kind, mode, cap in specs:
                evidence = self.freeze["wires"][f"{case}_{draw}_all_{rung}"]["files"][kind][arm]
                wire = ROOT / evidence["path"]
                same_bytes(pin(wire), evidence)
                label = f"{case}_{draw}_{rung}_{arm}_{kind}_{mode}_{cap}"
                out = self.attempts_dir / label
                out.mkdir(exist_ok=True)
                result, keys = out / "search.json", out / "keys.jsonl"
                child = None
                if not result.exists():
                    if awake() >= self.deadline:
                        raise TimeoutError(f"Awake limit before {label}")
                    if measured + pending + cap > self.clock["solver_cpu_limit"]:
                        raise TimeoutError(f"Solver CPU allowance before {label}")
                    pending += cap
                    command = [str(ENGINE), mode, str(wire), str(keys), str(result),
                               str(cap), "0", repr(self.deadline), str(out / "unused.json")]
                    with (out / "native.log").open("w") as log:
                        child = subprocess.Popen(command, cwd=ROOT, stdout=log, stderr=log)
                work.append((child, result, keys, evidence, cap, label))
            attempts = []
            for child, result, keys, evidence, cap, label in work:
                if child is not None and child.wait(timeout=max(1, self.deadline - awake() + 2)):
                    raise RuntimeError(f"Native exit {child.returncode} in {label}")
                stats = read(result)
                witnesses = [json.loads(line) for line in keys.read_text().splitlines()]
                assert len(witnesses) == stats["keys"]
                assert stats["solver_cpu_seconds"] <= cap + 0.25
                if stats["status"] == "CAPPED" and stats["solver_cpu_seconds"] < cap - 0.25:
                    raise TimeoutError(f"Native hard awake limit in {label}")
                attempt = {field: stats[field] for field in STAT_FIELDS}
                attempt.update(cpu_cap=cap, wire=evidence, native=pin(result), witnesses=pin(keys))
                print(label, stats["status"], stats["max_reads"], stats["nodes"],
                      round(stats["solver_cpu_seconds"], 4), flush=True)
                attempts.append((attempt, witnesses))
            return attempts
        finally:
            for child, *_ in work:
                if child is not None and child.poll() is None:
                    child.terminate()
                    try:
                        child.wait(timeout=2)
                    except subprocess.TimeoutExpired:
                        child.kill()
                        child.wait()

    def grade_key(self, case, draw, rung, arm, key):
        packet, _, truth = materials(case)
        archived = read(PRIOR / "FREEZE.json")
        selected = set(map(tuple, archived["placement"][case]["cell_order"][draw][:rung]))
        packet["crib"] = [[x if (b, t) in selected else None for t, x in enumerate(row)]
                          for b, row in enumerate(packet["crib"])]
        if arm == "GT":
            _, opening, proposed = cipher_ties(packet["ciphertext"])
            assert not tie_grade(opening + proposed, key["plaintext"])["wrong"]
        return grade(packet, truth, policy_for(packet, truth, "all"), key)

    @staticmethod
    def identity(key):
        return tuple(key["q"]), tuple(map(tuple, key["T"]))

    def ambiguity(self, row, first, result):
        stats, keys = result
        case, draw, rung, arm = (row[k] for k in ("deck", "draw", "rung", "arm"))
        alternatives = []
        for key in keys:
            scoring = self.grade_key(case, draw, rung, arm, key)
            if self.identity(first) != self.identity(key):
                differences = sum(x != y for a, b in zip(first["plaintext"], key["plaintext"], strict=True)
                                  for x, y in zip(a, b, strict=True))
                alternatives.append(dict(plaintext_differences_vs_first=differences, grade=scoring))
        unbound = [p for p, g in enumerate(first["q_partial"]) if g < 0]
        if len(unbound) >= 2 and not alternatives:
            key = first | {"q": first["q"][:]}
            p, q = unbound[:2]
            key["q"][p], key["q"][q] = key["q"][q], key["q"][p]
            scoring = self.grade_key(case, draw, rung, arm, key)
            alternatives.append(dict(plaintext_differences_vs_first=0, unused_slots_swap=[p, q],
                                     grade=scoring))
        state = "DISTINCT_KEY" if alternatives else "UNRESOLVED" if stats["status"] == "CAPPED" else "UNIQUE"
        if state == "UNIQUE":
            assert len(keys) == 1 and self.identity(keys[0]) == self.identity(first)
        return dict(status=state, attempt=stats, alternatives=alternatives)

    def cases(self, case, draw, rung, arms, caps, *, english=False):
        rows = {arm: dict(deck=case, draw=draw, rung=rung, arm=arm, attempts=[]) for arm in arms}
        first = {}
        todo = list(arms)
        for cap in caps:
            specs = [self.spec(case, draw, rung, arm, "plant", "first", cap) for arm in todo]
            next_arms = []
            for arm, (attempt, keys) in zip(todo, self.batch(specs), strict=True):
                row = rows[arm]
                row["attempts"].append(attempt)
                if keys:
                    key, = keys
                    first[arm] = key
                    row["grade"] = self.grade_key(case, draw, rung, arm, key)
                    row["status"] = row["grade"]["status"]
                else:
                    assert attempt["status"] in {"KEYLESS", "CAPPED"}
                    row["status"] = attempt["status"]
                    if row["status"] == "CAPPED":
                        next_arms.append(arm)
            todo = next_arms
            if not todo:
                break
        second = [arm for arm in arms if rung <= 160 and arm in first]
        specs = [self.spec(case, draw, rung, arm, "plant", "two", rows[arm]["attempts"][-1]["cpu_cap"])
                 for arm in second]
        for arm, result in zip(second, self.batch(specs), strict=True):
            rows[arm]["ambiguity"] = self.ambiguity(rows[arm], first[arm], result)
        controls = [arm for arm in arms if rows[arm]["status"] == "READ" or english]
        specs = [self.spec(case, draw, rung, arm, "shuffle", "first", 300) for arm in controls]
        for arm, (stats, keys) in zip(controls, self.batch(specs), strict=True):
            frozen = self.freeze["wires"][f"{case}_{draw}_all_{rung}"]
            if keys:
                key, = keys
                self.audit_shuffle(case, draw, rung, arm, key)
            rows[arm]["shuffle"] = dict(attempt=stats, changed=frozen["changed"],
                                        passed=stats["status"] in {"KEYLESS", "CAPPED"} and not keys)
        for arm, row in rows.items():
            row["qualified"] = row["status"] == "READ" and row["shuffle"]["passed"]
            where = WORK / "cases" / f"{case}_{draw}_{rung}_{arm}.json"
            where.parent.mkdir(exist_ok=True)
            write(where, row)
        return list(rows.values())

    def audit_shuffle(self, case, draw, rung, arm, key):
        data, _, truth = materials(case)
        source = read(PRIOR / "FREEZE.json")
        chosen = list(map(tuple, source["placement"][case]["cell_order"][draw][:rung]))
        from lf1927_inputs import reduce_crib, shuffle
        evidence = self.freeze["wires"][f"{case}_{draw}_all_{rung}"]
        control, changed = shuffle(reduce_crib(data, chosen), evidence["seed"])
        assert changed == evidence["changed"] and audit(control, key)["messages"] == 9
        assert all(support == sorted(p for p, q in enumerate(key["T"][x]) if p != q)
                   for x, (_, support) in enumerate(policy_for(data, truth, "all")))
        if arm == "GT":
            _, opening, proposed = cipher_ties(control["ciphertext"])
            assert not tie_grade(opening + proposed, key["plaintext"])["wrong"]

    def pilot(self):
        self.deadline = begin("STAGE2")
        cases = self.cases(PLANTS[0], "R1", 360, ARMS, CAPS)
        cases += self.cases(PLANTS[0], "R1", 240, ARMS, CAPS)
        previous = read(PRIOR / "STAGE2.json")
        old = next(x for x in previous["cases"] if x["case"].endswith("_240"))["attempts"][-1]
        assert old["max_reads"] <= 59
        old_arc_limit = old["nodes"]
        read_open = [row["arm"] for row in cases if row["rung"] == 240 and row["status"] == "READ"]
        progress_open = [
            row["arm"] for row in cases if row["rung"] == 240 and
            any(x["first_arc_at_177_reads"] is not None and x["first_arc_at_177_reads"] <= old_arc_limit
                for x in row["attempts"])
        ]
        if not read_open and not progress_open:
            cases += self.cases(PLANTS[1], "R1", 240, ("GT",), CAPS[-1:])
        checkpoint("STAGE2", status="OPEN" if read_open or progress_open else "CLOSED_AT_240",
                   read_open=read_open, progress_open=progress_open, historical_comparison=old,
                   cases=cases, cumulative_solver_cpu_seconds=self.cpu())

    def ladder(self):
        self.deadline = begin("STAGE3")
        pilot = read(OUT / "STAGE2.json")
        if pilot["status"] != "OPEN":
            checkpoint("STAGE3", status="PILOT_GATE_CLOSED", cases=[],
                       cumulative_solver_cpu_seconds=self.cpu())
            return
        prev = {(row["deck"], row["draw"], row["rung"], row["arm"]): row for row in pilot["cases"]}
        cases = []
        for draw in DRAWS:
            for case in PLANTS:
                consecutive = {arm: 0 for arm in ARMS}
                for rung in RUNGS:
                    arms = [arm for arm in ARMS if consecutive[arm] < 2]
                    if not arms:
                        break
                    existing = [prev[(case, draw, rung, arm)] for arm in arms
                                if (case, draw, rung, arm) in prev]
                    new = [arm for arm in arms if (case, draw, rung, arm) not in prev]
                    result = existing + self.cases(case, draw, rung, new, CAPS[-1:])
                    cases += result
                    for row in result:
                        arm = row["arm"]
                        consecutive[arm] = consecutive[arm] + 1 if row["status"] == "CAPPED" else 0
                    checkpoint("STAGE3_PROGRESS", status="RUNNING", cases=cases,
                               cumulative_solver_cpu_seconds=self.cpu())
        checkpoint("STAGE3", status="COMPLETE", cases=cases, cumulative_solver_cpu_seconds=self.cpu())

    def readout(self):
        self.deadline = begin("STAGE4")
        pilot = read(OUT / "STAGE2.json")["cases"]
        ladder = read(OUT / "STAGE3.json")["cases"]
        unique = {(row["deck"], row["draw"], row["rung"], row["arm"]): row for row in pilot + ladder}
        low = [row for row in unique.values() if row["status"] == "READ" and row["rung"] <= 100]
        english = []
        if low:
            target = min(low, key=lambda row: (row["rung"], not row["qualified"], row["arm"]))
            english = self.cases(ENGLISH, "R1", target["rung"], (target["arm"],), CAPS[-1:], english=True)
        floors = {}
        for case in PLANTS:
            floors[case] = {}
            for arm in ARMS:
                by_draw = {draw: {rung: row["status"] if row["status"] != "READ" or row["qualified"]
                                  else "SHUFFLE_HAS_KEY"
                                  for (deck, d, rung, a), row in unique.items()
                                  if (deck, d, a) == (case, draw, arm)} for draw in DRAWS}
                reads = [{rung for rung, status in rounds.items() if status == "READ"}
                         for rounds in by_draw.values()]
                shared = set.intersection(*reads)
                floors[case][arm] = dict(draws=by_draw, floor_both_draws=min(shared, default=None),
                                        lowest_per_draw=dict(zip(DRAWS, map(lambda x: min(x, default=None), reads))))
        all_cases = list(unique.values()) + english
        checkpoint("STAGE4", status="COMPLETE", floors=floors, english=english,
                   wrong_keys=sum(row["status"] == "WRONG_KEY" for row in all_cases),
                   qualifying_reads=sum(row["qualified"] for row in all_cases),
                   all_reads=sum(row["status"] == "READ" for row in all_cases),
                   capped=sum(row["status"] == "CAPPED" for row in all_cases),
                   keyless=sum(row["status"] == "KEYLESS" for row in all_cases),
                   ambiguity=[row["ambiguity"]["status"] for row in all_cases if "ambiguity" in row],
                   shuffle=[row["shuffle"]["attempt"]["status"] for row in all_cases if "shuffle" in row],
                   cumulative_solver_cpu_seconds=round(self.cpu(), 6))


def main():
    local_env()
    campaign = Campaign()
    for stage in sys.argv[1:]:
        getattr(campaign, stage)()


if __name__ == "__main__":
    main()
