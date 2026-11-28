"""Checkpoint and run the frozen move-supplied puzzle chain on two native workers."""
from collections import deque
from random import Random
from subprocess import Popen, check_output, run
import sys
import time

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from md2014_data import (
    A27, A27_FEATURES, A27_MODEL, ARCHIVES, DRAW_PLAN, FRESH, OUT, PILOT, PLANTS, WORK,
    a27_score, affine_distance, audit, book_sources, candidates, copy_pin, draw, encode,
    fresh_input, grade_read, load_corpus, pilot_input, reader_key, receipt, reverse_replay,
    seed, serialize, toy_brute, wb_wire,
)

BUILD = ["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror"]
WINDOW, READER = (WORK / f"md2014-{name}" for name in ("window", "reader"))
BUDGETS = {"stage2": 900, "stage3": 1800}
CLOSEOUT = 180


def elapsed():
    return awake() - read(OUT / "START.json")["start_awake"]


def deadline():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["limit_s"] - CLOSEOUT


def check():
    if awake() >= deadline():
        raise TimeoutError("3.5-hour awake limit, less the closeout reserve")


def record(label, **fields):
    result = dict(utc=utc(), awake_s=round(elapsed(), 3), **fields)
    write(OUT / f"{label}.json", result)
    print(label, fields.get("status", ""), result["awake_s"], flush=True)
    return result


def stage(label):
    check()
    record(f"{label}_START", status="RUNNING", deadline_awake=deadline(), free_bytes=free_disk())


def compile_source(source, binary, *defines):
    check()
    run([*BUILD, *defines, ROOT / "scripts" / f"{source}.cpp", "-o", binary],
        check=True, timeout=min(60, max(1, deadline() - awake())))


def pinned_archive(archive, spec):
    return ARCHIVES[archive][0] / spec["path"]


def setup_intake():
    stage("STAGE0")
    for archive, name in (("wb", "wb2008"), ("co", "co2000")):
        spec = receipt(archive, "PROTOCOL.json")["executable"]
        binary = WORK / f"{name}-v1"
        compile_source(f"{name}_v1", binary)
        verify(spec, binary)
    for lang in ("en", "fi"):
        spec = receipt("co", "PROTOCOL.json")["model_pins"][lang]["pin"]
        copy_pin(spec, ARCHIVES["co"][0], WORK / f"{lang}.lm")


def archive_inputs():
    wb = receipt("wb", "STAGE2_SEAL.json")["outputs"]["en2"]["in"]
    co = receipt("co", "STAGE1_SEAL.json")["cases"]
    return {"wb": (wb, 3, WORK / "wb2008-v1", []),
            **{f"co-{case}": (co[case]["input"], 4, WORK / "co2000-v1", [model(case)])
               for case in ("en2", "fi1")}}


def model(case):
    return WORK / ("fi.lm" if case.startswith("fi") or case == "W4" else "en.lm")


def intake_run():
    """Run the archived searches with only their historical wall deadline replaced."""
    setup_intake()
    pending = deque(archive_inputs().items())
    running = {}
    try:
        while pending or running:
            check()
            while pending and len(running) < 2:
                name, (spec, clock, binary, args) = pending.popleft()
                archive = name[:2]
                source = pinned_archive(archive, spec)
                verify(spec, source)
                head, *body = source.read_text().splitlines()
                fields = head.split()
                fields[clock] = str(deadline())
                wire = WORK / f"intake-{name}.in"
                wire.write_text("\n".join([" ".join(fields), *body]) + "\n")
                running[name] = launch([binary, *args], wire)
            for name, child in list(running.items()):
                if child.poll() is not None:
                    if child.returncode:
                        raise RuntimeError(f"intake {name}: exit {child.returncode}")
                    del running[name]
            if running:
                time.sleep(.5)
    finally:
        stop_children(running.values())
    intake_grade()


def audit_archived_reader(label, out, model_path, prefix):
    spec = receipt("co", "STAGE1_SEAL.json")["cases"][label]
    path = pinned_archive("co", spec["answer"])
    verify(spec["answer"], path)
    truth = read(path)
    output_lines = out.read_text().splitlines()
    cpu = float(output_lines[1].split()[1])
    renamed = reader_key(output_lines[2:6])
    if renamed["coverage"] != 1027:
        return dict(coverage=renamed["coverage"], full_replay=False, cpu_s=cpu, output=pin(out))
    advance = truth["key"]["advance"]
    physical = truth["key"]["physical"]
    assert renamed["deck"] == [physical[p * advance % 83] for p in range(83)]
    glyphs = truth["glyphs"]
    plaintext = reverse_replay(glyphs, renamed["deck"], renamed["readers"], renamed["move"])
    assert plaintext is not None
    wire = WORK / f"{prefix}-decode.in"
    wire.write_text(serialize([[-1, advance, 0, 0, 0], physical,
                               *([len(body), *body] for body in glyphs),
                               renamed["readers"], renamed["move"]]))
    decode = run([WORK / "co2000-v1", model_path], input=wire.read_text(), check=True,
                 capture_output=True, text=True, timeout=30)
    result = WORK / f"{prefix}-decode.out"
    result.write_text(decode.stdout)
    header, values = decode.stdout.splitlines()
    kind, cover, bits = header.split()
    assert kind == "decode" and int(cover) == 1027
    assert abs(float(bits)-renamed["bits"]) < 1e-8
    assert list(map(int, values.split())) == [a for body in plaintext for a in body]
    correct = sum(a == b for p, q in zip(plaintext, truth["plain"]) for a, b in zip(p, q))
    return dict(coverage=1027, named_correct=correct, model_bits=renamed["bits"],
                full_replay=True, reencrypted_bodies=9, cpu_s=cpu, output=pin(out), native_decode=pin(result))


def intake_grade():
    check()
    rebuilt = {}
    for archive, name in (("wb", "wb2008"), ("co", "co2000")):
        spec = receipt(archive, "PROTOCOL.json")["executable"]
        rebuilt[archive] = verify(spec, WORK / f"{name}-v1")
    for lang in ("en", "fi"):
        spec = receipt("co", "PROTOCOL.json")["model_pins"][lang]["pin"]
        copy_pin(spec, ARCHIVES["co"][0], WORK / f"{lang}.lm")
    inputs = {}
    for name, (original, clock, _, _) in archive_inputs().items():
        original_wire = pinned_archive(name[:2], original)
        verify(original, original_wire)
        local = WORK / f"intake-{name}.in"
        if name == "co-en2" and not local.exists():
            local = WORK / "intake-co.in"
        source_rows, local_rows = original_wire.read_text().splitlines(), local.read_text().splitlines()
        old, new = source_rows[0].split(), local_rows[0].split()
        assert source_rows[1:] == local_rows[1:]
        assert old[:clock] + old[clock+1:] == new[:clock] + new[clock+1:]
        inputs[name] = dict(source=original, local=pin(local))

    wb_out = WORK / "intake-wb.out"
    lines = wb_out.read_text().splitlines()
    archived_wb = receipt("wb", "STAGE2_SEAL.json")["outputs"]["en2"]["out"]
    verify(archived_wb, pinned_archive("wb", archived_wb))
    assert lines[1:] == pinned_archive("wb", archived_wb).read_text().splitlines()[1:]
    deck = list(map(int, lines[2].split()))
    wb_spec = receipt("wb", "DEV_DRAWS.json")["cases"]["en2"]["answer"]
    verify(wb_spec, pinned_archive("wb", wb_spec))
    truth = read(pinned_archive("wb", wb_spec))
    wb = dict(affine=affine_distance(deck, truth["q"]), score=int(lines[1].split()[0]),
              cpu_s=float(lines[0].split()[0]), output=pin(wb_out))
    assert wb["affine"]["transpositions"] == 0 and wb["score"] == 467
    co = {}
    for case in ("en2", "fi1"):
        spec = receipt("co", "STAGE1_SEAL.json")["cases"][case]
        verify(spec["input"], pinned_archive("co", spec["input"]))
        replay_output = WORK / f"intake-co-{case}.out"
        if case == "en2" and not replay_output.exists():
            replay_output = WORK / "intake-co.out"
        if replay_output.exists() and replay_output.stat().st_size:
            co[case] = audit_archived_reader(case, replay_output, model(case), f"intake-co-{case}")
    archived_spec = receipt("co", "STAGE1_SEAL.json")["cases"]["en2"]["output"]
    archived = pinned_archive("co", archived_spec)
    verify(archived_spec, archived)
    co["archived_en2"] = audit_archived_reader("en2", archived, model("en2"), "intake-co-archived-en2")
    assert co["archived_en2"]["full_replay"] and co["archived_en2"]["named_correct"] == 1027
    successful = any(row["full_replay"] and row["named_correct"] >= 1007
                     for label, row in co.items() if label != "archived_en2")
    assert successful, "The fresh run of the archived ceiling must reproduce a full read"
    books = book_sources()
    frame_pin = verify(read(DRAW_PLAN)["frame"])
    frame = read(ROOT / frame_pin["path"])["framing"]
    glyphs, key, details = draw(frame, load_corpus(books["intake"]), "intake", check)
    write(WORK / "intake-packet.json", dict(ciphertext=glyphs, windows=[], move=key["separator_row"]))
    write(WORK / "intake-key.json", key)
    record("STAGE0", status="PASS", rebuilt=rebuilt, window_replay=wb, reader_replays=co,
           source=books["intake"], archive_inputs=inputs, frame=frame_pin, free_bytes=free_disk(), fresh_roundtrip={
               "packet": pin(WORK / "intake-packet.json"), "key": pin(WORK / "intake-key.json"),
               "cells": sum(map(len, glyphs)), "bodies": len(glyphs), "adjacent_doubles": 0, **details})


def toy_checks():
    n, count = 7, 3
    binary = WORK / "md2014-toy"
    compile_source("md2014_window", binary, f"-DWB_CARDS={n}", f"-DWB_READERS={count}")
    rng = Random(seed("toy"))
    rows = []
    for i in range(8):
        assert awake() < deadline()
        bank = [0, 2, 4]
        while True:
            move = rng.sample(range(n), n)
            if all((move[p] + 1) % n != bank[-1] for p in bank):
                break
        deck = rng.sample(range(n), n)
        plain = [[rng.randrange(count) for _ in range(length)] for length in (17, 21, 23)]
        cipher = encode(plain, deck, move, bank)
        assert all(a != b for body in cipher for a, b in zip(body, body[1:]))
        packet = {"ciphertext": cipher, "windows": [(0, 2, 1, 3, 9)]}
        slots = rng.sample(range(n), 4)
        near = deck.copy()
        for radius, (a, b) in enumerate(zip(slots[::2], slots[1::2], strict=True), 1):
            near[a], near[b] = near[b], near[a]
            label = f"toy/{i}/{radius}"
            text = wb_wire("polish", packet, move, 20, deadline(), label, near)
            reply = run([binary], input=text, text=True, capture_output=True, check=True, timeout=25)
            header, *body = reply.stdout.splitlines()
            native = candidates(body)
            assert header.split()[2:4] == ["0", "1"]
            found = {(tuple(item["deck"]), item["site"]) for item in native}
            assert len(found) == len(native)
            expected, tested = toy_brute(cipher, near, move, count)
            assert found == expected and (tuple(deck), bank[-1]) in found
            for item in native:
                assert audit(packet, item, size=count)
            rows.append(dict(toy=i, swaps=radius, bank_deck_pairs=tested, legal=len(found),
                             planted_recovered=True, native_cpu_s=float(header.split()[1])))
    return rows


def launch(argv, path):
    with path.open() as stream, path.with_suffix(".out").open("w") as out, path.with_suffix(".log").open("w") as err:
        return Popen(list(map(str, argv)), stdin=stream, stdout=out, stderr=err)


def stop_children(children):
    for child in children:
        if child.poll() is None:
            child.kill()
        child.wait()


def read_reply(wire):
    return wire.with_suffix(".out").read_text().splitlines()


def run_case(stage_name, case, packet, limit):
    glyphs, move = packet["ciphertext"], packet["move"]
    work = WORK / stage_name / "runs" / case
    work.mkdir(parents=True, exist_ok=True)
    cpu, calls = 0.0, []
    winners, witnesses = {}, {}
    initial = None
    polished = set()
    shortlist = []

    def remember(items, stage, clock):
        for item in items:
            assert item["move"] == move
            key = (tuple(item["deck"]), item["site"])
            if key not in winners:
                readers = audit(packet, item)
                assert readers
                winners[key] = item | {"readers": readers, "found_cpu_s": clock + item["cpu_s"],
                                       "phase": stage}

    def structural(phase, budget, center=None):
        nonlocal cpu
        wire = work / f"{len(calls):02d}-{phase}.in"
        wire.write_text(wb_wire(phase, packet, move, budget, deadline(),
                                f"{stage_name}/{case}/{wire.stem}", center))
        yield [WINDOW], wire
        header, *keys = read_reply(wire)
        kind, used, capped, *counts = header.split()
        assert kind == phase
        items = candidates(keys)
        clock = cpu
        cpu += float(used)
        common = dict(phase=phase, cpu_s=float(used), requested_cpu_s=budget, awake_capped=bool(int(capped)),
                      stdout=pin(wire.with_suffix(".out")), stdin=pin(wire))
        if phase == "search":
            proposals, epochs, best, exact = map(int, counts)
            assert len(items) == best + exact
            remember(items[best:], phase, clock)
            calls.append(common | dict(proposals=proposals, epochs=epochs, legal=exact))
            return [item | {"found_cpu_s": clock + item["cpu_s"]} for item in items[:best]]
        completed, roots, single, double, exact = map(int, counts)
        assert len(items) == exact
        remember(items, phase, clock)
        calls.append(common | dict(complete=bool(completed), sites=roots, one_swap_traces=single,
                                   two_swap_traces=double, legal=exact, center=center))
        return items

    def polish_best(items, allocation):
        for item in items:
            if awake() >= deadline():
                break
            if tuple(item["deck"]) in polished:
                continue
            polished.add(tuple(item["deck"]))
            yield from structural("polish", allocation / len(items), item["deck"])

    def named(key, budget, index, language):
        nonlocal cpu
        wire = work / f"{len(calls):02d}-reader.in"
        wire.write_text(serialize([[seed(f"{stage_name}/{case}/reader/{index}/{language}"), budget, deadline()],
                                   key["deck"], *([len(body), *body] for body in glyphs),
                                   key["readers"], move]))
        yield [READER, model(language)], wire
        header, *lines = read_reply(wire)
        kind, used, proposals = header.split()
        assert kind == "reader"
        candidate = reader_key(lines)
        assert candidate["deck"] == key["deck"] and candidate["move"] == move
        assert candidate["readers"][-1] == key["site"] and candidate["coverage"] == sum(map(len, glyphs))
        plain = reverse_replay(glyphs, candidate["deck"], candidate["readers"], move)
        assert plain is not None
        cpu += float(used)
        calls.append(dict(phase="reader", cpu_s=float(used), proposals=int(proposals),
                          requested_cpu_s=budget, stdin=pin(wire), stdout=pin(wire.with_suffix(".out"))))
        check_wire = work / f"{len(calls)-1:02d}-co2000-decode.in"
        check_wire.write_text(serialize([[-1, 1, 0, 0, 0], key["deck"],
                                         *([len(body), *body] for body in glyphs),
                                         candidate["readers"], move]))
        yield [WORK / "co2000-v1", model(language)], check_wire
        check_header, values = read_reply(check_wire)
        kind, coverage, bits = check_header.split()
        assert kind == "decode" and int(coverage) == candidate["coverage"]
        assert abs(float(bits) - candidate["bits"]) < 1e-8
        assert list(map(int, values.split())) == [a for line in plain for a in line]
        witnesses[(tuple(key["deck"]), key["site"], language)] = candidate | {
            "plaintext": plain, "language_model": language,
            "archived_reader_decode": pin(check_wire.with_suffix(".out"))}

    shortlist = yield from structural("search", limit * 2 / 3)
    if shortlist:
        initial = shortlist[0]
    yield from polish_best(shortlist, limit * 2 / 9)
    after_initial_polish = max(winners.values(), key=lambda x: (x["score"], x["guide"]), default=initial)
    while not winners and awake() < deadline() and limit - cpu > 2:
        # Reinvest unused polish time. The last 10% of the remaining CPU is
        # split between the final exact polish and any newly opened reader.
        left = limit - cpu - .1
        extra = yield from structural("search", .9 * left)
        if extra:
            shortlist = sorted([*shortlist, *extra], key=lambda x: (x["score"], x["guide"]), reverse=True)
            extra_center = next((item for item in extra if tuple(item["deck"]) not in polished), None)
            if extra_center and awake() < deadline():
                yield from polish_best([extra_center], max(.001, (limit - cpu) / 2))
    if winners:
        ordered = sorted(winners.values(), key=lambda x: (x["score"], x["guide"]), reverse=True)
        budget = max(0, limit - cpu - .1) / (2 * len(ordered))
        for i, key in enumerate(ordered):
            for language in ("en", "fi"):
                if awake() >= deadline():
                    break
                yield from named(key, budget, i, language)
    exact = sorted(winners.values(), key=lambda x: (x["score"], x["guide"]), reverse=True)
    result = dict(cpu_s=cpu, budget_cpu_s=limit, calls=calls, before_polish=initial,
                  after_initial_polish=after_initial_polish,
                  best_provisional=shortlist[0] if shortlist else None, shortlist=shortlist,
                  exact_candidates=exact,
                  reader_candidates=list(witnesses.values()), awake_capped=(awake() >= deadline()),
                  outcome_complete=len(witnesses) == 2 * len(winners) and not any(
                      call.get("awake_capped", False) for call in calls) and awake() < deadline())
    path = work / "result.json"
    write(path, result)
    print(stage_name, case, round(cpu, 2), "legal", len(exact), "named", len(witnesses), flush=True)
    return pin(path)


def run_queue(queue, folder):
    pending = deque(queue.items())
    active, results, errors = {}, {}, {}
    journal = OUT / f"{folder.upper()}_PROGRESS.json"
    next_tick = awake()
    paused = deque()

    def resume(name, iterator):
        try:
            args, wire = next(iterator)
            active[name] = (iterator, launch(args, wire), wire)
        except StopIteration as done:
            results[name] = done.value
        except Exception as error:
            errors[name] = repr(error)

    try:
        while active or paused or pending:
            for name, (iterator, child, wire) in list(active.items()):
                if child.poll() is None:
                    continue
                del active[name]
                if child.returncode:
                    errors[name] = f"exit {child.returncode} on {wire.name}. {wire.with_suffix('.log').read_text()}"
                else:
                    paused.append((name, iterator))
            while len(active) < 2 and (paused or pending):
                if paused:
                    resume(*paused.popleft())
                elif awake() < deadline():
                    resume(*pending.popleft())
                else:
                    break
            if awake() >= next_tick:
                write(journal, dict(utc=utc(), awake_s=round(elapsed(), 3), done=results, errors=errors,
                                    active={k: v[2].name for k, v in active.items()},
                                    pending=[k for k, _ in pending]))
                next_tick = awake() + 60
            if not active and not paused and awake() >= deadline():
                break
            if awake() >= deadline() + 5:
                break
            if active:
                time.sleep(.5)
    finally:
        stop_children(child for _, child, _ in active.values())
    if journal.exists():
        journal.unlink()
    return results, errors, [name for name, _ in pending] + list(active)


def freeze():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    stage("STAGE1")
    for name, binary in (("window", WINDOW), ("reader", READER)):
        compile_source("md2014_" + name, binary)
    toys = toy_checks()
    # Verify that the co2000 scoring kernel preserves an exact full-size bank.
    packet = read(WORK / "intake-packet.json")
    truth = read(WORK / "intake-key.json")
    wire = WORK / "intake-reader-chain.in"
    cipher = packet["ciphertext"]
    center = truth["q"].copy()
    center[0], center[3] = center[3], center[0]
    center[17], center[44] = center[44], center[17]
    polish_wire = WORK / "intake-polish.in"
    polish_wire.write_text(wb_wire("polish", packet, truth["separator_row"], 50, deadline(),
                                   "full-size-polish-control", center))
    child = launch([WINDOW], polish_wire)
    try:
        assert child.wait(timeout=min(180, deadline() - awake())) == 0
    finally:
        stop_children([child])
    polish_header, *polish_keys = read_reply(polish_wire)
    assert polish_header.split()[2:4] == ["0", "1"]
    recovered = candidates(polish_keys)
    assert any(x["deck"] == truth["q"] and x["site"] == truth["sites"][-1] for x in recovered)
    assert all(audit(packet, item) for item in recovered)
    wire.write_text(serialize([[seed("reader-control"), 2, deadline()], truth["q"],
                               *([len(body), *body] for body in cipher),
                               truth["sites"], truth["separator_row"]]))
    child = launch([READER, model("en1")], wire)
    try:
        assert child.wait(timeout=20) == 0
    finally:
        stop_children([child])
    header, *reply = read_reply(wire)
    found = reader_key(reply)
    candidate = found | {"plaintext": reverse_replay(cipher, found["deck"], found["readers"], found["move"])}
    checked = grade_read(cipher, candidate, truth)
    assert checked["read"]
    record("STAGE1", status="PASS", toy_cases=toys,
           toy_centers=len(toys), brute_bank_deck_pairs=sum(t["bank_deck_pairs"] for t in toys),
           full_size_polish=dict(cpu_s=float(polish_header.split()[1]), sites=int(polish_header.split()[4]),
                                 legal=len(recovered), output=pin(polish_wire.with_suffix(".out"))),
           reader_roundtrip=checked, reader_cpu_s=float(header.split()[1]),
           reader_output=pin(wire.with_suffix(".out")))
    plan = dict(version="md2014-v1", budget_cpu_s=BUDGETS, workers=2, advance_gauge=1,
                budget_split="2/3 search, up to 2/9 evenly divided among up to four exact polish centers, "
                             "then all remaining reader CPU equally shared across exact replay keys and both language models. "
                             "If none, spend 90% of the remainder on fallback search, then half on a new "
                             "polish center. Repeat until a replay or two CPU seconds remain.",
                order={"stage2": PILOT, "stage3": FRESH},
                seeding="first eight SHA256 bytes, big-endian, of md2014-v1/ + each label in source",
                initial_draw_seeds={name: seed(f"draw/fresh/{name}/0") for name in PLANTS},
                first_search_seeds={step: {name: seed(f"{step}/{name}/00-search") for name in order}
                                    for step, order in (("stage2", PILOT), ("stage3", FRESH))},
                pilot_control_move_seeds={name: seed(f"stage2/{name}/move") for name in PILOT if name not in PLANTS},
                search="40 wb2008 guide restarts; fixed supplied move; searched space reader and deck; "
                       "all legal candidates retained, four distinct window-ranked centers. "
                       "Stop the remaining restarts after an epoch finds a legal replay.",
                polish="Every feasible deck/site at distance <=2 preserved by exact prefix dependencies. "
                       "Report caps without proof. All 83 sites, shared cyclic bank and universal no-double.",
                naming="co2000 1-4-gram scorer and physical replay, freeze the exact move, deck and space site. "
                       "Use the deterministic legal bank completion and anneal letter permutations only. "
                       "Run both English and Finnish models for every key with no supplied language selector. "
                       "Reader stops after 24 epochs with at least 12 epochs without improvement, or at its cap. "
                       "Confirm each read with unmodified co2000-v1 decode mode and independent replay. "
                       "Select highest named letter score among exact replays before seeing answers.",
                read="At least ceil(.98*1027)=1007 correct after one optimal bijection fixing space. "
                     "Both the renamed full legal key and planted full legal key independently re-encrypt "
                     "all nine bodies. Differences recorded as ciphertext-equivalent witnesses.",
                gates={"stage2": ">=3/4 reads and 0/3 full-legal controls, no missing results",
                       "stage3": ">=3/4 reads and 0/8 controls with any full legal A27 v3 accepted text"},
                controls={"stage2": "Archived W4 and copy-preserving shuffle with independent random moves. "
                                    "English 2 wrong move is a derangement with support overlap exactly 12/16.",
                          "stage3": "For each fresh plant, W4 with matched source, deck, bank and copied "
                                    "source geometry, and histogram-preserving shuffle locking the openings "
                                    "and both planted and detected copy windows. Each gets a random move."},
                freshness="Held-out means disjoint from the 2008 pilot and co2000 language-model training. "
                          "Same executor, answer files held outside solver inputs, outputs sealed before grade.",
                frame=verify(read(DRAW_PLAN)["frame"]), books=book_sources(),
                stage2_receipts={name: pin(ROOT / ARCHIVES["wb"][1] / name) for name in
                                 ("DEV_DRAWS.json", "CONTROL_DRAWS.json")},
                a27={"receipt": pin(A27), "features": pin(A27_FEATURES), "model": pin(A27_MODEL)},
                build=BUILD, binaries=[pin(path) for path in (WINDOW, READER, WORK / "co2000-v1",
                                                             model("en1"), model("fi1"))],
                code=[pin(ROOT / "scripts" / name) for name in (
                    "md2014_window.cpp", "md2014_reader.cpp", "md2014_run.py", "md2014_data.py",
                    "wb2008_v1.cpp", "co2000_v1.cpp", "wb2008_model.py", "dc2006_model.py",
                    "ft1578_runtime.py", "wd2007_model.py", "wj1969_cases.py", "wj1969_windows.py",
                    "el1774_model.py", "ra1941_model.py", "fs1883_geometry.py")],
                synthetic_only=True)
    record("PROTOCOL", status="FROZEN", **plan)


def verified_plan():
    path = OUT / "PROTOCOL.json"
    frozen = check_output(["git", "show", f"HEAD:{path.relative_to(ROOT)}"], cwd=ROOT, timeout=30)
    assert path.read_bytes() == frozen, "Commit the exact protocol before drawing or running the panel"
    plan = read(path)
    for spec in [*plan["binaries"], *plan["code"], *plan["stage2_receipts"].values()]:
        verify(spec)
    return plan


def grade(stage_name, specs, outputs, missing, errors, plan):
    rows = {}
    for label, output in outputs.items():
        result = read(ROOT / verify(output)["path"])
        cases = specs[label]
        packet = read(ROOT / verify(cases["packet"])["path"])
        cipher = packet["ciphertext"]
        exact = result["exact_candidates"]
        available = result["reader_candidates"]
        row = dict(cpu_s=result["cpu_s"], budget_cpu_s=result["budget_cpu_s"],
                   exact_replay_candidates=len(exact), reader_candidates=len(available),
                   legal_full_replay=bool(exact), awake_capped=result["awake_capped"],
                   complete=result["outcome_complete"], read=False,
                   search_proposals=sum(x.get("proposals", 0) for x in result["calls"] if x["phase"] == "search"),
                   best_window_matches=(result["best_provisional"] or {}).get("raw_pairs"),
                   polish=[{k: part[k] for k in ("cpu_s", "complete", "sites", "one_swap_traces",
                                                  "two_swap_traces", "legal")}
                           for part in result["calls"] if part["phase"] == "polish"])
        if exact:
            # Structural legality is an exact full-key witness even before language naming.
            for item in exact:
                assert reverse_replay(cipher, item["deck"], item["readers"], item["move"]) is not None
        if cases["answer"] is not None:
            answer = read(ROOT / verify(cases["answer"])["path"])
            deck = answer["q"]
            after = exact[0] if exact else result["best_provisional"]
            for metric, candidate in (("swaps_before_polish", result["before_polish"]),
                                      ("swaps_after_polish", result["after_initial_polish"]),
                                      ("swaps_final", after)):
                row[metric] = affine_distance(candidate["deck"], deck)["transpositions"] if candidate else None
            row["best_polished_swaps"] = min(
                (affine_distance(item["deck"], deck)["transpositions"] for item in exact), default=None)
            row["cpu_to_exact_deck_s"] = min(
                (x["found_cpu_s"] for x in [*exact, *result["shortlist"]]
                 if affine_distance(x["deck"], deck)["transpositions"] == 0), default=None)
            row["cpu_to_legal_exact_deck_s"] = min(
                (x["found_cpu_s"] for x in exact if affine_distance(x["deck"], deck)["transpositions"] == 0),
                default=None)
            if available:
                selected = max(available, key=lambda x: x["bits"])
                row.update(grade_read(cipher, selected, answer))
                row["selected_reader_bits"] = selected["bits"]
                row["selected_language_model"] = selected["language_model"]
        elif stage_name == "stage3":
            row["a27"] = [a27_score(x["plaintext"], plan["a27"]) for x in available]
        if label == "wrong":
            row.update(refuted=False, refutation_cpu_s=None,
                       status="LEGAL_REPLAY" if exact else "UNKNOWN_AT_BUDGET",
                       support_overlap=12)
        rows[label] = row
    read_count = sum(row["read"] for label, row in rows.items() if label in PLANTS)
    controls = [row for label, row in rows.items() if label not in PLANTS]
    legal_controls = sum(row["legal_full_replay"] for row in controls)
    readable_controls = sum(any(x["accepted_v3"] for x in row.get("a27", [])) for row in controls)
    all_done = not missing and not errors and all(row["complete"] for row in rows.values())
    passes = read_count >= 3 and (legal_controls if stage_name == "stage2" else readable_controls) == 0
    return record(stage_name.upper(), status=("PASS" if passes else "FAIL") if all_done else "INCOMPLETE",
                  reads=read_count, plants=sum(k in PLANTS for k in rows), legal_controls=legal_controls,
                  controls=len(controls), readable_a27_controls=readable_controls if stage_name == "stage3" else None,
                  cases=rows, missing=missing, errors=errors, total_cpu_s=sum(row["cpu_s"] for row in rows.values()))


def panel(stage_name):
    if stage_name == "stage3":
        assert read(OUT / "STAGE2.json")["status"] == "PASS"
    stage(stage_name.upper())
    plan = verified_plan()
    specs = pilot_input() if stage_name == "stage2" else fresh_input(plan, check)
    order = PILOT if stage_name == "stage2" else FRESH
    record(f"{stage_name.upper()}_PACKETS", order=order, cases=specs)
    queue = {}
    for label in order:
        packet = read(ROOT / verify(specs[label]["packet"])["path"])
        assert set(packet) == {"ciphertext", "windows", "move"}
        queue[label] = run_case(stage_name, label, packet, BUDGETS[stage_name])
    results, errors, missing = run_queue(queue, stage_name)
    record(f"{stage_name.upper()}_SEAL", status="SEALED_BEFORE_GRADING", outputs=results,
           errors=errors, missing=missing)
    grade(stage_name, specs, results, missing, errors, plan)


if __name__ == "__main__":
    environment(WORK / "tmp")
    {"intake-run": intake_run, "intake-grade": intake_grade, "freeze": freeze,
     "pilot": lambda: panel("stage2"), "fresh": lambda: panel("stage3")}[sys.argv[1]]()
