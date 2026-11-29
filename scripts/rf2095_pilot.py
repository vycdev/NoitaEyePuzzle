"""Grade the opened pilot, then the fresh supplied-site confirmation if eligible."""
from collections import Counter
from hashlib import sha256
from itertools import pairwise
import json
from random import Random
from types import SimpleNamespace

from cz1759_model import prefix_lengths
from ra1941_practice import shuffle_match
from rf2095_run import (
    BOOK_NAMES, BULK, CLOSEOUT_RESERVE, FIX, HARD_CAP, IDENTITY, OUT, ROOT,
    awake, begin, checkpoint, clock, draw_case, opened, pack, pair_output, pin,
    read, result, run, supplied, verify, write,
)

CPU = 900
FRESH_ROOT = "step2095/fresh/v1"
FRESH_TAGS = {f"{lang}{book + 1}-{i + 1}": BOOK_NAMES[offset + book]
              for lang, offset in (("EN", 0), ("FI", 2))
              for book in range(2) for i in range(2)}
CONTROL_PLAN = [
    ("shuffle", "dev-EN1-1", 209501),
    ("shuffle", "dev-FI1-2", 209502),
    ("wrong-deck", "dev-EN2-1", 209503),
    ("wrong-deck", "dev-FI2-1", 209504),
]


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def before_first_move(case):
    """Include the firing cell, whose read is still on the straight deck."""
    key = case["key"]
    n = len(IDENTITY)
    inverse = {g: p for p, g in enumerate(key["physical"])}
    advance_inv = pow(key["advance"], -1, n)
    sites = supplied(case)
    cells = []
    for body, row in enumerate(case["glyphs"]):
        for t, g in enumerate(row):
            cells.append((body, t))
            if (inverse[g] * advance_inv - t) % n in sites:
                break
    return cells


def control(case, role, seed):
    fixed = before_first_move(case)
    clean = case["glyphs"]
    packet = {"key": {k: case["key"][k] for k in ("physical", "advance", "sites")},
              "movers": case["movers"], "glyphs": clean}
    if role == "shuffle":
        shuffled, attempts = shuffle_match(clean, fixed, prefix_lengths(clean), seed)
        assert all(shuffled[b][t] == clean[b][t] for b, t in fixed)
        assert all(Counter(a) == Counter(b) for a, b in zip(shuffled, clean, strict=True))
        assert all(a != b for row in shuffled for a, b in pairwise(row))
        packet["glyphs"] = shuffled
        details = dict(shuffle_attempts=attempts)
    elif role == "wrong-deck":
        original = case["key"]["physical"]
        fixed_glyphs = {clean[b][t] for b, t in fixed}
        indices = [i for i, g in enumerate(original) if g not in fixed_glyphs]
        changed = [original[i] for i in indices]
        Random(seed).shuffle(changed)
        wrong = original.copy()
        for i, g in zip(indices, changed, strict=True):
            wrong[i] = g
        assert sorted(wrong) == IDENTITY and wrong != original
        packet["key"]["physical"] = wrong
        details = dict(unfixed_deck_slots=len(indices),
                       wrong_deck_slots=sum(a != b for a, b in zip(wrong, original, strict=True)))
    else:
        raise ValueError(role)
    assert before_first_move(packet) == fixed
    return packet, (details | dict(straight_cells_preserved=len(fixed)))


def search_seed(tag):
    return int.from_bytes(sha256(f"{FRESH_ROOT}/{tag}/reader".encode()).digest()[:8], "big")


def freeze_check():
    freeze = read(OUT / "SOLVER_FREEZE.json")
    assert freeze["status"] == "FROZEN" and freeze["cpu_s"] == CPU
    assert FRESH_ROOT == freeze["fresh"]["root"] and FRESH_TAGS == freeze["fresh"]["books_by_tag"]
    for asset in freeze["pins"]:
        verify(asset)
    return freeze


def check_support(best, space_site):
    if best:
        space = best["sites"].index(space_site)
        assert best["sizes"][space] <= 16 and best["sizes"][1 - space] <= 12


def grader(case, path, role, raced):
    if not raced:
        _, _, _, best, witness = pair_output(path.read_text().partition("two-mover\n")[2])
        check_support(best, supplied(case)[0])
        outcome = result(case, path, role)
        if outcome["legal_keys"]:
            assert supplied(case) == witness["sites"]
        return outcome
    lines = path.read_text().splitlines()
    assert lines[:2] == ["search refutation race", "two-mover"]
    races = []
    other = []
    for line in lines:
        if line.startswith("race "):
            _, marker, count, *raw = line.split()
            entries = dict(zip(map(int, raw[::2]), map(int, raw[1::2]), strict=True))
            assert int(marker) == len(races) and int(count) == len(entries)
            if races:
                assert entries.keys() <= races[-1].keys()
            races.append(entries)
        else:
            other.append(line)
    assert len(races) == 7 and len(races[0]) <= 64 and len(races[-1]) <= 4
    report = "\n".join(other) + "\n"
    _, _, _, best, witness = pair_output(report.partition("two-mover\n")[2])
    check_support(best, supplied(case)[0])
    outcome = result(case, SimpleNamespace(read_text=lambda: report), role)
    if outcome["legal_keys"]:
        assert witness["sites"][0] == supplied(case)[0] and witness["sites"][1] in races[-1]
    actual = supplied(case)[1]
    return outcome | dict(
        true_site=actual,
        true_site_ranks=[list(row).index(actual) + 1 if actual in row else None for row in races],
        true_site_scores=[row.get(actual) for row in races],
    )


def batch(stage, packets, end, *, raced=False, fresh=False):
    directory = BULK / stage
    rows = {}
    cases = {}
    for tag, (case, seed, role, extra) in packets.items():
        mode = 6 if raced else 5
        hints = supplied(case)[:1] if raced else supplied(case)
        cases[tag] = dict(role=role, seed=seed, case_sha256=digest(case),
                          packet_sha256=sha256(pack(case, mode, seed, CPU, end, hints).encode()).hexdigest(),
                          **extra)
    checkpoint(stage + "_INPUTS", status="PINNED", cases=cases, order=list(cases))
    for tag, (case, seed, role, _) in packets.items():
        if awake() >= end:
            break
        hints = supplied(case)[:1] if raced else supplied(case)
        mode = 6 if raced else 5
        worker = run(tag, FIX, pack(case, mode, seed, CPU, end, hints), directory, end)
        row = rows[tag] = dict(run=worker.receipt, role=role, finished=False)
        if worker.receipt["exit"] == 0:
            # Only inspect search metadata until the batch outputs are sealed.
            report = worker.output.read_text()
            filtered = "\n".join(line for line in report.splitlines() if not line.startswith("race "))
            stats, _, _, _, witness = pair_output(filtered.partition("two-mover\n")[2])
            row["finished"] = bool(witness) or stats.get("native_cpu_s", 0) >= CPU - 18 - .15
        checkpoint(stage + "_PROGRESS", status="CHECKPOINT", rows=rows)
    sealed = len(rows) == len(packets) and all(row["finished"] for row in rows.values())
    checkpoint(stage + "_SEAL", status="SEALED" if sealed else "PARTIAL",
               rows=rows, missing=[tag for tag in packets if tag not in rows or not rows[tag]["finished"]])
    if fresh:
        answers = BULK / "evaluator" / stage
        answers.mkdir(parents=True, exist_ok=True)
        for tag, (case, seed, role, _) in packets.items():
            path = answers / f"{tag}.json"
            write(path, dict(answer=case, search_seed=seed, role=role))
            rows.setdefault(tag, dict(role=role, finished=False))["evaluator"] = pin(path)
    if sealed or not fresh:
        for tag, (case, _, role, _) in packets.items():
            if tag not in rows or not rows[tag]["finished"]:
                continue
            path = ROOT / verify(rows[tag]["run"]["output"])["path"]
            rows[tag].update(grader(case, path, role, raced))
    return sealed, rows


def summarize(rows):
    result = {}
    for lang in ("EN", "FI"):
        cohort = [row for tag, row in rows.items() if lang in tag and row["role"] == "plant"]
        result[lang] = dict(reads=sum(row.get("read", False) for row in cohort),
                            exact=sum(row.get("exact", False) for row in cohort),
                            finished=sum(row["finished"] for row in cohort))
    return result


def total_cpu(rows):
    return round(sum(row["run"]["cpu_s"] for row in rows.values() if "run" in row), 6)


def pilot():
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    end = begin("STAGE2")
    freeze_check()
    names = read(OUT / "INPUTS.json")["cases"]
    packets = {}
    old_reads = {name for name, row in names.items() if row["recorded"]["read"]}
    for name in sorted(names, key=lambda tag: (tag not in old_reads, tag)):
        case, seed, _ = opened(name)
        packets[name] = case, seed, "plant", dict(archived_read=name in old_reads)
    for role, name, seed in CONTROL_PLAN:
        fixture, _, _ = opened(name)
        packet, metadata = control(fixture, role, seed)
        packets[f"{role}-{name}"] = packet, seed, role, dict(parent=name, construction=metadata)
    sealed, rows = batch("STAGE2", packets, end)
    halves = summarize(rows)
    reads = sum(row["reads"] for row in halves.values())
    lost = sorted(tag for tag in old_reads if not rows.get(tag, {}).get("read"))
    control_rows = [row for row in rows.values() if row["role"] != "plant"]
    control_keys = sum(row.get("legal_keys", 0) for row in control_rows)
    passed = sealed and reads >= 15 and halves["EN"]["reads"] >= 7 and not lost and not control_keys
    checkpoint("STAGE2", status="PASS" if passed else "FAIL" if sealed else "TIME_LIMIT",
               reads=reads, by_language=halves, budget_cpu_s=CPU, archived_reads_lost=lost,
               controls_finished=sum(row["finished"] for row in control_rows),
               control_keys=control_keys, rows=rows, cpu_s=total_cpu(rows))


def fresh():
    assert read(OUT / "STAGE2.json")["status"] == "PASS"
    end = begin("STAGE3")
    freeze_check()
    packets = {tag: (draw_case(FRESH_ROOT, tag, book, end), search_seed(tag), "plant", {"book": book})
               for tag, book in FRESH_TAGS.items()}
    sealed, rows = batch("STAGE3", packets, end, fresh=True)
    halves = summarize(rows)
    reads = sum(row["reads"] for row in halves.values())
    status = "PASS" if sealed and reads >= 7 else "FAIL" if sealed else "TIME_LIMIT"
    checkpoint("STAGE3", status=status, reads=reads, by_language=halves,
               budget_cpu_s=CPU, rows=rows, cpu_s=total_cpu(rows))
    remaining = clock() + HARD_CAP - awake()
    if status != "PASS" or remaining < 3600:
        checkpoint("RACE", status="NOT_RUN", remaining_awake_s=round(remaining, 3),
                   reason="fresh bar" if status != "PASS" else "under 60 minutes remained")
        return
    end = begin("RACE")
    sealed, rows = batch("RACE", packets, end, raced=True)
    checkpoint("RACE", status="COMPLETE" if sealed else "TIME_LIMIT", by_language=summarize(rows),
               budget_cpu_s=CPU, rows=rows, cpu_s=total_cpu(rows))


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("pilot", "fresh"))
    args = parser.parse_args()
    globals()[args.stage]()
