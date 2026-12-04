"""Measure what six additional registered target cells resolve."""

import argparse
import time
from collections import Counter, defaultdict

from grade import check_case, independent_book, packet_replay
from recheck import relation
from score_packets import assess
from setup_w266 import (CAPS, CORPORA, RESULTS, WORK, chart_table, load, record, save, utc)
from source_oracle import STAGES, certificate, fit_source, literal_source_search, script_of

WIDTH = 56


def export():
    start, clock = utc(), time.perf_counter()
    inputs = load(RESULTS / "inputs.json")
    assert inputs["observations"] == record(WORK / "packets.json")
    assert inputs["answers"] == record(WORK / "answers.json")
    packets, truth = (load(WORK / f"{name}.json") for name in ("packets", "answers"))
    observations = {}
    for ident, packet in packets.items():
        a, b, c = packet["registered"]
        body = truth[ident]["bodies"][1]
        at = packet["offsets"][1]
        extension = body[at:at + WIDTH]
        assert extension[:len(b)] == b and len(extension) == WIDTH
        observations[ident] = {**packet, "registered": [a, extension, c]}
    receipt = {"observations": save(WORK / "horizon_packets.json", observations, compact=True),
               "original_packets": inputs["observations"], "target_width": WIDTH,
               "start_utc": start, "end_utc": utc(), "seconds": time.perf_counter() - clock}
    save(RESULTS / "horizon_inputs.json", receipt)
    print(receipt)


def score():
    start, clock = utc(), time.perf_counter()
    inputs = load(RESULTS / "horizon_inputs.json")
    assert inputs["observations"] == record(WORK / "horizon_packets.json")
    observations = load(WORK / "horizon_packets.json")
    decisions = {ident: assess(packet, ident) for ident, packet in observations.items()}
    receipt = {"observations": inputs["observations"],
               "decisions": save(WORK / "horizon_decisions.json", decisions, compact=True),
               "start_utc": start, "end_utc": utc(), "seconds": time.perf_counter() - clock}
    save(RESULTS / "horizon_seal.json", receipt)
    print(receipt)


def grades():
    start, clock = utc(), time.perf_counter()
    inputs, seal = (load(RESULTS / f"horizon_{name}.json") for name in ("inputs", "seal"))
    before = load(RESULTS / "seal.json")
    assert inputs["observations"] == seal["observations"] == record(WORK / "horizon_packets.json")
    assert seal["decisions"] == record(WORK / "horizon_decisions.json")
    assert before["decisions"] == record(WORK / "decisions.json")
    packets, expanded, truth, original, changed = (load(WORK / f"{name}.json") for name in (
        "packets", "horizon_packets", "answers", "decisions", "horizon_decisions"))
    books = {lang: independent_book(lang) for lang in CORPORA}
    checks, summary, details = Counter(), defaultdict(Counter), {}
    for ident, packet in expanded.items():
        answer = truth[ident]
        original_fit, longer = original[ident], changed[ident]
        encoded = packet_replay(packets[ident], answer, books[answer["language"]])
        assert encoded[1][:WIDTH] == packet["registered"][1] and len(encoded[1]) >= WIDTH
        check_case(packet, answer, longer, encoded, checks)
        checks["held_back_cells"] += WIDTH - len(packets[ident]["registered"][1])
        arm, language = answer["arm"], answer["language"]
        expected = answer["edits"][0][:2] if arm == "plant" else None
        stats = summary[language, arm]
        stats["cases"] += 1
        for key in ("two_call", "shared_call", "call"):
            stats[key + "_exact"] += longer[key] is not None and longer[key] == expected
            stats[key + "_gained"] += longer[key] is not None and longer[key] == expected and original_fit[key] is None
            stats[key + "_false"] += longer[key] is not None and longer[key] != expected
        provenance = {}
        for stage, count, field in (("two", 2, "two_call"), ("three", 3, "call")):
            for new, old in zip(longer[stage], original_fit[stage]):
                assert new["script"] == old["script"]
                if new["status"] == "viable":
                    assert old["status"] in CAPS | {"viable"}
            stats[stage + "_caps"] += sum(row["status"] in CAPS for row in longer[stage])
            if not longer[field]:
                continue
            deadline = time.process_time() + 10
            for row in longer[stage]:
                if row["status"] == "viable":
                    continue
                path = tuple(tuple(op) for op in row["script"])
                status, _ = relation(packet, count, path, deadline,
                                     names=row["status"] == "letter_exhausted")
                assert status == row["status"], (ident, stage, path, row["status"], status)
                checks["replayed_negative_certificates"] += 1
            if original_fit[field] is None:
                exact_rivals = [row["script"] for row in original_fit[stage]
                               if row["status"] == "viable" and row["script"] != [longer[field]]]
                if exact_rivals:
                    provenance[stage] = exact_rivals
                    stats[stage + "_resolved_witnessed_rival"] += 1
        removed_swap = original_fit["swap"]["status"] == "viable" and longer["swap"]["status"] not in CAPS | {"viable"}
        if removed_swap:
            stats["removed_clean_swap_rival"] += 1
        details[ident] = {"arm": arm, "language": language, "confirmed_old_rivals": provenance,
                          "removed_clean_swap_rival": removed_swap,
                          **{k: longer[k] for k in ("two_call", "shared_call", "call")}}
    receipt = {"counts": {".".join(key): value for key, value in summary.items()},
               "checks": checks, "cases": details, "start_utc": start, "end_utc": utc(),
               "seconds": time.perf_counter() - clock}
    save(RESULTS / "horizon_grades.json", receipt)
    print({"counts": receipt["counts"], "checks": checks, "seconds": receipt["seconds"]})


def oracle():
    start, clock = utc(), time.perf_counter()
    inputs = load(RESULTS / "horizon_inputs.json")
    assert inputs["observations"] == record(WORK / "horizon_packets.json")
    packets, truth = (load(WORK / f"{name}.json") for name in ("horizon_packets", "answers"))
    base = load(RESULTS / "source_oracle.json")["cases"]
    summary, checks, items, spellings = defaultdict(Counter), Counter(), {}, {}
    for ident, packet in packets.items():
        answer = truth[ident]
        if answer["arm"] != "plant":
            continue
        deadline = time.process_time() + 12.0
        text = answer["source"]["text"]
        table = chart_table(answer["charts"][1])
        tested, counts = fit_source(packet, text, table, deadline)
        checks.update(counts)
        if tested is None:
            items[ident] = {"capped": "primary"}
            continue
        reference, counts = literal_source_search(packet, text, table, deadline)
        checks.update(counts)
        if reference is None:
            items[ident] = {"capped": "independent"}
            continue
        correct = script_of(answer["edits"])
        row, proofs = {}, {}
        for stage in STAGES:
            scripts = set(tested[stage])
            before = {tuple(tuple(op) for op in path) for path in base[ident][stage]}
            assert correct in scripts == reference[stage] and scripts <= before
            block = summary[answer["language"], stage]
            block["cases"] += 1
            block["exact_site"] += scripts == {correct}
            block["new_exact_site"] += scripts == {correct} and len(before) > 1
            block["rivals"] += len(scripts) > 1
            block["scripts_eliminated"] += len(before - scripts)
            witness_path = min(scripts - {correct}, default=correct)
            n, proofs[stage] = certificate(packet, text, stage, tested[stage][witness_path])
            checks["replayed_registered_cells"] += n
            row[stage] = sorted(scripts)
        items[ident], spellings[ident] = row, proofs
    out = {"counts": {".".join(key): value for key, value in summary.items()}, "checks": checks,
           "cases": items,
           "witnesses": save(WORK / "horizon_oracle_witnesses.json", spellings, compact=True),
           "start_utc": start, "end_utc": utc(), "seconds": time.perf_counter() - clock}
    save(RESULTS / "horizon_oracle.json", out)
    print({"counts": out["counts"], "checks": checks,
           "caps": {i: x["capped"] for i, x in items.items() if "capped" in x},
           "seconds": out["seconds"]})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("export", "score", "grade", "oracle"))
    {"export": export, "score": score, "grade": grades, "oracle": oracle}[parser.parse_args().stage]()
