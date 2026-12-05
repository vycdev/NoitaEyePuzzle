"""Fresh, larger packets and fixed train/test exposure menus for W409."""

import argparse
from bisect import bisect_right
import hashlib
from itertools import accumulate
import json
from pathlib import Path
import random


ROOT = Path(__file__).resolve().parents[3]
BULK = ROOT / "generated/work_W409"
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113, 98, 102, 117, 101, 136, 123)
ARMS = ("edge", "interior", "shuffled", "natural")
SPLITS = ((6, 1), (6, 3), (6, 6), (6, 9), (3, 6), (4, 5))
STAGE = "power"
HEADER = "### Follow-up 1 — Separate held-out exposure from learning the inventory"


def rng(*parts):
    return random.Random(":".join(str(item) for item in (20261203409, STAGE) + parts))


def read(name):
    return json.loads((BULK / f"{name}.json").read_bytes())


def hash_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(name, value):
    path = BULK / f"{name}.json"
    assert not path.exists(), path
    path.write_text(json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    return hash_file(path)


def protocol_hash(header):
    text = (ROOT / "notes/work/WORK_W409.md").read_text(encoding="utf-8")
    section = text.split(header + "\n")[1].split("\n### ")[0].split("\n## ")[0]
    assert "Fixed at " in section
    return hashlib.sha256(section.encode()).hexdigest()


def plan_body(envelope, edition, packet, body, dose, width, inventory, naming, draw=rng):
    from generate import compress, eligible_sites, interior_plan, make_plan, shuffle_positions, transmit

    sites = eligible_sites(envelope, inventory)
    draw("sites", edition, packet, body).shuffle(sites)
    passage, count, edits = make_plan(envelope, width, dose, dict.fromkeys(sites))
    interior = interior_plan(passage, edits, draw("interior", edition, packet, dose, body))
    edge = compress(passage, edits)
    shuffled, permutation = shuffle_positions(edge, draw("shuffle", edition, packet, dose, body))
    cut = bisect_right(list(accumulate(map(len, envelope))), width)
    bodies = {key: transmit(words, naming) for key, words in zip(ARMS, (
        edge, compress(passage, interior), shuffled, envelope[:cut]))}
    truth = {"words": len(passage), "eligible": count, "edge": edits, "interior": interior, "shuffle": permutation}
    return bodies, truth


def build():
    from generate import DOSES, EDITIONS, codebook, inventory, load_words, named_map, sample_envelopes

    freeze = protocol_hash(HEADER)
    primary_answers = read("primary_answers")["editions"]
    bank, answers = [], {}
    for edition in EDITIONS:
        previous = [root for row in primary_answers[edition]["packets"] for root in row["roots"]]
        words, digest = load_words(edition)
        roots = sample_envelopes(words, rng("roots", edition), 16 * len(LENGTHS), previous)
        units = inventory(words)
        code = codebook(units)
        record = {"sha256": digest, "inventory": units, "packets": []}
        answers[edition] = record
        for packet in range(16):
            anchors = roots[packet * len(LENGTHS):(packet + 1) * len(LENGTHS)]
            naming = named_map(words, code, rng("naming", edition, packet))
            truth = {"roots": anchors, "naming": naming, "doses": {}}
            record["packets"].append(truth)
            for dose in DOSES:
                arms = {arm: [] for arm in ARMS}
                truth["doses"][dose] = []
                for body, (nominal, (runo, lo, hi)) in enumerate(zip(LENGTHS, anchors)):
                    frames, item = plan_body(words[runo][lo:hi], edition, packet, body, dose, nominal, code, naming)
                    truth["doses"][dose].append(item)
                    for arm, frame in frames.items():
                        arms[arm].append(frame)
                bank.extend(((edition, packet, dose, arm), arms[arm]) for arm in ARMS)
    rng("tickets").shuffle(bank)
    views, lookup = {}, {}
    for index, (conditions, bodies) in enumerate(bank):
        ticket = f"t{index:03d}"
        views[ticket] = bodies
        lookup[ticket] = conditions
    save("power_views", views)
    save("power_answers", {"editions": answers, "lookup": lookup, "protocol_sha256": freeze})
    print(f"wrote {len(views)} opaque power tickets")


def decide(bodies, train_count, test_count):
    from score import holdout, train_rank, unpack

    training = unpack(bodies[:train_count])
    testing = unpack(bodies[train_count:train_count + test_count])
    return [holdout(testing, side, train_rank(training, side)) for side in range(2)]


def run():
    views = read("power_views")
    scores = {ticket: [decide(bodies, train, test) for train, test in SPLITS] for ticket, bodies in views.items()}
    checksum = save("power_scores", scores)
    save("power_seal", {"views_sha256": hash_file(BULK / "power_views.json"), "scores_sha256": checksum,
                        "score_sha256": hash_file(Path(__file__).with_name("score.py")),
                        "power_sha256": hash_file(Path(__file__)), "tickets": len(scores)})
    print(f"sealed {len(scores)} predictions over {len(SPLITS)} splits: {checksum}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("build", "score"))
    command = parser.parse_args().stage
    (build if command == "build" else run)()
