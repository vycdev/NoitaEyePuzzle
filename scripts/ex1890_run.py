"""Run the frozen W4 proposal schedule and reader on the step 1890 practice arms."""

from pathlib import Path
import sys
from unittest.mock import patch

import cp1876_pilot as ties
import fl1887_intake as ladder
import fl1887_run as paired
from ft1578_runtime import ROOT, environment, pin, read, verify, write
from rc1879_moves import row_grades
from s83_1739_work import proposal_inputs
from se1731_panel import checked, confirm_pushed
import wr1784_rule as rule
import wr1784_run as runner
import wr1784_runtime as runtime

from ex1890_exposure import (
    AWAKE_RESERVE, CPU_RESERVE, LIMIT, OLD, OUT, PROPOSAL, READER, ROOT_CPU, SCOPE, TOTAL, WORK,
    begin, checkpoint, cpu, digest, load, local, receipt, reconstruct, remaining,
)

SCRIPT = Path(__file__).resolve()
PILOT = ("FA", 480, "oracle")
FINNISH = (("FA", 360, "oracle"), ("FB", 360, "oracle"))
REFERENCE = ("FB", 360, "frozen")
ENGLISH = ("EN1", 600, "oracle")
OPTIONAL = ("EN1", 480, "oracle")
SHUFFLE = "FA-360-oracle-shuffle"


def setup_cpu():
    stage = read(receipt("STAGE1"))
    pushed = read(receipt("FREEZE_PUSHED"))
    old_retry_bound = stage["preflight"]["first_attempt_cpu_upper_bound"] or 0
    measured = sum((read(receipt("STAGE0"))["cpu_seconds"], stage["cpu_seconds_this_process"],
                    stage["preflight"]["all_row_draft_cpu_seconds"],
                    pushed["cpu_seconds_this_process"] if pushed else 0))
    return measured, old_retry_bound


def charged_cpu():
    return sum(setup_cpu()) + cpu()


def arm_name(case):
    return "-".join(map(str, case))


def freeze():
    begin("FREEZE")
    old = read(OLD / "fl1887_FREEZE.json")
    setup = read(receipt("STAGE0"))
    plan = read(receipt("STAGE1"))
    recipe = read(ties.receipt("PROTOCOL"))
    assert setup["status"] == "PASS"
    assert plan["status"] == "ORACLE_ALLOCATION_READY"
    assert len(runner.STARTS) == 19 and list(runner.STARTS) == recipe["starts"] == old["starts"]
    assert old["reader_commit"] == "5abe84da8baecad047673c88c349cb37cb382535"
    code = [*old["code"], pin(ROOT / "scripts/ex1890_exposure.py"), pin(SCRIPT),
            pin(ROOT / "scripts/fl1887_run.py")]
    historical = [pin(OLD / f"fl1887_{name}.json") for name in
                  ("FREEZE", "SOURCES", "CERTIFICATES", "RUNG_480", "CHECK_B")]
    historical.extend(pin(ties.receipt(name)) for name in
                      ("ALLOCATION_RULE", "PROTOCOL", "READER_WIRING", "STAGE1_INPUTS", "STAGE1"))
    checkpoint(
        "FREEZE", status="FROZEN_BEFORE_ANY_NEW_READER", scope=SCOPE,
        stage0=pin(receipt("STAGE0")), allocations_and_all_masks=pin(receipt("STAGE1")),
        deck_cipher_sha256={tag: deck["ciphertext_sha256"] for tag, deck in plan["decks"].items()},
        pipeline="1791 W4 with supplied floor sites and 1876 copy-tie prefix/evidence split",
        reader_commit=old["reader_commit"], reader_freeze=old["reader_freeze"],
        starts=runner.STARTS, selection=recipe["selection"], sparse_wiring=recipe["sparse_wiring"],
        code=code, assets=setup["native_assets"], detector=setup["detector"],
        historical=historical + old["historical_protocols"],
        schedule=pin(runtime.stock.frozen.SCHEDULE),
        verdict="Read only when a legal W4 key re-encrypts all nine ciphertexts exactly, decodes "
                "at least 98 percent of the 1,027 planted letters correctly (at least 1,007), "
                "and certifies every difference by step 1887 Check A's fixed-schedule replay. "
                "A legal alternative key with identical text counts. A capped shuffle stays unresolved.",
        order=dict(pilot=PILOT, if_pilot_reads=[FINNISH, REFERENCE, ENGLISH, OPTIONAL, SHUFFLE],
                   optional="EN1 480 only after EN1 600 reads and with full allowance for the matched shuffle reserved.",
                   early_stop="After a pilot miss, grade the proposal and stop before all further readers."),
        budgets=dict(proposal_cpu_per_arm=PROPOSAL, reader_cpu_per_arm=READER, root_cpu_per_arm=ROOT_CPU,
                     shuffle_reader_cpu=READER, total_cpu=TOTAL, awake_seconds=LIMIT,
                     max_workers=2, threads_per_worker=1, cpu_reserve=CPU_RESERVE,
                     awake_reserve=AWAKE_RESERVE, full_admission=True),
        diagnosis="For the selected proposal, apply each different move row in isolation to the "
                  "planted reset, remaining rows and text. Count a row truly wrong if its substitution "
                  "changes replay. Compare original, copied and both-known adjacent exposure for both "
                  "allocations. Count original adjacent uses of 0–2 as low.")
    paths = [receipt("FREEZE"), SCRIPT, ROOT / "scripts/ex1890_exposure.py", WORK / ".gitignore",
             *sorted(p for p in OUT.glob("ex1890_*.json") if p != receipt("FREEZE"))]
    revision = runtime.push("Freeze step 1890 oracle-balanced W4 supply", paths)
    assert confirm_pushed(receipt("FREEZE")) == revision
    return checkpoint("FREEZE_PUSHED", status="ON_ORIGIN_MAIN", commit=revision,
                      cpu_seconds_this_process=round(cpu(), 6))


def configure():
    for folder in ("inputs", "solve", "logs"):
        (WORK / folder).mkdir(exist_ok=True)
    for module in (runner, runtime, rule, paired):
        module.WORK = WORK
        module.OUT = OUT
    runtime.ASSETS = rule.ASSETS = WORK / "assets"
    runtime.SOUND_ROOT = rule.SOUND_ROOT = rule.ASSETS / "sound-root.dylib"
    paired.remaining = runner.remaining = runtime.remaining = remaining
    paired.AWAKE_RESERVE = runner.RESERVE = runtime.RESERVE = AWAKE_RESERVE
    runtime.setup()
    stock_command = runtime.stock.frozen.command

    def command(phase, cap, *args):
        argv = stock_command(phase, cap, *args)
        entry = argv.index(str(ROOT / "scripts/wr1784_worker.py"))
        argv[entry:entry + 1] = [str(SCRIPT), "worker"]
        return argv

    runtime.stock.frozen.command = command


def prepare(info):
    tag = "ex1890_" + info["tag"]
    path = checked(info["packet"])
    packet = read(path)
    root, timing = runtime.export_root(tag, path)
    prefix = local(info["tag"], "prefix")
    evidence = prefix.with_suffix(".evidence.json")
    contiguous = local(info["tag"], "contiguous")
    write(contiguous, ties.clean_prefix(packet))
    proposal_inputs((contiguous, root), prefix)
    proposal_inputs((path, root), evidence)
    entry = dict(packet=pin(path), domains=pin(root), prefix=pin(prefix), evidence=pin(evidence), root_timing=timing)
    return tag, entry


def proposals(entries, label):
    original = runner.proposals

    def state_name(*args, **kw):
        kw["state_name"] = "ex1890_" + label
        return original(*args, **kw)

    with patch.object(runner, "proposals", state_name):
        return paired.proposals(entries, label)


def compact_menus(menu):
    rows = [{field: row[field] for field in ("proposal", "hits", "loss", "timing") if field in row}
            for row in menu["rows"]]
    return {k: v for k, v in menu.items() if k != "rows"} | {"rows": rows}


def readers(entries, menus, tags):
    outcomes = {}

    def launch(tag):
        entry = entries[tag]
        menu = menus[tag]
        assert menu["status"] == "COMPLETE" and menu["completed"] == len(runner.STARTS)
        packet, domains = (checked(entry[field]) for field in ("packet", "domains"))
        job, output = runner.reader_job(tag, packet, domains, menu["selection"],
                                        [checked(row["proposal"]) for row in menu["rows"]], READER)
        return job, output, packet

    def collect(tag, job, output_and_packet, timing):
        output, packet = output_and_packet
        if timing["status"] == "SESSION_LIMIT":
            decision = dict(status="SESSION_LIMIT", witness=None, timing=timing,
                            reader_cpu_seconds=timing["cpu_seconds"])
        else:
            decision = runner.result(job, output, timing, packet)
        assert timing["cpu_seconds"] <= READER
        decision.pop("events", None)
        decision.pop("forced_rows", None)
        checkpoint("DECISION_" + tag.removeprefix("ex1890_"), reader_budget_cpu_seconds=READER, **decision)
        outcomes[tag] = decision

    runner.collect_parallel(tags, launch, collect)
    return outcomes


def archive_wrong_rows(deck, quota):
    if deck == "FA" and quota == 480:
        return read(OLD / "fl1887_RUNG_480.json")["grades"]["FA"]["diagnosis"]["wrong_letters"]
    if deck == "EN1" and quota == 600:
        return read(OLD / "fl1887_CHECK_B.json")["decks"]["en1"]["tied"]["wrong_letters"]
    return []


def diagnose(case, packet, truth, deck, quota, menu):
    if not menu["selection"]:
        return None
    score = row_grades(packet, truth, load(menu["selection"]["proposal"])["T"])
    reference_wrong = archive_wrong_rows(case, quota)
    union = sorted(set(reference_wrong) | set(score["wrong_letters"]))
    arms = {mode: deck[mode][str(quota)]["exposure"] for mode in ("frozen", "oracle")}
    by_row = {str(x): {mode: exp["rows"][x] for mode, exp in arms.items()} for x in union}
    in_menu = dict.fromkeys(score["wrong_letters"], 0)
    for row in menu["rows"]:
        tables = load(row["proposal"])["rankings"]
        for x in in_menu:
            in_menu[x] += truth["T"][x] in tables[x]
    reductions = {
        mode: {f: {str(c): sum(row[f] <= c for row in exp["rows"]) for c in (0, 2)}
               for f in ("original_adjacent", "effective_adjacent", "contiguous_adjacent")}
        for mode, exp in arms.items()
    }
    return dict(score, historical_frozen_truly_wrong=reference_wrong, exposure=by_row,
                starts_with_exact_planted_wrong_row=in_menu, zero_and_low_rows=reductions)


def compress(truth, witness, certificate):
    moves = [[x, [[i, y] for i, (old, y) in enumerate(zip(left, right, strict=True)) if old != y]]
             for x, (left, right) in enumerate(zip(truth["T"], witness["T"], strict=True)) if left != right]
    return dict(reset_override=None if certificate["same_reset_as_plant"] else witness["q"],
                move_edits=moves, text_edits=certificate["differences"], recovered_key_sha256=digest(witness))


def run_group(cases, label, decks, prepared, menus_by_case):
    begin(label, cases=[arm_name(case) for case in cases], cpu_charged=round(charged_cpu(), 6))
    entries = {}
    for tag, quota, mode in cases:
        case = (tag, quota, mode)
        name, entry = prepare(decks[tag][mode][str(quota)])
        prepared[case] = name, entry
        entries[name] = entry
    menus = proposals(entries, label)
    checkpoint(label + "_PROPOSALS", status="SEALED_LOCALLY",
               menus={tag: compact_menus(menu) for tag, menu in menus.items()},
               prepared=entries, cpu_charged=round(charged_cpu(), 6))
    decisions = readers(entries, menus, [name for name in entries if menus[name]["status"] == "COMPLETE"])
    results = {}
    for tag, quota, mode in cases:
        case = (tag, quota, mode)
        name, entry = prepared[case]
        info = decks[tag][mode][str(quota)]
        deck = decks[tag]
        menu = menus_by_case[case] = menus[name]
        packet, truth = load(info["packet"]), load(deck["truth"])
        decision = decisions.get(name)
        witness = load(decision["witness"]) if decision and decision["witness"] else None
        certificate, compact = None, None
        if witness:
            with patch.object(ladder, "remaining", remaining):
                certificate = ladder.certify(packet, truth, witness)
            compact = compress(truth, witness, certificate)
            assert ladder.canonical(witness) == ladder.canonical(
                reconstruct(truth, compact))
        grade = dict(read=bool(certificate and certificate["read"]), certificate=certificate,
                     compact_replay_witness=compact, starts_completed=menu["completed"],
                     proposal_status=menu["status"], proposal_cpu_seconds=menu["cpu_seconds"],
                     reader_status=decision["status"] if decision else "NOT_RUN_INCOMPLETE_PROPOSALS",
                     reader_cpu_seconds=decision["reader_cpu_seconds"] if decision else 0,
                     root_cpu_seconds=entry["root_timing"]["cpu_seconds"],
                     diagnosis=diagnose(tag, packet, truth, deck, quota, menu),
                     packet=info["packet"], allocation=mode, original_supplied=quota,
                     effective=info["effective"], contiguous=info["contiguous"])
        results[arm_name(case)] = grade
    checkpoint(label, status="COMPLETE", grades=results, cpu_charged=round(charged_cpu(), 6))
    return results


def admission(label, count, *, proposals_needed=True, hold_control=False):
    proposal = PROPOSAL if proposals_needed else 0
    reserve_control = READER + ROOT_CPU if hold_control else 0
    required_cpu = count * (proposal + READER + ROOT_CPU) + reserve_control + CPU_RESERVE
    # Root exports are serial. A two-deck batch launches both proposal starts and readers together.
    required_awake = (proposal + READER + count * ROOT_CPU + reserve_control) * 1.2 + AWAKE_RESERVE
    enough = TOTAL - charged_cpu() >= required_cpu and remaining() >= required_awake
    checkpoint("ADMIT_" + label, status="ADMITTED" if enough else "BUDGET_BLOCKED",
               required_cpu=required_cpu, available_cpu=round(TOTAL - charged_cpu(), 6),
               required_awake=required_awake, available_awake=round(remaining(), 3))
    return enough


def control(info, prepared, menus_by_case):
    case = FINNISH[0]
    prior = prepared.get(case)
    base = menus_by_case.get(case)
    can_try_reuse = bool(base and base["status"] == "COMPLETE")
    if not admission("SHUFFLE", 1, proposals_needed=not can_try_reuse):
        return checkpoint("SHUFFLE", status="BUDGET_BLOCKED")
    begin("SHUFFLE", cpu_charged=round(charged_cpu(), 6))
    tag, entry = prepare(info)
    reuse = bool(can_try_reuse and ties.has_equal_menus(prior[1], entry))
    if not reuse and can_try_reuse and not admission("SHUFFLE_OWN_MENU", 1):
        return checkpoint("SHUFFLE", status="BUDGET_BLOCKED", root_cpu_seconds=entry["root_timing"]["cpu_seconds"],
                          reason="The matched root or proposal inputs differ, so the control needs its own menu.")
    menu = base if reuse else proposals({tag: entry}, "SHUFFLE")[tag]
    checkpoint("SHUFFLE_PROPOSALS", status="REUSED" if reuse else menu["status"],
               input=entry, menu=compact_menus(menu), matched_proposal_inputs=reuse)
    decision = readers({tag: entry}, {tag: menu}, [tag]).get(tag) if menu["status"] == "COMPLETE" else None
    reader_status = decision["status"] if decision else "NOT_RUN_INCOMPLETE_PROPOSALS"
    key = decision and decision["witness"]
    if key:
        status = "KEY_FOUND"
        # Retain the compact certificate for the null as a delta from the opened FA deck.
        truth = load(read(receipt("STAGE1"))["decks"]["FA"]["truth"])
        found = load(key)
        edits = [[m, i, x, y] for m, (a, b) in enumerate(zip(truth["plaintext"], found["plaintext"], strict=True))
                 for i, (x, y) in enumerate(zip(a, b, strict=True)) if x != y]
        witness = compress(truth, found, dict(same_reset_as_plant=found["q"] == truth["q"], differences=edits))
    elif reader_status == "PROVED_KEYLESS":
        status, witness = "PROVED_KEYLESS", None
    elif "CAP" in reader_status or reader_status == "SESSION_LIMIT":
        status, witness = "CAPPED_UNRESOLVED", None
    else:
        status, witness = "UNRESOLVED", None
    return checkpoint("SHUFFLE", status=status, reader_status=reader_status, proposals_reused=reuse,
                      proposal_cpu_seconds=0 if reuse else menu["cpu_seconds"],
                      reader_cpu_seconds=decision["reader_cpu_seconds"] if decision else 0,
                      root_cpu_seconds=entry["root_timing"]["cpu_seconds"], compact_replay_witness=witness,
                      changed=info["audit"]["changed"], cpu_charged=round(charged_cpu(), 6))


def run():
    frozen = read(receipt("FREEZE"))
    commit = confirm_pushed(receipt("FREEZE"))
    assert commit == read(receipt("FREEZE_PUSHED"))["commit"]
    for spec in (*frozen["code"], *frozen["historical"], *frozen["assets"].values(), frozen["detector"],
                 frozen["reader_freeze"], frozen["schedule"], frozen["stage0"], frozen["allocations_and_all_masks"]):
        verify(spec)
    source = read(receipt("STAGE1"))
    decks = source["decks"]
    for deck in decks.values():
        for mode in ("frozen", "oracle"):
            for arm in deck[mode].values():
                for field in ("packet", "mask"):
                    verify(arm[field])
        verify(deck["truth"])
        verify(deck["windows"])
    verify(source["shuffle"]["packet"])

    begin("STAGE2", freeze_commit=commit)
    configure()
    prepared, menus, results, skipped = {}, {}, {}, {}
    pilot_name = arm_name(PILOT)
    if admission("PILOT", 1):
        results |= run_group([PILOT], "PILOT", decks, prepared, menus)
        passed = results[pilot_name]["read"]
        checkpoint("STAGE2", status="READ" if passed else "MISS", grade=results[pilot_name],
                   cpu_charged=round(charged_cpu(), 6))
    else:
        passed = False
        skipped[pilot_name] = "FULL_CASE_BUDGET_DID_NOT_FIT"
        checkpoint("STAGE2", status="BUDGET_BLOCKED", cpu_charged=round(charged_cpu(), 6))

    if passed:
        begin("STAGE3")
        if admission("FINNISH_PAIR", 2):
            results |= run_group(FINNISH, "FINNISH_PAIR", decks, prepared, menus)
        else:
            for case in FINNISH:
                name = arm_name(case)
                if admission(name, 1):
                    results |= run_group([case], name, decks, prepared, menus)
                else:
                    skipped[name] = "FULL_CASE_BUDGET_DID_NOT_FIT"
        for case, label in ((REFERENCE, "REFERENCE"), (ENGLISH, "ENGLISH"), (OPTIONAL, "OPTIONAL")):
            name = arm_name(case)
            if case == OPTIONAL and not results.get(arm_name(ENGLISH), {}).get("read"):
                skipped[name] = "EN1_600_READ_GATE"
            elif admission(label, 1, hold_control=case == OPTIONAL):
                results |= run_group([case], label, decks, prepared, menus)
            else:
                skipped[name] = "FULL_CASE_BUDGET_DID_NOT_FIT"
        shuffle = control(source["shuffle"], prepared, menus)
        checkpoint("STAGE3", status="COMPLETE", skips=skipped, shuffle=shuffle["status"],
                   cpu_charged=round(charged_cpu(), 6))
    else:
        skipped.update({arm_name(case): "PILOT_READ_GATE" for case in (*FINNISH, REFERENCE, ENGLISH, OPTIONAL)})
        shuffle = checkpoint("SHUFFLE", status="PILOT_READ_GATE", reader_cpu_seconds=0)
        checkpoint("STAGE3", status="PILOT_READ_GATE", skips=skipped, shuffle=shuffle["status"],
                   cpu_charged=round(charged_cpu(), 6))
    measured, retry_upper = setup_cpu()
    measured += cpu()
    assert measured + retry_upper < TOTAL
    checkpoint("RUN", status="COMPLETE", freeze_commit=commit, trials=results, skips=skipped, shuffle=shuffle,
               measured_cpu_seconds=round(measured, 6),
               unmeasured_first_optimizer_attempt_cpu_upper_bound=round(retry_upper, 6),
               total_cpu_upper_bound=round(measured + retry_upper, 6))


if __name__ == "__main__":
    if sys.argv[1] == "worker":
        ties.WORK = WORK
        ties.worker(*sys.argv[2:])
    else:
        environment(WORK / "tmp")
        {"freeze": freeze, "run": run}[sys.argv[1]]()
