"""Generate, seal, audit, and then grade the W153 repair component screen."""

import argparse
import hashlib
from itertools import combinations, product
import random
import resource
import signal
import subprocess
import sys
import unicodedata
from pathlib import Path
from time import perf_counter, process_time

W133 = Path(__file__).resolve().parent.parent / "W133"
sys.path.insert(0, str(W133))

from packets import BOOKS, ROOT, digest, draw_windows, dump, load
from repair import Problem, make_plant, packet, physical_replay
from run import census_input, check_witness


GENERATED = ROOT / "generated/work_W153"
RESULTS = ROOT / "results/work/W153"
PUBLIC = GENERATED / "public.json"
ANSWERS = GENERATED / "answers.json"
FORECASTS = GENERATED / "forecasts.json"
AUDIT = GENERATED / "audit.json"
SEAL = GENERATED / "seal.json"
CENSUS = GENERATED / "physical_census"
ARMS = ("clean", "one", "two", "three")
EN_RUNES = "XXXI XXXII XXXIII XXXIV XXXV XXXVI XXXVII XXXVIII XXXIX XL XLI".split()
FI_RUNES = (
    "Yhdesneljättä Kahdesneljättä Kolmasneljättä Neljäsneljättä Viidesneljättä "
    "Kuudesneljättä Seitsemäsneljättä Kahdeksasneljättä Yhdeksäsneljättä "
    "Neljäskymmenes Yhdesviidettä"
).split()
CPU_LIMIT = 2400


def rng_for(*parts):
    seed = hashlib.sha256("/".join(map(str, ("W153", *parts))).encode("ascii")).digest()
    return random.Random(int.from_bytes(seed, "big"))


def read_book(edition):
    filename, expected_hash, alphabet = BOOKS[edition]
    raw = (ROOT / "data/reference_texts" / filename).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected_hash
    lines = unicodedata.normalize("NFC", raw.decode("utf-8")).splitlines()
    headings = [f"RUNE {name}." for name in EN_RUNES] if edition == "EN" else [
        f"{name} runo" for name in FI_RUNES
    ]
    boundaries = [next(i for i, line in enumerate(lines) if line.strip() == heading)
                  for heading in headings]
    assert boundaries == sorted(set(boundaries))
    digit = {letter: i % 4 for i, letter in enumerate(alphabet)}
    runes = {}
    for rune, (lo, hi) in enumerate(zip(boundaries, boundaries[1:]), 31):
        body = lo + 1
        if edition == "EN":
            body = next(i for i in range(body, hi) if lines[i].strip()) + 1
        runes[rune] = [(digit[letter], i + 1)
                       for i in range(body, hi) for letter in lines[i].upper() if letter in digit]
    return runes


def key_for(q, prefix):
    rng = rng_for(*prefix, "key")
    chart = rng.sample(range(q), q)
    slopes = rng.sample(range(1, q), 4) if q == 83 else [rng.randrange(1, q) for _ in range(4)]
    selectors = rng.sample(range(1, q), 4)
    resets = [rng.randrange(q) for _ in range(2)]
    return chart, slopes, selectors, resets


def presentations(q, prefix, actions, sources):
    width = 20 if q == 83 else 5
    right_disclosed = 26 if q == 83 else 7
    chart, slopes, selectors, resets = key_for(q, prefix)
    plant = make_plant(q, slopes, chart, selectors, resets, actions)
    answers = dict(plant, sources=sources, actions=actions, packet_ids={})
    for edits, arm in enumerate(ARMS):
        rng = rng_for(*prefix, arm)
        reported = list(actions[1])
        errors = []
        for site in rng.sample(range(width), edits):
            reported[site] = rng.choice([j for j in range(4) if j != reported[site]])
            errors.append((site, actions[1][site], reported[site]))
        ident = hashlib.sha256("/".join(map(str, ("W153", *prefix, arm))).encode()).hexdigest()[:16]
        proposal = packet(ident, "input", q, slopes, [actions[0], reported],
                          plant["emissions"], width)
        proposal["windows"][1]["seen"] = plant["emissions"][1][:right_disclosed]
        answers["packet_ids"][arm] = {"id": ident, "errors": sorted(errors)}
        yield proposal, answers


def generate():
    public = []
    answers = {}
    for edition in BOOKS:
        windows = list(draw_windows(read_book(edition), 16, rng_for(edition, "source")))
        for i in range(8):
            sources = windows[2 * i:2 * i + 2]
            for entry, answer in presentations(83, (edition, i),
                                               [source["actions"] for source in sources], sources):
                public.append(entry)
                answers[f"{edition}{i}"] = answer
    for i in range(16):
        rng = rng_for("F5", i, "actions")
        actions = [[rng.randrange(4) for _ in range(10)] for _ in range(2)]
        for entry, answer in presentations(5, ("F5", i), actions, []):
            public.append(entry)
            answers[f"F5/{i}"] = answer
    public.sort(key=lambda entry: entry["case"])
    assert len({entry["case"] for entry in public}) == 128
    dump(PUBLIC, public)
    dump(ANSWERS, answers)
    print(f"Generated {len(public)} public packets and a separate evaluator file.", flush=True)


def menu(actions, width, radius=2):
    for edits in range(radius + 1):
        for sites in combinations(range(width), edits):
            options = [[digit for digit in range(4) if digit != actions[site]] for site in sites]
            for replacements in product(*options):
                candidate = list(actions)
                for site, digit in zip(sites, replacements):
                    candidate[site] = digit
                yield tuple(candidate)


def lex_menu(actions, budget, prefix=()):
    if not actions:
        yield prefix
        return
    first, *rest = actions
    for digit in range(4):
        cost = digit != first
        if cost <= budget:
            yield from lex_menu(rest, budget - cost, (*prefix, digit))


def independent_menu(actions, width):
    prefix, suffix = actions[:width], actions[width:]
    if width == 5:
        prefixes = (trial for trial in product(range(4), repeat=width)
                    if sum(a != b for a, b in zip(prefix, trial)) <= 2)
    else:
        prefixes = lex_menu(prefix, 2)
    return [(*trial, *suffix) for trial in prefixes]


def with_right(entry, actions, length):
    left, right = entry["windows"]
    return {
        **entry,
        "windows": [left, {"actions": list(actions), "seen": right["seen"][:length]}],
    }


def predicted_positions(entry):
    return range(len(entry["windows"][1]["seen"]), len(entry["windows"][1]["actions"]))


def consensus(rows, width):
    if not rows:
        return [None] * width
    return [names[0] if all(name == names[0] for name in names) else None
            for names in zip(*rows)]


def solve_row(entry, length, candidates):
    survivors = {}
    for index, actions in enumerate(candidates):
        revised = with_right(entry, actions, length)
        result = Problem(revised, (0, 1)).solve()
        if result["status"] == "SAT":
            survivors[index] = {
                "right_forecasts": result["forecasts"][1],
                "witnesses": result["witnesses"],
                "dimension": result["dimension"],
            }
    horizon_start = len(entry["windows"][1]["seen"])
    horizon_end = len(entry["windows"][1]["actions"])
    pooled = consensus([row["right_forecasts"][horizon_start - length:]
                        for row in survivors.values()], horizon_end - horizon_start)
    return {
        "feasibility": "".join("1" if index in survivors else "0" for index in range(len(candidates))),
        "survivors": survivors,
        "pooled": pooled,
    }


def solve(entries):
    rows = {}
    for index, entry in enumerate(entries, start=1):
        left, right = entry["windows"]
        width = len(left["seen"])
        candidates = sorted(menu(right["actions"], width))
        assert len(candidates) == (1771 if entry["q"] == 83 else 106)
        assert candidates == independent_menu(right["actions"], width)
        rows[entry["case"]] = {length: solve_row(entry, length, candidates)
                              for length in (width, len(right["seen"]))}
        if index % 16 == 0:
            print(f"Solved {index}/{len(entries)} presentations at both disclosures.", flush=True)
    return rows


def cpu_seconds():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime


def run_census(entries, deadline):
    remaining = int(deadline - cpu_seconds())
    if remaining < 1:
        raise TimeoutError("combined solve and audit CPU budget")

    def cap_child():
        resource.setrlimit(resource.RLIMIT_CPU, (remaining, remaining))

    result = subprocess.run([CENSUS], input=census_input(entries), text=True, capture_output=True,
                            preexec_fn=cap_child, check=True)
    lines = result.stdout.splitlines()
    assert len(lines) == len(entries)
    return lines


def audit(entries, rows, deadline):
    census_cases = []
    checks = []
    counts = {"f5_candidates": 0, "f83_survivors": 0, "f83_pruned": 0,
              "f83_witnesses": 0, "f83_emissions": 0}
    for entry in entries:
        left, right = entry["windows"]
        width = len(left["seen"])
        candidates = independent_menu(right["actions"], width)
        for length_text, row in rows[entry["case"]].items():
            length = int(length_text)
            assert len(candidates) == len(row["feasibility"])
            retained = {int(index): saved for index, saved in row["survivors"].items()}
            rejected = [i for i, value in enumerate(row["feasibility"]) if value == "0"]
            legal = [i for i, value in enumerate(row["feasibility"]) if value == "1"]
            assert legal == list(retained)
            if entry["q"] == 5:
                indices = range(len(candidates))
                counts["f5_candidates"] += len(candidates)
            else:
                counts["f83_survivors"] += len(legal)
                assert len(rejected) >= 6
                indices = sorted(legal + rejected[:6])
                counts["f83_pruned"] += 6
            for index in indices:
                revised = with_right(entry, candidates[index], length)
                census_cases.append(revised)
                saved = retained.get(index)
                checks.append((entry["case"], length, index, saved))
                if saved and entry["q"] == 83:
                    for witness in saved["witnesses"]:
                        counts["f83_emissions"] += check_witness(revised, (0, 1), witness)
                        counts["f83_witnesses"] += 1

    comparisons = []
    results = run_census(census_cases, deadline)
    assert len(census_cases) == len(checks) == len(results)
    for entry, check, joint in zip(census_cases, checks, results):
        ident, length, index, saved = check
        if joint == "CAP":
            raise TimeoutError(f"W133 census capped at {ident}/{length}/{index}")
        models, *forecasts = map(int, joint.split())
        assert bool(models) == (saved is not None), (ident, length, index, joint)
        if saved:
            names = [glyph if glyph >= 0 else None for glyph in forecasts]
            right_positions = predicted_positions(entry)
            right = names[-len(right_positions):] if right_positions else []
            assert right == saved["right_forecasts"], (ident, length, index, right, saved)
        comparisons.append([ident, length, index, joint])
    return {"counts": counts, "census": comparisons}


def trial():
    def expired(_signal, _frame):
        raise TimeoutError("combined solve and audit CPU budget")

    first_cpu = cpu_seconds()
    first_wall = perf_counter()
    signal.signal(signal.SIGPROF, expired)
    signal.setitimer(signal.ITIMER_PROF, CPU_LIMIT)
    try:
        entries = load(PUBLIC)
        rows = solve(entries)
        elapsed = {"solve_cpu_seconds": cpu_seconds() - first_cpu,
                   "solve_wall_seconds": perf_counter() - first_wall}
        dump(FORECASTS, {"rows": rows, **elapsed})
        seal = {"public_sha256": digest(PUBLIC), "forecasts_sha256": digest(FORECASTS)}
        dump(SEAL, seal)
        print(f"Sealed {len(rows)} forecast menus at both disclosures.", flush=True)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    resume_audit(0)


def resume_audit(prior_audit_seconds):
    first_cpu = cpu_seconds()
    first_wall = perf_counter()
    seal = load(SEAL)
    assert seal == {"public_sha256": digest(PUBLIC), "forecasts_sha256": digest(FORECASTS)}
    data = load(FORECASTS)
    spent = data["solve_cpu_seconds"] + prior_audit_seconds
    available = CPU_LIMIT - spent
    if available <= 0:
        raise TimeoutError("combined solve and audit CPU budget")

    def expired(_signal, _frame):
        raise TimeoutError("combined solve and audit CPU budget")

    signal.signal(signal.SIGPROF, expired)
    signal.setitimer(signal.ITIMER_PROF, available)
    try:
        audited = audit(load(PUBLIC), data["rows"], first_cpu + available)
        audit_cpu = cpu_seconds() - first_cpu
        audit_wall = perf_counter() - first_wall
        if audit_cpu >= available:
            raise TimeoutError("combined solve and audit CPU budget")
        dump(AUDIT, {
            **audited, "seal": seal, "interrupted_audit_cpu_upper_bound": prior_audit_seconds,
            "solve_cpu_seconds": data["solve_cpu_seconds"], "solve_wall_seconds": data["solve_wall_seconds"],
            "audit_cpu_seconds": audit_cpu, "audit_wall_seconds": audit_wall,
            "trial_cpu_seconds": spent + audit_cpu,
            "trial_wall_seconds": data["solve_wall_seconds"] + prior_audit_seconds + audit_wall,
        })
        print(f"Audited {audited['counts']} under the combined CPU cap.", flush=True)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)


def verified_inputs():
    seal = load(SEAL)
    assert seal == {"public_sha256": digest(PUBLIC), "forecasts_sha256": digest(FORECASTS)}
    audited = load(AUDIT)
    assert audited["seal"] == seal
    return load(PUBLIC), load(FORECASTS)["rows"], audited


def grade():
    entries, rows, audit_record = verified_inputs()
    public = {entry["case"]: entry for entry in entries if entry["q"] == 83}
    answers = load(ANSWERS)
    graded = {}
    for name, truth in answers.items():
        if name.startswith("F5/"):
            continue
        actual = truth["actions"]
        source = [{k: v for k, v in row.items() if k != "actions"} for row in truth["sources"]]
        graded[name] = {"source": source, "arms": {}}
        for error_count, arm in enumerate(ARMS):
            detail = truth["packet_ids"][arm]
            entry = public[detail["id"]]
            for i, window in enumerate(entry["windows"]):
                replay = physical_replay(83, entry["slopes"], truth["selectors"], truth["chart"],
                                         actual[i], truth["resets"][i])
                assert replay == truth["emissions"][i]
                assert replay[:len(window["seen"])] == window["seen"]
            right = entry["windows"][1]["actions"]
            errors = [[i, a, b] for i, (a, b) in enumerate(zip(actual[1], right)) if a != b]
            assert entry["windows"][0]["actions"] == actual[0]
            assert errors == detail["errors"] and len(errors) == error_count
            assert all(site < 20 and a in range(4) and b in range(4) for site, a, b in errors)
            row = {"id": detail["id"], "errors": errors, "rounds": {}}
            candidates = independent_menu(right, 20)
            true_sequence = tuple(actual[1])
            expect = candidates.index(true_sequence) if true_sequence in candidates else None
            assert (expect is None) == (arm == "three")
            for length, branch in rows[detail["id"]].items():
                retained = list(map(int, branch["survivors"]))
                unique = retained[0] if len(retained) == 1 else None
                named = [[t, name, actual_name] for t, (name, actual_name) in enumerate(
                    zip(branch["pooled"], truth["emissions"][1][26:]), start=26) if name is not None]
                row["rounds"][length] = {
                    "survivors": retained, "true_index": expect,
                    "true_retained": expect in retained if expect is not None else None,
                    "correct_unique": unique is not None and unique == expect,
                    "wrong_unique": unique is not None and unique != expect,
                    "excluded": not retained, "named": named,
                }
            graded[name]["arms"][arm] = row
    summary = {}
    for length in ("20", "26"):
        summary[length] = {}
        for arm in ARMS:
            cases = [case["arms"][arm]["rounds"][length] for case in graded.values()]
            names = [item for case in cases for item in case["named"]]
            summary[length][arm] = {
                "true_retained": sum(case["true_retained"] is True for case in cases),
                "correct_unique": sum(case["correct_unique"] for case in cases),
                "wrong_unique": sum(case["wrong_unique"] for case in cases),
                "excluded": sum(case["excluded"] for case in cases),
                "survivors": sum(len(case["survivors"]) for case in cases),
                "named": len(names), "right_names": sum(actual == forecast for _, forecast, actual in names),
            }
    primary = summary["26"]
    qualifies = (
        all(primary[arm]["true_retained"] == 16 and primary[arm]["correct_unique"] >= 12 for arm in ARMS[:3])
        and primary["three"]["excluded"] >= 12
        and all(primary[arm]["wrong_unique"] == 0 for arm in ARMS)
    )
    manifest = {path.name: {"sha256": digest(path), "bytes": path.stat().st_size}
                for path in (PUBLIC, ANSWERS, FORECASTS, SEAL, AUDIT)}
    dump(RESULTS / "screen.json", {
        "qualified": qualifies, "summary": summary, "cases": graded, "manifest": manifest,
        "audit": {key: value for key, value in audit_record.items() if key != "census"},
    })
    print(f"Qualified={qualifies}; summary={summary}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "trial", "audit", "grade"))
    parser.add_argument("--prior-audit-seconds", type=float, default=0)
    args = parser.parse_args()
    if args.stage == "audit":
        assert args.prior_audit_seconds >= 0
        resume_audit(args.prior_audit_seconds)
    else:
        {"generate": generate, "trial": trial, "grade": grade}[args.stage]()
