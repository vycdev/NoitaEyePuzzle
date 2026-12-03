"""Freeze and score the W186 supplied-key synthetic copy experiment."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import subprocess
import sys
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
BOOK = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
OUT = ROOT / "results/work/W186"
NOTE = ROOT / "notes/work/WORK_W186.md"
MODULUS = 83
PERIODS = (17, 34)
CASES = 32
WINDOW = 96
LABELS = ("nominal", "block_permutation", "receiver_plus_one")
SEED_ROOT = "W186|primary-v1"

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "W151"))
from source import runos


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def seed(root, purpose, period, index):
    digest = sha256(f"{root}|{purpose}|{period}|{index}".encode()).digest()
    return Random(int.from_bytes(digest, "big"))


def write(path, data):
    path.write_text(json.dumps(data, separators=(",", ":"), sort_keys=True) + "\n")


def file_hash(path):
    return sha256(path.read_bytes()).hexdigest()


def word(key, start, width):
    return tuple(key[(start + offset) % len(key)] for offset in range(width))


def exceptional_menu(key, width):
    period = len(key)
    words = [word(key, start, width) for start in range(period)]
    return [[a, b, (b - a) % period] for a in range(period) for b in range(period)
            if a != b and words[a] == words[b]]


def keys(period, index, root=SEED_ROOT):
    rng = seed(root, "key", period, index)
    first = rng.randrange(period)
    second = (first + rng.randint(8, period - 8)) % period
    labels = rng.sample(range(MODULUS), period - 7)
    nominal = [-1] * period
    for i, value in enumerate(labels[:7]):
        nominal[(first + i) % period] = value
        nominal[(second + i) % period] = value
    filler = iter(labels[7:])
    nominal = [next(filler) if value == -1 else value for value in nominal]
    shuffled = nominal.copy()
    control = seed(root, "shuffle", period, index)
    permutation = control.sample(labels[:7], 7)
    while permutation == labels[:7]:
        permutation = control.sample(labels[:7], 7)
    for i, value in enumerate(permutation):
        shuffled[(second + i) % period] = value
    assert sorted(nominal) == sorted(shuffled)
    return [first, second], nominal, shuffled


def plan_for(period, index):
    block_starts, key, permuted = keys(period, index)
    menus = {width: exceptional_menu(key, width) for width in (6, 7)}
    assert [len(menu) for menu in menus.values()] == [4, 2]
    rng = seed(SEED_ROOT, "geometry", period, index)
    classes = [(width, off) for off in (False, True) for width in (6, 7) for _ in range(3)]
    rng.shuffle(classes)
    registrations = []
    for slot, (width, off) in enumerate(classes):
        if off:
            a, b, _ = rng.choice(menus[width])
        else:
            a = b = rng.randrange(period)
        multipliers = [k for k in (1, 2, 3) if k * period + b >= a + width + 1]
        base = slot * 5 * period
        registrations.append([base + a, base + rng.choice(multipliers) * period + b, width, off])
    return {"period": period, "index": index, "block_starts": block_starts,
            "key": key, "shuffled": permuted, "off_period_menu": menus, "sites": registrations}


def freeze():
    before = utc()
    cases = [plan_for(period, index) for period in PERIODS for index in range(CASES)]
    write(OUT / "plan.json", {"prepared_utc": before, "seed_root": SEED_ROOT, "cases": cases,
                            "book_sha256": file_hash(BOOK), "program_sha256": file_hash(Path(__file__)),
                            "protocol_sha256": file_hash(NOTE)})


class Donors:
    """Draw globally disjoint held-out source windows."""

    def __init__(self, root=SEED_ROOT):
        self.runes = {runo: "".join(words) for runo, words in runos(50) if runo >= 16}
        assert sorted(self.runes) == list(range(16, 51))
        self.alphabet = sorted(set("".join(self.runes.values())))
        assert len(self.alphabet) <= MODULUS
        self.ranks = dict(zip(self.alphabet, range(len(self.alphabet))))
        self.windows = [(runo, start) for runo, content in self.runes.items()
                        for start in range(0, len(content) - WINDOW + 1, WINDOW)]
        seed(root, "source-windows", 0, 0).shuffle(self.windows)
        self.unused = iter(self.windows)
        self.literals = set()

    def draw(self, rng, width):
        for runo, window in self.unused:
            start = window + rng.randrange(WINDOW - width + 1)
            donor = self.runes[runo][start:start + width]
            if donor not in self.literals:
                self.literals.add(donor)
                return [runo, window, start], [self.ranks[char] for char in donor]
        raise ValueError("Disjoint donor windows exhausted")


def differences(key, delay, sites):
    return [[(y - x) % MODULUS
             for x, y in zip(word(key, a, width), word(key, b + delay, width))]
            for a, b, width, _ in sites]


def equality(vectors):
    return [not any(vector) for vector in vectors]


def groups(sites):
    return {"all": list(range(len(sites))),
            "on": [i for i, (_, _, _, off) in enumerate(sites) if not off],
            "off": [i for i, (_, _, _, off) in enumerate(sites) if off],
            "width6": [i for i, (_, _, width, _) in enumerate(sites) if width == 6],
            "width7": [i for i, (_, _, width, _) in enumerate(sites) if width == 7]}


def selector(signatures, observed, subsets):
    return {subset: [label for label, proposal in zip(LABELS, signatures)
                     if all(proposal[i] == observed[i] for i in indices)]
            for subset, indices in subsets.items()}


def score_case(plan, donors):
    period, index, sites = plan["period"], plan["index"], plan["sites"]
    proposals = ((plan["key"], 0), (plan["shuffled"], 0), (plan["key"], 1))
    signatures = [equality(differences(key, delay, sites)) for key, delay in proposals]
    assert all(signatures[0])
    phase = [(b - a) % period == 0 for a, b, _, _ in sites]
    subsets = groups(sites)
    rng = seed(SEED_ROOT, "sources", period, index)
    draws = [donors.draw(rng, width) for _, _, width, _ in sites]
    filler = seed(SEED_ROOT, "filler", period, index)
    background = [filler.randrange(MODULUS) for _ in range(5 * period * len(sites))]
    results = {}
    for label, (actual_key, delay) in zip(LABELS, proposals):
        plain = background.copy()
        for (a, b, width, _), (_, donor) in zip(sites, draws):
            plain[a:a + width] = donor
            plain[b + delay:b + delay + width] = donor
        cipher = [(rank + actual_key[t % period]) % MODULUS for t, rank in enumerate(plain)]
        observed = [cipher[a:a + width] == cipher[b + delay:b + delay + width]
                    for a, b, width, _ in sites]
        results[label] = {
            "cipher_sha256": sha256(bytes(cipher)).hexdigest(),
            "plain_sha256": sha256(bytes(plain)).hexdigest(),
            "cipher_spans": [[cipher[a:a + width], cipher[b + delay:b + delay + width]]
                             for a, b, width, _ in sites],
            "observed": observed,
            "phase_score": sum(x == y for x, y in zip(phase, observed)),
            "word_score": sum(x == y for x, y in zip(signatures[0], observed)),
            "fits": selector(signatures, observed, subsets),
        }
    return {"period": period, "index": index, "sources": [at for at, _ in draws],
            "signatures": dict(zip(LABELS, signatures)), "phase_predictions": phase,
            "arms": results}


def summarize(plans, results):
    summaries = {}
    for period in PERIODS:
        cohort = [case for case in results if case["period"] == period]
        assert len(cohort) == CASES
        summary = {}
        for label in LABELS:
            arms = [case["arms"][label] for case in cohort]
            supported = {"on": 0, "off": 0}
            missed_legal = 0
            for case, arm in zip(cohort, arms):
                for is_on, prediction, actual in zip(case["phase_predictions"], case["signatures"][label],
                                                      arm["observed"]):
                    supported["on" if is_on else "off"] += actual
                    missed_legal += prediction and not actual
            summary[label] = {
                "supported": supported,
                "false_exclusions": missed_legal,
                "phase_score_hist": dict(Counter(arm["phase_score"] for arm in arms)),
                "word_score_hist": dict(Counter(arm["word_score"] for arm in arms)),
                "word_at_least_ten": sum(arm["word_score"] >= 10 for arm in arms),
                "exact_fits": {group: dict(Counter(",".join(arm["fits"][group]) or "none" for arm in arms))
                               for group in arms[0]["fits"]},
            }
        summary["passed"] = (
            all(summary[label]["false_exclusions"] == 0 for label in LABELS)
            and summary["nominal"]["word_at_least_ten"] >= 24
            and all(summary[label]["word_at_least_ten"] <= 2 for label in LABELS[1:])
        )
        summaries[period] = summary
    assert len(plans) == len(results)
    return summaries


def run():
    before, clock = utc(), perf_counter()
    planfile = OUT / "plan.json"
    frozen = json.loads(planfile.read_text())
    assert frozen["book_sha256"] == file_hash(BOOK)
    assert frozen["program_sha256"] == file_hash(Path(__file__))
    assert frozen["protocol_sha256"] == file_hash(NOTE)
    donors = Donors()
    results = [score_case(plan, donors) for plan in frozen["cases"]]
    summary = summarize(frozen["cases"], results)
    report = {"start_utc": before, "end_utc": utc(), "seconds": perf_counter() - clock,
              "plan_sha256": file_hash(planfile), "alphabet": donors.alphabet,
              "source_windows": len(donors.windows), "used_donors": len(donors.literals),
              "summary": summary, "cases": results}
    write(OUT / "primary.json", report)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "run"))
    stage = parser.parse_args().stage
    if stage == "freeze":
        freeze()
    else:
        run()
