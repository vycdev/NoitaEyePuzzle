"""Run the frozen synthetic W6 prefix-window controls and pilot."""

from hashlib import sha256
from pathlib import Path
from subprocess import check_output
import sys
from time import process_time

from pr1857_runtime import OUT, ROOT, SHUFFLES, TAGS, WORK, begin, checkpoint, guard, panel, pin, pinned, protect, read, verify, write

PREFIX = "results/prefix6_1855_20261126"
PEEL = "results/peel6_1851_20261126"
LADDER = "results/ladder6_1828_20261126"
PROTOCOL = OUT / "pr1857_protocol.json"


def git_pin(ref, relative):
    original = check_output(["git", "show", f"{ref}:{relative}"], cwd=ROOT, timeout=20)
    spec = pin(ROOT / relative)
    assert len(original) == spec["bytes"] and sha256(original).hexdigest() == spec["sha256"], relative
    return spec | {"commit": ref}


def stage0():
    from wd1806_data import replay

    begin("stage0")
    archives = (
        ("c099508f6a9ed457fbfaa6268fb474e891315f5a", LADDER, ("PROTOCOL.json", "STAGE0.json")),
        ("f30c3131a6e7c35941b68ef28cd8d26d6c755838", LADDER, ("STAGE2.json", "CONTROL_PROOFS.json")),
        ("167fd1f3126d95010b9b038e5ffae4fe6446a2a4", PEEL, ("PROTOCOL.json", "STAGE0.json")),
        ("2137316be0746ea752d7268a8c5813dd31db11ba", PEEL, ("STAGE2.json",)),
        ("d0cbd5d01", PREFIX, ("pf1855_protocol.json", "pf1855_stage0.json")),
        ("ec414543b", PREFIX, ("pf1855_count_audit.json", "pf1855_stage2_pilot.json")),
    )
    archive_pins = [git_pin(ref, f"{folder}/{name}") for ref, folder, names in archives for name in names]
    prefix = read(ROOT / PREFIX / "pf1855_stage0.json")
    expected = read(ROOT / PREFIX / "pf1855_count_audit.json")["cases"]
    old_pilot = read(ROOT / PREFIX / "pf1855_stage2_pilot.json")["trials"]
    peel = read(ROOT / PEEL / "STAGE0.json")
    peel_eight = {x["tag"]: x for x in read(ROOT / PEEL / "STAGE2.json")["trials"]}
    ladder = read(ROOT / LADDER / "STAGE2.json")
    ladder_requests = {x["request"]["path"]: x["request"] for x in ladder["trials"]}
    cases, controls, agenda = {}, {}, []
    for tag in TAGS:
        case = prefix["cases"][tag]
        old = peel["cases"][tag]
        for field in ("packet", "key", "archive_requests"):
            assert case[field] == old[field]
        packet, key = pinned(case["packet"]), pinned(case["key"])
        assert pinned(old["rebuilt"]) == packet
        replayed = replay(packet, key)
        assert replayed == case["replay"] == old["replay"]
        cases[tag] = case | {"1855_count": expected[tag]["count"]}
        assert case["1851_stall_row"] == peel_eight[tag]["stall_row"] == old_pilot[tag]["row"]
        for rung, spec in case["archive_requests"].items():
            assert ladder_requests[spec["path"]] == spec
            req = pinned(spec)
            held = set(req["unknown"])
            assert req["q"] == key["q"]
            rows = key["T"] if rung != "all" else [list(range(packet["n"]))] * packet["a"]
            assert req["packet"] == dict(packet, moves=[[row, rows[row]] for row in range(packet["a"])
                                                       if row not in held])
            if rung == "8":
                old_req = pinned(old_pilot[tag]["files"][0])
                assert all(old_req[k] == req[k] for k in ("q", "packet", "unknown"))
                agenda.append((tag, "baseline", export(spec), 30))
    for tag, rung in SHUFFLES:
        case = prefix["shuffles"][tag]
        packet, req = pinned(case["packet"]), pinned(case[rung])
        assert pinned(peel["shuffles"][tag]["rebuilt"]) == packet
        assert req["packet"] == dict(packet, moves=req["packet"]["moves"])
        if rung == "8":
            assert case[rung] == peel_eight[tag]["request"]
        else:
            assert ladder_requests[case[rung]["path"]] == case[rung]
        controls[f"{tag}-{rung}"] = case[rung]

    scopes = {
        "1806": ("WIDE6_20261126.md", "Single-row conditional counts and global prefix SAT."),
        "1809": ("SUPPORT6_20261126.md", "Whole-message joint support menus and return constraints."),
        "1818": ("RESETANCHOR_20261126.md", "Reset-anchored global path/support and local neighbor projections."),
        "1828": ("LADDER6_20261126.md", "Joint pairs when only two rows were hidden, and whole-message projections at eight."),
        "1851": ("PEEL6_20261126.md", "First-use peeling, with whole-message constraints before projection."),
        "1855": ("PREFIX6_20261126.md", "Single-row exact prefix counts with global constraints applied after selection."),
    }
    overlap = {step: dict(note=pin(ROOT / "notes" / note), scope=scope)
               for step, (note, scope) in scopes.items()}
    overlap["5abe84da8"] = dict(source=git_pin("5abe84da8", "scripts/wr1784_repair.py"),
                                scope="W4 repair tests whole-message pair feasibility using prefix-forced arcs.")
    prior_search = [pin(ROOT / p) for p in ("notes/IDEAS.md", "data/research-map.json")]
    limits = guard()
    trials = panel(agenda)
    for tag in TAGS:
        assert trials[tag]["status"] == "EXACT_MENU"
        assert (trials[tag]["count"] == expected[tag]["count"] == old_pilot[tag]["count"]
                and trials[tag]["families"] == expected[tag]["families"])
    checkpoint("stage0", status="PASS", archive_pins=archive_pins, cases=cases, shuffles=controls,
               duplicate=False, overlap=overlap, ledger_and_map=prior_search, baseline=trials,
               replayed_messages=36, footprint_guard=limits)


def export(spec):
    source = pinned(spec)
    return {key: source[key] for key in ("packet", "q", "unknown")}


def worker(mode, request, result, evidence):
    protect(request, result, evidence)
    data = read(request)
    stop = process_time() + data["budget"] - .35
    if mode == "baseline":
        from pf1855_solver import first_menu
        state = first_menu(data["packet"], data["q"], data["unknown"], stop, lambda _: None)
    else:
        from pr1857_stages import work
        state = work(mode, data, stop, evidence)
    write(result, state)


def main():
    if sys.argv[1] == "worker":
        worker(sys.argv[2], *map(Path, sys.argv[3:]))
    elif sys.argv[1] == "stage0":
        stage0()
    else:
        from pr1857_stages import dispatch
        dispatch(sys.argv[1])


if __name__ == "__main__":
    main()
