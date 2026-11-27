"""Measure practice power and guard the single Noita Eye phase check."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import resource
import subprocess
import time
from unittest.mock import patch

for variable in ("OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OMP_NUM_THREADS",
                 "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[variable] = "1"

import ab1904_run as arc
import as1905_intake as arc_solver
import cc1886_run
import ce1888_practice
from el1774_model import universal_no_double
from es1884_build import committed_rows
from es1884_load import LENGTHS, ROOT, digest, pin, read
from fm1577_common import decrypt as control_decode, encrypt as control_encode
from fs1883_geometry import forks
from fs1883_sources import rng
import fx1903_run as prior
from na1908_checks import check_full_packet, check_physical_key, check_toys
from na1908_indicator import decode, encode, key_bounds, make_key, score
from nj1775_model import separated
import st1907_run as stencil


OUT = ROOT / "results/newangle_1908_20261127"
WORK = OUT / "generated"
CLOCK = OUT / "na1908_CLOCK.jsonl"
ARMS = ("Indicator", "L1249", "W4", "Row relabel")
SEED = "na1908/v1"
STAGES = ("stage0", "stage1", "stage2", "continue_stage2", "freeze", "stage3", "verify")
PARENTS = (stencil.artifact("CALIBRATION_RESERVATIONS"), stencil.artifact("PILOT_RESERVATIONS"))


def artifact(name):
    return OUT / f"na1908_{name}.json"


START = read(artifact("START"))
PAST_EVENTS = [json.loads(line) for line in CLOCK.read_text().splitlines()] if CLOCK.exists() else []
PAST_CPU = sum(item.get("command_cpu_seconds", 0) for item in PAST_EVENTS)


def elapsed():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW) - START["awake_origin"]


def cpu():
    usage = [resource.getrusage(kind) for kind in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN)]
    return sum(u.ru_utime + u.ru_stime for u in usage)


def check():
    if elapsed() >= START["awake_cap_seconds"]:
        raise TimeoutError("Overall measured awake limit")
    if PAST_CPU + cpu() + START["unmetered_setup_and_git_cpu_allowance_seconds"] >= START["cpu_cap_seconds"]:
        raise TimeoutError("Overall process CPU limit")


def event(name, complete=False, **details):
    item = dict(event=name, utc=datetime.now(timezone.utc).isoformat(), awake_seconds=round(elapsed(), 3),
                cumulative_cpu_seconds=round(PAST_CPU + cpu(), 6), **details)
    if complete:
        item["command_cpu_seconds"] = round(cpu(), 6)
    with CLOCK.open("a") as stream:
        print(json.dumps(item, sort_keys=True), file=stream)
    print(json.dumps(item, sort_keys=True), flush=True)


def write(name, value):
    temporary = WORK / f"{name}.tmp"
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")
    temporary.replace(artifact(name))


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True, timeout=60).strip()


def stage0():
    if elapsed() >= START["stage0_awake_cap_seconds"]:
        raise TimeoutError("Ledger stage awake limit")
    _, _, _, _, glyph_pin = prior.geometry()
    write("STAGE0", dict(ledger=[pin(p) for p in ("notes/IDEAS.md", "notes/EYE_FACTS.md",
                                                  "data/research-map.json")],
                         owner_state="~/eyeloop/RESEARCH_STATE.md, 08:25 UTC snapshot for step 1908",
                         facts_checked=[20, 48, 67, 68, 71, *range(100, 140)],
                         closest_steps=[662, 1494, 1761, 1854, 1897, 1899, 1903, 1904, 1905, 1907],
                         key_bits=key_bounds(), selected="Indicator", eye_reads=0,
                         unopened_glyph_pin=glyph_pin,
                         protocol=pin(OUT / "na1908_PROTOCOL.md"), ledger_commit=git("rev-parse", "HEAD")))


def replay_draws(books, pairs, receipt):
    for draw in receipt["attempts"]:
        check()
        language = draw["language"]
        _, used, _ = prior.source_with_split(books[language], draw["seed"], pairs)
        assert digest(used) == digest(draw["ranges"])
        books[language] = arc_solver.reserve(books[language], used)
    assert union_hash(books) == receipt["final_union_sha256"]


def union_hash(books):
    return digest({lang: book.forbidden for lang, book in books.items()})


def guarded_books(pairs, phase):
    with patch.object(stencil, "check", check):
        books, origin = stencil.books_after_1905(pairs)
    for path in PARENTS:
        receipt = read(path)
        assert receipt["sources"] == origin["sources"]
        replay_draws(books, pairs, receipt)
    parents = [pin(path) for path in PARENTS]
    if phase == "stage2":
        path = artifact("STAGE1_RESERVATIONS")
        assert read(artifact("STAGE1"))["reservations"] == pin(path)
        replay_draws(books, pairs, read(path))
        parents.append(pin(path))
    return books, dict(sources=origin["sources"], parent_reservations=parents,
                       replayed_draws=dict(**origin["replayed_draws"],
                                           **{"1907": sum(len(read(p)["attempts"]) for p in PARENTS)}),
                       inherited_union_sha256=union_hash(books), attempts=[])


def physical(law, plain, label, shape):
    verified = 0
    for attempt in range(prior.KEY_ATTEMPTS):
        check()
        seed = f"{label}/{law}/key/{attempt}"
        if law == ARMS[0]:
            key = make_key(rng(seed))
            check_physical_key(key)
            packet = encode(plain, key)
            decoded = decode(packet, key)
            assert decoded == plain and encode(decoded, key) == packet
        else:
            key = ce1888_practice.make_key(law, seed)
            reset, moves, readers = key
            if len(set(map(tuple, moves))) != len(moves):
                continue
            assert separated(readers, 83) and sorted(reset) == list(range(83))
            assert all(universal_no_double(row, letter, readers) for letter, row in enumerate(moves))
            packet = control_encode(plain, *key)
            decoded = control_decode(packet, *key)
            assert decoded == plain and control_encode(decoded, *key) == packet
        verified += len(plain)
        if prior.matches_geometry(packet, *shape):
            return packet, dict(seed=seed, attempts=attempt + 1, roundtrip_messages=verified)
    return None, dict(attempts=prior.KEY_ATTEMPTS, roundtrip_messages=verified)


def relabel(packet, seed, shape):
    generator = rng(seed)
    for attempt in range(1, 10_001):
        check()
        rows, moved = prior.matched(packet, shape, generator)
        if prior.matches_geometry(rows, *shape):
            return rows, dict(seed=seed, attempts=attempt, label_moves=moved)
    raise RuntimeError("No relabel cleared the inherited geometry admissions within 10,000 draws")


def cohort(phase, per_cell):
    pairs, raw, trimmed, released, _ = prior.geometry()
    shape = pairs, raw, trimmed, released
    records = []
    with (patch.object(ce1888_practice, "ALPHABET", prior.ALPHABET),
          patch.object(cc1886_run, "ALPHABET", prior.ALPHABET)):
        books, reservation = guarded_books(pairs, phase)
        try:
            for language in prior.LANGUAGES:
                for arm in ARMS:
                    for case in range(per_cell):
                        packet, record = draw_case(books, reservation, shape, phase, language, arm, case)
                        result = score(packet, pairs, raw)
                        if phase == "stage1":
                            check_full_packet(packet, pairs, raw, result)
                        records.append(dict(**record, result=result, glyph_sha256=digest(packet)))
                        write(f"{phase.upper()}_CASES", records)
                    event(f"{phase}_cell", language=language, arm=arm, completed_cases=len(records))
        finally:
            reservation["final_union_sha256"] = union_hash(books)
            write(f"{phase.upper()}_RESERVATIONS", reservation)
    return records


def draw_case(books, reservation, shape, phase, language, arm, case):
    pairs, raw, _, _ = shape
    form = ("FORM", "QUOTE")[case % 2]
    law = ARMS[0] if arm == ARMS[-1] else arm
    for attempt in range(prior.SOURCE_ATTEMPTS):
        check()
        seed = f"{SEED}/{phase}/{language}/{arm}/{case}/source/{attempt}"
        forms, used, passage = prior.source_with_split(books[language], seed, pairs)
        books[language] = arc_solver.reserve(books[language], used)
        draw = dict(language=language, arm=arm, case=case, seed=seed, ranges=used, accepted=False)
        reservation["attempts"].append(draw)
        text, _, edits, changes = ce1888_practice.project(forms[form][0], passage, seed, raw)
        assert forks(text) == pairs and tuple(map(len, text)) == LENGTHS
        plain = [[prior.ALPHABET.index(letter) for letter in row] for row in text]
        packet, key = physical(law, plain, seed, shape)
        draw["key"] = key
        if packet is None:
            continue
        record = dict(language=language, arm=arm, case=case, form=form, source_seed=seed,
                      edits=edits, projection_changes=changes, key=key)
        if arm == ARMS[-1]:
            packet, record["relabel"] = relabel(packet, f"{seed}/relabel", shape)
        draw["accepted"] = True
        return packet, record
    raise RuntimeError(f"Admission exhausted for {language} {arm} case {case}")


def stage1():
    assert read(artifact("STAGE0"))["protocol"] == pin(OUT / "na1908_PROTOCOL.md")
    toys = check_toys(check)
    records = cohort("stage1", 2)
    write("STAGE1", dict(**toys, full_packet_oracles=len(records),
                         roundtrip_messages=roundtrips("stage1"),
                         global_renaming_invariance=True, eye_reads=0,
                         reservations=pin(artifact("STAGE1_RESERVATIONS"))))


def roundtrips(phase):
    attempts = read(artifact(f"{phase.upper()}_RESERVATIONS"))["attempts"]
    return sum(row["key"]["roundtrip_messages"] for row in attempts)


def pilot_cells(records):
    cells = {}
    for language in prior.LANGUAGES:
        cells[language] = {}
        for arm in ARMS:
            clashes = [r["result"]["clashes"] for r in records if (r["language"], r["arm"]) == (language, arm)]
            assert len(clashes) == 10
            cells[language][arm] = dict(zero=clashes.count(0), positive=sum(v > 0 for v in clashes),
                                        clash_counts=clashes)
    return cells


def powered(cells):
    return all(cells[lang][arm]["zero"] >= 8 if arm == ARMS[0]
               else cells[lang][arm]["positive"] >= 9 for lang in prior.LANGUAGES for arm in ARMS)


def stage2():
    finish_pilot(cohort("stage2", 10), roundtrips("stage2"))


def finish_pilot(cases, roundtrip_messages, **details):
    cells = pilot_cells(cases)
    write("PILOT", dict(cells=cells, powered=powered(cells), eye_reads=0, zero_cutoff=0,
                        roundtrip_messages=roundtrip_messages, **details,
                        reservations=pin(artifact("STAGE2_RESERVATIONS")),
                        cases=pin(artifact("STAGE2_CASES"))))


class RecordingBook(prior.AvailableBook):
    def draw(self, generator, width, used):
        self.intervals = used
        return super().draw(generator, width, used)


def continue_stage2():
    """Finish the nine Finnish relabels after the first book ran out of space."""
    assert not artifact("PILOT").exists()
    cases = read(artifact("STAGE2_CASES"))
    previous = read(artifact("STAGE2_RESERVATIONS"))
    assert len(cases) == 71 and cases[-1]["source_seed"] == f"{SEED}/stage2/Finnish/Row relabel/0/source/0"
    assert sum(row["result"]["clashes"] == 0 for row in cases if
               (row["language"], row["arm"]) == ("English", "Row relabel")) > 1
    plan = read(artifact("CONTINUATION_PLAN"))
    assert plan["completed_cases"] == pin(artifact("STAGE2_CASES"))
    assert plan["completed_reservations"] == pin(artifact("STAGE2_RESERVATIONS"))
    source_path = ROOT / plan["source"]["path"]
    raw_book = source_path.read_bytes()
    assert pin(source_path, raw_book) == plan["source"]
    lines = raw_book.decode("utf-8-sig").splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("*** START OF THE PROJECT GUTENBERG EBOOK"))
    end = next(i for i, line in enumerate(lines) if line.startswith("End of the Project Gutenberg EBook"))
    text = prior.normalize("\n".join(lines[start + 1:end]), "spaces").translate(prior.FOLD)
    assert len(text) > 100_000 and set(text) <= set(prior.ALPHABET)
    audit = dict(book="PG42697", normalized_chars=len(text), normalized_sha256=digest(text),
                 source=plan["source"], publication=plan["publication"], download=plan["download"])
    pairs, raw, trimmed, released, _ = prior.geometry()
    shape = pairs, raw, trimmed, released
    extra = dict(sources={"Finnish": audit}, plan=pin(artifact("CONTINUATION_PLAN")), attempts=[])
    with (patch.object(ce1888_practice, "ALPHABET", prior.ALPHABET),
          patch.object(cc1886_run, "ALPHABET", prior.ALPHABET)):
        books, _ = guarded_books(pairs, "stage2")
        replay_draws(books, pairs, previous)
        old = books["Finnish"]
        recording = RecordingBook(old.number, old.text, old.forbidden, old.audit)
        try:
            prior.source_with_split(recording, plan["interrupted_seed"], pairs)
        except RuntimeError as error:
            assert str(error) == plan["interruption"]
            reserved = arc_solver.reserve(old, recording.intervals)
            extra["interrupted_draw"] = dict(seed=plan["interrupted_seed"], ranges=recording.intervals,
                                             reserved_union_sha256=digest(reserved.forbidden))
        else:
            raise AssertionError("The original source exhaustion did not replay")
        supplemental = {"Finnish": prior.AvailableBook(42697, text, (), audit)}
        try:
            for index in range(1, 10):
                packet, record = draw_case(supplemental, extra, shape, "stage2-overflow",
                                           "Finnish", "Row relabel", index)
                cases.append(dict(**record, result=score(packet, pairs, raw), glyph_sha256=digest(packet)))
        finally:
            extra["final_union_sha256"] = union_hash(supplemental)
            write("STAGE2_CONTINUATION", extra)
    write("STAGE2_CASES", cases)
    supplemental_roundtrips = sum(row["key"]["roundtrip_messages"] for row in extra["attempts"])
    finish_pilot(cases, roundtrips("stage2") + supplemental_roundtrips,
                 continuation=pin(artifact("STAGE2_CONTINUATION")))


def freeze():
    pilot = read(artifact("PILOT"))
    assert pilot["powered"] and powered(pilot_cells(read(artifact("STAGE2_CASES"))))
    inputs = [OUT / "na1908_PROTOCOL.md", prior.BUNDLE, prior.RECIPE, *PARENTS]
    inputs.extend(artifact(n) for n in ("START", "STAGE0", "STAGE1", "STAGE1_CASES",
                                      "STAGE1_RESERVATIONS", "STAGE2_CASES", "STAGE2_RESERVATIONS", "PILOT"))
    inputs.extend(ROOT / "scripts" / f"na1908_{module}.py" for module in ("run", "indicator", "checks"))
    inputs.extend(item["path"] for item in stencil.code_pins())
    inputs.extend((arc_solver.OUT / "as1905_RESERVATIONS.json", arc.GUARD, arc.PILOT_GUARD))
    inputs.extend(audit["source"]["path"] for audit in read(artifact("STAGE2_RESERVATIONS"))["sources"].values())
    glyph_pin = read(artifact("STAGE0"))["unopened_glyph_pin"]
    write("FREEZE", dict(inputs=[pin(path) for path in inputs], unopened_glyph_pin=glyph_pin,
                         seed_prefix=SEED, zero_cutoff=0, eye_reads=0, statistical_null_draws=0,
                         rule="common-reset two-card indicator with one ordinary-step hold"))


def stage3():
    frozen = read(artifact("FREEZE"))
    pilot = read(artifact("PILOT"))
    assert pilot["powered"] and powered(pilot_cells(read(artifact("STAGE2_CASES"))))
    assert frozen["zero_cutoff"] == pilot["zero_cutoff"] == 0
    assert all(pin(item["path"]) == item for item in frozen["inputs"])
    path = str(artifact("FREEZE").relative_to(ROOT))
    commit = git("log", "-1", "--format=%H", "--", path)
    assert git("rev-parse", f"{commit}:{path}") == git("hash-object", path)
    git("fetch", "origin", "main")
    git("merge-base", "--is-ancestor", commit, "origin/main")
    pairs, raw, trimmed, released, glyph_pin = prior.geometry()
    assert glyph_pin == frozen["unopened_glyph_pin"]
    assert glyph_pin["path"] == str(prior.GLYPHS.relative_to(ROOT))
    assert not artifact("EYE").exists()
    check()
    with (WORK / "na1908_EYE_OPENED").open("x") as guard:
        guard.write(commit + "\n")
    data = prior.GLYPHS.read_bytes()
    assert pin(prior.GLYPHS, data) == glyph_pin
    _, rows = committed_rows(data)
    assert prior.matches_geometry(rows, pairs, raw, trimmed, released)
    report = score(rows, pairs, raw)
    write("EYE", dict(**report, freeze_commit=commit, condition_satisfied=report["clashes"] == 0,
                      eye_reads=1, glyph_input=glyph_pin, readable_text=False, keys_fitted=0,
                      zero_cutoff=0, null_draws=0))


def verify():
    _, _, _, _, glyph_pin = prior.geometry()
    pilot = read(artifact("PILOT"))
    cases = read(artifact("STAGE2_CASES"))
    assert pilot["cells"] == pilot_cells(cases)
    assert pilot["powered"] == powered(pilot["cells"])
    assert pilot["reservations"] == pin(artifact("STAGE2_RESERVATIONS"))
    assert pilot["cases"] == pin(artifact("STAGE2_CASES"))
    if "continuation" in pilot:
        assert not pilot["powered"]
        assert pilot["continuation"] == pin(artifact("STAGE2_CONTINUATION"))
        continuation = read(artifact("STAGE2_CONTINUATION"))
        plan = read(artifact("CONTINUATION_PLAN"))
        original = (json.dumps(cases[:71], indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
        assert sha256(original).hexdigest() == plan["completed_cases"]["sha256"]
        assert pin(artifact("STAGE2_RESERVATIONS")) == plan["completed_reservations"]
        assert plan["source"] == pin(plan["source"]["path"])
        assert continuation["plan"] == pin(artifact("CONTINUATION_PLAN"))
        assert sum(row["accepted"] for row in continuation["attempts"]) == 9
    eye_reads = int(artifact("EYE").exists())
    assert eye_reads == int((WORK / "na1908_EYE_OPENED").exists())
    if eye_reads:
        eye = read(artifact("EYE"))
        frozen = read(artifact("FREEZE"))
        assert eye["glyph_input"] == glyph_pin == frozen["unopened_glyph_pin"]
        assert eye["condition_satisfied"] == (eye["clashes"] == frozen["zero_cutoff"])
        assert all(pin(item["path"]) == item for item in frozen["inputs"])
        git("merge-base", "--is-ancestor", eye["freeze_commit"], "origin/main")
    write("CLOSEOUT", dict(eye_reads=eye_reads, powered=pilot["powered"], readable_eye_text=False,
                           keys_fitted=0, recovery_gate_credit=0, max_workers=1,
                           cumulative_metered_cpu_seconds=round(PAST_CPU + cpu(), 6),
                           awake_seconds=round(elapsed(), 3),
                           retained_ignored=([pin(WORK / "na1908_EYE_OPENED")] if eye_reads else []) +
                           ([read(artifact("CONTINUATION_PLAN"))["source"]] if "continuation" in pilot else []),
                           tracked_seed_and_passage_reservations=True,
                           owned_bulk_generated_bytes=sum(f.stat().st_size for f in WORK.iterdir()
                                                          if f.is_file())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=STAGES)
    args = parser.parse_args()
    WORK.mkdir(exist_ok=True)
    event(f"{args.stage}_start")
    try:
        check()
        globals()[args.stage]()
        check()
    except Exception as error:
        event(f"{args.stage}_failed", complete=True, error=str(error), kind=type(error).__name__)
        raise
    event(f"{args.stage}_complete", complete=True)


if __name__ == "__main__":
    main()
