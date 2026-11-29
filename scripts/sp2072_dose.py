"""Run the report-only eight-error diagnostic after the support clock gate."""

from collections import defaultdict
from unittest.mock import patch

from sc2071_clocks import errors
from sc2071_common import ARCHIVE, opened
from sc2071_tolerance import events
from sp2072_common import (OUT, ROOT, WORK, check, checkpoint, enter, historical_programs,
                           pin, read, remaining, verify, write)
from sp2072_gate import (aggregate, confirmed_plan, elapsed_cpu, moved, seal, timed)
import wm2068_sheets as sheets


DOSE_SEED = "step-2072/2026-11-29/sp2072-v1/eight-error-report"
OLD = ROOT / "results/scoutdescent_2065_20261129"
BOOK_VENUES = {"EN": ("P-EN1", "P-EN2", "G-EN1", "G-EN2"),
               "FI": ("P-FI1", "P-FI2", "G-FI1", "G-FI2")}


def archived_cases():
    found = {}
    for name in ("STAGE1_INPUTS.json", "STAGE2_INPUTS.json"):
        for tag, job in read(OLD / name)["jobs"].items():
            if tag.endswith("-e8"):
                found[tag] = all((ROOT / job[role]["path"]).is_file() for role in ("solver", "evaluator"))
    return found


def true_space_exposure():
    """Group the existing Gate S misses by true pre-emission deck exposure."""
    sealed = read(OUT / "STAGE1_SEAL.json")["cases"]
    grouped = defaultdict(lambda: dict(true=0, dropped=0))
    for tag, result in sealed.items():
        packet, answer = opened(tag)
        files = result["arms"]["true_support"]
        found = read(ROOT / verify(files["output"])["path"])["claims"]
        row = answer["key"]["row"]
        for truth, claim in zip(events(answer), found, strict=True):
            origins = list(range(83))
            touched = set()
            for t in truth:
                absolute = (packet["space"] + t) % 83
                placed = origins[absolute]
                wrong = packet["deck"][placed] != answer["key"]["physical"][placed]
                group = f"{'touched' if absolute in touched else 'untouched'}_{'wrong' if wrong else 'right'}"
                grouped[group]["true"] += 1
                grouped[group]["dropped"] += t not in claim
                previous = origins[:]
                for slot in moved(row):
                    dest = (slot + t + 1) % 83
                    origins[dest] = previous[(row[slot] + t + 1) % 83]
                    touched.add(dest)
    totals = read(OUT / "STAGE1.json")["totals"]["true_support"]
    assert sum(x["true"] for x in grouped.values()) == totals["space_count"]
    assert sum(x["dropped"] for x in grouped.values()) == totals["dropped"]
    return dict(grouped)


def diagnostic():
    from sc2071_est import estimate as known_move

    assert read(OUT / "STAGE1.json")["status"] == "FAIL"
    assert remaining() >= 45 * 60
    enter("E8")
    frozen = confirmed_plan()
    historical = archived_cases()
    assert not any(historical.values()), "Named 2065 packet is available, use it before drawing new sheets"
    geometry = sheets.layout()
    parts = sheets.source_parts(geometry)
    books = read(ARCHIVE / "INTAKE_BUILD.json")["inputs"]["books"]
    checkpoint("E8_PLAN", status="REPORT_ONLY", seed_root=DOSE_SEED, archived_e8_packets=historical,
               sheets=dict(zip(sheets.DEV_LABELS, sheets.DEV_SIZES, strict=True)), errors=8,
               book_pins={tag: books[tag]["file"] for tag in sheets.DEV_LABELS}, one_worker=True,
               analysis="Repeat the fixed support-only estimate on distinct fresh eight-error sheets. "
                        "Include the true-move clock estimate on the same sheets as a positive control.",
               lexical_retry="Try the original book with five seed suffixes, then the same-language "
                             "books in P1, P2, G1, G2 order with two distinct seeds apiece.",
               program=pin(ROOT / "scripts/sp2072_dose.py"), gate_plan=pin(OUT / "STAGE1_PLAN.json"))
    started = elapsed_cpu()
    answers, draws, sealed = {}, {}, {}
    for tag, size in zip(sheets.DEV_LABELS, sheets.DEV_SIZES, strict=True):
        check()
        fallbacks = [label for label in BOOK_VENUES[tag[2:4]] if label != tag]
        attempts = [(tag, attempt) for attempt in range(5)]
        attempts.extend((label, attempt) for label in fallbacks for attempt in range(2))
        retries = []
        with patch.object(sheets, "check", check):
            for label, attempt in attempts:
                root = DOSE_SEED
                if label != tag:
                    root += f"/book-{label}"
                if attempt:
                    root += f"/source-retry-{attempt}"
                try:
                    answer = sheets.draw(geometry, parts, books[label], root, tag, size)
                    break
                except RuntimeError as exc:
                    if "lexical draws" not in str(exc) or (label, attempt) == attempts[-1]:
                        raise
                    retries.append(dict(root=root, book=label, result=str(exc)))
                    print(tag, str(exc), "retrying source draw", flush=True)
        assert all(answer["glyphs"] != other["glyphs"] for other in answers.values())
        answers[tag] = answer
        draws[tag] = dict(root=root, book=label, lexical_retries=retries)
    for tag, answer in answers.items():
        key = answer["key"]
        near = sheets.scramble(key["physical"], DOSE_SEED, tag, 8)
        base = dict(glyphs=answer["glyphs"], deck=near, space=key["sites"][26])
        packet = base | dict(support=moved(key["row"]), errors=8)
        result, cost = timed(packet, frozen["conditioning"])
        oracle_start = elapsed_cpu()
        with historical_programs():
            oracle = known_move(base, oracle_move=key["row"])
        oracle_cost = elapsed_cpu() - oracle_start
        sealed[tag] = dict(
            support_only=seal(WORK / "e8", f"{tag}-support", packet, result, cost),
            true_move=seal(WORK / "e8", f"{tag}-oracle", base | {"move": key["row"]},
                           oracle, oracle_cost))
        print(tag, "eight-error clock traces saved", flush=True)
    partial = WORK / "e8-first-draw"
    compared = 0
    if partial.is_dir():
        for old in partial.glob("*.json"):
            current = WORK / "e8" / old.name
            if old.name.endswith("-oracle.out.json"):
                a, b = read(old), read(current)
                del a["cpu_s"], b["cpu_s"]
                assert a == b, old.name
            else:
                assert old.read_bytes() == current.read_bytes(), old.name
            compared += 1
    checkpoint("E8_SEAL", status="SEALED_BEFORE_GRADING", cases=sealed, draws=draws,
               partial_run_matched_streams=compared, excluded_oracle_field="cpu_s")

    cases = {}
    for tag, candidates in sealed.items():
        answer = answers[tag]
        answer_file = WORK / "e8" / f"{tag}.answer.json"
        write(answer_file, answer)
        cases[tag] = dict(answers=pin(answer_file), source=answer["source"])
        for role, pins in candidates.items():
            result = read(ROOT / verify(pins["output"])["path"])
            error = errors(result, events(answer))
            error["qualified"] = error["drop_fraction"] <= .10 and error["insert_fraction"] <= .10
            cases[tag][role] = error
    totals = {role: aggregate([case[role] for case in cases.values()])
              for role in ("support_only", "true_move")}
    qualified = {role: sum(case[role]["qualified"] for case in cases.values()) for role in totals}
    checkpoint("E8", status="REPORT_ONLY_COMPLETE", sheets=cases, totals=totals, qualified=qualified,
               true_space_exposure_e16=true_space_exposure(),
               estimator_cpu_s={role: sum(case[role]["cpu_s"] for case in sealed.values())
                                for role in totals},
               cpu_s=elapsed_cpu() - started)


if __name__ == "__main__":
    diagnostic()
