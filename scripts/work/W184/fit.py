"""Fit exact endpoint supports, then seal physically indexed forecasts."""

import argparse
import itertools
import os
import subprocess
import sys
from collections import Counter

from common import (
    GEN, HERE, RESULTS, ROOT, STARTS, TRAIN, W150, WIDTH, digest, input_path, native,
    oracle_path, output_path, read, utc, w150, write,
)

FIT_MODES = ("uncertain", "exact")
MODELS = ("variable", "omission")
MODEL_CPU = {"variable": 5.0, "omission": 3.0}
PROJECT_CPU = 0.6
CELL_CPU = 0.3


def build():
    env = dict(os.environ, TMPDIR=str(GEN))
    for role, source in (("primary", W150 / "solve.cpp"), ("audit", W150 / "audit.cpp"),
                         ("rates", HERE / "rates.cpp")):
        subprocess.run(["c++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Wpedantic",
                        str(source), "-o", str(GEN / role)], check=True, env=env)


def register():
    for role in ("primary", "audit"):
        native.NATIVE[role] = GEN / role


def options(model, units, capacity, row, start, width=WIDTH):
    """Necessary local shared-label domains from forward/backward complete paths."""
    glyphs = row["view"][start:start + width]
    source = row["source"]
    length = len(source)
    if not width <= length <= 3 * width or any(a == b for a, b in zip(glyphs, glyphs[1:])):
        return None
    legal = units if model == "variable" else units[:len(capacity)]
    index = {unit: 1 << i for i, unit in enumerate(legal)}
    arc = {}
    for left in range(length):
        labels = 0
        for right in range(left + 1, min(length, left + 3) + 1):
            if model == "variable":
                labels = index.get(source[left:right], 0)
            else:
                labels |= index[source[right - 1]]
            if labels:
                arc.setdefault(left, []).append((right, labels))
    reachable = [{0}]
    for i in range(width):
        remaining = width - i - 1
        reachable.append({end for begin in reachable[-1] for end, _ in arc.get(begin, ())
                          if remaining <= length - end <= 3 * remaining})
    if length not in reachable[-1]:
        return None
    suffix = {length}
    domain = {}
    for glyph, starts in zip(reversed(glyphs), reversed(reachable[:-1])):
        next_suffix = set()
        support = 0
        for begin in starts:
            for end, labels in arc.get(begin, ()):
                if end in suffix:
                    support |= labels
                    next_suffix.add(begin)
        domain[glyph] = support & domain.get(glyph, support)
        if not domain[glyph]:
            return None
        suffix = next_suffix
    return domain


def meet(local):
    domain = {}
    for choice in local:
        if choice is None:
            return None
        for glyph, allowed in choice.items():
            domain[glyph] = allowed & domain.get(glyph, allowed)
            if not domain[glyph]:
                return None
    return domain


def native_windows(rows, starts, width=WIDTH):
    return [dict(glyphs=row["view"][start:start + width], source=row["source"])
            for row, start in zip(rows, starts)]


def search(model, units, capacity, rows, choices, width=WIDTH, budget=None):
    began = native.cpu()
    budget = MODEL_CPU[model] if budget is None else budget

    def time_left():
        return budget - (native.cpu() - began) - 0.04

    local = [{start: options(model, units, capacity, row, start, width) for start in starts}
             for row, starts in zip(rows, choices)]
    cells = []
    for starts in itertools.product(*choices):
        domains = meet(table[start] for table, start in zip(local, starts))
        record = {"starts": starts}
        cells.append(record)
        if domains is None:
            record.update(status="UNSAT", reason="local")
            continue
        windows = native_windows(rows, starts, width)
        report = native.invoke("primary", "feasible", model, units, capacity, windows,
                               min(CELL_CPU, time_left() / 2))
        fit = report["results"][0]
        if fit["status"] == "UNSAT":
            audit = native.invoke("audit", "feasible", model, units, capacity, windows,
                                  min(CELL_CPU, time_left()))
            rechecked = audit["results"][0]["status"]
            assert rechecked != "SAT", (model, starts)
            record.update(status="UNSAT" if rechecked == "UNSAT" else "UNKNOWN",
                          reason="native" if rechecked == "UNSAT" else "audit_cap")
        elif fit["status"] == "SAT":
            native.key_witness(model, units, capacity, windows, fit["key"])
            record.update(status="SAT", key=fit["key"])
        else:
            record.update(status="UNKNOWN", reason="primary_cap")
        if record["status"] != "UNSAT":
            record["domains"] = domains

    for record in cells:
        if model != "variable" or record["status"] != "SAT":
            continue
        if time_left() < 0.055:
            record["projection_complete"] = False
            continue
        windows = native_windows(rows, record["starts"], width)
        report = native.invoke("primary", "project", model, units, capacity, windows,
                               min(PROJECT_CPU, time_left() / 2))
        if report["results"][0]["status"] != "SAT":
            record["projection_complete"] = False
            continue
        audit = native.audit(report, units, capacity, windows, model, min(PROJECT_CPU, time_left()))
        projection = native.certified(report, audit, units)
        index = {unit: i for i, unit in enumerate(units)}
        for glyph, unit in projection["forced"].items():
            assert record["domains"][glyph] & (1 << index[unit])
            record["domains"][glyph] = 1 << index[unit]
        record["projection_complete"] = projection["complete"]
    return cells, native.cpu() - began


def live(cells):
    return [row for row in cells if row["status"] != "UNSAT"]


def physical_forecast(view, starts, cells, units, width=WIDTH):
    if not any(row["status"] == "SAT" for row in cells):
        return None
    full = (1 << len(units)) - 1
    agreed = []
    for g in view:
        allowed = 0
        for fit in live(cells):
            allowed |= fit["domains"].get(g, full)
        single = allowed > 0 and not allowed & (allowed - 1)
        agreed.append(units[allowed.bit_length() - 1] if single else None)
    for begin in range(max(starts), min(starts) + width):
        parts = []
        size = 0
        for end in range(begin, min(starts) + width):
            if agreed[end] is None:
                break
            parts.append(agreed[end])
            size += len(agreed[end])
            if size >= 8:
                return dict(start=begin, stop=end + 1, context="".join(parts)[:8], parts=parts)
    return None


def rate_envelopes(jobs, units):
    """Optimize across a relaxation that retains domains and 83-way injectivity."""
    if not jobs:
        return []
    size = len(units)
    full = (1 << len(units)) - 1
    records = [f"{size} {len(jobs)}", " ".join(str(len(unit)) for unit in units)]
    for glyphs, domains in jobs:
        counts = Counter(glyphs)
        records.extend(f"{counts[g]} {domains.get(g, full):0{size}b}" for g in range(size))
    # Bit numbering is little-endian, while the textual binary representation is reversed.
    for i in range(2, len(records)):
        count, bits = records[i].split()
        records[i] = f"{count} {bits[::-1]}"
    result = subprocess.run([GEN / "rates"], input="\n".join(records) + "\n", text=True,
                            capture_output=True, check=True, timeout=30)
    bounds = [None if line == "none" else list(map(int, line.split()))
              for line in result.stdout.splitlines()]
    assert len(bounds) == len(jobs)
    return bounds


def candidate_rates(model, view, starts, cells, units):
    alive = live(cells)
    rates = {}
    jobs = [(view[start:start + WIDTH], cell["domains"]) for start in starts for cell in alive]
    optimistic = iter(rate_envelopes(jobs, units)) if model == "variable" else iter(())
    for start in starts:
        if model == "omission":
            bounds = [WIDTH, 3 * WIDTH] if alive else None
        else:
            rows = [next(optimistic) for _ in alive]
            assert all(bounds is not None or cell["status"] == "UNKNOWN"
                       for bounds, cell in zip(rows, alive))
            finished = [result for result in rows if result is not None]
            bounds = [min(x[0] for x in finished), max(x[1] for x in finished)] if finished else None
        rates[start] = bounds
    return rates


def fit_packet(book, packet, exact=None):
    began = native.cpu()
    rows = packet["windows"]
    units, capacity = book["units"], book["capacity"]
    choices = [(s,) for s in exact] if exact is not None else [STARTS] * len(rows)
    models = {}
    for model in MODELS:
        cells, seconds = search(model, units, capacity, rows[:TRAIN], choices[:TRAIN])
        alive = live(cells)
        training_starts = [sorted({row["starts"][i] for row in alive}) for i in range(TRAIN)]
        forecasts = [physical_forecast(row["view"], starts, cells, units) if model == "variable"
                     else None for row, starts in zip(rows[TRAIN:], choices[TRAIN:])]
        rates = [candidate_rates(model, row["view"], starts, cells, units)
                 for row, starts in zip(rows[TRAIN:], choices[TRAIN:])]
        models[model] = dict(cells=cells, training_starts=training_starts, calls=forecasts, rates=rates,
                             cpu=seconds, unknown=sum(row["status"] == "UNKNOWN" for row in cells),
                             incomplete=sum(row.get("projection_complete") is False for row in cells),
                             states=dict(Counter(row["status"] for row in cells)))
    return dict(id=packet["id"], models=models, cpu=native.cpu() - began)


def train(edition, mode):
    register()
    path = input_path(edition)
    book = read(path)
    exact = {row["id"]: row["starts"] for row in read(oracle_path(edition))} if mode == "exact" else {}
    outputs = []
    began = native.cpu()
    for packet in book["packets"]:
        outputs.append(fit_packet(book, packet, exact.get(packet["id"])))
        assert native.cpu() - began < 500, "edition-mode CPU ceiling"
    write(output_path(edition, mode), dict(time=utc(), mode=mode, edition=edition,
                                          input_sha=digest(path), rows=outputs, cpu=native.cpu() - began,
                                          starts_sha=digest(oracle_path(edition)) if exact else None))
    print(edition, mode, len(outputs), round(native.cpu() - began, 3), flush=True)


def seal():
    paths = [output_path(edition, mode) for edition in w150.ALPHABET for mode in FIT_MODES]
    write(RESULTS / "seal.json", dict(time=utc(), sha256={path.name: digest(path) for path in paths}))


def freeze():
    paths = [HERE / name for name in ("common.py", "fit.py", "generate.py", "rates.cpp", "verify.py")]
    paths += [W150 / name for name in ("prepare.py", "run.py", "shadows.py", "solve.cpp", "audit.cpp", "wire.hpp")]
    paths += [ROOT / path for path in w150.CORPUS.values()]
    paths += [W150.parent / "W012/screen.py", ROOT / "notes/work/WORK_W184.md"]
    artifacts = [GEN / name for name in ("primary", "audit", "rates")]
    write(RESULTS / "freeze.json", dict(
        time=utc(), python=sys.version.split()[0], model_cpu=MODEL_CPU, cell_cpu=CELL_CPU,
        project_cpu=PROJECT_CPU, protocol="W184-primary",
        sha256={str(path.relative_to(ROOT)): digest(path) for path in paths + artifacts},
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("build", "train", "seal", "freeze"))
    parser.add_argument("edition", nargs="?", choices=w150.ALPHABET)
    parser.add_argument("mode", nargs="?", choices=FIT_MODES)
    args = parser.parse_args()
    if args.stage == "train":
        train(args.edition, args.mode)
    else:
        {"build": build, "seal": seal, "freeze": freeze}[args.stage]()
