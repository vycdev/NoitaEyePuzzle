"""Calibrate the agreement menu on opened synthetic puzzle pool pairs."""
from pathlib import Path

from ag1502_common import LANE2, MINIMUM, checkpoint, correct, pin, pool_for, read, relocate, replay, verify
from ag1502_select import CANDIDATES, choose, first_choice

RESULTS = Path("results")
KNOWN = RESULTS / "known25_1493_20261120"
FRESH = RESULTS / "fresh25_1498_20261120"
TYPE = RESULTS / "typeprobe38_1488_20261120"
EAGER = RESULTS / "eplus38_1490_20261120"
TEXT = RESULTS / "textfirst38_1485_20261119"


def earlier_seeds():
    """Replay only the already graded 1498 plants using their published seeds."""
    from fg1389_run import model_source
    from lf1458_family import make_context
    from pf1474_archives import json_hash

    plan = read(KNOWN / "FRESH_PLAN.json")
    grade = read(FRESH / "FRESH_GRADE.json")
    assert grade["status"] == "PASS"
    seeds = grade["revealed_seeds"]
    assert json_hash(seeds) == plan["seeds_sha256"]
    model, law = model_source(plan["framing"]), make_context(plan["readers"])
    answers = {}
    for label, book in plan["cases"].items():
        path = Path(relocate(book["body"], LANE2)["path"])
        text, _ = model["source"](path.read_text(), seeds[label]["source_seed"])
        key, _ = law["keygen"](seeds[label]["key_seed"], 29)
        answers[label] = dict(key, plaintext=text)
    assert {label: json_hash(key) for label, key in answers.items()} == grade["answer_sha256"]
    return answers


def two_fifths():
    controls = read(KNOWN / "CONTROL_INPUTS.json")
    answers = earlier_seeds()
    fresh_inputs = read(FRESH / "FRESH_ROOTS.json")["cases"]
    for path in (KNOWN / "PILOT_SEAL.json", KNOWN / "DEV_SEAL.json", FRESH / "FRESH_SEAL.json"):
        is_fresh = path.parent == FRESH
        for tag, arms in read(path)["cases"].items():
            packet = (fresh_inputs if is_fresh else controls["cases"])[tag]["packet"]
            answer_pin = None if is_fresh else controls["answers"].get(tag, {}).get("answer")
            if answer_pin:
                answer_pin = relocate(answer_pin, LANE2)
            answer = answers.get(tag) if is_fresh else read(answer_pin["path"]) if answer_pin else None
            arms = {arm: dict(row, output=relocate(row["output"], LANE2))
                    for arm, row in arms.items()}
            yield f"{1498 if is_fresh else 1493}/{tag}", relocate(packet, LANE2), arms, answer, path, answer_pin


def three_eighths():
    previous = read(EAGER / "CONTROL_INPUTS.json")["cases"]
    eager_path = EAGER / "PILOT_SEAL.json"
    eager = read(eager_path)["cases"]
    for tag in ("dev_EN_a", "opened_en0", "opened_fi1", "dev_fi0"):
        path = TYPE / f"STAGE1_{tag}_SEALED.json"
        # The exact earlier archive pools named in the task. No other lane data.
        typed = {}
        for arm in ("B", "O"):
            saved = read(path)["rows"][arm]
            typed[arm] = dict(output=relocate(saved["output"], LANE2), timing=dict(
                budget_seconds=600, reaped=saved["timing"]["reaped"],
                watchdog=saved["timing"]["watchdog"], peak_rss_bytes=saved["timing"]["peak_rss_bytes"]))
        entry = previous[tag]
        answer = read(verify(entry["answer"])["path"])
        yield f"1488/{tag}", entry["clause"], typed, answer, path, entry["answer"]
        if tag in eager:
            yield f"1490+1488/{tag}", entry["clause"], {"B": typed["B"], "E+P": eager[tag]}, answer, eager_path, entry["answer"]


def extra_shuffles():
    """The two opened text-first shuffles have verified empty text streams."""
    path = TEXT / "PANEL_5_SEAL.json"
    results = {}
    for label, row in read(path)["cases"].items():
        native = read(verify(row["native_file"])["path"])
        streams = [verify(item) for item in row["streams"] if item["path"].endswith(".texts.jsonl")]
        assert len(streams) == 1 and streams[0]["bytes"] == native["distinct_texts"] == 0
        packet = verify(row["decision"]["source"]["packet"])
        template, _, _ = pool_for(packet, {})
        assert first_choice(template, ([], [])) == (None, "abstain")
        results[f"1485/{label}"] = dict(packet=packet, source=pin(path), native=row["native_file"],
                                       witnesses=streams, certificate_counts=[0],
                                       shuffle={name: dict(rule="abstain", returned=False, correct=None)
                                                for name in ("C1", *CANDIDATES)})
    return results


def evaluate(template, arms, reference):
    primary = first_choice(template, arms)
    choices = {"C1": primary} | {name: choose(name, arms, primary) for name in CANDIDATES}
    return {name: dict(rule=rule, returned=bool(row), correct=correct(row, reference),
                       text_sha256=row["text_sha256"] if row else None)
            for name, (row, rule) in choices.items()}


def calibrate():
    cases = extra_shuffles()
    for panel in (two_fifths(), three_eighths()):
        for label, packet, seals, answer, source, answer_pin in panel:
            template, arms, stats = pool_for(packet, seals)
            reference = replay(template.case.packet(), answer) if answer else None
            counts = [len(rows) for rows in arms]
            row = dict(packet=packet, answer=answer_pin, source=pin(source), certificate_counts=counts,
                       pools={name: seal["output"] for name, seal in seals.items()}, stats=stats)
            cases[label] = row
            if reference is None:
                row["shuffle"] = evaluate(template, arms, None)
                continue
            reduced = tuple([r for r in arm if correct(r, reference) < MINIMUM] for arm in arms)
            row.update(full=evaluate(template, arms, reference),
                       truth_removed=evaluate(template, reduced, reference),
                       retained_counts=[len(rows) for rows in reduced],
                       best_correct=[max((correct(r, reference) for r in arm), default=None) for arm in arms])
    totals = {}
    for name in ("C1", *CANDIDATES):
        totals[name] = dict(
            qualifying_full=sum((row["full"][name]["correct"] or 0) >= MINIMUM
                                for row in cases.values() if "full" in row),
            wrong_full=sum(row["full"][name]["returned"] and row["full"][name]["correct"] < MINIMUM
                           for row in cases.values() if "full" in row),
            wrong_truth_removed=sum(row["truth_removed"][name]["returned"]
                                    for row in cases.values() if "truth_removed" in row),
            shuffle_returns=sum(row["shuffle"][name]["returned"] for row in cases.values() if "shuffle" in row))
    safe = [name for name in CANDIDATES
            if totals[name]["wrong_truth_removed"] == totals[name]["shuffle_returns"] == 0]
    winner = max(safe, key=lambda name: totals[name]["qualifying_full"], default=None)
    return checkpoint("STAGE0", status="SELECTED" if winner else "NO_SAFE_SELECTOR",
                      winner=winner, tie_break=list(CANDIDATES), totals=totals, cases=cases)
