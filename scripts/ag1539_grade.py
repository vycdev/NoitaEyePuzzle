"""Seal answer-free puzzle picks and row agreements, then evaluate them."""
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
import json
import statistics

from bg1535_run import verify_certificate
from cl1466_engine import load_case
from ds1484_packets import replay
from lr1434_score import Model
import pf1474_select as c1
from sc1409_replay_io import pin, read, write

WORK = Path("generated/ag1539")
OUT = Path("results/agree360_1539_20261121")
PLANTS = ("EN-A", "EN-B", "P4")
SHUFFLE = "shuffle"
BACKENDS = ("kissat404", "maplechrono", "glucose42")
EAGER = "E+P"
MINIMUM = 1007
FLOOR = -2.46
CONTROL_SEEDS = dict(zip(PLANTS, (153901, 153902, 153903), strict=True))
GIB = 1 << 30


def packet(label):
    return WORK / "inputs" / f"{label}.txt"


def root(label):
    return WORK / "inputs" / f"{label}.root.json"


def answer(label):
    return WORK / "answers" / f"{label}.json"


def certificates(name):
    return WORK / "certificates" / f"{name}.jsonl"


def complete_lines(path):
    if path.exists():
        with path.open() as stream:
            for line in stream:
                if not line.endswith("\n"):
                    break
                yield json.loads(line)


def select(name, label, engine, timing, pins=()):
    """Replay admitted witnesses and apply the unchanged C1 selector."""
    c1.ASSETS = WORK / "assets"
    case = load_case(packet(label))
    raw_path = WORK / "outputs" / f"{name}.json"
    if engine == EAGER:
        raw = read(raw_path) if raw_path.exists() else {}
        startup = raw.get("solver_startup_seconds", 0)
        records = raw.get("certificates", ())
        assert not raw.get("replay_rejections", 0)
    else:
        raw_path = WORK / f"{name}.state.json"
        raw = read(raw_path) if raw_path.exists() else {}
        startup = 0
        records = list(complete_lines(certificates(name)))
    status = {"time": "CAPPED", "memory": "MEMORY"}.get(timing["watchdog"],
              raw.get("status", "NO_RESULT") if timing["returncode"] == 0 else "CRASH")
    entries, accepted, seen = [], [], set()
    scorer = Model(case)
    for row in records:
        if row["seconds"] + startup > timing["budget_seconds"] or row["peak_rss_bytes"] >= 4 * GIB:
            continue
        verify_certificate(case, row)
        key = row["witness"]
        flat = c1.verify_key(case, key)
        assert len(flat) == 1027 and flat not in seen
        assert all(key["T"][letter] == move for letter, move in pins)
        seen.add(flat)
        entries.append(dict(rank=len(entries) + 1, flat=flat, witness=key,
                            text_sha256=row["text_sha256"], old4=scorer.score(key["plaintext"], 4),
                            S=scorer.score(key["plaintext"], 5)))
        accepted.append(row)
    assert len(accepted) <= 400
    pool = c1.Pool(packet(label), case, entries, {})
    chosen, rule = c1.choose_c1(pool, c1.ranked(pool))
    retained = certificates(name) if engine != EAGER else None
    if engine == EAGER:
        retained = certificates(name)
        with retained.open("w") as stream:
            for row in accepted:
                stream.write(json.dumps(row, separators=(",", ":")) + "\n")
    elif retained.exists():
        # Discard any incomplete tail or out-of-budget occurrence from the raw append stream.
        with retained.open("w") as stream:
            for row in accepted:
                stream.write(json.dumps(row, separators=(",", ":")) + "\n")
    stats = dict(label=label, engine=engine, status=status, timing=timing, certificates=len(entries),
                 messages_replayed=9 * len(entries),
                 first_certificate_seconds=accepted[0]["seconds"] + startup if accepted else None,
                 certificate_file=pin(retained) if retained.exists() else None,
                 solver_snapshot=pin(raw_path) if raw_path.exists() else None,
                 readable_pool=sum(row["old4"] >= FLOOR for row in entries),
                 C1_rule=rule, C1_pick_sha256=chosen["text_sha256"] if chosen else None)
    return stats, entries, chosen


def agreement(arms):
    counts = Counter()
    solvers = defaultdict(set)
    total = 0
    for stats, entries, _ in arms:
        for entry in entries:
            total += 1
            for letter, row in enumerate(entry["witness"]["T"]):
                pair = (letter, tuple(row))
                counts[pair] += 1
                solvers[pair].add(stats["engine"])
    rows = [dict(letter=letter, row=list(row), count=count, solvers=sorted(solvers[letter, row]),
                 agreed=4 * count >= 3 * total and len(solvers[letter, row]) >= 3)
            for (letter, row), count in sorted(counts.items())]
    pins = [[item["letter"], item["row"]] for item in rows if item["agreed"]]
    assert len({letter for letter, _ in pins}) == len(pins)
    return dict(certificates=total, rows=rows, pins=pins)


def calibrate(label, sealed, truth):
    agreed, other = ([item for item in sealed["rows"] if item["agreed"] == flag] for flag in (True, False))

    def is_true(row):
        return row["row"] == truth["T"][row["letter"]]

    n = len(agreed)
    true = sum(map(is_true, agreed))
    control_true = [is_true(row) for row in other]
    control = []
    if n and n <= len(other):
        rng = Random(CONTROL_SEEDS[label])
        control = [sum(rng.sample(control_true, n)) for _ in range(200)]
    p95 = sorted(control)[189] if control else None
    return dict(agreed=n, agreed_true=true, agreed_fraction=true / n if n else None,
                other=len(other), other_true=sum(control_true),
                other_fraction=sum(control_true) / len(other) if other else None,
                control_seed=CONTROL_SEEDS[label], control_draws=len(control),
                control_true_counts=control, control_mean=statistics.mean(control) / n if control else None,
                control_p95=p95 / n if control else None,
                gate=n >= 6 and 10 * true >= 9 * n and p95 is not None and true > p95)


def grade(selected):
    stats, entries, chosen = selected
    label = stats["label"]
    truth = replay(load_case(packet(label)).packet(), read(answer(label))) if label != SHUFFLE else None

    def correct(entry):
        return sum(a == b for a, b in zip(entry["flat"], truth, strict=True))

    eligible = stats["status"] in {"UNSAT_ROOT", "UNSAT", "EXHAUSTED", "CAPPED", "TEXT_LIMIT"}
    best = max((correct(row) for row in entries), default=None) if truth is not None else None
    picked = correct(chosen) if chosen and truth is not None else None
    return dict(stats, best_correct=best, C1_correct=picked, evaluable=eligible,
                hit=eligible and picked is not None and picked >= MINIMUM,
                wrong_pick=chosen is not None and (picked is None or picked < MINIMUM),
                shuffle_silent=eligible and chosen is None if label == SHUFFLE else None)


def seal(stage, selections):
    write(OUT / f"{stage}_SEAL.json", {name: selected[0] for name, selected in selections.items()})
