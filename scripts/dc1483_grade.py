"""Apply the frozen C1 rule after checking every on-budget puzzle certificate."""
import sys

from cl1466_engine import load_case
from dc1483_inputs import answer_path, packet_path
from dc1483_watch import GIB, WORK
from dl1457_packets import replay
import pf1451_pool
from sc1409_replay_io import pin, read, text_hash, write


def filenames(label):
    stem = WORK / "outputs" / label
    return stem.with_suffix(".json"), stem.with_suffix(".timing.json")


def grade(label, case_path=None, answer=None):
    case = load_case(case_path or packet_path(label))
    path, timing_path = filenames(label)
    timing = read(timing_path)
    result = read(path) if path.is_file() else {}
    eligible = [row for row in result.get("certificates", [])
                if row["seconds"] + result["solver_startup_seconds"] <= timing["budget_seconds"]
                and row["peak_rss_bytes"] < 4 * GIB]
    truth = read(answer) if answer is not None else None
    packet = case.packet()
    if truth is not None:
        replay(packet, truth)

    def validate(puzzle, record):
        assert puzzle == case
        witness = record["witness"]
        replay(packet, witness)
        assert all(witness["q"][i] == glyph for i, glyph in case.names.items())
        assert all(witness["T"][i] == row for i, row in case.moves.items())
        assert text_hash(witness["plaintext"]) == record["text_sha256"]

    pf1451_pool.validate_witness = validate
    selection = pf1451_pool.decide(case, truth, [("clause", eligible)])
    c1 = selection["c1"]
    cert_time = eligible[0]["seconds"] + result["solver_startup_seconds"] if eligible else None
    first_model = result.get("first_model_seconds")
    conflicts = result.get("sat", {}).get("conflicts")
    search_seconds = result["elapsed"] - result["build_and_root_seconds"] if "sat" in result else None
    floor = pf1451_pool.score_config()["floor"]
    score = pf1451_pool.Model(case) if eligible else None
    above_floor = sum(score.score(row["witness"]["plaintext"], 4) >= floor for row in eligible)
    assert timing["reaped"]
    return dict(
        status=result.get("status", "BEFORE_SNAPSHOT"), timing=timing,
        output=pin(path) if path.is_file() else None, certificates=len(eligible),
        C1=c1, C1_reason=selection["checks"]["reason"], best_correct=selection["best_correct"],
        equivalent_at_98=selection["equivalent_at_98"], exact_nine_message_replays=len(eligible),
        pass_98=bool(truth is not None and c1 and c1["correct"] >= 1007 and
                     c1["exact_messages"] == 9 and c1["equivalent"]),
        null_clean=None if truth is not None else bool(path.is_file() and c1 is None and above_floor == 0
                        and timing["watchdog"] != "memory"),
        certificates_above_readability_floor=above_floor, first_certificate_seconds=cert_time,
        first_model_seconds=first_model, peak_rss_bytes=timing["peak_rss_bytes"],
        initial_cnf=result.get("initial_cnf"), final_cnf=result.get("current_cnf"),
        initial_peak_rss_bytes=result.get("initial_peak_rss_bytes"),
        build_and_root_seconds=result.get("build_and_root_seconds"),
        search_seconds=search_seconds, conflicts=conflicts,
        conflicts_per_search_second=conflicts/search_seconds if search_seconds else None,
        models=result.get("complete_sat_models"), rejected_models=result.get("rejected_partial_models"),
        deepest_model_replay_by_message=result.get("deepest_model_replay_by_message"), policy=result.get("policy"),
    )


if __name__ == "__main__":
    label, *paths = sys.argv[1:]
    if paths:
        case_path, answer = paths
    else:
        case_path = packet_path(label)
        answer = answer_path(label) if not label.endswith("_null") else None
    write(WORK / "outputs" / f"{label}.grade.json", grade(label, case_path, answer))
