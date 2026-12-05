"""Verify the conditional phase score at the original 533-cell exposure."""

import argparse
from pathlib import Path
from statistics import mean

import absolute_primary395 as original
import contrast395 as conditional


DRIVER = original.DRIVER
BULK, RESULTS = original.BULK, original.RESULTS


def build(drivers):
    rules, checker, replay, predictor = (drivers[name] for name in ("protocol", "replay395", "replay", "predictor"))
    content = original.NOTE.read_text(encoding="utf-8").split("### Follow-up K", 1)[1].split("\n### ", 1)[0].split("\n## ", 1)[0]
    rules.store(RESULTS / "contrast_freeze.json", {"utc": DRIVER["stamp"](), "protocol": "### Follow-up K" + content,
                "code_sha256": rules.sha(Path(__file__)), "conditional_sha256": rules.sha(Path(conditional.__file__)),
                "audit_sha256": rules.sha(RESULTS / "audit.json")})
    data, sealed = checker.read_sealed(BULK, RESULTS)
    grades = {}
    for token, fit in sealed["selection"].items():
        if fit["status"] != "complete":
            grades[token] = {"status": fit["status"]}
            continue
        guides = sealed["registration"][token]["widths"]["24"]["pooled"]["starts"]
        phases = rules.starts(fit["start_mask"] << 3)[:6] + guides
        train, test = data["training"][token], data["holdout"][token]
        assert sum(map(len, train)) == 533
        computed = conditional.floating(train, test, phases, fit["matching"], rules.LENGTHS[6:], rules, predictor)
        replayed, sign = conditional.audit_score(train, test, phases, fit["matching"], rules, replay)
        error = abs(computed - replayed)
        assert error < 1e-12
        p, q, _ = sealed["score"][token]["widths"]["24"]
        gain = (p - q) / 140
        grades[token] = {"status": "complete", "score": replayed, "nonpositive": sign, "gain": gain,
                         "call": sign and gain >= .02, "error": error}
    out = BULK / "contrast_sealed.json"
    rules.store(out, grades)
    rules.store(RESULTS / "contrast_seal.json", {"sha256": rules.sha(out), "tickets": len(grades)})


def grade(drivers):
    rules, packets = drivers["protocol"], drivers["packets395"]
    seal = rules.read(RESULTS / "contrast_freeze.json")
    assert rules.sha(Path(__file__)) == seal["code_sha256"]
    assert rules.sha(Path(conditional.__file__)) == seal["conditional_sha256"]
    assert rules.sha(RESULTS / "audit.json") == seal["audit_sha256"]
    score = BULK / "contrast_sealed.json"
    assert rules.sha(score) == rules.read(RESULTS / "contrast_seal.json")["sha256"]
    choices = rules.read(score)
    answers = rules.read(original.PARENT_BULK / "quartets.json")["cases"]
    prior = rules.read(RESULTS / "audit.json")["cases"]
    result = {}
    for lang in packets.EDITIONS:
        rows = [(case, fit) for case, fit in zip(answers, prior) if case["language"] == lang]
        assert len(rows) == packets.PACKETS
        arms = {}
        for arm in packets.ARMS:
            found = []
            for case, fit in rows:
                assert (case["language"], case["index"]) == (fit["language"], fit["index"])
                offered = choices.get(case.get("tickets", {}).get(arm))
                if offered is None or offered["status"] != "complete":
                    continue
                known = fit[arm]["widths"]["24"]
                assert abs(known["gain"] - offered["gain"]) < 1e-12
                assert offered["call"] == (offered["nonpositive"] and known["call"])
                found.append(dict(offered, pairs=fit[arm]["correct_pairs"]))
            missing = packets.PACKETS - len(found)
            calls = sum(r["call"] for r in found)
            matched = sum(r["call"] and r["pairs"] >= 12 for r in found)
            arms[arm] = {"complete": len(found), "calls_bounds": [calls, calls + missing],
                         "calls_with_12_pairs_bounds": [matched, matched + missing],
                         "mean_score": mean(r["score"] for r in found) if found else None}
        result[lang] = {"arms": arms, "qualifies": arms["paired"]["calls_with_12_pairs_bounds"][0] >= 6
                        and all(arms[a]["calls_bounds"][1] <= 1 for a in packets.ARMS[1:])}
    rules.store(RESULTS / "contrast_audit.json", result)
    print(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("score", "grade"))
    choice = parser.parse_args().stage
    drivers = DRIVER["load_modules"](BULK, RESULTS)
    (build if choice == "score" else grade)(drivers)


if __name__ == "__main__":
    main()
