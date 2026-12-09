"""Freeze, prepare, seal, and independently grade the W443 comparison."""

import argparse
from collections import Counter
from pathlib import Path
import sys
import time

from protocol import (
    ALPHABET, BULK, CASE_CPU, CONTROLS, FRAME, GENRES, KEY_TRIES, LENGTHS, METHODS, NOTE, PACKETS,
    PINNED, RESULTS, ROOT, SEED, configure_w380, draw, groups, rare_names, rng, shifted_slots,
    shuffled_order, source_books, tickets, w380, word_slots,
)
from common import TOL, TicketCap, cap
from packets import dump
from replay import naming_menu
from replay443 import LiteralScores, literal_slots, parse_books, replay_controls, ring_replay
from scorer import Models, score_view


def ledger(stage):
    return BULK / f"{stage}.json"


def store(stage, data, bulk=False):
    path = BULK / f"{stage}.json.gz" if bulk else ledger(stage)
    if bulk:
        w380.pack(path, data)
    else:
        dump(path, dict(data, utc=w380.utc()))
    return w380.pin(path)


def read(pin):
    path = ROOT / pin["path"]
    assert w380.pin(path) == pin, path
    return w380.unpack(path) if path.suffix == ".gz" else w380.load(path)


def certified(stage, digest):
    pin = w380.pin(ledger(stage))
    assert pin["sha256"] == digest
    return read(pin)


def freeze(native):
    protocol = BULK / "primary_protocol.md"
    with protocol.open("xb") as handle:
        handle.write(NOTE.read_bytes())
    imports = {Path(module.__file__).resolve() for module in list(sys.modules.values())
               if getattr(module, "__file__", None)}
    files = {path for path in imports if path.is_relative_to(ROOT / "scripts")}
    files.update(Path(__file__).parent / name for name in ("run_w443.py", "replay443.py", "scorer.py"))
    files.update(ROOT / path for path in w380.RETOOL)
    files.update(ROOT / f"scripts/work/W338/{source}" for source in ("reference.cpp", "fibre.cpp"))
    return store("freeze", dict(note=w380.pin(protocol), files=[w380.pin(path) for path in sorted(files | set(PINNED))],
                                native=native, seed=SEED, key_tries=KEY_TRIES, packet_cpu=CASE_CPU,
                                lengths=LENGTHS, packets_per_genre=PACKETS, python=sys.version))


def limits(seconds, operation):
    before = w380.cpu()
    try:
        with cap(seconds):
            output = operation(before + seconds)
            w380.check(before + seconds)
    except (TicketCap, w380.Cap):
        output = None
    return output, w380.cpu() - before


def first_frame(encoder, text, names, genre, packet):
    configure_w380(genre)
    rejects = []
    for attempt in range(1, KEY_TRIES + 1):
        key, ring, truth, cipher, hidden = w380.design.plant(encoder, text, names, genre, f"{packet}:{attempt}")
        frame = w380.framing(cipher)
        if not any(frame.values()):
            return (key, ring, truth, cipher, hidden), rejects
        rejects.append(frame)
    return None, rejects


def build(books, genre, packet, assigned, shift, native, encoder, deadline):
    sections = books[genre]
    positions, text = draw(sections, genre, packet, assigned)
    base = dict(genre=genre, packet=packet, assigned=assigned, shift=shift, positions=positions)
    if text is None:
        return dict(base, status="source-cap"), {}
    names = rare_names(books["verse"][:16], text)
    planted, rejects = first_frame(encoder, text, names, genre, packet)
    base.update(rejected_frames=rejects, hidden_names=names)
    if planted is None:
        return dict(base, status="frame-cap"), {}
    key, ring, truth, cipher, hidden = planted
    counts, witnesses = w380.catalogue(ROOT / native["absolute"]["path"], key, ring, cipher, truth,
                                      hidden, names, encoder, deadline)
    vectors, placement = groups(witnesses, truth, hidden, genre, packet, deadline)
    slots = word_slots(sections, positions, text)
    chart_input = dict(language="FI", sites=[s for s, member in enumerate(ring["bank"]) if member],
                       hidden_names=names, mapping=w380.disclose(ring, names))
    clean = dict(chart_input, slots=slots, vectors=[v.hex() for v in vectors])
    order = shuffled_order(slots, genre, packet)
    shuffle = dict(clean, vectors=[bytes(v[i] for i in order).hex() for v in vectors])
    views = dict(clean=clean, shuffle=shuffle)
    if shift:
        views["shift"] = dict(clean, slots=shifted_slots(slots, genre, packet))
    answer = dict(base, status="ready", key=key, ring=ring, cipher=cipher, truth=truth.hex(),
                  witnesses=[witnesses[v] for v in vectors], catalogue_counts=counts,
                  catalogue_sha256=w380.sha(b"".join(sorted(witnesses))), placement=placement)
    return answer, views


def prepare():
    begun = time.monotonic()
    configure_w380(GENRES[0])
    programs = w380.native_tools()
    frozen = freeze(programs)
    books = source_books()
    encoder = w380.historical()
    plans = list(tickets())
    opaque = [f"g{i:03}" for i in range(len(plans))]
    rng("group-identifiers").shuffle(opaque)
    answers, views, time_used = {}, [], {}
    for group, (genre, packet, assigned, shift) in zip(opaque, plans):
        def operation(deadline):
            return build(books, genre, packet, assigned, shift, programs, encoder, deadline)
        outcome, used = limits(CASE_CPU, operation)
        if outcome is None:
            answer = dict(genre=genre, packet=packet, assigned=assigned, shift=shift, status="prepare-cpu-cap")
            roles = {}
        else:
            answer, roles = outcome
        answers[group] = dict(answer, cpu=dict(prepare=used), observations={})
        views.extend((group, role, view) for role, view in roles.items())
        time_used[group] = used
        print("prepare", genre, packet, answer["status"], f"{used:.2f} CPU s", flush=True)
    rng("observation-identifiers").shuffle(views)
    observer = {}
    for i, (group, role, view) in enumerate(views, 1):
        observation = f"t{i:03}"
        observer[observation] = dict(group=group, view=view)
        answers[group]["observations"][role] = observation
    answer_pin = store("answers", answers, bulk=True)
    view_pin = store("views", observer, bulk=True)
    ready = store("ready", dict(freeze=frozen, view_pin=view_pin, answer_commitment=answer_pin["sha256"],
                                time_used=time_used, wall_seconds=time.monotonic() - begun))
    print("ready", ready["sha256"], flush=True)


def score(digest):
    begun = time.monotonic()
    ready = certified("ready", digest)
    models = Models(source_books())
    rankings, usage = {}, Counter()
    for obs, disclosure in read(ready["view_pin"]).items():
        group, view = disclosure["group"], disclosure["view"]
        remaining = CASE_CPU - ready["time_used"][group] - usage[group]
        result, spent = limits(remaining, lambda _: score_view(view, models))
        rankings[obs] = result
        usage[group] += spent
    rank_pin = store("rankings", rankings, bulk=True)
    seal = store("sealed", dict(ready=w380.pin(ledger("ready")), rankings=rank_pin,
                                time_used=usage, wall_seconds=time.monotonic() - begun))
    print("sealed", seal["sha256"], flush=True)


def frame_replay(answer, independent_books, encoder, deadline):
    genre, packet = answer["genre"], answer["packet"]
    sections = independent_books[genre]
    positions, text = draw(sections, genre, packet, answer["assigned"], independent=True)
    assert positions == answer["positions"]
    if text is None:
        assert answer["status"] == "source-cap"
        return None
    assert tuple(map(len, text)) == LENGTHS
    names = rare_names(independent_books["verse"][:16], text)
    assert names == answer["hidden_names"]
    planted, rejects = first_frame(encoder, text, names, genre, packet)
    assert rejects == answer["rejected_frames"]
    for (number, lo, width), row in zip(positions, text):
        assert sections[number - 1][lo:lo + width] == row
    for i, (section, lo, width) in enumerate(positions):
        assert all(other != section or offset + size <= lo or lo + width <= offset
                   for other, offset, size in positions[:i])
    if planted is None:
        assert answer["status"] == "frame-cap"
        return None
    key, ring, truth, cipher, hidden = planted
    assert (key, ring, truth.hex(), cipher) == tuple(answer[field] for field in ("key", "ring", "truth", "cipher"))
    assert "".join(ALPHABET[ring["lambda_"][site]] for site in truth) == "".join(text)
    glyphs = [x for row in cipher for x in (FRAME, *row)]
    assert len(set(glyphs)) == 83 and all(a != b for a, b in zip(glyphs, glyphs[1:]))
    w380.check(deadline)
    return names, hidden, truth


def control_preference(clean, control):
    m, n = clean["morphology"], control["morphology"]
    change = n["lexical"] - m["lexical"]
    delta = n["tetragram"] - m["tetragram"]
    if change:
        return "false" if change > 0 else "clean"
    if abs(delta) <= TOL:
        return "tied"
    return "false" if delta > 0 else "clean"


def grade_case(answer, by_role, ranked, corpora, audit, encoder, native, deadline):
    planted = frame_replay(answer, corpora, encoder, deadline)
    if planted is None:
        return dict(status=answer["status"])
    names, hidden, truth = planted
    genre, packet = answer["genre"], answer["packet"]
    clean = by_role["clean"]
    key, ring, cipher = answer["key"], answer["ring"], answer["cipher"]
    _, independent = w380.catalogue(ROOT / native["rotated"]["path"], key, ring, cipher, truth, hidden,
                                     names, encoder, deadline, independent=True)
    assert len(independent) == answer["catalogue_counts"]["distinct"] + 1
    assert w380.sha(b"".join(sorted(independent))) == answer["catalogue_sha256"]
    vectors, placement = groups(independent, truth, hidden, genre, packet, deadline, independent=True)
    assert placement == answer["placement"] and [v.hex() for v in vectors] == clean["vectors"]
    slots = literal_slots(corpora[genre], answer["positions"])
    assert slots == clean["slots"] and w380.disclose(ring, names) == clean["mapping"]
    permuted, shifted = replay_controls(vectors, slots, genre, packet, answer["shift"])
    assert by_role["shuffle"] == dict(clean, vectors=[v.hex() for v in permuted])
    if answer["shift"]:
        assert by_role["shift"] == dict(clean, slots=shifted)
    score_reports = {}
    max_error, comparisons = 0, 0
    for role, view in by_role.items():
        count, err, decision = audit.audit(view, ranked[role])
        score_reports[role] = decision
        max_error = max(max_error, err)
        comparisons += count
        w380.check(deadline)
    charts = naming_menu(clean)[1]
    gold, = [j for j, chart in enumerate(charts)
             if all(chart[site] == ring["lambda_"][site] for site in clean["sites"])]
    generating = vectors.index(truth)
    finalists = {tuple(pair) for arm in score_reports.values() for cell in arm.values() for pair in cell["winners"]}
    replayed = ring_replay(answer, clean, finalists, answer["witnesses"])
    for (i, j) in finalists:
        witness = independent[vectors[i]]
        if witness != answer["witnesses"][i]:
            assert w380.physical(key, ring, vectors[i], witness) == [[FRAME, *body] for body in cipher]
    renderer = {role: {method: dict(cell, exact_name=all(j == gold for i, j in cell["winners"]),
                                       name_in_tie=any(j == gold for i, j in cell["winners"]),
                                       exact_pair=cell["winners"] == [[generating, gold]],
                                       name_count=len({j for i, j in cell["winners"]}))
                       for method, cell in arm.items()} for role, arm in score_reports.items()}
    preferences = {}
    for role in set(by_role) - {"clean"}:
        preferences[role] = control_preference(score_reports["clean"], score_reports[role])
        assert preferences[role] == control_preference(ranked["clean"]["selections"], ranked[role]["selections"])
    true_score = {role: report["grid"][generating][gold] for role, report in ranked.items()}
    source_counts = [truth.count(site) for site in sorted(hidden, key=lambda x: ring["lambda_"][x])]
    shifted_count = sum(a[-1] != b[-1] for before, after in zip(slots, shifted)
                        for a, b in zip(before, after)) if shifted else 0
    return dict(status="complete", menus=renderer, preferences=preferences, candidates=replayed,
                finalists=len(finalists), comparisons=comparisons, maximum_score_error=max_error,
                true_indices=[generating, gold], true_scores=true_score, hidden_counts=source_counts,
                cut_changes=shifted_count, complete_words=sum(map(len, slots)), frame_tries=len(answer["rejected_frames"]) + 1)


def summarize(rows):
    totals = {}
    for genre in GENRES:
        valid = [row for row in rows if row["genre"] == genre and row["status"] == "complete"]
        by_method = {method: {field: sum(row["menus"]["clean"][method][field] for row in valid)
                              for field in ("exact_name", "name_in_tie", "exact_pair")} for method in METHODS}
        paired = Counter(int(row["menus"]["clean"]["morphology"]["exact_name"])
                         - int(row["menus"]["clean"]["w380"]["exact_name"]) for row in valid)
        controls = {kind: dict(Counter(row["preferences"][kind] for row in valid if kind in row["preferences"]))
                    for kind in CONTROLS}
        totals[genre] = dict(scored=len(valid), gain=paired[1] - paired[-1], methods=by_method, paired=paired,
                             controls=controls, exact_null_names={kind: {
                                 method: sum(row["menus"][kind][method]["exact_name"] for row in valid
                                             if kind in row["menus"]) for method in METHODS} for kind in CONTROLS})
    false = {kind: sum(cell["controls"][kind].get("false", 0) for cell in totals.values()) for kind in CONTROLS}
    complete = sum(cell["scored"] for cell in totals.values())
    attainable = all(cell["gain"] + PACKETS - cell["scored"] >= 4 for cell in totals.values())
    passed = all(cell["gain"] >= 4 for cell in totals.values()) and max(false.values()) <= 2
    verdict = "TOOL" if passed and complete == PACKETS * len(GENRES) else "NOTHING"
    if complete < PACKETS * len(GENRES) and attainable and max(false.values()) <= 2:
        verdict = "UNCLEAR"
    return dict(genres=totals, false_preferences=false, complete=complete, passed=verdict == "TOOL", verdict=verdict)


def reveal(digest):
    begun = time.monotonic()
    sealed = certified("sealed", digest)
    ready = read(sealed["ready"])
    frozen = read(ready["freeze"])
    for pin in frozen["files"] + frozen["native"]["sources"] + [frozen["native"]["rotated"], frozen["note"]]:
        assert w380.pin(ROOT / pin["path"]) == pin
    rankings = read(sealed["rankings"])
    observer = read(ready["view_pin"])
    answer_pin = w380.pin(BULK / "answers.json.gz")
    assert answer_pin["sha256"] == ready["answer_commitment"]
    answers = read(answer_pin)
    assert [(row["genre"], row["packet"], row["assigned"], row["shift"]) for row in answers.values()] == list(tickets())
    independent = parse_books()
    assert independent == source_books()
    audit = LiteralScores(independent)
    primary = Models(independent)
    assert audit.frequency == primary.forms and audit.stems == primary.stems
    encoder = w380.historical()
    rows = []
    for group, answer in answers.items():
        tagged = answer["observations"]
        views = {role: observer[obs]["view"] for role, obs in tagged.items()}
        found = {role: rankings[obs] for role, obs in tagged.items()}
        assert all(observer[obs]["group"] == group for obs in tagged.values())
        already = answer["cpu"]["prepare"] + sealed["time_used"].get(group, 0)
        if answer["status"] == "prepare-cpu-cap":
            result, spent = dict(status=answer["status"]), 0
        elif any(value is None for value in found.values()):
            result, spent = dict(status="score-cpu-cap"), 0
        else:
            result, spent = limits(CASE_CPU - already, lambda deadline: grade_case(
                answer, views, found, independent, audit, encoder, frozen["native"], deadline))
        if result is None:
            result = dict(status="replay-cpu-cap")
        record = dict(genre=answer["genre"], packet=answer["packet"], assigned=answer["assigned"],
                      cpu=dict(prepare=answer["cpu"]["prepare"], score=sealed["time_used"].get(group, 0), replay=spent),
                      positions=answer.get("positions"), observations=tagged, **result)
        if result["status"] == "complete":
            record.update(placement=answer["placement"], catalogue_counts=answer["catalogue_counts"],
                          hidden="".join(ALPHABET[i] for i in answer["hidden_names"]))
        rows.append(record)
        print("replay", answer["genre"], answer["packet"], result["status"], f"{already + spent:.2f} CPU s", flush=True)
    summary = summarize(rows)
    lexicon_pin = store("lexicon", dict(stems=primary.stems, forms=primary.forms), bulk=True)
    stages = dict(prepare=ready["wall_seconds"], score=sealed["wall_seconds"], replay=time.monotonic() - begun)
    dump(RESULTS / "primary.json", dict(utc=w380.utc(), rows=rows, summary=summary, stages=stages,
                                       freeze=ready["freeze"], ready=sealed["ready"], seal=w380.pin(ledger("sealed")),
                                       answer=answer_pin, lexicon=lexicon_pin,
                                       dictionary=dict(stems=len(primary.stems), forms=len(primary.forms),
                                                       generated_forms=len(primary.accepted),
                                                       train_tokens=sum(primary.forms.values()))))
    print(summary, flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage", choices=("prepare", "score", "reveal"))
    cli.add_argument("digest", nargs="?")
    args = cli.parse_args()
    if args.stage == "prepare":
        prepare()
    elif not args.digest:
        cli.error("the parent stage SHA-256 is required")
    else:
        {"score": score, "reveal": reveal}[args.stage](args.digest)
