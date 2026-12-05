"""Fresh all-active-site menus, with fixed disjoint donor crops and position controls."""

import argparse
from collections import Counter
import itertools
from math import fsum

from census import absolute, compile_reference, draw_independent
from audit import basis_projection, replay_cipher
from core import (
    ALPHABET, BULK, DOMAINS, DONOR, LENGTHS, NOTE, OUT as PRIMARY, RESULTS, SCRIPTS, TOL,
    cpu, dump, file, ledger, load, pack, phase, pin, stream, unpack, utc,
)
from enroll import draw_bodies, reserved_positions, sources
from orders import indicator_bases
from packets import bodies, disclose, encode_source, hidden_names, historical
from replay import Literal, epic, naming_menu, sign_test, source_replay
from score import Tetragrams, tables_for
from scoring import chart_donor, pick, project, projections
from wide import reencrypt

OUT = BULK / "diversity"
CROPS = tuple(slice(start + DONOR.start, start + DONOR.stop) for start in itertools.accumulate((0, *LENGTHS[:-1])))
HOLDOUT = tuple(p for p in range(sum(LENGTHS)) if not any(crop.start <= p < crop.stop for crop in CROPS))
MENUS = ("lex", "diverse")
SETTINGS = {
    "lex_one": ("lex", "one"), "lex_pool": ("lex", "pool"),
    "diverse_one": ("diverse", "one"), "diverse_pool": ("diverse", "pool"),
    "wrong_chart": ("diverse", "chart"), "wrong_order": ("diverse", "order"),
}


def stage_file(kind, ticket):
    return file(f"diversity-{kind}", ticket)


def manifest(kind):
    return ledger("diversity_" + kind)


def stage(kind, previous, work):
    phase("diversity_" + kind, None if previous is None else "diversity_" + previous, work)


def rng(*parts):
    return stream(*parts, stage="diversity")


def all_booked():
    booked = reserved_positions()
    for row in load(ledger("prepare"))["tickets"]:
        if row["status"] == "complete":
            accepted = unpack(file("answer", row["ticket"]))
            for domain, answer in accepted["domains"].items():
                booked[domain].extend(answer["positions"])
    return booked


def pooled_donor(vector):
    tokens = bytes.fromhex(vector)
    return b"".join(tokens[crop] for crop in CROPS)


def menus(truth, alternatives):
    wanted = pooled_donor(truth)
    eligible = [(pooled_donor(row["vector"]), row) for row in alternatives]
    eligible = [(crop, row) for crop, row in eligible if crop != wanted]
    if len(eligible) < 9:
        return None
    seen, diverse, repeats = set(), [], []
    for crop, row in eligible:
        if crop in seen:
            repeats.append(row)
        else:
            diverse.append(row)
            seen.add(crop)
    return {"lex": alternatives[:9], "diverse": (diverse + repeats)[:9]}


def prepare():
    OUT.mkdir(exist_ok=False)
    snap = OUT / "protocol.md"
    snap.write_bytes(NOTE.read_bytes())
    executable = compile_reference(OUT)
    own = [SCRIPTS / f"{name}.py" for name in ("core", "enroll", "scoring", "audit", "census", "diversity")]
    dump(manifest("freeze"), dict(utc=utc(), protocol=pin(snap), compiled=pin(executable),
                                  script_files=[pin(path) for path in own] + [pin(SCRIPTS / "reference.cpp")],
                                  training=pin(PRIMARY / "train.json.gz"), primary=pin(RESULTS / "primary.json")))
    train, source_parts = sources()
    booked = all_booked()
    encoder = historical()
    hidden = hidden_names(train, ALPHABET)

    def enroll(ticket, deadline):
        history = []
        selected = {}
        status = "draw-cap"
        for attempt in range(1, 33):
            key = encoder["single83"](rng("key", ticket, attempt), len(ALPHABET))
            ring = encoder["ring_key"](key)
            assert encoder["ring_legal"](ring)
            by_name = {name: site for site, name in enumerate(ring["lambda_"]) if name >= 0}
            observed, accepted = {}, {}
            for domain in DOMAINS:
                if cpu() >= deadline:
                    status = "capped"
                    break
                texts, positions = draw_bodies(source_parts[domain], booked[domain], rng("windows", domain, ticket, attempt))
                if texts is None:
                    observed[domain] = dict(sampler_cap=True, positions=positions)
                    continue
                truth = encode_source(texts, ALPHABET, by_name)
                cipher = encoder["encrypt_ring"](ring, list(bodies(truth)))
                stats, decoded, candidates = absolute(executable, key, cipher, hidden, deadline - cpu(), all_sites=True)
                assert decoded == truth.hex()
                observed[domain] = dict(positions=positions, **stats)
                if not stats["complete"]:
                    status = "capped"
                    break
                lists = menus(decoded, candidates)
                observed[domain]["eligible"] = lists is not None
                if lists is not None:
                    accepted[domain] = dict(text=texts, ciphertext=cipher, truth=decoded, positions=positions, menus=lists)
            history.append(observed)
            if status == "capped":
                break
            if len(accepted) == len(DOMAINS):
                status, selected = "complete", accepted
                break
        pack(stage_file("history", ticket), history)
        result = dict(status=status, attempts=len(history), history=pin(stage_file("history", ticket)),
                      eligible={d: sum(a.get(d, {}).get("eligible", False) for a in history) for d in DOMAINS})
        if status != "complete":
            return result
        packets = {}
        for domain, case in selected.items():
            case["truth_slots"] = {}
            packets[domain] = {}
            for menu, alternatives in case["menus"].items():
                vectors = [case["truth"], *(row["vector"] for row in alternatives)]
                order = list(range(10))
                rng("menu", domain, menu, ticket).shuffle(order)
                case["truth_slots"][menu] = order.index(0)
                packets[domain][menu] = dict(
                    language="FI", sites=sorted(by_name.values()), mapping=disclose(ring, hidden),
                    hidden_names=hidden, vectors=[vectors[i] for i in order],
                )
            booked[domain].extend(case["positions"])
        pack(stage_file("input", ticket), packets)
        pack(stage_file("answer", ticket), dict(key=key, ring=ring, domains=selected))
        return dict(result, input=pin(stage_file("input", ticket)), answer=pin(stage_file("answer", ticket)))

    stage("prepare", None, enroll)


def donor_control(ticket, domain, hidden):
    allowed = [rule for rule in itertools.permutations(hidden) if all(a != b for a, b in zip(rule, hidden))]
    changed = rng("chart", domain, ticket).choice(allowed)
    random = rng("order", domain, ticket)
    order = [random.sample(range(DONOR.stop - DONOR.start), DONOR.stop - DONOR.start) for _ in CROPS]
    return changed, order


def donor_rows(vector, style, hidden, changed, orders):
    rows = [vector[crop] for crop in (CROPS[:1] if style == "one" else CROPS)]
    if style == "chart":
        return [chart_donor(row, hidden, changed) for row in rows]
    if style == "order":
        return [bytes(row[i] for i in order) for row, order in zip(rows, orders)]
    return rows


def scores_for(rows, tables, weight):
    grams = [row[i:i + 4] for row in rows for i in range(len(row) - 3)]
    return [fsum(weight(gram.translate(table)) for gram in grams) / len(grams) for table in tables]


def run_score():
    freeze = load(manifest("freeze"))
    verify_pins(freeze["script_files"])
    assert freeze["training"] == pin(PRIMARY / "train.json.gz")
    model = Tetragrams(unpack(PRIMARY / "train.json.gz"), ALPHABET)
    matrix = [[float(v) for v in row] for row in projections()[2]]
    prep = {row["ticket"]: row for row in load(manifest("prepare"))["tickets"]}

    def work(ticket, _deadline):
        packets = read_stage(ticket, "input", prep[ticket]["input"])
        report = {}
        for domain, menus in packets.items():
            cache, scored = {}, {}
            hidden, tables = tables_for(menus["lex"])
            changed, orders = donor_control(ticket, domain, hidden)
            for setting, (menu, style) in SETTINGS.items():
                vectors = list(map(bytes.fromhex, menus[menu]["vectors"]))
                full, pairwise = [], []
                for vector in vectors:
                    rows = donor_rows(vector, style, hidden, changed, orders)
                    key = tuple(rows)
                    if key not in cache:
                        score = scores_for(rows, tables, model.log)
                        cache[key] = score, project(score, matrix)
                    raw, projected = cache[key]
                    full.append(raw)
                    pairwise.append(projected)
                named = [[vector.translate(table) for table in tables] for vector in vectors]
                scores = dict(full=full, pairwise=pairwise)
                scored[setting] = dict(scores=scores, picks={arm: pick(values, named, HOLDOUT)
                                                            for arm, values in scores.items()})
            report[domain] = scored
        path = stage_file("forecast", ticket)
        pack(path, report)
        return dict(forecast=pin(path))

    stage("seal", "prepare", work)


def verify_pins(entries):
    from core import ROOT
    for entry in entries:
        assert pin(ROOT / entry["path"]) == entry


def read_stage(ticket, kind, expected):
    path = stage_file(kind, ticket)
    assert pin(path) == expected
    return unpack(path)


def literal_windows(vector, style, lookup, permutations):
    positions = [list(range(crop.start, crop.stop)) for crop in CROPS]
    if style == "one":
        positions = positions[:1]
    if style == "order":
        positions = [[row[i] for i in order] for row, order in zip(positions, permutations)]
    if style == "chart":
        tok = lambda i: lookup.get(vector[i], vector[i])
    else:
        tok = vector.__getitem__
    counts = Counter(
        tuple(tok(p) for p in row[i - 3:i + 1])
        for row in positions for i in range(3, len(row))
    )
    return counts


def literal_scores(counts, maps, model):
    n = sum(counts.values())
    return [
        fsum(mult * model.weight("".join(ALPHABET[names[s]] for s in gram)) for gram, mult in counts.items()) / n
        for names in maps
    ]


def run_audit(digest):
    assert pin(manifest("seal"))["sha256"] == digest
    prep = {row["ticket"]: row for row in load(manifest("prepare"))["tickets"]}
    seals = {row["ticket"]: row for row in load(manifest("seal"))["tickets"]}
    training = epic()[:16]
    assert training == unpack(PRIMARY / "train.json.gz")
    model = Literal(training)
    bases, _, _ = indicator_bases(projections((1, 2, 3)))

    def work(ticket, _deadline):
        packets = read_stage(ticket, "input", prep[ticket]["input"])
        forecasts = read_stage(ticket, "forecast", seals[ticket]["forecast"])
        comparisons, max_error = 0, 0.0
        for domain, menus in packets.items():
            hidden, maps = naming_menu(menus["lex"])
            changed, orders = donor_control(ticket, domain, hidden)
            substitute = dict(zip(hidden, changed))
            cache = {}
            for setting, (menu, style) in SETTINGS.items():
                vectors = list(map(bytes.fromhex, menus[menu]["vectors"]))
                data = forecasts[domain][setting]
                recomputed = dict(full=[], pairwise=[])
                for vector in vectors:
                    counter = literal_windows(vector, style, substitute, orders)
                    key = frozenset(counter.items())
                    if key not in cache:
                        raw = literal_scores(counter, maps, model)
                        cache[key] = raw, basis_projection(raw, bases[2])
                    full, pairwise = cache[key]
                    recomputed["full"].append(full)
                    recomputed["pairwise"].append(pairwise)
                for arm, scores in recomputed.items():
                    best = max(map(max, scores))
                    winners = [[v, j] for v, scores in enumerate(scores) for j, value in enumerate(scores)
                               if abs(best - value) <= TOL]
                    assert winners == data["picks"][arm]["winners"]
                    predictions = [{maps[j][vectors[v][i]] for v, j in winners} for i in HOLDOUT]
                    calls = bytes(next(iter(cell)) if len(cell) == 1 else 255 for cell in predictions)
                    assert data["picks"][arm]["calls"] == calls.hex()
                    assert abs(data["picks"][arm]["best"] - best) < TOL
                    for sealed, replayed in zip(data["scores"][arm], scores):
                        comparisons += len(sealed)
                        max_error = max(max_error, *(abs(a - b) for a, b in zip(sealed, replayed)))
        assert max_error < TOL
        return dict(comparisons=comparisons, maximum_error=max_error, forecast=seals[ticket]["forecast"])

    stage("audit", "seal", work)


def grade_arm(pick, true_pair, target, hidden):
    winners = pick["winners"]
    calls = bytes.fromhex(pick["calls"])
    assert len(calls) == len(target)
    return dict(exact_joint=winners == [true_pair], truth_in_tie=true_pair in winners,
                exact_vector={v for v, _ in winners} == {true_pair[0]},
                exact_names={n for _, n in winners} == {true_pair[1]},
                called=sum(c != 255 for c in calls), correct=sum(a == b for a, b in zip(calls, target)),
                cells=len(target), hidden_correct=sum(calls[i] == target[i] for i in hidden), hidden_cells=len(hidden),
                tied=len(winners))


def reveal(digest):
    assert pin(manifest("audit"))["sha256"] == digest
    prepared = {row["ticket"]: row for row in load(manifest("prepare"))["tickets"]}
    audited = {row["ticket"]: row for row in load(manifest("audit"))["tickets"]}
    helpers, samplers = historical(), source_replay()
    prior = all_booked()

    def work(ticket, _deadline):
        prep = prepared[ticket]
        packets = read_stage(ticket, "input", prep["input"])
        solved = read_stage(ticket, "answer", prep["answer"])
        forecasts = read_stage(ticket, "forecast", audited[ticket]["forecast"])
        ring = solved["ring"]
        key = helpers["single83"](rng("key", ticket, prep["attempts"]), len(ALPHABET))
        assert key == solved["key"] and helpers["ring_key"](key) == ring
        rows = {}
        for domain, answer in solved["domains"].items():
            booked = prior[domain] + [
                reservation for earlier in range(1, ticket) if prepared[earlier]["status"] == "complete"
                for reservation in unpack(stage_file("answer", earlier))["domains"][domain]["positions"]
            ]
            position, text = draw_independent(samplers[domain], booked, rng("windows", domain, ticket, prep["attempts"]))
            assert position == answer["positions"] and text == answer["text"]
            truth_vector = bytes.fromhex(answer["truth"])
            truth_text = "".join(text)
            target = bytes(ALPHABET.index(truth_text[i]) for i in HOLDOUT)
            hidden, maps = naming_menu(packets[domain]["lex"])
            hid = [p for p, i in enumerate(HOLDOUT) if truth_vector[i] in hidden]
            canonical_names, = (i for i, chart in enumerate(maps) if all(ring["lambda_"][s] == name for s, name in chart.items()))
            physical = replay_cipher(key, ring, dict(packets[domain]["lex"], vector=answer["truth"]), answer)
            checked = {}
            shapes = {}
            for menu, alternatives in answer["menus"].items():
                packet = packets[domain][menu]
                order = list(range(10))
                rng("menu", domain, menu, ticket).shuffle(order)
                vectors = [answer["truth"], *(row["vector"] for row in alternatives)]
                assert packet["vectors"] == [vectors[i] for i in order]
                for row in alternatives:
                    assert ring["bank"][row["witness"][0]] and ring["x"][row["witness"][0]] >= 0
                    checked[row["vector"]] = row
                crop_text = [bytes.fromhex(v)[DONOR] for v in vectors]
                exact_counts = tuple(crop_text[0].count(s) for s in hidden)
                assert all(tuple(x.count(s) for s in hidden) == exact_counts for x in crop_text)
                pooled = [pooled_donor(v) for v in vectors]
                shapes[menu] = dict(one_unique=len(set(crop_text)), one_truth_multiplicity=crop_text.count(crop_text[0]),
                                    pool_unique=len(set(pooled)), pool_truth_multiplicity=pooled.count(pooled[0]))
                if menu == "diverse":
                    assert shapes[menu]["pool_truth_multiplicity"] == 1
            reencrypt(dict(answer, ring=ring), checked.values(), helpers)
            grades = {}
            for setting, (menu, _) in SETTINGS.items():
                true_pair = [answer["truth_slots"][menu], canonical_names]
                grades[setting] = {arm: grade_arm(pick, true_pair, target, hid)
                                   for arm, pick in forecasts[domain][setting]["picks"].items()}
            rows[domain] = dict(grades=grades, shapes=shapes, positions=position, physical_cells=physical * (len(checked) + 1))
        return dict(domains=rows)

    stage("reveal", "audit", work)
    summarize(prepared)


def summarize(prepared):
    rows = load(manifest("reveal"))["tickets"]
    complete = [row for row in rows if row["status"] == "complete"]
    totals = {}
    for domain in DOMAINS:
        cases = [row["domains"][domain] for row in complete]
        sections = {}
        for label in SETTINGS:
            arms = {arm: Counter() for arm in ("full", "pairwise")}
            for case in cases:
                for arm, grade in case["grades"][label].items():
                    arms[arm].update({k: int(v) for k, v in grade.items()})
            deltas = [int(case["grades"][label]["pairwise"]["exact_joint"]) - int(case["grades"][label]["full"]["exact_joint"])
                      for case in cases]
            sections[label] = dict(arms=arms, tail=sign_test(deltas))
        totals[domain] = sections
    main = totals["prose"]["diverse_pool"]
    exact = main["tail"]["observed"]
    no_loss = all(main["arms"]["pairwise"][k] >= main["arms"]["full"][k] for k in ("correct", "hidden_correct"))
    verdict = "UNCLEAR" if len(complete) < 18 else "TOOL" if exact >= 5 and no_loss else "UNCLEAR" if exact >= 5 else "NOTHING"
    dump(RESULTS / "diversity.json", dict(
        verdict=verdict, completed=len(complete), exact_gain=exact, no_loss=no_loss, domains=totals, tickets=rows,
        enrollment=list(prepared.values()),
        manifests={name: pin(manifest(name)) for name in ("freeze", "prepare", "seal", "audit", "reveal")},
        freeze=load(manifest("freeze")),
    ))
    print("DIVERSITY", verdict, len(complete), "pairs", exact, "joint gain", "no loss", no_loss, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("prepare", "score", "audit", "reveal"))
    parser.add_argument("digest", nargs="?")
    args = parser.parse_args()
    action = {"prepare": prepare, "score": run_score, "audit": run_audit, "reveal": reveal}[args.step]
    action(args.digest) if args.step in ("audit", "reveal") else action()
