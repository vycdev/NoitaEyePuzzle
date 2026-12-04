"""Generate anonymous W283 observations, then seal indexed candidate sets."""

import argparse
import hashlib
import json
import random
import signal
import sys
import time
from collections import Counter, defaultdict
from contextlib import contextmanager
from dataclasses import asdict
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "W248"))
from model248 import (  # noqa: E402
    FLANK, LEFT, READS, ROOT, W012, Carriers, Index, Placement, chart, corpus,
    inventory, load, observe, overlaps, pattern, physical, tagged,
)

OUT = ROOT / "generated/work_W283"
RESULTS = ROOT / "results/work/W283"
CONDITION = slice(12, 30)
ANCHORS = tuple(product((2, 4, 8), (32, 36)))
ARMS = ("copy", "donor", "removed")
SETTINGS = ("zero", "two", "six", "permuted")
CASES, ATTEMPTS, CPU_CAP = 24, 128, 60
SEEDS = {"EN": 283001, "FI": 283101}


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                    encoding="utf-8")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def fingerprint(path):
    data = path.read_bytes()
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def clock():
    return W012.utc()


class Capped(Exception):
    pass


def alarm(_signum, _frame):
    raise Capped()


@contextmanager
def budget(seconds):
    if seconds <= 0:
        raise Capped()
    old = signal.signal(signal.SIGPROF, alarm)
    signal.setitimer(signal.ITIMER_PROF, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, old)


def mask(left, third, pairs=ANCHORS):
    return sum((left[i] == third[j]) << k for k, (i, j) in enumerate(pairs))


def endpoint_mask(packet, slots):
    left, _, third = packet
    ends = []
    for role in (left, third):
        names = dict(zip(role["chart_in_inventory_order"], slots))
        ends.append(tuple(names[label] for label in role["body_glyphs"][16:56]))
    return mask(*ends)


def limits(packet):
    return ((0, 0), (3, packet["actual"] & 3), (63, packet["actual"]),
            (63, packet["permuted"]))


class Menu:
    def __init__(self, language):
        self.inputs = {}
        self.short, self.long, self.alphabet = corpus(language, self.inputs)
        self.hosts = Carriers([row for row in self.short if row.rune <= 25])
        self.index = Index(self.long, self.hosts)
        self.legal = {text: i for i, text in enumerate(self.index.legal)}
        self.slots = inventory(self.alphabet)

    def sources(self, observations):
        left, right, third = self.index.views(observations)
        return left & right & third

    def settings(self, packet):
        candidates = self.sources(packet["views"])
        relevant = [(text, mask(typed, typed))
                    for text in candidates if self.legal[text] not in packet["excluded"]
                    for typed in (tagged(text),)]
        return {key: sorted(text for text, value in relevant if value & used == required)
                for key, (used, required) in zip(SETTINGS, limits(packet))}


def used_truths(language, menu, inputs):
    old = load(f"results/work/W248/screen_{language}.json", inputs)
    path = W012.CORPORA[language]
    assert old["inputs"][path] == menu.inputs[path]
    assert old["menus"]["legal_strings"] == len(menu.legal)
    assert old["menus"]["legal_placements"] == menu.index.counts["legal_placements"]
    prior = tuple(Placement(**case["source"]) for case in old["fresh"]["cases"])
    assert len(prior) == CASES and all(row in menu.long for row in prior)
    return prior


def overlaps_roster(row, roster):
    return any(row.text == old.text or overlaps(row, old) for old in roster)


class Donors:
    def __init__(self, menu, prior):
        self.menu = menu
        self.occurrences = {}
        self.groups = defaultdict(list)
        for text, rows in menu.index.occurrences.items():
            if text not in menu.legal:
                continue
            available = {}
            for row in rows:
                if not overlaps_roster(row, prior):
                    available.setdefault(row.rune, row)
            if available:
                self.occurrences[text] = available
                self.groups[pattern(tagged(text)[CONDITION])].append(text)

    def matching(self, truth):
        texts = self.groups[pattern(tagged(truth.text)[CONDITION])]
        for text in texts:
            if text[CONDITION] == truth.text[CONDITION]:
                continue
            occurrence = next((row for rune, row in self.occurrences[text].items()
                               if rune != truth.rune), None)
            if occurrence is not None:
                yield occurrence

    def legal_matches(self, truth):
        for row in self.matching(truth):
            hosts = self.menu.hosts.assign((truth.text, truth.text, row.text))
            if hosts is not None:
                yield row, hosts


def encode(texts, carriers, charts):
    return tuple(physical(text, host.text, names)
                 for text, host, names in zip(texts, carriers, charts))


def observation(bodies):
    return [observe(role["body_glyphs"], span) for role, span in zip(bodies, READS)]


def make_ticket(number, truth, donor, carriers, menu, rng):
    true_text = (truth.text,) * 3
    donor_text = (truth.text, truth.text, donor.text)
    true_carriers = menu.hosts.assign(true_text)
    names = tuple(chart(menu.alphabet, rng) for _ in READS)
    control_names = (*names[:2], chart(menu.alphabet, rng))
    intact = encode(true_text, true_carriers, names)
    replaced = encode(donor_text, carriers, control_names)
    keep, change = observation(intact), observation(replaced)
    assert keep[:2] == change[:2]
    typed = tagged(truth.text)
    true_bits, donor_bits = mask(typed, typed), mask(typed, tagged(donor.text))
    assert (true_bits, donor_bits) == tuple(endpoint_mask(x, menu.slots) for x in (intact, replaced))
    hidden = sorted(menu.legal[text] for text in menu.legal
                    if text == truth.text
                    or all(row.rune == truth.rune for row in menu.index.occurrences[text]))
    cases = [{"views": views, "actual": bits, "excluded": excluded, "ticket": number}
             for views, bits, excluded in ((keep, true_bits, []), (change, donor_bits, []),
                                            (keep, true_bits, hidden))]
    return cases, {"truth": asdict(truth), "donor": asdict(donor),
                   "intact": intact, "replaced": replaced}


def permute_bits(rows, rng):
    for arm in range(len(ARMS)):
        same_arm = [row[arm] for row in rows]
        for row in same_arm:
            row["permuted"] = 0
        for i in range(len(ANCHORS)):
            bits = [(row["actual"] >> i) & 1 for row in same_arm]
            rng.shuffle(bits)
            for row, bit in zip(same_arm, bits):
                row["permuted"] |= bit << i


def generate(language):
    start = clock()
    t0 = time.process_time()
    menu = Menu(language)
    inputs = dict(menu.inputs)
    prior = used_truths(language, menu, inputs)
    donors = Donors(menu, prior)
    seed = SEEDS[language]
    donor_rng, chart_rng, placebo_rng, order_rng = (random.Random(seed + i) for i in range(1, 5))
    queue = [row for row in menu.long if row.rune >= 26 and row.word == 0]
    random.Random(seed).shuffle(queue)
    scan = iter(queue)
    setup = time.process_time() - t0
    fresh, ticket_rows, answers, trials = [], [], {}, {}
    for number in range(1, CASES + 1):
        started = time.process_time()
        counts = Counter()
        try:
            with budget(CPU_CAP):
                for _ in range(ATTEMPTS):
                    row = next(scan, None)
                    if row is None:
                        break
                    counts["starts_tried"] += 1
                    if overlaps_roster(row, prior):
                        counts["w248_excluded"] += 1
                    elif overlaps_roster(row, fresh):
                        counts["current_truth_excluded"] += 1
                    elif row.text not in menu.legal:
                        counts["unclean_truth"] += 1
                    else:
                        options = list(donors.legal_matches(row))
                        if not options:
                            counts["no_matched_donor"] += 1
                            continue
                        donor, homes = donor_rng.choice(options)
                        rows, answer = make_ticket(number, row, donor, homes, menu, chart_rng)
                        counts["distinct_donor_pool"] = len(options)
                        fresh.append(row)
                        ticket_rows.append(rows)
                        answers[number] = answer
                        break
        except Capped:
            counts["capped"] += 1
        trials[number] = dict(counts, seconds=time.process_time() - started)
    permute_bits(ticket_rows, placebo_rng)
    presented = [(arm, row) for rows in ticket_rows for arm, row in zip(ARMS, rows)]
    order_rng.shuffle(presented)
    packets = {}
    for n, (arm, row) in enumerate(presented, 1):
        key = f"{language}-{n:03}"
        packets[key] = row
        answers[row["ticket"]].setdefault("ids", {})[arm] = key
    write(OUT / f"packets_{language}.json", packets)
    write(OUT / f"answers_{language}.json", {
        "start": start, "end": clock(), "inputs": inputs, "legal_strings": len(menu.legal),
        "legal_placements": menu.index.counts["legal_placements"], "source_queue": len(queue),
        "setup_cpu_seconds": setup, "trials": trials, "answers": answers,
    })
    print(language, "generated", len(answers), "of", CASES, "tickets", flush=True)


def score(language):
    start = clock()
    t0 = time.process_time()
    menu = Menu(language)
    path = OUT / f"packets_{language}.json"
    packets = read(path)
    groups = defaultdict(list)
    for key, packet in packets.items():
        groups[packet["ticket"]].append((key, packet))
    setup = time.process_time() - t0
    scores, timing = {}, {}
    for number, group in groups.items():
        started = time.process_time()
        try:
            with budget(CPU_CAP):
                for key, packet in group:
                    scores[key] = menu.settings(packet)
        except Capped:
            for key, _ in group:
                scores[key] = None
        timing[number] = time.process_time() - started
    dest = OUT / f"candidate_sets_{language}.json"
    write(dest, scores)
    seal = {
        "language": language, "start": start, "end": clock(), "inputs": menu.inputs,
        "packets": fingerprint(path), "candidate_sets": fingerprint(dest),
        "protocol": fingerprint(OUT / "protocol_primary.md"),
        "scorer": fingerprint(HERE / "primary283.py"),
        "queries": len(packets), "settings": SETTINGS, "setup_cpu_seconds": setup,
        "ticket_cpu_seconds": timing,
    }
    write(RESULTS / f"seal_{language}.json", seal)
    print(language, "sealed", seal["queries"], "queries,", seal["candidate_sets"]["sha256"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "score"))
    parser.add_argument("language", choices=tuple(SEEDS))
    args = parser.parse_args()
    {"generate": generate, "score": score}[args.stage](args.language)
