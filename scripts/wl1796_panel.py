"""Freeze, search and grade the opened and sealed 600-letter W4 practice decks."""

from hashlib import sha256
import secrets
import stat
import sys
from unittest.mock import patch

from ft1578_runtime import ROOT, free_disk, pin, read, verify, write
from hw1772_packets import matched_shuffle
import lw1780_data as generator
from nj1775_model import bank
from s83_1739_work import proposal_inputs, proposal_signature
from se1731_panel import checked, confirm_pushed, git
from sw1791_panel import OLD_FREEZE, publish, unlock
from wl1796_run import OUT, WORK, OPEN720, checkpoint, configure, remaining
from wl1796_sources import load
from wr1784_checks import derive


def start(label, **fields):
    if remaining() <= 300:
        raise TimeoutError("Reached the awake time reserved for closeout")
    checkpoint(label, status="RUNNING", free_disk_bytes=free_disk(), **fields)


def spread(cuts):
    """Keep the 1790 prefix proportions, assigning remainder ties in message order."""
    quotas = [divmod(cut * 600, 720) for cut in cuts]
    seats = 600 - sum(whole for whole, _ in quotas)
    extra = set(sorted(range(len(cuts)), key=lambda message: (-quotas[message][1], message))[:seats])
    result = [whole + (message in extra) for message, (whole, _) in enumerate(quotas)]
    assert sum(result) == 600
    return result


def freeze(panel, runner):
    from na1790_panel import FREEZE, SPREAD_720

    path = OUT / f"{panel.upper()}_PROTOCOL.json"
    git("fetch", "origin", "main")
    if path.is_file():
        return confirm_pushed(path)
    sources, audit = load(panel)
    previous = read(OPEN720)
    assert confirm_pushed(OPEN720) == "75892df3dc17cccb97c4ef67809b0e55b0740eb4"
    assert tuple(previous["cuts"]) == SPREAD_720
    assert previous["workers"] == 2 and previous["layout"] == "floor"
    assert previous["freeze_commit"] == FREEZE == confirm_pushed(OLD_FREEZE)
    assert previous["fixed_starts"] == list(runner.STARTS) and len(runner.STARTS) == 19
    assert previous["reader_budget_cpu_seconds"] == 1500
    frozen = read(OLD_FREEZE)
    controls = {f"{panel}-en-shuffle": f"{panel}-en0"}
    if panel == "sealed":
        controls[f"{panel}-fi-shuffle"] = f"{panel}-fi0"
    order = [*sources, *controls]
    code = {spec["path"]: verify(spec) for spec in frozen["code"] + frozen["inherited_code"]}
    new_scripts = sorted((ROOT / "scripts").glob("wl1796_*.py"))
    inherited = [ROOT / "scripts" / name for name in ("sw1791_panel.py", "sw1791_floor.py",
                                                       "na1790_panel.py")]
    code.update({str(script.relative_to(ROOT)): pin(script) for script in new_scripts + inherited})
    checkpoint(f"{panel.upper()}_SOURCES", status="DISJOINT", **audit)
    seeds = {tag: secrets.randbits(128) for tag in order} if panel == "opened" else None
    protocol = dict(sources=sources, code=list(code.values()), source_audit=pin(OUT / f"{panel.upper()}_SOURCES.json"),
                    assets=read(OUT / "BUILD.json")["assets"], framing=verify(frozen["framing"]),
                    opening_protocol=pin(OPEN720), reader_freeze=pin(OLD_FREEZE),
                    freeze_commit=FREEZE, known_letters=600, layout="floor",
                    sites=list(range(0, 81, 3)), width=4, cards=83, cuts=spread(previous["cuts"]),
                    allocation="Scale the 1790 nine prefix lengths to 600 by largest remainder, breaking ties in message order.",
                    fixed_starts=previous["fixed_starts"], reader_budget_cpu_seconds=1500, workers=2,
                    order=order, controls=controls, gate_credit=False, actual_input_run=False,
                    success=dict(qualified=2 if panel == "opened" else 3, plants=len(sources),
                                 keyless_controls=len(controls), correct_letters_min=1007,
                                 letters=1027, exact_reencrypted_messages=9,
                                 residuals="Both legal keys reproduce the same ciphertext in every message.",
                                 keyless="No legal key at full reader budget or an earlier proof of keylessness."),
                    grader="Uses the 1791 qualification and keyless rules.",
                    oracle="After grade, compare every used planted move row with the selected and all stored proposals.")
    if panel == "sealed":
        opened = read(OUT / "OPENED_PROTOCOL.json")
        identical = ("code", "assets", "framing", "reader_freeze", "layout", "sites", "width", "cards",
                     "cuts", "fixed_starts", "reader_budget_cpu_seconds", "workers", "grader")
        assert all(protocol[field] == opened[field] for field in identical)
        protocol.update(seed_and_answers="The grader unlocks seed and answer files with chmod u+r only after every decision is pushed.",
                        seed_mismatch="A seed digest mismatch voids the panel before any answer is unlocked.",
                        minimum_search_awake_seconds=7800, opened_precedent=pin(OUT / "STAGE1.json"))
    else:
        protocol["seeds"] = seeds
    checkpoint(f"{panel.upper()}_PROTOCOL", status="FROZEN_BEFORE_DRAW", **protocol)
    paths = [path, OUT / f"{panel.upper()}_SOURCES.json"]
    if panel == "opened":
        paths += new_scripts + [OUT / f"{name}.json" for name in
                                ("START", "STAGE0_START", "BUILD", "REPLAY720", "STAGE0", "STAGE1_START")]
        paths += [OUT / "OPENED_SOURCE_CORRECTION.json", OUT / "superseded"]
    return publish(f"Freeze the {panel} 600-letter W4 floor protocol", paths)


def draw(panel, revision):
    label = panel.upper()
    path = OUT / f"{label}_PACKETS.json"
    if path.exists():
        assert confirm_pushed(path)
        return
    protocol_path = OUT / f"{label}_PROTOCOL.json"
    assert confirm_pushed(protocol_path) == revision
    protocol = read(protocol_path)
    order, cuts = protocol["order"], protocol["cuts"]
    sources, controls = protocol["sources"], protocol["controls"]
    seeds = protocol["seeds"] if panel == "opened" else {tag: secrets.randbits(128) for tag in order}
    model = generator.practice(sources)
    packets, packet_pins, answers, evidence = {}, {}, {}, {}
    for tag in order:
        if tag in controls:
            packet, detail = matched_shuffle(packets[controls[tag]], cuts, derive(seeds[tag], "shuffle"))
            evidence[tag] = dict(plant=controls[tag], changed=detail["changed"],
                                 protected_positions=detail["protected_positions"])
        else:
            with patch.object(generator, "bank", lambda _, seed: bank("floor", seed)):
                packet, answer, detail = generator.draw(model, sources[tag], seeds[tag], cuts)
            answer_path = WORK / "evaluator" / f"{tag}.answer.json"
            write(answer_path, answer)
            answers[tag] = pin(answer_path)
            answer_path.chmod(0)
            evidence[tag] = dict(book=detail["book"], attempts=detail["attempts"],
                                 recorded_doubles=detail["stats"]["doubles"], sites=detail["sites"])
        packet_path = WORK / "inputs" / f"{tag}.packet.json"
        write(packet_path, packet)
        packets[tag], packet_pins[tag] = packet, pin(packet_path)
    fields = dict(protocol_commit=revision, packets=packet_pins, answers=answers,
                  draw_evidence=evidence, solver_runs=0)
    if panel == "sealed":
        seed_path = WORK / "evaluator/sealed-seeds.json"
        write(seed_path, seeds)
        fields["seed"] = pin(seed_path)
        seed_path.chmod(0)
    checkpoint(f"{label}_PACKETS", status="DRAWN_AND_COMMITTED_BEFORE_SEARCH", **fields)
    publish(f"Commit packet digests for the {panel} 600-letter W4 floor decks", [path])


def menu_paths(rows, order):
    return [checked(rows[str(index)]["proposal"]) for index in order]


def search(panel, runner, runtime):
    from lw1780_layout import check_packet

    label = panel.upper()
    protocol_path = OUT / f"{label}_PROTOCOL.json"
    seal_path = OUT / f"{label}_PACKETS.json"
    protocol, seal = read(protocol_path), read(seal_path)
    assert seal["protocol_commit"] == confirm_pushed(protocol_path)
    seal_commit = confirm_pushed(seal_path)
    order, controls, starts = protocol["order"], protocol["controls"], protocol["fixed_starts"]
    budget = protocol["reader_budget_cpu_seconds"]
    start(f"{label}_SEARCH_START", packet_commit=seal_commit, reader_cpu_budget=budget)
    for spec in protocol["code"] + protocol["assets"]:
        verify(spec)
    locked = [*seal["answers"].values()] + ([seal["seed"]] if panel == "sealed" else [])
    assert all(not stat.S_IMODE((ROOT / spec["path"]).stat().st_mode) for spec in locked)
    inputs = {}
    for tag in order:
        packet = checked(seal["packets"][tag])
        data = read(packet)
        check_packet(data, 83)
        assert data["sites"] == protocol["sites"]
        assert [sum(letter is not None for letter in line) for line in data["crib"]] == protocol["cuts"]
        root, timing = runtime.export_root(tag, packet)
        prefix, _ = proposal_inputs((packet, root), WORK / "inputs" / f"{tag}.prefix.json")
        inputs[tag] = dict(packet=pin(packet), domains=pin(root), prefix=pin(prefix),
                           timing=timing, signature=proposal_signature((prefix, root)))
    for control, plant in controls.items():
        assert inputs[control]["signature"] == inputs[plant]["signature"]
    checkpoint(f"{label}_INPUTS", status="VERIFIED", packet_commit=seal_commit, inputs=inputs)
    state = f"proposals-{panel}"
    rows = runner.proposals(inputs, tags=tuple(tag for tag in order if tag not in controls), state_name=state)

    def launch(tag):
        item = inputs[tag]
        source = controls.get(tag, tag)
        packet = checked(item["packet"])
        selection = runner.choose(rows[source].values())
        menus = menu_paths(rows[source], starts)
        return (*runner.reader_job(tag, packet, checked(item["domains"]), selection, menus, budget),
                packet, source, selection)

    def collect(tag, job, args, timing):
        output, packet, source, selection = args
        decision = runner.result(job, output, timing, packet)
        starts_completed = rows[source]
        assert len(starts_completed) == len(starts)
        proposal_cpu = sum(row["timing"]["cpu_seconds"] for row in starts_completed.values())
        checkpoint(f"DECISION_{tag}", **decision, decision="KEY" if decision["witness"] else "NO_KEY",
                   proposal_source=source, proposal_cpu_seconds=round(proposal_cpu, 6) if source == tag else 0,
                   fixed_starts_completed=len(starts), selection=selection, budget=budget,
                   packet=pin(packet), packet_commit=seal_commit, answers_opened=0)

    paths = {tag: OUT / f"DECISION_{tag}.json" for tag in order}
    runner.collect_parallel([tag for tag, path in paths.items() if not path.exists()], launch, collect, workers=2)
    for path in paths.values():
        decision = read(path)
        assert decision["packet_commit"] == seal_commit and decision["fixed_starts_completed"] == len(starts)
    checkpoint(f"{label}_SEARCH", status="DECISIONS_COMPLETE", decisions={tag: pin(path) for tag, path in paths.items()},
               proposals=pin(WORK / "solve" / f"{state}.json"))
    publish(f"Publish all {panel} 600-letter W4 puzzle decisions before grading",
            [*paths.values(), *(OUT / f"{label}_{suffix}.json" for suffix in ("INPUTS", "SEARCH_START", "SEARCH"))])


def case_split(packet, answer, decision, rows, starts):
    from ss1686_moves import prefix_hits
    from wr1784_rule import bans, row_legal

    selected = read(checked(decision["selection"]["proposal"]))
    used = {x for line in answer["plaintext"] for x in line[:-1]}
    wrong = [x for x in sorted(used) if answer["T"][x] != selected["T"][x]]
    menu_ranks = {x: {} for x in wrong}
    for index, path in zip(starts, menu_paths(rows, starts), strict=True):
        rankings = read(path)["rankings"]
        for x in wrong:
            if answer["T"][x] in rankings[x]:
                menu_ranks[x][index] = rankings[x].index(answer["T"][x]) + 1
    known_bans = bans(packet["crib"], packet["ciphertext"], packet["a"])
    excluded = [x for x in sorted(used)
                if not row_legal(answer["T"][x], x, packet["sites"], packet["n"], known_bans[x])]
    from lw1780_layout import physical

    replay = physical(packet, answer, frozen_law=False)
    return dict(wrong_selected=wrong, absent_from_all_menus=[x for x in wrong if not menu_ranks[x]],
                available_unselected=[x for x in wrong if menu_ranks[x]], ranks=menu_ranks,
                excluded_by_rule=excluded, used_rows=len(used), supplied_agreement=prefix_hits(packet, selected),
                full_reader_allowance=decision["full_allowance"], reader_status=decision["status"],
                planted_key_replay=replay)


def grade(panel, runner):
    label = panel.upper()
    stage = "STAGE1" if panel == "opened" else "STAGE2"
    protocol = read(OUT / f"{label}_PROTOCOL.json")
    seal_path = OUT / f"{label}_PACKETS.json"
    seal = read(seal_path)
    order, controls = protocol["order"], protocol["controls"]
    assert not (OUT / f"{stage}.json").exists()
    start(f"{label}_GRADE_START")
    git("fetch", "origin", "main")
    seal_commit = confirm_pushed(seal_path)
    paths = {tag: OUT / f"DECISION_{tag}.json" for tag in order}
    commits = {tag: confirm_pushed(path) for tag, path in paths.items()}
    assert len(set(commits.values())) == 1
    decisions = {tag: read(path) for tag, path in paths.items()}
    assert all(decision["packet_commit"] == seal_commit and not decision["answers_opened"]
               for decision in decisions.values())
    seed_verified = False
    folder = WORK / "evaluator"
    if panel == "sealed":
        seed = seal["seed"]
        try:
            seed_path = ROOT / seed["path"]
            unlock(seed_path, folder, "sealed-seeds.json")
            verify(seed)
            assert set(read(seed_path)) == set(order)
            seed_verified = True
        except (OSError, ValueError, AssertionError) as error:
            return checkpoint(stage, status="VOID", reason=str(error), seed_digest_verified=False,
                              decisions=commits)
    answers = {}
    for tag, spec in seal["answers"].items():
        path = ROOT / spec["path"]
        unlock(path, folder, f"{tag}.answer.json")
        answers[tag] = read(checked(spec))
    assert set(answers) == set(order) - set(controls)
    checkpoint(f"{label}_REVEAL", status="VERIFIED", decisions=commits, answers=seal["answers"],
               seed_digest_verified=seed_verified if panel == "sealed" else None)
    packets = {tag: read(checked(seal["packets"][tag])) for tag in order}
    grades = {}
    for tag, decision in decisions.items():
        grades[tag] = runner.grade_case(tag, packets[tag], decision, answers.get(tag)) | {
            field: decision[field] for field in ("proposal_cpu_seconds", "reader_cpu_seconds", "decision")
        }
    qualified = sum(row["status"] == "PASS" for row in grades.values())
    keyless = sum(row["status"] == "SILENT" for row in grades.values())
    passed = qualified >= protocol["success"]["qualified"] and keyless == len(controls)
    final = checkpoint(stage, status="PASS" if passed else "FAIL", grades=grades,
                       qualified=qualified, plants=len(answers), keyless=keyless, controls=len(controls),
                       decision_commits=commits, actual_input_run=False, gate_credit=False)
    rows = read(WORK / "solve" / f"proposals-{panel}.json")
    for tag in answers:
        if grades[tag]["status"] != "PASS":
            split = case_split(packets[tag], answers[tag], decisions[tag], rows[tag], protocol["fixed_starts"])
            checkpoint(f"ORACLE_{tag}", status="COMPLETE", **split, diagnostic_only=True, regraded_cases=0)
    return final


def main(panel):
    runner, runtime = configure()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    if panel == "sealed":
        assert read(OUT / "STAGE1.json")["status"] == "PASS"
    stage = "STAGE1" if panel == "opened" else "STAGE2"
    stage_start = f"{stage}_START"
    if not (OUT / f"{stage_start}.json").exists():
        start(stage_start)
    revision = freeze(panel, runner)
    draw(panel, revision)
    if panel == "sealed" and remaining() < 7800:
        checkpoint(stage, status="COMMITTED_NOT_RUN", packet_commit=confirm_pushed(OUT / "SEALED_PACKETS.json"),
                   reason="Less than 130 measured awake minutes remained after the seal push.")
        return
    search(panel, runner, runtime)
    grade(panel, runner)


if __name__ == "__main__":
    main(sys.argv[1])
