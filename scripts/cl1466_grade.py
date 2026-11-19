"""Apply the frozen C1 selector to exact certificates from supplied-reader plants."""
import sys

from cl1466_engine import load_case
from cl1466_watch import GIB, WORK
from cf1453_evaluate import passed
from lf1458_family import make_context
import pf1451_pool
from nm1399_run import physical
from sc1409_replay_io import pin, read, text_hash, write


def grade(label, mode, timing):
    case = load_case(WORK / "inputs" / f"{label}.json")
    path = WORK / "answers" / f"{label}.json"
    truth = read(path) if path.exists() else None
    engine_output = WORK / "outputs" / f"{label}_{mode}.json"
    result = read(engine_output) if engine_output.exists() else {"status": "BEFORE_SNAPSHOT"}
    # A killed worker never scored anything. Only complete, on-budget and
    # under-watchdog certificates are eligible in the unchanged selector.
    records = [row for row in result.get("certificates", [])
               if row["seconds"] + result["solver_startup_seconds"] <= timing["budget_seconds"]
               and row["peak_rss_bytes"] < 4 * GIB]

    independent = make_context(case.readers)

    def replay(packet_case, record):
        assert packet_case == case
        key = record["witness"]
        text = key["plaintext"]
        physical(case.packet(), key, text, case.names, case.moves)
        assert independent["legal"](key, case.n, case.a)
        assert independent["encrypt"](text, key, case.n, case.a) == case.ciphertext
        assert independent["decrypt"](case.ciphertext, key, case.n, case.a) == text
        assert record["text_sha256"] == text_hash(text)

    # The historical validator assumes floor readers. Supply the same
    # physical checks using the frozen sampler's layout-specific replayer.
    pf1451_pool.validate_witness = replay
    selection = pf1451_pool.decide(case, truth, [(mode, records)])
    model = pf1451_pool.Model(case) if truth is None and records else None
    floor = pf1451_pool.score_config()["floor"]
    readable = [
        row["text_sha256"] for row in records
        if model.score(row["witness"]["plaintext"], 4) >= floor
    ] if truth is None else None
    output = WORK / "outputs" / f"{label}_{mode}.grade.json"
    write(output, dict(status=result["status"], output=pin(engine_output) if engine_output.exists() else None,
                       certificates=len(records), first_certificate_seconds=records[0]["seconds"] if records else None,
                       best_correct=selection["best_correct"], C1=selection["c1"],
                       C1_reason=selection["checks"]["reason"], good_certificates=selection["equivalent_at_98"],
                       exact_nine_message_replays=len(records), pass_98=bool(truth is not None and passed(selection)),
                       null_candidates_above_readability_floor=readable,
                       conflicts=result.get("sat", {}).get("conflicts"),
                       initial_cnf=result.get("initial_cnf"), current_cnf=result.get("current_cnf"),
                       complete_models=result.get("complete_sat_models"),
                       rejected_models=result.get("rejected_partial_models"),
                       policy=result.get("policy")))


if __name__ == "__main__":
    label, mode = sys.argv[1:]
    grade(label, mode, read(WORK / "outputs" / f"{label}_{mode}.timing.json"))
