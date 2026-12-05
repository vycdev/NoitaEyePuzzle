"""Use natural nearest-neighbor wires with a verified paired representation."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median
from time import perf_counter

import starts395
import wire395


DRIVER = starts395.DRIVER
ROOT_BULK, ROOT_RESULTS, NOTE = starts395.BULK, starts395.RESULTS, starts395.NOTE
BULK, RESULTS = ROOT_BULK / "dual", ROOT_RESULTS / "dual"
NAMESPACE = "W395|dual-wire"
RUNOS = range(38, 44)
NUMBER = 12
ARMS = ("paired", "constrained", "ordinary")


def fast_support(rune, shifts, used, place, length, rules):
    support = -1
    for chart in ("paired", "neighbor"):
        row = shifts[chart]
        delta = [(row[i] - row[(i + 1) % rules.PHASES]) % rules.LABELS for i in range(rules.PHASES)]
        support &= rules.legal_offsets(rune, length, (place[1] - row[place[0]]) % rules.LABELS,
                                       delta[place[0]:] + delta[:place[0]], used)
    return support


def alias_support(rune, support, increments, alphabet, start, length, rules):
    for j in range(length):
        phase = (start + j) % rules.PHASES
        if increments[phase]:
            support &= ~(rune.ranks[alphabet - 1] >> j)
        if j + 1 < length:
            diff = (increments[phase] - increments[(phase + 1) % rules.PHASES]) % rules.LABELS
            support &= ~(rune.deltas[diff] >> j)
        if not support:
            break
    return support


def chart_draw(order, anchors, period, alphabet):
    paired = [None] * period
    increments = [0] * period
    for (a, b), anchor in zip(order, anchors):
        paired[a] = paired[b] = anchor
        increments[b] = 1
    neighbor = [(x + e) % alphabet for x, e in zip(paired, increments)]
    assert len(set(neighbor)) == period
    return {"paired": paired, "neighbor": neighbor}, increments


def natural_row(source, deck, shifts, start):
    return [66, *(deck[(rank + shifts[(start + i) % len(shifts)]) % len(deck)] for i, rank in enumerate(source))]


def fast_trial(runes, occupied, lang, index, attempt, drivers):
    rules, distinct = drivers["protocol"], drivers["distinct"]

    def stream(*parts):
        return rules.seeded(NAMESPACE, lang, index, attempt, *parts)

    order = rules.pairing(stream("phase-pairs"))
    shifts, increments = chart_draw(order, distinct.draw_anchors(stream("anchors")), rules.PHASES, rules.LABELS)
    deck = list(range(rules.LABELS))
    stream("glyph-order").shuffle(deck)
    mask = stream("phase-mask").randrange(1, 256)
    draw_runo = stream("runes")
    numbers = [draw_runo.choice(RUNOS) for _ in rules.LENGTHS]
    pending = defaultdict(list)
    windows = []
    palette = {arm: [] for arm in ARMS}
    for body, (number, framed, phase) in enumerate(zip(numbers, rules.LENGTHS, rules.starts(mask))):
        length = framed - 1
        rune = runes[number]
        pool = fast_support(rune, shifts, occupied[number] + pending[number], (phase, deck.index(66)), length, rules)
        eligible = alias_support(rune, pool, increments, wire395.ALPHABETS[lang], phase, length, rules)
        count = rules.popcount(eligible)
        if not count:
            return f"constrained_empty_{body}", None
        chosen = stream("start", body, "constrained").randrange(count)
        lo = rules.kth_bit(eligible, chosen)
        restricted = [number, lo, lo + length, count, chosen]
        pending[number].append((lo, lo + length))
        available = pool & ~rules.interval(max(0, lo - length + 1), lo + length)
        total = rules.popcount(available)
        if not total:
            return f"ordinary_empty_{body}", None
        sampled = stream("start", body, "ordinary").randrange(total)
        other = rules.kth_bit(available, sampled)
        ordinary = [number, other, other + length, total, sampled]
        pending[number].append((other, other + length))
        windows.append({"constrained": restricted, "ordinary": ordinary, "ordinary_before": rules.popcount(pool)})
        ranks = rune.source[lo:lo + length]
        for arm, source, key in (("paired", ranks, "paired"), ("constrained", ranks, "neighbor"),
                                 ("ordinary", rune.source[other:other + length], "neighbor")):
            palette[arm].append(natural_row(source, deck, shifts[key], phase))
    missing = [rules.LABELS - len({glyph for row in palette[arm] for glyph in row[1:]}) for arm in ARMS]
    if any(missing):
        return "missing_" + "_".join(map(str, missing)), None
    return "accepted", {"windows": windows, "mask": mask, "glyph_order": deck, "increments": increments,
                        "pairing": rules.canonical(order), "shifts": shifts, "wires": palette}


def make_generation(drivers):
    started = perf_counter()
    rules, packets = drivers["protocol"], drivers["packets395"]
    text = NOTE.read_text(encoding="utf-8").split("### Follow-up D", 1)[1].split("\n### ", 1)[0].split("\n## ", 1)[0]
    rules.store(RESULTS / "freeze.json", {"utc": DRIVER["stamp"](), "protocol": "### Follow-up D" + text,
                "code_sha256": rules.sha(Path(__file__)), "primary_freeze_sha256": rules.sha(ROOT_RESULTS / "freeze.json"),
                "starts_code_sha256": rules.sha(Path(starts395.__file__)), "wire_code_sha256": rules.sha(Path(wire395.__file__))})
    stages = {name: [] for name in ("training", "registration", "holdout")}
    cases, filter_inputs = [], []
    for lang, load in zip(packets.EDITIONS, (rules.english_runes, rules.finnish_runes)):
        book = load()
        runes = {r: rules.Rune(book[r - 1]) for r in RUNOS}
        occupied = defaultdict(list)
        for index in range(NUMBER):
            case = {"language": lang, "index": index, "attempts": [], "status": "proposal_cap"}
            cases.append(case)
            for attempt in range(1, rules.PROPOSALS + 1):
                result, frame = fast_trial(runes, occupied, lang, index, attempt, drivers)
                case["attempts"].append(result)
                if frame is not None:
                    break
            if frame is None:
                continue
            case.update(frame, status="complete")
            for row in frame["windows"]:
                for kind in ("constrained", "ordinary"):
                    r, lo, hi, *_ = row[kind]
                    occupied[r].append((lo, hi))
            for arm, wire in frame["wires"].items():
                packets.assert_anatomy(wire)
                token = rules.ticket(NAMESPACE, lang, index, arm)
                for stage, strip in packets.segment(wire).items():
                    stages[stage].append({"id": token, "panels": strip})
                filter_inputs.append({"id": token, "wire": wire, "deck": frame["glyph_order"],
                                      "alphabet": wire395.ALPHABETS[lang]})
    files = {}
    for stage, rows in stages.items():
        rules.seeded(NAMESPACE, stage, "order").shuffle(rows)
        path = BULK / f"transfer_{stage}.json"
        rules.store(path, rows)
        files[path.name] = rules.sha(path)
    rules.seeded(NAMESPACE, "filter", "order").shuffle(filter_inputs)
    for stem, data in (("filter_inputs", filter_inputs), ("evaluation", cases)):
        path = BULK / f"{stem}.json"
        rules.store(path, data)
        files[path.name] = rules.sha(path)
    rules.store(RESULTS / "transfer_registration_input.json",
                {"sha256": files["transfer_registration.json"], "tickets": len(stages["registration"])})
    rules.store(RESULTS / "generation.json", {"sha256": files, "tickets": len(filter_inputs),
                "cases": len(cases), "wall_seconds": perf_counter() - started})
    print({"tickets": len(filter_inputs), "draws": sum(len(case["attempts"]) for case in cases)}, flush=True)


def check_frozen(rules):
    receipt = rules.read(RESULTS / "freeze.json")
    primary = ROOT_RESULTS / "freeze.json"
    assert rules.sha(Path(__file__)) == receipt["code_sha256"]
    assert rules.sha(primary) == receipt["primary_freeze_sha256"]
    assert rules.sha(Path(starts395.__file__)) == receipt["starts_code_sha256"]
    assert rules.sha(Path(wire395.__file__)) == receipt["wire_code_sha256"]
    prior = rules.read(primary)
    for kind in ("inputs", "source"):
        for name, digest in prior[kind].items():
            assert rules.sha(DRIVER["ROOT"] / name) == digest
    for name, digest in prior["binaries"].items():
        assert rules.sha(ROOT_BULK / name) == digest


def exact_filter(drivers):
    began = perf_counter()
    rules = drivers["protocol"]
    path = BULK / "filter_inputs.json"
    assert rules.sha(path) == rules.read(RESULTS / "generation.json")["sha256"][path.name]
    counts = {row["id"]: starts395.decisions(row, rules.PHASES, rules.OFFSET) for row in rules.read(path)}
    out = BULK / "filter_sealed.json"
    rules.store(out, counts)
    rules.store(RESULTS / "filter_seal.json", {"input_sha256": rules.sha(path), "sha256": rules.sha(out),
               "duration_seconds": perf_counter() - began, "tickets": len(counts)})


def audit_trial(book, occupied, lang, index, attempt, drivers):
    rules, replay, distinct = (drivers[name] for name in ("protocol", "replay", "distinct"))

    def stream(*parts):
        return replay.rng(NAMESPACE, lang, index, attempt, *parts)

    pair_order = replay.phase_order(stream("phase-pairs"))
    anchors = distinct.independent_anchors(stream("anchors"))
    owner = {r: (anchors[i], sign) for i, pair in enumerate(pair_order) for sign, r in enumerate(pair)}
    increments = [owner[r][1] for r in range(rules.PHASES)]
    shifts = {"paired": [owner[r][0] for r in range(rules.PHASES)],
              "neighbor": [sum(owner[r]) % rules.LABELS for r in range(rules.PHASES)]}
    glyphs = list(range(rules.LABELS))
    stream("glyph-order").shuffle(glyphs)
    charts = {key: replay.deck_rows(row, glyphs) for key, row in shifts.items()}
    mask = stream("phase-mask").randrange(1, 256)
    starts = replay.origins(mask, rules.OFFSET)
    numbers = stream("runes")
    pending = defaultdict(list)
    windows = []
    wires = {arm: [] for arm in ARMS}
    alphabet = wire395.ALPHABETS[lang]
    for body, (framed, start) in enumerate(zip(rules.LENGTHS, starts)):
        r = numbers.randrange(RUNOS.start, RUNOS.stop)
        length = framed - 1
        source = book[r - 1]
        support = [set(replay.literal_starts(source, length, charts[arm][start].index(66),
                                            perm[start:] + perm[:start], occupied[r] + pending[r]))
                   for arm, perm in shifts.items()]
        initial = sorted(set.intersection(*support))
        indices = [(start + j) % rules.PHASES for j in range(length)]
        changed_near = [increments[i] for i in indices]
        restricted = []
        for at in initial:
            trial = [source[at + j] + bit for j, bit in enumerate(changed_near)]
            if max(trial) < alphabet and all(a != b for a, b in zip(trial, trial[1:])):
                restricted.append(at)
        if not restricted:
            return f"constrained_empty_{body}", None
        chosen = stream("start", body, "constrained").randrange(len(restricted))
        lo = restricted[chosen]
        at_end = lo + length
        alternate = [i for i in initial if i + length <= lo or i >= at_end]
        if not alternate:
            return f"ordinary_empty_{body}", None
        draw = stream("start", body, "ordinary").randrange(len(alternate))
        other = alternate[draw]
        windows.append({"constrained": [r, lo, at_end, len(restricted), chosen],
                        "ordinary": [r, other, other + length, len(alternate), draw], "ordinary_before": len(initial)})
        pending[r].extend(((lo, at_end), (other, other + length)))
        natural = source[lo:at_end]
        ordinary = source[other:other + length]
        rows = [charts["paired"][i] for i in indices]
        shifted = [charts["neighbor"][i] for i in indices]
        original_glyphs = [row[rank] for row, rank in zip(shifted, natural)]
        edited_ranks = [row.index(glyph) for row, glyph in zip(rows, original_glyphs)]
        assert edited_ranks == [rank + bit for rank, bit in zip(natural, changed_near)]
        assert max(edited_ranks) < alphabet and all(a != b for a, b in zip(edited_ranks, edited_ranks[1:]))
        assert [row[rank] for row, rank in zip(rows, edited_ranks)] == original_glyphs
        wires["paired"].append([66, *(row[rank] for row, rank in zip(rows, natural))])
        wires["constrained"].append([66, *original_glyphs])
        wires["ordinary"].append([66, *(row[rank] for row, rank in zip(shifted, ordinary))])
    missing = [rules.LABELS - len({glyph for p in wires[arm] for glyph in p[1:]}) for arm in ARMS]
    if any(missing):
        return "missing_" + "_".join(map(str, missing)), None
    return "accepted", {"windows": windows, "mask": mask, "glyph_order": glyphs, "increments": increments,
                        "pairing": replay.normalized_pairs(pair_order), "shifts": shifts, "wires": wires}


def verify(drivers):
    began = perf_counter()
    rules, replay, verify_scores, packets = (drivers[name] for name in ("protocol", "replay", "replay395", "packets395"))
    data, sealed = verify_scores.read_sealed(BULK, RESULTS)
    filter_path = BULK / "filter_sealed.json"
    filter_seal = rules.read(RESULTS / "filter_seal.json")
    assert filter_seal["sha256"] == rules.sha(filter_path)
    assert filter_seal["input_sha256"] == rules.sha(BULK / "filter_inputs.json")
    checks = rules.read(filter_path)
    filter_inputs = {row["id"]: row for row in rules.read(BULK / "filter_inputs.json")}
    assert checks.keys() == sealed["selection"].keys() == filter_inputs.keys()
    cases = rules.read(BULK / "evaluation.json")
    assert len(cases) == NUMBER * len(packets.EDITIONS)
    sources = {lang: replay.independent_books(lang) for lang in packets.EDITIONS}
    occupied = {lang: defaultdict(list) for lang in packets.EDITIONS}
    reports = []
    for case in cases:
        lang, index = case["language"], case["index"]
        row = {"language": lang, "index": index, "status": case["status"], "attempts": len(case["attempts"])}
        reports.append(row)
        for attempt, outcome in enumerate(case["attempts"], 1):
            tested, found = audit_trial(sources[lang], occupied[lang], lang, index, attempt, drivers)
            assert tested == outcome
            if found:
                assert attempt == len(case["attempts"]) and case["status"] == "complete"
                assert all(case[key] == value for key, value in found.items())
        if case["status"] != "complete":
            assert not found and len(case["attempts"]) == rules.PROPOSALS
            continue
        assert found
        row["eligibility"] = []
        for panel in found["windows"]:
            for kind in ("constrained", "ordinary"):
                r, lo, hi, count, _ = panel[kind]
                assert all(hi <= x or y <= lo for x, y in occupied[lang][r])
                occupied[lang][r].append((lo, hi))
            row["eligibility"].append(panel["constrained"][3] / panel["ordinary_before"])
        starts = replay.origins(case["mask"], rules.OFFSET)
        assert set(starts) == {0, rules.OFFSET}
        assert len(set(case["shifts"]["paired"])) == 17 and len(set(case["shifts"]["neighbor"])) == 34
        assert set(Counter(case["shifts"]["paired"]).values()) == {2}
        for arm, wire in found["wires"].items():
            token = rules.ticket(NAMESPACE, lang, index, arm)
            packets.assert_anatomy(wire)
            filtered = filter_inputs[token]
            assert filtered["wire"] == wire and filtered["deck"] == case["glyph_order"]
            answer = checks[token]
            for stage, strip in packets.segment(wire).items():
                assert strip == data[stage][token]
            result = verify_scores.verify_ticket(data, sealed, token, case)
            row[arm] = {"filter_status": answer["status"], "filter_starts": answer["admissible_masks"],
                        "unary_pruned": sum(v is not None for v in answer["unary_first_conflict"]),
                        "unresolved_masks": answer["unresolved_masks"], **result}
            if arm != "ordinary":
                witness = case["shifts"]["paired"]
                wire395.replay_witness(list(wire395.fragments(wire, starts, "full")), case["glyph_order"],
                                       witness, wire395.ALPHABETS[lang])
                assert answer["status"] != "reject"
    summary = {}
    for lang in packets.EDITIONS:
        batch = [row for row in reports if row["language"] == lang and row["status"] == "complete"]
        arms = {}
        for arm in ARMS:
            grades = [row[arm] for row in batch]
            calls = [row["widths"]["24"]["call"] for row in grades if row["status"] == "complete"]
            arms[arm] = {"fit_and_score_complete": len(calls), "calls": sum(calls),
                         "conditional_filter": dict(Counter(row["filter_status"] for row in grades)),
                         "mean_gain": mean(row["widths"]["24"]["gain"] for row in grades if row["status"] == "complete")
                         if calls else None}
        shares = [p for row in batch for p in row["eligibility"]]
        combined = arms["constrained"]["calls"]
        summary[lang] = {"complete_triples": len(batch), "arms": arms,
                         "eligible_share_median": median(shares) if shares else None,
                         "eligible_share_range": [min(shares), max(shares)] if shares else None,
                         "transferable_dual_alias": "yes" if combined >= 9 else "no" if
                         combined + NUMBER - arms["constrained"]["fit_and_score_complete"] < 9 else "unresolved"}
    rules.store(RESULTS / "audit.json", {"summary": summary, "cases": reports, "wall_seconds": perf_counter() - began})
    print(summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "select", "register", "score", "filter", "audit"))
    action = parser.parse_args().stage
    BULK.mkdir(exist_ok=True)
    RESULTS.mkdir(exist_ok=True)
    drivers = DRIVER["load_modules"](BULK, RESULTS)
    drivers["predictor"].BULK = drivers["replay"].BULK = ROOT_BULK
    if action == "generate":
        make_generation(drivers)
    else:
        check_frozen(drivers["protocol"])
        if action in ("filter", "audit"):
            (exact_filter if action == "filter" else verify)(drivers)
        else:
            getattr(drivers["transfer"], action)()


if __name__ == "__main__":
    main()
