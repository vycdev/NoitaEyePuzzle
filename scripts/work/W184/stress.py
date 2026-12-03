"""Reframe primary plants with real margins and add a same-training stochastic control."""

import argparse
from collections import Counter

from common import GEN, RESULTS, STARTS, TRAIN, WIDTH, answer_path, digest, input_path, native, output_path
from common import read, relaxed_capacity, rng, utc, w150, write
from fit import live, physical_forecast, register, search
from generate import surround
from verify import audit_forecast, lookup, replay_source, reverse_support, source_index


def path(edition, role):
    return GEN / f"stress_{edition}_{role}.json"


def alternative_pools(edition, answer, cohort="stress"):
    shadow = answer["shadow"]
    if not shadow["within_cap"]:
        return None
    caps = dict(zip(w150.ALPHABET[edition], relaxed_capacity(edition)))
    pools = {letter: [] for letter in caps}
    for letter, glyph in shadow["selector"].values():
        pools[letter].append(glyph)
    if sum(max(2, len(choices)) for choices in pools.values()) > 83:
        return None
    generator = rng(edition, answer["case"], "shadow-pools", cohort=cohort)
    used = {glyph for choices in pools.values() for glyph in choices}
    unused = [glyph for glyph in w150.chart(generator) if glyph not in used]
    for choices in pools.values():
        while len(choices) < 2:
            choices.append(unused.pop())
    for glyph in unused:
        remaining = [letter for letter, choices in pools.items() if len(choices) < caps[letter]]
        pools[generator.choice(remaining)].append(glyph)
    return pools


def physical_margins(window, key, indexed):
    rune, _, _, line, _ = window["location"]
    units, heads, _ = indexed[rune]
    at = heads[line][0]
    if at < 2 or at + WIDTH + 2 > len(units):
        return None
    pieces = units[at - 2:at + WIDTH + 2]
    if any(a == b for a, b in zip(pieces, pieces[1:])):
        return None
    return [key[unit] for unit in pieces]


def generate(edition):
    before = native.cpu()
    _, _, indexed = source_index(edition)
    public = read(input_path(edition))
    answers = {row["id"]: row for row in read(answer_path(edition))}
    inputs = []
    truth = []
    for source in public["packets"]:
        base = answers[source["id"]]
        if base["arm"] != "variable":
            continue
        natural = []
        flagged = []
        for observed, answer in zip(source["windows"], base["windows"]):
            envelope = physical_margins(answer, base["key"], indexed)
            flagged.append(envelope is not None)
            envelope = envelope if envelope is not None else answer["field"]
            n = answer["crop"]
            natural.append(dict(observed, view=envelope[n:n + 22]))

        pools = alternative_pools(edition, base)
        stochastic = None
        target_glyphs = []
        if pools is not None:
            stochastic = list(source["windows"][:TRAIN])
            for i, answer in enumerate(base["windows"][TRAIN:]):
                draw = rng(edition, base["case"], f"aliases-{i}", cohort="stress")
                labels = []
                for block in answer["blocks"]:
                    letter, _ = base["shadow"]["selector"][block]
                    labels.append(draw.choice([g for g in pools[letter] if labels[-1:] != [g]]))
                shift = answer["crop"] - 1
                _, _, view = surround(labels, shift, rng(edition, base["case"], f"margin-{i}", cohort="stress"))
                stochastic.append(dict(view=view))
                target_glyphs.append(labels)
        inputs.append(dict(id=source["id"], natural=natural, stochastic=stochastic))
        truth.append(dict(id=source["id"], natural_flags=flagged, pools=pools, target_glyphs=target_glyphs))
    write(path(edition, "inputs"), dict(units=public["units"], capacity=public["capacity"], rows=inputs))
    write(path(edition, "answers"), dict(rows=truth, cpu=native.cpu() - before, time=utc()))


def safe_domains(cells):
    return [dict(cell, domains={int(g): mask for g, mask in cell.get("domains", {}).items()}) for cell in cells]


def predict(edition):
    register()
    before = native.cpu()
    data = read(path(edition, "inputs"))
    units, capacity = data["units"], data["capacity"]
    source = output_path(edition, "uncertain")
    assert digest(source) == read(RESULTS / "seal.json")["sha256"][source.name]
    primary = {row["id"]: row["models"]["variable"] for row in read(source)["rows"]}
    results = []
    for row in data["rows"]:
        recorded = dict(id=row["id"])
        for arm in ("natural", "stochastic"):
            observed = row[arm]
            if observed is None:
                recorded[arm] = None
                continue
            if arm == "natural":
                cells, _ = search("variable", units, capacity, observed[:TRAIN], [STARTS] * TRAIN)
            else:
                cells = safe_domains(primary[row["id"]]["cells"])
            forecasts = [physical_forecast(target["view"], STARTS, cells, units) for target in observed[TRAIN:]]
            ranks = [sorted({cell["starts"][i] for cell in live(cells)}) for i in range(TRAIN)]
            recorded[arm] = dict(cells=cells, calls=forecasts, training_starts=ranks)
        results.append(recorded)
    write(path(edition, "sealed"), dict(input_sha=digest(path(edition, "inputs")), rows=results,
                                        cpu=native.cpu() - before, time=utc()))


def seal():
    artifacts = [path(edition, "sealed") for edition in w150.ALPHABET]
    write(RESULTS / "stress_seal.json", dict(time=utc(), sha256={p.name: digest(p) for p in artifacts}))


def audit_natural(observed, actual, flags, key, indexed):
    for view, window, available in zip(observed, actual, flags):
        source = replay_source(window, indexed)
        encoded = [key[piece] for piece in source]
        assert encoded == window["glyphs"]
        rune, _, _, line, _ = window["location"]
        units, heads, _ = indexed[rune]
        index = heads[line][0]
        natural = units[max(0, index - 2):index + WIDTH + 2]
        allows = index >= 2 and len(natural) == WIDTH + 4 and len(natural) >= 1
        allows = allows and all(natural[i - 1] != natural[i] for i in range(1, len(natural)))
        assert allows == available
        full = [key[piece] for piece in natural] if allows else window["field"]
        base = window["crop"]
        assert view["view"] == full[base:base + 22] and full[2:2 + WIDTH] == encoded


def audit_stochastic(edition, case, observed, actual, shadow, target_glyphs, indexed):
    inverse = lookup(shadow)
    assert all(2 <= len(shadow[letter]) <= quota
               for letter, quota in zip(w150.ALPHABET[edition], relaxed_capacity(edition)))
    for i, (view, window, labels) in enumerate(zip(observed[TRAIN:], actual["windows"][TRAIN:], target_glyphs)):
        pieces = replay_source(window, indexed)
        letters = [actual["shadow"]["selector"][piece][0] for piece in pieces]
        sample = rng(edition, case, f"aliases-{i}", cohort="stress")
        replay = []
        for letter, piece in zip(letters, pieces):
            assert letter in piece
            pool = shadow[letter]
            previous = replay[-1] if replay else None
            support = [g for g in pool if g != previous]
            replay.append(support[sample.randrange(len(support))])
        assert replay == labels and [inverse[glyph] for glyph in labels] == letters
        begin = 2 - window["crop"]
        assert view["view"][begin:begin + WIDTH] == labels


def literal_calls(forecasts, observed, actual, variable_key=None):
    scores = []
    for i, (call, row, true) in enumerate(zip(forecasts, observed, actual)):
        if call is None:
            continue
        left, right = call["start"] - 2 + true["crop"], call["stop"] - 2 + true["crop"]
        edges = [0]
        for part in true["blocks"]:
            edges.append(edges[-1] + len(part))
        expected = "".join(true["blocks"])[edges[left]:edges[left] + 8]
        correct = expected == call["context"]
        if variable_key:
            cut = true["blocks"][left:right]
            assert cut == call["parts"]
            assert [variable_key[part] for part in cut] == row["view"][call["start"]:call["stop"]]
            assert correct
        scores.append(dict(target=i, start=call["start"], end=call["stop"], context=call["context"],
                           expected=expected, correct=correct))
    return scores


def grade(edition):
    register()
    before = native.cpu()
    p = path(edition, "sealed")
    assert read(RESULTS / "stress_seal.json")["sha256"][p.name] == digest(p)
    fit = read(p)
    inputs = read(path(edition, "inputs"))
    assert fit["input_sha"] == digest(path(edition, "inputs"))
    units, capacity = inputs["units"], inputs["capacity"]
    actuals = {row["id"]: row for row in read(answer_path(edition))}
    original = {row["case"]: row["modes"]["uncertain"]["variable"]["suitable"]
                for row in read(RESULTS / f"primary_{edition}.json")["rows"] if row["arm"] == "variable"}
    truth = read(path(edition, "answers"))
    _, _, indexed = source_index(edition)
    totals = Counter()
    per_case = []
    for input_row, headline, control in zip(inputs["rows"], fit["rows"], truth["rows"]):
        tag = input_row["id"]
        assert tag == headline["id"] == control["id"]
        actual = actuals[tag]
        case = actual["case"]
        original_hit = original[case]
        positions = [2 - row["crop"] for row in actual["windows"][:TRAIN]]
        event = dict(case=case, original=original_hit, availability=control["natural_flags"])
        for arm in ("natural", "stochastic"):
            frame = input_row[arm]
            model = headline[arm]
            if not frame:
                totals["stochastic_unavailable"] += 1
                continue
            assert audit_forecast("variable", units, capacity, {"windows": frame}, model)
            if arm == "natural":
                audit_natural(frame, actual["windows"], control["natural_flags"], actual["key"], indexed)
            else:
                audit_stochastic(edition, case, frame, actual, control["pools"], control["target_glyphs"], indexed)
            calls = literal_calls(model["calls"], frame[TRAIN:], actual["windows"][TRAIN:],
                                  actual["key"] if arm == "natural" else None)
            placed = model["training_starts"] == [[position] for position in positions]
            event[arm] = dict(calls=calls, registered=placed, possible_starts=model["training_starts"])
            totals[f"{arm}_calls"] += len(calls)
            totals[f"{arm}_correct_calls"] += sum(row["correct"] for row in calls)
            if arm == "natural":
                success = placed and bool(calls)
                totals["natural_correct_packets"] += success
                totals["natural_gains"] += success and not original_hit
                totals["natural_losses"] += original_hit and not success
                all_natural = all(control["natural_flags"])
                totals["full_natural_packets"] += all_natural
                totals["full_natural_correct"] += all_natural and success
                totals["original_correct_full_natural"] += all_natural and original_hit
                totals["natural_windows"] += sum(control["natural_flags"])
            else:
                totals["stochastic_available"] += 1
                totals["stochastic_false_call_packets"] += bool(calls)
                # Reveal all four literals only for this whole-chart consistency diagnostic.
                complete = [dict(row, source="".join(secret["blocks"]))
                            for row, secret in zip(frame, actual["windows"])]
                choices = model["training_starts"] + [STARTS] * 4
                joint, _ = search("variable", units, capacity, complete, choices)
                for state in joint:
                    if state.get("reason") == "local":
                        assert reverse_support("variable", units, capacity, complete, state["starts"]) is None
                state = "SAT" if any(cell["status"] == "SAT" for cell in joint) else (
                    "UNKNOWN" if live(joint) else "UNSAT")
                event[arm]["joint_after_reveal"] = state
                totals[f"stochastic_joint_{state}"] += 1
        per_case.append(event)
    write(RESULTS / f"stress_{edition}.json", dict(
        time=utc(), totals=dict(totals), cases=per_case, fit_cpu=fit["cpu"], generation_cpu=truth["cpu"],
        audit_cpu=native.cpu() - before,
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "predict", "seal", "grade"))
    parser.add_argument("edition", nargs="?", choices=w150.ALPHABET)
    args = parser.parse_args()
    if args.stage == "seal":
        seal()
    else:
        {"generate": generate, "predict": predict, "grade": grade}[args.stage](args.edition)
