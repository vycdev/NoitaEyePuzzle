"""Run the frozen W4 reader on 720-letter non-adjacent practice decks."""

from hashlib import sha256
import os
from pathlib import Path
from shutil import copy2
import sys
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, free_disk, pin, read, verify, write
from se1731_panel import checked, confirm_pushed, git
import sw1791_panel as panel

WORK = ROOT / "generated/sealw4na720_1801"
OUT = ROOT / "results/sealw4na720_1801_20261126"
ARCHIVE = ROOT / "results/sealw4na2_1791_20261125"
FREEZE = panel.OLD_FREEZE
OLD_SEAL = panel.OLD_SEAL
REVISION = panel.prior.FREEZE
BUDGET = 2400
CUTS = panel.prior.SPREAD_720
STAGE0_LIMIT = 1200


def configure():
    panel.WORK, panel.OUT = WORK, OUT
    # Reuse 1791's worker launcher and route its entry to this run's assets.
    panel.__file__ = __file__
    return panel.configure()


def draw(model, book, seed):
    import lw1780_data as generator
    from wr1784_checks import derive

    with patch.object(generator, "derive", derive):
        return generator.draw(model, book, seed, CUTS)


def stage0(runner, runtime):
    import lw1780_data as generator
    from lw1780_layout import FLOOR, audit, check_packet, physical

    checkpoint = panel.checkpoint
    checkpoint("STAGE0_START", status="RUNNING", free_disk_bytes=free_disk())
    git("fetch", "origin", "main")
    assert confirm_pushed(FREEZE) == REVISION
    frozen = read(FREEZE)
    specs = {spec["path"]: spec for spec in frozen["code"] + frozen["inherited_code"]}
    assert len(specs) == 119
    for spec in specs.values():
        panel.prior.same_as_commit(checked(spec), REVISION)
    assert tuple(frozen["start_order"]) == runtime.STARTS and len(runtime.STARTS) == 19
    assert frozen["reader_budget_cpu_seconds"] == BUDGET and frozen["workers"] == 2
    assert tuple(read(ARCHIVE / "FLOOR_PROTOCOL.json")["cuts"]) == CUTS and sum(CUTS) == 720
    checkpoint("PINS", status="PASS", code_count=len(specs), freeze_commit=REVISION,
               reader_freeze=pin(FREEZE), code=list(specs.values()))

    reference = ARCHIVE / "BUILD.json"
    confirm_pushed(reference)
    asset_specs = read(reference)["files"]
    try:
        for spec in asset_specs:
            original = checked(spec)
            verify(spec, copy2(original, WORK / "assets" / original.name))
        mode = "REUSED_1791"
    except (OSError, ValueError):
        queue = [WORK / "assets" / Path(spec["path"]).name for spec in asset_specs]
        for path in queue:
            path.unlink(missing_ok=True)
        runtime.build()
        runtime.extend_launcher()
        mode = "REBUILT_FROM_FROZEN_SOURCES"
    build = checkpoint("BUILD", status=mode, archive=pin(reference),
                       files=[pin(p) for p in sorted((WORK / "assets").iterdir())])

    archived = ARCHIVE / "DECISION_sealed-en0.json"
    commit = confirm_pushed(archived)
    decision = read(archived)
    spec = read(OLD_SEAL)["packet_commitments"]["sealed-en0"]
    assert decision["status"] == "CERTIFIED" and decision["packet"] == spec
    packet, key = read(checked(spec)), read(checked(decision["witness"]))
    check_packet(packet)
    assert sum(x is not None for row in packet["crib"] for x in row) == 840
    replay = physical(packet, key, frozen_law=False)
    assert replay == dict(decoded=True, forward=True, letters=1027, messages=9, reverse=True)
    archived_replay = dict(decision=pin(archived), decision_commit=commit, packet=spec,
                           witness=decision["witness"], replay=replay)

    sources = frozen["sources"]
    seed = int.from_bytes(sha256(b"SEALW4NA720/1801/known-key").digest()[:16], "big")
    packet, key, evidence = draw(generator.practice(sources), sources["en"], seed)
    check_packet(packet)
    assert packet["sites"] != FLOOR and evidence["stats"]["doubles"] == 0
    assert tuple(sum(x is not None for x in row) for row in packet["crib"]) == CUTS
    assert physical(packet, key, frozen_law=False) == replay
    control = WORK / "inputs/stage0-control.packet.json"
    write(control, packet)
    domains, timing = runtime.export_root("stage0-control", control)
    root_audit = audit(control, key, read(domains))
    elapsed = 14400 - panel.remaining()
    if elapsed > STAGE0_LIMIT:
        raise TimeoutError("Stage 0 exceeded 20 measured awake minutes")
    checkpoint("STAGE0", status="PASS", archived_replay=archived_replay,
               known_key=dict(seed=seed, source=sources["en"], cuts=CUTS, replay=replay,
                              packet=pin(control), domains=pin(domains), root_audit=root_audit,
                              evidence=evidence, timing=timing),
               reader_asset_status=build["status"], assets=len(build["files"]), free_disk_bytes=free_disk())


PILOT = ("pilot-en", "pilot-fi")
SEALED = ("sealed-en0", "sealed-en1", "sealed-fi0", "sealed-fi1",
          "sealed-en-shuffle", "sealed-fi-shuffle")
LIFT = ("All six decisions must be in one commit verified on origin/main before chmod u+r "
        "on exactly panel-seeds.json and the four committed answer files. Verify the seed "
        "SHA-256 and length before opening any answer. A seed digest mismatch voids the panel.")
LAUNCH_FLOOR = 150 * 60


def require_time():
    if panel.remaining() <= 240:
        raise TimeoutError("Reached the awake closeout reserve")
    return free_disk()


def freeze(kind, order, runtime):
    import secrets
    from sn1801_sources import audit, fetch

    checkpoint = panel.checkpoint
    stage = "STAGE1" if kind == "PILOT" else "STAGE2"
    path = OUT / f"{kind}_PROTOCOL.json"
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    if kind == "SEALED":
        assert read(OUT / "STAGE1.json")["status"] == "PASS"
        confirm_pushed(OUT / "STAGE1.json")
    if path.exists():
        confirm_pushed(path)
        return path
    checkpoint(stage + "_START", status="FREEZING", free_disk_bytes=require_time())
    plants = [tag for tag in order if not tag.endswith("-shuffle")]
    sources = fetch(plants)
    audit(sources, kind)
    frozen = read(FREEZE)
    common = dict(cards=83, width=4, layout="no-adjacent", supplied_sites=True, known_letters=720,
                  total_letters=1027, cuts=CUTS, fixed_starts=frozen["start_order"],
                  reader_budget_cpu_seconds=BUDGET, proposal_work=frozen["proposal_work"],
                  selection=frozen["selection"], cpu_accounting=frozen["cpu_accounting"],
                  timer_reserve_cpu_seconds=frozen["timer_reserve_cpu_seconds"], workers=2,
                  reader_freeze=pin(FREEZE), freeze_commit=REVISION, framing=verify(frozen["framing"]),
                  baseline_1791_pins=pin(ARCHIVE / "PINS.json"),
                  spread_720=pin(ARCHIVE / "FLOOR_PROTOCOL.json"),
                  draw_rule=frozen["draw"], qualification=frozen["grading"])
    if kind == "SEALED":
        pilot = read(OUT / "PILOT_PROTOCOL.json")
        assert all(pilot[key] == value for key, value in common.items() if key != "cuts")
        assert tuple(pilot["cuts"]) == CUTS
        all_sources = [*pilot["sources"].values(), *sources.values()]
        for field in ("id", "title", "normalized_sha256"):
            assert len({item[field] for item in all_sources}) == len(all_sources)
    wrapper_paths = [ROOT / "scripts" / name for name in
                     ("sn1801_panel.py", "sn1801_sources.py", "sn1801_oracle.py",
                      "sw1791_panel.py", "sw1791_floor.py", "na1790_panel.py")]
    code = [verify(spec) for spec in read(OUT / "PINS.json")["code"]]
    code.extend(pin(path) for path in wrapper_paths)
    assets = [verify(spec) for spec in read(OUT / "BUILD.json")["files"]]
    details = dict(order=order, sources=sources, code=code, assets=assets, scope="Synthetic puzzles only.",
                   source_audit=pin(OUT / f"{kind}_SOURCES.json"))
    batch = [OUT / f"{stage}_START.json", OUT / f"{kind}_SOURCES.json", path]
    if kind == "PILOT":
        details.update(seeds={tag: secrets.randbits(128) for tag in order},
                       pass_rule="Both plants must qualify. On a miss, diagnose the first miss in case order.",
                       decisions="Push both selected decisions before the opened pilot grade.")
        batch += [OUT / f"{label}.json" for label in ("START", "STAGE0_START", "PINS", "BUILD", "STAGE0",
                                                     "PILOT_SOURCE_REJECTED")]
        batch += [*wrapper_paths[:3], WORK / ".gitignore"]
    else:
        details.update(lift=LIFT, launch_floor_awake_seconds=LAUNCH_FLOOR,
                       seeds="Four independent 128-bit plant seeds and two independent 128-bit shuffle seeds.",
                       shuffles={tag: panel.source_tag(tag) for tag in order if tag.endswith("-shuffle")},
                       shuffle_rule="1791 matched hidden-tail glyph shuffle. Preserve supplied prefixes and "
                                    "protected positions, reuse the matched plant's starts, charge the full budget.",
                       pass_rule="At least three qualifying plants and both full-budget shuffles keyless. "
                                 "Oracle split once per missed plant after grade with no regrading.")
    checkpoint(kind + "_PROTOCOL", status="FROZEN_BEFORE_DRAW", **common, **details)
    runtime.push(f"Freeze the W4 non-adjacent 720-letter {kind.lower()} before drawing", batch)
    confirm_pushed(path)
    return path


def locked(path):
    return not path.is_symlink() and path.stat().st_mode & 0o777 == 0 and not os.access(path, os.R_OK)


def intake(kind, order, path, runtime):
    import secrets
    import lw1780_data as generator
    from hw1772_packets import matched_shuffle
    from lw1780_layout import FLOOR, check_packet
    from wr1784_checks import derive

    checkpoint = panel.checkpoint
    seal_path = OUT / f"{kind}_PACKETS.json"
    if seal_path.exists():
        confirm_pushed(seal_path)
        return seal_path
    checkpoint(kind + "_DRAW_START", status="RUNNING", free_disk_bytes=require_time())
    protocol_commit = confirm_pushed(path)
    protocol = read(path)
    for spec in protocol["code"] + protocol["assets"]:
        verify(spec)
    sealed = kind == "SEALED"
    seeds = ({tag: secrets.randbits(128) for tag in order} if sealed else protocol["seeds"])
    assert set(seeds) == set(order)
    sources = protocol["sources"]
    model = generator.practice(sources)
    packets, packet_pins, answer_pins, evidence = {}, {}, {}, {}
    for tag in order:
        if tag in sources:
            packet, answer, detail = draw(model, sources[tag], seeds[tag])
            assert packet["sites"] != FLOOR and detail["stats"]["doubles"] == 0
            assert detail["rejected_or_repaired_rows"] == 0
            dest = WORK / "evaluator" / f"{tag}.answer.json"
            assert not dest.exists()
            write(dest, answer)
            dest.chmod(0o600)
            answer_pins[tag] = pin(dest)
            if sealed:
                dest.chmod(0)
                assert locked(dest)
            del answer
            evidence[tag] = dict(book=detail["book"], attempts=detail["attempts"],
                                 doubles=detail["stats"]["doubles"], sites=detail["sites"],
                                 discarded_doubles=detail["rejected_whole_deck_doubles"])
        else:
            plant = panel.source_tag(tag)
            packet, detail = matched_shuffle(packets[plant], CUTS, derive(seeds[tag], "shuffle"))
            evidence[tag] = dict(plant=plant, changed=detail["changed"],
                                 protected_positions=detail["protected_positions"])
        packets[tag] = packet
        check_packet(packet, 83)
        assert tuple(sum(letter is not None for letter in line) for line in packet["crib"]) == CUTS
        dest = WORK / "inputs" / f"{tag}.packet.json"
        write(dest, packet)
        packet_pins[tag] = pin(dest)
    seed_pin = None
    if sealed:
        seed_path = WORK / "evaluator/panel-seeds.json"
        assert not seed_path.exists()
        write(seed_path, seeds)
        seed_pin = pin(seed_path)
        seed_path.chmod(0)
        assert locked(seed_path)
    checkpoint(kind + "_PACKETS", status="SEALED" if sealed else "OPENED_PILOT_DRAWN",
               protocol_commit=protocol_commit, protocol=pin(path), packet_commitments=packet_pins,
               answer_commitments=answer_pins, seed_commitment=seed_pin, draw_evidence=evidence,
               searches_launched=0)
    runtime.push(f"Pin the W4 non-adjacent 720-letter {kind.lower()} packets before search",
                 [seal_path, OUT / f"{kind}_DRAW_START.json"])
    checkpoint(kind + "_PACKETS_PUSH", status="ON_ORIGIN", commit=confirm_pushed(seal_path))
    return seal_path


def search(kind, order, protocol_path, seal_path, runner, runtime):
    from lw1780_layout import check_packet
    from s83_1739_work import proposal_inputs, proposal_signature

    checkpoint = panel.checkpoint
    git("fetch", "origin", "main")
    seal = read(seal_path)
    protocol = read(checked(seal["protocol"]))
    seal_commit = confirm_pushed(seal_path)
    assert confirm_pushed(protocol_path) == seal["protocol_commit"]
    assert tuple(protocol["fixed_starts"]) == runtime.STARTS
    assert protocol["reader_budget_cpu_seconds"] == BUDGET and protocol["workers"] == 2
    for spec in protocol["code"] + protocol["assets"]:
        verify(spec)
    if kind == "SEALED":
        assert all(locked(ROOT / spec["path"]) for spec in
                   [seal["seed_commitment"], *seal["answer_commitments"].values()])
        start_path = OUT / "SEALED_SEARCH_START.json"
        if not start_path.exists() and panel.remaining() < LAUNCH_FLOOR:
            checkpoint("STAGE2", status="SEALED_AWAITING_SEARCH", packet_commit=seal_commit,
                       minimum_launch_seconds=LAUNCH_FLOOR)
            return None
    checkpoint(kind + "_SEARCH_START", status="RUNNING", free_disk_bytes=require_time(),
               packet_commit=seal_commit, reader_budget_cpu_seconds=BUDGET, workers=2)
    inputs = {}
    for tag in order:
        packet = checked(seal["packet_commitments"][tag])
        data = read(packet)
        check_packet(data, 83)
        assert tuple(sum(letter is not None for letter in line) for line in data["crib"]) == CUTS
        root, timing = runtime.export_root(tag, packet)
        prefix, _ = proposal_inputs((packet, root), WORK / "inputs" / f"{tag}.prefix.json")
        inputs[tag] = dict(packet=pin(packet), domains=pin(root), prefix=pin(prefix),
                           timing=timing, signature=proposal_signature((prefix, root)))
    for tag in order:
        if tag.endswith("-shuffle"):
            assert inputs[panel.source_tag(tag)]["signature"] == inputs[tag]["signature"], tag
    checkpoint(kind + "_INPUTS", status="VERIFIED", packet_commit=seal_commit, inputs=inputs)
    plants = tuple(tag for tag in order if not tag.endswith("-shuffle"))
    state = f"proposals-{kind.lower()}"
    rows = runner.proposals(inputs, tags=plants, state_name=state)

    def launch(tag):
        item = inputs[tag]
        packet = checked(item["packet"])
        selection = runner.choose(rows[panel.source_tag(tag)].values())
        menus = panel.menu_paths(runner, rows, tag)
        return (*runner.reader_job(tag, packet, checked(item["domains"]), selection, menus, BUDGET),
                packet, selection)

    def collect(tag, job, args, timing):
        output, packet, selection = args
        decision = runner.result(job, output, timing, packet)
        starts = rows[panel.source_tag(tag)]
        proposal_cpu = sum(row["timing"]["cpu_seconds"] for row in starts.values()) if tag in plants else 0
        checkpoint(f"DECISION_{tag}", **decision, decision="KEY" if decision["witness"] else "NO_KEY",
                   packet=pin(packet), selection=selection, budget=BUDGET, reader_log=timing["log"],
                   fixed_starts_completed=len(starts), proposal_source=panel.source_tag(tag),
                   proposal_cpu_seconds=round(proposal_cpu, 6), seal_commit=seal_commit,
                   evaluator_files_opened=0)

    paths = [OUT / f"DECISION_{tag}.json" for tag in order]
    runner.collect_parallel([tag for tag, path in zip(order, paths, strict=True) if not path.exists()],
                            launch, collect, workers=2)
    for path in paths:
        row = read(path)
        assert row["fixed_starts_completed"] == 19 and row["seal_commit"] == seal_commit
    checkpoint(kind + "_SEARCH", status="DECISIONS_COMPLETE", evaluator_files_opened=0,
               decisions={tag: pin(path) for tag, path in zip(order, paths, strict=True)},
               proposal_state=pin(WORK / "solve" / f"{state}.json"))
    runtime.push(f"Seal the W4 non-adjacent 720-letter {kind.lower()} decisions",
                 [*paths, *[OUT / f"{kind}_{label}.json" for label in
                           ("INPUTS", "SEARCH", "SEARCH_START", "PACKETS_PUSH")]])
    commits = {tag: confirm_pushed(path) for tag, path in zip(order, paths, strict=True)}
    assert len(set(commits.values())) == 1
    checkpoint(kind + "_DECISIONS_PUSH", status="ALL_DECISIONS_ON_ORIGIN",
               decisions=commits, evaluator_files_opened=0)
    return rows


def grade(kind, order, seal_path, rows, runner, runtime):
    from sn1801_oracle import split

    checkpoint = panel.checkpoint
    sealed = kind == "SEALED"
    stage = "STAGE2" if sealed else "STAGE1"
    assert not (OUT / f"{stage}.json").exists(), "Grade only once"
    checkpoint(kind + "_GRADE_START", status="RUNNING", free_disk_bytes=require_time())
    git("fetch", "origin", "main")
    seal_commit = confirm_pushed(seal_path)
    seal = read(seal_path)
    path_for = {tag: OUT / f"DECISION_{tag}.json" for tag in order}
    commits = {tag: confirm_pushed(path) for tag, path in path_for.items()}
    assert len(set(commits.values())) == 1
    assert commits == read(OUT / f"{kind}_DECISIONS_PUSH.json")["decisions"]
    decisions = {tag: read(path) for tag, path in path_for.items()}
    assert all(row["evaluator_files_opened"] == 0 and row["seal_commit"] == seal_commit
               for row in decisions.values())
    answers = {}
    seed_verified = None
    folder = WORK / "evaluator"
    if sealed:
        seed_verified = False
        seed_spec = seal["seed_commitment"]
        seed_path = ROOT / seed_spec["path"]
        assert locked(seed_path)
        assert all(locked(ROOT / spec["path"]) for spec in seal["answer_commitments"].values())
        try:
            panel.unlock(seed_path, folder, "panel-seeds.json")
            verify(seed_spec)
            seed_verified = True
            assert set(read(seed_path)) == set(order)
            for tag, spec in seal["answer_commitments"].items():
                panel.unlock(ROOT / spec["path"], folder, f"{tag}.answer.json")
                answers[tag] = read(checked(spec))
        except (AssertionError, OSError, ValueError) as error:
            return checkpoint(stage, status="VOID", reason=str(error), seed_digest_verified=seed_verified,
                              decisions=commits, seed_commitment=seed_spec, answers_read=len(answers))
        checkpoint("SEALED_REVEAL", status="VERIFIED", seed_digest_verified=True, seed_commitment=seed_spec,
                   answers=seal["answer_commitments"], decisions=commits)
    else:
        answers = {tag: read(checked(spec)) for tag, spec in seal["answer_commitments"].items()}

    grades = {}
    for tag, decision in decisions.items():
        packet = read(checked(seal["packet_commitments"][tag]))
        row = runner.grade_case(tag, packet, decision, answers.get(tag))
        if tag not in answers and row["status"] == "SILENT" and not decision["full_allowance"]:
            row["status"] = "UNRESOLVED_CONTROL"
        grades[tag] = row | {key: decision[key] for key in
                             ("reader_cpu_seconds", "proposal_cpu_seconds", "decision", "full_allowance")}
    qualified = sum(row["status"] == "PASS" for row in grades.values())
    silent = sum(row["status"] == "SILENT" for row in grades.values())
    verdict = "PASS" if qualified >= (3 if sealed else 2) and silent == (2 if sealed else 0) else "FAIL"
    receipt = checkpoint(stage, status=verdict, qualified=qualified, keyless_full_budget=silent,
                         grades=grades, seed_digest_verified=seed_verified,
                         decisions=commits, reader_budget_cpu_seconds=BUDGET, actual_input_run=False)
    publish_paths = [OUT / f"{stage}.json", *[OUT / f"{kind}_{label}.json" for label in
                                            ("GRADE_START", "DECISIONS_PUSH")]]
    if sealed:
        publish_paths.append(OUT / "SEALED_REVEAL.json")
    runtime.push(f"Record the W4 non-adjacent 720-letter {kind.lower()} grade", publish_paths)
    misses = [tag for tag in order if grades[tag]["status"] == "MISS"]
    for tag in (misses if sealed else misses[:1]):
        split(tag, decisions[tag], answers[tag], panel.menu_paths(runner, rows, tag), runner, runtime)
    checkpoint(kind + "_ORACLES", status="COMPLETE",
               cases=[pin(OUT / f"ORACLE_{tag}.json") for tag in
                      (misses if sealed else misses[:1])], regraded_cases=0)
    return receipt


def run(kind):
    runner, runtime = configure()
    order = PILOT if kind == "PILOT" else SEALED
    protocol = freeze(kind, order, runtime)
    seal = intake(kind, order, protocol, runtime)
    rows = search(kind, order, protocol, seal, runner, runtime)
    if rows is not None:
        grade(kind, order, seal, rows, runner, runtime)


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    if action == "worker":
        panel.WORK = WORK
        panel.worker(*args)
    elif action == "stage0":
        stage0(*configure())
    elif action in {"pilot", "sealed"}:
        run(action.upper())
    else:
        raise ValueError(action)
