"""Replay rank-difference propagation for the broader W340 character profiles."""

import itertools
import json
import random
import subprocess
import time
from collections import Counter

import profile
import copies
import trial

FIELD = 83
WALL_CAP = 600
BROAD = ("punctuation_42", "digits_52")


def contained(target, left, right, field):
    remaining = target
    while left and remaining:
        digit = left & -left
        left ^= digit
        value = digit.bit_length() - 1
        remaining &= ~((right << value) | (right >> (field - value)))
    return remaining == 0


def modular_closure_replay(events, alphabet, field, status, steps, deadline):
    all_nonzero = (1 << field) - 2
    rows = [[1 if a == b else all_nonzero for b in range(field)] for a in range(field)]
    for previous, current, tick in events:
        # Directly enumerate the allowed difference between the two chart
        # ranks, once in each orientation.
        rows[previous][current] &= sum(1 << d for d in range(field) if (d - tick) % field in alphabet)
        if previous != current:
            rows[current][previous] &= sum(1 << d for d in range(field) if (-d - tick) % field in alphabet)
    if any(not domain for row in rows for domain in row):
        assert status == "initial" and not steps
        return "initial"
    assert status != "initial"
    for i, (a, via, b) in enumerate(steps):
        assert 0 <= a < b < field and 0 <= via < field and via not in (a, b)
        left, right = rows[a][via], rows[via][b]
        # Enumerate target residues independently, using reflection and
        # translated masks to ask whether a decomposition exists.
        opposites = sum(1 << ((-d) % field) for d in range(field) if right & (1 << d))
        target = rows[a][b]
        narrowed = 0
        reflected = 0
        for d in range(1, field):
            if target & (1 << d) and left & ((opposites << d) | (opposites >> (field - d))):
                narrowed |= 1 << d
                reflected |= 1 << (field - d)
        assert narrowed != target
        rows[a][b], rows[b][a] = narrowed, reflected
        if not narrowed:
            assert status == "empty" and i + 1 == len(steps)
            return "empty"
        if time.perf_counter() > deadline:
            return "replay_cap"
    assert status in ("fixed", "cap")
    if status == "cap":
        return "cap"
    # A positive intersection test at a,via,b can be skipped when the two
    # operand sets exceed the field size, by the pigeonhole principle.
    sizes = [[bin(domain).count("1") for domain in row] for row in rows]
    for a in range(field):
        if time.perf_counter() > deadline:
            return "replay_cap"
        for b in range(a + 1, field):
            domain = rows[a][b]
            for via in range(field):
                if via == a or via == b:
                    continue
                if sizes[a][via] + sizes[via][b] <= field:
                    assert contained(domain, rows[a][via], rows[via][b], field)
    return "fixed"


def synthetic():
    cases = []
    for field in (5, 7):
        permutations = list(itertools.permutations(range(field)))
        for case in range(120):
            rng = random.Random(f"W340/consistency/tiny/{field}/{case}")
            allowed = set(rng.sample(list(range(field)), rng.randrange(2, field)))
            chart = rng.sample(list(range(field)), field)
            words = {rank: label for label, rank in enumerate(chart)}
            events = []
            lawful = case % 2 == 0
            for _ in range(rng.randrange(12, 24)):
                a, drift = rng.randrange(field), rng.randrange(field)
                p = rng.choice(sorted(allowed)) if lawful else rng.randrange(field)
                events.append((a, words[(chart[a] + p + drift) % field], drift))
            feasible = any(all((inv[b] - inv[a] - k) % field in allowed for a, b, k in events)
                           for inv in permutations)
            assert not lawful or feasible
            cases.append((f"tiny_{field}_{case}", field, allowed, events, events, feasible))
    for case in range(24):
        rng = random.Random(f"W340/consistency/positive/{case}")
        route = ("printed", "reversed", "alternating")[case % 3]
        config = copies.Routing(route, rng.randrange(2 if route == "alternating" else 30),
                                1 + (case // 3) % 2, route != "alternating" and bool((case // 6) % 2))
        name = BROAD[case % 2]
        allowed = profile.PROFILE_RANKS[name]
        inverse = rng.sample(list(range(FIELD)), FIELD)
        old_space = inverse.index(29)
        inverse[66], inverse[old_space] = inverse[old_space], inverse[66]
        text, headers = {}, {}
        for i, body in enumerate(trial.NAMES):
            prose = " " + trial.PLANT_TEXT[i] + (" 1907." if name == "digits_52" else "")
            text[body] = [trial.ALPHABET.index(c) for c in prose if c in profile.PROFILES[name]]
            headers[body] = [i] if config.start == 1 else [i, 66]
        raw = copies.encode_source(text, inverse, config, (1, 3), dict.fromkeys(trial.NAMES, (0, 0)),
                                   FIELD, headers)
        assert all(seq[1] == 66 for seq in raw.values())
        layout = trial.synthetic_rows(raw)
        a = list(itertools.chain.from_iterable(profile.forward_events(raw, config).values()))
        b = list(itertools.chain.from_iterable(profile.physical_events(layout, config).values()))
        assert a == b
        cases.append((f"bilingual_{case}", FIELD, allowed, a, b, True))
    return cases


def eye_cases():
    source = json.loads((trial.RESULTS / "profile.json").read_text(encoding="utf-8"))
    assert source["computed"] == source["declarations"] == 244 and source["replayed"] == 7320
    detail = json.loads((trial.ROOT / source["detailed_bounds"]["path"]).read_text(encoding="utf-8"))
    raw, physical, chart = trial.read_eye()
    lookup = {value: i for i, value in enumerate(chart)}
    cases, counts = [], Counter()
    for i, row in enumerate(detail):
        cfg = copies.Routing(**row["config"])
        eligible = [name for name in BROAD if row["profiles"][name]["all"]["total_bound"] == 0]
        if eligible:
            a = profile.forward_events(raw, cfg)
            b = profile.physical_events(physical, cfg)
            assert a == b
            main_events = [(lookup[g], lookup[h], k) for events in a.values() for g, h, k in events]
            ref_events = [(lookup[g], lookup[h], k) for events in b.values() for g, h, k in events]
            for name in eligible:
                cases.append(([i, name], FIELD, profile.PROFILE_RANKS[name], main_events, ref_events, None))
                counts[name] += 1
    assert counts == {"punctuation_42": 102, "digits_52": 146}
    return cases


def run_cases(label, cases, deadline):
    path = trial.BULK / f"profile_closure_{label}.input"
    traces = trial.BULK / f"profile_closure_{label}.trace"
    with path.open("w", encoding="ascii") as file:
        for _, field, allowed, events, _, _ in cases:
            print(field, len(events), len(allowed), file=file)
            print(*sorted(allowed), file=file)
            for event in events:
                print(*event, file=file)
    remaining = max(1, deadline - time.perf_counter())
    with path.open(encoding="ascii") as file, traces.open("w", encoding="ascii") as out:
        subprocess.run([trial.BULK / "profile_closure", str(remaining / 2)], stdin=file, stdout=out,
                       check=True, timeout=remaining + 1)
    results = []
    with traces.open(encoding="ascii") as file:
        for name, field, allowed, _, events, feasible in cases:
            if time.perf_counter() > deadline:
                results.append({"case": name, "status": "unexamined", "feasible_tiny": feasible})
                continue
            summary = file.readline()
            if not summary:
                results.append({"case": name, "status": "unexamined", "feasible_tiny": feasible})
                continue
            status, n = summary.split()
            steps = [tuple(map(int, file.readline().split())) for _ in range(int(n))]
            verified = modular_closure_replay(events, allowed, field, status, steps, deadline)
            assert not feasible or verified not in ("initial", "empty")
            results.append({"case": name, "status": verified, "steps": len(steps), "feasible_tiny": feasible})
    return results, trial.pin(traces)


def run():
    started = time.perf_counter()
    started_utc = trial.utc()
    deadline = started + WALL_CAP
    control, control_traces = run_cases("controls", synthetic(), deadline)
    control_outcomes = Counter(r["status"] for r in control)
    assert not ({"cap", "replay_cap", "unexamined"} & control_outcomes.keys())
    assert all(r["status"] == "fixed" for r in control if r["case"].startswith("bilingual"))
    print(json.dumps({"control_outcomes": control_outcomes}), flush=True)
    eyes, eye_traces = run_cases("eye", eye_cases(), deadline)
    summaries = {key: Counter(row["status"] for row in eyes if row["case"][1] == key) for key in BROAD}
    report = {
        "started_utc": started_utc, "finished_utc": trial.utc(), "wall_seconds": time.perf_counter() - started,
        "controls": control, "control_traces": control_traces, "eyes": eyes, "eye_traces": eye_traces,
        "eye_summary": summaries, "code": [trial.pin(trial.ROOT / "scripts/work/W340" / filename)
                       for filename in ("closure.py", "profile_closure.cpp", "profile.py")],
    }
    trial.save(trial.RESULTS / "profile_closure.json", report)
    print(json.dumps({"wall_seconds": report["wall_seconds"], "eye_summary": summaries}))


if __name__ == "__main__":
    run()
