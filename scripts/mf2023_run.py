"""Run and audit move-first searches on synthetic Separator puzzle sheets."""

import hashlib
from itertools import pairwise
from math import comb, factorial
from random import Random
from statistics import median
import struct
import subprocess
import sys
from time import process_time

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write
from dr2012_model import SPACE, replay, split
from sd2019_cases import key_of
from wb2008_model import complete_bank, detector_edges, encode, replay as bank_replay
from wd2007_model import affine_distance

OUT = ROOT / "results/movefirst_2023_20261128"
WORK = OUT / "generated"
BUILD = WORK / "build"
OLD = ROOT / "results/spacedeck_2019_20261128"
CO = ROOT / "results/cipheronly_2000_20261128"
LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
DECKREADY = LANE2 / "results/deckready_2012_20261128"
TAGS = ("en2", "en11", "fi1", "fi2")
OPTIONS = ["clang++", "-O3", "-std=c++20", "-Wall", "-Wextra", "-Werror"]


def deadline(stage):
    start = read(OUT / "START.json")
    cap = start["stage0_cap_s"] if stage == 0 else start["awake_cap_s"] - 120
    return start["start_awake"] + cap


def checkpoint(name, stage, **fields):
    start = read(OUT / "START.json")
    if awake() >= deadline(stage):
        raise TimeoutError(f"Stage {stage} measured awake deadline")
    write(OUT / f"{name}.json", dict(utc=utc(), awake_s=round(awake()-start["start_awake"], 3),
                                    **fields))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def seed(label):
    return int(sha(f"mf2023-v1/{label}".encode())[:16], 16)


def git_blob(revision, path):
    return subprocess.check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)


def compile_code(source, target, extra=(), stage=0):
    subprocess.run([*OPTIONS, *extra, str(source), "-o", str(target)],
                   check=True, timeout=max(1, min(90, deadline(stage) - awake())))


def mach_layout(image):
    """Locate the Mach-O UUID and its ad-hoc code-signature hash."""
    magic, _, _, _, commands, _, _, _ = struct.unpack_from("<8I", image)
    assert magic == 0xFEEDFACF
    offset, uuid, signature = 32, None, None
    for _ in range(commands):
        kind, length = struct.unpack_from("<2I", image, offset)
        if kind == 0x1B:
            assert length == 24 and uuid is None
            uuid = offset + 8
        if kind == 0x1D:
            assert length == 16 and signature is None
            signature = struct.unpack_from("<I", image, offset + 8)[0]
        offset += length
    assert uuid is not None and signature is not None
    magic, _, slots, slot_kind, relative = struct.unpack_from(">5I", image, signature)
    assert (magic, slots, slot_kind) == (0xFADE0CC0, 1, 0)
    directory = signature + relative
    magic, length, _, flags, hash_offset, _, specials, count, limit = struct.unpack_from(
        ">9I", image, directory)
    width, kind, _, page_log = struct.unpack_from(">4B", image, directory + 36)
    assert (magic, flags, specials, width, kind) == (0xFADE0C02, 0x20002, 0, 32, 2)
    assert limit == signature and directory + length >= directory + hash_offset + count * width
    return uuid, directory + hash_offset, width, 1 << page_log, limit


def rebuild(name, revision, source, spec, archive_root, dependencies=()):
    archive = archive_root / spec["path"]
    verify(spec, archive)
    for path in (source, *dependencies):
        (BUILD / path).write_bytes(git_blob(revision, f"scripts/{path}"))
    target = BUILD / name
    compile_code(BUILD / source, target)
    raw = pin(target)
    actual = target.read_bytes()
    expected = archive.read_bytes()
    normalization = []
    if actual != expected:
        assert len(actual) == len(expected) and mach_layout(actual) == mach_layout(expected)
        uuid, hashes, width, page, limit = mach_layout(actual)
        assert uuid // page == (uuid + 15) // page
        slot = uuid // page
        region = slice(slot * page, min(limit, (slot + 1) * page))
        entry = hashes + slot * width
        assert actual[entry:entry + width] == hashlib.sha256(actual[region]).digest()
        repaired = bytearray(actual)
        repaired[uuid:uuid + 16] = expected[uuid:uuid + 16]
        repaired[entry:entry + width] = hashlib.sha256(repaired[region]).digest()
        assert repaired == expected
        target.write_bytes(repaired)
        normalization = [[uuid, 16], [entry, width]]
    subprocess.run(["codesign", "--verify", "--strict", str(target)], check=True, timeout=15)
    return dict(revision=revision, source=pin(BUILD / source),
                raw=raw, reproduced=verify(spec, target), linker_metadata_regions=normalization)


def wire(rows):
    return "".join(" ".join(map(str, row)) + "\n" for row in rows)


def packet_rows(packet):
    glyphs = packet["ciphertext"]
    offsets = [0]
    for body in glyphs:
        offsets.append(offsets[-1] + len(body))
    edges = detector_edges(packet["windows"])
    return [[len(glyphs), len(edges)], *([len(row), *row] for row in glyphs),
            *([offsets[i]+a, offsets[j]+b] for (i, a), (j, b) in edges)]


def archived(tag):
    base = OLD / "generated/stage2"
    receipt = read(OLD / "STAGE2.json")["rows"][tag]
    packet = read(base / "packets" / f"{tag}.json")
    answer = read(base / "evaluator" / f"{tag}.json")
    verify(receipt["packet"])
    verify(receipt["sealed_answer"])
    return packet, answer, receipt


def owned(name, program, data, stage, *args):
    job = WORK / name
    job.mkdir(parents=True, exist_ok=True)
    (job / "wire.txt").write_text(data)
    timeout = deadline(stage) - awake()
    if timeout <= 0:
        raise TimeoutError(f"Stage {stage} before {name}")
    with (job / "wire.txt").open() as src, (job / "stdout.txt").open("w") as dst, (
        job / "stderr.txt"
    ).open("w") as err:
        subprocess.run([str(BUILD / program), *map(str, args)], stdin=src, stdout=dst, stderr=err,
                       timeout=timeout, check=True)
    return (job / "stdout.txt").read_text().splitlines()


def known(tag, program, key, text, glyphs):
    stops = [deadline(0)]
    data = wire([[-1, 1, seed(f"intake/{tag}/{program}"), 0, *stops], key["physical"],
                 *([len(row), *row] for row in glyphs), key["sites"], key["row"]])
    models = [CO / "generated/en.lm"]
    if program == "co2012-v1":
        models.append(CO / "generated/fi.lm")
    status, output = owned(f"intake/{tag}-{program}", program, data, 0, *models)
    assert status.split()[:2] == ["decode", "1027"]
    assert split(list(map(int, output.split())), glyphs) == text
    return replay(key, text, glyphs)


def coordinates(answer):
    shift = answer["sites"][SPACE]
    deck = answer["q"][shift:] + answer["q"][:shift]
    row = [(answer["separator_row"][(i+shift) % 83] - shift) % 83 for i in range(83)]
    return deck, row


def intake():
    if not (OUT / "STAGE0_START.json").exists():
        checkpoint("STAGE0_START", 0, status="RUNNING", deadline_awake=deadline(0))
    sd = read(OLD / "FREEZE.json")
    co = read(CO / "PROTOCOL.json")
    dr = read(DECKREADY / "FREEZE.json")
    builds = [
        rebuild("sd2019-v1", "5c125d489", "sd2019_v1.cpp", sd["executable"], ROOT,
                ("sd2019_wb.cpp",)),
        rebuild("co2000-v1", "a4f91ba5a", "co2000_v1.cpp", co["executable"], ROOT),
        rebuild("co2012-v1", "815395ed8", "dr2012_v1.cpp", dr["executable"], LANE2),
    ]
    for lang, spec in read(OLD / "STAGE0.json")["assets"]["data"].items():
        if lang.endswith("-model"):
            verify(spec, CO / f"generated/{lang[:-6]}.lm")
    fi, answer, _ = archived("fi1")
    checks = {program: known("fi1", program, key_of(answer), answer["plaintext"], fi["ciphertext"])
              for program in ("co2000-v1", "co2012-v1")}
    packet, answer, old = archived("en11")
    named = read(ROOT / verify(old["reader"]["selected"])["path"])
    assert named["plaintext"] == answer["plaintext"]
    checks["en11_archived_reader"] = known("en11", "co2012-v1", named["key"], named["plaintext"],
                                          packet["ciphertext"])
    checkpoint("STAGE0_BUILDS", 0, status="PASS", builds=builds, checks=checks)
    original = (OLD / "generated/stage2/window/en11/wire.txt").read_text().splitlines()
    original[0] = wire([[*original[0].split()[:2], deadline(0)]]).strip()
    header, sizes, fit, raw_deck, raw_row = owned(
        "intake/en11-sd2019-v1", "sd2019-v1", "\n".join(original)+"\n", 0)
    deck, row = [list(map(int, line.split())) for line in (raw_deck, raw_row)]
    assert int(fit.split()[0]) >= 0 and coordinates(answer) == (deck, row)
    assert deck == named["key"]["physical"] and row == named["key"]["row"]
    checkpoint("STAGE0_REPLAY", 0, status="PASS", search_cpu_s=float(header.split()[0]),
               exact_normalized_deck=True, exact_normalized_move=True, selected_size=11,
               checks=checks, outputs=pin(WORK / "intake/en11-sd2019-v1/stdout.txt"))


def prefix_rows(packet, readers=27, low=2, high=35):
    glyphs, flags = packet["ciphertext"], packet["flags"]
    rows = [[readers, low, high, len(glyphs)]]
    for body, decisions in zip(glyphs, flags, strict=True):
        known = [(g, f) for g, f in zip(body, decisions, strict=True) if f >= 0]
        assert all(f < 0 for f in decisions[len(known):])
        rows.append([len(known), *(x for pair in known for x in pair)])
    return rows


def move_wire(packet, stage, cap, probes=None, max_rows=10000, **framing):
    mode = "search" if probes is None else "probe"
    rows = [[mode, cap, deadline(stage), max_rows], *prefix_rows(packet, **framing)]
    if probes is not None:
        rows.extend([[len(probes)], *probes])
    return wire(rows)


def fields(line, label):
    keyword, *values = line.split()
    assert keyword == label
    return values


def move_records(lines, low=2):
    known, spaces, leading, pinned, observed, segments, edges = map(int, fields(lines[0], "input"))
    cpu, capped, limit, nodes, rejected, leaves = fields(lines[-3], "summary")
    widths = [int(x) for x in fields(lines[-2], "widths")]
    depths = [int(x) for x in fields(lines[-1], "depths")]
    moves = [tuple(map(int, fields(line, "move")[1:])) for line in lines[1:-3]]
    assert len(moves) == len(set(moves)) == int(leaves) == sum(widths)
    stats = dict(cpu_s=float(cpu), capped=bool(int(capped)), row_limit=bool(int(limit)),
                 nodes=int(nodes), rejected_nodes=int(rejected), survivors=int(leaves),
                 complete_by_size=dict(enumerate(widths, low)),
                 rejected_subtrees_by_depth={i: n for i, n in enumerate(depths) if n},
                 supplied_cells=known, supplied_spaces=spaces, known_leading_spaces=leading,
                 pinned_glyphs=pinned, pinned_observations=observed, segments=segments, links=edges)
    return stats, moves


def draw_row(n, width, rng):
    sites = rng.sample(range(n), width)
    images = sites[:]
    while any(a == b for a, b in zip(sites, images)):
        rng.shuffle(images)
    row = list(range(n))
    for p, q in zip(sites, images):
        row[p] = q
    return row


def toy_draw(n, readers, width, repeat):
    rng = Random(seed(f"toy/{n}/{repeat}"))
    bank_choices = list(range(2, n - 1, 2))
    bank = rng.sample(bank_choices, readers - 1) + [0]
    while True:
        move = draw_row(n, width, rng)
        if move.index(n - 1) not in bank:
            break
    space = readers - 1
    length = 7 if repeat == 0 else 13
    plain = [[rng.randrange(readers) for _ in range(length + b)] for b in range(3)]
    plain[0][0] = space
    plain[1][1] = space
    deck = rng.sample(range(n), n)
    cipher = encode(plain, deck, move, bank)
    assert all(a != b for body in cipher for a, b in pairwise(body))
    flags = [[int(letter == space) for letter in row] for row in plain]
    for b in range(3):
        flags[b][-b-1:] = [-1] * (b+1)
    assert bank_replay(cipher, deck, move, 0, flags, readers)
    return dict(ciphertext=cipher, flags=flags), tuple(move)


def toys():
    results = []
    compile_code(ROOT / "scripts/mf2023_toy.cpp", BUILD / "mf2023-toy")
    for n, readers in ((11, 3), (13, 4), (15, 4), (17, 5)):
        binary = f"mf2023-move{n}"
        compile_code(ROOT / "scripts/mf2023_move.cpp", BUILD / binary, [f"-DMF_CARDS={n}"])
        for repeat in range(4):
            packet, truth = toy_draw(n, readers, repeat+2, repeat)
            for changed in (False, True) if repeat == 0 else (False,):
                if changed:
                    # Same leading space now names a glyph which the original
                    # flag prefix had already pinned to a different reset slot.
                    packet["ciphertext"][0][0] = packet["ciphertext"][1][1]
                label = f"toys/n{n}-{repeat}-{int(changed)}"
                framing = dict(readers=readers, high=5)
                native = owned(f"{label}/search", binary, move_wire(packet, 0, 120, max_rows=0,
                                                                    **framing), 0)
                brute = owned(f"{label}/brute", "mf2023-toy",
                              wire([[n], *prefix_rows(packet, **framing)]), 0)
                stats, rows = move_records(native)
                expected = {tuple(map(int, fields(line, "move")[1:])) for line in brute[:-1]}
                tested, = map(int, fields(brute[-1], "tested"))
                assert not stats["capped"] and set(rows) == expected
                assert changed or truth in expected
                results.append(dict(cards=n, true_width=repeat+2, changed=changed,
                                    tested=tested, witnesses=len(expected),
                                    truth_survives=truth in expected, **stats))
    compile_code(ROOT / "scripts/mf2023_move.cpp", BUILD / "mf2023-move")
    compile_code(ROOT / "scripts/mf2023_deck.cpp", BUILD / "mf2023-deck")
    checkpoint("STAGE0_TOYS", 0, status="PASS", cases=results,
               enumerated=sum(r["tested"] for r in results), cases_with_leading_space=len(results),
               executables=[pin(BUILD / name) for name in ("mf2023-move", "mf2023-deck", "mf2023-toy")])


def probe_rows_for(tag, truth, selected):
    rng = Random(seed(f"stage1/{tag}/probes"))
    metadata = [("true", 0), ("sd2019-selected", 0)]
    probe_rows = [truth, selected]
    for width in range(2, 36):
        for i in range(8):
            move = draw_row(83, width, rng)
            if move == truth:
                continue
            metadata.append(("random", width))
            probe_rows.append(move)
    for src in range(83):
        dst = rng.choice([p for p in range(83) if p != src])
        row = truth[:]
        row[src], row[dst] = row[dst], row[src]
        metadata.append(("two_arrow_change", src))
        probe_rows.append(row)
    return metadata, probe_rows


def pilot_probes(tag, packet, truth, selected):
    metadata, probe_rows = probe_rows_for(tag, truth, selected)
    lines = owned(f"stage1/{tag}/probes", "mf2023-move", move_wire(packet, 1, 5, probe_rows), 1)
    cpu = float(fields(lines[-3], "summary")[0])
    depths = [int(fields(line, "probe")[0]) for line in lines[1:-3]]
    checks = [dict(kind=kind, index=index, first_rejection_depth=depth)
              for (kind, index), depth in zip(metadata, depths, strict=True)]
    return dict(cpu_s=cpu, true_survives=depths[0] == -1, old_rejection_depth=depths[1],
                checks=checks, pin=pin(WORK / f"stage1/{tag}/probes/stdout.txt"))


def pinned_audit(packet, move):
    """Walk a deck of reset-coordinate labels rather than any guessed glyph deck."""
    glyphs, flags = packet["ciphertext"], packet["flags"]
    events, frames = {}, []
    for body, known in zip(glyphs, flags, strict=True):
        state, timeline = list(range(83)), []
        for t, (glyph, flag) in enumerate(zip(body, known, strict=True)):
            if flag < 0:
                break
            frames.append((glyph, flag, state))
            state = state[1:] + state[:1]
            if flag:
                timeline.append(t)
                events.setdefault((tuple(timeline), glyph), frames[-1][2][0])
                state = [state[p] for p in move]
    glyph_slot, slot_glyph, conflicts = {}, {}, 0
    for (timeline, glyph), slot in sorted(events.items(),
                                          key=lambda item: (len(item[0][0]), item[0][0][0])):
        if glyph_slot.get(glyph) == slot:
            continue
        if glyph in glyph_slot or slot in slot_glyph:
            conflicts += 1
        else:
            glyph_slot[glyph], slot_glyph[slot] = slot, glyph
    occupied, mismatches = {0}, 0
    for glyph, flag, state in frames:
        if glyph not in glyph_slot:
            continue
        site = state.index(glyph_slot[glyph])
        mismatches += (site == 0) != bool(flag)
        occupied.add(site)
    forbidden = move.index(82)
    neighboring = sum((p+1) % 83 in occupied for p in occupied)
    complete = complete_bank(occupied, forbidden, 27, 83)
    pinned = set(g for _, g in events)
    neighbor_pins = sum(
        f == 1 and 0 <= t + delta < len(known) and known[t+delta] >= 0 and
        body[t+delta] in pinned
        for body, known in zip(glyphs, flags, strict=True)
        for t, f in enumerate(known) for delta in (-1, 1))
    return dict(fits=not conflicts and not mismatches and complete is not None,
                anchor_assignments=len(glyph_slot), anchor_conflicts=conflicts,
                old_anchor_merit=len(glyph_slot)-84*conflicts, distinct_space_glyphs=len(pinned),
                space_neighbor_pins=neighbor_pins, occupied_sites=len(occupied),
                space_flag_mismatches=mismatches, adjacent_site_pairs=neighboring,
                forbidden_site_used=forbidden in occupied)


def tail_certificate(packet, deck, move):
    """Count a family sharing every pinned glyph trajectory under the supplied prefix."""
    pins = {g for row, flags in zip(packet["ciphertext"], packet["flags"], strict=True)
            for g, flag in zip(row, flags, strict=True) if flag == 1}
    queried = {82}  # Preserve the forbidden reader for the no-double rule.
    for row, flags in zip(packet["ciphertext"], packet["flags"], strict=True):
        last = {g: t for t, (g, f) in enumerate(zip(row, flags, strict=True)) if f >= 0 and g in pins}
        state = deck[:]
        for t, f in enumerate(flags):
            if f < 0:
                break
            state = state[1:] + state[:1]
            if f:
                queried.update(p for p, g in enumerate(state) if last.get(g, -1) > t)
                state = [state[p] for p in move]
    free_from = set(range(83)) - queried
    push = [move.index(p) for p in range(83)]
    free_to = {push[p] for p in free_from}
    diagonal = len(free_from & free_to)
    remaining = len(free_from)
    fixed = sum(p == push[p] for p in queried)
    by_width = {w: 0 for w in range(2, 36)}
    all_counts = 0
    for j in range(diagonal+1):
        matches = comb(diagonal, j) * sum(
            (-1)**i * comb(diagonal-j, i) * factorial(remaining-j-i)
            for i in range(diagonal-j+1))
        all_counts += matches
        width = 83 - fixed - j
        if width in by_width:
            by_width[width] = matches
    assert all_counts == factorial(remaining)
    if remaining > 1:
        a, b = sorted(free_to)[:2]
        alternate = move[:]
        alternate[a], alternate[b] = alternate[b], alternate[a]
        assert pinned_audit(packet, alternate)["fits"]
    assert by_width[sum(i != p for i, p in enumerate(move))] > 0
    return dict(queried_sources=sorted(queried), free_sources=sorted(free_from),
                free_targets=sorted(free_to), common_source_target_count=diagonal,
                fixed_among_queried=fixed, certified_by_size=by_width,
                certified_total=sum(by_width.values()))


def tails():
    assert (OUT / "STAGE1_START.json").is_file()
    checkpoint("STAGE1_TAILS_START", 1, status="RUNNING")
    cases = {}
    for tag in TAGS:
        packet, answer, _ = archived(tag)
        cases[tag] = tail_certificate(packet, *coordinates(answer))
    checkpoint("STAGE1_TAILS", 1, status="PASS", cases=cases,
               interpretation="Lower bounds. Every completion preserves all space-pinned "
                              "glyph trajectories through their last supplied observation and "
                              "preserves the no-double forbidden reader.")


def stage1_aux():
    assert not (OUT / "STAGE1.json").exists()
    checkpoint("STAGE1_AUX_START", 1, status="RUNNING", gate_effect="none",
               exact_low_widths=[2, 3], low_width_cpu_cap_per_sheet=4)
    cases = {}
    start = process_time()
    for tag in TAGS:
        packet, answer, old = archived(tag)
        _, move = coordinates(answer)
        selected = read(ROOT / verify(old["selected"])["path"])
        metadata, probes = probe_rows_for(tag, move, selected["move"])
        audit = [pinned_audit(packet, row) for row in probes]
        outline = {}
        for (kind, index), row in zip(metadata, audit, strict=True):
            key = f"random/{index}" if kind == "random" else kind
            section = outline.setdefault(key, dict(count=0, anchor_consistent=0, bank_consistent=0))
            section["count"] += 1
            section["anchor_consistent"] += row["anchor_conflicts"] == 0
            section["bank_consistent"] += row["fits"]
        search = owned(f"stage1_aux/{tag}/move", "mf2023-move",
                       move_wire(packet, 1, 4, high=3), 1)
        stats, _ = move_records(search)
        cases[tag] = dict(probe_fit=[row["fits"] for row in audit], probe_groups=outline,
                          low_width_search=stats)
    cpu = process_time() - start
    checkpoint("STAGE1_AUX", 1, status="PASS", cases=cases, diagnostic_cpu_s=cpu,
               search_cpu_s=sum(case["low_width_search"]["cpu_s"] for case in cases.values()))


def deck_search(tag, packet, move, mode, cap, stage=1):
    data = wire([[mode, seed(f"{stage}/{tag}/deck/{mode}"), cap, deadline(stage)],
                 *packet_rows(packet), *packet["flags"], move])
    name = f"stage{stage}/{tag}/deck-{mode}"
    lines = owned(name, "mf2023-deck", data, stage)
    cpu, capped, nodes, leaves, pruned, first_legal = fields(lines[0], "summary")
    fit, guide, raw, flags = map(int, fields(lines[1], "score"))
    deck = [int(x) for x in fields(lines[2], "deck")] if len(lines) == 3 else None
    witness = None
    if fit >= 0:
        witness = bank_replay(packet["ciphertext"], deck, move, 0, packet["flags"])
        assert witness
    out = dict(cpu_s=float(cpu), capped=bool(int(capped)), nodes=int(nodes), leaves=int(leaves),
               suffix_rejections=int(pruned), first_legal_cpu_s=float(first_legal),
               legal=bool(witness), score=fit, guidance=guide, raw_pairs=raw,
               flag_mismatches=flags, output=pin(WORK / name / "stdout.txt"))
    return out, deck, witness


def stage1():
    assert read(OUT / "STAGE0_REPLAY.json")["status"] == read(OUT / "STAGE0_TOYS.json")["status"] == "PASS"
    checkpoint("STAGE0", 0, status="PASS", receipts=["STAGE0_BUILDS.json", "STAGE0_REPLAY.json",
                                                   "STAGE0_TOYS.json"])
    checkpoint("STAGE1_START", 1, status="RUNNING", order=TAGS, widths=[2, 35],
               cpu_cap_per_sheet=dict(move=270, prefix_deck=45, suffix_deck=125, probes=5),
               candidate_row_limit=10000, rank="Deterministic propagation DFS acceptance order",
               diagnostic_only=True)
    rows = {}
    for tag in TAGS:
        packet, answer, old = archived(tag)
        deck, move = coordinates(answer)
        selected = read(ROOT / verify(old["selected"])["path"])
        probes = pilot_probes(tag, packet, move, selected["move"])
        original_audit = pinned_audit(packet, selected["move"])
        truth_audit = pinned_audit(packet, move)
        assert truth_audit["fits"] == probes["true_survives"], f"Move oracle disagreement on {tag}"
        assert original_audit["fits"] == (probes["old_rejection_depth"] < 0)
        if not probes["true_survives"]:
            checkpoint("STAGE1", 1, status="FAIL", gate="G1", failed_truth=tag,
                       independent_truth_audit=truth_audit, rows=rows)
            return
        data = move_wire(packet, 1, 270)
        lines = owned(f"stage1/{tag}/move", "mf2023-move", data, 1)
        moves, candidates = move_records(lines)
        moves["output"] = pin(WORK / f"stage1/{tag}/move/stdout.txt")
        rank = candidates.index(tuple(move))+1 if tuple(move) in candidates else None
        searches = {}
        for mode, cap in (("prefix", 45), ("suffix", 125)):
            result, found, witness = deck_search(tag, packet, move, mode, cap)
            result["exact_deck"] = found == deck
            result["swaps"] = affine_distance(found, deck)["transpositions"] if found else None
            if witness:
                names = dict(zip([(s-answer["sites"][SPACE]) % 83 for s in answer["sites"]],
                                 range(27), strict=True))
                if found == deck:
                    recovered = [[names[p] for p in body] for body in witness[0]]
                    assert recovered == answer["plaintext"]
                    key = dict(physical=found, advance=1, sites=list(names), row=move)
                    result["replayed_bodies"] = len(replay(key, recovered, packet["ciphertext"]))
            searches[mode] = result
        evidence = [d["first_rejection_depth"] for d in probes["checks"][2:]
                    if d["first_rejection_depth"] >= 0]
        rows[tag] = dict(true_size=sum(i != p for i, p in enumerate(move)),
                         true_move_survives=probes["true_survives"], true_move_rank=rank,
                         moves=moves, supplied_move_deck=searches, probes=probes,
                         rejection_depth_median=median(evidence) if evidence else None,
                         old_size=selected["size"], old_move_correct_arrows=sum(
                             a == b for a, b in zip(selected["move"], move)),
                         old_anchor_conflicts=old["window"]["fewest_anchor_conflicts"],
                         old_exact_leaves=old["window"]["prefix_leaves"],
                         independent_pin_audits=dict(true=truth_audit, old_selected=original_audit),
                         cpu_s=moves["cpu_s"] + probes["cpu_s"]
                               + sum(entry["cpu_s"] for entry in searches.values()))
        checkpoint("STAGE1_PROGRESS", 1, status="RUNNING", rows=rows)
        print(tag, "move rank", rank, "survivors", moves["survivors"],
              "exact deck", {k: v["exact_deck"] for k, v in searches.items()}, flush=True)
    passed = all(item["true_move_survives"] for item in rows.values()) and all(
        (rows[tag]["true_move_rank"] is not None and rows[tag]["true_move_rank"] <= 64)
        or (not rows[tag]["moves"]["capped"] and not rows[tag]["moves"]["row_limit"]
            and rows[tag]["moves"]["survivors"] <= 64)
        for tag in ("fi1", "fi2"))
    total = sum(row["cpu_s"] for row in rows.values())
    assert total <= 1800
    checkpoint("STAGE1", 1, status="PASS" if passed else "FAIL", gate="G1", rows=rows,
               search_cpu_s=total)


def finalize_diagnostics():
    pilot = read(OUT / "STAGE1.json")
    aux = read(OUT / "STAGE1_AUX.json")
    tails_record = read(OUT / "STAGE1_TAILS.json")
    assert aux["status"] == tails_record["status"] == "PASS"
    retained = {}
    comparison = {}
    for tag, row in pilot["rows"].items():
        audit = aux["cases"][tag]
        fitted = [probe["first_rejection_depth"] < 0 for probe in row["probes"]["checks"]]
        assert fitted == audit["probe_fit"], f"Probe paths disagree with the literal oracle on {tag}"
        counts = audit["probe_groups"]["two_arrow_change"]
        comparison[tag] = dict(compared_probe_rows=len(fitted),
                               local_changes_passing_anchors=counts["anchor_consistent"],
                               local_changes_passing_bank=counts["bank_consistent"],
                               observed_arcs=len(tails_record["cases"][tag]["queried_sources"]),
                               complete_widths_2_to_3=not audit["low_width_search"]["capped"])
        packet, answer, _ = archived(tag)
        expected_deck, supplied_move = coordinates(answer)
        case = WORK / "stage1" / tag
        write(case / "packet.json", packet)
        exact = []
        for kind, deck in row["supplied_move_deck"].items():
            if not deck["exact_deck"]:
                continue
            raw = (ROOT / verify(deck["output"])["path"]).read_text().splitlines()
            found = [int(x) for x in fields(raw[2], "deck")]
            assert found == expected_deck and deck["replayed_bodies"] == 9
            output = case / f"exact-{kind}-deck.json"
            write(output, dict(physical=found, row=supplied_move, space_site=0,
                               role="supplied-move positive control"))
            exact.append(pin(output))
        retained[tag] = dict(packet=pin(case / "packet.json"), exact_decks=exact,
                             move_search=row["moves"]["output"],
                             move_search_input=pin(case / "move/wire.txt"))
    cpu = dict(main_stage1=pilot["search_cpu_s"], low_width_stage1=aux["search_cpu_s"],
               direct_probe_audit=aux["diagnostic_cpu_s"],
               archived_rerun=read(OUT / "STAGE0_REPLAY.json")["search_cpu_s"])
    cpu["stage1"] = cpu["main_stage1"] + cpu["low_width_stage1"] + cpu["direct_probe_audit"]
    cpu["combined"] = cpu["stage1"] + cpu["archived_rerun"]
    assert cpu["stage1"] < read(OUT / "START.json")["stage1_cpu_cap_s"]
    checkpoint("AUDIT", 1, status="PASS", comparisons=comparison, cpu_s=cpu)
    saved = [p for p in WORK.rglob("*") if p.is_file()]
    checkpoint("RETAINED", 1, status="PASS", archived_diagnostics=retained,
               build=[pin(p) for p in sorted(BUILD.iterdir()) if p.is_file()],
               sources=[pin(ROOT / "scripts" / name) for name in
                        ("mf2023_run.py", "mf2023_move.cpp", "mf2023_deck.cpp", "mf2023_toy.cpp",
                         "sd2019_v1.cpp", "sd2019_wb.cpp")],
               retained_file_count=len(saved), retained_bytes=sum(p.stat().st_size for p in saved),
               retained_toy_wires_and_oracle_outputs=True)


if __name__ == "__main__":
    environment(WORK / "tmp")
    BUILD.mkdir(parents=True, exist_ok=True)
    {"intake": intake, "toys": toys, "pilot": stage1, "tails": tails,
     "pilot-aux": stage1_aux, "audit": finalize_diagnostics}[sys.argv[1]]()
