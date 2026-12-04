"""Fresh order-four confirmations with paired bigram and trigram controls."""
import argparse
from collections import Counter
import hashlib
import json
import math
from time import perf_counter

import experiment as e
from replay import Replayer, direct_encode, independent_rank, joint_counts, parse_runes


METHODS = {"relative4": e.ARMS.index("relative4"), "absolute4": e.ARMS.index("absolute4")}
STAGES = ("stress_development", "stress_test")


def euler_three(bodies, rng):
    altered = []
    for body in bodies:
        pairs = tuple(zip(body, body[1:]))
        walked = e.EulerSampler(pairs).draw(rng)
        result = tuple(walked[0]) + tuple(pair[1] for pair in walked[1:])
        assert len(result) == len(body)
        assert result[:2] == body[:2] and result[-2:] == body[-2:]
        assert Counter(zip(body, body[1:], body[2:])) == Counter(zip(result, result[1:], result[2:]))
        altered.append(result)
    assert altered != bodies, "Degenerate trigram control"
    return altered


def draw_fresh(language, stage):
    runes, _ = e.book_runes(language)
    reserved = [
        offset
        for older in ("development", "qualification")
        for _, _, offsets in e.coordinates(language, older)
        for offset in offsets
    ]
    draws = e.WindowDraws(runes[25:], reserved)
    for split in STAGES:
        rng = e.stream(language, split, "source")
        for index in range(24):
            windows = [draws.draw(width, rng) for width in e.LENGTHS]
            if split == stage:
                yield index, [tuple(e.RANKS[ch] for ch in body) for body, _ in windows], [offset for _, offset in windows]
        if split == stage:
            break


def assemble(stage):
    public, answers = {}, {}
    for language in e.BOOKS:
        for index, natural, offsets in draw_fresh(language, stage):
            keys = e.stream(language, stage, index, "key")
            drift = keys.choice(e.DRIFTS)
            bases = [keys.randrange(e.MOD) for _ in e.LENGTHS]
            chart = e.canonical(keys.sample(range(e.MOD), e.MOD))
            source = {
                "euler2": e.draw_null(natural, e.stream(language, stage, index, "euler2")),
                "euler3": euler_three(natural, e.stream(language, stage, index, "euler3")),
            }
            if stage == "stress_test":
                source["natural"] = natural
            for kind, body_set in source.items():
                ciphertext = e.encode(body_set, chart, bases, drift)
                menu, eligible = e.menu(chart, ciphertext, e.stream(language, stage, index, kind, "menu"))
                records = [(kind, bases, ciphertext)]
                if kind == "natural":
                    base_rng = e.stream(language, stage, index, "new-bases")
                    newer = [base_rng.randrange(e.MOD) for _ in e.LENGTHS]
                    records.append(("rebased", newer, e.encode(body_set, chart, newer, drift)))
                for condition, aux_bases, aux_cipher in records:
                    name = e.opaque_id(language, stage, index, condition)
                    public[name] = dict(language=language, bodies=aux_cipher, charts=[candidate for candidate, _, _ in menu])
                    answers[name] = dict(index=index, kind=condition, language=language, offsets=offsets,
                                         chart=chart, drift=drift, bases=aux_bases, source=body_set,
                                         original=natural, types=[tag for _, tag, _ in menu],
                                         swaps=[swap for _, _, swap in menu], eligible=eligible)
    return public, answers


def pin_protocol():
    protocol = e.NOTE.read_text().split("### Follow-up 2", 1)[1]
    return hashlib.sha256(protocol.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0].rstrip().encode()).hexdigest()


def prepare(stage):
    e.verify_freeze()
    if stage == "stress_test":
        check_calibration()
    public, answers = assemble(stage)
    in_path, _, _ = e.filenames(stage)
    e.save(e.RESULTS / f"{stage}_release.json", dict(
        utc=e.utc(), input_sha256=e.save(in_path, public),
        answers_sha256=hashlib.sha256(e.json_bytes(answers)).hexdigest(), packets=len(public),
        protocol_sha256=pin_protocol(), script_sha256=e.digest(e.CODE / "stress.py"),
    ))


def score(stage):
    e.verify_freeze()
    if stage == "stress_test":
        check_calibration()
    e.score(stage)


def calibrate():
    public, table, seal = e.checked_scores("stress_development")
    cutoffs = {}
    distributions = {}
    for language in e.BOOKS:
        cutoffs[language] = {}
        distributions[language] = {}
        for arm, col in METHODS.items():
            pooled = []
            for index in range(24):
                pair = [e.opaque_id(language, "stress_development", index, kind) for kind in ("euler2", "euler3")]
                assert all(public[name]["language"] == language for name in pair)
                pooled.append(max(row[col] for name in pair for row in table[name]["scores"]))
            distributions[language][arm] = sorted(pooled)
            cutoffs[language][arm] = sorted(pooled)[22]
    e.save(e.RESULTS / "stress_cutoffs.json", dict(
        utc=e.utc(), cutoffs=cutoffs, paired_null_maxima=distributions, scores_sha256=seal["scores_sha256"],
        fixed_margin=e.verify_cutoffs(),
    ))


def check_calibration():
    receipt = e.load(e.RESULTS / "stress_cutoffs.json")
    _, _, seal = e.checked_scores("stress_development")
    assert receipt["scores_sha256"] == seal["scores_sha256"]
    return receipt


def read_audit(stage):
    public, table, seal = e.checked_scores(stage)
    regenerated, answers = assemble(stage)
    release = e.load(e.RESULTS / f"{stage}_release.json")
    assert e.json_bytes(public) == e.json_bytes(regenerated)
    assert hashlib.sha256(e.json_bytes(answers)).hexdigest() == release["answers_sha256"]
    if release["script_sha256"] != e.digest(e.CODE / "stress.py"):
        assert release["script_sha256"] == e.digest(e.BULK / "stress_sealed_source.py")
    assert release["protocol_sha256"] == pin_protocol()
    return public, table, seal, json.loads(e.json_bytes(answers))


def decoded(holdouts, chart, drift, model):
    bodies = []
    for body in holdouts:
        base_scores = model.literal_baselines(body, chart, drift)
        best = max(range(e.MOD), key=lambda base: base_scores[base][1])
        bodies.append("".join(e.ALPHABET[(chart[glyph] - drift * pos + best) % e.MOD] for pos, glyph in enumerate(body)))
    return bodies


def confirm():
    from replay import verify_menu

    start = perf_counter()
    calibration = check_calibration()
    max_replay_error = 0.0
    invariant_error = 0.0
    max_quantile_error = 0.0
    audited_scores = 0
    output = {"development": {}, "test": {}}
    inspections = {}
    changed = {}
    for language in e.BOOKS:
        runes = parse_runes(language)
        model = Replayer(runes[:25])
        # Fill physical occupancy from the prior sealed offsets. Check each
        # fresh window against these and against all previous fresh draws.
        occupied = [set() for _ in runes]
        for old_stage in ("development", "qualification"):
            old = e.load(e.BULK / f"{old_stage}_answers.json")
            for row in old.values():
                if row["language"] == language:
                    for rune, begin, width in row["offsets"]:
                        occupied[rune + 25].update(range(begin, begin + width))
        fresh_pairs = {}
        for stage in STAGES:
            public, table, _, answers = read_audit(stage)
            if language == "EN":
                output_path = e.BULK / f"{stage}_answers.json"
                if output_path.exists():
                    assert output_path.read_bytes() == e.json_bytes(answers)
                else:
                    e.save(output_path, answers)
            panels = {}
            grading = "development" if stage == "stress_development" else "test"
            for name, packet in public.items():
                if packet["language"] != language:
                    continue
                answer = answers[name]
                kind, index = answer["kind"], answer["index"]
                parent = public[e.opaque_id(language, stage, index, "natural")] if kind == "rebased" else None
                verify_menu(packet, answer, parent)
                if (stage, index) not in fresh_pairs:
                    fresh_pairs[stage, index] = answer["offsets"]
                    for rune, begin, width in answer["offsets"]:
                        new = set(range(begin, begin + width))
                        assert not new & occupied[rune + 25]
                        occupied[rune + 25].update(new)
                assert fresh_pairs[stage, index] == answer["offsets"]
                changes = []
                for i, body in enumerate(packet["bodies"]):
                    rune, begin, width = answer["offsets"][i]
                    original = answer["original"][i]
                    derived = answer["source"][i]
                    assert list(runes[rune + 25][begin:begin + width]) == original
                    assert direct_encode(derived, answer["chart"], answer["drift"], answer["bases"][i]) == body
                    if kind.startswith("euler"):
                        width = int(kind[-1])
                        assert joint_counts([original], width) == joint_counts([derived], width)
                        assert original[:width - 1] == derived[:width - 1] and original[1 - width:] == derived[1 - width:]
                    else:
                        assert derived == original
                    changes.append(sum(a != b for a, b in zip(original, derived)))
                assert bool(sum(changes)) == kind.startswith("euler")
                changed[grading, language, kind, index] = [sum(changes), sum(changes[i] for i in e.TEST)]
                truth_chart = packet["charts"].index(answer["chart"])
                truth = truth_chart * 3 + e.DRIFTS.index(answer["drift"])
                holdouts = [packet["bodies"][i] for i in e.TEST]
                rows = table[name]["scores"]
                audit_indices = {3 * truth_chart + j for j in range(3)}
                for col in METHODS.values():
                    audit_indices.update(table[name]["ranking"][col][:2])
                audit_indices.update(e.stream(name, "check-stress").sample(range(len(rows)), 32))
                for cell in audit_indices:
                    chart = packet["charts"][cell // 3]
                    drift = e.DRIFTS[cell % 3]
                    rescored = tuple(map(math.fsum, zip(*(model.body(body, chart, drift) for body in holdouts))))
                    error = max(abs(a - b) for a, b in zip(rows[cell], rescored))
                    max_replay_error = max(max_replay_error, error)
                    audited_scores += len(e.ARMS)
                if kind == "rebased":
                    natural_id = e.opaque_id(language, stage, index, "natural")
                    main = table[natural_id]["scores"]
                    for cell in range(3 * truth_chart, 3 * truth_chart + 3):
                        invariant_error = max(invariant_error, *(abs(a - b) for a, b in zip(rows[cell], main[cell])))
                methods = {}
                for arm, col in METHODS.items():
                    values = [row[col] for row in rows]
                    best = max(values)
                    call, exact, tied, true_rank, gap = independent_rank(values, truth, calibration["fixed_margin"][arm])
                    top_call = tied == 1 and best + e.TOLERANCE >= calibration["cutoffs"][language][arm]
                    best_index = values.index(best)
                    assert best_index == table[name]["ranking"][col][0]
                    methods[arm] = dict(
                        best=best_index, exact=exact, tie=tied, rank=true_rank, gap=gap, score=best,
                        margin_call=call, top_call=top_call,
                    )
                panels[kind, index] = dict(methods=methods, name=name, offsets=answer["offsets"])
            if grading == "development":
                for arm in METHODS:
                    peaks = [
                        max(panels[kind, i]["methods"][arm]["score"] for kind in ("euler2", "euler3"))
                        for i in range(24)
                    ]
                    max_quantile_error = max(max_quantile_error,
                                             abs(sorted(peaks)[22] - calibration["cutoffs"][language][arm]))
            output[grading][language] = panels
            if grading == "test":
                chosen = set()
                for kind in ("natural", "euler2", "euler3"):
                    index = max(range(24), key=lambda item: panels[kind, item]["methods"]["relative4"]["score"])
                    chosen.add((kind, index))
                for method, rule in ("relative4", "top_call"), ("relative4", "margin_call"):
                    rule_bounded = all(sum(panels[kind, i]["methods"][method][rule] for i in range(24)) <= 2
                                       for kind in ("euler2", "euler3"))
                    if rule_bounded:
                        for kind in ("euler2", "euler3"):
                            chosen.update((kind, i) for i in range(24) if panels[kind, i]["methods"][method][rule])
                inspection_rows = []
                for kind, index in sorted(chosen):
                    case = panels[kind, index]
                    packet = public[case["name"]]
                    best = case["methods"]["relative4"]["best"]
                    heldouts = [packet["bodies"][i] for i in e.TEST]
                    texts = decoded(heldouts, packet["charts"][best // 3], e.DRIFTS[best % 3], model)
                    inspection_rows.append(dict(kind=kind, index=index, bodies=texts))
                inspections[language] = inspection_rows
    assert max(max_replay_error, invariant_error, max_quantile_error) <= e.TOLERANCE
    summary = {}
    for language, panels in output["test"].items():
        summary[language] = {}
        for arm in METHODS:
            groups = {}
            for kind in ("natural", "rebased", "euler2", "euler3"):
                rows = [panels[kind, i]["methods"][arm] for i in range(24)]
                groups[kind] = dict(
                    exact=sum(row["exact"] for row in rows),
                    tied=sum(row["tie"] > 1 for row in rows),
                    margin_calls=sum(row["margin_call"] for row in rows),
                    top_calls=sum(row["top_call"] for row in rows),
                    margin_exact=sum(row["exact"] and row["margin_call"] for row in rows),
                    top_exact=sum(row["exact"] and row["top_call"] for row in rows),
                    ranges=[min(row["score"] for row in rows), max(row["score"] for row in rows)],
                )
            paired = {}
            for rule in ("margin_call", "top_call"):
                paired[rule] = sum(all(panels[kind, i]["methods"][arm]["exact"] and
                                       panels[kind, i]["methods"][arm][rule] for kind in ("natural", "rebased"))
                                   for i in range(24))
            summary[language][arm] = dict(groups=groups, paired=paired)
    cases = {stage: {language: {f"{kind}_{index:02}": row for (kind, index), row in panels.items()}
                     for language, panels in editions.items()} for stage, editions in output.items()}
    e.save(e.BULK / "stress_inspection.json", inspections)
    e.save(e.RESULTS / "stress.json", dict(
        utc=e.utc(), elapsed=perf_counter() - start, summary=summary, cases=cases, cutoff=calibration["cutoffs"],
        changes=[[*key, *value] for key, value in sorted(changed.items())],
        max_replay_error=max_replay_error, invariance_error=invariant_error,
        max_quantile_error=max_quantile_error, replayed_scores=audited_scores,
        inspection_sha256=e.digest(e.BULK / "stress_inspection.json"),
    ))
    print(json.dumps(summary, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "score", "calibrate", "confirm"))
    parser.add_argument("stage", nargs="?", choices=STAGES)
    args = parser.parse_args()
    function = globals()[args.action]
    if args.action in ("prepare", "score"):
        assert args.stage in STAGES
        function(args.stage)
    else:
        function()


if __name__ == "__main__":
    main()
