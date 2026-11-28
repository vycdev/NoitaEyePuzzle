"""Run the gated synthetic schedule-price measurements and the one Eye layout count."""
import argparse
import csv
from datetime import datetime
from functools import cache
from hashlib import sha256
from io import StringIO
from itertools import pairwise, product
from math import log2
from random import Random
import subprocess

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write

OUT = ROOT / "results/schedprice_2027_20261128"
WORK = OUT / "generated"
environment(WORK / "tmp")

from scipy.stats import beta
from cd1917_intake import encode as coordinate_encrypt
from dr2012_model import replay
from el1774_model import universal_no_double
from fs1883_geometry import forks, scan
from fm1577_common import decrypt, encrypt
from ls1748_data import encode as tokens
from nj1775_run import parse_body
from ra1941_model import derangement, key
from wb2008_model import prefix_schedule
from wi2013_model import law_free
import wl2011_cases
from sp2027_model import (
    MAX_WORD, SCALE, Schedule, clock_cut, edges, ends_for, fork_cells, prefix_edges,
    score_bits, transition_table, wire,
)

WINDOW_2011 = ROOT / "results/windowlegal_2011_20261128"
TRIM = ROOT / "results/windowimply_2013_20261128"
ARCHIVE = ROOT / "results/spacedeck_2019_20261128"
CORPUS = ROOT / "results/cipheronly_2000_20261128/PROTOCOL.json"
ARCHIVED_TAGS = ("en11", "en2", "fi1", "fi2")
NEW_TAGS = ("en1", "en2", "fi1", "fi2")
RUNGS = (8, 16, 24, 32, 46, None)
SEPARATOR = 26
DRAWS = 250_000
ALPHA = .05 / (8 * len(RUNGS))
BINARY = WORK / "sp2027_rank"


def check(reserve=60):
    start = read(OUT / "START.json")
    sample = datetime.fromisoformat(start["clock_sample_utc"])
    origin = datetime.fromisoformat(start["utc"])
    seconds = awake() - start["uptime_seconds"] + (sample - origin).total_seconds()
    if seconds + reserve >= start["hard_awake_seconds"]:
        raise TimeoutError(f"Awake cap at {seconds:.3f}s, including a {reserve}s reserve")
    return seconds


def receipt(name, **data):
    row = dict(utc=utc(), awake_seconds=round(check(reserve=0), 3), **data)
    write(OUT / (name + ".json"), row)
    print(name, row["awake_seconds"], row.get("status", ""), flush=True)


def begin(stage):
    check()
    if stage:
        assert read(OUT / f"STAGE{stage - 1}.json")["status"] == "PASS"
    if not (OUT / f"STAGE{stage}_START.json").exists():
        receipt(f"STAGE{stage}_START", status="STARTED")


def seed(label):
    return int.from_bytes(sha256(f"sp2027-v1/{label}".encode()).digest()[:8], "big")


@cache
def geometry():
    original = read(WINDOW_2011 / "EYE_LAYOUT.json")
    trimmed = read(TRIM / "FREEZE.json")["layout"]
    assert all(original[k] == trimmed[k] for k in ("lengths", "opening_pairs", "opening_tree"))
    return original, trimmed


def source(spec):
    for root in (ROOT, ROOT.with_name("NoitaEyePuzzle")):
        path = root / spec["path"]
        if path.is_file():
            verify(spec, path)
            return path.read_text(encoding="utf-8-sig")
    raise FileNotFoundError(spec["path"])


@cache
def books():
    return read(CORPUS)


def archived(tag):
    row = read(ARCHIVE / "STAGE2.json")["rows"][tag]
    packet, answer = map(lambda field: read(ROOT / verify(row[field])["path"]),
                         ("packet", "sealed_answer"))
    glyphs = packet["ciphertext"]
    plain = answer["plaintext"]
    key = dict(physical=answer["q"], advance=1, sites=answer["sites"], row=answer["separator_row"])
    assert replay(key, plain, glyphs) == list(map(len, glyphs))
    assert scan(glyphs) == list(map(tuple, packet["windows"]))
    assert packet["flags"] == prefix_schedule(packet, plain)
    return packet, answer


def pack(tag, plain, planted):
    check()
    reset, moves, sites = key("Separator16", seed(f"{tag}/bank"), seed(f"{tag}/move/0"))
    rng = Random(seed(f"{tag}/move/retry"))
    rejects = 0
    while not universal_no_double(moves[SEPARATOR], SEPARATOR, sites):
        check()
        moves[SEPARATOR] = derangement(rng, rng.sample(range(83), 16))
        rejects += 1
    assert all(universal_no_double(row, letter, sites) for letter, row in enumerate(moves))
    assert sum(i != j for i, j in enumerate(moves[SEPARATOR])) == 16
    glyphs = encrypt(plain, reset, moves, sites)
    assert decrypt(glyphs, reset, moves, sites) == plain
    assert coordinate_encrypt(sites, reset, moves, plain) == glyphs
    assert law_free({"glyphs": glyphs}, planted)["injective"]
    return (dict(ciphertext=glyphs, windows=scan(glyphs), planted=planted),
            dict(plaintext=plain, q=reset, sites=sites, separator_row=moves[SEPARATOR],
                 key_rejections=rejects))


def save_sheet(tag, packet, answer, meta):
    path = WORK / "sheets" / (tag + ".json")
    path.parent.mkdir(exist_ok=True)
    write(path, dict(packet=packet, answer=answer, source=meta))
    return pin(path)


def tie_audit(packet, answer, original=None):
    eye, trimmed = geometry()
    original = original or eye
    opening = list(map(tuple, original["opening_pairs"]))
    glyphs, plain = packet["ciphertext"], answer["plaintext"]
    assert list(map(len, glyphs)) == list(map(len, plain)) == original["lengths"]
    assert forks(glyphs) == forks(plain) == opening
    assert all(a != b for row in glyphs for a, b in pairwise(row))
    prefix, copies = prefix_edges(opening), edges(trimmed["windows"])
    mismatch = dict(prefix=[], copies=[])
    for label, ties in (("prefix", prefix), ("copies", copies)):
        for (i, t), (j, s) in ties:
            if (plain[i][t] == SEPARATOR) != (plain[j][s] == SEPARATOR):
                mismatch[label].append([i, t, j, s])
        if not mismatch[label]:
            assert all(plain[i][t] == plain[j][s] for (i, t), (j, s) in ties)
    return dict(prefix_pairs=len(prefix), trim_pairs=len(copies), mismatch=mismatch,
                raw_detector_mismatches=sum(
                    (plain[i][t] == SEPARATOR) != (plain[j][s] == SEPARATOR)
                    for (i, t), (j, s) in edges(packet["windows"])),
                raw_detector_pairs=len(edges(packet["windows"])))


def rank(model, bits, table, draws, label, force_sample=False, alpha=ALPHA):
    threshold = score_bits(model, bits, table)
    args = [str(BINARY), "sample"] if force_sample else [str(BINARY)]
    remaining = read(OUT / "START.json")["hard_awake_seconds"] - check()
    output = subprocess.run(args, text=True, input=wire(model, threshold, draws, seed(label), table),
                            capture_output=True, check=True, timeout=min(180, remaining - 30))
    import json
    row = json.loads(output.stdout)
    if "exact" in row:
        value = log2(1 + row["exact"])
        return row | dict(cost_units=threshold, log2_position=value, band=[value, value])
    envelope = row["log2_envelope"]
    successes = row["accepted"]
    lo = float(beta.ppf(alpha / 2, successes, draws - successes + 1)) if successes else 0
    hi = float(beta.ppf(1 - alpha / 2, successes + 1, draws - successes)) if successes < draws else 1

    def position(rate):
        return log2(1 + 2**envelope * rate) if rate else 0

    squares = row["sum_squared_weights"]
    return row | dict(cost_units=threshold, log2_position=position(row["sum_weights"] / draws),
                      band=[position(lo), position(hi)], nominal_alpha=alpha,
                      effective_samples=row["sum_weights"]**2 / squares if squares else 0)


def toys():
    rng = Random(seed("toy"))
    rows = []
    for case in range(30):
        check()
        n = rng.randrange(4, 8)
        maximum = rng.randrange(3, 6)
        depth = rng.randrange(1, 3)
        glyphs = [[1] * n, [1] * depth + [2] * (n - depth)]
        opening = prefix_edges([(0, 1, depth)])
        copies = [] if case % 3 == 0 else [((0, n - 2), (1, n - 1))]
        model = Schedule(glyphs, [n] * 2, opening, copies, [(0, depth), (1, depth)], maximum)
        # The brute-force oracle tests original row constraints and scores every
        # assignment before looking at either native ranking path.
        values = [[rng.uniform(.11, .79) for _ in range(maximum + 2)] for _ in range(5)]
        table = transition_table(values, (0.82, 1.17) if case % 2 else (1, 1), maximum)
        valid = [bits for bits in product((0, 1), repeat=len(model.groups)) if model.legal(bits)]
        lower, upper, _ = model.count()
        assert lower <= len(valid) <= upper
        ordered = sorted((score_bits(model, bits, table), bits) for bits in valid)
        refs = [ordered[0], ordered[len(ordered) // 2], ordered[-1]]
        for arm, (threshold, bits) in enumerate(refs):
            exact = sum(cost < threshold for cost, _ in ordered)
            expected = log2(1 + exact)
            label = f"toy/{case}/{arm}"
            direct = rank(model, bits, table, 0, label)
            sampled = rank(model, bits, table, 160_000, label, force_sample=True, alpha=.0001)
            assert direct["exact"] == exact
            error = abs(sampled["log2_position"] - expected)
            assert sampled["band"][0] - 1e-12 <= expected <= sampled["band"][1] + 1e-12
            assert error <= .5, (case, arm, error)
            rows.append(dict(case=case, arm=arm, states=len(valid), exact=exact, exact_log2=expected,
                             sample_log2=sampled["log2_position"], band=sampled["band"], error=error,
                             count_bounds=[lower, upper], copies=len(copies), fork_ratio=case % 2 == 1))
    return rows


def stage0():
    begin(0)
    original, trimmed = geometry()
    assert len(edges(trimmed["windows"])) == 246
    assert sorted(set(d for _, _, d in original["opening_pairs"])) == [2, 5, 9, 20, 24]
    assert len(original["opening_pairs"]) == 36
    spec = books()["plant_specs"]
    parts = wl2011_cases.source_parts(original)
    rows = {}
    for tag in ARCHIVED_TAGS:
        packet, answer = archived(tag)
        archive_pins = read(ARCHIVE / "STAGE2.json")["rows"][tag]
        rows[f"archived-{tag}"] = tie_audit(packet, answer) | {
            field: archive_pins[field] for field in ("packet", "sealed_answer")}
    for tag in NEW_TAGS:
        check()
        book = spec[tag[:2] + "0"]["raw"]
        prose = parse_body(source(book))[1]
        corpus = list(tokens(prose[len(prose) // 4:3 * len(prose) // 4], 27))
        label = f"intake-{tag}"
        plain, meta = wl2011_cases.draw_source(original, corpus, f"sp2027/{label}", parts,
                                               max_word=MAX_WORD)
        packet, answer = pack(label, plain, original["windows"])
        rows[label] = tie_audit(packet, answer) | {"sheet": save_sheet(label, packet, answer, meta),
                                                  "source_pin": book}
    mismatches = sum(len(bad) for row in rows.values() for bad in row["mismatch"].values())
    if mismatches:
        receipt("STAGE0", status="FAIL", mismatches=mismatches, sheets=rows)
        return
    checks = toys()
    assert len(checks) >= 20
    write(OUT / "TOYS.json", checks)
    receipt("STAGE0", status="PASS", mismatches=0, sheets=rows, toy_cases=30,
            toy_rank_checks=len(checks), max_log2_error=max(row["error"] for row in checks),
            layout=pin(WINDOW_2011 / "EYE_LAYOUT.json"), trim=pin(TRIM / "FREEZE.json"))


def counts(glyphs, scan_windows, trimmed, plain=None):
    cuts = ends_for(glyphs, scan_windows)
    shared = prefix_edges(forks(glyphs))
    copies = edges(trimmed["windows"])
    before = Schedule(glyphs, cuts, shared, ())
    after = Schedule(glyphs, cuts, shared, copies)
    lower, upper, audit = after.count()
    row = dict(ends=cuts, raw_bits=len(before.cells), shared_bits=len(before.groups),
               window_bits=len(after.groups),
               trim_pairs_touching=sum(a in after.at or b in after.at for a, b in copies),
               trim_pairs_both=sum(a in after.at and b in after.at for a, b in copies),
               legal_count_integer_bounds=[lower, upper], legal_bits=[log2(lower), log2(upper)],
               **audit)
    if plain is not None:
        bits = after.truth(plain)
        row["truth_legal"] = after.legal(bits)
        row["truth_shared_space_nodes"] = sum(before.truth(plain))
        row["truth_window_tied_space_nodes"] = sum(bits)
    return row


def stage1():
    begin(1)
    original, trimmed = geometry()
    commitment = read(WINDOW_2011 / "EYE_ACCESS.json")["source"]
    receipt("EYE_ACCESS", status="ONE_LAYOUT_READ", path=commitment["path"],
            scope="Only trigram body glyph layout, for the fixed structural count")
    content = (ROOT / commitment["path"]).read_bytes()
    assert len(content) == commitment["bytes"] and sha256(content).hexdigest() == commitment["sha256"]
    names = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
    by_name = {name: {} for name in names}
    for item in csv.DictReader(StringIO(content.decode())):
        index, glyph = int(item["index"]), int(item["value"])
        row = by_name[item["message"]]
        assert index not in row and glyph == int(item["digits_base5"], 5) and 0 <= glyph < 83
        row[index] = glyph
    glyphs = []
    for row, length in zip(by_name.values(), original["lengths"], strict=True):
        assert sorted(row) == list(range(length + 1))
        glyphs.append([row[t] for t in range(1, length + 1)])
    assert list(map(len, glyphs)) == original["lengths"]
    assert forks(glyphs) == list(map(tuple, original["opening_pairs"]))
    windows = scan(glyphs)
    assert windows == list(map(tuple, original["windows"]))
    eye = counts(glyphs, windows, trimmed)
    eye["scan_windows"] = len(windows)
    del glyphs
    rows = {}
    for tag in ARCHIVED_TAGS:
        check()
        packet, answer = archived(tag)
        rows[f"archived-{tag}"] = counts(packet["ciphertext"], packet["windows"], trimmed,
                                        answer["plaintext"])
    for tag in NEW_TAGS:
        check()
        sheet = read(WORK / "sheets" / f"intake-{tag}.json")
        packet, answer = sheet["packet"], sheet["answer"]
        rows[f"intake-{tag}"] = counts(packet["ciphertext"], packet["windows"], trimmed,
                                      answer["plaintext"])
    write(OUT / "TIES.json", dict(opening_pairs=original["opening_pairs"],
                                 opening_tree=original["opening_tree"],
                                 original_windows=original["windows"],
                                 trim_windows=trimmed["windows"],
                                 prefix_edges=prefix_edges(original["opening_pairs"]),
                                 trim_edges=edges(trimmed["windows"])))
    receipt("STAGE1", status="PASS", eye=eye, sheets=rows, eye_glyph_reads=1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", type=int, choices=range(4))
    args = parser.parse_args()
    if args.stage == 0:
        stage0()
    elif args.stage == 1:
        stage1()
    elif args.stage == 2:
        from sp2027_text import stage2
        stage2()
    else:
        from sp2027_text import stage3
        stage3()


if __name__ == "__main__":
    import sys
    sys.modules["sp2027_run"] = sys.modules["__main__"]
    main()
