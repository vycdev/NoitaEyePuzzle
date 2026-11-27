"""Seal and run the frozen L1249 Finnish practice panel."""

from contextlib import nullcontext
import os
from pathlib import Path
from resource import RUSAGE_CHILDREN, getrusage
from secrets import randbits
from shutil import copy2
from stat import S_IMODE, S_IRUSR
from subprocess import CalledProcessError
import sys
from time import process_time

from fp1885_intake import (ARCHIVE, CASES, ORDER, OUT, SUPPLY, WORK, begin,
                          checkpoint, receipt, remaining)
from ft1578_runtime import ROOT, environment, pin, read, verify, write
from ml1870_data import cuts, draw, practice, shuffled
from ml1870_run import READER_CPU, READER_REVISION
from rc1879_moves import key_grade, row_grades
from rc1879_run import pool_grade
from s83_1739_work import proposal_inputs, proposal_signature
from se1731_panel import checked, confirm_pushed
from sw1791_panel import publish

VAULT = WORK / "evaluator/fp1885_vault.json"
P_ANSWER = WORK / "evaluator/fp1885_P.key.json"
RESERVE = 180


def cpu():
    child = getrusage(RUSAGE_CHILDREN)
    return round(process_time() + child.ru_utime + child.ru_stime, 6)


def setup_worker(*args):
    import ml1870_arm
    import wr1784_rule as rule
    import wr1784_worker

    rule.WORK = WORK
    rule.ASSETS = WORK / "assets"
    rule.SOUND_ROOT = rule.ASSETS / "sound-root.dylib"
    # The 1870 root is the common W4 superset. Only these phases narrow it.
    with ml1870_arm.install() if args[1] in {"proposal", "reader", "oracle"} else nullcontext():
        wr1784_worker.main(*args)


def configure():
    import sw1791_panel

    sw1791_panel.WORK, sw1791_panel.OUT = WORK, OUT
    sw1791_panel.remaining = lambda: remaining() - RESERVE
    runner, runtime = sw1791_panel.configure()
    original = runtime.stock.frozen.command

    def local(phase, cap, *args):
        argv = original(phase, cap, *args)
        entry = argv.index(str(ROOT / "scripts/sw1791_panel.py"))
        argv[entry] = str(Path(__file__).resolve())
        return argv

    runtime.stock.frozen.command = local
    runner.RESERVE = runtime.RESERVE = runtime.stock.RESERVE = 0
    return runner, runtime


def lock_check():
    assert S_IMODE(VAULT.stat().st_mode) == 0 and not os.access(VAULT, os.R_OK), VAULT


def packet_path(tag):
    return WORK / "inputs" / f"fp1885_{tag}.packet.json"


def stage1():
    started = cpu()
    begin("stage1")
    precheck = read(receipt("stage0"))
    assert precheck["status"] == "PASS"
    frozen = read(ARCHIVE / "FREEZE.json")
    audit = read(checked(precheck["source_audit"]))
    sources = audit["selected"]
    runner, runtime = configure()
    assert list(runner.STARTS) == frozen["starting_schedule"]
    assert cuts(SUPPLY) == frozen["levels"][str(SUPPLY)]
    assets = []
    for spec in precheck["verified"]["assets"]:
        incoming = checked(spec)
        destination = runtime.ASSETS / incoming.name
        if not destination.exists():
            copy2(incoming, destination)
        assets.append(verify(spec, destination))
    protocol = receipt("protocol")
    if not protocol.exists():
        checkpoint("protocol", status="FROZEN_BEFORE_DRAWS", solver="1870 L1249 pipeline",
                   reader=READER_REVISION, case_order=ORDER, cards=83, supplied_sites=27,
                   supplied_letters=SUPPLY, prefixes=cuts(SUPPLY), workers=2,
                   starts=frozen["starting_schedule"], selection=frozen["selection"],
                   proposal_work=frozen["proposal_work"], reader_cpu_limit=READER_CPU,
                   approximate_total_cpu_seconds=16000,
                   code=[pin(ROOT / f"scripts/fp1885_{name}.py") for name in ("intake", "run")],
                   dependencies=precheck["verified"], copied_assets=assets,
                   sources=precheck["source_audit"],
                   seed_rule="Draw independent 128-bit seeds after protocol push. Plant seeds, "
                             "answers and text offsets stay local, sealed for S1 through S4.",
                   shuffle="S1 suffix shuffle using the 1870 rule. Verify identical 1870 "
                           "proposal inputs and reuse every S1 proposal in order.",
                   pilot="Proceed only if P returns a qualifying read using the frozen pipeline.",
                   read="Return a legal key which re-encrypts all nine messages exactly and "
                        "agrees in at least 98 percent of planted letters. Exact replay under "
                        "the returned legal key certifies ciphertext-equivalent residuals. "
                        "Check single-row equivalence holding the planted reset and text fixed "
                        "for diagnostic wrong-row counts only.",
                   caps="A capped plant is unresolved and counts as a miss. The matched shuffle "
                        "must return no key at its full frozen allowance or prove keylessness earlier.",
                   bar="At least three of S1 through S4 read and the shuffle is keyless at allowance.",
                   vault="SHA-256 and mode 000 before search. Lift owner read permission only after "
                         "all five sealed decisions reach origin. Digest mismatch voids the panel.",
                   synthetic_only=True, eyes_authorized=False)
        publish("Freeze the Finnish 600-letter practice panel before draws",
                [receipt("start"), receipt("stage0_start"), receipt("sources"), receipt("stage0"),
                 receipt("stage1_start"), protocol, ROOT / "scripts/fp1885_intake.py", Path(__file__)])
    revision = confirm_pushed(protocol)
    seal = receipt("seal")
    if not seal.exists():
        assert not VAULT.exists()
        model = practice(sources)
        seeds = {tag: randbits(128) for tag in ORDER}
        sealed, packets = {}, {}
        (WORK / "evaluator").chmod(0o700)
        for tag in CASES:
            packet, key, details = draw(model, sources[tag], seeds[tag], SUPPLY)
            assert details["replay"]["messages"] == 9 and details["replay"]["letters"] == 1027
            assert sum(x is not None for message in packet["crib"] for x in message) == SUPPLY
            path = packet_path(tag)
            write(path, packet)
            packets[tag] = pin(path)
            entry = dict(seed=seeds[tag], answer=key, draw=details)
            if tag == "P":
                write(P_ANSWER, entry)
                P_ANSWER.chmod(0o600)
            else:
                sealed[tag] = entry
            if tag == "S1":
                shuffle, shuffle_detail = shuffled(packet, SUPPLY, seeds["shuffle"])
                write(packet_path("shuffle"), shuffle)
                packets["shuffle"] = pin(packet_path("shuffle"))
        sealed["shuffle"] = dict(seed=seeds["shuffle"], source="S1", draw=shuffle_detail)
        write(VAULT, sealed)
        commitment = pin(VAULT)
        VAULT.chmod(0o000)
        lock_check()
        checkpoint("seal", status="LOCKED_BEFORE_ANY_SEARCH", protocol_commit=revision,
                   packets=packets, order=ORDER, vault=commitment, vault_mode="000",
                   pilot=pin(P_ANSWER), copied_assets=assets, shuffle_draw=shuffle_detail)
        checkpoint("stage1", status="SEALED", case_order=ORDER, packets=len(packets),
                   seal=pin(seal), measured_cpu_seconds=round(cpu() - started, 6))
    try:
        confirm_pushed(seal)
    except CalledProcessError:
        publish("Publish packet and vault commitments for the Finnish practice panel",
                [seal, receipt("stage1")])
    lock_check()
    confirm_pushed(seal)
    for tag in ORDER:
        checked(read(seal)["packets"][tag])


def trusted_inputs():
    lock_check()
    seal = receipt("seal")
    confirm_pushed(seal)
    record = read(seal)
    protocol = read(receipt("protocol"))
    dependencies = protocol["dependencies"]
    for spec in (protocol["code"] + record["copied_assets"] + dependencies["code"]
                 + dependencies["evidence"] + [dependencies["framing"], dependencies["baseline"]]):
        verify(spec)
    return record


def prepared(tag, packet, runtime):
    manifest = WORK / "inputs" / f"fp1885_{tag}.prepared.json"
    data = read(manifest)
    if data is None:
        root, timing = runtime.export_root(f"fp1885_{tag}", packet)
        prefix, _ = proposal_inputs((packet, root), WORK / "inputs" / f"fp1885_{tag}.prefix.json")
        data = dict(packet=pin(packet), prefix=pin(prefix), domains=pin(root), root_timing=timing)
        write(manifest, data)
    for name in ("packet", "prefix", "domains"):
        checked(data[name])
    return data


def solve(tags, seal, runner, runtime):
    lock_check()
    name = lambda tag: f"fp1885_{tag}"
    prepared_inputs = {tag: prepared(tag, checked(seal["packets"][tag]), runtime) for tag in tags}
    plants = [tag for tag in tags if tag != "shuffle"]
    starts = {}
    if plants:
        rows = runner.proposals({name(tag): prepared_inputs[tag] for tag in plants},
                                tags=tuple(map(name, plants)), state_name=f"fp1885_starts_{plants[0]}")
        starts = {tag: rows[name(tag)] for tag in plants}
    if "shuffle" in tags:
        parent = read(WORK / "inputs/fp1885_S1.prepared.json")
        signature = lambda item: proposal_signature(tuple(checked(item[field]) for field in ("prefix", "domains")))
        assert signature(prepared_inputs["shuffle"]) == signature(parent)
        starts["shuffle"] = read(WORK / "solve/fp1885_starts_S1.json")[name("S1")]

    def launch(tag):
        proposals = starts[tag]
        assert set(proposals) == set(map(str, runner.STARTS))
        selected = runner.choose(proposals.values())
        menus = [checked(proposals[str(index)]["proposal"]) for index in runner.STARTS]
        item = prepared_inputs[tag]
        packet = checked(item["packet"])
        job, result = runner.reader_job(name(tag), packet, checked(item["domains"]), selected, menus, READER_CPU)
        return job, result, packet, selected, menus

    def collect(tag, job, args, timing):
        output, packet, selected, menus = args
        outcome = runner.result(job, output, timing, packet)
        proposals = starts[tag]
        own_cpu = (sum(row["timing"]["cpu_seconds"] for row in proposals.values())
                   if tag != "shuffle" else 0)
        raw = read(output) or {}
        fallback = read(output.with_suffix(".fallback.json")) or {}
        checkpoint(f"decision_{tag}", status=outcome["status"], case=tag,
                   key_found=outcome["witness"] is not None, witness=outcome["witness"],
                   replay=outcome["replay"], method=outcome["method"],
                   full_allowance=outcome["full_allowance"], reader_timing=timing,
                   reader_cpu_seconds=outcome["reader_cpu_seconds"],
                   root_cpu_seconds=prepared_inputs[tag]["root_timing"]["cpu_seconds"],
                   proposal_cpu_seconds=round(own_cpu, 6), starts=len(proposals),
                   proposal_reused_from="S1" if tag == "shuffle" else None,
                   selected=selected, ranked_lists=[pin(path) for path in menus],
                   forced_rows=outcome["forced_rows"],
                   rows_fixed=len(outcome["forced_rows"]),
                   rows_released=outcome["rows_freed"], solver=outcome["solver"],
                   fallback=outcome["fallback"], pair_count=outcome["pair_count"],
                   final_statuses=[raw.get("status"), fallback.get("status")])

    runner.collect_parallel([tag for tag in tags if not receipt(f"decision_{tag}").exists()],
                            launch, collect)
    lock_check()


def grade(tag, seal, truth):
    decision = read(receipt(f"decision_{tag}"))
    packet = read(checked(seal["packets"][tag]))
    selected = read(checked(decision["selected"]["proposal"]))
    selected_rows = row_grades(packet, truth, selected["T"])
    menus = [dict.fromkeys(map(tuple, menu)) for menu in selected["rankings"]]
    for spec in decision["ranked_lists"]:
        for pool, ranked in zip(menus, read(checked(spec))["rankings"], strict=True):
            pool.update(dict.fromkeys(map(tuple, ranked)))
    recall = pool_grade(packet, truth, menus)
    grade = (key_grade(packet, truth, read(checked(decision["witness"])))
             if decision["key_found"] else None)
    return dict(status=grade["status"] if grade else decision["status"],
                reads=bool(grade and grade["status"] in {"exact key", "equivalence-class key"}),
                letters_correct=grade.get("correct_letters") if grade else None,
                selected_proposal_rows=selected_rows, ranked_recall=recall, returned_key=grade,
                **{field: decision[field] for field in
                   ("root_cpu_seconds", "proposal_cpu_seconds", "reader_cpu_seconds", "rows_fixed")})


def pilot():
    started = cpu()
    begin("stage2")
    seal = trusted_inputs()
    runner, runtime = configure()
    solve(("P",), seal, runner, runtime)
    result = grade("P", seal, read(checked(seal["pilot"]))["answer"])
    checkpoint("stage2", status="PILOT_READ" if result["reads"] else "PILOT_MISS",
               pilot=result, measured_cpu_seconds=round(cpu() - started, 6))
    publish("Record the Finnish 600-letter open pilot decision",
            [receipt("decision_P"), receipt("stage2_start"), receipt("stage2")])


def panel():
    started = cpu()
    begin("stage3")
    seal = trusted_inputs()
    assert confirm_pushed(receipt("stage2")) and read(receipt("stage2"))["pilot"]["reads"]
    runner, runtime = configure()
    pushed = {}
    for tags in (("S1", "S2"), ("S3", "S4"), ("shuffle",)):
        if remaining() <= RESERVE:
            raise TimeoutError("Awake reserve reached before the next sealed cases")
        solve(tags, seal, runner, runtime)
        for tag in tags:
            path = receipt(f"decision_{tag}")
            try:
                pushed[tag] = confirm_pushed(path)
            except CalledProcessError:
                pushed[tag] = publish(f"Seal the Finnish practice decision for {tag}", [path])
    lock_check()
    assert set(pushed) == set(ORDER[1:])
    for tag in pushed:
        assert pushed[tag] == confirm_pushed(receipt(f"decision_{tag}"))
    if remaining() <= RESERVE:
        raise TimeoutError("Awake reserve reached before the seal lift")
    VAULT.chmod(S_IRUSR)
    try:
        try:
            verified = verify(seal["vault"])
        except ValueError:
            checkpoint("stage3", status="VOID_DIGEST_MISMATCH", decisions=pushed,
                       measured_cpu_seconds=round(cpu() - started, 6))
            raise
        answers = read(VAULT)
    finally:
        VAULT.chmod(0)
    lock_check()
    checkpoint("lift", status="DIGEST_VERIFIED", vault=verified, decisions=pushed,
               vault_relocked=True)
    outcomes = {tag: grade(tag, seal, answers[tag]["answer"]) for tag in CASES[1:]}
    shuffle = read(receipt("decision_shuffle"))
    null_pass = not shuffle["key_found"] and (shuffle["full_allowance"]
                                             or shuffle["status"] == "PROVED_KEYLESS")
    count = sum(deck["reads"] for deck in outcomes.values())
    checkpoint("stage3", status="PASS" if count >= 3 and null_pass else "MISS",
               reads=count, outcomes=outcomes, shuffle_keyless_at_allowance=null_pass,
               shuffle={field: shuffle[field] for field in
                        ("status", "key_found", "root_cpu_seconds", "proposal_cpu_seconds",
                         "reader_cpu_seconds", "rows_fixed", "full_allowance")},
               decisions=pushed, measured_cpu_seconds=round(cpu() - started, 6))


if __name__ == "__main__":
    if sys.argv[1] == "worker":
        setup_worker(*sys.argv[2:])
    else:
        environment(WORK / "fp1885_tmp")
        {"stage1": stage1, "pilot": pilot, "panel": panel}[sys.argv[1]]()
