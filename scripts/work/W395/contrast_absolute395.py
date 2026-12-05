"""Reapply the phase-membership check to the absolute-likelihood fit."""

import argparse
from pathlib import Path
from statistics import mean
from time import perf_counter

import absolute395
import contrast395


DRIVER = absolute395.DRIVER
BULK, RESULTS = absolute395.BULK, absolute395.RESULTS
ROOT_BULK, ROOT_RESULTS, NOTE = absolute395.PARENT_BULK, absolute395.PARENT_RESULTS, absolute395.NOTE


def score(drivers):
    began = perf_counter()
    rules, replay, independent, predictor = (drivers[name] for name in ("protocol", "replay", "replay395", "predictor"))
    content = NOTE.read_text(encoding="utf-8").split("### Follow-up I", 1)[1].split("\n### ", 1)[0].split("\n## ", 1)[0]
    rules.store(RESULTS / "contrast_freeze.json", {"utc": DRIVER["stamp"](), "protocol": "### Follow-up I" + content,
                "code_sha256": rules.sha(Path(__file__)), "contrast_code_sha256": rules.sha(Path(contrast395.__file__)),
                "fit_audit_sha256": rules.sha(RESULTS / "audit.json")})
    panels, sealed = independent.read_sealed(BULK, RESULTS)
    grades = {}
    for token, fit in sealed["selection"].items():
        if fit["status"] != "complete":
            grades[token] = {"status": fit["status"]}
            continue
        start = rules.starts(fit["start_mask"] << 3)[:6]
        start += sealed["registration"][token]["widths"]["24"]["pooled"]["starts"]
        train, test = panels["training"][token], panels["holdout"][token]
        observed = contrast395.floating(train, test, start, fit["matching"], rules.LENGTHS[6:], rules, predictor)
        replayed, sign = contrast395.audit_score(train, test, start, fit["matching"], rules, replay)
        delta = abs(observed - replayed)
        assert delta < 1e-12
        a, b, _ = sealed["score"][token]["widths"]["24"]
        gain = (a - b) / sum(map(len, test))
        grades[token] = {"status": "complete", "score": replayed, "nonpositive": sign, "gain": gain,
                         "call": sign and gain >= .02, "error": delta}
    path = BULK / "contrast_sealed.json"
    rules.store(path, grades)
    rules.store(RESULTS / "contrast_seal.json", {"sha256": rules.sha(path), "seconds": perf_counter() - began})


def audit(drivers):
    rules, packets = drivers["protocol"], drivers["packets395"]
    frozen = rules.read(RESULTS / "contrast_freeze.json")
    assert rules.sha(Path(__file__)) == frozen["code_sha256"]
    assert rules.sha(Path(contrast395.__file__)) == frozen["contrast_code_sha256"]
    fitted = RESULTS / "audit.json"
    assert rules.sha(fitted) == frozen["fit_audit_sha256"]
    grading = rules.read(fitted)["cases"]
    sealed = BULK / "contrast_sealed.json"
    assert rules.sha(sealed) == rules.read(RESULTS / "contrast_seal.json")["sha256"]
    choices = rules.read(sealed)
    cases = rules.read(ROOT_BULK / "quartets.json")["cases"]
    result = {}
    for lang in packets.EDITIONS:
        cohort = [row for row in grading if row["language"] == lang]
        assert len(cohort) == packets.PACKETS
        arms = {}
        for arm in packets.ARMS:
            found = []
            for case, earlier in zip(cases, grading):
                assert (earlier["language"], earlier["index"]) == (case["language"], case["index"])
                if case["language"] != lang:
                    continue
                token = rules.ticket("W395|exposure|dose3", lang, case["index"], arm)
                state = choices.get(token)
                if state is None or state["status"] != "complete":
                    continue
                prior = earlier[arm]["widths"]["24"]
                assert abs(prior["gain"] - state["gain"]) < 1e-12
                assert state["call"] == (state["nonpositive"] and prior["call"])
                found.append(dict(state, correct_pairs=earlier[arm]["correct_pairs"]))
            cap = packets.PACKETS - len(found)
            calls = sum(r["call"] for r in found)
            paired = sum(r["call"] and r["correct_pairs"] >= 12 for r in found)
            arms[arm] = {"complete": len(found), "calls_bounds": [calls, calls + cap],
                         "paired_calls_bounds": [paired, paired + cap],
                         "mean_score": mean(r["score"] for r in found) if found else None}
        result[lang] = {"arms": arms,
                        "qualifies": arms["paired"]["paired_calls_bounds"][0] >= 6
                        and all(arms[arm]["calls_bounds"][1] <= 1 for arm in packets.ARMS[1:])}
    rules.store(RESULTS / "contrast_audit.json", result)
    print(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("score", "audit"))
    stage = parser.parse_args().stage
    drivers = DRIVER["load_modules"](BULK, RESULTS)
    (score if stage == "score" else audit)(drivers)


if __name__ == "__main__":
    main()
