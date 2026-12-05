"""Use extra natural rank windows to measure the effect of more fitting cells."""

import argparse
from collections import defaultdict
from pathlib import Path
from runpy import run_path
from time import perf_counter


DRIVER = run_path(str(Path(__file__).with_name("run.py")))
MAIN_BULK, MAIN_RESULTS, NOTE = (DRIVER[key] for key in ("MAIN_BULK", "MAIN_RESULTS", "NOTE"))
NAMESPACE = "W395|exposure"
FITTING = 6
DOSES = (1, 2, 3)
RUNOS = range(1, 10)
LENGTH = 126
PRIMARY_STAGES = ("training", "registration", "holdout")


def paths(dose):
    return MAIN_BULK / f"exposure{dose}", MAIN_RESULTS / f"exposure{dose}"


def seed(rules, lang, index, block, panel):
    return rules.seeded(NAMESPACE, lang, index, block, panel, "start")


def chart_deltas(chart, start, width):
    phase = chart[start:] + chart[:start]
    return [(a - b) % width for a, b in zip(phase, phase[1:] + phase[:1])]


def choose_window(runes, occupied, case, start, rng, rules):
    length = LENGTH - 1
    charts, deck = case["shifts"], case["glyph_order"]
    rank66 = deck.index(rules.ANCHOR)
    forbidden = [(rank66 - chart[start]) % rules.LABELS for chart in charts.values()]
    deltas = [chart_deltas(chart, start, rules.LABELS) for chart in charts.values()]
    support = {}
    for r in RUNOS:
        allowed = -1
        for head, adjacent in zip(forbidden, deltas):
            allowed &= rules.legal_offsets(runes[r], length, head, adjacent, occupied[r])
        support[r] = allowed
    counts = {r: rules.popcount(allowed) for r, allowed in support.items()}
    total = sum(counts.values())
    if not total:
        return None
    draw = rng.randrange(total)
    cursor = draw
    for r in RUNOS:
        if cursor < counts[r]:
            lo = rules.kth_bit(support[r], cursor)
            return [r, lo, lo + length, total, draw]
        cursor -= counts[r]
    raise AssertionError("invalid start draw")


def make_block(case, index, block, starts, runes, used, rules):
    lang = case["language"]
    charts, deck = case["shifts"], case["glyph_order"]
    additions = []
    for panel, start in enumerate(starts[:FITTING]):
        window = choose_window(runes, used, case, start, seed(rules, lang, index, block, panel), rules)
        if window is None:
            return {"status": "empty_support", "rows": additions}
        r, lo, hi, *_ = window
        used[r].append((lo, hi))
        source = runes[r].source[lo:hi]
        rows = {arm: [rules.ANCHOR, *(deck[(plain + shifts[(start + i) % rules.PHASES]) % rules.LABELS]
                                       for i, plain in enumerate(source))]
                for arm, shifts in charts.items()}
        try:
            twin, = rules.euler_twin([rows["paired"]], NAMESPACE, lang, f"{index}|{block}|{panel}")
        except RuntimeError as err:
            return {"status": "euler_cap", "rows": additions, "window": window, "reason": str(err)}
        rows["euler"] = twin
        assert all(len(row) == LENGTH and all(a != b for a, b in zip(row, row[1:])) for row in rows.values())
        additions.append({"window": window, "wires": rows})
    return {"status": "complete", "rows": additions}


def outputs_for(dose, case, blocks, packets, rules):
    lang, index = case["language"], case["index"]
    for arm, wire in dict(case["wires"], euler=case["euler_panels"]).items():
        token = rules.ticket(f"{NAMESPACE}|dose{dose}", lang, index, arm)
        strips = packets.segment(wire)
        shifted = []
        for panel, original in enumerate(strips["training"]):
            prefix = [glyph for block in blocks[:dose] for glyph in block["rows"][panel]["wires"][arm][24:]]
            assert len(prefix) == dose * 3 * rules.PHASES
            shifted.append(prefix + original)
        strips["training"] = shifted
        yield token, strips


def generate(drivers):
    start = perf_counter()
    rules, packets = drivers["protocol"], drivers["packets395"]
    source = MAIN_BULK / "quartets.json"
    expected = rules.read(MAIN_RESULTS / "generation.json")["sha256"][source.name]
    assert rules.sha(source) == expected
    protocol = NOTE.read_text(encoding="utf-8").split("### Follow-up B", 1)[1].split("\n### ", 1)[0].split("\n## ", 1)[0]
    rules.store(MAIN_RESULTS / "exposure_freeze.json", {"utc": DRIVER["stamp"](), "protocol": "### Follow-up B" + protocol,
                "code_sha256": rules.sha(Path(__file__)), "primary_packets_sha256": expected,
                "primary_freeze_sha256": rules.sha(MAIN_RESULTS / "freeze.json"), "doses": list(DOSES)})
    runes = {lang: {r: rules.Rune(book[r - 1]) for r in RUNOS} for lang, book in
             zip(packets.EDITIONS, (rules.english_runes(), rules.finnish_runes()))}
    occupied = {lang: defaultdict(list) for lang in packets.EDITIONS}
    supplements = []
    splits = {dose: {stage: [] for stage in PRIMARY_STAGES} for dose in DOSES}
    for case in rules.read(source)["cases"]:
        lang, index = case["language"], case["index"]
        record = {"language": lang, "index": index, "status": case["status"], "blocks": []}
        supplements.append(record)
        if case["status"] != "complete":
            continue
        starts = rules.starts(case["mask"])
        for dose in DOSES:
            block = make_block(case, index, dose, starts, runes[lang], occupied[lang], rules)
            record["blocks"].append(block)
            if block["status"] != "complete":
                break
            for token, stages in outputs_for(dose, case, record["blocks"], packets, rules):
                for stage, cells in stages.items():
                    splits[dose][stage].append({"id": token, "panels": cells})
    receipt = {"doses": {}}
    for dose in DOSES:
        bulk, compact = paths(dose)
        bulk.mkdir()
        compact.mkdir()
        hashes = {}
        for stage, rows in splits[dose].items():
            path = bulk / f"transfer_{stage}.json"
            rules.seeded(NAMESPACE, "dose", dose, f"{stage}-order").shuffle(rows)
            rules.store(path, rows)
            hashes[path.name] = rules.sha(path)
        count = len(splits[dose]["training"])
        rules.store(compact / "generation.json", {"sha256": hashes, "tickets": count})
        rules.store(compact / "transfer_registration_input.json",
                    {"sha256": hashes["transfer_registration.json"], "tickets": count})
        receipt["doses"][dose] = {"tickets": count, "fit_cells": 533 + 6 * 102 * dose, "sha256": hashes}
    path = MAIN_BULK / "exposure_quartets.json"
    rules.store(path, supplements)
    receipt.update(answers_sha256=rules.sha(path), wall_seconds=perf_counter() - start)
    rules.store(MAIN_RESULTS / "exposure_generation.json", receipt)
    print({"tickets": {k: v["tickets"] for k, v in receipt["doses"].items()}, "seconds": receipt["wall_seconds"]})


def configure(dose):
    bulk, compact = paths(dose)
    drivers = DRIVER["load_modules"](bulk, compact)
    drivers["predictor"].BULK = drivers["replay"].BULK = MAIN_BULK
    original = drivers["protocol"].LENGTHS
    drivers["transfer"].LENGTHS = tuple(n + dose * 102 if i < FITTING else n for i, n in enumerate(original))
    return drivers


def check_frozen(rules):
    fixed = rules.read(MAIN_RESULTS / "exposure_freeze.json")
    assert fixed["code_sha256"] == rules.sha(Path(__file__))
    assert fixed["primary_freeze_sha256"] == rules.sha(MAIN_RESULTS / "freeze.json")
    assert fixed["primary_packets_sha256"] == rules.sha(MAIN_BULK / "quartets.json")
    prior = rules.read(MAIN_RESULTS / "freeze.json")
    for kind in ("inputs", "source"):
        for name, digest in prior[kind].items():
            assert rules.sha(DRIVER["ROOT"] / name) == digest
    for name, digest in prior["binaries"].items():
        assert rules.sha(MAIN_BULK / name) == digest


def literal_support(source, differences, used, charts, shifts, phase, rules):
    head = {cols[phase].index(66) for cols in charts.values()}
    length = LENGTH - 1
    legal = [i for i in range(len(source) - length + 1)
             if source[i] not in head and all(i >= hi or i + length <= lo for lo, hi in used)]
    for j in range(length - 1):
        a = (phase + j) % rules.PHASES
        b = (a + 1) % rules.PHASES
        forbidden = {(s[a] - s[b]) % rules.LABELS for s in shifts.values()}
        legal = [i for i in legal if differences[i + j] not in forbidden]
        if not legal:
            break
    return legal


def audit_supplements(primary, records, drivers):
    rules, replay, packets = (drivers[name] for name in ("protocol", "replay", "packets395"))
    occupied = {lang: defaultdict(list) for lang in packets.EDITIONS}
    sources = {lang: replay.independent_books(lang) for lang in packets.EDITIONS}
    differences = {lang: {r: [(b - a) % rules.LABELS for a, b in zip(book[r - 1], book[r - 1][1:])]
                          for r in RUNOS}
                   for lang, book in sources.items()}
    checked = defaultdict(lambda: {"blocks": 0, "source_windows": 0, "natural_wires": 0, "euler_cells_changed": 0})
    for original, record in zip(primary, records):
        lang, index = original["language"], original["index"]
        assert (lang, index, original["status"]) == (record["language"], record["index"], record["status"])
        if original["status"] != "complete":
            assert not record["blocks"]
            continue
        charts = {arm: replay.deck_rows(shifts, original["glyph_order"]) for arm, shifts in original["shifts"].items()}
        starts = replay.origins(original["mask"], rules.OFFSET)
        assert record["blocks"]
        for i, block in enumerate(record["blocks"], 1):
            number = len(block["rows"])
            if block["status"] == "complete":
                assert number == FITTING
                checked[lang]["blocks"] += 1
            else:
                assert i == len(record["blocks"]) and number < FITTING
            for panel in range(min(FITTING, number + 1)):
                phase = starts[panel]
                support = [(r, lo) for r in RUNOS for lo in literal_support(
                    sources[lang][r - 1], differences[lang][r], occupied[lang][r], charts,
                    original["shifts"], phase, rules)]
                if panel == number and block["status"] == "empty_support":
                    assert not support
                    break
                draw = replay.rng(NAMESPACE, lang, index, i, panel, "start").randrange(len(support))
                r, lo = support[draw]
                hi = lo + LENGTH - 1
                if panel == number:
                    assert block["status"] == "euler_cap"
                    assert [r, lo, hi, len(support), draw] == block["window"]
                    occupied[lang][r].append((lo, hi))
                    break
                saved = block["rows"][panel]
                assert saved["window"] == [r, lo, hi, len(support), draw]
                assert all(hi <= a or b <= lo for a, b in occupied[lang][r])
                occupied[lang][r].append((lo, hi))
                checked[lang]["source_windows"] += 1
                for arm, cols in charts.items():
                    # Chart reconstruction uses physical wheel rotation, independently of generator arithmetic.
                    decoded = [66]
                    for j, rank in enumerate(sources[lang][r - 1][lo:hi]):
                        read_row = cols[(phase + j) % len(cols)]
                        glyph = read_row[rank]
                        assert read_row.index(glyph) == rank
                        decoded.append(glyph)
                    assert decoded == saved["wires"][arm]
                    checked[lang]["natural_wires"] += 1
                paired, twin = (saved["wires"][arm] for arm in ("paired", "euler"))
                if paired != twin:
                    changed = replay.audit_twin([paired], [twin])
                    checked[lang]["euler_cells_changed"] += changed
    return dict(checked)


def audit_ticket(drivers, case, panels, sealed, token, dose):
    transfer, rules, replay, audit_helpers = (drivers[name] for name in ("transfer", "protocol", "replay", "replay395"))
    training, guide, test = (panels[stage][token] for stage in PRIMARY_STAGES)
    chosen, registered, scored = (sealed[stage][token] for stage in ("selection", "registration", "score"))
    assert sum(map(len, training)) == 533 + 6 * 102 * dose and sum(map(len, test)) == 140
    result = transfer.verify_ticket(training, guide, test, chosen, registered, scored, case)
    if result["status"] != "complete":
        return result
    pairs = chosen["matching"]
    learned = replay.origins(chosen["start_mask"] << 3, rules.OFFSET)[:FITTING]
    truth = replay.origins(case["mask"], rules.OFFSET)[FITTING:]
    counts = audit_helpers.fitted_counts(training, learned)
    audit_helpers.check_registration(guide, counts, pairs, registered)
    for row in result["widths"].values():
        selected = row["pooled_starts"]
        terms = [audit_helpers.score_terms(test, selected, counts, g) for g in (pairs, audit_helpers.SINGLETONS)]
        row["call"] = audit_helpers.verify_call(*terms, 140, row["gain"])
        row["correct_starts"] = sum(a == b for a, b in zip(selected, truth))
    oracle = [replay.log_value(audit_helpers.score_terms(test, truth, counts, g)) / 140
              for g in (audit_helpers.SINGLETONS, pairs)]
    result["oracle_test_starts"] = {"pooled_nats": oracle[1], "gain": oracle[1] - oracle[0]}
    result["paired_call"] = result["widths"]["24"]["call"] and result["correct_pairs"] >= 12
    return result


def audit(drivers):
    started = perf_counter()
    rules, packets = drivers["protocol"], drivers["packets395"]
    check_frozen(rules)
    data = MAIN_BULK / "exposure_quartets.json"
    receipt = rules.read(MAIN_RESULTS / "exposure_generation.json")
    assert receipt["answers_sha256"] == rules.sha(data)
    primary = rules.read(MAIN_BULK / "quartets.json")["cases"]
    supplemental = rules.read(data)
    assert len(primary) == len(supplemental) == packets.PACKETS * len(packets.EDITIONS)
    draws = audit_supplements(primary, supplemental, drivers)
    by_dose = {}
    for dose in DOSES:
        before = perf_counter()
        drivers = configure(dose)
        bulk, compact = paths(dose)
        replay_helpers = drivers["replay395"]
        panels, sealed = replay_helpers.read_sealed(bulk, compact)
        rows = []
        seen = set()
        for case, record in zip(primary, supplemental):
            lang, index = case["language"], case["index"]
            row = {"language": lang, "index": index, "status": case["status"]}
            rows.append(row)
            if case["status"] != "complete":
                continue
            blocks = record["blocks"]
            if dose > len(blocks) or blocks[dose - 1]["status"] != "complete":
                row["status"] = blocks[-1]["status"]
                continue
            for arm, wire in dict(case["wires"], euler=case["euler_panels"]).items():
                opaque = rules.ticket(f"{NAMESPACE}|dose{dose}", lang, index, arm)
                assert opaque not in seen
                seen.add(opaque)
                for index_in_panel, original in enumerate(wire[:FITTING]):
                    parts = [block["rows"][index_in_panel]["wires"][arm][24:] for block in blocks[:dose]]
                    assert panels["training"][opaque][index_in_panel] == sum(parts, []) + original[24:]
                guide = [body[24:24 + (len(body) - 24) // 2] for body in wire[FITTING:]]
                test = [body[24 + (len(body) - 24) // 2:] for body in wire[FITTING:]]
                assert guide == panels["registration"][opaque] and test == panels["holdout"][opaque]
                row[arm] = audit_ticket(drivers, case, panels, sealed, opaque, dose)
        assert seen == sealed["selection"].keys()
        summary = replay_helpers.grade(rows)
        rules.store(compact / "audit.json", {"summary": summary, "cases": rows, "seconds": perf_counter() - before})
        by_dose[dose] = summary
        print({"blocks": dose, "qualification": {lang: summary[lang]["qualification"] for lang in summary}}, flush=True)
    rules.store(MAIN_RESULTS / "exposure_audit.json", {"draw_replay": draws, "summary": by_dose,
                                                     "seconds": perf_counter() - started})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "select", "register", "score", "audit"))
    parser.add_argument("dose", type=int, nargs="?", choices=DOSES)
    args = parser.parse_args()
    if args.stage in ("generate", "audit"):
        assert args.dose is None
        drivers = DRIVER["load_modules"](MAIN_BULK, MAIN_RESULTS)
        if args.stage == "generate":
            generate(drivers)
        else:
            audit(drivers)
    else:
        drivers = configure(args.dose)
        check_frozen(drivers["protocol"])
        getattr(drivers["transfer"], args.stage)()


if __name__ == "__main__":
    main()
