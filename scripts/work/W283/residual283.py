"""Exhaust full carrier alternatives for the residual W283 false copy calls."""

import argparse
import json
import time
from collections import Counter
from functools import lru_cache
from itertools import product

from census283 import CROSS, packed
from primary283 import CPU_CAP, OUT, READS, RESULTS, SEEDS, Capped, Menu, budget, clock, fingerprint, read, write
from replay283 import binding, chart_inverse, chart_slot_codes, clean, direct_mask, distinct_homes, whole
from model248 import representative_hosts

WRITTEN = tuple(tuple(range(16 + span.start, 16 + span.stop)) for span in READS)
STAGES = {
    "source_0_1_added": tuple((16, 17, *role) for role in WRITTEN),
    "full_source": (tuple(range(16, 56)),) * len(READS),
    "full_72": (tuple(range(72)),) * len(READS),
}
ARMS = ("removed", "full_same_core")


def residuals(language):
    census = read(RESULTS / f"census_{language}.json")
    path = OUT / f"census_witnesses_{language}.jsonl"
    assert fingerprint(path) == census["witness_stream"]
    returned = []
    with path.open(encoding="utf-8") as contents:
        for line in contents:
            row = json.loads(line)
            for arm, field in (("removed", "removed_options"), ("full_same_core", "options")):
                options = row[field]
                if arm in row["arms"] and len(options["full_cross"]) == 1:
                    returned.append((arm, options["full_cross"][0], row))
    for arm in ARMS:
        assert sum(name == arm for name, *_ in returned) == (
            census["cohorts"][arm]["settings"]["full_cross"]["singletons"]
        )
    return returned


def select(values, indices):
    return tuple(values[i] for i in indices)


def audit_genuine(row, labels):
    a = row["truth"]["text"]
    c = row["third"]["text"]
    packets = row["generating"]
    homes = [role["carrier"] for role in packets]
    assert distinct_homes(homes)
    role_codes = []
    for text, packet in zip((a, a, c), packets):
        names = chart_inverse(packet, labels)
        glyphs = packet["body_glyphs"]
        direct = whole(text, packet["carrier"])
        assert len(glyphs) == 72 and clean(glyphs)
        assert tuple(names[label] for label in glyphs) == direct
        role_codes.append(direct[16:56])
    assert direct_mask(role_codes[0], role_codes[2], CROSS) == row["profiles"][3]
    return [role["body_glyphs"] for role in packets]


class Exhaust:
    def __init__(self, menu):
        self.menu = menu
        self.early = tuple(dict.fromkeys(row.text for row in menu.short if row.rune <= 25))
        self.names = chart_slot_codes(menu.slots)
        self.counts = Counter()
        self.by_host = {host.text: host for host in menu.hosts.early}

    @lru_cache(maxsize=3)
    def sources(self, text):
        matches = {}
        for host in self.early:
            types = whole(text, host)
            self.counts["full_carrier_tag_trials"] += 1
            if clean(types):
                matches[host] = bytes(types)
        assert set(matches) == {host.text for host in self.menu.hosts.candidates(text)}
        return matches

    def all_options(self, text, glyphs, positions):
        matched = []
        wanted = select(glyphs, positions)
        signature = packed(wanted)
        for host, typed in self.sources(text).items():
            stream = select(typed, positions)
            direct = binding(stream, wanted) is not None
            self.counts["two_way_and_packed_checks"] += 1
            assert direct == (packed(stream) == signature)
            if direct:
                matched.append(host)
        return matched

    def join(self, pools):
        strict, checks = [], Counter()
        for group in pools:
            reduced, _ = representative_hosts(self.by_host[host] for host in group)
            strict.append(tuple(host.text for host in reduced))
        reduced = next((homes for homes in product(*strict) if distinct_homes(homes)), None)
        actual = None
        for homes in product(*pools):
            checks["carrier_triple_trials"] += 1
            if distinct_homes(homes):
                actual = homes
                break
        assert bool(actual) == bool(reduced)
        self.counts.update(checks)
        return actual

    def fix_charts(self, candidate, homes, glyphs, positions, true_cross):
        records, replayed = [], []
        for host, observed, where in zip(homes, glyphs, positions):
            types = self.sources(candidate)[host]
            replayed.append(types[16:56])
            names = binding(select(types, where), select(observed, where))
            assert names is not None
            absent = [code for code in self.names if code not in names]
            vacant = sorted(set(range(len(self.names))) - set(names.values()))
            names.update(zip(absent, vacant))
            chart = [names[code] for code in self.names]
            tape = tuple(names[code] for code in types)
            assert clean(tape) and select(tape, where) == select(observed, where)
            assert sorted(chart) == list(range(len(self.names)))
            records.append({"carrier": host, "full_chart": chart, "body_glyphs": tape})
        assert direct_mask(replayed[0], replayed[2], CROSS) == true_cross
        return records


def inspect(exhaust, arm, candidate, row):
    assert candidate in exhaust.menu.legal
    assert all(role["carrier"] in exhaust.by_host for role in row["generating"])
    glyphs = audit_genuine(row, exhaust.names)
    results = {}
    previous = None
    for setting, positions in STAGES.items():
        pools = [exhaust.all_options(candidate, seen, exposed)
                 for seen, exposed in zip(glyphs, positions)]
        if previous is not None:
            assert all(set(new) <= set(old) for old, new in zip(previous, pools))
        previous = pools
        homes = exhaust.join(pools)
        record = {"role_pools": [len(pool) for pool in pools], "survives": homes is not None}
        if homes is not None:
            tapes = exhaust.fix_charts(candidate, homes, glyphs, positions, row["profiles"][3])
            record["complete_bodies"] = tapes
            exhaust.counts["fitted_full_bodies"] += len(tapes)
            if setting == "full_72":
                assert [list(role["body_glyphs"]) for role in tapes] == glyphs
        results[setting] = record
    return {"arm": arm, "candidate": candidate, "truth": row["truth"], "third": row["third"],
            "stages": results}


def run(language):
    start, begun = clock(), time.process_time()
    menu = Menu(language)
    exhaust = Exhaust(menu)
    cases, totals = [], {arm: Counter() for arm in ARMS}
    for arm, candidate, row in residuals(language):
        began_case = time.process_time()
        totals[arm]["total"] += 1
        try:
            with budget(CPU_CAP):
                outcome = inspect(exhaust, arm, candidate, row)
        except Capped:
            totals[arm]["unknown"] += 1
            outcome = {"arm": arm, "candidate": candidate, "truth": row["truth"], "third": row["third"],
                       "status": "UNKNOWN"}
        else:
            for setting, value in outcome["stages"].items():
                totals[arm][setting] += value["survives"]
        outcome["process_cpu_seconds"] = time.process_time() - began_case
        cases.append(outcome)
    report = {
        "language": language, "start": start, "end": clock(), "process_cpu_seconds": time.process_time() - begun,
        "totals": totals, "cases": cases, "counts": exhaust.counts, "inputs": menu.inputs,
        "protocol": fingerprint(OUT / "protocol_followup_8.md"),
    }
    write(RESULTS / f"residual_{language}.json", report)
    print(language, totals, exhaust.counts, report["process_cpu_seconds"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=tuple(SEEDS))
    run(parser.parse_args().language)
