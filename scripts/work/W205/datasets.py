"""Rebuild public synthetic witnesses and draw the conditional transfer panel."""

from fractions import Fraction

from anchors import frontier, rejection_slots, select, stream, trace
from census import make_contexts
from common import ALPHABET, BOOK, HOLD, KNOWN, LENGTHS, ROOT, SIZE, codes, model, oracle, rng
from packets import context_pool, index_book
from physical import literal_map


PRIOR = ROOT / "results/work/W163"
WITNESSES = PRIOR / "late_witness.json"
ENDPOINTS = PRIOR / "late_depth_check.json"
DRAW_COUNT = 64


def encode(body, schedule, deck):
    a, b, depth = schedule
    reads = {letter: (a * idx + b) % SIZE for idx, letter in enumerate(ALPHABET)}
    return model.encrypt(body, deck, depth, reads)[0]


def reference_cases(previous, endpoints, menu):
    verse, locations, _ = index_book()
    sites = {(runo, line, offset) for runo, _, line, offset in locations}
    context_choices = tuple(context_pool(locations, len(verse)))
    tree = model.Verse("FI30")
    tree.text = verse[:next(offset for runo, _, _, offset in locations if runo == 9) - 1]
    cases = []
    for row in previous["records"]:
        seed, arm = row["seed"], row["arm"]
        schedule = rng(seed, "schedule").choice(menu)
        deck = list(range(SIZE))
        rng(seed, "deck").shuffle(deck)
        assert list(schedule) == row["plant_schedule"] and deck == row["plant_deck"]
        calibration = make_contexts(verse, tree, context_choices, seed)[arm]
        assert [codes(body[:KNOWN]) for body in calibration] == row["calibration_text_codes"]
        assert [encode(body[:KNOWN], schedule, deck) for body in calibration] == row["calibration_wire"]
        for item in row["sources"]:
            case = item["longest"]
            actual_site, alternate_site = case["actual_site"], case["alternative_site"]
            assert tuple(actual_site) in sites and tuple(alternate_site) in sites
            actual, wrong = (verse[site[2]:site[2] + LENGTHS[-1]] for site in (actual_site, alternate_site))
            assert (actual, wrong) == (case["actual"], case["alternative"])
            check = endpoints["checks"][len(cases)]
            assert (seed, actual_site, alternate_site) == (check["seed"], check["actual_site"], check["alternative_site"])
            known_horizons = {tuple(out["schedule"]): out["compatible_target_prefix"] for out in check["outputs"]}
            maximum = known_horizons[schedule]
            assert maximum == known_horizons[tuple(case["schedule"])] and maximum >= case["horizon"]
            cases.append({
                "index": len(cases), "seed": seed, "calibration_arm": arm, "planted": schedule,
                "deck": deck, "contexts": calibration, "actual": actual, "wrong": wrong,
                "sites": [actual_site, alternate_site], "horizon": maximum, "historical_endpoints": check["outputs"],
            })
    assert len(cases) == 8
    return verse, context_choices, cases


def prepare_packet(packet_id, case, contexts, deck, horizons, menu, budget, cache=None):
    planted = case["planted"]
    body_codes = [codes(body) for body in [*contexts, case["actual"]]]
    glyphs = [encode(body, planted, deck) for body in [*contexts, case["actual"]]]
    cribs = [row[:KNOWN] for row in body_codes[:-1]]
    calibration = [row[:KNOWN] for row in glyphs[:-1]]
    if cache is None:
        cache = {}
    key = case["seed"]
    if key not in cache:
        cache[key] = frontier(cribs, calibration, menu, budget)
    fits = cache[key]
    assert case["planted_index"] in fits
    selection = select(fits, body_codes[:-1], planted, deck, f"{packet_id}:uniform")
    ordered = sorted((body_codes[-1], codes(case["wrong"])))
    assert ordered[0][:17] != ordered[1][:17]
    packet = {
        "id": packet_id, "cribs": cribs, "calibration": calibration,
        "candidates": ordered, "targets": [[horizon, glyphs[-1][:horizon]] for horizon in horizons],
        "fits": [[index, sorted(bound.items())] for index, bound in fits.items()],
        "chron": selection["chron"], "uniform": selection["uniform"],
    }
    answer = {
        "id": packet_id, "case": case["index"], "actual_index": ordered.index(body_codes[-1]),
        "body_codes": body_codes, "glyphs": glyphs, "deck": deck, "planted": case["planted_index"],
        "selection": selection,
    }
    return packet, answer


def conditional_choices(case, verse, choices, budget):
    schedule = case["planted"]
    horizon = case["horizon"]
    actual, wrong = [codes(case[key][:horizon]) for key in ("actual", "wrong")]
    actual_ids, wrong_ids = trace(actual, schedule), trace(wrong, schedule)
    literal_left, _ = oracle.trace(actual, range(SIZE), schedule)
    literal_right, _ = oracle.trace(wrong, range(SIZE), schedule)
    assert (actual_ids, wrong_ids) == (literal_left, literal_right)
    partial = literal_map(wrong_ids, actual_ids)
    assert partial is not None
    moved = rejection_slots(partial, list(range(SIZE)))
    assert moved and moved == {slot for x, y in zip(literal_left, literal_right) if x != y for slot in (x, y)}
    accepted = []
    for offsets in choices:
        test = []
        for offset in offsets:
            budget.check()
            tokens = codes(verse[offset:offset + KNOWN])
            slot_ids = trace(tokens, schedule)
            literal_ids, _ = oracle.trace(tokens, range(SIZE), schedule)
            assert slot_ids == literal_ids
            if moved.isdisjoint(slot_ids):
                test.append(offset)
        accepted.append(test)
    probability = Fraction(1)
    for kept, possible in zip(accepted, choices):
        probability *= Fraction(len(kept), len(possible))
    return accepted, {
        "support": sorted(moved), "horizon": horizon,
        "conditional_rows": [len(rows) for rows in accepted], "all_rows": [len(rows) for rows in choices],
        "probability_ratio": [probability.numerator, probability.denominator],
        "probability": float(probability),
    }


def prepare_historical(cases, menu, budget):
    packets, answers, cache = [], [], {}
    for case in cases:
        budget.check()
        horizons = sorted({17, 25, case["horizon"]})
        packet, answer = prepare_packet(
            f"history:{case['index']}", case, case["contexts"], case["deck"], horizons, menu, budget, cache,
        )
        packets.append(packet)
        answers.append(answer)
    return packets, answers


def prepare_transfer(cases, verse, choices, menu, budget):
    packets, answers, panels = [], [], {}
    for case in cases:
        index = case["index"]
        try:
            selected, panels[index] = conditional_choices(case, verse, choices, budget)
            if not all(selected):
                continue
            for draw in range(DRAW_COUNT):
                budget.check()
                packet_id = f"transfer:{index}:{draw}"
                choose = stream(f"{packet_id}:context")
                offsets = [choose.choice(eligible) for eligible in selected]
                contexts = [verse[at:at + length] for at, length in zip(offsets, LENGTHS)]
                deck = list(range(SIZE))
                stream(f"{packet_id}:deck").shuffle(deck)
                packet, answer = prepare_packet(
                    packet_id, case, contexts, deck, [case["horizon"]], menu, budget,
                )
                answer["offsets"] = offsets
                wrong = 1 - answer["actual_index"]
                width, target = packet["targets"][0]
                fit = dict(dict(packet["fits"])[case["planted_index"]])
                ids = trace(packet["candidates"][wrong][:width], case["planted"])
                assert literal_map([*ids, *fit], [*target, *fit.values()]) is not None
                packets.append(packet)
                answers.append(answer)
        except TimeoutError:
            break
    return packets, answers, panels
