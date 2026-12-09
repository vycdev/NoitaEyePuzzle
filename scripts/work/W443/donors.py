"""Use W380's two-crop score and count its exact name-exposure limit."""

import argparse
from collections import Counter
from itertools import combinations
from math import comb, fsum
from pathlib import Path
import time

from protocol import ALPHABET, BULK, FRAME, NOTE, RESULTS, ROOT, configure_w380, source_books, w380
from run_w443 import certified, control_preference, ledger, limits, read, store, summarize
from packets import dump
from replay import naming_menu
from replay443 import LiteralScores, independent_select, parse_books
from score import tables_for
from scorer import Models, select
from scoring import full_scores
from common import TOL

STAGE_CPU = 60.0
WIDTH = w380.WIDTH
STARTS = [start for _, _, start in w380.WINDOWS]
BITS = [bin(mask).count("1") for mask in range(32)]


def primary_inputs(ready):
    answer_pin = w380.pin(BULK / "answers.json.gz")
    assert answer_pin["sha256"] == ready["answer_commitment"]
    return read(answer_pin)


def choose_geometry(answer, native, encoder, deadline, independent=False):
    genre, packet = answer["genre"], answer["packet"]
    configure_w380(genre)
    key, ring, cipher = answer["key"], answer["ring"], answer["cipher"]
    truth = bytes.fromhex(answer["truth"])
    names = answer["hidden_names"]
    hidden = sorted(site for site, value in enumerate(ring["lambda_"]) if value in names)
    executable = ROOT / native["rotated" if independent else "absolute"]["path"]
    _, legal = w380.catalogue(executable, key, ring, cipher, truth, hidden, names, encoder, deadline,
                              independent=independent)
    assert w380.sha(b"".join(sorted(legal))) == answer["catalogue_sha256"]
    first = w380.selection(legal, hidden, packet, deadline, independent=independent)
    assert first["start"] == answer["placement"]["crop"]
    second = w380.second_crop(first, frozenset(hidden), deadline, independent=independent)
    return [first["start"], second["start"]] if second is not None else None


def crop_slots(slots, starts):
    constrained = []
    for words in slots:
        constrained.extend(word for word in words if any(s <= word[0] and word[-1] < s + WIDTH for s in starts))
    return constrained


def metadata(ready):
    return read(ready["freeze"])["native"]


def prepare(digest):
    begun = time.monotonic()
    ready = certified("ready", digest)
    native = metadata(ready)
    note = BULK / "donor_protocol.md"
    with note.open("xb") as file:
        file.write(NOTE.read_bytes())
    protocol = store("donor_freeze", dict(note=w380.pin(note), script=w380.pin(Path(__file__)),
                                          primary=w380.pin(ledger("ready")), cpu=STAGE_CPU))
    encoder = w380.historical()
    answers = primary_inputs(ready)
    observer = read(ready["view_pin"])
    geometry, usage = {}, {}
    for group, answer in answers.items():
        if answer["status"] != "ready":
            continue
        outcome, used = limits(STAGE_CPU, lambda deadline: (
            True, choose_geometry(answer, native, encoder, deadline)))
        geometry[group] = outcome[1] if outcome else None
        usage[group] = dict(seconds=used, capped=outcome is None)
    views = {obs: dict(item, starts=geometry[item["group"]]) for obs, item in observer.items()
             if geometry[item["group"]] is not None}
    pin = store("donor_views", views, bulk=True)
    ready_pin = store("donor_ready", dict(freeze=protocol, views=pin, geometry=geometry, usage=usage,
                                           wall_seconds=time.monotonic() - begun))
    print("donor_ready", ready_pin["sha256"], flush=True)


def score_donors(view, starts, models):
    tables = tables_for(view)[1]
    crop_scores = {}
    slots = crop_slots(view["slots"], starts)
    grid = []
    for tape in view["vectors"]:
        vector = bytes.fromhex(tape)
        crops = [vector[start:start + WIDTH] for start in starts]
        for crop in crops:
            if crop not in crop_scores:
                crop_scores[crop] = full_scores(crop, tables, models.tetragrams)
        words = [bytes(vector[i] for i in slot) for slot in slots]
        row = []
        for j, table in enumerate(tables):
            named = [word.translate(table) for word in words]
            row.append([sum(word in models.accepted for word in named),
                        fsum(crop_scores[crop][j] for crop in crops) / 2,
                        fsum(models.frequency.get(word, 0) for word in named)])
        grid.append(row)
    return dict(grid=grid, selections=select(grid))


def score(digest):
    begun = time.monotonic()
    ready = certified("donor_ready", digest)
    models = Models(source_books())
    grids, usage = {}, Counter()
    for obs, ticket in read(ready["views"]).items():
        group = ticket["group"]
        limit = STAGE_CPU - ready["usage"][group]["seconds"] - usage[group]
        grid, used = limits(limit, lambda _: score_donors(ticket["view"], ticket["starts"], models))
        grids[obs] = grid
        usage[group] += used
    pin = store("donor_grids", grids, bulk=True)
    sealed = store("donor_sealed", dict(ready=w380.pin(ledger("donor_ready")), grids=pin,
                                       usage=usage, wall_seconds=time.monotonic() - begun))
    print("donor_sealed", sealed["sha256"], flush=True)


def audit_donors(view, starts, audit, sealed):
    charts = naming_menu(view)[1]
    covered = [frozenset(range(s, s + WIDTH)) for s in starts]
    slots = [word for body in view["slots"] for word in body
             if any(crop.issuperset(word) for crop in covered)]
    rows = []
    max_error = 0.0
    count = 0
    for i, raw in enumerate(view["vectors"]):
        vector = bytes.fromhex(raw)
        for j, chart in enumerate(charts):
            text = "".join(ALPHABET[chart[v]] for v in vector)
            grams = [text[k:k + 4] for start in starts for k in range(start, start + WIDTH - 3)]
            char_score = fsum(audit.character.weight(gram) for gram in grams) / 58
            words = [audit.word("".join(text[k] for k in word)) for word in slots]
            morph_score = sum(m for m, f in words)
            freq_score = fsum(f for m, f in words)
            original = sealed["grid"][i][j]
            assert original[0] == morph_score
            max_error = max(max_error, abs(original[1] - char_score), abs(original[2] - freq_score))
            count += 3
            rows.append((i, j, morph_score, char_score, freq_score))
    assert max_error < TOL
    selection = independent_select(rows)
    for method, result in selection.items():
        assert result["winners"] == sealed["selections"][method]["winners"]
    return selection, max_error, count


def exposure(vector, hidden, first, starts):
    """Audit the combinatorial opportunity to distinguish all chart names."""
    tags = {site: 1 << rank for rank, site in enumerate(hidden)}
    masks = []
    for offset in STARTS:
        mask = 0
        for val in vector[offset:offset + WIDTH]:
            mask |= tags.get(val, 0)
        masks.append(mask)
    walk = {start: 0 for start in STARTS}
    start_set = set(STARTS)
    for rank, site in enumerate(hidden):
        for index, value in enumerate(vector):
            if value == site:
                for start in range(max(0, index - WIDTH + 1), index + 1):
                    if start in start_set:
                        walk[start] |= 1 << rank
    assert list(walk.values()) == masks
    pairs = [0] * 6
    for (a, mask_a), (b, mask_b) in combinations(zip(STARTS, masks), 2):
        if b >= a + WIDTH:
            pairs[BITS[mask_a | mask_b]] += 1
    histogram = Counter(masks)
    alternate = [0] * 6
    for mask, n in histogram.items():
        alternate[BITS[mask]] += comb(n, 2)
    for (a, n_a), (b, n_b) in combinations(histogram.items(), 2):
        alternate[BITS[a | b]] += n_a * n_b
    for i, (start, mask) in enumerate(zip(STARTS, masks)):
        for j in range(i + 1, min(len(STARTS), i + WIDTH)):
            if STARTS[j] >= start + WIDTH:
                break
            alternate[BITS[mask | masks[j]]] -= 1
    widths = w380.LENGTHS
    across = sum((a - WIDTH + 1) * (b - WIDTH + 1) for a, b in combinations(widths, 2))
    within = sum(comb(width - 2 * WIDTH + 2, 2) for width in widths)
    assert alternate == pairs and sum(pairs) == across + within
    anchored = Counter(BITS[walk[first] | mask] for start, mask in walk.items() if abs(first - start) >= WIDTH)
    independent_anchored = Counter(BITS[walk[first] | masks[i]]
                                   for i, start in enumerate(STARTS) if start + WIDTH <= first or start >= first + WIDTH)
    assert anchored == independent_anchored
    return dict(single=[sum(BITS[m] == i for m in masks) for i in range(6)], pairs=pairs,
                anchored=[anchored[i] for i in range(6)], seen=BITS[walk[starts[0]] | walk[starts[1]]] if starts else None)


def named_replay(answer, view, finalists):
    key, ring = answer["key"], answer["ring"]
    cipher = [[FRAME, *body] for body in answer["cipher"]]
    charts = naming_menu(view)[1]
    for i, j in finalists:
        chart = charts[j]
        ordered = sorted(view["sites"], key=chart.__getitem__)
        old_names = [ring["lambda_"][s] for s in ordered]
        changed_key = dict(key, read=[key["read"][n] for n in old_names],
                           transpositions=[key["transpositions"][n] for n in old_names])
        changed_ring = dict(ring, lambda_=[chart.get(s, -1) for s in range(83)])
        assert w380.physical(changed_key, changed_ring, bytes.fromhex(view["vectors"][i]),
                             answer["witnesses"][i]) == cipher


def grade(answer, ranked, views, geometry, native, encoder, audit, deadline):
    other = choose_geometry(answer, native, encoder, deadline, independent=True)
    assert other == geometry
    truth = bytes.fromhex(answer["truth"])
    hidden = [s for s, n in enumerate(answer["ring"]["lambda_"]) if n in answer["hidden_names"]]
    first = answer["placement"]["crop"]
    reach = exposure(truth, hidden, first, geometry)
    if geometry is None:
        return dict(status="no-donor", exposure=reach)
    decisions, errors, checks = {}, [], 0
    for role, view in views.items():
        decisions[role], error, count = audit_donors(view, geometry, audit, ranked[role])
        errors.append(error)
        checks += count
        w380.check(deadline)
    clean = views["clean"]
    vector_idx = clean["vectors"].index(answer["truth"])
    charts = naming_menu(clean)[1]
    gold, = [j for j, chart in enumerate(charts)
             if all(n == answer["ring"]["lambda_"][s] for s, n in chart.items())]
    finalists = {tuple(pair) for results in decisions.values() for cell in results.values()
                 for pair in cell["winners"]}
    named_replay(answer, clean, finalists)
    menus = {role: {method: dict(cell, exact_name=all(j == gold for i, j in cell["winners"]),
                                 exact_pair=cell["winners"] == [[vector_idx, gold]],
                                 name_in_tie=any(j == gold for i, j in cell["winners"]))
                    for method, cell in results.items()} for role, results in decisions.items()}
    preferences = {role: control_preference(decisions["clean"], cell) for role, cell in decisions.items()
                   if role != "clean"}
    return dict(status="complete", menus=menus, preferences=preferences, exposure=reach, starts=geometry,
                finalists=len(finalists), comparisons=checks, maximum_score_error=max(errors),
                complete_words=len(crop_slots(clean["slots"], geometry)))


def reveal(digest):
    begun = time.monotonic()
    seal = certified("donor_sealed", digest)
    ready = read(seal["ready"])
    frozen = read(ready["freeze"])
    for pin in (frozen["script"], frozen["note"]):
        assert w380.pin(ROOT / pin["path"]) == pin
    primary = read(frozen["primary"])
    answers = primary_inputs(primary)
    native = metadata(primary)
    audit = LiteralScores(parse_books())
    encoder = w380.historical()
    tickets = read(ready["views"])
    grids = read(seal["grids"])
    rows = []
    for group, answer in answers.items():
        row = dict(genre=answer["genre"], packet=answer["packet"], status="unresolved")
        if answer["status"] == "ready" and not ready["usage"][group]["capped"]:
            geometry = ready["geometry"][group]
            tagged = answer["observations"] if geometry is not None else {}
            ranked = {role: grids[obs] for role, obs in tagged.items()}
            views = {role: tickets[obs]["view"] for role, obs in tagged.items()}
            used = ready["usage"][group]["seconds"] + seal["usage"].get(group, 0.0)
            if all(grid is not None for grid in ranked.values()):
                outcome, spent = limits(STAGE_CPU - used, lambda deadline: grade(
                    answer, ranked, views, geometry, native, encoder, audit, deadline))
                if outcome is not None:
                    row.update(outcome)
                row["cpu"] = used + spent
        print("donors", row["genre"], row["packet"], row["status"], flush=True)
        rows.append(row)
    summary = summarize(rows)
    dump(RESULTS / "donors.json", dict(utc=w380.utc(), rows=rows, summary=summary, freeze=ready["freeze"],
                                      seal=w380.pin(ledger("donor_sealed")), stages=dict(
                                          prepare=ready["wall_seconds"], score=seal["wall_seconds"],
                                          reveal=time.monotonic() - begun)))
    print(summary, flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage", choices=("prepare", "score", "reveal"))
    cli.add_argument("digest")
    args = cli.parse_args()
    {"prepare": prepare, "score": score, "reveal": reveal}[args.stage](args.digest)
