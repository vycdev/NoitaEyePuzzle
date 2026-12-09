"""Fresh chart-only test with sparse, observable coverage of the five hidden sites."""

import argparse
from collections import Counter
from math import fsum
from pathlib import Path
import time

from protocol import (
    ALPHABET, BULK, BookDraws, GENRES, KEY_TRIES, LENGTHS, NOTE, PACKETS, RESULTS, ROOT,
    rare_names, rng, shifted_slots, shuffled_order, source_books, w380, word_slots,
)
from run_w443 import certified, control_preference, ledger, limits, read, store, summarize
from donors import primary_inputs
from common import TOL
from packets import dump
from replay import naming_menu
from replay443 import LiteralScores, independent_select, literal_slots, parse_books, replay_controls, ring_replay
from score import tables_for
from scorer import Models, select

STAGE_CPU = 60.0
ARMS = ("sparse", "all")


def stream(*items):
    return rng("limited", *items)


def make_source(books, previous, encoder, independent=False):
    genre, packet = previous["genre"], previous["packet"]
    sections = books[genre]
    parts = [(s, 0, sections[s - 1]) for s in previous["assigned"]]
    sampler = BookDraws(parts, previous["positions"], genre, independent=independent)
    positions, text = sampler.draw(LENGTHS, stream("windows", genre, packet))
    if text is None:
        return positions, None
    names = rare_names(books["verse"][:16], text)
    w380.design.rng = stream
    for tries in range(1, KEY_TRIES + 1):
        key, ring, truth, cipher, _ = w380.design.plant(encoder, text, names, genre, f"{packet}:{tries}")
        if not any(w380.framing(cipher).values()):
            return positions, dict(key=key, ring=ring, truth=truth.hex(), cipher=cipher, names=names, tries=tries,
                                   positions=positions, genre=genre, packet=packet,
                                   witnesses=[None])
    return positions, None


def choices(vector, slots, hidden, genre, packet):
    hidden_bits = {site: 1 << i for i, site in enumerate(hidden)}
    pool = []
    for body, words in enumerate(slots):
        for word in words:
            sites = [vector[i] for i in word if vector[i] in hidden_bits]
            if len(word) >= 4 and sites:
                mask = sum(hidden_bits[site] for site in set(sites))
                pool.append((body, word, len(sites), mask))
    seeded = list(range(len(pool)))
    stream("cover", genre, packet).shuffle(seeded)
    return pool, seeded


def add_word(cost, rank, occurrences, letters):
    return cost[0] + occurrences, cost[1] + 1, cost[2] + letters, tuple(sorted((*cost[3], rank)))


def cover(pool, order, independent=False):
    zero = (0, 0, 0, ())
    states = {0: zero}
    ranks = range(len(order))
    if independent:
        # A reverse recurrence maps remaining labels to a minimal completion.
        for rank in reversed(ranks):
            _, word, hits, mask = pool[order[rank]]
            next_states = states.copy()
            for need in range(1, 32):
                tail = states.get(need & ~mask)
                if tail is not None:
                    cost = add_word(tail, rank, hits, len(word))
                    next_states[need] = min(cost, next_states.get(need, cost))
            states = next_states
    else:
        for rank in ranks:
            _, word, hits, mask = pool[order[rank]]
            next_states = states.copy()
            for have, prefix in states.items():
                state = have | mask
                cost = add_word(prefix, rank, hits, len(word))
                next_states[state] = min(cost, next_states.get(state, cost))
            states = next_states
    return states.get(31)


def cover_oracle():
    draw = stream("tiny-cover")
    tested = 0
    for _ in range(64):
        size = draw.randrange(1, 11)
        pool = [(0, range(draw.randrange(4, 9)), draw.randrange(1, 6), draw.randrange(1, 32))
                for _ in range(size)]
        order = list(range(size))
        draw.shuffle(order)
        complete = []
        for subset in range(1 << size):
            mask = 0
            occurrences = letters = 0
            ranks = []
            for rank, i in enumerate(order):
                if subset & (1 << rank):
                    _, word, hits, labels = pool[i]
                    mask |= labels
                    occurrences += hits
                    letters += len(word)
                    ranks.append(rank)
            if mask == 31:
                complete.append((occurrences, len(ranks), letters, tuple(ranks)))
            tested += 1
        expected = min(complete, default=None)
        assert cover(pool, order) == cover(pool, order, independent=True) == expected
    return tested


def lay_out(pool, indices):
    body_slots = [[] for _ in LENGTHS]
    for i in sorted(indices):
        body, word, hits, mask = pool[i]
        body_slots[body].append(word)
    return body_slots


def shaped_views(answer, slots, shifted, independent=False):
    genre, packet = answer["genre"], answer["packet"]
    ring, names = answer["ring"], answer["names"]
    vector = bytes.fromhex(answer["truth"])
    hidden = [p for p, n in enumerate(ring["lambda_"]) if n in names]
    pool, order = choices(vector, slots, hidden, genre, packet)
    cost = cover(pool, order, independent)
    if cost is None:
        return {}, None
    arms = dict(sparse=lay_out(pool, [order[r] for r in cost[3]]), all=lay_out(pool, range(len(pool))))
    chart = dict(language="FI", sites=[p for p, used in enumerate(ring["bank"]) if used],
                 hidden_names=names, mapping=w380.disclose(ring, names), vectors=[answer["truth"]])
    views = {}
    for arm, words in arms.items():
        tag = f"limited:{genre}:{arm}"
        flat = [word for body in words for word in body]
        view = dict(chart, grams=flat, words=flat)
        if independent:
            shuffled, _ = replay_controls([vector], words, tag, packet, False)
            _, cuts = replay_controls([vector], [flat], tag, packet, shifted)
            shuffle = shuffled[0]
        else:
            positions = shuffled_order(words, tag, packet)
            shuffle = bytes(vector[i] for i in positions)
            cuts = shifted_slots([flat], tag, packet) if shifted else []
        sets = dict(clean=view, shuffle=dict(view, vectors=[shuffle.hex()]))
        if shifted:
            sets["shift"] = dict(view, words=cuts[0])
        views[arm] = sets
    return views, list(cost[:3]) + [list(cost[3])]


def prepare(digest):
    begun = time.monotonic()
    primary = certified("ready", digest)
    old = primary_inputs(primary)
    note = BULK / "limited_protocol.md"
    with note.open("xb") as file:
        file.write(NOTE.read_bytes())
    frozen = store("limited_freeze", dict(note=w380.pin(note), script=w380.pin(Path(__file__)),
                                         primary=w380.pin(ledger("ready")), cpu=STAGE_CPU))
    books = source_books()
    encoder = w380.historical()
    shifted = {genre: set(stream("shift-packets", genre).sample(range(1, PACKETS + 1), 8)) for genre in GENRES}
    labels = [f"n{i:03}" for i in range(len(old))]
    stream("packets").shuffle(labels)
    data, answers, elapsed = [], {}, {}
    for label, (old_id, previous) in zip(labels, old.items()):
        genre, packet = previous["genre"], previous["packet"]
        shifts = packet in shifted[genre]

        def build(_):
            positions, answer = make_source(books, previous, encoder)
            if answer is None:
                return positions, None, {}, None
            slots = word_slots(books[genre], positions, [books[genre][section - 1][start:start + width]
                                                        for section, start, width in positions])
            views, cost = shaped_views(answer, slots, shifts)
            return positions, answer, views, cost

        outcome, used = limits(STAGE_CPU, build)
        elapsed[label] = used
        if outcome is None:
            answers[label] = dict(genre=genre, packet=packet, old_id=old_id, status="prepare-cpu-cap")
            continue
        positions, answer, views, cost = outcome
        status = "ready" if views else "coverage-failed" if answer is not None else "source-or-frame-cap"
        answers[label] = dict(genre=genre, packet=packet, old_id=old_id, status=status, shifts=shifts,
                              known=answer, positions=positions, observations={}, cost=cost)
        data.extend((label, arm, role, view) for arm, sets in views.items() for role, view in sets.items())
    stream("observation-identifiers").shuffle(data)
    views = {}
    for i, (label, arm, role, view) in enumerate(data):
        ticket = f"l{i:03}"
        views[ticket] = dict(group=label, view=view)
        answers[label]["observations"].setdefault(arm, {})[role] = ticket
    evaluator = store("limited_answers", answers, bulk=True)
    view_pin = store("limited_views", views, bulk=True)
    ready = store("limited_ready", dict(freeze=frozen, view_pin=view_pin, evaluator_sha256=evaluator["sha256"],
                                        spent=elapsed, wall_seconds=time.monotonic() - begun))
    print("limited_ready", ready["sha256"], flush=True)


def score_part(view, models):
    vector = bytes.fromhex(view["vectors"][0])
    slots = [bytes(vector[i] for i in word) for word in view["words"]]
    grams = [bytes(vector[i] for i in word[k:k + 4]) for word in view["grams"] for k in range(len(word) - 3)]
    assert grams
    grid = []
    for chart in tables_for(view)[1]:
        words = [raw.translate(chart) for raw in slots]
        grid.append([sum(word in models.accepted for word in words),
                     fsum(models.tetragrams.log(gram.translate(chart)) for gram in grams) / len(grams),
                     fsum(models.frequency.get(word, 0.0) for word in words)])
    return dict(grid=grid, selections=select([grid]))


def score(digest):
    begun = time.monotonic()
    ready = certified("limited_ready", digest)
    models = Models(source_books())
    grids, spent = {}, Counter()
    for ticket, item in read(ready["view_pin"]).items():
        group = item["group"]
        left = STAGE_CPU - ready["spent"][group] - spent[group]
        result, usage = limits(left, lambda _: score_part(item["view"], models))
        grids[ticket] = result
        spent[group] += usage
    reports = store("limited_grids", grids, bulk=True)
    seal = store("limited_sealed", dict(ready=w380.pin(ledger("limited_ready")), grids=reports,
                                        spent=spent, wall_seconds=time.monotonic() - begun))
    print("limited_sealed", seal["sha256"], flush=True)


def audit_part(view, original, audit):
    vector = bytes.fromhex(view["vectors"][0])
    charts = naming_menu(view)[1]
    literals = []
    masks = [0] * len(view["words"])
    max_error = 0.0
    for j, chart in enumerate(charts):
        decoded = "".join(ALPHABET[chart[v]] for v in vector)
        gram_words = ["".join(decoded[i] for i in word) for word in view["grams"]]
        grams = [word[k:k + 4] for word in gram_words for k in range(len(word) - 3)]
        char_score = fsum(audit.character.weight(gram) for gram in grams) / len(grams)
        observations = [audit.word("".join(decoded[i] for i in word)) for word in view["words"]]
        morph = sum(m for m, f in observations)
        freq = fsum(f for m, f in observations)
        for i, (hit, _) in enumerate(observations):
            masks[i] |= hit << j
        row = original["grid"][j]
        max_error = max(max_error, *(abs(a - b) for a, b in zip(row, (morph, char_score, freq))))
        literals.append((0, j, morph, char_score, freq))
    assert max_error < TOL
    selection = independent_select(literals)
    for method, result in selection.items():
        assert result["winners"] == original["selections"][method]["winners"]
    return selection, masks, max_error


def audit_packet(previous, original, views, reports, books, encoder, audit, deadline):
    positions, answer = make_source(books, previous, encoder, independent=True)
    assert positions == original["positions"] and answer == original["known"]
    if answer is None:
        return {arm: dict(status="source-or-frame-cap") for arm in ARMS}
    for section, offset, width in positions:
        assert all(section != s or offset + width <= a or a + w <= offset for s, a, w in previous["positions"])
    slots = literal_slots(books[answer["genre"]], positions)
    flat = "".join(books[answer["genre"]][s - 1][a:a + n] for s, a, n in positions)
    assert "".join(ALPHABET[answer["ring"]["lambda_"][i]] for i in bytes.fromhex(answer["truth"])) == flat
    rebuilt, cost = shaped_views(answer, slots, original["shifts"], independent=True)
    assert rebuilt == views and cost == original["cost"]
    if not views:
        return {arm: dict(status="coverage-failed") for arm in ARMS}
    charts = naming_menu(views["sparse"]["clean"])[1]
    gold, = [j for j, chart in enumerate(charts)
             if all(n == answer["ring"]["lambda_"][p] for p, n in chart.items())]
    output = {}
    finalists = set()
    full_mask = (1 << len(charts)) - 1
    for arm, view_set in views.items():
        decisions = {}
        max_error = 0
        masks = []
        for role, view in view_set.items():
            decisions[role], seen, err = audit_part(view, reports[arm][role], audit)
            if role == "clean":
                masks = seen
            max_error = max(max_error, err)
            finalists.update(tuple(pair) for cell in decisions[role].values() for pair in cell["winners"])
        menus = {role: {method: dict(cell, exact_name=cell["winners"] == [[0, gold]],
                                     exact_pair=cell["winners"] == [[0, gold]],
                                     name_in_tie=[0, gold] in cell["winners"])
                        for method, cell in options.items()} for role, options in decisions.items()}
        preferences = {role: control_preference(decisions["clean"], cell) for role, cell in decisions.items()
                       if role != "clean"}
        main_view = view_set["clean"]
        shifts = sum(a[-1] != b[-1] for a, b in zip(main_view["words"], view_set["shift"]["words"])) if "shift" in view_set else None
        output[arm] = dict(status="complete", menus=menus, preferences=preferences, words=len(masks),
                           letters=sum(map(len, main_view["words"])),
                           tetragrams=sum(len(word) - 3 for word in main_view["grams"]), moved_cuts=shifts,
                           sensitive=sum(mask not in (0, full_mask) for mask in masks),
                           any_chart=sum(bool(mask) for mask in masks),
                           gold_matches=sum(bool(mask & (1 << gold)) for mask in masks),
                           wrong_only=sum(bool(mask) and not mask & (1 << gold) for mask in masks),
                           maximum_error=max_error)
    assert ring_replay(answer, views["sparse"]["clean"], finalists, [None]) == 120
    w380.check(deadline)
    return output


def reveal(digest):
    begun = time.monotonic()
    sealed = certified("limited_sealed", digest)
    ready = read(sealed["ready"])
    frozen = read(ready["freeze"])
    for pin in (frozen["script"], frozen["note"]):
        assert w380.pin(ROOT / pin["path"]) == pin
    primary = read(frozen["primary"])
    pin = w380.pin(BULK / "limited_answers.json.gz")
    assert pin["sha256"] == ready["evaluator_sha256"]
    previous, answers = primary_inputs(primary), read(pin)
    views, reports = read(ready["view_pin"]), read(sealed["grids"])
    books = parse_books()
    encoder = w380.historical()
    audit = LiteralScores(books)
    rows = {arm: [] for arm in ARMS}
    for label, answer in answers.items():
        obs = answer.get("observations", {})
        cases = {arm: {role: views[ticket]["view"] for role, ticket in tags.items()} for arm, tags in obs.items()}
        ranks = {arm: {role: reports[ticket] for role, ticket in tags.items()} for arm, tags in obs.items()}
        used = ready["spent"][label] + sealed["spent"].get(label, 0)
        result, spent = None, 0
        if answer["status"] != "prepare-cpu-cap" and all(row is not None for arm in ranks.values() for row in arm.values()):
            result, spent = limits(STAGE_CPU - used, lambda deadline: audit_packet(
                previous[answer["old_id"]], answer, cases, ranks, books, encoder, audit, deadline))
        for arm in ARMS:
            row = dict(packet=answer["packet"], genre=answer["genre"], cost=answer.get("cost"),
                       positions=answer.get("positions"), cpu=used + spent)
            row.update(result[arm] if result is not None else dict(status="unresolved"))
            rows[arm].append(row)
    stats = {arm: summarize(cases) for arm, cases in rows.items()}
    for arm, cases in rows.items():
        report = stats[arm]
        for genre, cell in report["genres"].items():
            unavailable = Counter(row["status"] for row in cases if row["genre"] == genre)
            cell["coverage_failures"] = unavailable["coverage-failed"]
            cell["unresolved"] = PACKETS - unavailable["complete"] - unavailable["coverage-failed"]
        allowed = max(report["false_preferences"].values()) <= 2
        attainable = all(cell["gain"] + cell["unresolved"] >= 4 for cell in report["genres"].values())
        report["passed"] = allowed and all(cell["gain"] >= 4 and not cell["unresolved"]
                                           for cell in report["genres"].values())
        any_unresolved = any(cell["unresolved"] for cell in report["genres"].values())
        report["verdict"] = "TOOL" if report["passed"] else "UNCLEAR" if allowed and attainable and any_unresolved else "NOTHING"
    oracle = cover_oracle()
    dump(RESULTS / "limited.json", dict(rows=rows, summary=stats, utc=w380.utc(), freeze=ready["freeze"], answer=pin,
                                      tiny_cover_subsets=oracle,
                                      seal=w380.pin(ledger("limited_sealed")), stages=dict(
                                          prepare=ready["wall_seconds"], score=sealed["wall_seconds"],
                                          reveal=time.monotonic() - begun)))
    print(stats, flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage", choices=("prepare", "score", "reveal"))
    cli.add_argument("digest")
    args = cli.parse_args()
    {"prepare": prepare, "score": score, "reveal": reveal}[args.stage](args.digest)
