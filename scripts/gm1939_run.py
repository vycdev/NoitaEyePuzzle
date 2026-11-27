"""Run the menu-free growth experiment on explicitly named synthetic packets."""

import argparse
from itertools import permutations, product
import json
import os
from pathlib import Path
from random import Random
import shutil
import subprocess
from unittest.mock import patch

from cd1917_intake import audit, encode, support
from cd1917_run import wire
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/growfree_1939_20261127"
WORK = OUT / "generated"
PRIOR = ROOT / "results/sealen600_1935_20261127"
FR = ROOT / "results/frontiers_1930_20261127"
CD = ROOT / "results/clampdfs_1917_20261127"
DW = ROOT / "results/deckwithheld_1923_20261127"
SRC = ROOT / "scripts/gm1939_growth.cpp"
BIN = WORK / "gm1939_growth"
DW_BIN = WORK / "gm1939_dw1923"
BUILD = ["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror"]
STAGE_TARGET = (1200, 4500, 5400, 900)
PILOT = ("EN1-600", "R1")


def start():
    if (OUT / "START.json").exists():
        raise FileExistsError(OUT / "START.json")
    free_disk()
    write(OUT / "START.json", dict(utc=utc(), awake_origin=awake(), hard_awake_seconds=14400,
                                  step=1939, lane=2, max_native_workers=2))


def checkpoint(name, **fields):
    item = dict(utc=utc(), awake_seconds=round(awake() - read(OUT / "START.json")["awake_origin"], 3),
                disk_free_bytes=shutil.disk_usage(ROOT).free, **fields)
    write(OUT / f"{name}.json", item)
    print(name, fields.get("status", ""), item["awake_seconds"], flush=True)
    return item


def begin(stage):
    free_disk()
    start = read(OUT / "START.json")["awake_origin"]
    end = start + 14400 - (120 if stage < 3 else 0)
    if awake() >= end:
        raise TimeoutError(f"Step 1939 awake cap before stage {stage}")
    previous = read(OUT / f"STAGE{stage}_START.json")
    if previous:
        return previous["hard_deadline_awake"]
    checkpoint(f"STAGE{stage}_START", status="RUNNING", hard_deadline_awake=end,
               target_seconds=STAGE_TARGET[stage])
    return end


def call(args, end, **kwargs):
    if awake() >= end:
        raise TimeoutError("Step 1939 awake cap")
    return subprocess.run(args, check=True, timeout=max(0.1, end - awake()), **kwargs)


def frozen_json(path, commit, end):
    old = call(["git", "show", f"{commit}:{path.relative_to(ROOT)}"], end, capture_output=True)
    assert old.stdout == path.read_bytes()
    return read(path)


def checked(spec):
    return read(ROOT / verify(spec)["path"])


def archive_specs():
    return read(PRIOR / "REHEARSAL_INPUTS.json")["packets"]


def packet_for(tag):
    if tag == "EN1-600":
        return checked(read(PRIOR / "REPLAY.json")["packet"])
    return checked(archive_specs()[tag]["packet"])


def truth_for(tag):
    if tag == "EN1-600":
        spec = read(ROOT / "results/jointmenu_1896_20261127/jm1896_INTAKE.json")["decks"]["EN1"]["truth"]
        return checked(spec)
    path = f"generated/sealen600_1935/evaluator/{tag}.json"
    spec = next(item for item in read(PRIOR / "RETENTION.json")["retained"] if item["path"] == path)
    return checked(spec)["key"]


def fixed_moves(packet):
    return {0: list(range(packet["n"]))} | dict(packet.get("moves", []))


def wire_case(path, packet, rows=None):
    assert all(row == fixed_moves(packet)[x] for x, row in (rows or {}).items()
               if x in fixed_moves(packet))
    rows = fixed_moves(packet) | (rows or {})
    reset = [-1] * packet["n"]
    for p, g in packet.get("names", []):
        reset[p] = g
    wire(path, packet, reset, [(1, rows[x]) if x in rows else (-1, [])
                              for x in range(packet["a"])])


def run_dw(label, packet, rows, end, cap=15):
    folder = WORK / label
    folder.mkdir(exist_ok=True)
    puzzle, keys, decision, pilot = (folder / name for name in
                                    ("puzzle.txt", "keys.jsonl", "decision.json", "pilot.json"))
    wire_case(puzzle, packet, rows)
    call([DW_BIN, "first", puzzle, keys, decision, str(cap), "0", str(end), pilot], end)
    result = read(decision)
    records = [json.loads(line) for line in keys.read_text().splitlines()]
    assert len(records) == result["keys"]
    return result, records


def stage0():
    end = begin(0)
    ff_path = FR / "FREEZE.json"
    cd_path = CD / "cd1917_FREEZE.json"
    dw_path = DW / "dw1923_FREEZE.json"
    ff = frozen_json(ff_path, "7bd0ba818", end)
    dw = frozen_json(dw_path, "44f9f25dc", end)
    cd = read(cd_path)
    assert (ff["version"], cd["engine_version"]) == ("ff1930-v2", "cd1917-v1")
    verified = [verify(item) for item in (*ff["code"], ff["native"], ff["inherited_binary"],
                                         *cd["sources"], cd["binary"], cd["checks"], cd["intake"],
                                         dw["driver"], dw["patch"], *dw["inherited_sources"])]
    packet_checks = {tag: {field: verify(row[field]) for field in ("packet", "mask")}
                     for tag, row in archive_specs().items()}
    answers_access = {tag: os.access(ROOT / f"generated/sealen600_1935/evaluator/{tag}.json", os.R_OK)
                      for tag in ("EN0-600", "R1", "R2", "R3")}
    source = WORK / "dw1923_search.cpp"
    if source.exists():
        source.unlink()
    with (ROOT / dw["patch"]["path"]).open("rb") as diff:
        call(["patch", "-s", "-o", source, ROOT / cd["sources"][0]["path"]], end, stdin=diff)
    verified.append(verify(dw["source"], source))
    call([*BUILD, source, "-o", DW_BIN], end)
    built_pin = pin(DW_BIN)
    if built_pin["sha256"] != dw["binary"]["sha256"]:
        archived = ROOT.with_name("NoitaEyePuzzle") / dw["binary"]["path"]
        verify(dw["binary"], archived)
        shutil.copy2(archived, DW_BIN)
    verified.append(verify(dw["binary"], DW_BIN))

    archive = read(PRIOR / "REPLAY.json")
    packet = checked(archive["packet"])
    witness = checked(archive["witness"])
    replay = audit(packet, witness)
    assert replay == archive["replay"] and replay["letters"] == 1027
    toy = dict(n=5, a=3, sites=[0, 2, 4])
    q = [1, 3, 2, 4, 0]
    moves = [list(range(5)), [2, 1, 0, 3, 4], [0, 2, 3, 1, 4]]
    words = [[0, 1, 2, 1, 0, 2, 2, 1], [2, 0, 1, 0, 0, 0, 1, 2]]
    toy.update(crib=words, ciphertext=encode(toy["sites"], q, moves, words))
    result, keys = run_dw("intake_toy", toy, dict(enumerate(moves)), end)
    assert result["status"] == "KEY" and keys[0]["q"] == q
    checkpoint("STAGE0", status="PASS", freezes=[pin(path) for path in (ff_path, cd_path, dw_path)],
               verified=verified, dw_local_build=built_pin, packets=packet_checks,
               evaluator_readable=answers_access, en1_witness=archive["witness"],
               en1_replay=replay, toy_replay=audit(toy, keys[0]))


def folder(label):
    directory = WORK / label
    directory.mkdir(exist_ok=True)
    return directory


def run_growth(tag, packet, cap, end, rows=None, *, handoff=True):
    free_disk()
    directory = WORK / tag
    directory.mkdir()
    puzzle, decision, keyfile = (directory / s for s in ("puzzle.txt", "growth.json", "key.json"))
    wire_case(puzzle, packet, rows)
    with (directory / "native.log").open("w") as log:
        call([BIN, puzzle, decision, keyfile, str(cap), str(end)], end + 2,
             stdout=log, stderr=log)
    native = read(decision)
    key = read(keyfile) if keyfile.stat().st_size else None
    assert (native["status"] == "KEY") == bool(key)
    report = dict(status=native["status"], cpu_seconds=native["solver_cpu_seconds"],
                  cpu_budget=cap, growth=pin(decision), wire=pin(puzzle),
                  stop="growth")
    if not key:
        return report, None
    report.update(growth_key=pin(keyfile), growth_replay=audit(packet, key))
    if handoff:
        import ff1926_intake as intake
        import ff1926_run as reader

        engine = ROOT / read(FR / "FREEZE.json")["native"]["path"]
        policy = [(1, row) for row in key["T"]]
        with patch.multiple(reader, folder=folder, ENGINE=engine), patch.object(intake, "folder", folder):
            finish, key = reader.search(packet, key["q"], policy, f"{tag}_handoff",
                                        cap - report["cpu_seconds"], end)
        report.update(handoff=finish, status=finish["status"],
                      stop="full replay" if key else "handoff",
                      cpu_seconds=report["cpu_seconds"] + finish["cpu_seconds"])
    if key:
        final = directory / "selected.json"
        write(final, key)
        report.update(selected=pin(final), replay=audit(packet, key))
    return report, key


def toy_oracle(packet):
    n, a, sites = (packet[k] for k in ("n", "a", "sites"))
    legal = [p for p in permutations(range(n)) if len(support(p)) <= 4]
    identity = tuple(range(n))
    fixed = fixed_moves(packet)
    name_clamps = packet.get("names", [])
    letters = {p: x for x, p in enumerate(sites)}
    tested = 0
    for reset in permutations(range(n)):
        if any(reset[p] != g for p, g in name_clamps):
            continue
        for mutable in product(*((tuple(fixed[x]),) if x in fixed else legal
                                 for x in range(1, a))):
            rows = (identity, *mutable)
            tested += 1
            ok = True
            for glyphs, known in zip(packet["ciphertext"], packet["crib"], strict=True):
                deck = reset
                for g, k in zip(glyphs, known, strict=True):
                    x = letters.get(deck.index(g))
                    if x is None or (k is not None and x != k):
                        ok = False
                        break
                    advanced = deck[1:] + deck[:1]
                    deck = tuple(advanced[p] for p in rows[x])
                if not ok:
                    break
            if ok:
                return True, tested
    return False, tested


def toys(end):
    rng = Random(193901)
    results = []
    for i in range(48):
        n, a = (5, 3) if i % 6 == 5 else (4, 3)
        cards = list(range(n))
        moves = [cards]
        for _ in range(1, a):
            choices = rng.sample(cards, rng.choice((0, 2, 3, 4)))
            row = cards[:]
            for p, q in zip(choices, choices[1:] + choices[:1]):
                row[p] = q
            moves.append(row)
        sites, reset = rng.sample(cards, a), rng.sample(cards, n)
        words = [[rng.randrange(a) for _ in range(rng.randint(4, 9))] for _ in range(3)]
        crib = [[x if rng.random() > .35 else None for x in line] for line in words]
        cipher = encode(sites, reset, moves, words)
        if i % 4 == 3:
            b, t = rng.randrange(len(cipher)), rng.randrange(4)
            cipher[b][t] = (cipher[b][t] + rng.randrange(1, n)) % n
        packet = dict(n=n, a=a, sites=sites, crib=crib, ciphertext=cipher)
        if i % 5 == 4:
            packet["names"] = [[p, reset[p]] for p in rng.sample(cards, 2)]
        if i % 7 == 6:
            packet["moves"] = [[1, moves[1]]]
        label = f"checked_toy_{i:02}"
        write(WORK / f"{label}.json", packet)
        expected, checked_tuples = toy_oracle(packet)
        result, key = run_growth(label, packet, 12, end, handoff=False)
        native = checked(result["growth"])
        assert result["status"] == ("KEY" if expected else "KEYLESS"), (label, native)
        results.append(dict(label=label, status=result["status"], tuples_checked=checked_tuples,
                            backjumps=native["backjumps"], skips=native["skipped_levels"],
                            learned_projections=sum(s["learned_projections"] for s in native["stages"]),
                            projection_skips=sum(s["projection_skips"] for s in native["stages"]),
                            relaxed_wildcard_arc_trials=sum(s["wildcard_arc_trials"]
                                                           for s in native["stages"][:-1]),
                            replay=bool(key), **({"key": result["selected"]} if key else {})))
    assert any(r["status"] == "KEYLESS" for r in results)
    assert any(r["replay"] and r["backjumps"] for r in results)
    assert any(r["replay"] and r["relaxed_wildcard_arc_trials"] for r in results)
    return results


def edge_cases(end):
    q = [2, 1, 3, 0]
    base = [0, 1, 2, 3]
    moves = [base, base, [1, 0, 2, 3]]
    words = [[2, 0, 0, 2, 1]]
    wildcard = dict(n=4, a=3, sites=[0, 1, 2], names=list(enumerate(q)),
                    crib=[[None, 0, 0, 2, 1]], ciphertext=encode([0, 1, 2], q, moves, words))
    r, key = run_growth("forced_wildcard", wildcard, 12, end, handoff=False)
    stats = checked(r["growth"])
    assert key and toy_oracle(wildcard)[0] and stats["stages"][0]["wildcard_arc_trials"] > 0
    # The reset fixes the hidden glyph at row 2's site, and the next observed
    # glyph requires more than a cyclic advance before row 2 grows.
    assert q.index(wildcard["ciphertext"][0][0]) == wildcard["sites"][2]
    assert wildcard["ciphertext"][0][1] != q[1]
    write(WORK / "forced_wildcard.json", wildcard)

    rng = Random(193902)
    for i in range(24):
        sites = base[:]
        moves = [base, rng.sample(base, 4), base, rng.sample(base, 4)]
        words = [[1] + [rng.choice((0, 1, 3)) for _ in range(10)], [2]]
        if 3 not in words[0]:
            continue
        packet = dict(n=4, a=4, sites=sites, crib=words, ciphertext=encode(sites, q, moves, words))
        name = f"backjump_toy_{i:02}"
        report, selected = run_growth(name, packet, 12, end, handoff=False)
        native = checked(report["growth"])
        assert selected
        if native["skipped_levels"] and native["backjumps"]:
            assert toy_oracle(packet)[0] and native["row_order"] == [1, 2, 3]
            assert selected["T"][1] != base
            has_key, tuples = toy_oracle(packet | {"moves": [[1, base]]})
            assert not has_key
            write(WORK / f"{name}.json", packet)
            return dict(forced_wildcard=r, skipped_irrelevant_row=report,
                        wrong_early_row=1, irrelevant_row=2, trials=i + 1,
                        identity_row_1_refuted=True, identity_tuples_checked=tuples)
    raise AssertionError("No toy skipped the unused row while undoing the earlier binding")


def wrong_move(packet, moves):
    # A legal swap that moves the previous emitted glyph to a site where the
    # next known observation has a different glyph, irrespective of the reset.
    for known, glyphs in zip(packet["crib"], packet["ciphertext"], strict=True):
        for x, y, g, h in zip(known[:-1], known[1:], glyphs[:-1], glyphs[1:], strict=True):
            if x is None or y is None or x in fixed_moves(packet) or g == h:
                continue
            n, sites = packet["n"], packet["sites"]
            source, dest = (sites[x] - 1) % n, sites[y]
            wrong = list(range(n))
            wrong[source], wrong[dest] = dest, source
            if wrong != moves[x]:
                return x, wrong
    raise AssertionError("No adjacent refutation witness")


def stage1_checks():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = begin(1)
    call([*BUILD, SRC, "-o", BIN], end)
    controls = toys(end)
    tag = "EN1-600"
    en1 = packet_for(tag)
    truth = truth_for(tag)
    moves = dict(enumerate(truth["T"]))
    full, key = run_growth("checked_planted_EN1", en1, 30, end, moves)
    assert key and full["replay"]["letters"] == 1027 and full["replay"]["messages"] == 9
    full["planted_letters_correct"] = sum(x == y for b, c in zip(key["plaintext"], truth["plaintext"], strict=True)
                                          for x, y in zip(b, c, strict=True))
    full["planted_slots_correct"] = sum(x == y for x, y in zip(key["q"], truth["q"], strict=True))
    bad_row, replacement = wrong_move(en1, moves)
    wrong, key = run_growth("checked_wrong_EN1", en1, 30, end, moves | {bad_row: replacement}, handoff=False)
    assert key is None and wrong["status"] == "KEYLESS"
    checkpoint("CHECKS", status="PASS", source=pin(SRC), binary=pin(BIN), toys=controls,
               full_size_planted=full, full_size_wrong=wrong | dict(row=bad_row, move=replacement))


def check_edges():
    end = begin(1)
    verify(read(OUT / "CHECKS.json")["binary"])
    checkpoint("EDGE_CASES", status="PASS", **edge_cases(end))


def grade(tag, report, key, truth=None, packet=None):
    packet = packet or packet_for(tag)
    truth = truth or truth_for(tag)
    native = checked(report["growth"])
    peak = native["peak"]
    rows = fixed_moves(packet) | dict(zip(native["row_order"][:len(peak["moves"])],
                                          peak["moves"], strict=True))
    equal = [x for x, row in rows.items() if row == truth["T"][x]]
    equiv = []
    for x, row in rows.items():
        if x in equal:
            continue
        alternative = truth["T"][:]
        alternative[x] = row
        if encode(packet["sites"], truth["q"], alternative, truth["plaintext"]) == packet["ciphertext"]:
            equiv.append(x)
    combined = [rows[x] if x in equiv else row for x, row in enumerate(truth["T"])]
    jointly_equivalent = encode(packet["sites"], truth["q"], combined, truth["plaintext"]) == packet["ciphertext"]
    residual = []
    if key:
        residual = [[b, t] for b, (p, q) in enumerate(zip(key["plaintext"], truth["plaintext"], strict=True))
                    for t, (x, y) in enumerate(zip(p, q, strict=True)) if x != y]
    total = sum(map(len, packet["ciphertext"]))
    correct = total - len(residual) if key else None
    good_rows = len(equal) + (len(equiv) if jointly_equivalent else 0)
    return dict(correct_letters=correct, total_letters=total, read=bool(key and correct * 100 >= 98 * total),
                replay_equivalent_residual=residual if key else None, peak_rows=len(rows),
                grown_mutable_rows=len(peak["moves"]), exact_rows=sorted(equal),
                individually_equivalent_other_rows=sorted(equiv), joint_replay_equivalent=jointly_equivalent,
                correct_rows=good_rows, wrong_rows=sorted(set(rows) - set(equal) -
                                                         (set(equiv) if jointly_equivalent else set())),
                slots_bound=peak["bound_slots"],
                slots_correct=sum(p == q for p, q in zip(peak["q_partial"], truth["q"], strict=True)),
                last_stage=native["stages"][native["last_attempted_stage"]],
                deepest_attempt=native["stages"][native["deepest_attempted_stage"]],
                max_free_rows=native["max_free_rows"],
                max_frontier_upper=max(s["max_frontier_upper"] for s in native["stages"]))


def stage1_pilot(case):
    checks = read(OUT / "CHECKS.json")
    assert checks["status"] == "PASS"
    verify(checks["source"])
    verify(checks["binary"])
    end = begin(1)
    if case == "EN0-600":
        packet = packet_for(case)
        report, _ = run_growth("checked_development_EN0", packet, 20, end, handoff=False)
        checkpoint("DEVELOPMENT_EN0", **report)
        return
    for tag in PILOT:
        packet = packet_for(tag)
        report, _ = run_growth(f"pilot_{tag}", packet, 300, end)
        checkpoint(f"PILOT_{tag}_SEALED", **report)
    scores = {}
    for tag in PILOT:
        report = read(OUT / f"PILOT_{tag}_SEALED.json")
        key = checked(report["selected"]) if report.get("selected") else None
        scores[tag] = grade(tag, report, key)
    qualified = [tag for tag, s in scores.items()
                 if s["read"] or (s["correct_rows"] >= 20 and not s["wrong_rows"])]
    checkpoint("STAGE1", status="PASS" if qualified else "GATE_CLOSED", k=1, cpu_seconds_per_case=300,
               qualifying_cases=qualified, grade=scores,
               sealed=[pin(OUT / f"PILOT_{tag}_SEALED.json") for tag in PILOT])


def close():
    pilot = read(OUT / "STAGE1.json")
    assert pilot["status"] == "GATE_CLOSED", "A qualifying pilot requires the frozen held-out stage"
    checkpoint("STAGE2", status="NOT_RUN", reason="Stage 1 pilot gate closed", cases=[
        "R2", "R3", "F1", "F2", "R2-shuffle", "F1-shuffle", "FA-480", "FB-480", "EN0-600",
    ], fresh_draws=0, heldout_cases_evaluated=0, score=None)
    begin(3)
    decisions = {tag: read(OUT / f"PILOT_{tag}_SEALED.json") for tag in PILOT}
    checks = read(OUT / "CHECKS.json")
    verify(checks["source"])
    verify(checks["binary"])
    checkpoint("TRACKED_ROW", status="RECORDED", date="2026-11-27", step=1939,
               solver="gm1939-v1", k=1, supplied="Sites, 600 original letters plus copy ties, identity row 0",
               pilot_reads=sum(s["read"] for s in pilot["grade"].values()), pilot_attempted=2,
               pilot_correct_rows={k: v["correct_rows"] for k, v in pilot["grade"].items()},
               pilot_peak_rows={k: v["peak_rows"] for k, v in pilot["grade"].items()},
               solver_cpu_seconds={tag: value["cpu_seconds"] for tag, value in decisions.items()},
               later_synthetic_panel="Not run, pilot gate closed", owner_gate_credit=False)

    # Retain the checked build and the evidence needed to replay its toy,
    # supplied-move, development and pilot cases. The old development binary
    # was superseded before any pilot. Small scratch stays under the task root.
    pinned = [p for p in WORK.iterdir() if p.name.startswith((
        "checked_", "forced_wildcard", "backjump_toy_", "pilot_", "intake_toy",
    )) or p.name in ("gm1939_growth", "gm1939_dw1923", "dw1923_search.cpp")]
    files = [p for path in pinned
             for p in ([path] if path.is_file() else sorted(path.rglob("*"))) if p.is_file()]
    collected = [pin(path) for path in sorted(files)]
    checkpoint("RETENTION", status="RECORDED", retained=collected,
               retained_bytes=sum(p["bytes"] for p in collected),
               source=pin(SRC), driver=pin(Path(__file__).resolve()), handoff=pin(FR / "FREEZE.json"),
               dependencies="Python 3.12, Apple clang++ C++20, pinned ff1930-v2 and cd1917-v1 assets",
               rebuild_commands=[
                   "python -B scripts/gm1939_run.py start",
                   "python -B scripts/gm1939_run.py intake",
                   "python -B scripts/gm1939_run.py checks",
                   "python -B scripts/gm1939_run.py edge-checks",
                   "python -B scripts/gm1939_run.py pilot EN0-600",
                   "python -B scripts/gm1939_run.py pilot",
               ],
               rebuild_note="Regenerate in a clean step-1939 output directory with the pinned archived inputs available. "
                            "A CPU-capped search may stop on a different candidate on replay.",
               toy_seeds=[193901, 193902],
               fresh_packets="None, the pilot gate closed",
               generated_bytes=sum(p.stat().st_size for p in WORK.rglob("*") if p.is_file()),
               deleted_bulk_bytes=0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("start", "intake", "checks", "edge-checks", "pilot", "close"))
    parser.add_argument("case", nargs="?", choices=("EN0-600",))
    args = parser.parse_args()
    environment(WORK / "tmp")
    if args.stage == "start":
        start()
    elif args.stage == "intake":
        stage0()
    elif args.stage == "checks":
        stage1_checks()
    elif args.stage == "edge-checks":
        check_edges()
    elif args.stage == "pilot":
        stage1_pilot(args.case)
    else:
        close()


if __name__ == "__main__":
    main()
