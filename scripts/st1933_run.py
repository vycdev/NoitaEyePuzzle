"""Run the frozen W4 preference pilot, conditional ladder and public window count."""

from collections import Counter
import csv
import json
import subprocess
import sys

from cd1917_intake import LENGTHS, audit, awake, pin, read, support, write
from lf1927_inputs import policy_for, reduce_crib, same_bytes, shuffle
from lf1927_run import grade
from lw1929_freeze import cipher_ties, tie_grade
from st1933_freeze import ARMS, CAPS, DRAWS, PILOT, RUNGS, coverage, pairs
from st1933_intake import (
    begin, checkpoint, CPU_LIMIT, DECKS, ENGLISH, ENGINE, finish_native, G_ENGINE,
    materials, OUT, ROOT, setup, start_native, WORK,
)

REFERENCE = {"FA-360": 360, "FB-360": 240}
STAT_FIELDS = ("status", "keys", "nodes", "solver_cpu_seconds", "awake_seconds", "max_reads",
               "unique_reads", "letter_trials", "peak_bound_slots", "global_states", "forward_sweeps")
PUBLIC_GLYPHS = ROOT / "data/derived/trigrams.csv"
EYE_NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")


class Campaign:
    def __init__(self):
        self.freeze = read(OUT / "FREEZE.json")
        for spec in [*(self.freeze[x] for x in ("g_binary", "binary", "source", "include", "draws", "trim_rule")),
                     *self.freeze["code"]]:
            same_bytes(pin(ROOT / spec["path"]), spec)
        pushed = read(OUT / "FREEZE_PUSHED.json")
        assert pushed["status"] == "ON_ORIGIN_MAIN"
        assert pushed["freeze"] == pin(OUT / "FREEZE.json")
        self.draws = read(OUT / "DRAWS.json")["draws"]
        self.trim = self.freeze["trim"]
        self.initial_cpu = (read(OUT / "TOYS.json")["cpu"] +
                            sum(row["stats"]["solver_cpu_seconds"]
                                for row in read(OUT / "STAGE0.json")["attempts"].values()))
        self.deadline = None
        self.runs = WORK / "runs"

    def cpu(self):
        return self.initial_cpu + sum(read(path)["solver_cpu_seconds"]
                                      for path in self.runs.glob("*/search.json"))

    def spec(self, deck, draw, rung, arm, kind="plant", mode="first", cap=300):
        return (deck, draw, rung, arm, kind, mode, cap)

    def batch(self, specs):
        assert len(specs) <= 2
        measured = self.cpu()
        reserved = 0
        jobs = []
        try:
            for deck, draw, rung, arm, kind, mode, cap in specs:
                label = f"{deck}_{draw}_{rung}_{arm}_{kind}_{mode}_{cap}"
                directory = self.runs / label
                wire = self.freeze["wires"][f"{deck}_{draw}_all_{rung}"]["files"][kind][arm]
                path = ROOT / wire["path"]
                same_bytes(pin(path), wire)
                child = None
                if not (directory / "search.json").exists():
                    if measured + reserved + cap > CPU_LIMIT:
                        raise TimeoutError(f"7,200 solver CPU-second ceiling before {label}")
                    if awake() >= self.deadline:
                        raise TimeoutError(f"Awake deadline before {label}")
                    reserved += cap
                    engine = ENGINE if arm == "GP" else G_ENGINE
                    child = start_native(engine, path, directory, self.deadline, mode=mode, cap=cap)
                jobs.append((child, directory, wire, cap))
            for child, directory, wire, cap in jobs:
                if child is not None:
                    stats, keys = finish_native(child, directory, self.deadline)
                else:
                    stats = read(directory / "search.json")
                    keys = [json.loads(line) for line in (directory / "keys.jsonl").read_text().splitlines()]
                    assert len(keys) == stats["keys"]
                elapsed_cpu = stats["solver_cpu_seconds"]
                assert elapsed_cpu <= cap + 0.25
                attempt = {k: stats[k] for k in STAT_FIELDS} | dict(
                    cap=cap, wire=wire, native=pin(directory / "search.json"),
                    keys_file=pin(directory / "keys.jsonl"))
                print(directory.name, stats["status"], f"{elapsed_cpu:.3f} CPU s",
                      f"{stats['max_reads']}/{stats['unique_reads']} reads", flush=True)
                yield attempt, keys
                if stats["status"] == "CAPPED" and elapsed_cpu < cap - 0.25:
                    raise TimeoutError(f"Native awake cap in {directory.name}")
        finally:
            for child, *_ in jobs:
                if child is not None and child.poll() is None:
                    child.terminate()
                    try:
                        child.wait(timeout=2)
                    except subprocess.TimeoutExpired:
                        child.kill()
                        child.wait()

    def puzzle(self, deck, draw, rung, arm, kind):
        packet, _, truth = materials(deck)
        policy = policy_for(packet, truth, "all")
        packet = reduce_crib(packet, map(tuple, self.draws[deck][draw][:rung]))
        if kind == "shuffle":
            seed = self.freeze["wires"][f"{deck}_{draw}_all_{rung}"]["shuffle_seed"]
            packet, _ = shuffle(packet, seed)
        windows = cipher_ties(packet["ciphertext"])[0] if arm != "G" else []
        tie_pairs = pairs(windows, self.trim if arm == "GI" else 0,
                          list(map(len, packet["ciphertext"])) if kind == "misplaced" else None)
        return packet, truth, policy, tie_pairs

    def score(self, deck, draw, rung, arm, kind, key):
        packet, truth, policy, ties = self.puzzle(deck, draw, rung, arm, kind)
        if arm == "GI":
            assert not tie_grade(ties, key["plaintext"])["wrong"]
        if kind != "shuffle":
            return grade(packet, truth, policy, key)
        replay = audit(packet, key)
        assert all(support(row) == required
                   for row, (_, required) in zip(key["T"], policy, strict=True))
        return dict(status="LEGAL_SHUFFLE_KEY", messages_replayed=replay["messages"],
                    letters_replayed=replay["letters"])

    def first(self, spec, result):
        deck, draw, rung, arm, kind, mode, _ = spec
        assert mode == "first"
        attempt, keys = result
        result = dict(deck=deck, draw=draw, rung=rung, arm=arm, kind=kind,
                      status=attempt["status"], attempt=attempt)
        if keys:
            assert len(keys) == 1 and attempt["status"] == "KEY"
            result["grade"] = self.score(deck, draw, rung, arm, kind, keys[0])
            result["status"] = result["grade"]["status"]
        else:
            assert result["status"] in {"KEYLESS", "CAPPED"}
        return result

    def pilot(self):
        self.deadline = begin("STAGE2")
        rows = []
        for deck, draw, rung in PILOT:
            by_arm = {arm: [] for arm in ARMS[1:]}
            for cap in CAPS:
                specs = [self.spec(deck, draw, rung, arm, cap=cap) for arm, attempts in by_arm.items()
                         if not attempts or attempts[-1]["status"] == "CAPPED"]
                for spec, result in zip(specs, self.batch(specs), strict=True):
                    by_arm[spec[3]].append(self.first(spec, result))
            rows.extend(dict(attempts=attempts, **attempts[-1]) for attempts in by_arm.values())
        opened = any(row["status"] == "READ" for row in rows)
        checkpoint("STAGE2", status="OPEN" if opened else "CLOSED", cases=rows, cpu=self.cpu())

    def ambiguity(self, row, result):
        attempt, keys = result
        first_key, = map(json.loads, (ROOT / row["attempt"]["keys_file"]["path"]).read_text().splitlines())
        first_id = (first_key["q"], first_key["T"])
        fields = (row["deck"], row["draw"], row["rung"], row["arm"], "plant")
        alternatives = []
        for key in keys:
            scoring = self.score(*fields, key)
            if (key["q"], key["T"]) != first_id:
                differences = sum(a != b for x, y in zip(first_key["plaintext"], key["plaintext"], strict=True)
                                  for a, b in zip(x, y, strict=True))
                alternatives.append(dict(differences_from_first=differences, grade=scoring))
        unbound = [p for p, g in enumerate(first_key["q_partial"]) if g < 0]
        if not alternatives and len(unbound) >= 2:
            q = first_key["q"].copy()
            a, b = unbound[:2]
            q[a], q[b] = q[b], q[a]
            scoring = self.score(*fields, first_key | {"q": q})
            alternatives.append(dict(differences_from_first=0, unused_slots_swap=[a, b], grade=scoring))
        status = ("DISTINCT" if alternatives else "CAPPED" if attempt["status"] == "CAPPED" else "UNIQUE")
        if status == "UNIQUE":
            assert attempt["status"] == "ENUMERATED" and len(keys) == 1
        return dict(status=status, attempt=attempt, alternatives=alternatives)

    def controls(self, rows, baseline=None, force_shuffle=False):
        for k in range(0, len(rows), 2):
            batch_rows = rows[k:k + 2]
            for control in ("ambiguity", "shuffle", "misplaced"):
                matched = []
                for row in batch_rows:
                    deck, draw, rung, arm = (row[n] for n in ("deck", "draw", "rung", "arm"))
                    first_key = row["status"] in {"READ", "WRONG_KEY"}
                    if control == "ambiguity" and first_key and rung <= 160:
                        spec = self.spec(deck, draw, rung, arm, mode="two")
                    elif control == "shuffle" and (row["status"] == "READ" or force_shuffle):
                        spec = self.spec(deck, draw, rung, arm, kind="shuffle")
                    elif (control == "misplaced" and arm != "G" and row["status"] == "READ"
                          and baseline is not None and rung < baseline[deck]):
                        spec = self.spec(deck, draw, rung, arm, kind="misplaced")
                    else:
                        continue
                    matched.append((row, spec))
                for (row, spec), result in zip(matched, self.batch([s for _, s in matched]), strict=True):
                    row[control] = (self.ambiguity(row, result) if control == "ambiguity"
                                    else self.first(spec, result))
            for row in batch_rows:
                row["paired_read"] = (row["status"] == "READ" and
                                      row["shuffle"]["status"] in {"KEYLESS", "CAPPED"})
                row["attributed_gain"] = (row["paired_read"] and "misplaced" in row and
                                          row["misplaced"]["status"] != "READ")

    @staticmethod
    def shared_floor(rows, deck, arm):
        matched = [rung for rung in RUNGS if all(
            any((r["deck"], r["draw"], r["rung"], r["arm"]) == (deck, draw, rung, arm)
                and r.get("paired_read") for r in rows) for draw in DRAWS)]
        return min(matched, default=None)

    def ladder(self):
        self.deadline = begin("STAGE3")
        pilot = read(OUT / "STAGE2.json")
        old = {(r["deck"], r["draw"], r["rung"], r["arm"]):
               {k: v for k, v in r.items() if k != "attempts"} for r in pilot["cases"]}
        rows = []
        english = []
        progress = WORK / "LADDER_PROGRESS.json"
        status, blocker = "COMPLETE", None
        try:
            if pilot["status"] == "CLOSED":
                spec = self.spec(DECKS[0], "R3", 240, "G")
                result, = self.batch([spec])
                row = self.first(spec, result)
                rows.append(row)
                self.controls(rows)
                status = "PILOT_CLOSED"
            else:
                for group in (("G",), ("GP", "GI")):
                    baseline = {deck: self.shared_floor(rows, deck, "G") for deck in DECKS}
                    baseline = {deck: floor if floor is not None else 360 for deck, floor in baseline.items()}
                    paths = {(deck, draw, arm): 0 for deck in DECKS for draw in DRAWS for arm in group}
                    for rung in RUNGS:
                        active = [path for path, caps in paths.items() if caps < 2]
                        for k in range(0, len(active), 2):
                            planned = active[k:k + 2]
                            specs = [self.spec(deck, draw, rung, arm) for deck, draw, arm in planned
                                     if (deck, draw, rung, arm) not in old]
                            found = dict(zip(specs, self.batch(specs), strict=True))
                            band = []
                            for deck, draw, arm in planned:
                                row = old.get((deck, draw, rung, arm))
                                if row is None:
                                    spec = self.spec(deck, draw, rung, arm)
                                    row = self.first(spec, found[spec])
                                band.append(row)
                                paths[deck, draw, arm] = (paths[deck, draw, arm] + 1
                                                         if row["status"] == "CAPPED" else 0)
                            rows.extend(band)
                            write(progress, dict(rows=rows, cpu=self.cpu()))
                            self.controls(band, baseline)
                            write(progress, dict(rows=rows, cpu=self.cpu()))
                candidates = [r for r in rows if r["rung"] <= 100 and r["status"] == "READ"]
                if candidates:
                    pick = min(candidates, key=lambda r: (r["rung"], ARMS.index(r["arm"]),
                                                           r["deck"], r["draw"]))
                    spec = self.spec(ENGLISH, "R1", pick["rung"], pick["arm"])
                    result, = self.batch([spec])
                    english.append(self.first(spec, result))
                    self.controls(english, force_shuffle=True)
        except TimeoutError as exc:
            status, blocker = "BUDGET_LIMIT", str(exc)
        finally:
            checkpoint("STAGE3", status=status, blocker=blocker, cases=rows, english=english, cpu=self.cpu())

    def readout(self):
        self.deadline = begin("STAGE4", reserve=60)
        pilot, ladder = (read(OUT / f"STAGE{i}.json") for i in (2, 3))
        profiles = read(OUT / "TIES.json")["decks"]
        with PUBLIC_GLYPHS.open() as stream:
            table = {name: {} for name in EYE_NAMES}
            for row in csv.DictReader(stream):
                body, clock, glyph = row["message"], int(row["index"]), int(row["value"])
                assert glyph == int(row["digits_base5"], 5) and 0 <= glyph < 83
                assert clock not in table[body]
                table[body][clock] = glyph
        eye = [[table[name][i] for i in range(1, size + 1)]
               for name, size in zip(EYE_NAMES, LENGTHS, strict=True)]
        assert tuple(len(table[name]) for name in EYE_NAMES) == tuple(size + 1 for size in LENGTHS)
        windows = cipher_ties(eye)[0]
        raw, trimmed = pairs(windows), pairs(windows, self.trim)
        eye_counts = dict(windows=windows, raw_pairs=len(raw), raw_cells=coverage(raw),
                          trimmed_pairs=len(trimmed), trimmed_cells=coverage(trimmed),
                          retained_windows=sum(w[-1] > 2 * self.trim for w in windows))
        checkpoint("EYE", status="CIPHERTEXT_COUNTS_ONLY", input=pin(PUBLIC_GLYPHS), trim=self.trim,
                   eye=eye_counts, controls={deck: profiles[deck] for deck in DECKS})
        all_rows = {(r["deck"], r["draw"], r["rung"], r["arm"]): r
                    for r in [*pilot["cases"], *ladder["cases"], *ladder["english"]]}
        rows = list(all_rows.values())
        tally = dict(
            plants=dict(Counter(r["status"] for r in rows)),
            shuffles=dict(Counter(r["shuffle"]["status"] for r in rows if "shuffle" in r)),
            misplaced=dict(Counter(r["misplaced"]["status"] for r in rows if "misplaced" in r)),
            ambiguity=dict(Counter(r["ambiguity"]["status"] for r in rows if "ambiguity" in r)),
            attributed_gains=sum(r.get("attributed_gain", False) for r in rows),
            at_or_below_160=sum(r["status"] == "READ" and r["rung"] <= 160 for r in rows))
        floors = {deck: {arm: self.shared_floor(ladder["cases"], deck, arm) for arm in ARMS}
                  for deck in DECKS}
        checkpoint("STAGE4", status="COUNTED", tested_floors=floors, historical_g_floors=REFERENCE,
                   tally=tally, solver_cpu_seconds=self.cpu(), eye=pin(OUT / "EYE.json"),
                   gate_credit=0, positions_and_sites_supplied=True)


def main():
    setup()
    campaign = Campaign()
    actions = {"pilot": campaign.pilot, "ladder": campaign.ladder, "readout": campaign.readout}
    for action in sys.argv[1:]:
        actions[action]()


if __name__ == "__main__":
    main()
