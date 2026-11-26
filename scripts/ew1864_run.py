"""Freeze, run and grade the fresh opened W4 robustness panels."""
from hashlib import sha256
from pathlib import Path
from random import Random
import subprocess
import sys
from time import process_time

from ew1864_reader import MAX_ERRORS, build_native, constraints, hitting_sets, certify
from ew1864_runtime import (ARCHIVE, FREEZE, OUT, RESERVE, ROOT, WORK, begin, checkpoint,
                           configure, remaining)
from ft1578_runtime import awake, pin, read, verify, write
from se1731_panel import checked, confirm_pushed, git
from sw1791_panel import publish

BUDGET = 3000
PILOT = ("ew1864_pilot-en", "ew1864_pilot-fi")
MAIN = ("ew1864_main-en0", "ew1864_main-fi0", "ew1864_main-en1", "ew1864_main-fi1")


def seeds():
    return {tag: {name: int.from_bytes(sha256(f"Noita/1864/W4/v1/{tag}/{name}".encode()).digest()[:16], "big")
                  for name in ("deck", "misreads", "shuffle", "wrong_book")}
            for tag in (*PILOT, *MAIN, "controls", "assignment")}


def case_plan():
    seed = seeds()
    counts = [1, 2, 3, 3]
    Random(seed["assignment"]["misreads"]).shuffle(counts)
    return dict(
        pilot={PILOT[0]: dict(edits=2, null="shuffle", lang="en", edition=0),
               PILOT[1]: dict(edits=2, null="wrong-book", lang="fi", edition=0)},
        main={tag: dict(edits=k, null="shuffle" if i < 2 else "wrong-book",
                        lang=tag.split("-")[1][:2], edition=1 + i // 2)
              for i, (tag, k) in enumerate(zip(MAIN, counts, strict=True))},
        clean=MAIN[0])


def setup_stage():
    from ew1864_controls import check
    from ew1864_sources import audit
    from w83_1758_build import replace_once

    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    begin("STAGE1")
    configure()
    assets = WORK / "assets"
    build_native(assets)
    source = assets / "ew1864_footprint.c"
    source.write_text(replace_once((ROOT / "scripts/sh1723_footprint.c").read_text(),
                                   "seconds <= 1500", "seconds <= 3000"))
    launcher = assets / "ew1864_footprint"
    subprocess.run(["clang", "-O2", str(source), "-o", str(launcher)], check=True, timeout=30)

    model = read(OUT / "MISREAD_MODEL.json")
    stage0 = read(OUT / "STAGE0.json")
    packet = read(checked(read(ARCHIVE / "DECISION_sealed-en1.json")["packet"]))
    known = read(checked(stage0["reproduced"]))
    tests = check(assets, model, seeds()["controls"]["deck"], packet, known)
    archived = read(ARCHIVE / "PANEL840_REVEAL.json")["answers"]["sealed-en1"]
    planted = read(checked(archived))
    archive_comparison = dict(same_reset=planted["q"] == known["q"],
                              same_plaintext=planted["plaintext"] == known["plaintext"],
                              different_move_rows=[i for i, (a, b) in
                                                   enumerate(zip(planted["T"], known["T"], strict=True))
                                                   if a != b])
    checkpoint("STAGE1_CONTROLS", status="PASS", archived_baseline_comparison=archive_comparison, **tests)

    git("fetch", "origin", "main")
    remote = git("rev-parse", "origin/main").stdout.decode().strip()
    sources = read(WORK / "sources/ew1864_audit.json")
    if not sources or sources["earlier_remote_commit"] != remote:
        sources = audit()
    for rows in sources["books"].values():
        for row in rows:
            verify(row["raw"])
    write(OUT / "SOURCES.json", sources)
    write(OUT / "SEEDS.json", seeds())
    frozen = read(FREEZE)
    settings = dict(step=1864, family="83-card W4", modes=case_plan(),
                    supplied_sites=True, supplied_reset_convention="Each message starts at the shared reset deck. The reset permutation is unknown, as in step 1791.",
                    known_letters=sum(frozen["cuts"]), cuts=frozen["cuts"], total_letters=1027,
                    hard_cpu_per_deck=BUDGET, parallel_workers=2, worker_threads=1,
                    proposer_starts=frozen["start_order"], proposer_selection=frozen["selection"],
                    noisy_proposer="Raw corrupted labels feed every score and all 19 pinned starts. Use the first consistent 0–3-erasure native prefix masks. The original bootstrap and trie are preserved when consistent. Conflicting anchors fall back to frame reads and conflicting shared trie positions retain all distinct raw sightings.",
                    exact_reader="1791 W4 key/transport clauses, with individual glyph indicators, Hamming-neighbour alternatives and ascending erasure bounds. Fast fixed-row replay and finite root-narrowed row repair supply candidate witnesses. All nine messages are replayed in both directions. An observable contradiction cover can prove a lower bound or keylessness.",
                    alternative="Try one alternate key within the same optimum, for up to 45 exact CPU seconds when sufficient allowance remains.",
                    nulls="Same caps and decision path. Shuffles permute each non-frame message body in place. Wrong-book windows replace the 840 supplied letters with the paired fresh edition's framed window at the same cuts.",
                    pilots="Both plants must recover the planted q/T, corrected glyph stream and all changed positions. Both matched nulls must lack an accepted key. Caps remain unresolved for null exclusion.",
                    main="At least 3/4 plants must pass the pilot's per-plant bar, all four nulls must lack accepted keys and the clean companion must return the minimum of zero.",
                    diagnostic="After decisions are sealed, fit the same 19 starts to clean glyphs for each pilot plant in a separate proposal-only pass. Report ranks within each 128-row menu, use null for absent beyond rank 128, and do not substitute those fits into the reader.",
                    source_audit=pin(OUT / "SOURCES.json"), seeds=pin(OUT / "SEEDS.json"),
                    misread_model=pin(OUT / "MISREAD_MODEL.json"), stage0=pin(OUT / "STAGE0.json"),
                    controls=pin(OUT / "STAGE1_CONTROLS.json"),
                    glossary_input=pin(ROOT / model["source"]), code=[
                        pin(path) for path in sorted((ROOT / "scripts").glob("ew1864*.py"))],
                    assets=[pin(path) for path in (assets / "ew1864_root.cpp", assets / "ew1864_root.dylib",
                                                    source, launcher)])
    write(OUT / "PROTOCOL.json", settings)
    paths = [OUT / "PROTOCOL.json", OUT, WORK / ".gitignore",
             *(ROOT / spec["path"] for spec in settings["code"])]
    commit = publish("Freeze W4 glyph-erasure reader and step 1864 panels", paths)
    assert confirm_pushed(OUT / "PROTOCOL.json") == commit
    checkpoint("STAGE1", status="PASS", published_before_draw=commit, protocol=pin(OUT / "PROTOCOL.json"))


def paths(tag):
    return (WORK / "inputs" / f"{tag}.packet.json", WORK / "evaluator" / f"{tag}.key.json")


def draw(stage, protocol):
    from ew1864_controls import corrupt
    from ew1864_sources import practice
    from lw1780_data import draw as frame_draw

    source = read(checked(protocol["source_audit"]))
    model = practice(source)
    seed = read(checked(protocol["seeds"]))
    items = protocol["modes"][stage]
    receipt, plants, nulls = {}, [], []
    for tag, spec in items.items():
        book = source["books"][spec["lang"]][spec["edition"]]
        clean, key, evidence = frame_draw(model, book, seed[tag]["deck"], protocol["cuts"])
        corrupted, changes = corrupt(clean, spec["edits"], seed[tag]["misreads"])
        packet_path, key_path = paths(tag)
        write(packet_path, corrupted)
        write(key_path, dict(planted=key, clean=clean, edited=changes))
        grade = certify(corrupted, key)
        assert grade["changes"] == changes and grade["ciphertext"] == clean["ciphertext"]
        receipt[tag] = dict(packet=pin(packet_path), escrow=pin(key_path), generation=evidence,
                            corruption_count=spec["edits"])
        plants.append(tag)
        rng = Random(seed[tag]["shuffle"])
        if spec["null"] == "shuffle":
            glyphs = []
            for row in corrupted["ciphertext"]:
                body = row[1:]
                rng.shuffle(body)
                glyphs.append([row[0], *body])
            null = corrupted | {"ciphertext": glyphs}
        else:
            wrong = source["books"][spec["lang"]][3]
            text, _ = model.source(wrong, seed[tag]["wrong_book"])
            window = [row[:k] + [None] * (len(row)-k)
                      for row, k in zip(text, protocol["cuts"], strict=True)]
            null = corrupted | {"crib": window}
        null_tag = f"{tag}-{spec['null']}"
        null_path, _ = paths(null_tag)
        write(null_path, null)
        receipt[null_tag] = dict(packet=pin(null_path), kind=spec["null"], donor=tag)
        nulls.append(null_tag)
        if stage == "main" and tag == protocol["modes"]["clean"]:
            clean_tag = f"{tag}-clean"
            clean_path, _ = paths(clean_tag)
            write(clean_path, clean)
            receipt[clean_tag] = dict(packet=pin(clean_path), clean_regression=tag)
            plants.append(clean_tag)
    return plants, nulls, receipt


def fit(tags, runner, runtime, *, clean=(), precheck=None):
    from ji1728_run import proposal_row
    from s83_1739_calibrate import check_work
    from s83_1739_work import proposal_inputs
    from sw1777_integrity import good_worker

    clean = set(clean)
    precheck = precheck or {}
    cases = {}
    for tag in tags:
        path, _ = paths(tag)
        cases[tag] = dict(packet=path, paid=0., starts={}, root=WORK / "inputs" / f"{tag}.root.json")

    def launch_root(tag):
        case = cases[tag]
        phase = "root" if tag in clean else "soft-root"
        return runtime.worker(tag+"-root", phase, 100, (case["packet"], case["root"])),

    def collect_root(tag, job, args, timing):
        good_worker(timing)
        case = cases[tag]
        case["paid"] = timing["cpu_seconds"] + precheck.get(tag, 0.)
        case["root_cpu"] = case["paid"]
        if timing["status"] != "FINISHED":
            case["error"] = f"ROOT_{timing['status']}"
            return
        data = read(case["root"])
        if not data["root_consistent"]:
            case["error"] = "ROOT_INCONSISTENT"
            return
        case["prefix"], _ = proposal_inputs((case["packet"], case["root"]),
                                             WORK / "inputs" / f"{tag}.prefix.json")

    runner.collect_parallel(tags, launch_root, collect_root, workers=2)
    schedule = read(runner.stock.frozen.SCHEDULE)["starts"]
    for index in runner.STARTS:
        def launch(tag):
            case = cases[tag]
            phase = "proposal" if tag in clean else "noisy-proposal"
            output = WORK / "solve" / f"{tag}.start{index:02}.json"
            base = () if index != 18 else (
                checked(case["starts"]["17"]["proposal"]), checked(case["starts"]["17"]["soft"]))
            args = (case["prefix"], case["root"], output, index, *base)
            left = BUDGET - case["paid"] - 4
            return runtime.worker(output.stem, phase, None, args, cpu_ceiling=left), output

        def collect(tag, job, args, timing):
            good_worker(timing)
            case = cases[tag]
            case["paid"] += timing["cpu_seconds"]
            if timing["status"] != "FINISHED":
                case["error"] = f"PROPOSAL_{timing['status']}"
                return
            output, = args
            row = proposal_row(case["prefix"], output, index, timing)
            trace = output.with_suffix(".trace.json")
            if trace.exists():
                row["trace"] = pin(trace)
            check_work(row, schedule)
            case["starts"][str(index)] = row
            write(WORK / "solve" / f"{tag}.starts.json", case["starts"])
            print(tag, "start", index, "hits", row["hits"], "CPU", row["timing"]["cpu_seconds"], flush=True)

        runner.collect_parallel([tag for tag in tags if "error" not in cases[tag] and
                                 cases[tag]["paid"] < BUDGET-8], launch, collect, workers=2)
    return cases


def solve(tags, runner, runtime, clean):
    from sw1777_integrity import good_worker

    decisions = {}
    active = []
    precheck = {}
    for tag in tags:
        path, _ = paths(tag)
        start = process_time()
        cores = constraints(read(path))
        if hitting_sets(cores, MAX_ERRORS):
            active.append(tag)
            precheck[tag] = process_time() - start
        else:
            decisions[tag] = dict(status="PROVED_KEYLESS", accepted=False, conflict_cores=len(cores),
                                  output=None, proposal_cpu=0., root_cpu=0., exact_cpu=process_time()-start,
                                  starts=0, proof="No hitting set of non-frame changes within three")
    cases = fit(active, runner, runtime, clean=clean, precheck=precheck) if active else {}

    def launch(tag):
        case = cases[tag]
        ranked = sorted(case["starts"].values(), key=lambda row: (-row["hits"], row["loss"], row["index"]))
        output = WORK / "solve" / f"{tag}.read.json"
        hints = output.with_suffix(".hints.json")
        # Keep the proposal-derived phases and move tables as the only reader hints.
        keys = [read(checked(row["proposal"])) for row in ranked]
        write(hints, [{k: row[k] for k in ("q", "T")} for row in keys])
        left = BUDGET - case["paid"]
        end = awake() + min(2 * left, remaining() - RESERVE)
        args = (case["packet"], output, hints, left - 4, end)
        return runtime.worker(tag, "tolerant", left-1, args, cpu_ceiling=left), output

    def collect(tag, job, args, timing):
        good_worker(timing)
        output, = args
        row = read(output) or {}
        case = cases[tag]
        stage = row.get("status") if timing["status"] == "FINISHED" else timing["status"]
        if row.get("status") == "LEGAL_KEY" and row["minimum_proved"]:
            stage = "LEGAL_KEY"
        accepted = stage == "LEGAL_KEY"
        if row.get("key"):
            assert certify(read(case["packet"]), row["key"]) == row["proof"]
        decisions[tag] = dict(status=stage, accepted=accepted, output=pin(output) if row else None,
                              proposal_cpu=case["paid"]-case["root_cpu"], root_cpu=case["root_cpu"],
                              exact_cpu=timing["cpu_seconds"], starts=len(case["starts"]),
                              lower_bound=row.get("lower_bound"), erasures=row.get("erasures"),
                              changes=(row.get("proof") or {}).get("changes"),
                              minimum_proved=row.get("minimum_proved"), alternative=row.get("alternative_status"),
                              reader_events=row.get("events"), log=timing["log"])
        assert decisions[tag]["proposal_cpu"]+decisions[tag]["root_cpu"]+decisions[tag]["exact_cpu"] <= BUDGET
        write(WORK / "solve" / f"{tag}.decision.json", decisions[tag])
        print(tag, stage, "proposal CPU", case["paid"], "exact CPU", timing["cpu_seconds"], flush=True)

    for tag in active:
        case = cases[tag]
        if len(case["starts"]) != len(runner.STARTS) or case["paid"] > BUDGET-8:
            decisions[tag] = dict(status=case.get("error", "PROPOSAL_CPU_CAP"), accepted=False,
                                  output=None, proposal_cpu=case["paid"]-case["root_cpu"], root_cpu=case["root_cpu"],
                                  exact_cpu=0., starts=len(case["starts"]))
    runner.collect_parallel([tag for tag in active if tag not in decisions], launch, collect, workers=2)
    return decisions, cases


def grade(tag, row, planted_tag):
    _, escrow = paths(planted_tag)
    truth = read(escrow)
    if not row["output"]:
        return dict(key=False, clean_ciphertext=False, locations=False, full_text=False,
                    passes=False, diagnosis="Proposals did not reach an exact read")
    found = read(checked(row["output"]))
    key = found.get("key")
    if key is None:
        return dict(key=False, clean_ciphertext=False, locations=False, full_text=False,
                    passes=False, diagnosis="Exact read found no witness within the allowance")
    resets = sum(a != b for a, b in zip(key["q"], truth["planted"]["q"], strict=True))
    rows = [x for x, (a, b) in enumerate(zip(key["T"], truth["planted"]["T"], strict=True)) if a != b]
    # A global rotation must align the supplied site for each letter, so in
    # this anchored coordinate system only rotation zero preserves the bank.
    same_key = not resets and not rows
    proof = found["proof"]
    clean = proof["ciphertext"] == truth["clean"]["ciphertext"]
    changes = truth["edited"] if tag == planted_tag else []
    locations = [x[:2] for x in proof["changes"]] == [x[:2] for x in changes]
    text = key["plaintext"] == truth["planted"]["plaintext"]
    return dict(key=same_key, reset_glyph_differences=resets, different_rows=rows, clean_ciphertext=clean,
                locations=locations, planted_changes=changes, full_text=text,
                plaintext_matches=sum(a == b for left, right in zip(key["plaintext"], truth["planted"]["plaintext"], strict=True)
                                      for a, b in zip(left, right, strict=True)),
                passes=row["accepted"] and same_key and clean and locations,
                diagnosis=("Restored" if row["accepted"] and same_key and clean and locations else
                           "Exact reader returned a different legal key" if row["accepted"] else
                           "Exact reader left minimality unresolved"))


def ranks(case, wanted, choose):
    if not case or not case["starts"]:
        return dict(starts=0)
    selected = choose(case["starts"].values())["index"]
    per_start = {}
    for index, row in case["starts"].items():
        proposed = read(checked(row["proposal"]))
        per_start[index] = [menu.index(key)+1 if key in menu else None
                            for menu, key in zip(proposed["rankings"], wanted, strict=True)]
    best = [min((val for val in ranks if val is not None), default=None)
            for ranks in zip(*per_start.values(), strict=True)]
    return dict(best=best, per_start=per_start, selected_start=selected, selected=per_start[str(selected)],
                starts=len(per_start), missing=[i for i, x in enumerate(best) if x is None],
                top1=sum(x == 1 for x in per_start[str(selected)]), proposal_cpu=case["paid"]-case["root_cpu"],
                root_cpu=case["root_cpu"])


def stage(name):
    number = "STAGE2" if name == "pilot" else "STAGE3"
    begin(number, budget=BUDGET)
    if name == "main":
        assert read(OUT / "STAGE2.json")["status"] == "PASS"
    assert confirm_pushed(OUT / "PROTOCOL.json") == read(OUT / "STAGE1.json")["published_before_draw"]
    protocol = read(OUT / "PROTOCOL.json")
    for spec in protocol["code"] + protocol["assets"]:
        verify(spec)
    pins = read(OUT / "PINS.json")
    for spec in pins["code"] + pins["assets"]:
        verify(spec)
    runner, runtime = configure()
    plants, nulls, receipt = draw(name, protocol)
    checkpoint(number+"_INPUTS", status="DRAWN", deck_packets=receipt)
    clean = [tag for tag in plants if tag.endswith("-clean")]
    decisions, cases = solve(plants + nulls, runner, runtime, clean)
    checkpoint(number+"_DECISIONS", status="SEALED_BEFORE_GRADING", cases=decisions)

    grades = {tag: grade(tag, decisions[tag], tag.removesuffix("-clean")) for tag in plants}
    accepted = sum(decisions[tag]["accepted"] for tag in nulls)
    recovered = sum(row["passes"] for tag, row in grades.items() if tag not in clean)
    passed = recovered >= (2 if name == "pilot" else 3) and accepted == 0
    if clean:
        passed = passed and all(decisions[tag]["accepted"] and decisions[tag]["erasures"] == 0 for tag in clean)
    final = dict(status="PASS" if passed else "PILOT_STOP" if name == "pilot" else "FAIL",
                 recovered=recovered, plants=len(plants)-len(clean), null_accepted=accepted, nulls=len(nulls),
                 grades=grades, budget_cpu=BUDGET)
    checkpoint(number, **final)

    if name == "pilot":
        diagnostic = {}
        clean_tags = []
        for tag in plants:
            _, key_path = paths(tag)
            answer = read(key_path)
            diag = tag + "-clean-rank"
            clean_tags.append(diag)
            write(paths(diag)[0], answer["clean"])
            diagnostic[tag] = dict(corrupt=ranks(cases.get(tag), answer["planted"]["T"], runner.choose))
        clean_cases = fit(clean_tags, runner, runtime, clean=clean_tags)
        for tag, diag in zip(plants, clean_tags, strict=True):
            wanted = read(paths(tag)[1])["planted"]["T"]
            diagnostic[tag]["clean"] = ranks(clean_cases.get(diag), wanted, runner.choose)
            corrupt = diagnostic[tag]["corrupt"]
            grade_row = grades[tag]
            if grade_row["passes"]:
                cause = "Passed"
            elif decisions[tag]["accepted"]:
                cause = "Minimum-erasure exact read returned a different legal witness"
            elif not corrupt["starts"]:
                cause = "Proposal fitting did not complete a usable start"
            elif corrupt["missing"]:
                cause = "Some planted rows were absent from all stored menus and the full exact read did not recover them"
            elif corrupt["top1"] < len(wanted):
                cause = "All planted rows appeared in the menus, but the selected proposal and exact read did not restore them"
            else:
                cause = "All planted rows were selected; the exact erasure proof or suffix read did not finish"
            diagnostic[tag]["diagnosis"] = cause
        checkpoint("STAGE2_RANKS", status="COMPLETE", ranks=diagnostic)
    return final


def main(action):
    if action == "stage1":
        try:
            return setup_stage()
        except (AssertionError, OSError, RuntimeError, ValueError) as error:
            checkpoint("STAGE1", status="STOP", reason=repr(error))
            raise
    return stage(action)


if __name__ == "__main__":
    main(sys.argv[1])
