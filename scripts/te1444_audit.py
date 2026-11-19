"""Grade every retained tail after the panel is sealed, without affecting selection."""
from collections import Counter

from cn1420_stages import validate_witness
from sc1409_replay_io import parse, pin, read
from te1444_pins import CHECK, OUT, TAGS, best, configure, item, supervisor
from te1444_run import collect_span, published


def audit():
    supervisor.begin("4_RETURN_AUDIT")
    config = published()
    seal = read(OUT / "STAGE3.json")
    grades = read(OUT / "STAGE4.json")
    assert seal["status"] in ("SEALED", "STOPPED_AT_PILOT")
    pilot_seal = read(OUT / "PILOT_SEAL.json")
    pilot = {}
    cases = {}
    for tag in TAGS:
        case = parse(item(tag, config)[0])
        truth = best.answer_key(case, tag)["plaintext"]
        for name, spec in pilot_seal["runs"].items():
            if not name.startswith(f"pilot_{tag}_") or not spec["output"]:
                continue
            timing = spec["timing"]
            span = collect_span(CHECK(spec["output"]), timing["cap_seconds"], timing["watchdog"])
            grades_by_tail = [validate_witness(case, cert, truth)["correct"] for cert in span["candidates"]]
            pilot[name] = dict(correct_letters=grades_by_tail, total=1027)
        for prefix in ("compact", "shuffled"):
            name = f"{prefix}_{tag}"
            if name not in seal["runs"]:
                continue
            graded = grades["panel" if prefix == "compact" else "shuffled"][tag]
            span_rows, seen = [], {}
            for spec in seal["runs"][name]["spans"]:
                timing = spec["timing"]
                span = collect_span(CHECK(spec["output"]), timing["cap_seconds"], timing["watchdog"])
                scores = Counter()
                for cert in span["candidates"]:
                    grade = validate_witness(case, cert, truth)
                    seen[grade["text_sha256"]] = grade["correct"]
                    scores[grade["correct"]] += 1
                span_rows.append(dict(message=span["message"], release=span["release"],
                                      accepted=spec["accepted"], matched_letters=dict(sorted(scores.items()))))
            assert len(seen) == graded["legal_tails"]
            raw = max(seen.values(), default=None)
            failure = graded["failure"]
            if not graded["accepted"] and raw is not None and raw >= 1007:
                failure = ("C1 withheld all threshold-grade tails" if graded["final_correct"] >= 1007
                           else "R2 repair or C1 did not retain a threshold-grade tail")
            cases[name] = dict(best_returned_correct=raw, distinct_returned=len(seen),
                               returned_at_or_above_threshold=sum(value >= 1007 for value in seen.values()),
                               final_correct=graded["final_correct"], failure=failure, spans=span_rows)
    supervisor.checkpoint("RETURN_AUDIT", status="PASS", sealed_panel=pin(OUT / "STAGE3.json"), pilot=pilot, cases=cases)


if __name__ == "__main__":
    configure()
    audit()
