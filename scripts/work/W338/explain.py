"""Audit all-site enumeration and diagnose vector and naming errors in sealed menus."""

from collections import Counter
import itertools
from math import fsum
import os
import subprocess
import time

from diversity import CROPS, pooled_donor, stage_file
from audit import basis_projection
from core import (
    ALPHABET, BUDGET, BULK, DOMAINS, DONOR, LENGTHS, NOTE, RESULTS, SCRIPTS, TOL,
    cpu, dump, file, ledger, load, pin, signature, unpack, utc,
)
from orders import indicator_bases
from packets import historical
from replay import Literal, epic, naming_menu
from scoring import projections

OUT = BULK / "explain"


def compile_all(out=OUT, include_inactive=False):
    source = out / "all_vectors.cpp"
    original = (SCRIPTS / "fibre.cpp").read_text(encoding="utf-8")
    trailer = """    std::size_t retained = 0;
    for (const auto& [vector, move] : catalogue) {
        if (ring.exposure(vector) != wanted) continue;
"""
    assert original.count(trailer) == 1
    widened = original.replace(trailer, "    for (const auto& [vector, move] : catalogue) {\n")
    line = "        if (++retained == 9) break;\n"
    assert widened.count(line) == 1
    widened = widened.replace(line, "")
    if include_inactive:
        guard = "!ring.bank[site] || ring.actions[site][0] < 0"
        assert widened.count(guard) == 1
        widened = widened.replace(guard, "!ring.bank[site]")
    source.write_text(widened, encoding="utf-8")
    exe = out / "fibre-all"
    subprocess.run(
        ["clang++", "-O3", "-std=c++17", "-Wall", "-Wextra", "-pedantic", source, "-o", exe],
        check=True, env=dict(os.environ, TMPDIR=str(BULK / "tmp")),
    )
    return source, exe


def rotate_key(ring, old_origin):
    order = [(old_origin + p) % 83 for p in range(83)]
    phi = [(p - old_origin) % 83 for p in ring["phi"]]
    moved = [(sorted(((ring["x"][p] - old_origin) % 83, (ring["y"][p] - old_origin) % 83))
              if ring["x"][p] >= 0 else [-1, -1]) for p in order]
    return dict(phi=phi, bank=[ring["bank"][p] for p in order],
                x=[move[0] for move in moved], y=[move[1] for move in moved],
                lambda_=[ring["lambda_"][p] for p in order])


def gauge_catalogue(exe, ring, cipher, truth, hidden, deadline, legal, all_readers=False, all_vectors=False):
    active = [p for p in range(83) if ring["bank"][p] and (all_readers or ring["x"][p] >= 0)]
    full = {}
    counts = Counter(site=active[0] if active else 83)
    for site in active:
        if cpu() >= deadline:
            return None
        rotated = rotate_key(ring, site)
        assert legal(rotated)
        translated_back = bytes((p + site) % 83 for p in range(256))
        masked = [(p - site) % 83 for p in hidden]
        frame = [
            [len(LENGTHS), DONOR.start, DONOR.stop - DONOR.start, max(0, deadline - cpu())],
            LENGTHS, rotated["phi"], rotated["bank"], masked,
            [endpoint for pair in zip(rotated["x"], rotated["y"]) for endpoint in pair], *cipher,
        ]
        data = "\n".join(" ".join(map(str, row)) for row in frame) + "\n"
        child = subprocess.run([exe], input=data, capture_output=True, text=True, check=True)
        header, observed, *rows = child.stdout.splitlines()
        complete, at, tried, covered, distinct, matched, crops, _ = header.split()
        if not int(complete) or cpu() >= deadline:
            return None
        assert int(at) == 0 and bytes.fromhex(observed).translate(translated_back) == truth
        counts.update(tried=int(tried), covered=int(covered))
        assert len(rows) == int(distinct)
        own = {}
        for row in rows:
            a, b, tokens = row.split()
            a, b = int(a), int(b)
            if a >= 0:
                a, b = sorted(((a + site) % 83, (b + site) % 83))
            vector = bytes.fromhex(tokens).translate(translated_back)
            assert vector != truth and vector not in own
            own[vector] = (site, a, b)
            full.setdefault(vector, (site, a, b))
        target = signature(truth, hidden)
        local_matches = [v for v in own if signature(v, hidden) == target]
        assert len(local_matches) == int(matched)
        assert len({truth[DONOR], *(v[DONOR] for v in local_matches)}) == int(crops)
    target = signature(truth, hidden)
    filtered = {vector: witness for vector, witness in full.items() if signature(vector, hidden) == target}
    crops = Counter(vector[DONOR] for vector in filtered)
    counts.update(distinct=len(full), matched=len(filtered), crops=len(crops.keys() | {truth[DONOR]}),
                  truth_collision=crops[truth[DONOR]] + 1)
    catalog = full if all_vectors else filtered
    return dict(counts), [dict(vector=vector.hex(), witness=list(witness))
                          for vector, witness in sorted(catalog.items())]


def frame_windows(vector, crops):
    return [vector[i:i + 4] for crop in crops for i in range(crop.start, crop.stop - 3)]


def score_differences(vectors, true_v, maps, model, basis, crops):
    rows = [frame_windows(vector, crops) for vector in vectors]
    gold = rows[true_v]
    report = []
    compared = 0
    for candidate in rows:
        signed = Counter()
        for reference, alternative in zip(gold, candidate):
            if reference != alternative:
                signed[reference] -= 1
                signed[alternative] += 1
                compared += 1
        supported = [(gram, count) for gram, count in signed.items() if count]
        scores = [
            fsum(n * model.weight("".join(ALPHABET[chart[s]] for s in gram)) for gram, n in supported) / len(gold)
            for chart in maps
        ]
        report.append(dict(full=scores, pairwise=basis_projection(scores, basis)))
    return report, compared


def tie_winners(values):
    best = max(values)
    return {i for i, value in enumerate(values) if best - value <= TOL}


def axis_grade(values, truth):
    winners = tie_winners(values)
    return dict(exact=winners == {truth}, truth_in_tie=truth in winners,
                margin=values[truth] - max(value for i, value in enumerate(values) if i != truth),
                choices=len(winners))


def residual_chart_control(scores, winners, assignments, truth):
    index = {names: i for i, names in enumerate(assignments)}
    correct, keeps_truth = 0, 0
    all_vectors = {v for v, _ in winners}
    swaps = [p for p in itertools.permutations(range(5)) if all(i != j for i, j in enumerate(p))]
    for perm in swaps:
        back = tuple(perm.index(i) for i in range(5))
        expected = {(v, index[tuple(assignments[j][i] for i in back)]) for v, j in winners}
        forward = [index[tuple(names[i] for i in perm)] for names in assignments]
        maximum = max(map(max, scores))
        literal = {(v, j) for v, row in enumerate(scores) for j in range(len(row))
                   if maximum - row[forward[j]] <= TOL}
        assert literal == expected and {v for v, _ in literal} == all_vectors
        correct += literal == {truth}
        keeps_truth += truth in literal
    assert len(swaps) == 44
    return dict(charts=len(swaps), exact=correct, truth_in_tie=keeps_truth)


def dissect(packet, forecast, gold, true_v, crops, model, basis, ring):
    hidden, maps = naming_menu(packet)
    assignments = [tuple(chart[i] for i in hidden) for chart in maps]
    true_n, = (i for i, chart in enumerate(maps) if all(ring["lambda_"][s] == name for s, name in chart.items()))
    vectors = list(map(bytes.fromhex, packet["vectors"]))
    assert vectors[true_v].hex() == gold["truth"]
    changes, windows = score_differences(vectors, true_v, maps, model, basis, crops)
    metrics, maximum_error = {}, 0.0
    for arm in ("full", "pairwise"):
        scores = forecast["scores"][arm]
        picks = forecast["picks"][arm]["winners"]
        winners = set(map(tuple, picks))
        for v, row in enumerate(scores):
            for j, score in enumerate(row):
                maximum_error = max(maximum_error, abs(score - scores[true_v][j] - changes[v][arm][j]))
        conditional_vector = [row[true_n] for row in scores]
        independent = [delta[arm][true_n] for delta in changes]
        assert tie_winners(conditional_vector) == tie_winners(independent)
        conditional = axis_grade(conditional_vector, true_v)
        assert abs(conditional["margin"] - axis_grade(independent, true_v)["margin"]) < TOL
        metrics[arm] = dict(vector_with_names=conditional, names_with_vector=axis_grade(scores[true_v], true_n),
                            chart_orbit=residual_chart_control(scores, winners, assignments, (true_v, true_n)))
    assert maximum_error < TOL
    return dict(arms=metrics, differing_windows=windows, max_difference_error=maximum_error)


def run():
    begun = time.monotonic()
    OUT.mkdir(exist_ok=False)
    snap = OUT / "protocol.md"
    snap.write_bytes(NOTE.read_bytes())
    built, executable = compile_all()
    model = Literal(epic()[:16])
    bases, _, _ = indicator_bases(projections((1, 2, 3)))
    helpers = historical()
    primary = load(RESULTS / "primary.json")
    fresh = load(RESULTS / "diversity.json")
    remainder = {row["ticket"]: row for row in load(RESULTS / "census.json")["tickets"]}
    records = {}
    for cohort, report in (("primary", primary), ("fresh", fresh)):
        rows = []
        for record in report["tickets"]:
            if record["status"] != "complete":
                continue
            ticket = record["ticket"]
            start = cpu()
            already = record["aggregate_cpu"] if cohort == "fresh" else remainder[ticket]["aggregate_cpu"]
            deadline = start + BUDGET - already
            if cohort == "fresh":
                packets, forecasts, answer = (unpack(stage_file(kind, ticket)) for kind in ("input", "forecast", "answer"))
                prepared = next(r for r in fresh["enrollment"] if r["ticket"] == ticket)
                accepted = unpack(stage_file("history", ticket))[prepared["attempts"] - 1]
            else:
                packets, forecasts, answer = (unpack(file(kind, ticket)) for kind in ("input", "forecast", "answer"))
            check = {}
            for domain, gold in answer["domains"].items():
                if cpu() >= deadline:
                    break
                if cohort == "primary":
                    check[domain] = dict(check=dissect(packets[domain], forecasts[domain], gold,
                                                      gold["truth_slot"], (DONOR,), model, bases[2], answer["ring"]))
                else:
                    check[domain] = {menu: dissect(packets[domain][menu], forecasts[domain][menu + "_pool"], gold,
                                                    gold["truth_slots"][menu], CROPS, model, bases[2], answer["ring"])
                                     for menu in ("lex", "diverse")}
                    hidden, _ = naming_menu(packets[domain]["diverse"])
                    independent = gauge_catalogue(executable, answer["ring"], gold["ciphertext"],
                                                  bytes.fromhex(gold["truth"]), hidden, deadline, helpers["ring_legal"])
                    if independent is not None:
                        stats, alternatives = independent
                        assert all(value == accepted[domain][key] for key, value in stats.items())
                        wanted = pooled_donor(gold["truth"])
                        lex = alternatives[:9]
                        distinct = {}
                        eligible = []
                        for alternative in alternatives:
                            v = alternative["vector"]
                            crop = pooled_donor(v)
                            if crop != wanted:
                                eligible.append(alternative)
                                distinct.setdefault(crop, alternative)
                        kept = sorted(distinct.values(), key=lambda row: row["vector"])[:9]
                        already_kept = {row["vector"] for row in kept}
                        kept.extend([row for row in eligible if row["vector"] not in already_kept][:9 - len(kept)])
                        assert dict(lex=lex, diverse=kept) == gold["menus"]
                        check[domain]["gauge"] = stats
                    else:
                        check[domain]["gauge_cap"] = True
            used = cpu() - start
            rows.append(dict(ticket=ticket, checks=check, cpu=used, aggregate_cpu=already + used))
            print("explain", cohort, ticket, f"{already + used:.3f}s cumulative", flush=True)
        records[cohort] = rows
    dump(RESULTS / "explain.json", dict(
        cohorts=records, finished_utc=utc(), wall_seconds=time.monotonic() - begun,
        inputs=[pin(RESULTS / f"{name}.json") for name in ("primary", "census", "diversity")],
        script=pin(SCRIPTS / "explain.py"), native_source=pin(built), native_executable=pin(executable), protocol=pin(snap),
    ))


if __name__ == "__main__":
    run()
