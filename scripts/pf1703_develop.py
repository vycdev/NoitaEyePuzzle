"""Exercise the frozen-order fallback on the specified graded 840-letter cases."""

from pf1703_preflight import at
from pf1703_runtime import OLD, OUT, RUNS, answer_path, boundary, checkpoint, copy, inputs, pin, read, setup
from pf1703_search import NO_KEY, both_arms, fallback_order, open_grade, qualifies


def stage1():
    end = boundary("STAGE1")
    assert read(OUT / "STAGE0_JOINT.json")["status"] == "PASS"
    sealed = read(OLD / "SEALED_INPUTS.json")
    sealed_diagnostic = read(OLD / "SEALED_EN0_DIAGNOSTIC.json")
    opened = read(OLD / "OPENED840.json")
    opened_inputs = read(OLD / "STAGE0.json")["panels"]["840"]["inputs"]
    tag = "37-sealed-en0-840"
    stock_inputs = [
        (tag, sealed["inputs"][tag], sealed_diagnostic["proposal"]),
        (tag + "-shuffle", sealed["inputs"][tag + "-shuffle"], sealed_diagnostic["proposal"]),
    ]
    stock_inputs.extend((case, opened_inputs[case], row["proposal"]["proposal"])
                        for case, row in opened["cases"].items() if case.endswith("-shuffle"))
    assert len(stock_inputs) == 6
    answer = read(answer_path(tag))
    cases = {}
    margin_rank = next(i for i, item in enumerate(fallback_order(read(at(sealed_diagnostic["proposal"]))), 1)
                       if item["letter"] == 14)
    for case, manifest, proposal in stock_inputs:
        packet, root = inputs(case)
        for target, field in ((packet, "packet"), (root, "root")):
            copy(at(manifest[field]), target, manifest[field])
        run = RUNS / case
        run.mkdir(exist_ok=True)
        guess = run / "proposal.json"
        copy(at(proposal), guess, proposal)
        arms = both_arms(packet, root, guess, run, manifest["language"], end)
        if case == tag:
            for attempt in arms.values():
                attempt["grade"] = open_grade(attempt, packet, answer)
        cases[case] = dict(attempts=arms, proposal=pin(guess),
                           packet=pin(packet), root=pin(root))
        checkpoint("STAGE1_PROGRESS", status="RUNNING", cases=cases, pin_14_margin_rank=margin_rank)
    plant = cases[tag]["attempts"]["P8F"]
    nulls = [row for case, row in cases.items() if case.endswith("-shuffle")]
    keyless = sum(all(attempt["status"] in NO_KEY for attempt in row["attempts"].values())
                  for row in nulls)
    null_caps = sum(row["attempts"]["P8F"]["status"] == "TIME_CAP" for row in nulls)
    passed = qualifies(plant["grade"]) and keyless == len(nulls) == 5
    checkpoint("STAGE1", status="PASS" if passed else "DID_NOT_PASS", cases=cases,
               shuffle_keyless=keyless, shuffle_capped=null_caps, pin_14_margin_rank=margin_rank)


if __name__ == "__main__":
    setup()
    try:
        stage1()
    except Exception as exc:
        checkpoint("STAGE1_FAILURE", status="STOPPED", error=repr(exc))
        raise
