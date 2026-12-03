"""Use only early-rune head spellings as a source constraint for held-out starts."""

import argparse
from collections import Counter

from common import GEN, RESULTS, STARTS, TRAIN, WIDTH, answer_path, digest, input_path, native, output_path
from common import read, utc, w150, write
from fit import live, native_windows, physical_forecast, register
from stress import path as stress_path
from stress import safe_domains
from verify import replay_source, source_index

LAYER_CAP = 4096
TARGET_CPU = 2.0
HEAD_WIDTH = 12


def path(edition):
    return GEN / f"catalogue_{edition}_sealed.json"


def prefixes(edition):
    _, early, _ = source_index(edition)
    catalogue = {head for head, runes in early.items() if len(runes) >= 2}
    shorter = {head[:i] for head in catalogue for i in range(1, HEAD_WIDTH)}
    return catalogue, shorter


def projected_fragments(view, domains, units, shorter, catalogue, deadline):
    """Local lexical reachability, before checking shared chart equality."""
    layer = {""}
    fragments = set()
    full = (1 << len(units)) - 1
    for i, glyph in enumerate(view[:HEAD_WIDTH], 1):
        if not layer:
            break
        mask = domains.get(glyph, full)
        allowed = [unit for v, unit in enumerate(units) if mask & (1 << v)]
        upcoming = set()
        for prefix in sorted(layer):
            for unit in allowed:
                text = prefix + unit
                if len(text) >= HEAD_WIDTH:
                    if text[:HEAD_WIDTH] in catalogue:
                        fragments.add((i, text))
                elif text in shorter:
                    upcoming.add(text)
            if len(upcoming) + len(fragments) > LAYER_CAP or native.cpu() > deadline:
                return sorted(fragments), False
        layer = upcoming
    return sorted(fragments), True


def locate(training, target, cells, units, capacity, catalogue, shorter):
    before = native.cpu()
    deadline = before + TARGET_CPU
    checked = []
    capped = False
    for record in live(cells):
        known = native_windows(training, record["starts"])
        for start in STARTS:
            trial = target["view"][start:start + WIDTH]
            fragments, complete = projected_fragments(trial, record["domains"], units, shorter, catalogue, deadline)
            capped |= not complete
            for count, text in fragments:
                if deadline - native.cpu() < 0.06:
                    capped = True
                    break
                window = dict(glyphs=trial[:count], source=text)
                windows = known + [window]
                began = native.cpu()
                fit = native.invoke("primary", "feasible", "variable", units, capacity, windows,
                                    min(0.30, (deadline - began) / 2))
                answer = fit["results"][0]
                if answer["status"] == "UNSAT":
                    independent = native.invoke("audit", "feasible", "variable", units, capacity, windows,
                                                min(0.30, deadline - native.cpu()))
                    status = independent["results"][0]["status"]
                    assert status != "SAT"
                    capped |= status != "UNSAT"
                elif answer["status"] == "SAT":
                    native.key_witness("variable", units, capacity, windows, answer["key"])
                    checked.append(dict(start=start, n=count, text=text, key=answer["key"],
                                        training_starts=record["starts"]))
                else:
                    capped = True
    pairs = sorted({(x["start"], x["text"][:HEAD_WIDTH]) for x in checked})
    chosen = None
    context = None
    if len(pairs) == 1 and not capped:
        start, head = pairs[0]
        chosen = dict(start=start, head=head)
        after = start + max(x["n"] for x in checked)
        limit = start + WIDTH
        if limit - after >= 3:
            call = physical_forecast(target["view"][after:limit], (0,), cells, units, limit - after)
            if call:
                context = dict(call, start=call["start"] + after, stop=call["stop"] + after)
        chosen["after"] = after
    return dict(pairs=pairs, chosen=chosen, context=context, witnesses=checked, capped=capped,
                cpu=native.cpu() - before)


def run(edition):
    register()
    before = native.cpu()
    catalogue, shorter = prefixes(edition)
    inputs = read(input_path(edition))
    path_source = output_path(edition, "uncertain")
    assert digest(path_source) == read(RESULTS / "seal.json")["sha256"][path_source.name]
    primary = {row["id"]: row for row in read(path_source)["rows"]}
    overlay = {row["id"]: row["stochastic"] for row in read(stress_path(edition, "inputs"))["rows"]}
    out = []
    for packet in inputs["packets"]:
        tag = packet["id"]
        rows = packet["windows"]
        uses = [("primary", rows)]
        if overlay.get(tag):
            uses.append(("conditioned", overlay[tag]))
        cells = safe_domains(primary[tag]["models"]["variable"]["cells"])
        for arm, observations in uses:
            assert rows[:TRAIN] == observations[:TRAIN]
            records = [locate(rows[:TRAIN], target, cells, inputs["units"], inputs["capacity"], catalogue, shorter)
                       for target in observations[TRAIN:]]
            out.append(dict(id=tag, arm=arm, targets=records))
        assert native.cpu() - before < 430
    write(path(edition), dict(time=utc(), cases=out, catalogue=len(catalogue), cpu=native.cpu() - before,
                              main_sha=digest(input_path(edition)), stress_sha=digest(stress_path(edition, "inputs"))))


def seal():
    artifacts = [path(edition) for edition in w150.ALPHABET]
    write(RESULTS / "catalogue_seal.json", dict(time=utc(), sha256={p.name: digest(p) for p in artifacts}))


def verify_witness(book, training, target, witness):
    key = witness["key"]
    decoded = {g: book["units"][value] for g, value in enumerate(key) if value >= 0}
    encoded = {piece: glyph for glyph, piece in decoded.items()}
    assert len(decoded) == len(encoded)
    for row, start in zip(training, witness["training_starts"]):
        blocks = [decoded[glyph] for glyph in row["view"][start:start + WIDTH]]
        assert "".join(blocks) == row["source"]
        assert [encoded[block] for block in blocks] == row["view"][start:start + WIDTH]
    start = witness["start"]
    glyphs = target["view"][start:start + witness["n"]]
    blocks = [decoded[glyph] for glyph in glyphs]
    assert "".join(blocks) == witness["text"] and [encoded[block] for block in blocks] == glyphs
    assert sum(map(len, blocks)) >= HEAD_WIDTH


def grade(edition):
    before = native.cpu()
    _, early, indexed = source_index(edition)
    catalogue = {head for head, runes in early.items() if len(runes) >= 2}
    sealed_path = path(edition)
    assert digest(sealed_path) == read(RESULTS / "catalogue_seal.json")["sha256"][sealed_path.name]
    seal = read(sealed_path)
    assert seal["main_sha"] == digest(input_path(edition))
    assert seal["stress_sha"] == digest(stress_path(edition, "inputs"))
    book = read(input_path(edition))
    public = {row["id"]: row["windows"] for row in book["packets"]}
    answers = {row["id"]: row for row in read(answer_path(edition))}
    overlay = {row["id"]: row["stochastic"] for row in read(stress_path(edition, "inputs"))["rows"]}
    counts = Counter()
    receipts = []
    for case in seal["cases"]:
        tag = case["id"]
        actual = answers[tag]
        arm = "conditioned" if case["arm"] == "conditioned" else actual["arm"]
        observations = overlay[tag] if arm == "conditioned" else public[tag]
        chart = {g: unit for unit, g in actual["key"].items()} if arm == "variable" else None
        packet_false = False
        matches = []
        for i, (result, observed, true) in enumerate(zip(
                case["targets"], observations[TRAIN:], actual["windows"][TRAIN:])):
            head_class = "ordinary" if i % 2 else "formula"
            prefix = f"{arm}:{head_class}"
            expected_start = 2 - true["crop"]
            true_prefix = true["head"]
            counts[f"{prefix}:targets"] += 1
            counts[f"{prefix}:capped"] += result["capped"]
            seen = set()
            for witness in result["witnesses"]:
                verify_witness(book, observations[:TRAIN], observed, witness)
                head = witness["text"][:HEAD_WIDTH]
                assert head in catalogue
                seen.add((witness["start"], head))
                counts["witnesses_replayed"] += 1
            assert seen == {tuple(pair) for pair in result["pairs"]}
            oracle = []
            if chart:
                cut = replay_source(true, indexed)
                assert cut == true["blocks"]
                for start in STARTS:
                    decoded = "".join(chart[g] for g in observed["view"][start:start + WIDTH])
                    head = decoded[:HEAD_WIDTH]
                    if head in catalogue:
                        oracle.append([start, head])
                if head_class == "formula":
                    assert [expected_start, true_prefix] in oracle
                if not result["capped"]:
                    assert set(map(tuple, oracle)) <= seen
                counts[f"{prefix}:full_key_unique"] += len(oracle) == 1
                counts[f"{prefix}:full_key_exact"] += oracle == [[expected_start, true_prefix]]
            chosen = result["chosen"]
            context = result["context"]
            right = bool(chosen and [chosen["start"], chosen["head"]] == [expected_start, true_prefix])
            counts[f"{prefix}:calls"] += bool(chosen)
            counts[f"{prefix}:exact"] += right
            packet_false |= bool(chosen and not right)
            item = dict(candidate=chosen, good=right, oracle=oracle, capped=result["capped"],
                        distinct_pairs=len(seen))
            if context:
                first = context["start"] - expected_start
                last = context["stop"] - expected_start
                before_letters = sum(map(len, true["blocks"][:first]))
                expected = "".join(true["blocks"])[before_letters:before_letters + 8]
                follows = before_letters >= HEAD_WIDTH
                correct = right and follows and expected == context["context"]
                if arm == "variable" and right:
                    assert correct and true["blocks"][first:last] == context["parts"]
                    assert [actual["key"][piece] for piece in context["parts"]] == observed["view"][
                        context["start"]:context["stop"]]
                counts[f"{prefix}:contexts"] += 1
                counts[f"{prefix}:correct_contexts"] += correct
                item["context"] = dict(**context, expected=expected, correct=correct)
            matches.append(item)
        counts[f"{arm}:packets"] += 1
        counts[f"{arm}:false_packets"] += packet_false
        receipts.append(dict(case=actual["case"], arm=arm, results=matches))
    write(RESULTS / f"catalogue_{edition}.json", dict(
        time=utc(), catalogue=seal["catalogue"], counts=dict(counts), receipts=receipts,
        fit_cpu=seal["cpu"], audit_cpu=native.cpu() - before,
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", "seal", "grade"))
    parser.add_argument("edition", nargs="?", choices=w150.ALPHABET)
    args = parser.parse_args()
    if args.stage == "seal":
        seal()
    else:
        {"run": run, "grade": grade}[args.stage](args.edition)
