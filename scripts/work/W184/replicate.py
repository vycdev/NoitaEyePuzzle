"""Fresh runes and natural margins for the reduced-disclosure predictor."""

import argparse
from collections import Counter, defaultdict
from itertools import accumulate

from common import CASES, GEN, RESULTS, ROOT, STARTS, TRAIN, WIDTH, answer_path, digest, native, read, rng, utc, w150, write
from disclosure import PREFIX, forward_bindings, infer, reverse_bindings, score_dose
from fit import physical_forecast
from generate import deterministic_alias, homogeneous_pools
from stress import alternative_pools
from verify import lookup, replay_source, source_index

DOSES = (4, 2)


def path(edition, role):
    return GEN / f"replicate_{edition}_{role}.json"


def available_sources(edition, inventory, indexed):
    text = (ROOT / w150.CORPUS[edition]).read_text(encoding="utf-8-sig")
    _, windows = w150.late_book(w150.verse(edition, text), inventory)
    options = {0: [], 1: []}
    for window in windows:
        stream, lines, _ = indexed[window.rune]
        at, _, line = lines[window.first_line]
        if at < 2 or at + WIDTH + 2 > len(stream) or len(line) < PREFIX:
            continue
        envelope = stream[at - 2:at + WIDTH + 2]
        if any(a == b for a, b in zip(envelope, envelope[1:])):
            continue
        assert tuple(envelope[2:22]) == window.units
        lo = window.start - sum(map(len, envelope[:2]))
        hi = window.stop + sum(map(len, envelope[-2:]))
        options[window.rune % 2].append((window, envelope, lo, hi))
    return options


def excluded(edition):
    taken = defaultdict(list)
    for row in read(answer_path(edition)):
        if row["arm"] == "variable":
            for item in row["windows"]:
                rune, start, stop, *_ = item["location"]
                taken[rune].append((start, stop))
    for fold in read(RESULTS / f"crossfit_{edition}.json")["folds"]:
        for row in fold["rows"]:
            for rune, start, stop, *_ in row["locations"]:
                taken[rune].append((start, stop))
    return taken


def omission_blocks(envelope, draw):
    center = envelope[2:22]
    widths = list(map(len, center))
    draw.shuffle(widths)
    levels = list(accumulate(widths, initial=0))
    text = "".join(center)
    return envelope[:2] + [text[a:b] for a, b in zip(levels, levels[1:])] + envelope[22:]


def emit(choices, pools, draw):
    glyphs = []
    for letter in choices:
        candidates = [glyph for glyph in pools[letter] if glyphs[-1:] != [glyph]]
        glyphs.append(draw.choice(candidates))
    return glyphs


def build_rows(blocks, glyphs, shifts, sites, letters=None):
    rows = []
    for i, (pieces, symbols, shift, site) in enumerate(zip(blocks, glyphs, shifts, sites)):
        crop = 1 + shift
        rows.append(dict(blocks=pieces[2:22], glyphs=symbols[2:22], field=symbols, margin=pieces,
                         crop=crop, location=site[0].location, envelope=[site[2], site[3]],
                         view=symbols[crop:crop + 22], emissions=letters[i] if letters else None))
    return rows


def generate(edition):
    started = native.cpu()
    inventory, _, indexed = source_index(edition)
    candidates = available_sources(edition, inventory, indexed)
    used = excluded(edition)
    selected = []
    for case in range(CASES):
        draw = rng(edition, case, "source", cohort="replication")
        train_parity = 0 if case < 12 else 1
        sites = []
        for i in range(8):
            pool = candidates[train_parity if i < TRAIN else 1 - train_parity]
            choices = [item for item in pool if all(item[3] <= a or b <= item[2]
                                                    for a, b in used[item[0].rune])]
            site = draw.choice(choices)
            sites.append(site)
            used[site[0].rune].append((site[2], site[3]))
        selected.append(sites)
    write(path(edition, "enrolled"), dict(time=utc(), cases=[
        [[site[0].location, site[2], site[3]] for site in group] for group in selected
    ]))

    answers = []
    public = {dose: [] for dose in DOSES}
    for case, sites in enumerate(selected):
        keys = rng(edition, case, "unit-chart", cohort="replication")
        key = dict(zip(inventory, w150.chart(keys)))
        hints = rng(edition, case, "hints", cohort="replication")
        shifts = [hints.randrange(-1, 2) for _ in sites]
        blocks = [site[1] for site in sites]
        glyphs = [[key[piece] for piece in row] for row in blocks]
        variable = build_rows(blocks, glyphs, shifts, sites)

        pools = homogeneous_pools(edition, rng(edition, case, "random-pools", cohort="replication"))
        random_blocks, random_glyphs, random_letters = [], [], []
        for i, pieces in enumerate(blocks):
            draw = rng(edition, case, f"random-{i}", cohort="replication")
            mixed = omission_blocks(pieces, draw)
            picked = [draw.choice(block) for block in mixed]
            random_blocks.append(mixed)
            random_letters.append(picked)
            random_glyphs.append(emit(picked, pools, draw))
        stochastic = build_rows(random_blocks, random_glyphs, shifts, sites, random_letters)

        shadow = deterministic_alias(edition, [dict(blocks=b, glyphs=g) for b, g in zip(blocks, glyphs)],
                                     rng(edition, case, "matching", cohort="replication"))
        same = alternative_pools(edition, dict(case=case, shadow=shadow), cohort="replication")
        variants = [("variable", variable, key), ("stochastic", stochastic, pools)]
        if same is not None:
            selected_letters = [[shadow["selector"][piece][0] for piece in row] for row in blocks]
            conditioned_glyphs = glyphs[:TRAIN] + [
                emit(letters, same, rng(edition, case, f"conditioned-{i}", cohort="replication"))
                for i, letters in enumerate(selected_letters[TRAIN:], TRAIN)
            ]
            conditioned = build_rows(blocks, conditioned_glyphs, shifts, sites, selected_letters)
            variants.append(("conditioned", conditioned, same))

        routing = rng(edition, case, "route", cohort="replication")
        routing.shuffle(variants)
        for arm, observations, chart in variants:
            tag = f"{routing.getrandbits(80):020x}"
            answers.append(dict(id=tag, case=case, arm=arm, windows=observations, key=chart))
            for dose in DOSES:
                training = []
                for i, row in enumerate(observations[:TRAIN]):
                    plain = "".join(row["blocks"])
                    training.append(dict(view=row["view"], starts=STARTS, complete=i < dose,
                                         text=plain if i < dose else plain[:PREFIX]))
                public[dose].append(dict(id=tag, training=training,
                                         targets=[dict(view=target["view"]) for target in observations[TRAIN:]]))
    for dose in DOSES:
        write(path(edition, f"inputs_{dose}"), dict(units=inventory, rows=public[dose]))
    write(path(edition, "answers"), dict(time=utc(), rows=answers, generation_cpu=native.cpu() - started))


def predict(edition, dose):
    began = native.cpu()
    source = path(edition, f"inputs_{dose}")
    public = read(source)
    units = public["units"]
    cases = []
    for row in public["rows"]:
        heads = row["training"]
        forward = infer(heads, units, forward_bindings)
        reverse = infer(heads, units, reverse_bindings)
        complete = forward["complete"] and reverse["complete"]
        calls = [None] * 4
        if complete:
            assert all(forward[key] == reverse[key] for key in ("starts", "forced", "leaves", "local"))
            if forward["leaves"]:
                domains = {glyph: 1 << value for glyph, value in forward["forced"].items()}
                support = [dict(status="SAT", domains=domains)]
                calls = [physical_forecast(target["view"], STARTS, support, units) for target in row["targets"]]
        cases.append(dict(id=row["id"], forward=forward, reverse=reverse, complete=complete, calls=calls))
    write(path(edition, f"sealed_{dose}"), dict(time=utc(), input_sha=digest(source),
                                                rows=cases, cpu=native.cpu() - began))


def seal():
    paths = [path(edition, f"sealed_{dose}") for edition in w150.ALPHABET for dose in DOSES]
    write(RESULTS / "replicate_seal.json", dict(time=utc(), sha256={p.name: digest(p) for p in paths}))


def audit(row, indexed, used):
    train_parity = 0 if row["case"] < 12 else 1
    main = row["arm"] == "variable"
    inverse = None if main else lookup(row["key"])
    for i, window in enumerate(row["windows"]):
        cut = replay_source(window, indexed)
        rune, start, stop, line, _ = window["location"]
        assert rune % 2 == (train_parity if i < TRAIN else 1 - train_parity)
        stream, locations, _ = indexed[rune]
        token = locations[line][0]
        envelope = stream[token - 2:token + WIDTH + 2]
        assert len(envelope) == 24 and envelope[2:22] == cut
        lo, hi = window["envelope"]
        assert start - sum(map(len, envelope[:2])) == lo and stop + sum(map(len, envelope[-2:])) == hi
        assert envelope[:2] == window["margin"][:2] and envelope[-2:] == window["margin"][-2:]
        assert Counter(map(len, envelope[2:22])) == Counter(map(len, window["margin"][2:22]))
        glyphs = window["field"]
        assert glyphs[2:22] == window["glyphs"] and len(glyphs) == 24
        assert not any(a == b for a, b in zip(glyphs, glyphs[1:]))
        assert glyphs[window["crop"]:window["crop"] + 22] == window["view"]
        if main:
            assert [row["key"][piece] for piece in envelope] == glyphs
            assert all(hi <= a or b <= lo for a, b in used[rune])
            used[rune].append((lo, hi))
        elif inverse:
            assert "".join(envelope) == "".join(window["margin"])
            for piece, glyph, letter in zip(window["margin"], glyphs, window["emissions"]):
                assert inverse[glyph] == letter and letter in piece


def grade(edition):
    began = native.cpu()
    hashes = read(RESULTS / "replicate_seal.json")["sha256"]
    parsed = {}
    for dose in DOSES:
        p = path(edition, f"sealed_{dose}")
        source = path(edition, f"inputs_{dose}")
        assert digest(p) == hashes[p.name]
        observed, outputs = read(source), read(p)
        assert outputs["input_sha"] == digest(source)
        parsed[dose] = observed, outputs
    truth = read(path(edition, "answers"))
    units, _, indexed = source_index(edition)
    used = excluded(edition)
    baselines = {row["case"]: row for row in truth["rows"] if row["arm"] == "variable"}
    totals = Counter()
    shots = []
    for i, row in enumerate(truth["rows"]):
        audit(row, indexed, used)
        if row["arm"] == "conditioned":
            base = baselines[row["case"]]["windows"][:TRAIN]
            assert [window["field"] for window in row["windows"][:TRAIN]] == [window["field"] for window in base]
        receipt = dict(case=row["case"], arm=row["arm"], results={})
        for dose, (public, forecasts) in parsed.items():
            assert public["units"] == units
            observed, model = public["rows"][i], forecasts["rows"][i]
            assert observed["id"] == model["id"] == row["id"]
            for crib, actual in zip(observed["training"], row["windows"]):
                assert crib["view"] == actual["view"]
                source = "".join(actual["blocks"])
                assert crib["text"] == (source if crib["complete"] else source[:PREFIX])
            result = score_dose(observed["training"], observed["targets"], row, model, units)
            prefix = f"{row['arm']}:{dose}"
            totals[f"{prefix}:packets"] += 1
            totals[f"{prefix}:qualified"] += result["qualifies"]
            totals[f"{prefix}:registered"] += result["known_correct"]
            totals[f"{prefix}:unknown"] += not result["complete"]
            totals[f"{prefix}:call_packets"] += bool(result["calls"])
            totals[f"{prefix}:calls"] += len(result["calls"])
            totals[f"{prefix}:correct_calls"] += sum(call["correct"] for call in result["calls"])
            totals[f"{prefix}:novel"] += sum(all(call["context"] not in obs["text"]
                                                  for obs in observed["training"]) for call in result["calls"])
            receipt["results"][dose] = result
        shots.append(receipt)
    write(RESULTS / f"replicate_{edition}.json", dict(
        time=utc(), rows=shots, totals=dict(totals), generation_cpu=truth["generation_cpu"],
        fit_cpu=sum(r[1]["cpu"] for r in parsed.values()), audit_cpu=native.cpu() - began,
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "predict", "seal", "grade"))
    parser.add_argument("edition", nargs="?", choices=w150.ALPHABET)
    parser.add_argument("dose", type=int, nargs="?", choices=DOSES)
    args = parser.parse_args()
    if args.stage == "seal":
        seal()
    elif args.stage == "predict":
        predict(args.edition, args.dose)
    else:
        {"generate": generate, "grade": grade}[args.stage](args.edition)
