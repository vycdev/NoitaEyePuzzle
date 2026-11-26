"""Score the frozen direction-neighbour test on practice decks, then powered Eye cases."""

import argparse
from collections import Counter
from fractions import Fraction
from random import Random

import numpy as np

import en1840_measure as old
import en1840_pilot as practice
from el1774_model import Practice, paired_moves, verify_archive_predicates
from en1842_setup import D, OUT, cases, clock, confirm_freeze, stage_start, write
from nj1775_model import bank


def renamed_labels(spec):
    rng = Random(spec["seed"])
    draws = np.empty((spec["draws"], len(old.LABELS)), dtype=np.uint8)
    for row in draws:
        labels = sorted(old.LABELS)
        rng.shuffle(labels)
        row[:] = labels
    return draws


class Test:
    def __init__(self, protocol):
        self.graph = old.neighbour_map()[1]
        assert old.digest({x: sorted(ys) for x, ys in self.graph.items()}) == protocol["graph_sha256"]
        self.adjacency = np.zeros((len(old.LABELS), len(old.LABELS)), dtype=bool)
        for x, neighbours in self.graph.items():
            self.adjacency[x, sorted(neighbours)] = True
        self.draws = renamed_labels(protocol["renaming"])
        self.marginal = Fraction(int(self.adjacency.sum()), len(old.LABELS) * (len(old.LABELS) - 1))

    def score(self, rows, *, hits=False, hand_check=False):
        assert all(row["y"] in old.allowed(row) for row in rows)
        poisson = old.grade(rows, self.graph, include_hits=hits)
        pairs = Counter(tuple(sorted((row["x"], row["y"]))) for row in rows)
        counts = np.zeros(len(self.draws), dtype=np.int16)
        for (x, y), multiplicity in pairs.items():
            edges = self.adjacency[self.draws[:, x], self.draws[:, y]]
            counts += edges * multiplicity
        histogram = np.bincount(counts, minlength=len(rows) + 1).tolist()
        observed = poisson["hits"]
        at_least = sum(histogram[observed:])
        empirical_tail = Fraction(1 + at_least, 1 + len(self.draws))
        assert sum(histogram) == len(self.draws)
        result = dict(cases=len(rows), hits=observed, distinct_label_pairs=len(pairs),
                      flag=bool(poisson["flag"] and empirical_tail <= Fraction(1, 100)),
                      poisson_binomial=poisson,
                      renaming=dict(expected_exact=old.fraction_record(len(rows) * self.marginal),
                                    expected_empirical=float(counts.mean()),
                                    histogram=histogram, exceedances=at_least,
                                    tail=old.fraction_record(empirical_tail)))
        if hand_check:
            result["hand_check"] = check_draws(rows, self.draws, counts)
        return result


def check_draws(rows, draws, totals):
    """Count several actual draws directly from written base-5 triples."""
    checks = []
    for index in (0, 1, 2, 17):
        labels = draws[index].tolist()
        assert set(labels) == old.LABELS
        pairs = []
        for row in rows:
            x, y = row["x"], row["y"]
            renamed_x, renamed_y = labels[x], labels[y]
            assert renamed_y not in {renamed_x, *(labels[z] for z in row["context"])}
            left, right = f"{base5(renamed_x)}", f"{base5(renamed_y)}"
            distance = sum(abs(int(a) - int(b)) for a, b in zip(left, right, strict=True))
            pairs.append(dict(pair=[x, y], renamed_digits=[left, right], hit=distance == 1))
        observed = sum(row["hit"] for row in pairs)
        assert observed == totals[index]
        checks.append(dict(draw=index, hits=observed, pairs=pairs))
    return checks


def base5(value):
    a, rest = divmod(value, 25)
    b, c = divmod(rest, 5)
    return f"{a}{b}{c}"


def synthetic_variant(source, reset, moves, readers, chosen, altered, options, test,
                      mutation_seed, audit):
    packet, predicted = practice.envelope(source, reset, moves, readers, set(chosen), altered, options)
    clean_hash = old.digest(packet)
    legal = {cell: sorted(test.graph[predicted[cell]] - set(old.context(packet, cell)))
             for cell in sorted(altered)}
    if not all(legal.values()):
        return dict(feasible=False, roundtrip=True, clean_sha256=clean_hash,
                    impossible_targets=[cell for cell, choices in legal.items() if not choices])
    rng = Random(mutation_seed) if altered else None
    for (i, p), choices in legal.items():
        assert packet[i][p] == predicted[i, p]
        packet[i][p] = rng.choice(choices)
    assert all(x != y for body in packet for x, y in zip(body, body[1:]))
    restored = [row.copy() for row in packet]
    for i, p in altered:
        restored[i][p] = predicted[i, p]
    assert old.digest(restored) == clean_hash
    copy_rows = [dict(target=[i, p], x=packet[i][p], y=predicted[i, p],
                      context=old.context(packet, (i, p))) for i, p in chosen]
    assert all(old.one_step(row["x"], row["y"]) for row in copy_rows
               if tuple(row["target"]) in altered)
    forks = old.fork_cases(packet)
    return dict(feasible=True, roundtrip=True, clean_sha256=clean_hash,
                observed_sha256=old.digest(packet), altered=sorted(altered),
                copy=test.score(copy_rows, hand_check=audit), fork=test.score(forks),
                opening_pairs=[[row["source"][0], *row["target"]] for row in forks])


def panel_pilot(panel, protocol, stage0, deck_seeds, books, test, tick):
    frame = protocol["pilot"]["frame"]
    model = Practice(frame, books)
    if panel == D:
        # Alternate copy geometry, with the same archived opening/source builder.
        model.windows = [[window[k] for k in "isjtn"] for window in stage0["d_windows"]]
    records = []
    for lang in ("en", "fi"):
        for index in range(10):
            tick()
            tag = f"{lang}/{index}"
            seeds = deck_seeds[tag]
            law = "L1249" if index % 2 == 0 else "W4"
            book = protocol["pilot"]["books"][f"{lang}{index // 2 % 2}"]
            source, offsets = model.source(book, seeds["text"])
            readers = bank("no-adjacent", seeds["readers"])
            reset, _, moves, _, rejected = paired_moves(law, readers, readers, seeds["key"], tick)
            verify_archive_predicates(law, reset, moves, readers)
            clean = model.replay(source, reset, moves, readers)
            position_rng = Random(seeds["positions"])
            chosen = practice.placements(model.windows, protocol["case_counts"][panel], position_rng)
            order = position_rng.sample(chosen, 4)
            edit_rng = Random(seeds["edits"])
            options = {cell: edit_rng.sample([a for a in range(len(readers))
                                             if a != source[cell[0]][cell[1]]], len(readers) - 1)
                       for cell in chosen}
            arms = {}
            for m in (0, 2, 4):
                arm = synthetic_variant(source, reset, moves, readers, chosen, set(order[:m]),
                                        options, test, seeds.get(f"misread/m{m}"),
                                        audit=panel == old.C and tag == "en/0" and m == 0)
                if arm["feasible"]:
                    assert arm.pop("opening_pairs") == frame["opening_pairs"]
                    assert arm["copy"]["cases"] == protocol["case_counts"][panel]
                    assert arm["fork"]["cases"] == protocol["case_counts"][old.B]
                arms[f"m{m}"] = arm
                tick()
            records.append(dict(tag=tag, law=law, book=book["id"], source_offsets=offsets,
                                rejected_rows=rejected, base_sha256=old.digest(clean),
                                base_roundtrip=True, copy_sites=chosen, arms=arms))
    return records


def summarize(records, kind):
    result = {}
    for lang in ("en", "fi"):
        cohort = [row for row in records if row["tag"].startswith(f"{lang}/")]
        result[lang] = {}
        for m in ("m0", "m2", "m4"):
            scores = [row["arms"][m][kind] for row in cohort if row["arms"][m]["feasible"]]
            result[lang][m] = dict(total=len(cohort), feasible=len(scores),
                                   flags=sum(result["flag"] for result in scores),
                                   poisson_flags=sum(result["poisson_binomial"]["flag"]
                                                     for result in scores),
                                   renaming_flags=sum(result["hits"] >= 3 and
                                                       Fraction(result["renaming"]["tail"]["numerator"],
                                                                result["renaming"]["tail"]["denominator"])
                                                       <= Fraction(1, 100) for result in scores))
    return result


def pilot(revision):
    deadline = stage_start(2)
    protocol = confirm_freeze(revision)
    stage0 = old.read(OUT / "STAGE0.json")
    seeds = old.read(OUT / "SEEDS.json")
    books = practice.books(protocol)
    test = Test(protocol)
    oracles = old.exact_controls()

    def tick():
        if old.awake() >= deadline:
            raise TimeoutError("Stage 2 awake limit reached")

    receipt = dict(freeze_revision=revision, eye_scores_opened=False, exact_convolution_oracles=oracles,
                   renaming_draws_sha256=old.sha256(test.draws.tobytes()).hexdigest(), panels={})
    for panel in protocol["pilot"]["panels"]:
        records = panel_pilot(panel, protocol, stage0, seeds["decks"][panel], books, test, tick)
        power = summarize(records, "copy")
        rule = protocol["acceptance"]
        passed = all(power[lang]["m4"]["flags"] >= rule["min_m4_flags_each_language"] and
                     power[lang]["m0"]["flags"] <= rule["max_m0_flags_each_language"]
                     for lang in ("en", "fi"))
        receipt["panels"][panel] = dict(power=power, pass_power=passed, records=records,
                                        fork_control=summarize(records, "fork"))
        print(panel, "PASS" if passed else "FAIL",
              {lang: [v["flags"] for v in arms.values()] for lang, arms in power.items()}, flush=True)
    receipt["advance"] = receipt["panels"][protocol["primary"]]["pass_power"]
    receipt["stage3"] = "AUTHORIZED" if receipt["advance"] else "SKIPPED_BY_POWER_RULE"
    write("PILOT.json", receipt)
    clock("stage2_complete", deadline, advance=receipt["advance"], eye_scores_opened=False)
    if not receipt["advance"]:
        clock("stage3_skipped", deadline, reason="Primary C missed its frozen bilingual power bar.",
              eye_scores_opened=False)


def eye(revision):
    protocol = confirm_freeze(revision)
    power = old.read(OUT / "PILOT.json")
    assert power["freeze_revision"] == revision and power["eye_scores_opened"] is False
    if not power["advance"] or not power["panels"][protocol["primary"]]["pass_power"]:
        raise SystemExit("The primary pilot failed. All Eye scores stay sealed.")
    deadline = stage_start(3)
    test = Test(protocol)
    assert old.sha256(test.draws.tobytes()).hexdigest() == power["renaming_draws_sha256"]
    selected, audit, _, _, _ = cases()
    assert old.digest(selected) == protocol["case_sha256"]
    sets = [protocol["primary"], protocol["control"]]
    if D in power["panels"] and power["panels"][D]["pass_power"]:
        sets.append(D)

    scores = {}
    candidates = []
    for name in sets:
        result = test.score(selected[name], hits=True)
        for cell in result["poisson_binomial"]["hit_cells"]:
            message, position = cell["target"]
            cell.update(message=audit["body_names"][message], body_position=position,
                        glyph_index_with_header=position + 1,
                        observed_digits=base5(cell["x"]), predicted_digits=base5(cell["y"]))
            if result["flag"] and name != protocol["control"]:
                candidates.append(dict(panel=name, **cell))
        scores[name] = result
    write("EYE.json", dict(freeze_revision=revision, pilot_sha256=old.pin(OUT / "PILOT.json")["sha256"],
                           case_sha256=protocol["case_sha256"], eye_scores_opened=True,
                           scores=scores, naming_conflict=scores[protocol["control"]]["flag"],
                           candidate_erasures=candidates))
    clock("stage3_complete", deadline, scored=sets, candidate_erasures=len(candidates))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("pilot", "eye"))
    parser.add_argument("freeze_revision")
    args = parser.parse_args()
    (pilot if args.stage == "pilot" else eye)(args.freeze_revision)
