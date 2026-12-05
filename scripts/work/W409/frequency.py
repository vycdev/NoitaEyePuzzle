"""Order-free role allocation for the frequency-only comparator."""

import argparse
from collections import Counter, defaultdict
from itertools import product
import hashlib
import json
from pathlib import Path
from time import perf_counter

from audit import actual_score, seeded, word_slices
from power import BULK, hash_file, protocol_hash, read, save
from power_audit import checksums
from score import holdout, unpack


OUT = BULK.parents[1] / "results/work/W409"
STAGE = "frequency"
HEADER = "### Follow-up 12 — Give the frequency comparator separate role lists"
DRAWS = 32
COHORTS = ("primary", "power", "twins")


def build():
    frozen = protocol_hash(HEADER)
    views, names = {}, {}
    for cohort in COHORTS:
        selection = read(f"{cohort}_answers")["lookup"]
        data = read(f"{cohort}_views")
        for ticket, profile in selection.items():
            if cohort == "power" and profile[2] != 50:
                continue
            key = f"{cohort}.{ticket}"
            views[key] = data[ticket][:(9 if cohort == "primary" else 12)]
            names[key] = profile
    save(f"{STAGE}_views", views)
    save(f"{STAGE}_answers", {"lookup": names, "protocol_sha256": frozen})


def order(freq, cohort, draw, alternate=False):
    candidates = sorted(freq)
    key = ",".join(f"{label}={freq[label]}" for label in candidates)
    rng = seeded(STAGE, "ties", cohort, key, draw)
    if not alternate:
        rng.shuffle(candidates)
        candidates.sort(key=freq.__getitem__)
        return candidates[:16]
    indices = list(range(len(candidates)))
    rng.shuffle(indices)
    buckets = defaultdict(list)
    for pos in indices:
        label = candidates[pos]
        buckets[freq[label]].append(label)
    return [label for count in sorted(buckets) for label in buckets[count]][:16]


def predict(tape, cohort, alternate=False):
    if alternate:
        frequency = Counter(label for body in tape[:6] for word in word_slices(body) for label in word)
        unseen = [word for body in tape[6:] for word in word_slices(body)]
    else:
        frequency = Counter(label for values, _ in tape[:6] for label in values)
        unseen = unpack(tape[6:])
    results = []
    digest = hashlib.sha256()
    ranks_digest = hashlib.sha256()
    for draw in range(DRAWS):
        ranked = order(frequency, cohort, draw, alternate)
        groups = [ranked[:8], ranked[8:]]
        ranks_digest.update(bytes(ranked))
        combinations = [groups, groups[::-1]]
        options = []
        for ranks in combinations:
            if alternate:
                calls = [actual_score(unseen, rank, first) for first, rank in zip((True, False), ranks)]
            else:
                calls = [holdout(unseen, i, rank) for i, rank in enumerate(ranks)]
            for call in calls:
                call["hits"] = {str(label): n for label, n in call["hits"].items()}
            options.append(calls)
            digest.update((json.dumps(calls, sort_keys=True, separators=(",", ":")) + "\n").encode())
        results.append(options)
    return results, digest.hexdigest(), ranks_digest.hexdigest()


def score():
    start = perf_counter()
    out = {}
    for key, frames in read(f"{STAGE}_views").items():
        rows, seal, rank_seal = predict(frames, key.split(".")[0])
        out[key] = {"grid": seal, "ranks": rank_seal, "joint": [sum(all(side["call"] for side in row[i]) for row in rows) for i in range(2)]}
    checksum = save(f"{STAGE}_scores", out)
    save(f"{STAGE}_seal", {"views_sha256": hash_file(BULK / f"{STAGE}_views.json"), "scores_sha256": checksum,
                           "score_sha256": hash_file(Path(__file__).with_name("score.py")),
                           f"{STAGE}_sha256": hash_file(Path(__file__)), "tickets": len(out), "seconds": perf_counter() - start})
    print(f"sealed {len(out)} frequency comparator tickets")


def audit():
    start = perf_counter()
    seal = checksums(STAGE, Path(__file__).name)
    replies, views, names = (read(f"{STAGE}_{kind}") for kind in ("scores", "views", "answers"))
    assert protocol_hash(HEADER) == names["protocol_sha256"]
    truth = {cohort: read(f"{cohort}_answers") for cohort in COHORTS}
    orig_views = {cohort: read(f"{cohort}_views") for cohort in COHORTS}
    by_condition = {}
    records = []
    for key, profile in names["lookup"].items():
        cohort, ticket = key.split(".")
        edition, packet = profile[:2]
        dose, arm = (50, profile[2]) if cohort == "twins" else profile[2:]
        by_condition[cohort, edition, packet, dose, arm] = key
        assert profile == truth[cohort]["lookup"][ticket]
        assert views[key] == orig_views[cohort][ticket][:(9 if cohort == "primary" else 12)]
        if cohort == "twins":
            mapping = truth[cohort]["packets"][f"{edition}-{packet}"]["labels"]
        else:
            mapping = truth[cohort]["editions"][edition]["packets"][packet]["naming"]
        role_labels = [{str(label) for tag, label in mapping.items() if len(tag) > 1 and tag[0] == side} for side in "PS"]
        data, digest, rank_seal = predict(views[key], cohort, alternate=True)
        assert (digest, rank_seal) == (replies[key]["grid"], replies[key]["ranks"])
        joint = [0, 0]
        supported = [0, 0]
        for grid in data:
            for setting, sides in enumerate(grid):
                yes = all(side["call"] for side in sides)
                joint[setting] += yes
                supported[setting] += yes and all(labels.intersection(side["hits"]) for labels, side in zip(role_labels, sides))
        assert joint == replies[key]["joint"]
        records.append({"cohort": cohort, "edition": edition, "packet": packet, "dose": dose, "arm": arm,
                        "joint_by_orientation": joint, "supported_by_orientation": supported})
    matched = 0
    for (cohort, edition, packet, dose, arm), key in by_condition.items():
        if arm == "edge":
            peer = by_condition[cohort, edition, packet, dose, "shuffled"]
            assert replies[key]["ranks"] == replies[peer]["ranks"]
            matched += 1
    groups = sorted({(row["cohort"], row["edition"], row["dose"], row["arm"]) for row in records})
    summary = []
    for cohort, edition, dose, arm in groups:
        rows = [row for row in records if (row["cohort"], row["edition"], row["dose"], row["arm"]) == (cohort, edition, dose, arm)]
        counts = {"cohort": cohort, "edition": edition, "dose": dose, "arm": arm, "tickets": len(rows),
                  "allocations_per_orientation": len(rows) * DRAWS,
                  "joint_allocations": [sum(row["joint_by_orientation"][i] for row in rows) for i in range(2)],
                  "supported_allocations": [sum(row["supported_by_orientation"][i] for row in rows) for i in range(2)],
                  "any_joint": sum(any(row["joint_by_orientation"]) for row in rows),
                  "any_supported": sum(any(row["supported_by_orientation"]) for row in rows)}
        summary.append(counts)
        print(counts)
    result = {"seal": seal, "protocol_sha256": names["protocol_sha256"], "answers_sha256": hash_file(BULK / f"{STAGE}_answers.json"),
              "audited_tickets": len(records), "audited_settings": len(records) * 2 * DRAWS,
              "matched_ranks": matched, "audit_seconds": perf_counter() - start, "summary": summary, "rows": records}
    (OUT / "frequency.json").write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    argv = argparse.ArgumentParser(description=__doc__)
    argv.add_argument("stage", choices=("build", "score", "audit"))
    {"build": build, "score": score, "audit": audit}[argv.parse_args().stage]()
