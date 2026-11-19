"""Explain the fixed C2 decisions on the already graded 1470 practice pools."""
from ps1472_dev import OPENED, frozen
from ps1472_runtime import OUT, ROOT, checked, ensure, load, pin, setup, write


def diagnose():
    from ps1472_pool import build_pool, counts_by_accuracy, packet_from
    from ps1472_selector import accepts, features
    from sg1470_gate import selectable
    from sg1470_packets import materialize, normalized_hash, scope

    config, revision = frozen()
    summary = load(OPENED)
    old = ROOT / "results/structgate716_1470_20261119"
    protocol, inputs, raw = [load(old / f"{name}.json") for name in
                              ("PROTOCOL", "SEALED_INPUTS", "OUTPUT_SEAL")]
    params = {row["case"]: row for row in protocol["cases"]}
    books = {row["case"]: row for row in load(checked(protocol["sources"]))["books"]}
    model, _ = scope()
    result = {}
    for case, row in summary["cases"].items():
        info, worker = inputs["cases"][case], raw["cases"][case]
        _, output = selectable(checked(worker["output"]), worker["timing"])
        packet, solver, answer, _, _, _ = materialize(params[case], books[case], model)
        original = checked(info["input"])
        ensure(packet == packet_from(original) and solver == load(original)
               and normalized_hash(answer) == info["answer_sha256"], "Opened 1470 packet differs")
        pool, truth, count = build_pool(packet, output, answer)
        index, values = features(pool.texts, pool.old4, pool.message4)[config["method"]]
        accuracy = counts_by_accuracy(pool, truth)
        matches = bool(row["C2"])
        ensure(matches == accepts(values, count, config["clauses"]), "Frozen C2 changed")
        if matches:
            ensure(row["C2"]["text_sha256"] == pool.records[index]["text_sha256"], "Open choice changed")
        blockers = [
            [name for name, threshold in clause["minimums"] if values[name] < threshold]
            for clause in config["clauses"] if clause["singleton"] == (count == 1)
        ]
        result[case] = dict(leader_correct=int(accuracy[index]), qualifying=int((accuracy >= config["threshold"]).sum()),
                            features=values, unmet_by_applicable_clause=blockers)
    write(OUT / "OPENED_DIAGNOSIS.json",
          dict(opened=pin(OPENED), freeze_commit=revision, cases=result,
               scope="Post-decision explanation of frozen C2 on already scored practice. No solver calls, other rankers, or refit."))


if __name__ == "__main__":
    setup()
    diagnose()
