"""Run the threshold power pilot on opened and fresh development practice data."""

import sys
from math import inf

from fm1577_common import read, write
from ore1638_checks import legal_witness
from ore1638_run import expand
from s770_1650_panel import grade, shuffle_body
from sr1652_inputs import DEVELOPMENT, earlier_sources, pack_trial
from sr1652_panel import constraints, exact_in_pool, old_inputs, pool, prefix, refs_for, summary
from sr1652_rule import MIN_DEVELOPMENT_GAP, REFERENCE_LIFT, select
from sr1652_runtime import OLD, OUT, RULE, WORK, checked, stage

NEW_NULLS_PER_PANEL = 4
OPENED = ("en0", "fi0", "en1", "fi1", "en-shuffle", "fi-shuffle", "opened-en0")


def opened_case(label):
    if label == "opened-en0":
        old = read(OLD / "OPENED.json")
        packet = read(checked(old["copies"]["full"]))
        witness = read(checked(old["copied_key"]))
        return packet, expand(witness["key"], 29), None
    packet, key = old_inputs(label)
    answer = read(checked(read(OLD / "FRESH_INPUTS.json")[label]["answer"])) if "shuffle" not in label else None
    return packet, key, answer


def select_panel(results, roles, cutoff):
    choices = {}
    for role, result in results.items():
        peers = [other for other in roles if other != role][:2 if role == "query" else 1]
        choices[role] = (*select(result, refs_for(results, peers), RULE, cutoff), peers)
    return choices


def development():
    with stage("Stage 2 source disjointness and fresh development round trips"):
        fresh = pack_trial(DEVELOPMENT, earlier_sources(),
                           {"dev-en0": 1652140, "dev-fi0": 1652141},
                           ("DEV_SOURCES.json", "DEV_INPUTS.json"))

    labels = [*OPENED, *(item[0] for item in DEVELOPMENT), "dev-en0-shuffle", "dev-fi0-shuffle"]
    cases, skipped = {}, {}
    for i, label in enumerate(labels):
        with stage(f"Stage 2 {label}"):
            is_opened = label in OPENED
            language = label[:2] if is_opened and label != "opened-en0" else (
                "en" if label == "opened-en0" else fresh[label]["language"])
            if is_opened:
                packet, key, answer = opened_case(label)
            else:
                spec = fresh[label]
                packet = read(checked(spec["packet"]))
                result, key = prefix(label, packet)
                if key is None:
                    skipped[label] = result
                    continue
                answer = read(checked(spec["answer"])) if "answer" in spec else None
            fixed, weak, means = constraints(packet, key, language)
            previous = (WORK / "tmp" / f"replay-{label}-panel.json")
            historical = read(previous)["results"] if previous.exists() else {}
            results = {"query": historical.get("query") or
                       pool(label + "-query", packet, key, fixed, weak, language)}
            roles = list(historical)[1:]
            results.update({role: historical[role] for role in roles})
            targets = {role: shuffle_body(packet, weak, seed)[0] for role, seed in (
                (role, read(previous)["shuffles"][role]["seed"]) for role in roles)}
            new = []
            shuffle_evidence = {}
            for j in range(NEW_NULLS_PER_PANEL):
                role = f"new{j}"
                seed = 16523000 + 10*i + j
                targets[role], shuffle_evidence[role] = shuffle_body(packet, weak, seed)
                results[role] = pool(f"{label}-{role}", targets[role], key, fixed, weak, language)
                new.append(role)
            cases[label] = dict(packet=packet, targets=targets, answer=answer, results=results,
                                roles=new + roles, generated=new)
            write(OUT / f"DEV_PANEL_{label}.json", dict(
                weak_body=weak+1, direct_suffix_scores=means, shuffle_evidence=shuffle_evidence,
                pools={role: summary(result) for role, result in results.items()}))

    evaluate(cases, skipped)


def evaluate(cases, skipped):
    with stage("Stage 2 development power and null separation"):
        positives, negatives, null_reports, false_singletons = [], [], {}, []
        for label, case in cases.items():
            results, answer = case["results"], case["answer"]
            for role, result in results.items():
                if result["status"] != "COMPLETE":
                    continue
                is_null = role != "query" or label.endswith("-shuffle")
                tag = f"{label}/{role}"
                absolute = result["absolute"]
                if is_null:
                    if absolute["best_score"] is not None:
                        negatives.append((absolute["best_score"], tag))
                    null_reports[tag] = result["sweep"]["distinct_texts"]
                elif answer is not None and result["sweep"]["distinct_texts"] == 1:
                    candidate = absolute["eligible"]
                    if exact_in_pool(result, answer["plaintext"]):
                        positives.append((candidate["score"], tag, candidate["lift"]))
                    else:
                        negatives.append((candidate["score"], tag))
                        false_singletons.append(tag)
        true_floor = min((score for score, _, _ in positives), default=inf)
        null_ceiling = max((score for score, _ in negatives), default=-inf)
        gap = true_floor-null_ceiling
        cutoff = (true_floor+null_ceiling)/2 if positives and negatives else None
        decisions, picks, misses = {}, [], []
        true_tags = {tag for _, tag, _ in positives}
        newly_completed = sum(case["results"][role]["status"] == "COMPLETE"
                              for case in cases.values() for role in case["generated"])
        incomplete = [f"{label}/{role}" for label, case in cases.items()
                      for role, result in case["results"].items() if result["status"] != "COMPLETE"]
        if cutoff is not None:
            for label, case in cases.items():
                choices = select_panel(case["results"], case["roles"], cutoff)
                decisions[label] = {}
                for role, (selected, reason, branch, references) in choices.items():
                    tag = f"{label}/{role}"
                    target = case["targets"].get(role, case["packet"])
                    if selected:
                        assert legal_witness(target, selected) == 9
                    if selected and (tag in null_reports or tag in false_singletons):
                        picks.append(tag)
                    if not selected and tag in true_tags:
                        misses.append(tag)
                    answer = case["answer"] if role == "query" else None
                    decisions[label][role] = dict(picked=bool(selected), reason=reason, branch=branch,
                                                  references=references, grade=grade(target, answer, selected)
                                                  if answer is not None else None)
        passed = (cutoff is not None and gap >= MIN_DEVELOPMENT_GAP and not picks and not misses
                  and newly_completed >= 40 and not incomplete and not skipped
                  and all(lift >= REFERENCE_LIFT for _, _, lift in positives))
        write(OUT / "DEVELOPMENT.json", dict(
            passed=passed, true_singletons=sorted(positives), null_maxima=sorted(negatives, reverse=True),
            min_true_score=true_floor if positives else None, max_control_score=null_ceiling if negatives else None,
            separation_bits=gap if cutoff is not None else None, threshold=cutoff,
            half_gap_bits=gap/2 if cutoff is not None else None, required_gap=MIN_DEVELOPMENT_GAP,
            false_singletons=false_singletons, completed_new_matched_nulls=newly_completed,
            all_completed_matched_nulls=sum(not tag.endswith("/query") for tag in null_reports),
            null_pool_sizes=null_reports, control_picks=picks, missed_true_singletons=misses,
            decisions=decisions, skipped_prefixes=skipped, incomplete_pools=incomplete))
        print("Development pilot:", "PASS" if passed else "STOP", "separation", gap, flush=True)


def repair():
    """Complete only the timed-out pools using the independently replayed codec."""
    first_path = OUT / "DEVELOPMENT.json"
    first = read(first_path)
    incomplete = set(first["incomplete_pools"])
    assert incomplete and (OUT / "POOL_PARITY.json").exists()
    assert not (OUT / "DEV_FIRST_PASS.json").exists()
    (OUT / "DEV_FIRST_PASS.json").write_bytes(first_path.read_bytes())
    fresh = read(OUT / "DEV_INPUTS.json")
    cases = {}
    for label in [*OPENED, *(item[0] for item in DEVELOPMENT), "dev-en0-shuffle", "dev-fi0-shuffle"]:
        if label in first["skipped_prefixes"]:
            continue
        path = OUT / f"DEV_PANEL_{label}.json"
        record = read(path)
        if label in OPENED:
            packet, _, answer = opened_case(label)
        else:
            spec = fresh[label]
            packet = read(checked(spec["packet"]))
            answer = read(checked(spec["answer"])) if "answer" in spec else None
        results, targets = {}, {}
        for role, receipt in record["pools"].items():
            request_path = checked(receipt["request"])
            req = read(request_path)
            targets[role] = req["packet"]
            if f"{label}/{role}" in incomplete:
                with stage(f"Stage 2 replay capped pool {label}/{role}"):
                    retry = pool(f"{label}-{role}-retry", req["packet"], req["key"],
                                 req["fixed"], req["weak"], req["language"])
                    assert retry["request"]["sha256"] == receipt["request"]["sha256"]
                    results[role] = retry
            else:
                original = request_path.with_name(request_path.name.replace("-input.json", "-output.json"))
                results[role] = read(original) | {k: receipt[k] for k in ("request", "run", "status")}
                assert summary(results[role]) == receipt
        new = [role for role in results if role.startswith("new")]
        old = [role for role in results if role.startswith("null")]
        cases[label] = dict(packet=packet, targets=targets, answer=answer, results=results,
                            roles=new+old, generated=new)
        write(path, record | dict(pools={role: summary(result) for role, result in results.items()}))
    evaluate(cases, first["skipped_prefixes"])


if __name__ == "__main__":
    assert read(OUT / "CHECKS.json")["status"] == "PASS"
    if sys.argv[1:] == ["repair"]:
        repair()
    else:
        assert not sys.argv[1:]
        development()
