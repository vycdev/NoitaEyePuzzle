"""Write-once freeze, isolated evaluator, and seal-gated answer reveal."""

import argparse
import os
import secrets
import sys
import time

import audit
from common import (
    BULK, HERE, NOTE, OUT, ROOT, ROOT_SEED, Starts, check_plant, checked_books,
    forward, model, plant, rng_for, samples,
)
import factor

FREEZE = OUT / "freeze.json"
PROTOCOL = OUT / "protocol.md"
CHALLENGE = BULK / "challenge.json"
SOLVED = BULK / "solved.json"
JUDGMENTS = BULK / "judgments.json"
SEAL = OUT / "seal.json"
REVEAL = BULK / "reveal.json"
GRADE = OUT / "evaluation.json"
CODES = (
    "scripts/work/W372/model.py", "scripts/work/W372/samples.py",
    "scripts/work/W372/selector.py", "scripts/work/W372/replay.py",
    "scripts/work/W060/solver.py", "scripts/work/W214/core.py",
    "scripts/work/W214/source.py", "scripts/lag4_isomorph_precision.py",
    "scripts/class_xgak.py",
)
W397_CODES = ("common.py", "factor.py", "audit.py", "gate.py", "preflight.py", "rehearse.py")


def settings():
    return {
        "base_key_count": len(model.BASE_KEYS), "base_keys_sha256": model.digest(model.dumps(model.BASE_KEYS)),
        "size": len(model.ALPHABET), "alphabet": model.ALPHABET, "radix": model.RADIX,
        "head": model.HEAD, "nominal_joint_keys": len(model.BASE_KEYS) * len(model.ALPHABET)**9,
        "lengths": list(model.LENGTHS), "terms": model.TERMS,
        "source_min_distinct_heads": 3, "minimum_correct": model.MIN_CORRECT,
        "fresh_bands": list(map(list, model.FRESH)), "train_band": list(model.TRAIN),
        "prefix": model.PREFIX, "mutable": model.MUTABLE, "nulls_per_plant": 2,
        "packet_draws": model.PACKET_DRAWS, "start_draws": model.START_DRAWS,
        "ticket_cpu_seconds": model.CPU_LIMIT, "root_seed": ROOT_SEED,
        "precision": "exact integer rational conditional-probability products",
        "report_precision": "binary64 math.log, pooled math.fsum / 1000",
        "python": sys.version.split()[0],
    }


def freeze():
    _, counts = checked_books()
    counted = model.digest(model.dumps(counts))
    preflight = model.read(OUT / "preflight.json")
    assert preflight["status"] == "pass" and preflight["training_counts_sha256"] == counted
    assert len(preflight["development"]) == 4 and preflight["bad_selection_rejected"]
    notes = NOTE.read_text().split("## Test as fixed before running\n\n", 1)[1]
    primary = notes.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0].rstrip()
    with PROTOCOL.open("x", encoding="utf-8") as file:
        file.write(primary + "\n")
    pinned = [ROOT / path for path in CODES] + [HERE / name for name in W397_CODES]
    pinned += [*model.SOURCES.values(), PROTOCOL, OUT / "preflight.json",
               OUT / "rehearsal.json"]
    model.write(FREEZE, {"utc": model.utc(), "settings": settings(), "training_counts_sha256": counted,
                         "pins": {str(path.relative_to(ROOT)): model.pin(path) for path in pinned}})


def checked_freeze():
    freeze_data = model.read(FREEZE)
    assert freeze_data["settings"] == settings()
    assert all(model.pin(ROOT / path) == pin for path, pin in freeze_data["pins"].items())
    return freeze_data


def twins(parent, seed, prefix=model.PREFIX, count=2):
    samplers = [samples.EulerSampler(body[prefix:]) for body in parent]
    mutable = sum(len(body) - prefix - 2 for body in parent)
    accepted = []
    for arm in range(1, count + 1):
        rng = rng_for(*seed, "Euler", prefix, arm)
        for proposal in range(1, model.PACKET_DRAWS + 1):
            wire = [body[:prefix] + sampler.draw(rng) for body, sampler in zip(parent, samplers)]
            if 4 * model.hamming(parent, wire) >= mutable and wire != parent:
                if all(wire != row["wire"] for row in accepted):
                    accepted.append({"wire": wire, "proposal": proposal})
                    break
        else:
            accepted.append({"wire": None, "error": "Euler distance or distinctness cap"})
    return accepted


def assemble(books, counts, salt, frozen_sha, bands=model.FRESH, stage="fresh"):
    opaque = [f"P{i:02d}" for i in range(1, 13)]
    rng_for(stage, salt, "ticket-order").shuffle(opaque)
    ids = iter(opaque)
    hidden = {}
    packets = {}
    for language in model.PALETTES:
        for i, band in enumerate(bands, 1):
            seed = (stage, salt, language, i)
            parent_id = next(ids)
            try:
                parent = plant(Starts(books[language], band), seed)
            except samples.Exhausted as error:
                parent = {"wire": None, "error": str(error)}
            hidden[parent_id] = {"kind": "plant", "language": language, "stratum": i, **parent}
            packets[parent_id] = parent["wire"]
            controls = ([{"wire": None, "error": "Plant missing"}] * 2 if parent["wire"] is None
                        else twins(parent["wire"], seed))
            for arm, control in enumerate(controls, 1):
                ticket = next(ids)
                hidden[ticket] = {"kind": f"Euler-{arm}", "plant": parent_id, **control}
                packets[ticket] = control["wire"]
    answer = {"salt": salt, "tickets": hidden}
    challenge = {"freeze_sha256": frozen_sha, "packets": packets, "counts": counts,
                 "answer_sha256": model.digest(model.dumps(answer))}
    return challenge, answer


def check_challenge():
    pinned = checked_freeze()
    data = model.read(CHALLENGE)
    assert set(data) == {"freeze_sha256", "packets", "counts", "answer_sha256"}
    assert data["freeze_sha256"] == model.pin(FREEZE)["sha256"]
    assert model.digest(model.dumps(data["counts"])) == pinned["training_counts_sha256"]
    assert len(data["packets"]) == 12
    return data


def solve_for(challenge, cpu_limit=model.CPU_LIMIT):
    return {ticket: factor.solve(wire, challenge["counts"], cpu_limit) if wire is not None
            else {"decision": "missing", "offer": None, "searched": 0, "cpu_seconds": 0}
            for ticket, wire in sorted(challenge["packets"].items())}


def review():
    for ticket, row in sorted(model.read(SOLVED).items()):
        print(f'{ticket} {row["decision"]} ({row.get("classes", 0)} legal texts)')
        if row["offer"] is not None:
            for name, body in zip(model.BODY_NAMES, row["offer"]["text"]):
                print(f"{name} {model.normalized(body)}")


def check_records(challenge, solved, judgments):
    assert set(challenge["packets"]) == set(solved) == set(judgments)
    for ticket, row in solved.items():
        review = judgments[ticket]
        assert type(review["readable"]) is bool
        assert type(review["observation"]) is str and review["observation"].strip()
        n = len(model.LENGTHS) if row["offer"] is not None else 0
        assert review["bodies_read"] == n
        if n == 0:
            assert not review["readable"]


def seal():
    challenge = check_challenge()
    check_records(challenge, model.read(SOLVED), model.read(JUDGMENTS))
    pending = BULK / "seal_pending.json"
    assert not REVEAL.exists()
    model.write(pending, {"utc": model.utc(), "answer_sha256": challenge["answer_sha256"],
                          "files": {p.name: model.pin(p) for p in (FREEZE, CHALLENGE, SOLVED, JUDGMENTS)}})
    os.link(pending, SEAL)


def checked_seal(challenge):
    seal_data = model.read(SEAL)
    assert seal_data["answer_sha256"] == challenge["answer_sha256"]
    assert seal_data["files"] == {p.name: model.pin(p) for p in (FREEZE, CHALLENGE, SOLVED, JUDGMENTS)}
    solved, judgments = model.read(SOLVED), model.read(JUDGMENTS)
    check_records(challenge, solved, judgments)
    return solved, judgments


def evaluate(challenge, answer, solved, judgments, books, bands=model.FRESH):
    started = time.process_time()
    assert model.digest(model.dumps(answer)) == challenge["answer_sha256"]
    assert challenge["counts"] == audit.replay.recount(books)
    hidden = answer["tickets"]
    assert set(hidden) == set(challenge["packets"])
    check_records(challenge, solved, judgments)
    assert sorted((row["language"], row["stratum"]) for row in hidden.values() if row["kind"] == "plant") == [
        (language, band) for language in sorted(model.PALETTES) for band in (1, 2)
    ]
    used = {language: [] for language in model.PALETTES}
    results = {}
    for ticket, target in sorted(hidden.items()):
        wire = challenge["packets"][ticket]
        assert wire == target["wire"]
        row = solved[ticket]
        stat = {"kind": target["kind"], "decision": row["decision"], "searched": row["searched"],
                "cpu_seconds": row["cpu_seconds"], "success": False,
                "readable": judgments[ticket]["readable"], "bodies_read": judgments[ticket]["bodies_read"],
                "observation": judgments[ticket]["observation"]}
        results[ticket] = stat
        if wire is None or row["decision"] == "cap":
            if wire is None:
                assert row["decision"] == "missing"
                stat["error"] = target["error"]
            continue
        rows = audit.check(wire, row, challenge["counts"])
        stat.update(legal_keys=row["keys"], legal_bases=row["legal_bases"], distinct_texts=row["classes"],
                    proposal=target["proposal"], census_sha256=row["census_sha256"])
        offer = row["offer"]
        if offer is not None:
            stat.update(selected_key=offer["key"], scores=offer["scores"], selected_language=offer["language"])
        if target["kind"] == "plant":
            language = target["language"]
            assert target["band"] == list(bands[target["stratum"] - 1])
            check_plant(target, books[language], language, used[language])
            distinct_heads = len(set(target["key"][3:]))
            pools = dict(rows)[tuple(target["key"][:3])]
            assert all(bytes(body) in pool for body, pool in zip(target["plain"], pools))
            stat.update(planted_key=target["key"], windows=target["windows"], runos=target["band"],
                        distinct_heads=distinct_heads, source_language=language,
                        later_66=sum(body[1:].count(66) for body in wire))
            if offer is not None:
                forward(wire, offer["text"], offer["key"])
                differences = [[name, i, old, new]
                               for name, p, q in zip(model.BODY_NAMES, target["plain"], offer["text"])
                               for i, (old, new) in enumerate(zip(p, q)) if old != new]
                correct = model.CELLS - len(differences)
                stat.update(correct=correct, exact=not differences, residual_differences=differences,
                            reencrypted_bodies=len(model.LENGTHS))
                stat["success"] = correct >= model.MIN_CORRECT and (row["classes"] > 1 or not differences)
        else:
            parent = hidden[target["plant"]]["wire"]
            siblings = [other["wire"] for other_id, other in hidden.items()
                        if other_id != ticket and other.get("plant") == target["plant"]]
            assert len(siblings) == 1 and wire not in siblings
            stat["distance_from_plant"] = samples.check_null(parent, wire)
            stat["parent"] = target["plant"]
    plants = [row for row in results.values() if row["kind"] == "plant"]
    controls = [row for row in results.values() if row["kind"] != "plant"]
    assert len(plants) == 4 and len(controls) == 8
    complete = all(row["decision"] not in ("missing", "cap") for row in results.values())
    successful = sum(row["success"] for row in plants)
    readable = sum(row["readable"] for row in controls)
    return {"status": "passed" if complete and successful >= 3 and readable == 0 else "failed",
            "complete": complete, "successful_plants": successful, "readable_nulls": readable,
            "exact_plants": sum(row.get("exact", False) for row in plants),
            "selector_cpu_seconds": sum(row["cpu_seconds"] for row in results.values()),
            "independent_cpu_seconds": time.process_time() - started, "trials": results}


def holdout():
    frozen = checked_freeze()
    assert not SEAL.exists() and not REVEAL.exists() and not CHALLENGE.exists()
    books, counts = checked_books()
    assert model.digest(model.dumps(counts)) == frozen["training_counts_sha256"]
    challenge, answer = assemble(books, counts, secrets.token_hex(32), model.pin(FREEZE)["sha256"])
    model.write(CHALLENGE, challenge)
    print(f"{model.utc()} Opaque challenge published. Waiting for the selection seal.", flush=True)
    end = time.monotonic() + 1800
    while not SEAL.is_file():
        if time.monotonic() >= end:
            raise TimeoutError("Seal wait expired without disclosure")
        time.sleep(0.5)
    solved, judgments = checked_seal(challenge)
    model.write(REVEAL, answer)
    grade = evaluate(challenge, answer, solved, judgments, books)
    model.write(GRADE, {"utc": model.utc(), "salt": answer["salt"], **grade})
    print(f"{model.utc()} Completed synthetic grade: {grade['status']}.", flush=True)


def verify():
    challenge = check_challenge()
    solved, judgments = checked_seal(challenge)
    answer = model.read(REVEAL)
    books, counts = checked_books()
    generated, regenerated_answer = assemble(books, counts, answer["salt"], model.pin(FREEZE)["sha256"])
    assert generated == challenge and regenerated_answer == answer
    grade = evaluate(generated, regenerated_answer, solved, judgments, books)
    reported = model.read(GRADE)
    assert all(reported[name] == value for name, value in grade.items()
               if name != "independent_cpu_seconds")
    model.write(OUT / "replay.json", {"utc": model.utc(), "tickets": len(solved),
                                     "pins": {p.name: model.pin(p) for p in (CHALLENGE, SOLVED, JUDGMENTS,
                                                                           REVEAL, SEAL, GRADE)}})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = {"freeze": freeze, "holdout": holdout,
                "solve": lambda: model.write(SOLVED, solve_for(check_challenge())),
                "review": review, "seal": seal, "verify": verify}
    parser.add_argument("command", choices=commands)
    commands[parser.parse_args().command]()


if __name__ == "__main__":
    main()
