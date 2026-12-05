"""Match the training-table budget while holding two-vector menus fixed."""

import argparse
from collections import Counter

from challenge import checked, forecasts, loc, ticket_rows
from diversity import grade_arm
from core import ALPHABET, BULK, DOMAINS, LENGTHS, NOTE, RESULTS, SCRIPTS, TOL, dump, load, pack, phase, pin, unpack, utc
from experiment import read_tales, split_chapters
from interaction import reference_training, training_rows
from orders import indicator_bases
from replay import Literal, naming_menu, sign_test
from score import Tetragrams
from scoring import projections

OUT = BULK / "genre"


def budget(train):
    return sum(max(0, len(piece) - 3) for piece in train)


def forecast_path(ticket):
    return OUT / f"{ticket:02d}.forecast.json.gz"


def score():
    OUT.mkdir(exist_ok=False)
    snap = OUT / "protocol.md"
    snap.write_bytes(NOTE.read_bytes())
    original = unpack(BULK / "primary/train.json.gz")
    chapters, _ = read_tales()
    train = split_chapters(chapters)["train"]
    models = training_rows(original, [part for _, _, part in train])
    if budget(models["grimm"]) < budget(original):
        raise AssertionError("normalized Grimm first third has too few training tetragrams")
    matched = models.get("grimm_budget", models["grimm"])
    assert budget(matched) == budget(original)
    target = OUT / "training.json.gz"
    pack(target, matched)
    dump(OUT / "freeze.json", dict(utc=utc(), protocol=pin(snap), script=pin(SCRIPTS / "genre.py"),
                                   training=pin(target), original=pin(BULK / "primary/train.json.gz"),
                                   two_vector=pin(RESULTS / "challenge.json"), windows=budget(matched)))
    model = Tetragrams(matched, ALPHABET)
    matrix = [[float(v) for v in row] for row in projections()[2]]
    prepared = ticket_rows("prepare")

    def work(ticket, _deadline):
        packets = checked("input", ticket, prepared[ticket]["input"])
        outputs = {d: forecasts(ticket, d, p, model, matrix) for d, p in packets.items()}
        pack(forecast_path(ticket), outputs)
        return dict(forecast=pin(forecast_path(ticket)))

    phase("genre_seal", "challenge_reveal", work)


def audit(digest):
    manifest = BULK / "primary/genre_seal.json"
    assert pin(manifest)["sha256"] == digest
    freeze = load(OUT / "freeze.json")
    assert pin(OUT / "training.json.gz") == freeze["training"]
    trained = unpack(OUT / "training.json.gz")
    reference = reference_training()
    assert trained == reference.get("grimm_budget", reference["grimm"])
    assert budget(trained) == budget(reference["epic"]) == freeze["windows"]
    model = Literal(trained)
    bases, _, _ = indicator_bases(projections((1, 2, 3)))
    prepared = ticket_rows("prepare")
    old_scores = {row["ticket"]: row for row in load(manifest)["tickets"]}

    def work(ticket, _deadline):
        packets = checked("input", ticket, prepared[ticket]["input"])
        stored = forecast_path(ticket)
        assert pin(stored) == old_scores[ticket]["forecast"]
        report = unpack(stored)
        compared, max_error = 0, 0.0
        for domain, packet in packets.items():
            literal = forecasts(ticket, domain, packet, model, bases[2], independent=True)
            for control, values in literal.items():
                for arm, pick in values["picks"].items():
                    sealed = report[domain][control]["picks"][arm]
                    assert pick["calls"] == sealed["calls"] and pick["winners"] == sealed["winners"]
                    assert abs(pick["best"] - sealed["best"]) < TOL
                    for a, b in zip(values["scores"][arm], report[domain][control]["scores"][arm]):
                        compared += len(a)
                        max_error = max(max_error, *(abs(x - y) for x, y in zip(a, b)))
        assert max_error < TOL
        return dict(forecast=pin(stored), comparisons=compared, max_error=max_error)

    phase("genre_audit", "genre_seal", work)


def reveal(digest):
    audit = BULK / "primary/genre_audit.json"
    assert pin(audit)["sha256"] == digest
    review = {row["ticket"]: row for row in load(audit)["tickets"]}
    prepared = ticket_rows("prepare")

    def work(ticket, _deadline):
        prep = prepared[ticket]
        source = checked("input", ticket, prep["input"])
        plant = checked("answer", ticket, prep["answer"])
        path = forecast_path(ticket)
        assert pin(path) == review[ticket]["forecast"]
        outputs = unpack(path)
        ring = plant["ring"]
        domains = {}
        for domain, packet in source.items():
            hidden, maps = naming_menu(packet)
            actual = plant["domains"][domain]
            slot = actual["truth_slot"]
            tokens = bytes.fromhex(packet["vectors"][slot])
            assert tokens.hex() == actual["truth"]
            correct, = (i for i, table in enumerate(maps) if all(ring["lambda_"][s] == n for s, n in table.items()))
            p = packet["donor"]
            held = [i for i in range(sum(LENGTHS)) if not p <= i < p + 32]
            target = bytes(maps[correct][tokens[i]] for i in held)
            withheld = [i for i, pos in enumerate(held) if tokens[pos] in hidden]
            domains[domain] = {control: {arm: grade_arm(p, [slot, correct], target, withheld)
                                        for arm, p in data["picks"].items()} for control, data in outputs[domain].items()}
        return dict(domains=domains)

    phase("genre_reveal", "genre_audit", work)
    rows = load(BULK / "primary/genre_reveal.json")["tickets"]
    audited = [row for row in rows if row["status"] == "complete"]
    old = ticket_rows("reveal")
    sections = {}
    for domain in DOMAINS:
        section = {}
        for control in ("main", "wrong_chart", "wrong_order"):
            arms = {}
            for arm in ("full", "pairwise"):
                replayed = [row["domains"][domain][control][arm] for row in audited]
                paired = [old[row["ticket"]]["domains"][domain]["grades"][control][arm] for row in audited]
                add = lambda values: sum((Counter({k: int(v) for k, v in entry.items()}) for entry in values), Counter())
                arms[arm] = dict(grimm=add(replayed), kalevala=add(paired),
                                 exact_tail=sign_test([int(a["exact_joint"]) - int(b["exact_joint"])
                                                       for a, b in zip(replayed, paired)]))
            section[control] = arms
        sections[domain] = section
    dump(RESULTS / "genre.json", dict(completed=len(audited), domains=sections, tickets=rows, freeze=load(OUT / "freeze.json"),
                                     manifests=[pin(BULK / f"primary/genre_{name}.json") for name in ("seal", "audit", "reveal")]))
    print("MATCHED TRAINING", len(audited), "complete pairs", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("score", "audit", "reveal"))
    parser.add_argument("digest", nargs="?")
    args = parser.parse_args()
    action = {"score": score, "audit": audit, "reveal": reveal}[args.step]
    action(args.digest) if args.step != "score" else action()
