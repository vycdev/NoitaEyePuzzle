"""Choose a fixed-width donor using only the displayed finite vector menu."""

import argparse
from collections import Counter
import itertools
from math import fsum
import time

from diversity import grade_arm, literal_scores, scores_for, stage_file
from audit import basis_projection
from core import (
    ALPHABET, BUDGET, BULK, DOMAINS, DONOR, LENGTHS, NOTE, RESULTS, SCRIPTS, TOL,
    cpu, dump, file, load, pack, pin, unpack, utc,
)
from orders import indicator_bases
from replay import Literal, epic, naming_menu
from score import Tetragrams, tables_for
from scoring import pick, project, projections

OUT = BULK / "placement"
STARTS = tuple(
    base + i for base, width in zip(itertools.accumulate((0, *LENGTHS)), LENGTHS)
    for i in range(width - 31)
)
assert len(STARTS) == 748


def choose(vectors, hidden):
    best, total = None, 0
    for p in STARTS:
        strings = [v[p:p + 32] for v in vectors]
        count_lists = {tuple(crop.count(site) for site in hidden) for crop in strings}
        if len(count_lists) != 1:
            continue
        total += 1
        counts, = count_lists
        rank = (len(set(strings)), sum(count > 0 for count in counts), -p)
        if best is None or rank > best:
            best = rank
    assert best is not None
    return dict(start=-best[2], distinct=best[0], hidden=best[1], eligible=total)


def choose_from_prefixes(vectors, hidden):
    prefixes = []
    for vector in vectors:
        prefixes.append({site: [0, *itertools.accumulate(value == site for value in vector)] for site in hidden})
    valid = []
    for p in STARTS:
        signatures = [tuple(row[site][p + 32] - row[site][p] for site in hidden) for row in prefixes]
        if any(s != signatures[0] for s in signatures[1:]):
            continue
        crops = [tuple(vector[p:p + 32]) for vector in vectors]
        count = len(Counter(crops))
        used = sum(c > 0 for c in signatures[0])
        valid.append((-count, -used, p))
    distinct, used, p = min(valid)
    return dict(start=p, distinct=-distinct, hidden=-used, eligible=len(valid))


def heldout(start):
    return [p for p in range(sum(LENGTHS)) if not (DONOR.start <= p < DONOR.stop or start <= p < start + 32)]


def cohorts():
    past = load(RESULTS / "explain.json")["cohorts"]
    return {cohort: [dict(ticket=row["ticket"], previous=row["aggregate_cpu"]) for row in entries]
            for cohort, entries in past.items()}


def paths(cohort, ticket):
    return {k: (file(k, ticket) if cohort == "primary" else stage_file(k, ticket))
            for k in ("input", "answer")}


def payload(cohort, path):
    data = unpack(path)
    return data if cohort == "primary" else {domain: row["diverse"] for domain, row in data.items()}


def artifact(cohort, ticket, kind):
    return OUT / f"{cohort}.{ticket:02d}.{kind}.json.gz"


def step(name, work):
    begun = time.monotonic()
    prior = cohorts() if name == "score" else load(OUT / ("score.json" if name == "audit" else "audit.json"))["cohorts"]
    data = {}
    for cohort, rows in prior.items():
        current = []
        for row in rows:
            ticket, used = row["ticket"], row["previous"]
            if row.get("status", "complete") != "complete" or used >= BUDGET:
                current.append(dict(ticket=ticket, previous=used, status="prior-cap"))
                continue
            start = cpu()
            answer = work(cohort, ticket, row)
            used += cpu() - start
            current.append(dict(ticket=ticket, previous=used, status="complete" if used < BUDGET else "capped", **answer))
        data[cohort] = current
    dump(OUT / f"{name}.json", dict(cohorts=data, finished_utc=utc(), wall_seconds=time.monotonic() - begun))
    print("placement", name, {c: sum(row["status"] == "complete" for row in rows) for c, rows in data.items()}, flush=True)


def score():
    OUT.mkdir(exist_ok=False)
    snap = OUT / "protocol.md"
    snap.write_bytes(NOTE.read_bytes())
    dump(OUT / "freeze.json", dict(utc=utc(), protocol=pin(snap), script=pin(SCRIPTS / "placement.py"),
                                  inputs=[pin(RESULTS / f"{n}.json") for n in ("primary", "diversity", "explain")]))
    model = Tetragrams(epic()[:16], ALPHABET)
    matrix = [[float(v) for v in row] for row in projections()[2]]

    def work(cohort, ticket, _previous):
        source = paths(cohort, ticket)["input"]
        packets = payload(cohort, source)
        report = {}
        for domain, packet in packets.items():
            vectors = list(map(bytes.fromhex, packet["vectors"]))
            hidden, tables = tables_for(packet)
            choice = choose(vectors, hidden)
            held = heldout(choice["start"])
            named = [[vector.translate(table) for table in tables] for vector in vectors]
            settings = {}
            for setting, start in (("fixed", DONOR.start), ("adaptive", choice["start"])):
                full = [scores_for([v[start:start + 32]], tables, model.log) for v in vectors]
                scores = dict(full=full, pairwise=[project(row, matrix) for row in full])
                settings[setting] = dict(scores=scores, picks={arm: pick(matrix, named, held) for arm, matrix in scores.items()})
            report[domain] = dict(choice=choice, settings=settings)
        target = artifact(cohort, ticket, "forecast")
        pack(target, report)
        return dict(input=pin(source), forecast=pin(target))

    step("score", work)


def audit(digest):
    assert pin(OUT / "score.json")["sha256"] == digest
    model = Literal(epic()[:16])
    bases, _, _ = indicator_bases(projections((1, 2, 3)))

    def work(cohort, ticket, row):
        source, forecast = paths(cohort, ticket)["input"], artifact(cohort, ticket, "forecast")
        assert pin(source) == row["input"] and pin(forecast) == row["forecast"]
        packets, reports = payload(cohort, source), unpack(forecast)
        checked, maximum = 0, 0.0
        for domain, packet in packets.items():
            data = reports[domain]
            vectors = list(map(bytes.fromhex, packet["vectors"]))
            hidden, names = naming_menu(packet)
            selected = choose_from_prefixes(vectors, hidden)
            assert selected == data["choice"]
            held = heldout(selected["start"])
            for setting, start in (("fixed", DONOR.start), ("adaptive", selected["start"])):
                outputs = data["settings"][setting]
                rebuilt = dict(full=[], pairwise=[])
                for vector in vectors:
                    histogram = Counter(tuple(vector[i:i + 4]) for i in range(start, start + 29))
                    literal = literal_scores(histogram, names, model)
                    rebuilt["full"].append(literal)
                    rebuilt["pairwise"].append(basis_projection(literal, bases[2]))
                for arm, matrix in rebuilt.items():
                    best = max(map(max, matrix))
                    tied = sorted([i, j] for i, scores in enumerate(matrix) for j, value in enumerate(scores)
                                  if best - value <= TOL)
                    assert tied == outputs["picks"][arm]["winners"]
                    choices = [{names[j][vectors[i][pos]] for i, j in tied} for pos in held]
                    calls = bytes(next(iter(cell)) if len(cell) == 1 else 255 for cell in choices)
                    assert calls.hex() == outputs["picks"][arm]["calls"]
                    for old, replayed in zip(outputs["scores"][arm], matrix):
                        checked += len(old)
                        maximum = max(maximum, *(abs(a - b) for a, b in zip(old, replayed)))
        assert maximum < TOL
        return dict(input=row["input"], forecast=row["forecast"], comparisons=checked, maximum_error=maximum)

    step("audit", work)


def reveal(digest):
    assert pin(OUT / "audit.json")["sha256"] == digest

    def work(cohort, ticket, row):
        source, forecast = paths(cohort, ticket)["input"], artifact(cohort, ticket, "forecast")
        assert pin(source) == row["input"] and pin(forecast) == row["forecast"]
        packets, reports = payload(cohort, source), unpack(forecast)
        answers = unpack(paths(cohort, ticket)["answer"])
        ring = answers["ring"]
        results = {}
        for domain, packet in packets.items():
            data, answer = reports[domain], answers["domains"][domain]
            truth = answer["truth_slot"] if cohort == "primary" else answer["truth_slots"]["diverse"]
            vectors = list(map(bytes.fromhex, packet["vectors"]))
            vector = vectors[truth]
            assert vector.hex() == answer["truth"]
            hidden, maps = naming_menu(packet)
            chart, = (i for i, names in enumerate(maps) if all(ring["lambda_"][site] == name for site, name in names.items()))
            hid = heldout(data["choice"]["start"])
            gold = bytes(maps[chart][vector[p]] for p in hid)
            hidden_truth = [i for i, p in enumerate(hid) if vector[p] in hidden]
            settings = {}
            for setting, scored in data["settings"].items():
                s = DONOR.start if setting == "fixed" else data["choice"]["start"]
                multiplicity = sum(v[s:s + 32] == vector[s:s + 32] for v in vectors)
                grades = {arm: grade_arm(pick, [truth, chart], gold, hidden_truth) for arm, pick in scored["picks"].items()}
                settings[setting] = dict(truth_multiplicity=multiplicity, arms=grades)
            results[domain] = dict(choice=data["choice"], settings=settings)
        return dict(domains=results)

    step("reveal", work)
    report = load(OUT / "reveal.json")
    totals = {}
    for cohort, rows in report["cohorts"].items():
        domains = {}
        for domain in DOMAINS:
            completed = [row["domains"][domain] for row in rows if row["status"] == "complete"]
            domains[domain] = {}
            for setting in ("fixed", "adaptive"):
                entries = [r["settings"][setting] for r in completed]
                grades = {arm: sum((Counter({k: int(v) for k, v in r["arms"][arm].items()}) for r in entries), Counter())
                          for arm in ("full", "pairwise")}
                domains[domain][setting] = dict(cases=len(completed), arms=grades,
                                                singleton=sum(s["truth_multiplicity"] == 1 for s in entries))
        totals[cohort] = domains
    dump(RESULTS / "placement.json", dict(
        cohorts=report["cohorts"], totals=totals, manifests={name: pin(OUT / f"{name}.json")
                                                            for name in ("freeze", "score", "audit", "reveal")},
    ))
    print("PLACEMENT", {c: {d: {k: s["singleton"] for k, s in v.items()} for d, v in data.items()}
                        for c, data in totals.items()}, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("score", "audit", "reveal"))
    parser.add_argument("digest", nargs="?")
    args = parser.parse_args()
    action = {"score": score, "audit": audit, "reveal": reveal}[args.step]
    action(args.digest) if args.step != "score" else action()
