"""Test interval widening when one true training start falls outside the hint."""

import argparse
from collections import Counter

from common import GEN, RESULTS, TRAIN, WIDTH, answer_path, digest, input_path, native, read, rng, utc, w150, write
from fit import live, physical_forecast, register, search
from verify import replay_source, reverse_support, source_index

ARMS = ("fault_narrow", "fault_wide", "clean_wide")
MENUS = {"fault_narrow": tuple(range(3)), "fault_wide": tuple(range(5)), "clean_wide": tuple(range(5))}
GUARD = 4


def path(edition, role):
    return GEN / f"offset_{edition}_{role}.json"


def padded(glyphs, generator):
    def grow_outside(boundary):
        labels = []
        for _ in range(GUARD):
            slot = generator.randrange(82)
            label = slot + (slot >= boundary)
            labels.append(label)
            boundary = label
        return labels

    return grow_outside(glyphs[0])[::-1] + glyphs + grow_outside(glyphs[-1])


def generate(edition):
    primary = read(input_path(edition))
    cases = []
    answers = []
    for row in read(answer_path(edition)):
        if row["arm"] != "variable":
            continue
        case = row["case"]
        pick = rng(edition, case, "hints", cohort="offset")
        bad = pick.randrange(TRAIN)
        direction = pick.choice((-1, 1))
        clean = [pick.randrange(-1, 2) for _ in row["windows"]]
        clean[bad] = direction
        fault = list(clean)
        fault[bad] = 2 * direction
        observations = {arm: [] for arm in ARMS}
        full = []
        truth = {arm: [] for arm in ARMS}
        for i, window in enumerate(row["windows"]):
            field = padded(window["glyphs"], rng(edition, case, f"margin-{i}", cohort="offset"))
            full.append(field)
            for arm, menu in MENUS.items():
                radius = len(menu) // 2
                hint = clean[i] if arm == "clean_wide" else fault[i]
                crop = GUARD + hint - radius
                observed = dict(view=field[crop:crop + WIDTH + 2 * radius])
                truth[arm].append(radius - hint)
                if i < TRAIN:
                    observed["source"] = "".join(window["blocks"])
                observations[arm].append(observed)
        cases.append(dict(id=row["id"], views=observations))
        answers.append(dict(id=row["id"], case=case, bad=bad, starts=truth, padded=full))
    write(path(edition, "inputs"), dict(units=primary["units"], capacity=primary["capacity"], cases=cases))
    write(path(edition, "answers"), dict(time=utc(), cases=answers))


def run(edition):
    register()
    before = native.cpu()
    source = path(edition, "inputs")
    public = read(source)
    units, capacity = public["units"], public["capacity"]
    cases = []
    for packet in public["cases"]:
        data = {}
        for arm, menu in MENUS.items():
            rows = packet["views"][arm]
            cells, _ = search("variable", units, capacity, rows[:TRAIN], [menu] * TRAIN)
            targets = [physical_forecast(row["view"], menu, cells, units) for row in rows[TRAIN:]]
            ranks = [sorted({cell["starts"][i] for cell in live(cells)}) for i in range(TRAIN)]
            data[arm] = dict(cells=cells, calls=targets, ranks=ranks)
        cases.append(dict(id=packet["id"], data=data))
    write(path(edition, "sealed"), dict(time=utc(), input_sha=digest(source), cases=cases, cpu=native.cpu() - before))


def seal():
    paths = [path(edition, "sealed") for edition in w150.ALPHABET]
    write(RESULTS / "offset_seal.json", dict(time=utc(), sha256={p.name: digest(p) for p in paths}))


def impossible(routes):
    allowed = {}
    for row in routes:
        if row is None:
            return True
        for glyph, domain in row.items():
            allowed[glyph] = allowed.get(glyph, domain) & domain
            if not allowed[glyph]:
                return True
    return False


def score_case(units, capacity, arm, observed, actual, secret, fit, charts, indexed):
    menu = MENUS[arm]
    expected = secret["starts"][arm]
    by_row = [{start: reverse_support("variable", units, capacity, [row], [start]) for start in menu}
              for row in observed[:TRAIN]]
    for cell in fit["cells"]:
        routes = [table[s] for table, s in zip(by_row, cell["starts"])]
        if cell.get("reason") == "local":
            assert impossible(routes)
    calls = []
    for i, (window, correct_start, row, field) in enumerate(zip(
            actual, expected, observed, secret["padded"])):
        cut = replay_source(window, indexed)
        first = GUARD - correct_start
        assert row["view"] == field[first:first + WIDTH + len(menu) - 1]
        assert len(field) == WIDTH + 2 * GUARD and not any(a == b for a, b in zip(field, field[1:]))
        assert field[GUARD:GUARD + WIDTH] == [charts[unit] for unit in cut]
        if i < TRAIN:
            continue
        prediction = fit["calls"][i - TRAIN]
        if prediction is None:
            continue
        u, v = prediction["start"] - correct_start, prediction["stop"] - correct_start
        assert 0 <= u < v <= WIDTH
        blocks = cut[u:v]
        sample = row["view"][prediction["start"]:prediction["stop"]]
        expected_text = "".join(cut[u:])[:8]
        correct = (blocks == prediction["parts"] and [charts[unit] for unit in blocks] == sample
                   and expected_text == prediction["context"])
        calls.append(dict(**prediction, expected=expected_text, correct=correct))
    omitted = [i for i, placements in enumerate(fit["ranks"])
               if len(placements) == 1 and placements[0] in (0, 4)]
    return dict(calls=calls, expected=expected[:TRAIN], ranks=fit["ranks"],
                registered=fit["ranks"] == [[correct_start] for correct_start in expected[:TRAIN]],
                found_fault=omitted == [secret["bad"]] if arm == "fault_wide" else None,
                status="SAT" if any(cell["status"] == "SAT" for cell in fit["cells"])
                else "UNKNOWN" if live(fit["cells"]) else "UNSAT",
                caps=sum(cell["status"] == "UNKNOWN" or cell.get("projection_complete") is False
                         for cell in fit["cells"]))


def grade(edition):
    began = native.cpu()
    source = path(edition, "inputs")
    book = read(source)
    seal_file = path(edition, "sealed")
    assert digest(seal_file) == read(RESULTS / "offset_seal.json")["sha256"][seal_file.name]
    sealed = read(seal_file)
    assert sealed["input_sha"] == digest(source)
    answer = read(path(edition, "answers"))
    truth = {row["id"]: row for row in read(answer_path(edition))}
    _, _, indexed = source_index(edition)
    totals = Counter()
    results = []
    for packet, predicted, secret in zip(book["cases"], sealed["cases"], answer["cases"]):
        tag = packet["id"]
        assert tag == predicted["id"] == secret["id"]
        original = truth[tag]
        missing = [i for i, start in enumerate(secret["starts"]["fault_narrow"]) if start not in range(3)]
        assert missing == [secret["bad"]]
        row = dict(case=original["case"], omitted_crib=secret["bad"])
        for arm in ARMS:
            fit = predicted["data"][arm]
            event = score_case(book["units"], book["capacity"], arm, packet["views"][arm], original["windows"],
                               secret, fit, original["key"], indexed)
            totals[f"{arm}:calls"] += len(event["calls"])
            totals[f"{arm}:correct_calls"] += sum(call["correct"] for call in event["calls"])
            totals[f"{arm}:call_packets"] += bool(event["calls"])
            totals[f"{arm}:registered"] += event["registered"]
            totals[f"{arm}:joint:{event['status']}"] += 1
            totals[f"{arm}:caps"] += event["caps"]
            if arm == "fault_wide":
                totals[f"{arm}:fault_localized"] += event["found_fault"]
            totals[f"{arm}:qualify"] += (event["registered"] and bool(event["calls"]) and
                                         all(call["correct"] for call in event["calls"]) and
                                         (arm != "fault_wide" or event["found_fault"]))
            row[arm] = event
        results.append(row)
    write(RESULTS / f"offset_{edition}.json", dict(
        time=utc(), totals=dict(totals), results=results, fit_cpu=sealed["cpu"], audit_cpu=native.cpu() - began,
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "run", "seal", "grade"))
    parser.add_argument("edition", nargs="?", choices=w150.ALPHABET)
    args = parser.parse_args()
    if args.stage == "seal":
        seal()
    else:
        {"generate": generate, "run": run, "grade": grade}[args.stage](args.edition)
