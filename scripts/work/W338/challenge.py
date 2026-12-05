"""A fresh two-vector, 32-character donor challenge with all-reader domain replay."""

import argparse
from collections import Counter
import itertools
import os
import subprocess

from diversity import all_booked, grade_arm, literal_scores, scores_for, stage_file
from audit import basis_projection, replay_cipher
from census import draw_independent
from core import (
    ALPHABET, BULK, DOMAINS, DONOR, LENGTHS, NOTE, OUT as PRIMARY, RESULTS, SCRIPTS, TOL,
    cpu, dump, file, ledger, load, pack, phase, pin, signature, stream, unpack, utc,
)
from enroll import draw_bodies, sources
from explain import compile_all, gauge_catalogue
from orders import indicator_bases
from packets import bodies, disclose, encode_source, hidden_names, historical
from replay import Literal, epic, naming_menu, sign_test, source_replay
from score import Tetragrams, tables_for
from scoring import chart_donor, pick, project, projections
from wide import reencrypt

OUT = BULK / "challenge"
STARTS = [base + offset for base in itertools.accumulate((0, *LENGTHS[:-1])) for offset in (0, 32, 64)]


def rng(*parts):
    return stream(*parts, stage="challenge")


def loc(kind, ticket):
    return file("challenge-" + kind, ticket)


def manifest(kind):
    return ledger("challenge_" + kind)


def stage(kind, previous, work):
    phase("challenge_" + kind, None if previous is None else "challenge_" + previous, work)


def reader_reference():
    source = OUT / "all_readers.cpp"
    original = (SCRIPTS / "reference.cpp").read_text(encoding="utf-8")
    scope = "if (trace.actions[n][0] >= 0) active.push_back(n);"
    emit = "        if (trace.count(vector) != wanted) continue;\n        std::cout << witness"
    assert original.count(scope) == 1 and original.count(emit) == 1
    text = original.replace(scope, "active.push_back(n);").replace(emit, "        std::cout << witness")
    source.write_text(text, encoding="utf-8")
    executable = OUT / "all_readers"
    subprocess.run(
        ["clang++", "-O3", "-std=c++17", "-Wall", "-Wextra", "-pedantic", source, "-o", executable],
        check=True, env=dict(os.environ, TMPDIR=str(BULK / "tmp")),
    )
    return source, executable


def enumerate_readers(executable, key, cipher, hidden, budget):
    data = [
        [len(LENGTHS), DONOR.start, DONOR.stop - DONOR.start, 1, max(0, budget)],
        LENGTHS, key["S"], key["read"], hidden,
        [endpoint for pair in key["transpositions"] for endpoint in pair], *cipher,
    ]
    text = "\n".join(" ".join(map(str, row)) for row in data) + "\n"
    child = subprocess.run([executable], input=text, capture_output=True, text=True, check=True)
    stats, truth, *catalogue = child.stdout.splitlines()
    complete, site, tried, covered, distinct, matched, crops, collision, _ = stats.split()
    counts = dict(site=int(site), tried=int(tried), covered=int(covered), distinct=int(distinct),
                  matched=int(matched), crops=int(crops), truth_collision=int(collision))
    assert len(catalogue) == counts["distinct"]
    alternatives = []
    for row in catalogue:
        site, a, b, vector = row.split()
        alternatives.append(dict(vector=vector, witness=[int(site), int(a), int(b)]))
    return bool(int(complete)), counts, truth, alternatives


def first_informative(truth, alternatives, hidden):
    tokens = bytes.fromhex(truth)
    decoded = [(bytes.fromhex(row["vector"]), row) for row in alternatives]
    for start in STARTS:
        crop = slice(start, start + 32)
        wanted = signature(tokens, hidden, crop)
        if sum(n > 0 for n in wanted) < 4:
            continue
        for other, row in decoded:
            if other[crop] != tokens[crop] and signature(other, hidden, crop) == wanted:
                return start, row
    return None


def booked_before():
    booked = all_booked()
    for row in load(ledger("diversity_prepare"))["tickets"]:
        if row["status"] == "complete":
            fresh = unpack(stage_file("answer", row["ticket"]))
            for domain, answer in fresh["domains"].items():
                booked[domain].extend(answer["positions"])
    return booked


def prepare():
    OUT.mkdir(exist_ok=False)
    snap = OUT / "protocol.md"
    snap.write_bytes(NOTE.read_bytes())
    built, executable = reader_reference()
    _, rotator = compile_all(OUT, include_inactive=True)
    dump(manifest("freeze"), dict(utc=utc(), protocol=pin(snap), native=pin(built), compiled=pin(executable),
                                  independent=pin(rotator), script=pin(SCRIPTS / "challenge.py"),
                                  sources=[pin(built), pin(SCRIPTS / "reference.cpp"), pin(SCRIPTS / "fibre.cpp")],
                                  training=pin(PRIMARY / "train.json.gz")))
    training, parts = sources()
    booked = booked_before()
    hidden = hidden_names(training, ALPHABET)
    helpers = historical()

    def work(ticket, deadline):
        history, selected = [], {}
        status = "draw-cap"
        for attempt in range(1, 33):
            key = helpers["single83"](rng("key", ticket, attempt), len(ALPHABET))
            ring = helpers["ring_key"](key)
            sites_by_name = {name: p for p, name in enumerate(ring["lambda_"]) if name >= 0}
            masked = sorted(sites_by_name[name] for name in hidden)
            tested, found = {}, {}
            for domain in DOMAINS:
                if cpu() >= deadline:
                    status = "capped"
                    break
                texts, positions = draw_bodies(parts[domain], booked[domain], rng("windows", domain, ticket, attempt))
                if texts is None:
                    tested[domain] = dict(positions=positions, sampler_cap=True)
                    continue
                truth = encode_source(texts, ALPHABET, sites_by_name)
                cipher = helpers["encrypt_ring"](ring, list(bodies(truth)))
                complete, counts, decoded, candidates = enumerate_readers(executable, key, cipher, hidden, deadline - cpu())
                assert decoded == truth.hex()
                tested[domain] = dict(positions=positions, **counts)
                if not complete:
                    status = "capped"
                    break
                decision = first_informative(decoded, candidates, masked)
                tested[domain]["eligible"] = decision is not None
                if decision is not None:
                    p, alternative = decision
                    found[domain] = dict(truth=decoded, other=alternative, donor=p, positions=positions,
                                         text=texts, ciphertext=cipher, counts=counts)
            history.append(tested)
            if status == "capped":
                break
            if len(found) == len(DOMAINS):
                status, selected = "complete", found
                break
        pack(loc("history", ticket), history)
        result = dict(status=status, attempts=len(history), history=pin(loc("history", ticket)),
                      eligible={d: sum(s.get(d, {}).get("eligible", False) for s in history) for d in DOMAINS})
        if status != "complete":
            return result
        packets = {}
        for domain, case in selected.items():
            vectors = [case["truth"], case["other"]["vector"]]
            order = [0, 1]
            rng("menu", domain, ticket).shuffle(order)
            case["truth_slot"] = order.index(0)
            packets[domain] = dict(
                sites=sorted(sites_by_name.values()), language="FI", mapping=disclose(ring, hidden),
                hidden_names=hidden, donor=case["donor"], vectors=[vectors[i] for i in order],
            )
            booked[domain].extend(case["positions"])
        pack(loc("input", ticket), packets)
        pack(loc("answer", ticket), dict(key=key, ring=ring, domains=selected))
        return dict(result, input=pin(loc("input", ticket)), answer=pin(loc("answer", ticket)))

    stage("prepare", None, work)


def forecasts(ticket, domain, packet, model, projector, independent=False):
    hidden, maps = naming_menu(packet) if independent else tables_for(packet)
    allowed = [rule for rule in itertools.permutations(hidden) if all(a != b for a, b in zip(rule, hidden))]
    changed = rng("chart", domain, ticket).choice(allowed)
    order = rng("order", domain, ticket).sample(range(32), 32)
    hold = [p for p in range(sum(LENGTHS)) if not packet["donor"] <= p < packet["donor"] + 32]
    vectors = list(map(bytes.fromhex, packet["vectors"]))
    grids = {}
    for control in ("main", "wrong_chart", "wrong_order"):
        raw, pairwise = [], []
        for vector in vectors:
            crop = vector[packet["donor"]:packet["donor"] + 32]
            if control == "wrong_chart":
                crop = chart_donor(crop, hidden, changed)
            if control == "wrong_order":
                crop = bytes(crop[i] for i in order)
            if independent:
                counts = Counter(tuple(crop[i:i + 4]) for i in range(29))
                values = literal_scores(counts, maps, model)
                pairwise.append(basis_projection(values, projector))
            else:
                values = scores_for([crop], maps, model.log)
                pairwise.append(project(values, projector))
            raw.append(values)
        scores = dict(full=raw, pairwise=pairwise)
        picks = {}
        for arm, matrix in scores.items():
            if independent:
                best = max(map(max, matrix))
                winners = [[v, j] for v, means in enumerate(matrix) for j, score in enumerate(means)
                           if best - score <= TOL]
                calls = [{maps[j][vectors[v][i]] for v, j in winners} for i in hold]
                call_bytes = bytes(next(iter(c)) if len(c) == 1 else 255 for c in calls)
                picks[arm] = dict(best=best, winners=winners, calls=call_bytes.hex())
            else:
                named = [[vector.translate(table) for table in maps] for vector in vectors]
                picks[arm] = pick(matrix, named, hold)
        grids[control] = dict(scores=scores, picks=picks)
    return grids


def ticket_rows(kind):
    return {row["ticket"]: row for row in load(manifest(kind))["tickets"]}


def checked(kind, ticket, expected):
    target = loc(kind, ticket)
    assert pin(target) == expected
    return unpack(target)


def score():
    freeze = load(manifest("freeze"))
    assert pin(SCRIPTS / "challenge.py") == freeze["script"]
    assert pin(PRIMARY / "train.json.gz") == freeze["training"]
    model = Tetragrams(unpack(PRIMARY / "train.json.gz"), ALPHABET)
    kernel = [[float(v) for v in row] for row in projections()[2]]
    prepared = ticket_rows("prepare")

    def work(ticket, _deadline):
        packets = checked("input", ticket, prepared[ticket]["input"])
        outputs = {d: forecasts(ticket, d, p, model, kernel) for d, p in packets.items()}
        pack(loc("forecast", ticket), outputs)
        return dict(forecast=pin(loc("forecast", ticket)))

    stage("seal", "prepare", work)


def audit(digest):
    assert pin(manifest("seal"))["sha256"] == digest
    prepared, seals = ticket_rows("prepare"), ticket_rows("seal")
    model = Literal(epic()[:16])
    bases, _, _ = indicator_bases(projections((1, 2, 3)))

    def work(ticket, _deadline):
        packets = checked("input", ticket, prepared[ticket]["input"])
        results = checked("forecast", ticket, seals[ticket]["forecast"])
        maximum, compared = 0.0, 0
        for domain, packet in packets.items():
            calculated = forecasts(ticket, domain, packet, model, bases[2], independent=True)
            for control, block in calculated.items():
                previous = results[domain][control]
                for arm, pick in block["picks"].items():
                    assert pick["winners"] == previous["picks"][arm]["winners"]
                    assert pick["calls"] == previous["picks"][arm]["calls"]
                    assert abs(pick["best"] - previous["picks"][arm]["best"]) < TOL
                    for sealed, current in zip(previous["scores"][arm], block["scores"][arm]):
                        compared += len(sealed)
                        maximum = max(maximum, *(abs(a - b) for a, b in zip(sealed, current)))
        assert maximum < TOL
        return dict(maximum_error=maximum, comparisons=compared, forecast=seals[ticket]["forecast"])

    stage("audit", "seal", work)


def replay_and_grade(digest):
    assert pin(manifest("audit"))["sha256"] == digest
    prepared, audited = ticket_rows("prepare"), ticket_rows("audit")
    helpers, sources = historical(), source_replay()
    prior = booked_before()
    rotator = OUT / "fibre-all"

    def work(ticket, deadline):
        prep = prepared[ticket]
        packets = checked("input", ticket, prep["input"])
        results = checked("forecast", ticket, audited[ticket]["forecast"])
        answers = checked("answer", ticket, prep["answer"])
        key, ring = answers["key"], answers["ring"]
        assert helpers["ring_key"](key) == ring
        assert key == helpers["single83"](rng("key", ticket, prep["attempts"]), len(ALPHABET))
        rows = {}
        for domain, answer in answers["domains"].items():
            packet = packets[domain]
            booked = prior[domain] + [
                reservation for earlier in range(1, ticket) if prepared[earlier]["status"] == "complete"
                for reservation in unpack(loc("answer", earlier))["domains"][domain]["positions"]
            ]
            position, text = draw_independent(sources[domain], booked, rng("windows", domain, ticket, prep["attempts"]))
            assert position == answer["positions"] and text == answer["text"]
            physical = replay_cipher(key, ring, dict(packet, vector=answer["truth"]), answer)
            reencrypt(dict(answer, ring=ring), [answer["other"]], helpers)
            hidden, maps = naming_menu(packet)
            truth = bytes.fromhex(answer["truth"])
            replayed = gauge_catalogue(rotator, ring, answer["ciphertext"], truth, hidden, deadline,
                                       helpers["ring_legal"], all_readers=True, all_vectors=True)
            if replayed is None:
                return dict(status="capped", partial=rows)
            counts, alternatives = replayed
            assert counts == answer["counts"]
            assert first_informative(answer["truth"], alternatives, hidden) == (answer["donor"], answer["other"])
            order = [0, 1]
            rng("menu", domain, ticket).shuffle(order)
            vectors = [answer["truth"], answer["other"]["vector"]]
            assert packet["vectors"] == [vectors[i] for i in order]
            assert order.index(0) == answer["truth_slot"] and packet["donor"] == answer["donor"]
            true_n, = (i for i, names in enumerate(maps) if all(ring["lambda_"][s] == name for s, name in names.items()))
            mask = [i for i in range(len(truth)) if not answer["donor"] <= i < answer["donor"] + 32]
            target = bytes(maps[true_n][truth[i]] for i in mask)
            withheld = [i for i, pos in enumerate(mask) if truth[pos] in hidden]
            grades = {setting: {arm: grade_arm(pick, [answer["truth_slot"], true_n], target, withheld)
                                for arm, pick in data["picks"].items()} for setting, data in results[domain].items()}
            rows[domain] = dict(donor=answer["donor"], grades=grades, physical_cells=2 * physical, domain=counts,
                                positions=position)
        return dict(domains=rows)

    stage("reveal", "audit", work)
    summarize()


def summarize():
    rows = list(ticket_rows("reveal").values())
    completed = [row for row in rows if row["status"] == "complete"]
    domains = {}
    for domain in DOMAINS:
        cases = [row["domains"][domain] for row in completed]
        result = {}
        for setting in ("main", "wrong_chart", "wrong_order"):
            arms = {arm: sum((Counter({k: int(v) for k, v in r["grades"][setting][arm].items()})
                              for r in cases), Counter()) for arm in ("full", "pairwise")}
            tail = sign_test([int(row["grades"][setting]["pairwise"]["exact_joint"]) -
                              int(row["grades"][setting]["full"]["exact_joint"]) for row in cases])
            result[setting] = dict(arms=arms, tail=tail)
        domains[domain] = result
    main = domains["prose"]["main"]
    gain = main["tail"]["observed"]
    no_loss = all(main["arms"]["pairwise"][k] >= main["arms"]["full"][k] for k in ("correct", "hidden_correct"))
    verdict = "UNCLEAR" if len(completed) < 18 else "TOOL" if gain >= 5 and no_loss else "UNCLEAR" if gain >= 5 else "NOTHING"
    dump(RESULTS / "challenge.json", dict(
        verdict=verdict, completed=len(completed), exact_gain=gain, no_loss=no_loss, domains=domains, tickets=rows,
        enrollment=list(ticket_rows("prepare").values()),
        manifests={name: pin(manifest(name)) for name in ("freeze", "prepare", "seal", "audit", "reveal")},
        freeze=load(manifest("freeze")),
    ))
    print("CHALLENGE", verdict, len(completed), "pairs", gain, "exact gain", "no loss", no_loss, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("prepare", "score", "audit", "reveal"))
    parser.add_argument("digest", nargs="?")
    args = parser.parse_args()
    action = {"prepare": prepare, "score": score, "audit": audit, "reveal": replay_and_grade}[args.step]
    action(args.digest) if args.step in ("audit", "reveal") else action()
