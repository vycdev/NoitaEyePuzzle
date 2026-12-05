"""Measure and score nested donor-distinguishable menus on the two-vector cohort."""

import argparse
from collections import Counter
import itertools

from challenge import STARTS, checked, enumerate_readers, forecasts, loc as challenge_file, ticket_rows
from diversity import grade_arm
from core import (
    ALPHABET, BULK, DOMAINS, LENGTHS, NOTE, RESULTS, SCRIPTS, TOL, cpu, dump, load, pack, phase,
    pin, signature, stream, unpack, utc,
)
from explain import gauge_catalogue
from orders import indicator_bases
from packets import historical
from replay import Literal, epic, naming_menu, sign_test
from score import Tetragrams
from scoring import projections
from wide import reencrypt

OUT = BULK / "capacity"
SIZES = (2, 5, 10)


def loc(kind, ticket):
    return OUT / f"{ticket:02d}.{kind}.json.gz"


def ledger(kind):
    return BULK / f"primary/capacity_{kind}.json"


def groups_by_crop(truth, alternatives, hidden):
    data = [(bytes.fromhex(a["vector"]), a) for a in alternatives]
    choices = []
    for p in STARTS:
        crop = slice(p, p + 32)
        wanted = signature(truth, hidden, crop)
        exposed = sum(value > 0 for value in wanted)
        if exposed < 4:
            continue
        groups = {}
        for vector, row in data:
            fragment = vector[crop]
            if fragment != truth[crop] and signature(vector, hidden, crop) == wanted:
                groups.setdefault(fragment, row)
        reps = sorted(groups.values(), key=lambda row: row["vector"])
        choices.append((len(reps), exposed, -p, reps))
    count, seen, negative_start, reps = max(choices, key=lambda row: row[:3])
    return dict(start=-negative_start, exposed=seen, groups=count, representatives=reps)


def replay_groups(truth, alternatives, hidden):
    precise = []
    data = [(bytes.fromhex(a["vector"]), a) for a in alternatives]
    for start in STARTS:
        stop = start + 32
        target = Counter(s for s in truth[start:stop] if s in hidden)
        if len(target) < 4:
            continue
        compatible = sorted((v[start:stop], row["vector"], row["witness"])
                            for v, row in data if v[start:stop] != truth[start:stop] and
                            Counter(s for s in v[start:stop] if s in hidden) == target)
        representatives = []
        for _, group in itertools.groupby(compatible, key=lambda item: item[0]):
            _, vector, witness = next(group)
            representatives.append(dict(vector=vector, witness=witness))
        precise.append((-len(representatives), -len(target), start, sorted(representatives, key=lambda row: row["vector"])))
    count, exposure, start, reps = min(precise, key=lambda row: row[:3])
    return dict(start=start, exposed=-exposure, groups=-count, representatives=reps)


def prepare():
    OUT.mkdir(exist_ok=False)
    snap = OUT / "protocol.md"
    snap.write_bytes(NOTE.read_bytes())
    ref = BULK / "challenge/all_readers"
    rotate = BULK / "challenge/fibre-all"
    dump(OUT / "freeze.json", dict(utc=utc(), protocol=pin(snap), script=pin(SCRIPTS / "capacity.py"),
                                   absolute=pin(ref), rotated=pin(rotate), challenge=pin(RESULTS / "challenge.json")))
    prepared = ticket_rows("prepare")
    helpers = historical()

    def work(ticket, deadline):
        row = prepared[ticket]
        packet = checked("input", ticket, row["input"])
        original = checked("answer", ticket, row["answer"])
        key, ring = original["key"], original["ring"]
        # Charge a conservative allowance for the witness-order preflight.
        deadline -= {1: 6.0, 2: 15.0}.get(ticket, 0.0)
        arms, answers = {}, {}
        for domain, answer in original["domains"].items():
            hidden, _ = naming_menu(packet[domain])
            complete, counts, truth, alternatives = enumerate_readers(
                ref, key, answer["ciphertext"], packet[domain]["hidden_names"], deadline - cpu())
            if not complete:
                return dict(status="capped")
            assert counts == answer["counts"] and truth == answer["truth"]
            truth_vector = bytes.fromhex(truth)
            independent = gauge_catalogue(rotate, ring, answer["ciphertext"], truth_vector, hidden,
                                          deadline, helpers["ring_legal"], all_readers=True, all_vectors=True)
            if independent is None:
                return dict(status="capped")
            independent_counts, independent_vectors = independent
            assert independent_counts == counts
            assert [row["vector"] for row in independent_vectors] == [row["vector"] for row in alternatives]
            alternate_witnesses = [other for other, base in zip(independent_vectors, alternatives)
                                   if other["witness"] != base["witness"]]
            reencrypt(dict(answer, ring=ring), alternate_witnesses, helpers)
            selection = groups_by_crop(truth_vector, alternatives, hidden)
            assert selection == replay_groups(truth_vector, alternatives, hidden)
            anchor = selection["start"]
            chosen = selection["representatives"][:9]
            reencrypt(dict(answer, ring=ring), chosen, helpers)
            menus, truth_ids = {}, {}
            for size in SIZES:
                if size > len(chosen) + 1:
                    continue
                vectors = [truth, *(row["vector"] for row in chosen[:size - 1])]
                order = list(range(size))
                stream("menu", size, domain, ticket, stage="capacity").shuffle(order)
                menus[str(size)] = dict(packet[domain], donor=anchor, vectors=[vectors[i] for i in order])
                truth_ids[str(size)] = order.index(0)
            arms[domain] = menus
            answers[domain] = dict(truth=truth, reps=chosen, donor=anchor, counts=counts, groups=selection["groups"],
                                   known_sites=selection["exposed"], truth_ids=truth_ids,
                                   alternate_witnesses=len(alternate_witnesses))
        pack(loc("input", ticket), arms)
        pack(loc("answer", ticket), dict(ring=ring, domains=answers))
        return dict(input=pin(loc("input", ticket)), answer=pin(loc("answer", ticket)),
                    groups={d: row["groups"] for d, row in answers.items()},
                    alternate_witnesses=sum(row["alternate_witnesses"] for row in answers.values()),
                    preflight_cpu_allowance={1: 6.0, 2: 15.0}.get(ticket, 0.0))

    phase("capacity_prepare", "genre_reveal", work)


def records(kind):
    return {row["ticket"]: row for row in load(ledger(kind))["tickets"]}


def load_stage(kind, ticket, expected):
    path = loc(kind, ticket)
    assert pin(path) == expected
    return unpack(path)


def score():
    freeze = load(OUT / "freeze.json")
    assert pin(SCRIPTS / "capacity.py") == freeze["script"]
    model = Tetragrams(unpack(BULK / "primary/train.json.gz"), ALPHABET)
    matrix = [[float(v) for v in row] for row in projections()[2]]
    prep = records("prepare")

    def work(ticket, _deadline):
        packets = load_stage("input", ticket, prep[ticket]["input"])
        data = {domain: {size: forecasts(ticket, domain, packet, model, matrix) for size, packet in menus.items()}
                for domain, menus in packets.items()}
        pack(loc("forecast", ticket), data)
        return dict(forecast=pin(loc("forecast", ticket)))

    phase("capacity_seal", "capacity_prepare", work)


def audit(digest):
    assert pin(ledger("seal"))["sha256"] == digest
    prep, sealed = records("prepare"), records("seal")
    model = Literal(epic()[:16])
    bases, _, _ = indicator_bases(projections((1, 2, 3)))

    def work(ticket, _deadline):
        packets = load_stage("input", ticket, prep[ticket]["input"])
        results = load_stage("forecast", ticket, sealed[ticket]["forecast"])
        comparisons, maximum = 0, 0.0
        for domain, menus in packets.items():
            for width, packet in menus.items():
                direct = forecasts(ticket, domain, packet, model, bases[2], independent=True)
                for control, values in direct.items():
                    old = results[domain][width][control]
                    for arm, picks in values["picks"].items():
                        before = old["picks"][arm]
                        assert picks["calls"] == before["calls"] and picks["winners"] == before["winners"]
                        assert abs(picks["best"] - before["best"]) < TOL
                        for a, b in zip(values["scores"][arm], old["scores"][arm]):
                            comparisons += len(a)
                            maximum = max(maximum, *(abs(x - y) for x, y in zip(a, b)))
        assert maximum < TOL
        return dict(forecast=sealed[ticket]["forecast"], comparisons=comparisons, maximum_error=maximum)

    phase("capacity_audit", "capacity_seal", work)


def reveal(digest):
    assert pin(ledger("audit"))["sha256"] == digest
    prep, reviewed = records("prepare"), records("audit")

    def work(ticket, _deadline):
        packets = load_stage("input", ticket, prep[ticket]["input"])
        forecasts = load_stage("forecast", ticket, reviewed[ticket]["forecast"])
        answer = load_stage("answer", ticket, prep[ticket]["answer"])
        ring = answer["ring"]
        outputs = {}
        for domain, menus in packets.items():
            gold = answer["domains"][domain]
            domains = {}
            for width, packet in menus.items():
                size = int(width)
                hidden, maps = naming_menu(packet)
                true_n, = (i for i, table in enumerate(maps) if all(ring["lambda_"][s] == name for s, name in table.items()))
                true_v = gold["truth_ids"][width]
                order = list(range(size))
                stream("menu", size, domain, ticket, stage="capacity").shuffle(order)
                vectors = [gold["truth"], *(row["vector"] for row in gold["reps"][:size - 1])]
                assert packet["vectors"] == [vectors[i] for i in order] and order.index(0) == true_v
                truth = bytes.fromhex(packet["vectors"][true_v])
                start = packet["donor"]
                assert start == gold["donor"]
                use = [i for i in range(sum(LENGTHS)) if not start <= i < start + 32]
                withheld = [i for i, pos in enumerate(use) if truth[pos] in hidden]
                target = bytes(maps[true_n][truth[i]] for i in use)
                domains[width] = {control: {arm: grade_arm(p, [true_v, true_n], target, withheld)
                                            for arm, p in data["picks"].items()}
                                  for control, data in forecasts[domain][width].items()}
            outputs[domain] = dict(available=gold["groups"] + 1, hidden=gold["known_sites"], donor=gold["donor"], grades=domains)
        return dict(domains=outputs)

    phase("capacity_reveal", "capacity_audit", work)
    summarize()


def summarize():
    rows = list(records("reveal").values())
    completed = [row for row in rows if row["status"] == "complete"]
    sizes = {}
    for size in SIZES:
        group = [row for row in completed if all(row["domains"][d]["available"] >= size for d in DOMAINS)]
        section = {}
        for domain in DOMAINS:
            scores = {}
            for actual in (j for j in SIZES if j <= size):
                strata = {}
                for control in ("main", "wrong_chart", "wrong_order"):
                    cases = [row["domains"][domain]["grades"][str(actual)][control] for row in group]
                    arms = {arm: sum((Counter({k: int(v) for k, v in row[arm].items()}) for row in cases), Counter())
                            for arm in ("full", "pairwise")}
                    strata[control] = dict(arms=arms, exact_tail=sign_test([
                        int(case["pairwise"]["exact_joint"]) - int(case["full"]["exact_joint"]) for case in cases
                    ]))
                scores[actual] = strata
            section[domain] = scores
        sizes[size] = dict(paired=len(group), domains=section,
                           marginal={d: sum(row["domains"][d]["available"] >= size for row in completed) for d in DOMAINS})
    dump(RESULTS / "capacity.json", dict(completed=len(completed), sizes=sizes, tickets=rows,
                                        freeze=load(OUT / "freeze.json"), manifests={s: pin(ledger(s))
                                                                                  for s in ("prepare", "seal", "audit", "reveal")}))
    print("CAPACITY", {size: row["paired"] for size, row in sizes.items()}, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("prepare", "score", "audit", "reveal"))
    parser.add_argument("digest", nargs="?")
    args = parser.parse_args()
    action = {"prepare": prepare, "score": score, "audit": audit, "reveal": reveal}[args.step]
    action(args.digest) if args.step in ("audit", "reveal") else action()
