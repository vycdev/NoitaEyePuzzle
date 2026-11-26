"""Conditional opened 720-letter handoff to the frozen puzzle reader."""
from pathlib import Path
import resource
import subprocess
import sys

from rr1849_inputs import (OUT, RECENT, ROOT, STATE, WORK, awake, begin, checked, checkpoint, free_disk, pin,
                          read, verify, write)
from rr1849_run import published_protocol, scan

CAP = 1200
FOOTPRINT = 5 << 30


def frame_space(data):
    """Translate the saved proposal and its guessed site pins into the space frame."""
    packet = data["packet"]
    n, a = packet["n"], packet["a"]
    assert all(menu == list(range(n)) or menu == [0] for menu in data["menus"])
    anchor, = [x for x, menu in enumerate(data["menus"]) if menu == [0]]
    if anchor == 26:
        return data
    assert a == 27 and not packet["names"] and dict(packet["moves"]) == {0: list(range(n))}
    proposal = data["proposal"]
    shift = proposal["sites"][26]
    sites = [(p - shift) % n for p in proposal["sites"]]
    rows = [[(row[(p + shift) % n] - shift) % n for p in range(n)] for row in proposal["T"]]
    menus = [[0] if x == 26 else list(range(n)) for x in range(a)]
    held = [[x, (p - shift) % n] for x, p in data["settled"] if x != 26]
    return data | dict(proposal=proposal | {"sites": sites, "T": rows}, menus=menus, settled=held)


def surviving_input(data, measure, split, pair_letters, order):
    eligible = {row["partial"][0][1] for row in measure["branches"]
                if row["status"] == "SURVIVES"}
    if not eligible:
        return None
    assert data["menus"][26] == [0] and set(data["menus"][split]) == set(range(83))
    menus = data["menus"].copy()
    menus[split] = sorted(eligible)
    exclusions = []
    if pair_letters:
        first, second = pair_letters
        assert first == split
        for row in measure["pair"]["extra_certificates"]:
            positions = dict(row["partial"])
            exclusions.append([positions[first], positions[second]])
        menus[second] = sorted({q for q in order if any(
            (p - q) % 83 not in (0, 1, 82) and [p, q] not in exclusions for p in eligible)})
        if not menus[second]:
            return None
    held = [(x, site) for x, site in data.get("settled", []) if site in menus[x]]
    return data | dict(menus=menus, settled=held, pair_letters=pair_letters, pair_exclusions=exclusions)


def worker(input_path, output, deadline, bridge, guard_assets):
    import fs1817_reader as reader
    import sh1723_guarded_worker as guard
    from fm1577_worker import limit_reads
    from fs1795_reader import SiteReader
    from sc1409_replay_sat import FALSE

    guard.worker.ASSETS = Path(guard_assets)
    guard.check_limit(FOOTPRINT)
    source, dest = Path(input_path), Path(output)
    limit_reads([source, dest, dest.with_suffix(".json.tmp")])
    data = read(source)
    if data["pair_letters"]:
        first, second = data["pair_letters"]
        initialize = SiteReader.__init__

        def constrained(pool, formula, packet, menus):
            initialize(pool, formula, packet, menus)
            for p, q in data["pair_exclusions"]:
                formula.add(-pool.sites[first].get(p, FALSE), -pool.sites[second].get(q, FALSE))

        SiteReader.__init__ = constrained

    if "release_units" in data:
        choices = iter([data["release_units"]])

        def choose(_conflicts, _tried, order, _limit):
            units = next(choices, None)
            if units is not None:
                assert all(tuple(unit) in order for unit in units)
            return units

        reader.select_release = choose
    reader.search(data, dest, float(deadline), CAP - 9, bridge)


def child(data, label, deadline, bridge):
    stage0 = read(OUT / "STAGE0.json")
    old_pins = checked(stage0["parent_receipts"][0])
    assets = STATE / "assets"
    launcher = verify(old_pins["assets"]["sh1723_footprint"], assets / "sh1723_footprint")
    verify(old_pins["assets"]["sh1723_footprint.dylib"], assets / "sh1723_footprint.dylib")
    folder = WORK / label
    source, output, log = (folder / filename for filename in ("reader-input.json", "reader.json", "reader.log"))
    write(source, data)
    free_disk()
    prior = resource.getrusage(resource.RUSAGE_CHILDREN)
    started = awake()
    args = [launcher["path"], str(FOOTPRINT), str(CAP - 4), sys.executable, "-B", __file__,
            "worker", str(source), str(output), str(deadline), str(bridge), str(assets)]
    reason = None
    with log.open("x") as results, subprocess.Popen(args, stdout=results, stderr=subprocess.STDOUT) as proc:
        try:
            proc.wait(timeout=max(deadline - awake(), 0.01))
        except subprocess.TimeoutExpired:
            reason = "AWAKE_LIMIT"
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = (usage.ru_utime - prior.ru_utime) + (usage.ru_stime - prior.ru_stime)
    assert cpu <= CAP, (label, cpu)
    launched = f"FOOTPRINT_ACTIVE {FOOTPRINT}" in log.read_text()
    assert launched, (label, log)
    result = read(output) or {}
    if proc.returncode not in (0, -27, -9) and not reason:
        raise RuntimeError(f"{label}: reader exited with {proc.returncode}. See {log}.")
    if result.get("status") == "LEGAL_KEY":
        reason = "LEGAL_KEY"
    elif reason is None:
        reason = "CPU_CAP" if proc.returncode == -27 else (
            "KILLED" if proc.returncode == -9 else result["status"])
    timing = dict(status=reason, cpu_seconds=cpu, awake_seconds=awake() - started,
                  returncode=proc.returncode, footprint_confirmed=launched,
                  input=pin(source), output=pin(output) if output.exists() else None, log=pin(log))
    return timing, result.get("key")


def grade_key(tag, data, key):
    from fs1795_reader import certify
    from fs1822_eval import public_corpus, source_replay

    match = all(site in menu for site, menu in zip(key["sites"], data["menus"], strict=True))
    assert match
    if data["pair_letters"]:
        assert [key["sites"][x] for x in data["pair_letters"]] not in data["pair_exclusions"]
    replay = certify(data["packet"], key)
    books = read(RECENT / "FRESH_BOOKS.json")
    book = books["books"][tag]
    verify(book["raw"])  # Avoid any write to the historical source directory.
    corpus, source = public_corpus(book)
    truth, windows = source_replay(data["packet"], corpus)
    entry = read(OUT / "STAGE0.json")["panel720"][tag]
    reference, residuals = None, set()
    if entry.get("reference_witness"):
        reference = checked(entry["reference_witness"])["plaintext"]
        prior = read(RECENT / "STAGE3.json")["cases"][tag]["grade"]
        residuals = set(map(tuple, prior["residual_positions"]))
        assert prior["replays"] == 9
    matched = unknown = total = 0
    for m, (body, planted) in enumerate(zip(key["plaintext"], truth, strict=True)):
        for t, (actual, expected) in enumerate(zip(body, planted, strict=True)):
            total += 1
            if reference is not None:
                if (m, t) not in residuals:
                    assert expected is None or expected == reference[m][t]
                    expected = reference[m][t]
                elif actual == reference[m][t]:
                    continue  # The prior grade certifies this particular value is wrong.
            matched += actual == expected
            unknown += expected is None
    return dict(legal_replay=replay, readable=matched >= 1007, correct=matched if not unknown else None,
                correct_fraction=matched / total if not unknown else None,
                correct_bounds=[matched, matched + unknown], total=total,
                unresolved_source_letters=unknown, source=source, window_counts=windows)


def stage3():
    stage2 = read(OUT / "STAGE2.json")
    if stage2["status"] != "PASS":
        return checkpoint("STAGE3", status="GATED", reason="Stage 2 power bar did not pass",
                          refuter_decks=0, reader_decks=0, reader_cpu_seconds=0,
                          cases={tag: dict(status="GATED", searched=False, replay=None,
                                           correct_fraction=None)
                                 for tag in ("fresh-en0", "fresh-en1", "fresh-fi0")})
    deadline = begin(3)
    protocol = published_protocol()
    stage0 = read(OUT / "STAGE0.json")
    pair = protocol["pair_letters"] if stage2["stage3_split"] == "pair" else None
    split, order = protocol["split_letter"], protocol["split_order"]
    bridge = verify(stage0["deadline_bridge"])["path"]
    cases = {}
    for tag in protocol["reader_plan"]["stages"]:
        info = stage0["panel720"][tag]
        data = frame_space(checked(info.get("oracle_input", info["input"])))
        measured = scan(data["packet"], tag, order, split, pair, bridge, deadline)
        checkpoint(f"STAGE3_{tag.upper()}", status="REFUTER_COMPLETE", **measured)
        scoped = surviving_input(data, measured, split, pair, order)
        timing, grade = (dict(status="NO_SURVIVING_BRANCH"), None)
        if scoped is not None:
            timing, key = child(scoped, tag, deadline, bridge)
            if key is not None:
                grade = grade_key(tag, scoped, key)
        cases[tag] = dict(refuted=measured["refuted"], survivors=measured["survivors"],
                          pair=measured["pair"] and {field: measured["pair"][field]
                              for field in ("refuted", "unresolved", "total")},
                          timing=timing, grade=grade, searched=scoped is not None)
        checkpoint("STAGE3_PROGRESS", status="RUNNING", cases=cases)
    return checkpoint("STAGE3", status="OPENED_FEASIBILITY", cases=cases,
                      legal_keys=sum(row["grade"] is not None for row in cases.values()),
                      reads=sum(bool(row["grade"] and row["grade"]["readable"]) for row in cases.values()),
                      reader_cpu_seconds=sum(row["timing"].get("cpu_seconds", 0) for row in cases.values()))


if __name__ == "__main__":
    if sys.argv[1:] == ["stage3"]:
        print(stage3()["status"], flush=True)
    elif sys.argv[1] == "worker":
        worker(*sys.argv[2:])
    else:
        raise SystemExit("Expected stage3 or worker")
