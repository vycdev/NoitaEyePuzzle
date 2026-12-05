"""Generate controls, exhaust a three-origin menu, and replay its certificates."""

import argparse
from collections import Counter, defaultdict
from itertools import product
import json
from math import comb
import os
from pathlib import Path
from runpy import run_path
import subprocess
from time import perf_counter

PRIMARY = run_path(str(Path(__file__).with_name("run.py")))
BULK, NOTE, RESULTS, WIDTHS = (PRIMARY[key] for key in ("BULK", "NOTE", "RESULTS", "WIDTHS"))
carriers, check_freeze, digest, now, save = (PRIMARY[key] for key in ("carriers", "check_freeze", "digest", "now", "save"))
from controls import NATIVE, distinct, dual395, protocol, replay
from feasibility import PERIOD, SIZE, starts

HERE = Path(__file__).resolve().parent
TOOLS = ("starts_menu", "starts_replay")
RUNOS = {"EN": range(2, 9), "FI": range(9, 16)}
CPU_CAP = 900
NAMESPACE = "W413|three-origin-controls"
FLAGS = ("-std=c++17", "-O3", "-Wall", "-Wextra", "-Werror")
MENU = (1, 33 * (2**8 - 1), comb(33, 2) * (3**8 - 2 * 2**8 + 1))


def legal_draw(books, language, index, attempt, occupied, origin_choices):
    width = NATIVE[language]

    def stream(*parts):
        return protocol.seeded(NAMESPACE, language, index, attempt, *parts)

    anchors = distinct.draw_anchors(stream("anchors"))
    chart, _ = dual395.chart_draw(protocol.pairing(stream("phase-pairs")), anchors, PERIOD, SIZE)
    glyphs = list(range(SIZE))
    stream("glyph-order").shuffle(glyphs)
    tails = [0, *sorted(stream("start-origins").sample(range(1, PERIOD), 2))]
    starts = [0, *(tails[d] for d in stream("start-vector").choice(origin_choices))]
    runes = stream("runes")
    pending, wires, windows = defaultdict(list), {"paired": [], "nearest": []}, []
    for panel, (framed, start) in enumerate(zip(protocol.LENGTHS, starts)):
        length = framed - 1
        number = runes.choice(RUNOS[language])
        book = books[number]
        support = dual395.fast_support(book, chart, occupied[number] + pending[number],
                                       (start, glyphs.index(66)), length, protocol)
        count = protocol.popcount(support)
        if count == 0:
            return f"empty_panel_{panel}", None
        index_in_support = stream("window", panel).randrange(count)
        lo = protocol.kth_bit(support, index_in_support)
        end = lo + length
        pending[number].append((lo, end))
        windows.append([number, lo, end, count, index_in_support])
        for arm, key in (("paired", "paired"), ("nearest", "neighbor")):
            wires[arm].append(dual395.natural_row(book.source[lo:end], glyphs, chart[key], start))
    missing = [SIZE - len({g for row in wire for g in row[1:]}) for wire in wires.values()]
    if any(missing):
        return "missing_" + "_".join(map(str, missing)), None
    return "accepted", {"charts": chart, "glyph_order": glyphs, "origins": starts, "width": width,
                        "windows": windows, "wires": wires}


def verify_natural(frame, books):
    for arm, key, multiplicity in (("paired", "paired", 2), ("nearest", "neighbor", 1)):
        shifts = frame["charts"][key]
        assert set(Counter(shifts).values()) == {multiplicity}
        wheel = replay.deck_rows(shifts, frame["glyph_order"])
        for row, start, (number, lo, hi, *_) in zip(frame["wires"][arm], frame["origins"], frame["windows"]):
            observed = row[1:]
            ranks = books[number - 1][lo:hi]
            banks = [wheel[(start + i) % PERIOD] for i in range(len(ranks))]
            assert tuple(bank.index(g) for bank, g in zip(banks, observed)) == tuple(ranks)
            assert all(b < frame["width"] for b in ranks) and all(a != b for a, b in zip(ranks, ranks[1:]))
            assert row == [66, *(bank[b] for bank, b in zip(banks, ranks))]


def generate():
    before = perf_counter()
    resets = [digits for digits in product(range(3), repeat=8) if 1 in digits and 2 in digits]
    assert len(resets) == 3**8 - 2 * 2**8 + 1
    cases = []
    for language, loader in (("EN", protocol.english_runes), ("FI", protocol.finnish_runes)):
        parsed = loader()
        independent = replay.independent_books(language)
        books, occupied = {}, defaultdict(list)
        for number in RUNOS[language]:
            assert list(parsed[number - 1]) == list(independent[number - 1])
            books[number] = protocol.Rune(parsed[number - 1])
        for index in range(4):
            outcomes = []
            case = {"language": language, "index": index, "attempts": outcomes, "status": "proposal_cap"}
            cases.append(case)
            for attempt in range(1, protocol.PROPOSALS + 1):
                verdict, frame = legal_draw(books, language, index, attempt, occupied, resets)
                outcomes.append(verdict)
                if frame is not None:
                    break
            if frame is None:
                continue
            assert len(set(frame["origins"])) == 3 and frame["origins"][0] == 0
            for number, lo, hi, *_ in frame["windows"]:
                assert all(hi <= a or b <= lo for a, b in occupied[number])
                occupied[number].append((lo, hi))
            verify_natural(frame, independent)
            try:
                euler = protocol.euler_twin(frame["wires"]["paired"], NAMESPACE, language, index)
            except RuntimeError as err:
                case.update(status="euler_cap", error=str(err))
                continue
            if euler == frame["wires"]["paired"]:
                case["status"] = "euler_identity"
                continue
            for row, twin in zip(frame["wires"]["paired"], euler):
                assert row[:24] == twin[:24] and row[-1] == twin[-1]
                assert Counter(zip(row, row[1:])) == Counter(zip(twin, twin[1:]))
            frame["wires"]["euler"] = euler
            case.update(frame, status="complete")
            for wire in frame["wires"].values():
                assert tuple(map(len, wire)) == tuple(protocol.LENGTHS)
                assert all(row[0] == 66 and all(a != b for a, b in zip(row, row[1:])) for row in wire)
                assert {g for row in wire for g in row[1:]} == set(range(SIZE))
    return cases, perf_counter() - before


def json_payload(wire):
    return "".join(" ".join(map(str, (len(row) - 1, *row[1:]))) + "\n" for row in wire)


def csv_payload(wire):
    encoded = []
    for row in wire:
        for phase in range(PERIOD):
            observed = set(row[1 + phase::PERIOD])
            low = sum(1 << x for x in observed if x < 64)
            high = sum(1 << (x - 64) for x in observed if x >= 64)
            encoded.append(f"{low} {high}")
    return "\n".join(encoded) + "\n"


def do_preflight(first, second, cases, binaries):
    circle = json.loads((RESULTS / "circle.json").read_text())
    inputs = []
    for width in WIDTHS:
        prior = circle["eyes"]["9"][str(width)]["masks"]
        for mask, detail in enumerate(prior):
            assert detail["mask"] == mask
            reason = {"one_phase": 1, "two_phases": 2, "three_phases": 3}.get(detail["0"].get("reason"), 0)
            inputs.append((first, second, [width, *starts(mask, 9)], reason))
    tags = []
    for case in cases:
        for arm, wire in case.get("wires", {}).items():
            inputs.append((wire, wire, [case["width"], *case["origins"]], None if arm == "euler" else 0))
            tags.append((case["language"], case["index"], arm))
    outcomes = []
    for tool, format_wire, channel in zip(binaries, (json_payload, csv_payload), (0, 1)):
        body = [str(len(inputs))]
        for trial in inputs:
            body.extend((format_wire(trial[channel]).rstrip(), " ".join(map(str, trial[2]))))
        out = subprocess.run([str(tool), "single"], input="\n".join(body) + "\n", text=True,
                             check=True, stdout=subprocess.PIPE)
        decisions = list(map(int, out.stdout.split()))
        assert len(decisions) == len(inputs)
        assert all(got == expected for got, (_, _, _, expected) in zip(decisions, inputs) if expected is not None)
        outcomes.append(decisions)
    assert len(cases) == 8 and all(case["status"] == "complete" for case in cases)
    assert all((first == 0) == (second == 0) for first, second in zip(*outcomes))
    control_status = [dict(language=lang, index=i, arm=arm, status=score)
                      for (lang, i, arm), score in zip(tags, outcomes[0][len(WIDTHS) * 256:])]
    return {"old_menu_checks_per_route": len(WIDTHS) * 256, "fresh_checks_per_route": len(tags),
            "controls": control_status}


def build(work):
    env = dict(os.environ, TMPDIR=str(work))
    compiler = subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0]
    for tool in TOOLS:
        subprocess.run(["clang++", *FLAGS, str(HERE / f"{tool}.cpp"), "-o", str(work / tool)], check=True, env=env)
    return compiler


def prepare(work, receipts):
    before = perf_counter()
    work.mkdir(parents=True, exist_ok=True)
    receipts.mkdir(parents=True, exist_ok=True)
    check_freeze()
    compiler = build(work)
    code = [Path(__file__), *(HERE / f"{tool}.cpp" for tool in TOOLS)]
    protocol_text = NOTE.read_text().split("### Follow-up D", 1)[1].split("\n## ", 1)[0].strip()
    freeze = {
        "utc": now(), "protocol": "### Follow-up D" + protocol_text, "menu": MENU, "declared_width": 28,
        "cpu_cap_each_route": CPU_CAP, "compiler": compiler, "compiler_flags": FLAGS,
        "source": {p.name: digest(p) for p in code}, "binaries": {tool: digest(work / tool) for tool in TOOLS},
        "primary_freeze_sha256": digest(RESULTS / "freeze.json"), "circle_sha256": digest(RESULTS / "circle.json"),
        "seed_namespace": NAMESPACE,
    }
    save(receipts / "starts_extension_freeze.json", freeze)
    cases, elapsed = generate()
    cases_path = work / "fresh_three_origin_controls.json"
    save(cases_path, cases)
    first, second, _ = carriers()
    status = do_preflight(first, second, cases, [work / tool for tool in TOOLS])
    inputs = {"panel_json.txt": json_payload(first), "phase_csv.txt": csv_payload(second)}
    for name, value in inputs.items():
        with (work / name).open("x", encoding="utf-8") as file:
            file.write(value)
    status.update({"proposals": sum(len(case["attempts"]) for case in cases),
                   "generation_wall_seconds": elapsed, "wall_seconds": perf_counter() - before,
                   "control_sha256": digest(cases_path), "input_sha256": {name: digest(work / name) for name in inputs}})
    save(receipts / "starts_extension_preflight.json", status)
    print(status, flush=True)


def check_stages(work, receipts):
    frozen = json.loads((receipts / "starts_extension_freeze.json").read_text())
    preflight = json.loads((receipts / "starts_extension_preflight.json").read_text())
    assert frozen["primary_freeze_sha256"] == digest(RESULTS / "freeze.json")
    assert frozen["circle_sha256"] == digest(RESULTS / "circle.json")
    assert all(digest(HERE / name) == expected for name, expected in frozen["source"].items())
    assert all(digest(work / name) == expected for name, expected in frozen["binaries"].items())
    assert all(digest(work / name) == expected for name, expected in preflight["input_sha256"].items())


def stage(work, receipts, tool, action, input_name):
    check_stages(work, receipts)
    before = perf_counter()
    binary, proof = work / tool, work / "starts_certificates.bin"
    if action == "menu":
        assert not proof.exists()
    else:
        results = json.loads((receipts / "starts_extension_search.json").read_text())
        assert digest(proof) == results["sha256"]
    with (work / input_name).open() as file:
        output = subprocess.run([str(binary), action, str(proof), str(CPU_CAP)], stdin=file, text=True, check=True,
                                stdout=subprocess.PIPE)
    counts, *last = output.stdout.strip().splitlines()
    rows = [list(map(int, line.split())) for line in (counts, *last[:-1])]
    assert [row[0] for row in rows] == [1, 2, 3]
    _, incomplete, _, duration = last[-1].split()
    data = {"per_origin_count": [row[1:] for row in rows], "cpu_seconds": float(duration),
            "wall_seconds": perf_counter() - before, "cap": bool(int(incomplete)),
            "declared": MENU, "sha256": digest(proof), "bytes": proof.stat().st_size}
    n = sum(sum(r) for r in data["per_origin_count"])
    if not data["cap"]:
        assert [sum(r) for r in data["per_origin_count"]] == list(MENU)
        assert data["bytes"] == 4 * n
    if action == "replay":
        for verified, issued in zip(data["per_origin_count"], results["per_origin_count"]):
            if not data["cap"]:
                assert verified == issued
            else:
                assert all(a <= b for a, b in zip(verified, issued))
        data["unverified"] = sum(MENU) - n
        data["fully_excluded"] = data["unverified"] == 0 and not any(r[0] for r in data["per_origin_count"])
        target = "starts_extension_replay.json"
    else:
        target = "starts_extension_search.json"
    save(receipts / target, data)
    print(data, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "eye", "replay"))
    parser.add_argument("--rebuild", action="store_true", help="use a separate ignored rebuild directory")
    args = parser.parse_args()
    work = BULK / ("starts_rebuild" if args.rebuild else "starts_extension")
    receipts = work / "receipts" if args.rebuild else RESULTS
    if args.stage == "prepare":
        prepare(work, receipts)
    elif args.stage == "eye":
        stage(work, receipts, "starts_menu", "menu", "panel_json.txt")
    else:
        stage(work, receipts, "starts_replay", "replay", "phase_csv.txt")


if __name__ == "__main__":
    main()
