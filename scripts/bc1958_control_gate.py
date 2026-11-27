"""Apply the requested within-budget decision to the frozen control runs."""

import argparse

from bc1958_run import OUT, WORK, check_freeze, clock, controls, environment, pin, pushed_commit, read, write


RULE = OUT / "CONTROL_RULE.json"


def record():
    assert not RULE.exists() and not (OUT / "CONTROLS.json").exists()
    write(RULE, dict(
        freeze_commit=check_freeze(), checkpoint=clock(), source=pin(__file__),
        reason="The initial controller used exhaustion as an additional pass condition. "
               "The task's stated pass condition is that no control yields a legal key.",
        pass_rule="All eight controls receive the frozen budget. Pass when none yields a legal key. "
                  "A valid run can exhaust earlier. A run at the process CPU cap stays labeled CAPPED, "
                  "and an awake interruption cannot pass as a full-budget control.",
        scope="Decision bookkeeping before any control launched. The solver, case selection, "
              "inputs, native budget, ladder success rule and fresh plan keep their original freeze.",
    ))


def run():
    clarification = pushed_commit(RULE)
    rule = read(RULE)
    assert rule["freeze_commit"] == check_freeze()
    assert pin(__file__) == rule["source"]
    controls()
    path = OUT / "STAGE3.json"
    receipt = read(path)
    if receipt["status"] == "GATED":
        return
    cases = read(OUT / "CONTROLS.json")["cases"]
    assert len(cases) == 8
    keyless, capped, with_keys, shortened = [], [], [], []
    for tag, row in cases.items():
        status = row["solver"]
        if status["mechanical_keys"]:
            with_keys.append(tag)
        if status["status"] == "KEYLESS":
            keyless.append(tag)
        elif status["status"] == "CAPPED":
            capped.append(tag)
            if status["cap_reason"] != "CPU":
                shortened.append(tag)
        else:
            assert status["exhausted"]
    receipt.update(
        status="PASS" if not with_keys and not shortened else "FAIL",
        all_exhausted_keyless=len(keyless) == len(cases),
        keyless=keyless, capped=capped, with_keys=with_keys, shortened=shortened,
        control_rule_commit=clarification, checkpoint=clock(),
    )
    write(path, receipt)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["record", "run"])
    args = parser.parse_args()
    environment(WORK / "tmp")
    {"record": record, "run": run}[args.action]()


if __name__ == "__main__":
    main()
