"""Independently audit score seals, then open the generating answers and grade."""

import argparse
from collections import Counter
import itertools
from math import fsum

from core import (
    ALPHABET, ARMS, DONOR, HOLDOUT, LENGTHS, OUT, RESULTS, TOL, dump, file, ledger, load, phase,
    pin, stream, unpack,
)
from enroll import reserved_positions
from scoring import projections
from orders import indicator_bases
from packets import historical
from replay import Literal, epic, naming_menu, sign_test, source_replay
from wide import reencrypt


def literal_scores(donor, tables, model):
    return [
        fsum(model.weight(letters[i:i + 4]) for i in range(len(letters) - 3)) / (len(letters) - 3)
        for letters in ("".join(ALPHABET[table[site]] for site in donor) for table in tables)
    ]


def basis_projection(scores, basis):
    weights = [fsum(x * y for x, y in zip(scores, axis)) for axis in basis]
    return [fsum(axis[i] * w for axis, w in zip(basis, weights)) for i in range(len(scores))]


def replay_scores(packet, report, ticket, domain, model, basis):
    hidden, tables = naming_menu(packet)
    fixed = [row for row in itertools.permutations(hidden) if all(x != y for x, y in zip(hidden, row))]
    assert len(fixed) == 44
    wrong = fixed[stream("chart", domain, ticket).randrange(len(fixed))]
    assert list(wrong) == report["wrong"]
    substitute = dict(zip(hidden, wrong))
    name_row = {tuple(table[s] for s in hidden): i for i, table in enumerate(tables)}
    permuted_ids = [name_row[tuple(table[substitute[s]] for s in hidden)] for table in tables]
    scores = {arm: [] for arm in ARMS}
    vectors = list(map(bytes.fromhex, packet["vectors"]))
    assert len(set(vectors)) == 10 and all(len(vector) == sum(LENGTHS) for vector in vectors)
    for vector in vectors:
        donor = vector[DONOR]
        full = literal_scores(donor, tables, model)
        wrong_full = literal_scores(tuple(substitute.get(site, site) for site in donor), tables, model)
        pairwise = basis_projection(full, basis)
        wrong_pairwise = basis_projection(wrong_full, basis)
        assert all(wrong_full[j] == full[old] and abs(wrong_pairwise[j] - pairwise[old]) < TOL
                   for j, old in enumerate(permuted_ids))
        for arm, values in zip(ARMS, (pairwise, full, wrong_pairwise, wrong_full)):
            scores[arm].append(values)
    maximum = 0.0
    for arm, matrix in scores.items():
        sealed = report["picks"][arm]
        for old, audited in zip(report["scores"][arm], matrix):
            maximum = max(maximum, *(abs(x - y) for x, y in zip(old, audited)))
        ranked = sorted((-score, i, j) for i, row in enumerate(matrix) for j, score in enumerate(row))
        best = -ranked[0][0]
        winners = sorted([i, j] for loss, i, j in ranked if best + loss <= TOL)
        assert winners == sealed["winners"]
        assert abs(best - sealed["best"]) < TOL
        cells = [{tables[j][vectors[i][pos]] for i, j in winners} for pos in HOLDOUT]
        calls = bytes(next(iter(cell)) if len(cell) == 1 else 255 for cell in cells)
        assert calls.hex() == sealed["calls"]
    assert maximum < TOL
    return dict(maximum_error=maximum, comparisons=4 * len(tables) * len(vectors), forecasts=4 * len(HOLDOUT))


def audit(seal_digest):
    seal_path = ledger("seal")
    assert pin(seal_path)["sha256"] == seal_digest
    records = {row["ticket"]: row for row in load(seal_path)["tickets"]}
    runes = epic()[:16]
    assert runes == unpack(OUT / "train.json.gz")
    model = Literal(runes)
    bases, indicators, residual = indicator_bases(projections((1, 2, 3)))
    assert len(bases[2]) == 78
    assert indicators == 825
    dump(ledger("basis"), dict(rank=len(bases[2]), indicators=indicators, residual=residual, seal=pin(seal_path)))

    def work(ticket, _deadline):
        row = records[ticket]
        assert pin(file("input", ticket)) == row["input"] and pin(file("forecast", ticket)) == row["forecast"]
        packets, forecasts = unpack(file("input", ticket)), unpack(file("forecast", ticket))
        checks = {domain: replay_scores(packet, forecasts[domain], ticket, domain, model, bases[2])
                  for domain, packet in packets.items()}
        return dict(checks=checks, forecast=row["forecast"])

    phase("audit", "seal", work)


def replay_accepted_source(sampler, booked, position_records, ticket, domain, attempt):
    sampler.rng = stream("windows", domain, ticket, attempt)
    for row in sampler.used.values():
        row[:] = bytes(len(row))
    lookup = {section: start for section, start, _, _ in sampler.parts}
    for section, start, width in booked:
        lo = start - lookup[section]
        assert lo >= 0
        sampler.used[section][lo:lo + width] = bytes([1]) * width
    draws = [sampler.draw(width) for width in LENGTHS]
    assert [entry[0] for entry in draws] == position_records
    return [entry[1] for entry in draws]


def replay_cipher(key, ring, packet, answer):
    """Update absolute card positions under W144's inverse-S physical advance."""
    inverse = {destination: origin for origin, destination in enumerate(key["S"])}
    swaps = [dict(zip(pair, reversed(pair))) if pair[0] >= 0 else {} for pair in key["transpositions"]]
    reads = key["read"]
    assert len(set(reads)) == 30 and not set(reads) & {inverse[p] for p in reads}
    phi = {}
    here = 0
    for site in range(83):
        assert here not in phi
        phi[here] = site
        here = inverse[here]
    assert here == 0 and [phi[card] for card in range(83)] == ring["phi"]
    assert sorted(phi[read] for read in reads) == packet["sites"]
    for name, read in enumerate(reads):
        site = phi[read]
        assert swaps[name].get(inverse[read], inverse[read]) not in reads
        x, y = sorted(phi[p] for p in swaps[name]) if swaps[name] else (-1, -1)
        assert [x, y] == [ring["x"][site], ring["y"][site]]
        assert ring["lambda_"][site] == name
        assert packet["mapping"][site] == (-1 if name in packet["hidden_names"] else name)
    tokens = iter(bytes.fromhex(packet["vector"]))
    cells = 0
    for text, cipher in zip(answer["text"], answer["ciphertext"]):
        assert len(text) == len(cipher) and all(a != b for a, b in zip(cipher, cipher[1:]))
        positions = list(range(83))
        for letter, card in zip(text, cipher):
            name = ALPHABET.index(letter)
            p = positions[card]
            assert p == reads[name] and phi[p] == next(tokens)
            swap = swaps[name]
            positions = [swap.get(inverse[p], inverse[p]) for p in positions]
            cells += 1
    assert next(tokens, None) is None and cells == sum(LENGTHS)
    return cells


def grade(packet, answer, report, ring):
    hidden, tables = naming_menu(packet)
    gold = bytes(ALPHABET.index(name) for name in "".join(answer["text"]))
    truth = bytes.fromhex(answer["truth"])
    truth_slot = answer["truth_slot"]
    assert packet["vectors"][truth_slot] == answer["truth"]
    assert len(gold) == len(truth)
    true_names, = (i for i, chart in enumerate(tables) if all(ring["lambda_"][s] == chart[s] for s in packet["sites"]))
    assert bytes(tables[true_names][s] for s in truth) == gold
    expected = Counter(s for s in truth[DONOR] if s in hidden)
    vectors = list(map(bytes.fromhex, packet["vectors"]))
    assert all(Counter(s for s in v[DONOR] if s in hidden) == expected for v in vectors)
    hidden_positions = [i for i, p in enumerate(HOLDOUT) if truth[p] in hidden]
    held_out = bytes(gold[p] for p in HOLDOUT)
    expected_pick = [truth_slot, true_names]
    grades = {}
    for arm, pick in report["picks"].items():
        calls = bytes.fromhex(pick["calls"])
        assert len(calls) == len(HOLDOUT)
        winners = pick["winners"]
        score = report["scores"][arm][truth_slot][true_names]
        grades[arm] = dict(
            exact_joint=winners == [expected_pick], truth_in_tie=expected_pick in winners,
            exact_vector={i for i, _ in winners} == {truth_slot},
            exact_names={n for _, n in winners} == {true_names},
            rank=1 + sum(value > score + TOL for row in report["scores"][arm] for value in row),
            winner_count=len(winners), vector_count=len({i for i, _ in winners}),
            correct=sum(a == b for a, b in zip(calls, held_out)), cells=len(calls),
            called=sum(c != 255 for c in calls),
            hidden_correct=sum(calls[i] == held_out[i] for i in hidden_positions),
            hidden_cells=len(hidden_positions), hidden_called=sum(calls[i] != 255 for i in hidden_positions),
        )
    donors = [v[DONOR] for v in vectors]
    return dict(
        arms=grades, donor_crops=len(set(donors)), truth_donor_multiplicity=donors.count(donors[truth_slot]),
        hidden_sites_present=len(expected),
        donor_distances=[sum(a != b for a, b in zip(v[DONOR], truth[DONOR])) for v in vectors],
        packet_distances=[sum(a != b for a, b in zip(v, truth)) for v in vectors],
        truth_slot=truth_slot, true_names_slot=true_names,
    )


def reveal(digest):
    audit_path = ledger("audit")
    assert pin(audit_path)["sha256"] == digest
    audits = {row["ticket"]: row for row in load(audit_path)["tickets"]}
    preparation = {row["ticket"]: row for row in load(ledger("prepare"))["tickets"]}
    helpers = historical()
    sources = source_replay()
    historical_windows = reserved_positions()
    # Record prior enrolled windows even if a subsequent stage capped.
    for domain, sampler in sources.items():
        sampler.older = historical_windows[domain]

    def work(ticket, _deadline):
        audit_row = audits[ticket]
        prep = preparation[ticket]
        for kind, record in (("answer", prep["answer"]), ("input", prep["input"]), ("forecast", audit_row["forecast"])):
            assert pin(file(kind, ticket)) == record
        packets, report, answers = (unpack(file(kind, ticket)) for kind in ("input", "forecast", "answer"))
        ring, key = answers["ring"], answers["key"]
        assert helpers["ring_key"](key) == ring and helpers["ring_legal"](ring)
        assert key == helpers["single83"](stream("key", ticket, prep["attempts"]), len(ALPHABET))
        rows = {}
        for domain, answer in answers["domains"].items():
            sampler = sources[domain]
            booked = sampler.older + [
                reservation for earlier in range(1, ticket) if preparation[earlier]["status"] == "complete"
                for reservation in unpack(file("answer", earlier))["domains"][domain]["positions"]
            ]
            position_records = answer["positions"]
            assert replay_accepted_source(sampler, booked, position_records, ticket, domain, prep["attempts"]) == answer["text"]
            packet = packets[domain]
            truth_input = dict(packet, vector=answer["truth"])
            physical_cells = replay_cipher(key, ring, truth_input, answer)
            active_site = next(i for i, endpoint in enumerate(ring["x"]) if endpoint >= 0)
            assert all(row["witness"][0] == active_site for row in answer["menu"])
            reencrypt(dict(answer, ring=ring), answer["menu"], helpers)
            order = list(range(10))
            stream("menu", domain, ticket).shuffle(order)
            assert [packet["vectors"][order.index(i)] for i in range(10)] == [
                answer["truth"], *(row["vector"] for row in answer["menu"])
            ]
            rows[domain] = dict(physical_cells=physical_cells * 10, positions=position_records,
                                **grade(packet, answer, report[domain], ring))
        return dict(domains=rows)

    phase("reveal", "audit", work)
    summarize(preparation)


def summarize(preparation):
    reveal_rows = load(ledger("reveal"))["tickets"]
    complete = [row for row in reveal_rows if row["status"] == "complete"]
    aggregates = {}
    for domain in ("prose", "verse"):
        data = [row["domains"][domain] for row in complete]
        menu_totals = Counter()
        for row in preparation.values():
            menu_totals.update({k: v for k, v in row["by_domain"][domain].items() if k != "matched_hist"})
        menu_totals["max_matched"] = max(row["by_domain"][domain]["max_matched"] for row in preparation.values())
        hist = Counter()
        for row in preparation.values():
            hist.update(row["by_domain"][domain]["matched_hist"])
        arm_totals = {}
        for arm in ARMS:
            whole = Counter()
            for row in data:
                whole.update({k: int(v) for k, v in row["arms"][arm].items() if k not in ("rank",)})
            arm_totals[arm] = dict(whole)
        aggregates[domain] = dict(
            enrollment=menu_totals, match_hist=hist, arms=arm_totals,
            selections_with_identical_truth_crop=sum(row["truth_donor_multiplicity"] > 1 for row in data),
            exact_paired_tail=sign_test([
                int(row["arms"]["pairwise"]["exact_joint"]) - int(row["arms"]["full"]["exact_joint"]) for row in data
            ]),
        )
    prose = aggregates["prose"]["arms"]
    net = prose["pairwise"].get("exact_joint", 0) - prose["full"].get("exact_joint", 0)
    no_loss = all(prose["pairwise"].get(key, 0) >= prose["full"].get(key, 0) for key in ("correct", "hidden_correct"))
    verdict = "UNCLEAR" if len(complete) < 18 else "TOOL" if net >= 5 and no_loss else "UNCLEAR" if net >= 5 else "NOTHING"
    manifests = {kind: pin(ledger(kind)) for kind in ("freeze", "prepare", "seal", "basis", "audit", "reveal")}
    data = dict(verdict=verdict, completed=len(complete), net_prose_exact=net, no_loss=no_loss,
                domains=aggregates, manifests=manifests, tickets=reveal_rows,
                enrollment=list(preparation.values()), freeze=load(ledger("freeze")))
    dump(RESULTS / "primary.json", data)
    print("PRIMARY", verdict, len(complete), "pairs", net, "net prose exact", "no loss", no_loss, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("audit", "reveal"))
    parser.add_argument("digest")
    args = parser.parse_args()
    {"audit": audit, "reveal": reveal}[args.step](args.digest)
