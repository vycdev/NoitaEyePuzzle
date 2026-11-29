"""Prespecified power check on the six archived synthetic sheets."""

from itertools import combinations, pairwise
from random import Random
from statistics import correlation, median

from sr2099_runtime import (ARCHIVE, OUT, ROOT, SEED, WORK, archive_specs, begin, checkpoint, model,
                            native_trial, pin, pinned_json, read, setup, sm, verify, write)

BOOKS = ("G-EN1", "G-EN2", "P-EN1", "P-FI2", "R-FI", "P-FI1")
DISTANCES = (0, 1, 2, 4, 8)
ARMS = ("true", "edit1", "edit2", "edit4", "edit8", "archived")
CAP = 45
PROTOCOL = OUT / "POWER_PROTOCOL.json"


def freeze():
    begin("POWER_FREEZE")
    checkpoint(
        "POWER_PROTOCOL", status="FROZEN", solver="tr2087-v1", case_order=BOOKS, arm_order=ARMS,
        cap_cpu_s=CAP, native_cap_cpu_s=44.75, workers=1, known_letters=0,
        input_source=dict(protocol=pin(ARCHIVE / "PROTOCOL.json"), cases=pin(ARCHIVE / "STAGE1_INPUTS.json"),
                          outputs=pin(ARCHIVE / "STAGE1_SEAL.json")),
        implementation=pin(ROOT / "scripts/sr2099_power.py"),
        runtime=pin(ROOT / "scripts/sr2099_runtime.py"),
        start="Every arm receives the archived original 24-card scramble and the archived search seed.",
        archived="The archived joint output's second move is used even if it equals truth.",
        prior=f"{SEED}/STAGE1/<book>/<distance>",
        perturbation="One independent seeded walk per requested distance. At each step sample uniformly "
                     "among legal pull-entry transpositions that increase the minimum transposition "
                     "distance from truth by exactly one. Width 4 to 12 inclusive at every step.",
        ranking="True move must tie or beat the lowest S2 across all six arms. Report ties. "
                "Compute Spearman on the five predeclared distances, using average ranks for ties "
                "and zero for a constant score. The archived arm is a separate comparator.",
        pass_rule="At least 5/6 true moves finish at S2=0; at least 4/6 sheets have the true move lowest "
                  "and Spearman >= 0.6; median Spearman across all six is >= 0.6.",
        distance_diagnostic="For each adjacent distance pair report strict S2 increases, ties, decreases "
                            "and median signed increase. Also report whether each wrong distance "
                            "beats, ties or loses to truth. No additional pass criterion.",
    )


def legal_move(packet, pull):
    n = len(pull)
    anchors = {packet["space"], packet["extra"]}
    # The archived first move and sites are legal. With two anchors and two
    # excluded destinations, the 83-site cycle can always complete 27 readers
    # when the second excluded destination is outside the anchors.
    return (4 <= len(model.pull_support(pull)) <= 12
            and pull.index((packet["extra"] - 1) % n) not in anchors)


def perturbed(packet, truth, book, distance):
    rng = Random(model.seed(SEED, "STAGE1", book, distance))
    current = truth[:]
    pairs = list(combinations(range(len(truth)), 2))
    for radius in range(1, distance + 1):
        rng.shuffle(pairs)
        for a, b in pairs:
            trial = current[:]
            trial[a], trial[b] = trial[b], trial[a]
            if legal_move(packet, trial) and sm.move_distance(trial, truth)["edits"] == radius:
                current = trial
                break
        else:
            raise AssertionError(f"No legal outward move at radius {radius} on {book}")
    assert sm.move_distance(current, truth)["edits"] == distance
    return current


def rankdata(values):
    return [(sum(other < value for other in values) + (sum(other == value for other in values) + 1) / 2)
            for value in values]


def summarize(rows):
    detail = {}
    for book, arms in rows.items():
        curve = [arms[arm]["score"] for arm in ARMS[:-1]]
        true_score = curve[0]
        all_scores = [arms[arm]["score"] for arm in ARMS]
        rho = correlation(rankdata(DISTANCES), rankdata(curve)) if len(set(curve)) > 1 else 0.0
        detail[book] = dict(curve=curve, true_rank=1 + sum(score < true_score for score in all_scores),
                            true_ties=sum(score == true_score for score in all_scores) - 1, spearman=rho)
    true_zeros = sum(item["curve"][0] == 0 for item in detail.values())
    true_reads = sum(arms["true"]["read"] for arms in rows.values())
    true_lowest = sum(item["true_rank"] == 1 for item in detail.values())
    qualified = sum(item["true_rank"] == 1 and item["spearman"] >= .6 for item in detail.values())
    middle = median(item["spearman"] for item in detail.values())
    gradients, vs_true = {}, {}
    for i, (a, b) in enumerate(pairwise(DISTANCES)):
        steps = [item["curve"][i + 1] - item["curve"][i] for item in detail.values()]
        gradients[f"{a}->{b}"] = dict(rises=sum(step > 0 for step in steps), ties=steps.count(0),
                                     falls=sum(step < 0 for step in steps), median_delta=median(steps))
        diffs = [item["curve"][i + 1] - item["curve"][0] for item in detail.values()]
        vs_true[b] = dict(true_lower=sum(diff > 0 for diff in diffs), ties=diffs.count(0),
                          true_higher=sum(diff < 0 for diff in diffs))
    return dict(passed=true_zeros >= 5 and qualified >= 4 and middle >= .6,
                true_zeros=true_zeros, true_reads=true_reads, true_lowest=true_lowest, qualified=qualified,
                median_spearman=middle, detail=detail, gradients=gradients, vs_true=vs_true)


def power(end):
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    protocol = read(PROTOCOL)
    for field in ("implementation", "runtime"):
        verify(protocol[field])
    for spec in protocol["input_source"].values():
        verify(spec)
    directory = WORK / "power"
    directory.mkdir(parents=True, exist_ok=True)
    entries, outputs = {}, {}
    for book in BOOKS:
        specs = archive_specs(book)
        packet = pinned_json(specs["packet"])
        sheet = model.load_sheet(ROOT / verify(specs["answer"])["path"])
        truth = sheet["key"]["moves"][sheet["movers"][1]]
        moves = dict(true=truth, archived=pinned_json(specs["chosen"])["chosen"]["pull"])
        moves.update({f"edit{d}": perturbed(packet, truth, book, d) for d in DISTANCES[1:]})
        for move in moves.values():
            assert legal_move(packet, move)
        entries[book] = dict(archives=specs, moves=moves)
    checkpoint("STAGE1_INPUTS", status="SEALED", cases=entries, protocol=pin(PROTOCOL))

    for book, entry in entries.items():
        packet = pinned_json(entry["archives"]["packet"])
        outputs[book] = {}
        for arm in ARMS:
            trial_file = directory / f"{book}-{arm}.json"
            if trial_file.exists():
                for key in ("input", "output", "stderr"):
                    verify(read(trial_file)[key])
            else:
                trial = native_trial(packet, "K", CAP, end, directory, f"{book}-{arm}", pull=entry["moves"][arm])
                write(trial_file, trial)
            outputs[book][arm] = pin(trial_file)
            row = read(trial_file)
            print(book, arm, "S2", row["chosen"]["score"], "CPU", round(row["cpu_s"], 3), flush=True)
    checkpoint("STAGE1_SEAL", status="SEALED", outputs=outputs, inputs=pin(OUT / "STAGE1_INPUTS.json"))

    rows = {}
    for book, entry in entries.items():
        packet = pinned_json(entry["archives"]["packet"])
        sheet = model.load_sheet(ROOT / verify(entry["archives"]["answer"])["path"])
        truth = entry["moves"]["true"]
        rows[book] = {}
        for arm, pull in entry["moves"].items():
            saved = pinned_json(outputs[book][arm])
            grade = model.grade(dict(packet, extra_pull=pull), saved["chosen"], sheet)
            cert = grade.pop("certificate")
            if cert:
                certificate_path = directory / f"{book}-{arm}-certificate.json"
                write(certificate_path, cert)
                grade["certificate"] = pin(certificate_path)
            rows[book][arm] = dict(**grade, **sm.move_distance(pull, truth), cpu_s=saved["cpu_s"],
                                   initial_score=saved["chosen"]["initial"],
                                   kicks=saved["chosen"]["kicks"], native_cap=saved["chosen"]["native_cap"])
    summary = summarize(rows)
    cpu = sum(row["cpu_s"] for arms in rows.values() for row in arms.values())
    checkpoint("STAGE1", status="PASS" if summary["passed"] else "FAIL",
               rows=rows, summary=summary, cpu_s=cpu, seal=pin(OUT / "STAGE1_SEAL.json"))


if __name__ == "__main__":
    import sys

    setup()
    if sys.argv[1:] == ["freeze"]:
        freeze()
    else:
        assert not sys.argv[1:], sys.argv[1:]
        power(begin("STAGE1"))
