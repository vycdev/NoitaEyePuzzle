#!/usr/bin/env python3
"""Find wrong-opening failure depths and the newly disclosed cells that force them."""

import argparse
import hashlib
import importlib.util
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from solver import BANK, BULK, NOTE, RESULT, BatchQueries, oracle
from fixtures import LENGTHS, READERS, SIZE, WIDTH, menu
from late_openers import HISTORICAL, WORK, selections
from run import file_pin, load, save

spec = importlib.util.spec_from_file_location("w294_study", __file__.replace("localize.py", "study.py"))
study = importlib.util.module_from_spec(spec)
spec.loader.exec_module(study)

OUT = BULK / "boundaries"
CPU = 120.0
MAX_NEW_PROBES = 12


class Boundary:
    def __init__(self, path, seed, index, stages):
        source = WORK / f"ticket-{seed}"
        self.seed, self.index = seed, index
        self.crib = study.encoded_bank()[selections()[seed]["chosen"]["bank_index"]]
        self.setting = menu()[index]
        self.wire = load(source / "prefix.json.gz")["wire"]
        self.tail = load(source / "tail.json.gz")
        self.path = path
        self.stats = Counter()
        self.hint, self.probes = None, []
        self.endpoints = {40: "feasible"}
        self.have_keys = {}
        for stage, depth in (("64", 64), ("full", max(LENGTHS))):
            if stages is None or stage not in stages:
                continue
            records = stages[stage].get("memberships", ())
            for record in records:
                if record["schedule"] == self.index:
                    self.endpoints[depth] = record["state"]
                    break
            for witness in stages[stage].get("witnesses", ()):
                if witness["schedule"] == self.index:
                    self.hint = witness["key"]
                    self.have_keys[depth] = self.hint
                    break

    def ask(self, limits):
        following = [self.tail[i][:depth - WIDTH] for i, depth in enumerate(limits)]
        query = BatchQueries(self.crib, self.wire, following, self.setting, SIZE, READERS, future=True)
        status, witness = query.query(hint=self.hint)
        stats = query.stats
        if status == "infeasible":
            assert stats["double_exhaustions"] == 1
        if status == "feasible":
            for crib, row, prefix, extra in zip(self.crib, witness["plaintext"], self.wire, following):
                assert oracle.trace(list(crib) + row, witness["deck"], self.setting)[0] == prefix + extra
                self.stats["independent_cells_replayed"] += len(prefix) + len(extra)
            self.hint = witness["deck"]
        self.probes.append({"body_depths": limits, "state": status, "work": stats,
                            "key": None if witness is None else witness["deck"]})
        self.stats.update(stats)
        return status, witness

    def limits(self, depth):
        return [min(n, depth) for n in LENGTHS]

    def bracket(self):
        lo = max(depth for depth, state in self.endpoints.items() if state == "feasible")
        hi = min((depth for depth, state in self.endpoints.items() if state == "infeasible"), default=max(LENGTHS) + 1)
        return lo, hi

    def cut(self, depth):
        accepted = self.limits(depth)
        previous = self.limits(depth - 1)
        kept = [p for p, limit in enumerate(accepted) if limit > previous[p]]
        dropped, retained_witnesses, uncertain = [], {}, []
        for panel in kept:
            proposal = accepted.copy()
            proposal[panel] = previous[panel]
            state, witness = self.ask(proposal)
            if state == "infeasible":
                accepted = proposal
                dropped.append(panel)
            elif state == "unknown":
                uncertain.append(panel)
            else:
                retained_witnesses[panel] = witness["deck"]
        for panel, key in retained_witnesses.items():
            trial = accepted.copy()
            trial[panel] = previous[panel]
            for crib, first, following, n in zip(self.crib, self.wire, self.tail, trial):
                tail = oracle.decode_toy(crib, following[:n - WIDTH], self.setting, key, READERS)
                assert len(tail) == n - WIDTH
                assert oracle.trace(list(crib) + tail, key, self.setting)[0] == first + following[:n - WIDTH]
                self.stats["independent_cells_replayed"] += n
        return {"cell": depth, "retained": [p for p in kept if p not in dropped], "dropped": dropped,
                "inclusion_minimal": not uncertain, "unknown_deletions": uncertain, "deletion_keys": retained_witnesses}

    def save_checkpoint(self, cut=None):
        lo, hi = self.bracket()
        save(self.path / f"schedule-{self.index}-{len(self.probes)}.json", {
            "seed": self.seed, "schedule_index": self.index, "depths": self.endpoints, "largest_legal": lo,
            "earliest_excluded": hi if hi <= max(LENGTHS) else None, "cut": cut, "work": self.stats,
            "probes": self.probes, "keys_by_depth": self.have_keys,
        })

    def run(self):
        for _ in range(MAX_NEW_PROBES):
            lo, hi = self.bracket()
            choices = [d for d in range(lo + 1, hi) if d not in self.endpoints]
            if not choices:
                break
            midpoint = min(choices, key=lambda d: (abs(d * 2 - lo - hi), d))
            state, witness = self.ask(self.limits(midpoint))
            self.endpoints[midpoint] = state
            if witness is not None:
                self.have_keys[midpoint] = witness["deck"]
            self.save_checkpoint()
        lo, hi = self.bracket()
        cut = self.cut(hi) if lo + 1 == hi <= max(LENGTHS) else None
        checkpoint = self.path / f"schedule-{self.index}-{len(self.probes)}.json"
        if not checkpoint.exists():
            self.save_checkpoint(cut)
        return load(checkpoint)


def job(seed):
    source = RESULT / "late_openers.json"
    endpoints = next(row.get("horizons") for row in load(source)["rows"] if row["seed"] == seed)
    historical = selections()[seed]
    assert historical["metrics"]["40"]["states"] == {"feasible": len(historical["train_schedules"])}
    path = OUT / f"ticket-{seed}"
    rows = [Boundary(path, seed, index, endpoints).run() for index in historical["train_schedules"]]
    save(path / "score.json", {"seed": seed, "rows": rows})


def launch(seed):
    path = OUT / f"ticket-{seed}"
    path.mkdir(exist_ok=True)
    # Each controller invokes this script directly and caps the owned worker.
    import subprocess
    import signal
    result = subprocess.run([sys.executable, "-B", __file__, "--seed", str(seed)])
    if result.returncode in (124, -signal.SIGXCPU):
        save(path / "locate.cap.json", {"cpu_cap": CPU})
    else:
        result.check_returncode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int)
    args = parser.parse_args()
    if args.seed is not None:
        return study.timed(OUT / f"ticket-{args.seed}", "locate", [], lambda: job(args.seed), CPU)
    OUT.mkdir(exist_ok=True)
    fixed = NOTE.read_text().split("### Follow-up — Localize", 1)[1].split("\n### Follow-up", 1)[0]
    save(RESULT / "localization_protocol.json", {
        "code": file_pin(Path(__file__)), "fixed_note_sha256": hashlib.sha256(fixed.encode()).hexdigest(),
        "stress": file_pin(RESULT / "late_openers.json"), "near": file_pin(HISTORICAL), "bank": file_pin(BANK),
        "native": file_pin(BULK / "batch.so"), "budget": CPU, "max_new_depth_probes_per_schedule": MAX_NEW_PROBES,
    })
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(launch, sorted(selections())))
    rows = []
    for seed, source in selections().items():
        path = OUT / f"ticket-{seed}"
        if (path / "locate.time.json").exists():
            row = load(path / "score.json")
            row["timing"] = load(path / "locate.time.json")
        else:
            record = []
            for index in source["train_schedules"]:
                latest = None
                for probes in range(MAX_NEW_PROBES + len(LENGTHS) + 1):
                    checkpoint = path / f"schedule-{index}-{probes}.json"
                    if checkpoint.exists():
                        latest = load(checkpoint)
                if latest is not None:
                    record.append(latest)
            row = {"seed": seed, "capped": True, "rows": record}
        rows.append(row)
    save(RESULT / "localization.json", {"rows": rows})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
