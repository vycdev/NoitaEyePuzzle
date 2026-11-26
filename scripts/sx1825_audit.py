"""Independently replay every recorded continuation, attempt and physical read."""

from collections import Counter
from math import fsum

from ft1578_runtime import environment, pin, read
from sx1825_inputs import OUT, WORK, checked, checkpoint


def audit():
    import numpy as np

    from lr1821_rank import Decoder, vector
    from lw1780_layout import physical

    inputs = read(OUT / "PINS.json")["cases"]
    tables = {lang: np.fromfile(checked(item["table"]), dtype="<f8") for lang, item in
              read(OUT / "MODELS.json")["models"].items()}
    freeze = read(OUT / "RULE.json")
    summary = read(OUT / "STAGE2.json")
    margin, width = freeze["margin"], freeze["language"]["window"]
    counts, per_arm = Counter(), {arm: Counter() for arm in "ABC"}
    for tag, spec in inputs.items():
        result = read(checked(summary["cases"][tag]))
        answer = read(checked(spec["answer"]))["plaintext"] if "answer" in spec else None
        original = read(checked(spec["packet"]))
        lang = "fi" if tag.startswith("fi") else "en"
        threshold = freeze["language"]["thresholds"][lang]["bits_per_letter"]
        table = tables[lang]
        elapsed = sum(x["cpu_seconds"] for x in result["initial"]["timing"].values())
        for arm, series in result["arms"].items():
            trial = result["initial"]
            current = original
            added = wrong = 0
            for row in series["rounds"]:
                candidate = read(checked(trial["partial"]))["key"]
                decoder = Decoder(current, WORK / "decode.dylib")
                projected, corrections = decoder.decode(vector(candidate["q"]), vector(candidate["T"]))
                assert corrections == row["prefix_anchor_swaps"]
                assert list(map(len, projected)) == row["projected_by_message"]
                cuts = [line.index(None) if None in line else len(line) for line in current["crib"]]
                accepted = []
                for m, (crib, letters, cut) in enumerate(zip(current["crib"], projected, cuts, strict=True)):
                    length = len(letters)
                    if arm != "B":
                        combined = crib[:cut] + list(letters)
                        likelihoods = []
                        for k in range(cut, len(combined)):
                            x, y, z, w = combined[k - 3:k + 1]
                            likelihoods.append(table[27**3 * x + 27**2 * y + 27 * z + w])
                        if length < width:
                            length = 0
                        else:
                            for i in range(width, length + 1):
                                if fsum(likelihoods[i-width:i]) / width < threshold:
                                    length = 0 if i == width else i - 1
                                    break
                    mean_cut = max(0, length - margin)
                    accepted.append(list(answer[m][cut:cut + mean_cut]
                                         if arm == "C" else letters[:mean_cut]))
                assert list(map(len, accepted)) == row["offered"]["by_message"], (
                    tag, arm, row["round"], list(map(len, accepted)), row["offered"]["by_message"])
                if row["offered"]["letters"]:
                    per_arm[arm]["offers"] += 1
                    per_arm[arm]["offered_letters"] += row["offered"]["letters"]
                    per_arm[arm]["offered_wrong"] += row["offered"]["wrong"] or 0
                counts["projections"] += len(projected)
                for attempt in row["attempts"]:
                    run = attempt["result"]
                    elapsed += sum(x["cpu_seconds"] for x in run["timing"].values())
                    if attempt["half_retry"]:
                        accepted = [line[:len(line) // 2] for line in accepted]
                    proposal = read(checked(run["packet"]))
                    assert {k: v for k, v in proposal.items() if k != "crib"} == {
                        k: v for k, v in original.items() if k != "crib"}
                    attempt_counts, errors = [], []
                    for m, (crib, addition, cut, new) in enumerate(
                            zip(current["crib"], accepted, cuts, proposal["crib"], strict=True)):
                        stop = cut + len(addition)
                        assert new == crib[:cut] + addition + [None] * (len(crib) - stop)
                        attempt_counts.append(len(addition))
                        if answer is not None:
                            errors.append(sum(a != b for a, b in zip(addition, answer[m][cut:stop], strict=True)))
                    assert attempt["offered"]["by_message"] == attempt_counts
                    assert attempt["offered"]["wrong_by_message"] == (errors if answer is not None else None)
                    per_arm[arm]["attempts"] += 1
                    per_arm[arm][run["verdict"]] += 1
                    if run["key"]:
                        assert physical(proposal, read(checked(run["key"]))["key"], frozen_law=False)["messages"] == 9
                if "retained" in row:
                    assert row["retained"] == row["attempts"][-1]["offered"]
                    added += row["retained"]["letters"]
                    wrong += row["retained"]["wrong"] or 0
                    current, trial = proposal, run
            assert series["added"] == added and (series["wrong_added"] or 0) == wrong
            if trial.get("key"):
                key = read(checked(trial["key"]))["key"]
                assert physical(original, key, frozen_law=False)["messages"] == 9
                counts["legal_arm_outputs"] += 1
                if answer is not None:
                    actual = sum(x == y for a, b in zip(answer, key["plaintext"], strict=True)
                                 for x, y in zip(a, b, strict=True))
                    assert actual == series["certificate"]["correct"]
                    assert series["read"] == (actual >= 1007)
        assert abs(elapsed - result["reader_cpu_seconds"]) < 1e-8
        assert result["reader_cpu_seconds"] <= 2400
    checkpoint("PILOT_AUDIT", status="PASS", counts=dict(counts),
               per_arm={arm: dict(data) for arm, data in per_arm.items()},
               audit_script=pin(__file__))


if __name__ == "__main__":
    environment(WORK / "tmp")
    audit()
