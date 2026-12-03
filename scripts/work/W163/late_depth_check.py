"""Find the exact first conflict for the already selected late alias witnesses."""

import argparse
from pathlib import Path

from common import ALPHABET, KNOWN, NOTE, RESULTS, SIZE, Budget, codes, file_pin, load, oracle, save, slots
from replay import complete_deck


def check_pair(actual, alternate, deck, planted, candidate, known, calibration_wire):
    cipher, _ = oracle.trace(actual, deck, planted)
    observed = [*calibration_wire, cipher]
    cribs = [*known, alternate]
    first = slots.scan(cribs, observed, candidate, SIZE, len(ALPHABET))
    replay = oracle.scan(cribs, observed, candidate, SIZE)
    assert first == replay
    conflict, _ = replay
    admitted = len(cipher) if conflict is None else conflict[1] - len(known) * KNOWN
    assert admitted >= 25
    retained = [*known, alternate[:admitted]]
    truncated = [*calibration_wire, cipher[:admitted]]
    failure, bindings = oracle.scan(retained, truncated, candidate, SIZE)
    assert failure is None
    legal = complete_deck(bindings)
    assert all(oracle.trace(text, legal, candidate)[0] == wire for text, wire in zip(retained, truncated))
    return {"schedule": candidate, "compatible_target_prefix": admitted, "first_conflict": conflict, "deck": legal}


def main(utc):
    budget = Budget(limit=1)
    source = RESULTS / "late_witness.json"
    prior = load(source)
    checked = []
    for sheet in prior["records"]:
        for entry in sheet["sources"]:
            budget.check()
            witness = entry["longest"]
            args = (codes(witness["actual"]), codes(witness["alternative"]), sheet["plant_deck"], sheet["plant_schedule"])
            outputs = [check_pair(*args, candidate, sheet["calibration_text_codes"], sheet["calibration_wire"])
                       for candidate in (sheet["plant_schedule"], witness["schedule"])]
            assert all(row["compatible_target_prefix"] >= 25 for row in outputs)
            assert outputs[1]["compatible_target_prefix"] >= witness["horizon"]
            checked.append({"seed": sheet["seed"], "actual_site": witness["actual_site"],
                            "alternative_site": witness["alternative_site"], "outputs": outputs})
    save(RESULTS / "late_depth_check.json", {"utc": utc, "inputs": file_pin(source), "code": file_pin(Path(__file__)),
                                            "cpu_seconds": budget.elapsed, "checks": checked})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True)
    main(parser.parse_args().utc)
