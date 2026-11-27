"""Run the unchanged W4 copy-tied proposal and reader at each admitted rung."""

from collections import Counter
from pathlib import Path
from resource import RUSAGE_CHILDREN, getrusage
import sys
from time import process_time
from unittest.mock import patch

import cp1876_pilot as pilot
import fl1887_intake as intake
from fl1887_intake import CASES, OUT, QUOTAS, WORK, begin, checkpoint, load, path, remaining
from ft1578_runtime import ROOT, environment, pin, read, task_info, verify, write
from rc1879_moves import row_grades
from se1731_panel import checked, confirm_pushed
import wr1784_run as runner
import wr1784_runtime as runtime
import wr1784_rule as rule
from wr1784_runtime import push

SCRIPT = Path(__file__).resolve()
PROPOSAL = 1100
READER = 1500
TOTAL = 15000
AWAKE_RESERVE = 360
CPU_RESERVE = 90
ROOT_ALLOWANCE = 100
CPU_START = process_time()


def cpu():
    children = getrusage(RUSAGE_CHILDREN)
    setup = read(path("SETUP_CPU"))["cpu_seconds"]
    return setup + process_time() - CPU_START + children.ru_utime + children.ru_stime


def freeze():
    begin("FREEZE")
    check = read(path("STAGE0"))
    declarations = read(path("STAGE1"))
    assert check["status"] == "PASS" and len(check["assets"]) == 18
    assert declarations["status"] == "ROUND_TRIPPED_AND_ALLOCATED"
    checkout = ROOT / "results/sealw4na2_1791_20261125"
    legacy = read(ROOT / "results/copytiew4_1873_20261126/ctw1873_STAGE0.json")
    research = load(legacy["prior_receipt"])
    recipe = read(pilot.receipt("PROTOCOL"))
    assert len(runner.STARTS) == 19 and list(runner.STARTS) == recipe["starts"]
    freeze_paths = (checkout / "FLOOR_PROTOCOL.json", checkout / "PINS.json", pilot.receipt("PROTOCOL"),
                    pilot.receipt("READER_WIRING"), pilot.receipt("ALLOCATION_RULE"),
                    intake.geometry.TRIM, intake.geometry.FRAME, runtime.stock.frozen.SCHEDULE,
                    ROOT / "results/idfloor_1878_20261126/if1878_freeze.json",
                    ROOT / "results/recall_1879_20261126/rc1879_freeze.json")
    code = [*research["code_pins"], *(spec for specs in legacy["additional_pins"].values() for spec in specs),
            *(pin(file) for file in (SCRIPT, intake.SCRIPT, ROOT / "scripts/cp1876_allocate.py",
               ROOT / "scripts/cp1876_pilot.py", ROOT / "scripts/ctw1873_practice.py",
               ROOT / "scripts/rc1879_moves.py", ROOT / "scripts/if1878_floor.py"))]
    for spec in code:
        verify(spec)
    checkpoint(
        "FREEZE", status="FROZEN_BEFORE_ANY_FRESH_READER", solver="1791 W4 / wr1784@5abe84da8",
        stage0=pin(path("STAGE0")), stage1=pin(path("STAGE1")), declarations=declarations["decks"],
        reader_commit=check["reader"], reader_freeze=research["reader_freeze"],
        historical_protocols=[pin(file) for file in freeze_paths], code=code, assets=check["assets"],
        starts=runner.STARTS, selection=recipe["selection"], sparse_wiring=recipe["sparse_wiring"],
        verdict="A legal W4 key must physically re-encrypt and reverse all nine messages, with at "
                "least 98% of letters correct and a replay witness for all differing cells. "
                "A different legal key with the same text counts as a read. A rung needs both reads.",
        row_diagnosis="Use the 1879 single-row witness test with other moves, text and reset pinned "
                      "to the true values. Exposure counts nonterminal original and copied uses. "
                      "Compare every truly wrong selected row to all 27 rows, including unused rows.",
        shuffle="One matched FA shuffle run at the lowest tried quota under the 1876 shuffle "
                "rule. A message may stay fixed only when distinct rearrangement is impossible "
                "by multiset or finite enumeration. The full control must change. "
                "Reuse proposals only if root and both proposal inputs match byte for byte. "
                "A proved-keyless result is required for a resolved negative control. "
                "A cap stays unresolved even if no key was returned.",
        budgets=dict(known_letters=QUOTAS, proposal_cpu_per_deck=PROPOSAL,
                     reader_cpu_per_deck=READER, shuffle_reader_cpu=READER, total_cpu=TOTAL,
                     awake_seconds=intake.AWAKE_LIMIT, awake_closeout_reserve=AWAKE_RESERVE,
                     max_parallel_workers=2, threads_per_worker=1, full_budget_admission=True,
                     cpu_closeout_reserve=CPU_RESERVE, root_cpu_per_case_cap=ROOT_ALLOWANCE),
        scope="Opened, synthetic feasibility with supplied floor sites. Zero owner-gate credit.")
    artifacts = sorted(OUT.glob("fl1887_*.json"))
    return push("Freeze the step 1887 Finnish W4 supply ladder", [path("FREEZE"), SCRIPT, intake.SCRIPT,
                *(file for file in artifacts if file != path("FREEZE"))])


def configure():
    for module in (runner, runtime, rule):
        module.WORK, module.OUT = WORK, OUT
    runtime.ASSETS = rule.ASSETS = WORK / "assets"
    runtime.SOUND_ROOT = rule.SOUND_ROOT = rule.ASSETS / "sound-root.dylib"
    runtime.remaining = runner.remaining = remaining
    runtime.RESERVE = runner.RESERVE = AWAKE_RESERVE
    runtime.setup()
    stock_command = runtime.stock.frozen.command

    def command(phase, cap, *args):
        argv = stock_command(phase, cap, *args)
        entry = argv.index(str(ROOT / "scripts/wr1784_worker.py"))
        argv[entry:entry + 1] = [str(SCRIPT), "worker"]
        return argv

    runtime.stock.frozen.command = command


def prepare(tag, packet_path):
    from s83_1739_work import proposal_inputs

    packet = read(packet_path)
    root, timing = runtime.export_root(tag, packet_path)
    contiguous = intake.input_path(tag, "contiguous")
    prefix = intake.input_path(tag, "prefix")
    evidence = prefix.with_suffix(".evidence.json")
    write(contiguous, pilot.clean_prefix(packet))
    proposal_inputs((contiguous, root), prefix)
    proposal_inputs((packet_path, root), evidence)
    return dict(packet=pin(packet_path), domains=pin(root), prefix=pin(prefix), evidence=pin(evidence),
                root_timing=timing, effective=sum(x is not None for row in packet["crib"] for x in row),
                contiguous=sum(pilot.cuts(packet["crib"])))


def proposals(entries, label):
    spent = dict.fromkeys(entries, 0.0)
    interrupted = {}
    worker = runner.worker
    stock_collect = runner.collect_parallel

    def bounded_worker(tag, *args, **kwargs):
        owner = tag.rsplit(".start", 1)[0]
        job = worker(tag, *args, **kwargs)
        poll = job.poll

        def sample(stop=False):
            if not stop:
                live = task_info(job.child.pid)[1] or 0.0
                if spent[owner] + live >= PROPOSAL - 1:
                    stop = True
            result = poll(stop)
            if result is not None:
                spent[owner] += result["cpu_seconds"]
            return result

        job.poll = sample
        return job

    def collect(tags, launch, accept):
        def checked_proposal(tag, job, args, timing):
            finish = timing["status"]
            if finish != "FINISHED":
                if finish not in ("CPU_CAP", "MEMORY_CAP", "SESSION_LIMIT"):
                    runner.good_worker(timing)
                if finish == "SESSION_LIMIT" and remaining() > AWAKE_RESERVE:
                    finish = "PROPOSAL_CPU_CAP"
                interrupted[tag] = dict(timing, status=finish)
                return
            assert spent[tag] <= PROPOSAL
            accept(tag, job, args, timing)

        return stock_collect([tag for tag in tags if tag not in interrupted], launch, checked_proposal)

    with patch.multiple(runner, worker=bounded_worker, collect_parallel=collect):
        rows = runner.proposals(entries, tags=tuple(entries), state_name=f"fl1887_{label}")
    result = {}
    for tag, starts in rows.items():
        menu_complete = len(starts) == len(runner.STARTS)
        result[tag] = dict(status="COMPLETE" if menu_complete else interrupted[tag]["status"],
                           started=len(starts) + int(tag in interrupted),
                           completed=len(starts), cpu_seconds=round(spent[tag], 6),
                           interruption=interrupted.get(tag), selection=runner.choose(starts.values()) if starts else None,
                           rows=[starts[str(index)] for index in runner.STARTS if str(index) in starts])
    return result


def readers(entries, menus, tags, label):
    outcomes = {}

    def launch(tag):
        info = entries[tag]
        menu = menus[tag]
        assert menu["status"] == "COMPLETE" and menu["completed"] == 19
        source, root = (checked(info[field]) for field in ("packet", "domains"))
        job, output = runner.reader_job(tag, source, root, menu["selection"],
                                        [checked(row["proposal"]) for row in menu["rows"]], READER)
        return job, output, source

    def collect(tag, job, output_and_packet, timing):
        output, packet = output_and_packet
        if timing["status"] == "SESSION_LIMIT":
            decision = dict(status="SESSION_LIMIT", witness=None, timing=timing,
                            reader_cpu_seconds=timing["cpu_seconds"])
        else:
            decision = runner.result(job, output, timing, packet)
        # Keep only the decision fields used for replay and interpretation.
        decision.pop("events", None)
        decision.pop("forced_rows", None)
        outcomes[tag] = checkpoint(f"{label}_DECISION_{tag.removeprefix('fl1887_')}",
                                   reader_budget_cpu_seconds=READER, **decision)

    runner.collect_parallel(tags, launch, collect)
    return outcomes


def diagnosis(packet, mask, answer, menu):
    if not menu["selection"]:
        return None
    score = row_grades(packet, answer, load(menu["selection"]["proposal"])["T"])
    observations = {x: Counter() for x in range(packet["a"])}
    for m, letters in enumerate(answer["plaintext"]):
        for i, x in enumerate(letters[:-1]):
            observations[x][("other_hidden", "original", "copied")[mask[m][i]]] += 1
            if mask[m][i] and mask[m][i + 1]:
                observations[x]["known_transitions"] += 1
    exposure = {str(x): {k: values[k] for k in ("original", "copied", "other_hidden", "known_transitions")}
                for x, values in observations.items()}
    base = {str(x): e["original"] for x, e in exposure.items()}
    effective = {str(x): e["original"] + e["copied"] for x, e in exposure.items()}
    wrong = [str(x) for x in score["wrong_letters"]]

    def ranks(values):
        return {x: dict(exposed=values[x], less_exposed=sum(y < values[x] for y in values.values()),
                        equally_exposed=sum(y == values[x] for y in values.values())) for x in wrong}

    return dict(score, exposure=exposure, base_ranks=ranks(base), effective_ranks=ranks(effective),
                all_wrong_tied_for_least_base=bool(wrong) and all(base[x] == min(base.values()) for x in wrong),
                all_wrong_tied_for_least_effective=bool(wrong) and all(
                    effective[x] == min(effective.values()) for x in wrong))


def prepare_rung(quota, decks):
    label = f"RUNG_{quota}"
    begin(f"{label}_INPUTS")
    tags = {tag: f"fl1887_{tag}-{quota}" for tag in CASES}
    entries = {name: prepare(name, checked(decks[tag]["rungs"][str(quota)]["packet"]))
               for tag, name in tags.items()}
    shuffle_tag = f"fl1887_shuffle-{quota}"
    shuffle = prepare(shuffle_tag, checked(decks["FA"]["rungs"][str(quota)]["shuffle"]))
    shared = pilot.has_equal_menus(entries[tags["FA"]], shuffle)
    checkpoint(f"{label}_INPUTS", status="PREPARED", entries=entries, shuffle=shuffle,
               shuffle_proposal_inputs_equal=shared)
    return tags, entries, shuffle_tag, shuffle, shared


def rung(quota, decks, prepared):
    label = f"RUNG_{quota}"
    begin(label)
    tags, entries, shuffle_tag, shuffle, shared = prepared
    menus = proposals(entries, str(quota))
    checkpoint(f"{label}_PROPOSALS", status="SEALED_LOCALLY", menus=menus, cpu_seconds=cpu())
    decisions = readers(entries, menus, [name for name in entries if menus[name]["status"] == "COMPLETE"], label)
    grades = {}
    for tag, name in tags.items():
        spec = decks[tag]["rungs"][str(quota)]
        packet, answer, mask = load(spec["packet"]), load(decks[tag]["answer"]), load(spec["mask"])["mask"]
        decision = decisions.get(name, {})
        witness = decision.get("witness")
        certificate = intake.certify(packet, answer, load(witness)) if witness else None
        menu = menus[name]
        grades[tag] = dict(
            read=bool(certificate and certificate["read"]), certificate=certificate,
            reader_status=decision.get("status", "NOT_RUN_INCOMPLETE_PROPOSALS"),
            proposal_cpu_seconds=menu["cpu_seconds"], reader_cpu_seconds=decision.get("reader_cpu_seconds", 0),
            starts_completed=menu["completed"], proposal_status=menu["status"],
            root_cpu_seconds=entries[name]["root_timing"]["cpu_seconds"],
            diagnosis=diagnosis(packet, mask, answer, menu), effective=spec["effective"],
            contiguous=spec["contiguous"], witness=witness)
    number = sum(g["read"] for g in grades.values())
    control = dict(entry=shuffle, name=shuffle_tag, reuse=shared and menus[tags["FA"]]["status"] == "COMPLETE",
                   paired_tag=tags["FA"])
    checkpoint(label, status="PASS" if number == 2 else "MISS", known=quota, reads=number,
               grades=grades, control=control, cpu_seconds=cpu())
    return number, control, menus


def shuffled(quota, control, pair_menus):
    begin("SHUFFLE")
    tag, entry = control["name"], control["entry"]
    if control["reuse"]:
        menus = {tag: pair_menus[control["paired_tag"]]}
    else:
        if TOTAL - cpu() < PROPOSAL + READER + CPU_RESERVE or remaining() < PROPOSAL + READER + AWAKE_RESERVE:
            return checkpoint("SHUFFLE", status="BUDGET_BLOCKED", quota=quota, reader_cpu_seconds=0,
                              proposal_cpu_seconds=0, root_cpu_seconds=entry["root_timing"]["cpu_seconds"],
                              cpu_seconds=cpu())
        menus = proposals({tag: entry}, "shuffle")
    menu = menus[tag]
    if menu["status"] == "COMPLETE":
        decision = readers({tag: entry}, menus, [tag], "SHUFFLE")[tag]
        status = decision["status"]
        witness = decision.get("witness")
    else:
        decision, witness, status = None, None, "NOT_RUN_INCOMPLETE_PROPOSALS"
    outcome = ("KEY_FOUND" if witness else "PROVED_KEYLESS" if status == "PROVED_KEYLESS" else
               "CAPPED_UNRESOLVED" if "CAP" in status or status == "SESSION_LIMIT" else "UNRESOLVED")
    return checkpoint("SHUFFLE", status=outcome, reader_status=status, quota=quota, decision=decision,
                      proposals_reused=control["reuse"], witness=witness,
                      proposal_cpu_seconds=0 if control["reuse"] else menu["cpu_seconds"],
                      reader_cpu_seconds=decision["reader_cpu_seconds"] if decision else 0,
                      root_cpu_seconds=entry["root_timing"]["cpu_seconds"], cpu_seconds=cpu())


def ladder():
    freeze_commit = confirm_pushed(path("FREEZE"))
    frozen = read(path("FREEZE"))
    for spec in (*frozen["code"], *frozen["historical_protocols"], *frozen["assets"].values(),
                 frozen["stage1"], frozen["stage0"], frozen["reader_freeze"]):
        verify(spec)
    decks = frozen["declarations"]
    for deck in decks.values():
        for row in deck["rungs"].values():
            for field in ("packet", "mask", "shuffle"):
                if field in row:
                    verify(row[field])
    begin("STAGE2")
    configure()
    last, passed, outcome, stop = None, None, None, "ALL_RUNGS_TRIED"
    for quota in QUOTAS:
        pair_and_control = 2 * PROPOSAL + 3 * READER
        two_worker_awake = PROPOSAL + 2 * READER
        prepared = None
        needed = pair_and_control + 3 * ROOT_ALLOWANCE + CPU_RESERVE
        elapsed_needed = two_worker_awake + 3 * ROOT_ALLOWANCE + AWAKE_RESERVE
        if TOTAL - cpu() >= needed and remaining() >= elapsed_needed:
            prepared = prepare_rung(quota, decks)
            extra_proposal = 0 if prepared[-1] else PROPOSAL
            needed = pair_and_control + extra_proposal + CPU_RESERVE
            elapsed_needed = two_worker_awake + extra_proposal + AWAKE_RESERVE
        enough = prepared is not None and TOTAL - cpu() >= needed and remaining() >= elapsed_needed
        checkpoint(f"ADMIT_{quota}", status="ADMITTED" if enough else "BUDGET_BLOCKED",
                   required_cpu=needed, remaining_cpu=TOTAL - cpu(),
                   required_awake=elapsed_needed, freeze_commit=freeze_commit)
        if not enough:
            stop = "FULL_NEXT_RUNG_AND_SHUFFLE_BUDGET_DOES_NOT_FIT"
            break
        reads, ctrl, menus = rung(quota, decks, prepared)
        last = quota, ctrl, menus
        if reads != 2:
            stop = "RUNG_MISS"
            break
        passed = quota
    if last:
        outcome = shuffled(*last)
    return checkpoint("STAGE2", status="COMPLETE", freeze_commit=freeze_commit,
                      lowest_tried=last[0] if last else None, lowest_passing=passed, reason=stop,
                      shuffle=outcome["status"] if outcome else "NOT_RUN", cpu_seconds=cpu())


if __name__ == "__main__":
    if sys.argv[1] == "worker":
        pilot.WORK = WORK
        pilot.worker(*sys.argv[2:])
    else:
        environment(WORK / "tmp")
        if sys.argv[1] == "freeze":
            print("Freeze pushed", freeze(), flush=True)
        elif sys.argv[1] == "ladder":
            ladder()
        else:
            raise ValueError(sys.argv[1])
