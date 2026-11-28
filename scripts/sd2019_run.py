"""Build, freeze, run and grade the synthetic step 2019 puzzle pilot."""

import argparse
from collections import deque
from hashlib import sha256
import json
from pathlib import Path
import shutil
import struct
import subprocess
import time

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write

OUT = ROOT / "results/spacedeck_2019_20261128"
WORK = OUT / "generated"
environment(WORK / "tmp")

from dr2012_model import CELLS, MIN_CORRECT, legal, replay as replay_named, split, trace
from sd2019_cases import (
    ARCHIVE, BUILD, CO_DIRECTORY, CO_REV, FRESH, FRESH_CONTROLS, LANE_2, MD_DIRECTORY,
    MD_REV, PILOT, PILOT_CONTROLS, SPACE, WB_DIRECTORY, WB_REV, archive_assets, archived,
    key_of, prepare, seed, size, source_json, verify_plant,
)
from wb2008_model import detector_edges, encode, prefix_schedule, replay, score
from wd2007_model import affine_distance

EXE = BUILD / "sd2019-v1"
READER = BUILD / "co2012-v1"
WB = BUILD / "wb2008-v1"
FREEZE = OUT / "FREEZE.json"
CPU_LIMIT = 8000
CLOSEOUT_RESERVE = 120
READER_CAP = 1200
STAGE_CAPS = {2: 900, 3: 1200}
STAGE_LABELS = {
    2: ["en2", "fi1", "fi2", "en11", "wrong", "W4", "shuffle"],
    3: ["fresh-en1", "fresh-fi1", "fresh-W4", "fresh-en2", "fresh-fi2", "fresh-shuffle"],
}
SOURCES = ("sd2019_run.py", "sd2019_cases.py", "sd2019_v1.cpp", "sd2019_wb.cpp", "sd2019_toy.cpp")
DEPENDENCIES = ("wb2008_model.py", "wb2008_cases.py", "dr2012_model.py", "ft1578_runtime.py",
                "wd2007_model.py", "wj1969_cases.py", "wj1969_windows.py", "ss1942_inputs.py",
                "cz1760_packets.py", "fs1883_geometry.py", "el1774_model.py", "cd1917_intake.py",
                "eh1991_run.py")
WB_FIELDS = ("cpu_s", "awake_cap", "single", "triples", "disjoint", "legal", "ties",
             "max_neighbor", "proposals", "starts", "nodes", "prefix_leaves", "anchor_sites",
             "anchored_glyphs", "exhaustive", "bad_hot", "search_cpu_s")
SD_FIELDS = ("cpu_s", "awake_cap", "move_proposals", "joint_proposals", "prefix_probes",
             "prefix_nodes", "prefix_leaves", "fewest_anchor_conflicts", "prelude_moves",
             "first_legal_cpu_s")


def git(*args, cwd=ROOT):
    return subprocess.check_output(["git", *args], cwd=cwd)


def committed(rev, path):
    return git("show", f"{rev}:{path}")


def receipt(rev, directory, name):
    return json.loads(committed(rev, f"results/{directory}/{name}.json"))


def clock():
    return read(OUT / "START.json")


def deadline(stage=None):
    start = clock()
    allowance = start["stage0_awake_limit_s"] if stage == 0 else start["awake_limit_s"] - CLOSEOUT_RESERVE
    return start["start_awake"] + allowance


def check(stage=None):
    if awake() >= deadline(stage):
        raise TimeoutError(f"Measured awake deadline for stage {stage}")


def checkpoint(label, **fields):
    entry = dict(utc=utc(), awake_s=round(awake() - clock()["start_awake"], 3), **fields)
    write(OUT / f"{label}.json", entry)
    print(label, fields.get("status", ""), entry["awake_s"], flush=True)
    return entry


def start_stage(stage):
    check(stage)
    checkpoint(f"STAGE{stage}_START", status="RUNNING", deadline_awake=deadline(stage))


def sha(data):
    return sha256(data).hexdigest()


def digest(obj):
    return sha(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode())


def compile_source(options, source, binary):
    subprocess.run([*options, str(source), "-o", str(binary)], check=True, timeout=60)


def mach_layout(image):
    magic, _, _, _, commands, _, _, _ = struct.unpack_from("<8I", image)
    assert magic == 0xFEEDFACF
    offset, uuid, signature = 32, None, None
    for _ in range(commands):
        kind, length = struct.unpack_from("<2I", image, offset)
        if kind == 0x1B:  # LC_UUID
            assert length == 24 and uuid is None
            uuid = offset + 8
        if kind == 0x1D:  # LC_CODE_SIGNATURE
            assert length == 16 and signature is None
            signature = struct.unpack_from("<I", image, offset + 8)[0]
        offset += length
    assert uuid is not None and signature is not None
    super_magic, _, slots, slot_kind, cd_relative = struct.unpack_from(">5I", image, signature)
    assert (super_magic, slots, slot_kind) == (0xFADE0CC0, 1, 0)
    cd = signature + cd_relative
    cd_magic, cd_length, _, flags, hash_offset, _, specials, count, limit = struct.unpack_from(">9I", image, cd)
    hash_size, hash_type, _, page_log = struct.unpack_from(">4B", image, cd + 36)
    assert (cd_magic, flags, specials, hash_size, hash_type) == (0xFADE0C02, 0x20002, 0, 32, 2)
    assert limit == signature and cd + cd_length >= cd + hash_offset + count * hash_size
    return uuid, cd + hash_offset, hash_size, 1 << page_log, limit


def rebuild(label, rev, source, frozen, target):
    archive = LANE_2 / frozen["executable"]["path"]
    verify(frozen["executable"], archive)
    code = committed(rev, f"scripts/{source}")
    local = BUILD / source
    local.write_bytes(code)
    compile_source(frozen["build"], local, target)
    raw = pin(target)
    rebuilt, archived = target.read_bytes(), archive.read_bytes()
    changed = []
    if rebuilt != archived:
        # Reproduce the archive's linker UUID and derive its affected ad-hoc page
        # hash from the rebuilt code. Require byte equality with the pinned file.
        assert len(rebuilt) == len(archived) and mach_layout(rebuilt) == mach_layout(archived)
        uuid, hashes, width, page, limit = mach_layout(rebuilt)
        assert uuid // page == (uuid + 15) // page
        slot = uuid // page
        entry = hashes + slot * width
        source_slice = slice(slot * page, min(limit, (slot + 1) * page))
        assert rebuilt[entry:entry + width] == sha256(rebuilt[source_slice]).digest()
        image = bytearray(rebuilt)
        image[uuid:uuid + 16] = archived[uuid:uuid + 16]
        image[entry:entry + width] = sha256(image[source_slice]).digest()
        assert image == archived, f"{label} also differs outside UUID and affected page hash"
        target.write_bytes(image)
        changed = [[uuid, 16], [entry, width]]
    final = verify(frozen["executable"], target)
    subprocess.run(["codesign", "--verify", "--strict", str(target)], check=True, timeout=15)
    return dict(committed_source=f"{rev}:scripts/{source}", source_snapshot=pin(local),
                archive=frozen["executable"], raw_build=raw, linker_metadata_regions=changed,
                reproduced=final)


def wire(rows):
    return "".join(" ".join(map(str, row)) + "\n" for row in rows)


def window_wire(packet, tag, cap, end, known=None):
    glyphs = packet["ciphertext"]
    starts = [0]
    for body in glyphs:
        starts.append(starts[-1] + len(body))
    edges = detector_edges(packet["windows"])
    header = [seed(tag), cap, end]
    if known:
        header.insert(0, "fixed")
    rows = [header, [len(glyphs), len(edges)], *([len(row), *row] for row in glyphs),
            *([starts[i] + s, starts[j] + t] for (i, s), (j, t) in edges)]
    if known:
        rows.extend([known["physical"], known["row"]])
    return wire([*rows, *packet["flags"]])


def reader_wire(glyphs, deck, tag, cap, end, known=None):
    rows = [[-1 if known else 0, 1, seed(tag), cap, end], deck,
            *([len(row), *row] for row in glyphs)]
    if known:
        rows.extend([known["sites"], known["row"]])
    return wire(rows)


def reader_command():
    return [str(READER), str(ARCHIVE / "en.lm"), str(ARCHIVE / "fi.lm")]


def rows_of(text):
    return [line.split() for line in text.splitlines()]


def decode_fields(fields, row):
    return {k: (float(v) if k.endswith("cpu_s") else int(v)) for k, v in zip(fields, row, strict=True)}


def window_key(rows):
    score_value, guide, raw_pairs, mismatches, site = map(int, rows[0])
    deck, move = [list(map(int, row)) for row in rows[1:]]
    assert sorted(deck) == sorted(move) == list(range(83))
    assert 2 <= size(move) <= 35 and 0 <= site < 83
    return dict(score=score_value, guide=guide, raw_pairs=raw_pairs, flag_mismatches=mismatches,
                space_site=site, deck=deck, move=move, size=size(move))


def audit_window(packet, witness):
    flags = packet["flags"]
    glyphs = packet["ciphertext"]
    deck, move, space = (witness[k] for k in ("deck", "move", "space_site"))
    result = replay(glyphs, deck, move, space, flags)
    assert bool(result) == (witness["score"] >= 0)
    if result:
        sites, bank = result
        assert score(sites, detector_edges(packet["windows"])) == witness["score"] == witness["raw_pairs"]
        readers = [p for p in bank if p != space] + [space]
        names = {p: i for i, p in enumerate(readers)}
        plain = [[names[p] for p in row] for row in sites]
        assert encode(plain, deck, move, readers) == glyphs
        assert replay_named(dict(physical=deck, advance=1, sites=readers, row=move), plain, glyphs)
    return bool(result)


def intake():
    start_stage(0)
    wb = receipt(WB_REV, WB_DIRECTORY, "PROTOCOL")
    co = receipt(CO_REV, CO_DIRECTORY, "FREEZE")
    dev = receipt(WB_REV, WB_DIRECTORY, "DEV_DRAWS")
    controls = receipt(WB_REV, WB_DIRECTORY, "CONTROL_DRAWS")
    md = receipt(MD_REV, MD_DIRECTORY, "STAGE2")
    assert md["rows"] and md["status"] != "PASS"
    builds = dict(wb=rebuild("wb", WB_REV, "wb2008_v1.cpp", wb, WB),
                  co=rebuild("co", CO_REV, "dr2012_v1.cpp", co, READER))
    assets = archive_assets(wb, co, dev, controls)
    frame = read(ROOT / assets["geometry"]["path"])["framing"]
    known = {}
    for tag in ("en2", "fi1"):
        check(0)
        packet = source_json(assets, f"{tag}-packet")
        answer = source_json(assets, f"{tag}-answer")
        key, plain = key_of(answer), answer["plaintext"]
        verify_plant(packet, answer, frame)
        flags = prefix_schedule(packet, plain)
        glyphs = packet["ciphertext"]
        inp = window_wire(packet | {"flags": flags}, f"intake/{tag}/wb", 0, deadline(0), key)
        out = subprocess.check_output([str(WB)], input=inp, text=True, timeout=30)
        lines = rows_of(out)
        wb_key = window_key(lines[1:])
        assert wb_key["space_site"] == key["sites"][SPACE] and audit_window(packet | {"flags": flags}, wb_key)
        assert wb_key["deck"] == key["physical"] and wb_key["move"] == key["row"]
        inp = reader_wire(glyphs, key["physical"], f"intake/{tag}/co", 0, deadline(0), key)
        out = subprocess.check_output(reader_command(), input=inp, text=True, timeout=30)
        status, decoded = rows_of(out)
        assert status[:2] == ["decode", str(CELLS)] and split(list(map(int, decoded)), glyphs) == plain
        known[tag] = dict(replayed_bodies=9, glyphs=CELLS, exact_named_chars=CELLS,
                          known_prefix_cells=sum(f >= 0 for row in flags for f in row),
                          window_matches=wb_key["score"], wb=decode_fields(WB_FIELDS, lines[0]))

    options = wb["build"]
    code = ROOT / "scripts"
    compile_source(options, code / "sd2019_v1.cpp", EXE)
    toys = {}
    for cards, readers in ((6, 2), (11, 3)):
        check(0)
        binary = BUILD / f"sd2019-toy{cards}"
        flags = [f"-DWB_CARDS={cards}", f"-DWB_READERS={readers}"]
        compile_source([*options, *flags], code / "sd2019_toy.cpp", binary)
        raw = subprocess.check_output([str(binary)], input=f"{deadline(0)}\n",
                                      text=True, timeout=130)
        *runs, timing = rows_of(raw)
        names = ("case", "move_rows", "key_comparisons", "legal", "prefix_nodes")
        assert len(runs) == 6 and timing[0] == "cpu"
        toys[cards] = dict(rows=[decode_fields(names, row) for row in runs],
                          cpu_s=float(timing[1]), executable=pin(binary))
    check(0)
    checkpoint("STAGE0", status="PASS", rebuilds=builds, assets=assets, known=known, toys=toys,
               executable=pin(EXE), prior_revisions=dict(wb=WB_REV, co=CO_REV, md=MD_REV))


def freeze():
    start_stage(1)
    intake_record = read(OUT / "STAGE0.json")
    assert intake_record["status"] == "PASS"
    wb = receipt(WB_REV, WB_DIRECTORY, "PROTOCOL")
    co = receipt(CO_REV, CO_DIRECTORY, "FREEZE")
    source_pins = [pin(ROOT / "scripts" / name) for name in SOURCES + DEPENDENCIES]
    a27 = co["a27"]
    a27 = dict(rule=verify(a27["rule"]), sources=[verify(item) for item in a27["sources"]],
               table=archived("a27-lm27.npy", a27["table"]),
               books=[archived(Path(item["path"]).name, item) for item in a27["books"]])
    for name in ("wb2008_model.py", "wb2008_cases.py"):
        path = f"scripts/{name}"
        assert (ROOT / path).read_bytes() == committed(WB_REV, path)
    assert (ROOT / "scripts/dr2012_model.py").read_bytes() == committed(CO_REV, "scripts/dr2012_model.py")
    checkpoint(
        "FREEZE", status="FROZEN", step=2019, solver="sd2019-v1", chained="co2012-v1",
        build=wb["build"], toolchain=wb["toolchain"],
        source_pins=source_pins, executable=verify(intake_record["executable"]),
        archive_builds=intake_record["rebuilds"], assets=intake_record["assets"] | {"a27": a27},
        clock=dict(awake_limit_s=10800, stage0_awake_limit_s=1500,
                   closeout_reserve_s=CLOSEOUT_RESERVE),
        cpu_s=dict(stage2_window_per_case=900, stage3_window_per_case=1200,
                   reader_per_emitted_deck=READER_CAP, aggregate_search_cap=CPU_LIMIT,
                   aggregate_precedence="Reserve the unchanged full cap per launch under the aggregate "
                   "limit. Mark unstarted cases CPU-limited and give no gate credit for an incomplete panel."),
        workers=2, size_range=[2, 35], known_named_letters=0, known_advance=1,
        synthetic_only=True, model="Single 83-card unit-advance deck, reset each body. "
        "27 distinct cyclically nonadjacent readers. Space also applies a derangement of width 2–35. "
        "Every legal key forbids adjacent equal glyphs for every input pair (fact 164).",
        framing=dict(body_lengths=[98, 102, 117, 101, 136, 123, 118, 119, 113],
                     windows="Step 2008 detector, deduplicated aligned pairs",
                     packets="Glyphs, window pairs and true space/nonspace flags strictly before "
                     "the latest detected window entry per body. Empty prefix on bodies without a window."),
        move_search="Fix space at coordinate zero. Each supplied space implies one glyph-to-reset-slot "
        "assignment by walking backward through earlier space moves. Greedy conflicts guide move search. "
        "Enumerate widths 2–3 for at most 5% of the window cap, then scout every width equally to 36%. "
        "Use 48 epochs with space-path repairs, size-changing move perturbations and joint deck/move "
        "annealing, every third epoch joint. Probe promising rows using 1,536-node exact partial-bank "
        "deck search and a greedy fallback. Pay for four more CPU seconds after first legal full deck, "
        "subject to the per-case and awake caps.",
        choice="Space observations constrain move rows before a deck is available. Space-path repairs "
        "and equal-time scouts use these constraints before applying the step 2008 bank filter. "
        "Window pairs are soft evidence, including their false detections.",
        selection="The selected proposal maximizes the step 2008 full-replay window-pair score among "
        "legal witnesses, breaking ties by its original guide. If no legal proposal is found, report only "
        "the greatest original guide on forced-prefix traces. Its distance is a diagnostic. "
        "Send one selected legal deck to the unchanged size-blind reader with both models and no flags.",
        reader=co["search"],
        seeds=dict(namespace="sha256('sd2019-v1/' + label), first eight bytes, big endian",
                   stage2_workers={tag: [seed(f"stage2/{tag}/window"), seed(f"stage2/{tag}/reader")]
                                   for tag in STAGE_LABELS[2]},
                   stage3_workers={tag: [seed(f"stage3/{tag}/window"), seed(f"stage3/{tag}/reader")]
                                   for tag in STAGE_LABELS[3]},
                   draw="draw/{label}/{attempt}; derive 1942 source and key seeds",
                   sizes="size/{label} via Random(seed).randint(2,35), one draw per fresh label",
                   controls="control/{label}; fresh glyph shuffle reuses pinned 2008 seed law"),
        cohorts=dict(pilot=PILOT, pilot_off_size=11, pilot_controls=PILOT_CONTROLS, fresh=FRESH,
                     fresh_controls=FRESH_CONTROLS, order=STAGE_LABELS,
                     note="Use three of the four size-16 archives plus the fresh English size-11 "
                     "sheet to keep the requested four plants and balance English/Finnish."),
        gates=dict(stage2="At least 3/4 affine-exact decks with the highest-scoring co2012 full key "
                   "replaying all nine bodies, agreeing with supplied flags and matching at least "
                   "1,007 of 1,027 planted names. Any residual requires dual independent exact replay. "
                   "0/3 control packets with any audited legal full witness.",
                   stage3="At least 3/4 plants have 1,007/1,027 correct characters, a legal selected "
                   "co2012 key agreeing with flags, dual exact replay and certified residuals. "
                   "0/2 controls with any audited legal witness. No actual-input search in this step."),
        controls="Use archived W4 and count-preserving shuffle, recutting true parent flags on their "
        "own detector windows. Wrong schedule swaps a later space and nonspace outside shared opens "
        "and planted copy spans. Fresh W4 and shuffle match one plant each and run the same pipeline.",
        sealing="No fresh draw until this protocol is pinned and on origin/main. Keep new plant "
        "answers in controller memory and pass only packet bytes to window workers. Seal all outputs "
        "before writing fresh evaluator answers or grading. Archived dev truth already exists.",
        price="If fresh gate passes, price the full per-schedule cap and measured cases at one and two "
        "workers over 48 hours, against 3,621 and 44,559 Finnish schedules.")
    checkpoint("STAGE1", status="PASS", freeze=pin(FREEZE))


def verify_frozen():
    path = FREEZE.relative_to(ROOT)
    assert FREEZE.read_bytes() == committed("HEAD", path)
    freeze_revision = git("log", "-1", "--format=%H", "--", path).decode().strip()
    subprocess.run(["git", "merge-base", "--is-ancestor", freeze_revision, "origin/main"],
                   cwd=ROOT, check=True)
    frozen = read(FREEZE)
    a27 = frozen["assets"]["a27"]
    for spec in [*frozen["source_pins"], frozen["executable"], frozen["assets"]["geometry"],
                 *frozen["assets"]["data"].values(),
                 *(b["raw"] for b in frozen["assets"]["books"].values()),
                 *(b["reproduced"] for b in frozen["archive_builds"].values()),
                 a27["rule"], a27["table"], *a27["sources"], *a27["books"]]:
        verify(spec)
    return frozen, freeze_revision


def unpack_window(path):
    head, sizes, *key = rows_of(path.read_text())
    stat = decode_fields(SD_FIELDS, head)
    stat["moves_by_size"] = dict(zip(range(2, 36), map(int, sizes), strict=True))
    stat["selected"] = window_key(key)
    return stat


def unpack_reader(path):
    lines = rows_of(path.read_text())
    space, n, *prelude = lines[0]
    assert space == "spaces" and len(prelude) == int(n)
    stat = dict(prelude_spaces=list(map(int, prelude)))
    records = []
    i = 1
    while i < len(lines):
        kind, *values = lines[i]
        i += 1
        if kind == "search":
            fields = ("cpu_s", "proposals", "evaluations", "accepted", "epochs",
                      "exact_evaluations", "awake_cap")
            stat.update(decode_fields(fields, values))
            continue
        if kind == "widths":
            assert len(values) == 34
            stat["coverage_by_size"] = {k: int(v) for k, v in enumerate(values, 2) if int(v) >= 0}
            continue
        info = {}
        if kind == "exact":
            when, language, width = values
            info.update(cpu_s=float(when), language_model=int(language), size=int(width))
            kind, *values = lines[i]
            i += 1
            assert kind == "witness"
        else:
            assert kind == "coverage"
        coverage, bits = values
        deck, bank, row = [list(map(int, line)) for line in lines[i:i + 3]]
        i += 3
        record = dict(key=dict(physical=deck, advance=1, sites=bank, row=row),
                      coverage=int(coverage), model_bits=float(bits), **info)
        if kind == "witness":
            records.append(record)
        else:
            stat["best_coverage"] = int(coverage)
    assert "cpu_s" in stat and all(a["model_bits"] < b["model_bits"] for a, b in zip(records, records[1:]))
    return stat, records


class Batch:
    """Own at most two worker processes and reserve their full caps before launch."""

    def __init__(self, directory, spent):
        self.directory = directory
        self.spent = spent
        self.active = {}

    def launch(self, label, argv, content, cap):
        base = self.directory / label
        base.mkdir(parents=True, exist_ok=True)
        inp, out, err = (base / suffix for suffix in ("wire.txt", "stdout.txt", "stderr.txt"))
        inp.write_text(content)
        with inp.open() as ir, out.open("w") as ow, err.open("w") as ew:
            proc = subprocess.Popen(argv, stdin=ir, stdout=ow, stderr=ew)
        self.active[label] = proc, inp, out, err, cap

    def finish(self, label, decode):
        proc, inp, out, err, cap = self.active.pop(label)
        if proc.returncode:
            raise RuntimeError(f"{label} failed with exit {proc.returncode}, see {err.relative_to(ROOT)}")
        row = decode(out)
        stat = row if isinstance(row, dict) else row[0]
        assert stat["cpu_s"] <= cap + 0.5
        self.spent += stat["cpu_s"]
        info = dict(input=pin(inp), output=pin(out), stderr=pin(err), cpu_s=stat["cpu_s"],
                    awake_cap=bool(stat["awake_cap"]), per_case_cap_s=cap)
        print(self.directory.name, label, f'{stat["cpu_s"]:.3f} CPU s', flush=True)
        return row, info

    def run(self, labels, argv, content, cap, decode):
        pending = deque(labels)
        results, seals = {}, {}
        try:
            while self.active or pending:
                if awake() >= deadline() + 5:
                    raise TimeoutError("Measured-awake deadline during active workers")
                for label, (proc, *_files) in list(self.active.items()):
                    if proc.poll() is not None:
                        results[label], seals[label] = self.finish(label, decode)
                reserved = sum(row[-1] for row in self.active.values())
                while pending and len(self.active) < 2 and self.spent + reserved + cap <= CPU_LIMIT:
                    label = pending.popleft()
                    self.launch(label, argv, content(label), cap)
                    reserved += cap
                if self.active:
                    time.sleep(0.5)
                elif pending:
                    for label in pending:
                        seals[label] = dict(status="aggregate_cpu_cap", per_case_cap_s=cap)
                    break
        finally:
            for proc, *_ in self.active.values():
                proc.terminate()
            for proc, *_ in self.active.values():
                try:
                    proc.wait(timeout=4)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()
            self.active.clear()
        return results, seals


def compatible(plain, flags):
    return all(flag < 0 or (letter == SPACE) == bool(flag)
               for text, marks in zip(plain, flags, strict=True)
               for letter, flag in zip(text, marks, strict=True))


def grade_named(packet, deck, run, answer, config, destination):
    stat, witnesses = run
    stat.update(emitted_witnesses=len(witnesses), readable=False, legal_matching_flags=False)
    if not witnesses:
        return stat
    for candidate in witnesses:
        key = candidate["key"]
        assert legal(key) and key["physical"] == deck and size(key["row"]) == candidate["size"]
        glyphs = packet["ciphertext"]
        plain = trace(key, glyphs)
        assert candidate["coverage"] == CELLS and replay_named(key, plain, glyphs)
        flags_ok = compatible(plain, packet["flags"])
        stat["legal_matching_flags"] |= flags_ok
        if answer is None:
            from eh1991_run import readability

            reading = readability({"readability": config}, {"kind": "practice"}, {"plaintext": plain})
            stat.setdefault("control_readability", []).append(reading)
            stat["readable"] |= reading["accepted"]
    selected = witnesses[-1]
    stat.update(replayed_bodies=9, selected_cpu_s=selected["cpu_s"], size=selected["size"],
                model_bits=selected["model_bits"], selected_flags_match=flags_ok)
    if answer is not None:
        planted = answer["plaintext"]
        assert replay_named(key_of(answer), planted, packet["ciphertext"])
        changes = [[i, t, a, b] for i, (observed, expected) in enumerate(zip(plain, planted, strict=True))
                   for t, (a, b) in enumerate(zip(observed, expected, strict=True)) if a != b]
        stat.update(correct_chars=CELLS - len(changes), certified_differences=changes,
                    readable=len(changes) <= CELLS - MIN_CORRECT and flags_ok)
    write(destination, dict(key=key, plaintext=plain))
    stat["selected"] = pin(destination)
    return stat


def support_delta(deck_result, answer):
    deck = deck_result["deck"]
    affine = affine_distance(deck, answer["q"])
    rotation = affine_distance(deck, answer["q"], full=False)
    original = {p for p, q in enumerate(answer["separator_row"]) if p != q}
    selected = {p for p, q in enumerate(deck_result["move"]) if p != q}
    aligned = {(p - answer["sites"][SPACE]) % 83 for p in original}
    mapped = {(affine["multiplier"] * p + affine["shift"]) % 83 for p in selected}
    return dict(affine_distance=affine, rotation_distance=rotation, planted_size=len(original),
                selected_size=len(selected), true_support_at_space_zero=selected == aligned,
                true_support_at_deck_affine=mapped == original,
                overlap_at_space_zero=len(selected & aligned), overlap_at_deck_affine=len(mapped & original))


def experiment(stage):
    start_stage(stage)
    if stage == 3:
        assert read(OUT / "STAGE2.json")["status"] == "PASS"
    frozen, rev = verify_frozen()
    folder = WORK / f"stage{stage}"
    if folder.exists():
        raise RuntimeError("Stage folder already exists. Preserve the original sealed experiment.")
    dirs = {n: folder / n for n in ("packets", "evaluator", "window", "reader", "selected")}
    for directory in dirs.values():
        directory.mkdir(parents=True)
    packets, answers, info = prepare(stage, frozen["assets"], check)
    inputs = {}
    for label, packet in packets.items():
        inp = dirs["packets"] / f"{label}.json"
        write(inp, packet)
        inputs[label] = info[label] | dict(packet=pin(inp))
        if label in answers:
            inputs[label]["answer_commitment"] = digest(answers[label])
    checkpoint(f"STAGE{stage}_PACKETS", status="DRAWN", freeze_revision=rev, cases=inputs)

    previous = 0 if stage == 2 else read(OUT / "STAGE2.json")["total_search_cpu_s"]
    cap = STAGE_CAPS[stage]
    windows = Batch(dirs["window"], previous)
    raw, window_seals = windows.run(
        STAGE_LABELS[stage], [str(EXE)],
        lambda tag: window_wire(packets[tag], f"stage{stage}/{tag}/window", cap, deadline()),
        cap, unpack_window)
    checkpoint(f"STAGE{stage}_WINDOW", status="SEALED", outputs=window_seals,
               stage_window_cpu_s=windows.spent - previous)

    eligible = [tag for tag in STAGE_LABELS[stage] if tag in raw
                and audit_window(packets[tag], raw[tag]["selected"])]
    readers = Batch(dirs["reader"], windows.spent)
    named, reader_seals = readers.run(
        eligible, reader_command(),
        lambda tag: reader_wire(packets[tag]["ciphertext"], raw[tag]["selected"]["deck"],
                                f"stage{stage}/{tag}/reader", READER_CAP, deadline()),
        READER_CAP, unpack_reader)
    checkpoint(f"STAGE{stage}_SEAL", status="SEALED", freeze_revision=rev, window=window_seals,
               reader=reader_seals, eligible=eligible, cumulative_search_cpu_s=readers.spent)

    rows = {}
    for label, data in inputs.items():
        check()
        answer = answers.get(label)
        if answer is not None:
            assert digest(answer) == data["answer_commitment"]
            path = dirs["evaluator"] / f"{label}.json"
            write(path, answer)
            data["sealed_answer"] = pin(path)
        if label not in raw:
            rows[label] = data | dict(status="aggregate_cpu_cap")
            continue
        stat = raw[label]
        key = stat.pop("selected")
        is_legal = label in eligible
        selection = dirs["selected"] / f"{label}-window.json"
        write(selection, key)
        row = data | dict(window=stat, selected=pin(selection), legal_deck=is_legal,
                          window_score=key["score"], window_guide=key["guide"],
                          raw_window_pairs=key["raw_pairs"], flag_mismatches=key["flag_mismatches"],
                          selected_size=key["size"])
        if answer is not None:
            row.update(support_delta(key, answer))
        elif data["role"] == "wrong":
            row["parent_key_reference"] = support_delta(key, answers[data["parent"]])
        if label in named:
            row["reader"] = grade_named(packets[label], key["deck"], named[label], answer,
                                         frozen["assets"]["a27"],
                                         dirs["selected"] / f"{label}-named.json")
        elif label in eligible:
            row["reader"] = dict(status="aggregate_cpu_cap")
        else:
            row["reader"] = dict(status="no_legal_deck")
        row["read"] = row["reader"].get("readable", False)
        row["gate_credit"] = bool(answer is not None and row["read"] and
                                  (stage == 3 or row["affine_distance"]["transpositions"] == 0))
        rows[label] = row

    incomplete = (len(raw) != len(packets) or len(named) != len(eligible) or
                  any(row["awake_cap"] for row in (*window_seals.values(), *reader_seals.values())
                      if "awake_cap" in row))
    passing = sum(row.get("gate_credit", False) for row in rows.values())
    controls = sum(row.get("legal_deck", False) for label, row in rows.items() if label not in answers)
    status = "INCOMPLETE" if incomplete else "PASS" if passing >= 3 and not controls else "GATE_FAIL"
    close = dict(status=status, freeze_revision=rev, qualifying_plants=passing,
                 legal_controls=controls, rows=rows, stage_window_cpu_s=windows.spent - previous,
                 stage_reader_cpu_s=readers.spent - windows.spent, total_search_cpu_s=readers.spent)
    if stage == 3 and status == "PASS":
        price = {}
        chain_times = [
            row["window"]["cpu_s"] + row["reader"].get("cpu_s", 0)
            for row in rows.values() if row["role"] == "plant"
        ]
        mean_chain = sum(chain_times) / len(chain_times)
        close["mean_chain_cpu_s_on_panel_plants"] = mean_chain
        for workers in (1, 2):
            cpu_s = 48 * 3600 * workers
            prices = [STAGE_CAPS[3], STAGE_CAPS[3] + READER_CAP]
            price[workers] = dict(at_full_window_cap=cpu_s // prices[0],
                                  at_full_chain_cap=cpu_s // prices[1],
                                  at_panel_plant_mean=int(cpu_s // mean_chain))
        close["price"] = price
    checkpoint(f"STAGE{stage}", **close)


def start_clock():
    path = OUT / "START.json"
    if path.exists():
        raise RuntimeError("Existing start clock")
    write(path, dict(start_utc=utc(), start_awake=awake(), awake_limit_s=10800,
                     stage0_awake_limit_s=1500, max_workers=2, lane=3, step=2019))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["start", "intake", "freeze", "pilot", "panel"])
    args = parser.parse_args()
    BUILD.mkdir(parents=True, exist_ok=True)
    jobs = {"start": start_clock, "intake": intake, "freeze": freeze,
            "pilot": lambda: experiment(2), "panel": lambda: experiment(3)}
    jobs[args.phase]()


if __name__ == "__main__":
    main()
