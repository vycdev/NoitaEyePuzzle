"""Model-misspecification stress for W151's passing transfer contrast."""

import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, zip_longest
import json
from pathlib import Path
import random
from time import perf_counter

from primary import BULK, CLOCK_ARM, KEYS, NOTE, OUT, context, digest, load_donor, rows, utc, write, write_row
from source import Site
from experiment import CAP, REFERENCES, choose_donors, donor_closure, uniform_carrier
from phase import LABELS, LENGTHS, SPLIT, TEST, TRAIN, at_least, non_double, positions
from observable17 import build
from transfer import References, TransferCounter, clock_statistics, literal_statistics, literal_transfer


PREFIX = "W151|stress|geometry-repair|"
ALIASES = (17, 34)
CONTROLS = ("copy_only", "neither", "clock17_copies")
ARMS = ("copy_only", "clock17_copies", "clock34_copies", "neither", "relabelled")
VIEWS = ("plain", "oracle", "footprint", "partial")
METHODS = ("original_plain", "expanded_plain", "expanded_oracle", "expanded_footprint", "incomplete_oracle")


@dataclass(frozen=True)
class ExpandedDonor:
    base: object
    added: tuple
    relabelled_glyphs: tuple = ()

    @property
    def source(self):
        return self.base.source

    @property
    def sites(self):
        return self.base.sites + self.added

    @property
    def glyphs(self):
        return self.base.glyphs

    def labels(self):
        return (self.glyphs,) * 2 + (self.relabelled_glyphs or (self.glyphs,) * len(self.added))

    def cells(self):
        for site, values in zip(self.sites, self.labels()):
            for t, value in enumerate(values, site.start):
                yield (site.body, t), value


def possible_starts(runs, length, phase, alias):
    result = {}
    for body, intervals in enumerate(runs):
        early, late = [], []
        for lo, hi in intervals:
            for t in range(lo, hi - length + 1):
                if t % alias == phase:
                    if t + length <= SPLIT:
                        early.append(Site(body, t))
                    elif t >= SPLIT:
                        late.append(Site(body, t))
        result[body] = early, late
    return result


def extra_sites(donors, runs, alias, rng):
    first, second = donors
    anchor, receiver = first.sites
    if (receiver.start - anchor.start) % alias:
        return None
    size = len(first.glyphs)
    candidate = possible_starts(runs, size, anchor.start % alias, alias)
    occupied = [(site, len(d.glyphs)) for d in donors for site in d.sites]

    def compatible(site):
        return all(site.body != other.body or site.start + size < other.start or other.start + length < site.start
                   for other, length in occupied)

    selected = []
    for role in ("train", "train", "heldout"):
        if role == "train":
            excluded = {second.sites[0].body, *(site.body for site in selected)}
            legal = [site for body in TRAIN if body not in excluded
                     for side in candidate[body] for site in side if compatible(site)]
        else:
            legal = [site for body in TEST for side in candidate[body] for site in side if compatible(site)]
        if not legal:
            return None
        site = rng.choice(legal)
        selected.append(site)
        occupied.append((site, size))
    return tuple(selected)


def masked_uniform(donors, seed):
    rng = random.Random(seed)
    tracts = [[] for _ in LENGTHS]
    for donor in donors:
        for site, glyphs in zip(donor.sites, donor.labels()):
            tracts[site.body].append((site.start, glyphs))
    from experiment import fill_uniform
    result = []
    for length, seen in zip(LENGTHS, tracts):
        body = []
        for t, glyphs in sorted(seen):
            body.extend(fill_uniform(t - len(body), rng))
            body.extend(glyphs)
        body.extend(fill_uniform(length - len(body), rng))
        result.append(tuple(body))
    return tuple(result)


def with_copies(packet, donors):
    bodies = [list(body) for body in packet]
    for d in donors:
        for site, values in zip(d.sites, d.labels()):
            bodies[site.body][site.start:site.start + len(values)] = values
    return tuple(map(tuple, bodies))


def scramble(glyphs, count, rng):
    alphabet = sorted(set(glyphs))
    labels = []
    for _ in range(count):
        renaming = dict(zip(alphabet, rng.sample(range(LABELS), len(alphabet))))
        labels.append(tuple(renaming[label] for label in glyphs))
    return tuple(labels)


def forge(index, alias, runs, proposals, sources, stage, selected_arms):
    stem = f"{PREFIX}{stage}|{alias}|{index}"
    sites_rng = random.Random(stem + "|source")
    cases = {}
    decks = {}
    for attempt in range(CAP):
        base = choose_donors(True, proposals, sources, sites_rng)
        extra = extra_sites(base, runs, alias, sites_rng)
        if extra is None:
            continue
        donors = (ExpandedDonor(base[0], extra), ExpandedDonor(base[1], ()))
        packet = masked_uniform(donors, stem + f"|blank|{attempt}")
        if all(map(non_double, packet)):
            cases["copy_only"] = packet
            decks["copy_only"] = donors
            break
    else:
        raise TimeoutError("Expanded shared-source placement cap")
    for arm in selected_arms:
        if arm == "copy_only":
            continue
        if arm == "neither":
            cases[arm] = uniform_carrier((), random.Random(stem + "|neither"))
            decks[arm] = ()
            continue
        if arm == "relabelled":
            rng = random.Random(stem + "|scramble")
            alternate = (ExpandedDonor(base[0], extra, scramble(base[0].glyphs, len(extra), rng)), donors[1])
            for retry in range(CAP):
                packet = masked_uniform(alternate, stem + f"|scrambled_background|{retry}")
                if all(map(non_double, packet)):
                    cases[arm], decks[arm] = packet, alternate
                    break
            else:
                raise TimeoutError("Relabelled witness cap")
            continue
        rng = random.Random(stem + "|clock")
        for _ in range(CAP):
            packet = with_copies(build(CLOCK_ARM[arm], .70, rng), donors)
            if all(map(non_double, packet)):
                cases[arm], decks[arm] = packet, donors
                break
        else:
            raise TimeoutError("Clock donor boundary cap")
    return cases, decks


def read_expanded(data):
    return ExpandedDonor(load_donor(data["base"]), tuple(Site(**site) for site in data["added"]),
                         tuple(tuple(row) for row in data["relabelled_glyphs"]))


def check_placement(packet, cells, donors, alias):
    points = {}
    for i, d in enumerate(donors):
        size = len(d.glyphs)
        within = set()
        for index, (site, labels) in enumerate(zip(d.sites, d.labels())):
            for offset, label in enumerate(labels):
                position = site.start + offset
                assert position in cells[site.body]
                assert packet[site.body][position] == label
                assert (site.body, position) not in points
                points[site.body, position] = i
                within.add((site.body, position))
            assert site.start + size <= SPLIT or site.start >= SPLIT
            if i == 0:
                assert site.start % alias == d.sites[0].start % alias
            if not d.relabelled_glyphs or index < 2:
                assert labels == d.glyphs
            for a, b in combinations(range(size), 2):
                assert (labels[a] == labels[b]) == (d.source.donor[a] == d.source.donor[b])
        assert all((site.body, site.start - 1) not in within and
                   (site.body, site.start + size) not in within for site in d.sites)
    assert all(map(non_double, packet))
    if donors:
        x, y = donors
        assert x.source.donor != y.source.donor
        if x.source.runo == y.source.runo:
            assert all(not set(range(a, a + len(x.glyphs))).intersection(range(b, b + len(y.glyphs)))
                       for a in x.source.starts for b in y.source.starts)
        assert len(x.sites) == 5 and len(y.sites) == 2
        assert x.sites[0].body == 6 and x.sites[0].start + len(x.glyphs) <= SPLIT
        assert x.sites[1].body in (7, 8) and x.sites[1].start >= SPLIT
        assert x.sites[2].body in TRAIN and x.sites[3].body in TRAIN and x.sites[2].body != x.sites[3].body
        assert y.sites[0].body not in {x.sites[2].body, x.sites[3].body}
        assert x.sites[4].body in TEST
        all_sites = [(s, len(d.glyphs)) for d in donors for s in d.sites]
        assert all(a.body != b.body or a.start + sa < b.start or b.start + sb < a.start
                   for (a, sa), (b, sb) in combinations(all_sites, 2))
    return points


class StressCounter:
    def __init__(self, runs):
        self.counter = TransferCounter(positions(runs))

    def measure(self, packet, donors, alias, verify):
        ids = donor_closure(donors)
        base_ids = donor_closure(tuple(d.base for d in donors))
        removed = tuple(tuple(t for t in eligible if (b, t) not in ids)
                        for b, eligible in enumerate(self.counter.cells))
        expanded = self.counter.count(packet, ids)
        partial = self.counter.count(packet, base_ids)
        restricted = TransferCounter(removed).count(packet, {})
        counted = {"plain": expanded["plain"], "oracle": expanded["oracle"],
                   "footprint": restricted["plain"], "partial": partial["oracle"]}
        stats = {view: clock_statistics(table["all"]) for view, table in counted.items()}
        if verify:
            cells = self.counter.cells
            replay = check_placement(packet, cells, donors, alias)
            assert ids == replay
            check = literal_transfer(packet, cells, replay)
            assert check["plain"] == counted["plain"] and check["oracle"] == counted["oracle"]
            original = {key: family for key, family in replay.items() if any(
                key[0] == s.body and s.start <= key[1] < s.start + len(d.glyphs)
                for d in donors for s in d.base.sites)}
            assert original == base_ids
            assert literal_transfer(packet, cells, original)["oracle"] == counted["partial"]
            assert literal_transfer(packet, removed, {})["plain"] == counted["footprint"]
            for view in VIEWS:
                assert tuple(Fraction(*x) for x in stats[view]) == literal_statistics(counted[view]["all"])
        return stats, {view: table["all"] for view, table in counted.items()}


def support(records):
    samples = defaultdict(list)
    for row in records:
        index = 1 if row["arm"] == "clock17_copies" else 0
        for view in ("plain", "oracle", "footprint"):
            samples[row["alias"], row["arm"], view].append(row["scores"][view][index])
    assert all(len(values) == REFERENCES for values in samples.values())
    sort = {key: sorted(Fraction(*x) for x in values) for key, values in samples.items()}
    return samples, sort


def call(tails):
    phase, harmonic = tails
    return (34 if harmonic <= 10 else 17) if phase <= 10 else None


def infer(stats, earlier, broad):
    existing = [earlier.tail_counts(stats["plain"], "transfer", "plain", band) for band in (False, True)]
    limits = {"original_plain": (max(row[k] for row in existing for k in ("copy_only", "neither")),
                                 max(row["clock17_copies"] for row in existing))}
    samples, sorted_samples = broad
    for method, observed, reference in (("expanded_plain", "plain", "plain"),
                                        ("expanded_oracle", "oracle", "oracle"),
                                        ("expanded_footprint", "footprint", "footprint"),
                                        ("incomplete_oracle", "partial", "oracle")):
        tail_counts = {}
        for alias in ALIASES:
            for arm in CONTROLS:
                kind = int(arm == "clock17_copies")
                target = stats[observed][kind]
                key = alias, arm, reference
                values = sorted_samples[key]
                count = 1 + sum(at_least(x, target) for x in samples[key])
                assert count == len(values) + 1 - bisect_left(values, Fraction(*target))
                tail_counts[alias, arm] = count
        limits[method] = (max(n for (alias, arm), n in tail_counts.items() if arm != "clock17_copies"),
                          max(tail_counts[alias, "clock17_copies"] for alias in ALIASES))
    return {method: {"tails": t, "call": call(t)} for method, t in limits.items()}


def protocol_digest():
    return sha256(NOTE.read_text().split("### Follow-up B", 1)[1]
                  .split("### Follow-up C", 1)[0].split("## Results", 1)[0].encode()).hexdigest()


def generate():
    start, clock = utc(), perf_counter()
    _, sources, _, runs, proposals, _ = context()
    counter = StressCounter(runs)
    nr = nt = 0
    with (BULK / "stress_reference.jsonl").open("x") as references:
        for alias in ALIASES:
            for index in range(REFERENCES):
                if perf_counter() - clock > 1200:
                    raise TimeoutError("Expanded reference time cap")
                packets, registers = forge(index, alias, runs, proposals, sources, "ref", CONTROLS)
                for arm in CONTROLS:
                    scores, _ = counter.measure(packets[arm], registers[arm], alias, verify=index < 8)
                    write_row(references, {"alias": alias, "index": index, "arm": arm, "scores": scores})
                    nr += 1
    with ((BULK / "stress_packets.jsonl").open("x") as output,
          (BULK / "stress_oracle.jsonl").open("x") as oracle,
          (BULK / "stress_truth.jsonl").open("x") as truth):
        for alias in ALIASES:
            for index in range(KEYS):
                if perf_counter() - clock > 1200:
                    raise TimeoutError("Expanded generation time cap")
                cases, registers = forge(index, alias, runs, proposals, sources, "test", ARMS)
                order = list(ARMS)
                random.Random(f"{PREFIX}{alias}|{index}|order").shuffle(order)
                for arm in order:
                    key = sha256(f"{PREFIX}{alias}|{index}|{arm}".encode()).hexdigest()[:20]
                    write_row(output, {"case": key, "packet": cases[arm]})
                    write_row(oracle, {"case": key, "alias": alias, "donors": [asdict(d) for d in registers[arm]]})
                    write_row(truth, {"case": key, "alias": alias, "index": index, "arm": arm})
                    nt += 1
    write(OUT / "stress_generation.json", {"start_utc": start, "end_utc": utc(),
          "elapsed_seconds": perf_counter() - clock, "test_cases": nt, "references": nr, "replayed_references": 48,
          "protocol_sha256": protocol_digest(), "seed_prefix": PREFIX,
          "sha256": {name: digest(BULK / f"stress_{name}.jsonl")
                     for name in ("reference", "packets", "oracle", "truth")}})
    print(f"Sealed {nr} expanded references and {nt} test packets", flush=True)


def score():
    start, clock = utc(), perf_counter()
    _, _, _, runs, _, _ = context()
    old = References(rows(BULK / "transfer_reference.jsonl"))
    stress = support(rows(BULK / "stress_reference.jsonl"))
    generator = json.loads((OUT / "stress_generation.json").read_text())
    assert generator["protocol_sha256"] == protocol_digest()
    assert digest(BULK / "transfer_reference.jsonl") == json.loads(
        (OUT / "transfer_generation.json").read_text())["sha256"]["reference"]
    assert all(digest(BULK / f"stress_{name}.jsonl") == generator["sha256"][name]
               for name in ("reference", "packets", "oracle"))
    counter = StressCounter(runs)
    source = rows(BULK / "stress_packets.jsonl")
    annotations = rows(BULK / "stress_oracle.jsonl")
    scored = 0
    with (BULK / "stress_predictions.jsonl").open("x") as output:
        for row, oracle in zip_longest(source, annotations):
            if perf_counter() - clock + generator["elapsed_seconds"] > 1200:
                raise TimeoutError("Expanded suite hit its aggregate time cap")
            assert row["case"] == oracle["case"]
            donors = tuple(read_expanded(d) for d in oracle["donors"])
            statistics, counts = counter.measure(row["packet"], donors, oracle["alias"], verify=True)
            verdicts = infer(statistics, old, stress)
            write_row(output, {"case": row["case"], "counts": counts, "tests": verdicts})
            scored += 1
            if scored % 80 == 0:
                print(f"Scored and replayed {scored}/{len(ALIASES) * KEYS * len(ARMS)} expanded cases", flush=True)
    write(OUT / "stress_seal.json", {"start_utc": start, "end_utc": utc(), "elapsed_seconds": perf_counter() - clock,
          "scored": scored, "script_sha256": digest(Path(__file__)),
          "prediction_sha256": digest(BULK / "stress_predictions.jsonl")})


def evaluate():
    g = json.loads((OUT / "stress_generation.json").read_text())
    s = json.loads((OUT / "stress_seal.json").read_text())
    assert digest(BULK / "stress_predictions.jsonl") == s["prediction_sha256"]
    assert digest(BULK / "stress_truth.jsonl") == g["sha256"]["truth"]
    truth = {row["case"]: row for row in rows(BULK / "stress_truth.jsonl")}
    joined = [dict(row, **truth[row["case"]]) for row in rows(BULK / "stress_predictions.jsonl")]
    assert len(joined) == len(truth)
    result = {}
    for alias in ALIASES:
        result[alias] = {}
        for method in METHODS:
            by_arm = {}
            qualified = True
            for arm in ARMS:
                counts = Counter(row["tests"][method]["call"] for row in joined
                                 if row["arm"] == arm and row["alias"] == alias)
                by_arm[arm] = [counts[17], counts[34], counts[None]]
                assert sum(counts.values()) == KEYS
                hit = counts[CLOCK_ARM[arm]] >= 30 if arm in CLOCK_ARM else counts[None] >= 37
                qualified &= hit
            result[alias][method] = {"calls_17_34_abstain": by_arm, "qualified": qualified}
            print(alias, method, result[alias][method], flush=True)
    write(OUT / "stress.json", {"summary": result, "rows": joined})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "score", "evaluate"))
    {"generate": generate, "score": score, "evaluate": evaluate}[parser.parse_args().stage]()


if __name__ == "__main__":
    main()
