"""Classify the long-cycle splits at the proven optimum, without widening the model."""

from collections import Counter
import json
from math import comb
import struct
import time

from w375_main import (
    BULK, HOLD, REPLAY_LIMIT, RESULTS, SEARCH_LIMIT, SOURCE, Optimizer, digest, require, utc, write,
)
from physical import selector_tape

BANK = struct.Struct("<QQQ")


def canonical(support, period):
    bits = tuple((support >> i) & 1 for i in range(period))
    rotated = min(bits[i:] + bits[:i] for i in range(period))
    return sum(value << i for i, value in enumerate(rotated))


def tape_and_shapes(cycles, traces):
    tape = selector_tape(cycles, traces)
    events = tuple(site for panel in tape for row in panel for site in row)
    occupied = set(events)
    shapes = [canonical(sum(1 << i for i, label in enumerate(cycle) if label in occupied), len(cycle))
              for cycle in cycles[-2:]]
    return events, shapes


def equality_differences(a, b):
    require(len(a) == len(b), "Witness tapes differ in length")
    grouped = lambda events: sum(comb(n, 2) for n in Counter(events).values())
    return {
        "events": len(a),
        "pairs": comb(len(a), 2),
        "same_site_first": grouped(a),
        "same_site_second": grouped(b),
        "same_site_both": grouped(zip(a, b, strict=True)),
        "different_same_site_relations": grouped(a) + grouped(b) - 2 * grouped(zip(a, b, strict=True)),
    }


def filter_banks(source, target, mask, retain_equal):
    count = 0
    with source.open("rb") as inputs, target.open("wb") as outputs:
        while blob := inputs.read(65_536 * BANK.size):
            selection = bytearray()
            for support, low, high in BANK.iter_unpack(blob):
                if (support == mask) == retain_equal:
                    selection += BANK.pack(support, low, high)
                    count += 1
            outputs.write(selection)
    return count


class Survey(Optimizer):
    def __init__(self, past):
        super().__init__()
        self.parent = past
        self.lower = self.upper = past["floor"]
        self.catalogs = dict(past["catalog_results"])
        self.ready = {key for key, result in self.catalogs.items()
                      if result["producer_status"] == result["replay_status"] == 0}
        for key in self.ready:
            period, cap = map(int, key.split("/"))
            require(digest(self.bank_path(period, cap)) == self.catalogs[key]["bank_sha256"],
                    "Pinned starting bank catalog changed")
        self.base_search = self.search_cpu = past["search_cpu_seconds"]
        self.base_replay = self.replay_cpu = past["replay_cpu_seconds"]
        self.rows = []
        self.alternatives = []
        self.selection = []
        self.archived = past["incumbents"][-1]
        self.record(self.archived["cycle_orders"], (self.archived["sites_by_cycle"][-2:]),
                    "primary minimum")
        require(self.selection[-1]["selector_sha256"] == self.archived["selector_sha256"],
                "Primary optimum's wire replay changed")

    def record(self, cycles, caps, source):
        witness = self.seal(cycles, self.upper, source)
        require(tuple(witness["sites_by_cycle"][-2:]) == tuple(caps) and witness["total"] == self.upper,
                "Physical split does not match the minimum proof")
        _, shapes = tape_and_shapes(cycles, self.traces)
        item = dict(witness, caps=caps, canonical_long_banks=shapes, source=source)
        self.selection.append(item)
        return item

    def save(self):
        difference = None
        if len(self.selection) >= 2:
            a = self.selection[0]
            b = next((w for w in self.selection[1:]
                      if w["canonical_long_banks"] != a["canonical_long_banks"]), None)
            if b is not None:
                a_tape, _ = tape_and_shapes(a["cycle_orders"], self.traces)
                b_tape, _ = tape_and_shapes(b["cycle_orders"], self.traces)
                difference = dict(equality_differences(a_tape, b_tape),
                                  first=a["selector_sha256"], second=b["selector_sha256"])
        path = RESULTS / "optimum_splits.json"
        value = dict(start_utc=self.start, last_utc=utc(), optimum=self.upper,
                     split_rows=self.rows, shape_alternatives=self.alternatives,
                     witnesses=self.selection, independent_equalities=difference,
                     catalog_results=self.catalogs,
                     search_cpu_seconds=self.search_cpu - self.base_search,
                     replay_cpu_seconds=self.replay_cpu - self.base_replay,
                     aggregate_search_cpu_seconds=self.search_cpu,
                     aggregate_replay_cpu_seconds=self.replay_cpu,
                     wall_seconds=time.monotonic() - self.wall,
                     source_sha256=digest(SOURCE / "optimum.py"))
        write(path, value)
        return value

    def test_pair(self, caps, paths):
        allowed = SEARCH_LIMIT - self.search_cpu - 1
        if allowed < 0.1:
            return {"status": "UNKNOWN", "reason": "search cap"}
        start = time.process_time()
        status, stats, cycle = self.native.join(self.ticks, 35, 37, caps, paths, False, allowed)
        search_used = time.process_time() - start
        self.search_cpu += search_used
        detail = {"status": "UNKNOWN", "search_counts": stats, "search_cpu_seconds": search_used}
        if status == 1:
            require(len(set(cycle)) == 72, "Origin match reused a label")
            spare = sorted(set(self.ticks) - set(cycle))
            cycles = [spare[i:i + 2] for i in range(0, 10, 2)] + [cycle[:35], cycle[35:]]
            self.record(cycles, caps, "minimum group match")
            require(self.selection[-1]["canonical_long_banks"] ==
                    [stats["winning_left_support"], stats["winning_right_support"]],
                    "Physical support differs from the accepted origin domains")
            detail.update(status="FEASIBLE", selector_sha256=self.selection[-1]["selector_sha256"])
        elif status == 0 and REPLAY_LIMIT - self.replay_cpu > 1:
            start = time.process_time()
            audited, replay, _ = self.native.join(self.cross, 35, 37, caps, paths, True,
                                                  REPLAY_LIMIT - self.replay_cpu - 1)
            replay_used = time.process_time() - start
            self.replay_cpu += replay_used
            detail.update(replay_status=audited, replay_counts=replay, replay_cpu_seconds=replay_used)
            if audited == 0:
                require(replay == stats, "Independent minimum split coverage differs")
                detail["status"] = "EXCLUDED"
            else:
                require(audited == -1, "Independent replay found a missing feasible placement")
        return detail

    def try_alternatives(self, caps):
        a, b = caps
        p_file, q_file = self.bank_path(35, a), self.bank_path(37, b)
        p_mask, q_mask = self.selection[0]["canonical_long_banks"]
        changed = BULK / "other_left.banks"
        for label in ("different left", "same left and different right"):
            started = time.process_time()
            if label == "different left":
                paths = changed, q_file
                count = filter_banks(p_file, changed, p_mask, False)
            else:
                other = BULK / "other_right.banks"
                paths = changed, other
                count = filter_banks(p_file, changed, p_mask, True)
                require(count == 1, "Minimum left support not in audited catalog")
                count = filter_banks(q_file, other, q_mask, False)
            self.search_cpu += time.process_time() - started
            result = self.test_pair(caps, paths) if count else {"status": "EXCLUDED", "reason": "empty menu"}
            self.alternatives.append(dict(result, part=label))
            self.save()
            if result["status"] == "FEASIBLE":
                break

    def classify(self):
        starting_caps = self.selection[0]["caps"]
        for a in range(23, self.upper - 33):
            b = self.upper - 10 - a
            caps = [a, b]
            if caps == starting_caps:
                row = {"status": "FEASIBLE", "selector_sha256": self.selection[0]["selector_sha256"],
                       "source": "primary minimum"}
            elif self.catalog(35, a) and self.catalog(37, b):
                row = self.test_pair(caps, (self.bank_path(35, a), self.bank_path(37, b)))
            else:
                row = {"status": "UNKNOWN", "reason": "catalog or replay cap"}
            self.rows.append(dict(row, caps=caps))
            self.save()
            print(json.dumps(self.rows[-1]), flush=True)
        if sum(row["status"] == "FEASIBLE" for row in self.rows) == 1:
            if self.catalog(35, starting_caps[0]) and self.catalog(37, starting_caps[1]):
                self.try_alternatives(starting_caps)


def main():
    report = json.loads((RESULTS / "decision.json").read_bytes())
    require(report["status"] == "EXACT" and report["floor"] == report["upper"],
            "Primary run did not close the minimum")
    survey = Survey(report)
    survey.classify()
    value = survey.save()
    print({k: value[k] for k in ("optimum", "wall_seconds", "independent_equalities",
                                "aggregate_search_cpu_seconds", "aggregate_replay_cpu_seconds")}, flush=True)


if __name__ == "__main__":
    main()
