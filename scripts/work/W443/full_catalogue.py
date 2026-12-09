"""Re-rank all one-action ring alternatives with the fixed W443 scores."""

import argparse
from collections import Counter
from math import fsum
from pathlib import Path
import time

from protocol import ALPHABET, BULK, FRAME, NOTE, OFFSETS, RESULTS, ROOT, configure_w380, rng, source_books, w380
from run_w443 import certified, control_preference, ledger, limits, read, store, summarize
from donors import named_replay, primary_inputs
from common import TOL
from packets import dump
from replay import naming_menu
from replay443 import LiteralScores, parse_books, replay_controls
from score import tables_for
from scorer import Models, gram_templates, scores_for, select, word_templates

STAGE_CPU = 120.0
STARTS_BY_CELL = [
    range(max(lo, p - 3), min(p + 1, hi - 3))
    for lo, hi in zip(OFFSETS, OFFSETS[1:]) for p in range(lo, hi)
]


def all_vectors(answer, native, encoder, deadline, independent=False):
    configure_w380(answer["genre"])
    ring, truth = answer["ring"], bytes.fromhex(answer["truth"])
    names = answer["hidden_names"]
    hidden = [site for site, name in enumerate(ring["lambda_"]) if name in names]
    exe = ROOT / native["rotated" if independent else "absolute"]["path"]
    _, legal = w380.catalogue(exe, answer["key"], ring, answer["cipher"], truth, hidden, names,
                              encoder, deadline, independent=independent)
    assert w380.sha(b"".join(sorted(legal))) == answer["catalogue_sha256"]
    return legal


def view_set(answer, observer, vectors):
    genre, packet = answer["genre"], answer["packet"]
    mapping = answer["observations"]
    clean = observer[mapping["clean"]]["view"]
    slots = clean["slots"]
    shuffles, shifted = replay_controls(vectors, slots, genre, packet, answer["shift"])
    return dict(clean=dict(clean, vectors=[v.hex() for v in vectors]),
                shuffle=dict(clean, vectors=[v.hex() for v in shuffles]),
                **({"shift": dict(clean, slots=shifted, vectors=[v.hex() for v in vectors])} if answer["shift"] else {}))


def prepare(digest):
    begun = time.monotonic()
    sealed = certified("sealed", digest)
    primary = read(sealed["ready"])
    native = read(primary["freeze"])["native"]
    cap_note = BULK / "catalogue_protocol.md"
    with cap_note.open("xb") as file:
        file.write(NOTE.read_bytes())
    keys = [w380.pin(Path(__file__)), w380.pin(Path(__file__).with_name("donors.py"))]
    protocol = store("catalogue_freeze", dict(note=w380.pin(cap_note), programs=keys,
                                             original_seal=w380.pin(ledger("sealed")), cpu=STAGE_CPU))
    answers, observer = primary_inputs(primary), read(primary["view_pin"])
    encoder = w380.historical()
    disclosures, packets, usage = {}, {}, {}
    for group, answer in answers.items():
        if answer["status"] != "ready":
            continue
        outcome, used = limits(STAGE_CPU, lambda deadline: all_vectors(answer, native, encoder, deadline))
        if outcome is None:
            continue
        vectors = sorted(outcome)
        views = view_set(answer, observer, vectors)
        for role, ob in answer["observations"].items():
            disclosures[ob] = store(f"catalogue-{ob}", dict(group=group, view=views[role]), bulk=True)
        usage[group] = used
        packets[group] = store(f"catalogue-{group}-witnesses", [outcome[v] for v in vectors], bulk=True)
    # Keep only opaque observation IDs and timing IDs in the scorer's input.
    inputs = store("catalogue_ready", dict(freeze=protocol, views=dict(sorted(disclosures.items())), usage=usage,
                                            wall_seconds=time.monotonic() - begun,
                                            witness_commitment=store("catalogue_witnesses", packets, bulk=True)))
    print("catalogue_ready", inputs["sha256"], flush=True)


def diff_counts(reference, alternative):
    delta = Counter(alternative)
    delta.subtract(reference)
    return {fragment: n for fragment, n in delta.items() if n}


class SharedScores:
    def __init__(self, view, models):
        self.charts = tables_for(view)[1]
        self.models = models
        self.ref = bytes.fromhex(view["vectors"][0])
        self.slots = [word for body in view["slots"] for word in body]
        self.slot_membership = {cell: i for i, word in enumerate(self.slots) for cell in word}
        self.slot_refs = [bytes(self.ref[cell] for cell in word) for word in self.slots]
        self.base = scores_for(self.ref, view["slots"], self.charts, models)
        self.grams = {}
        self.words = {}
        reference_words = [self.word(word) for word in self.slot_refs]
        self.attested = [sum(column[j][2] for column in reference_words) for j in range(len(self.charts))]

    def gram(self, fragment):
        if fragment not in self.grams:
            self.grams[fragment] = tuple(self.models.tetragrams.log(fragment.translate(chart)) for chart in self.charts)
        return self.grams[fragment]

    def word(self, fragment):
        if fragment not in self.words:
            names = [fragment.translate(chart) for chart in self.charts]
            accepted = [int(name in self.models.accepted) for name in names]
            frequencies = [self.models.frequency.get(name, 0.0) for name in names]
            self.words[fragment] = tuple((morph, freq, int(bool(freq) and bool(morph)))
                                         for morph, freq in zip(accepted, frequencies))
        return self.words[fragment]

    def differences(self, vector):
        changes = [i for i, (reference, known) in enumerate(zip(self.ref, vector)) if reference != known]
        starts = sorted({start for i in changes for start in STARTS_BY_CELL[i]})
        grams = diff_counts((self.ref[i:i + 4] for i in starts), (vector[i:i + 4] for i in starts))
        touched = sorted({self.slot_membership[i] for i in changes if i in self.slot_membership})
        words = diff_counts((self.slot_refs[i] for i in touched),
                            (bytes(vector[k] for k in self.slots[i]) for i in touched))
        return grams, words

    def rank(self, grams, words):
        gram_columns = [(count, self.gram(gram)) for gram, count in grams.items()]
        word_columns = [(count, self.word(word)) for word, count in words.items()]
        rows = []
        for j, (morph, character, frequency) in enumerate(self.base):
            change_morph = sum(count * column[j][0] for count, column in word_columns)
            change_attested = sum(count * column[j][2] for count, column in word_columns)
            change_freq = fsum(count * column[j][1] for count, column in word_columns)
            change_char = fsum(count * column[j] for count, column in gram_columns) / 1000
            rows.append([morph + change_morph, character + change_char, frequency + change_freq,
                         self.attested[j] + change_attested])
        return rows


def score_view(view, models):
    scorer = SharedScores(view, models)
    rows = [scorer.rank(*scorer.differences(bytes.fromhex(tape))) for tape in view["vectors"]]
    return dict(grid=rows, selections=select([[entry[:3] for entry in row] for row in rows]))


def score(digest):
    begun = time.monotonic()
    ready = certified("catalogue_ready", digest)
    models = Models(source_books())
    rankings, usage = {}, Counter()
    for obs, pin in ready["views"].items():
        item = read(pin)
        group = item["group"]
        left = STAGE_CPU - ready["usage"][group] - usage[group]
        report, used = limits(left, lambda _: score_view(item["view"], models))
        rankings[obs] = store(f"catalogue-score-{obs}", report, bulk=True) if report is not None else None
        usage[group] += used
        print("catalogue-score", obs, "complete" if report is not None else "cap", flush=True)
    pin = store("catalogue_sealed", dict(ready=w380.pin(ledger("catalogue_ready")), ranks=rankings, usage=usage,
                                         wall_seconds=time.monotonic() - begun))
    print("catalogue_sealed", pin["sha256"], flush=True)


def literal_pair(view, raw, chart, audit):
    named = "".join(ALPHABET[chart[v]] for v in raw)
    chars = fsum(audit.character.weight(named[start:start + 4])
                 for lo, hi in zip(OFFSETS, OFFSETS[1:]) for start in range(lo, hi - 3)) / 1000
    words = ["".join(named[cell] for cell in slot) for body in view["slots"] for slot in body]
    evidence = [audit.word(word) for word in words]
    return [sum(m for m, f in evidence), chars, fsum(f for m, f in evidence),
            sum(bool(m) and bool(f) for m, f in evidence)]


def checked_differences(view, scorer, deadline):
    base_grams = gram_templates(scorer.ref)
    base_words = word_templates(scorer.ref, view["slots"])
    for i, tape in enumerate(view["vectors"]):
        raw = bytes.fromhex(tape)
        grams, words = scorer.differences(raw)
        absolute_grams = gram_templates(raw)
        absolute_words = word_templates(raw, view["slots"])
        assert grams == {item: absolute_grams[item] - base_grams[item]
                         for item in absolute_grams.keys() | base_grams.keys()
                         if absolute_grams[item] != base_grams[item]}
        assert words == {item: absolute_words[item] - base_words[item]
                         for item in absolute_words.keys() | base_words.keys()
                         if absolute_words[item] != base_words[item]}
        if i % 16 == 0:
            w380.check(deadline)


def grades(selection, vector, name):
    return {method: dict(cell, exact_name=all(j == name for i, j in cell["winners"]),
                         name_in_tie=any(j == name for i, j in cell["winners"]),
                         exact_pair=cell["winners"] == [[vector, name]])
            for method, cell in selection.items()}


def name_only(grid, vector, gold, mode):
    row = grid[vector]
    if mode == "attested":
        row = [[trained, t, f] for m, t, f, trained in row]
    elif mode == "novel":
        row = [[m - trained, t, f] for m, t, f, trained in row]
    else:
        row = [value[:3] for value in row]
    return grades(select([row]), 0, gold)


def audit_case(answer, observer, views, scores, primary_ranks, witnesses, native, encoder, audit, models, deadline):
    clean = views["clean"]
    vectors = list(map(bytes.fromhex, clean["vectors"]))
    truth = vectors.index(bytes.fromhex(answer["truth"]))
    charts = naming_menu(clean)[1]
    gold, = [j for j, chart in enumerate(charts)
             if all(name == answer["ring"]["lambda_"][site] for site, name in chart.items())]
    independent = all_vectors(answer, native, encoder, deadline, independent=True)
    assert sorted(independent) == vectors
    assert views == view_set(answer, observer, vectors)
    cipher = [[FRAME, *body] for body in answer["cipher"]]
    for vector in vectors:
        assert w380.physical(answer["key"], answer["ring"], vector, independent[vector]) == cipher
    checks = Counter()
    max_error = 0.0
    finalists = set()
    for role, view in views.items():
        sealed = scores[role]
        grid = sealed["grid"]
        selection = select([[entry[:3] for entry in row] for row in grid])
        assert selection == sealed["selections"]
        checked_differences(view, SharedScores(view, models), deadline)
        winners = {tuple(pair) for arm in selection.values() for pair in arm["winners"]}
        finalists.update(winners)
        samples = rng("catalogue-audit", answer["genre"], answer["packet"], role).sample(range(len(vectors) * 120), 24)
        pairs = winners | {divmod(s, 120) for s in samples} | {(truth, gold)}
        for i, j in sorted(pairs):
            expected = literal_pair(view, bytes.fromhex(view["vectors"][i]), charts[j], audit)
            actual = grid[i][j]
            error = max(abs(a - b) for a, b in zip(expected, actual))
            assert error < TOL
            max_error = max(max_error, error)
            checks["literal_scores"] += 4
        original_ob = answer["observations"][role]
        prior = observer[original_ob]["view"]
        for i, vec in enumerate(prior["vectors"]):
            keep = clean["vectors"].index(observer[answer["observations"]["clean"]]["view"]["vectors"][i])
            assert vec == view["vectors"][keep]
            for given, verified in zip(primary_ranks[original_ob]["grid"][i], grid[keep]):
                assert max(abs(p - q) for p, q in zip(given, verified)) < TOL
                checks["primary_overlap"] += 3
    named_replay(dict(answer, witnesses=witnesses), clean, finalists)
    menus = {role: grades(report["selections"], truth, gold) for role, report in scores.items()}
    preferences = {role: control_preference(scores["clean"]["selections"], report["selections"])
                   for role, report in scores.items() if role != "clean"}
    old_obs = answer["observations"]["clean"]
    prior = primary_ranks[old_obs]["grid"]
    prior_truth = observer[old_obs]["view"]["vectors"].index(answer["truth"])
    baseline = grades(select([prior[prior_truth]]), 0, gold)
    grid = scores["clean"]["grid"]
    gold_scores = grid[truth][gold]
    variants = {mode: name_only(grid, truth, gold, mode) for mode in ("full", "attested", "novel")}
    assert baseline == variants["full"] or all(
        baseline[m]["winners"] == variants["full"][m]["winners"] for m in baseline)
    return dict(status="complete", menus=menus, preferences=preferences, oracle_names=variants,
                attested=gold_scores[3], novel=gold_scores[0] - gold_scores[3],
                vectors=len(vectors), candidates=len(vectors) * 120, finalists=len(finalists),
                checked_scores=checks, max_error=max_error)


def reveal(digest):
    begun = time.monotonic()
    seal = certified("catalogue_sealed", digest)
    ready = read(seal["ready"])
    frozen = read(ready["freeze"])
    for pin in frozen["programs"] + [frozen["note"]]:
        assert w380.pin(ROOT / pin["path"]) == pin
    original = read(frozen["original_seal"])
    primary = read(original["ready"])
    primary_ranks = read(original["rankings"])
    native = read(primary["freeze"])["native"]
    observer, answers = read(primary["view_pin"]), primary_inputs(primary)
    witness_pins = read(ready["witness_commitment"])
    books = parse_books()
    audit, models = LiteralScores(books), Models(books)
    encoder = w380.historical()
    rows = []
    for group, answer in answers.items():
        row = dict(genre=answer["genre"], packet=answer["packet"], status="unresolved")
        if group in witness_pins and all(seal["ranks"][ob] is not None for ob in answer["observations"].values()):
            views = {role: read(ready["views"][ob])["view"] for role, ob in answer["observations"].items()}
            scores = {role: read(seal["ranks"][ob]) for role, ob in answer["observations"].items()}
            witnesses = read(witness_pins[group])
            used = ready["usage"][group] + seal["usage"].get(group, 0)
            result, spent = limits(STAGE_CPU - used, lambda deadline: audit_case(
                answer, observer, views, scores, primary_ranks, witnesses, native, encoder, audit, models, deadline))
            if result is not None:
                row.update(result)
            row["cpu"] = used + spent
        rows.append(row)
        print("catalogue-replay", row["genre"], row["packet"], row["status"], flush=True)
    summary = summarize(rows)
    dump(RESULTS / "full_catalogue.json", dict(rows=rows, summary=summary, utc=w380.utc(), freeze=ready["freeze"],
                                               seal=w380.pin(ledger("catalogue_sealed")), stages=dict(
                                                   prepare=ready["wall_seconds"], score=seal["wall_seconds"],
                                                   replay=time.monotonic() - begun)))
    print(summary, flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage", choices=("prepare", "score", "reveal"))
    cli.add_argument("digest")
    args = cli.parse_args()
    {"prepare": prepare, "score": score, "reveal": reveal}[args.stage](args.digest)
