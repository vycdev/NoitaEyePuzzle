"""Prepare and run the step 1896 menu-union practice puzzle."""
from datetime import datetime, timezone
from math import prod
from pathlib import Path
from random import Random
import re
from resource import RUSAGE_CHILDREN, getrusage
from shutil import copy2
import sys
from time import process_time, sleep
from unittest.mock import patch

import am1894_run as prior
import cp1876_pilot as ties
import cr1413_prepare
import ctw1873_practice as geometry
import ex1890_exposure as exposure
import fl1887_intake as ladder
from ft1578_runtime import Child, ROOT, awake, environment, free_disk, pin, read, task_info, utc, verify, write
from lw1780_layout import physical
from rc1879_moves import equivalent_row, row_grades
from se1731_panel import checked, confirm_pushed
from wr1784_rule import bans

WORK = ROOT / "generated/jointmenu_1896"
OUT = ROOT / "results/jointmenu_1896_20261127"
SCRIPT = Path(__file__).resolve()
LAUNCHED_UTC = "2026-11-27T04:39:57+00:00"
AWAKE_LIMIT = 12600
CPU_LIMIT = 10000
ARM_CPU = 1500
PROPOSAL_CPU = 1100
RESERVE = 180
CPU_START = process_time()
PILOT = "FA-480"
MAIN = ("shuffle-480", "FB-480", "FA-360", "FB-360", "EN1-600")


def receipt(label):
    return OUT / f"jm1896_{label}.json"


def local(tag, kind):
    return WORK / "inputs" / f"jm1896_{tag}.{kind}.json"


def remaining():
    return read(receipt("START"))["start_awake"] + AWAKE_LIMIT - awake()


def cpu():
    children = getrusage(RUSAGE_CHILDREN)
    return process_time() - CPU_START + children.ru_utime + children.ru_stime


def checkpoint(label, **fields):
    left = remaining()
    row = dict(utc=utc(), awake_seconds=round(AWAKE_LIMIT - left, 3),
               awake_remaining=round(left, 3), invocation_cpu_seconds=round(cpu(), 6), **fields)
    write(receipt(label), row)
    print(label, row.get("status"), row["awake_seconds"], flush=True)
    return row


def begin(label, **fields):
    if remaining() <= RESERVE:
        raise TimeoutError(f"Reached the awake closeout reserve before {label}")
    return checkpoint(label + "_START", status="RUNNING", free_bytes=free_disk(), **fields)


def ledger():
    related = re.compile(
        r"jointrepair|jointrel|lazysuffix|altmenu|\b1889\b|"
        r"union.{0,65}(?:19 starts|proposal|row menus)|(?:19 starts|proposal).{0,40}union", re.I)
    records = {}
    for name in ("notes/IDEAS.md", "data/research-map.json", "research-map.html"):
        path = ROOT / name
        hits = []
        for n, line in enumerate(path.open(), 1):
            for match in related.finditer(line):
                if len(hits) < 60:
                    hits.append([n, line[max(0, match.start() - 35):match.end() + 45].strip()])
        records[name] = dict(source=pin(path), excerpts=hits)
    return dict(records=records, identical=0, reviewed=[
        "1787 searches reader-site menus, not W4 move rows",
        "1880 and 1889 release limited or grouped rows under L1249",
        "1812 adds sparse suffix constraints to the existing W4 reader",
        "1894 individually widens W4 rows and constructs an opened witness from the union",
    ])


def configure():
    prior.WORK, prior.OUT, prior.SCRIPT = WORK, OUT, SCRIPT
    prior.remaining, prior.RESERVE, prior.PROPOSAL = remaining, RESERVE, PROPOSAL_CPU
    prior.configure()
    collect = prior.runner.collect_parallel

    def serial(tags, launch, accept):
        return collect(tags, launch, accept, workers=1)

    prior.runner.collect_parallel = serial


def prepare(tag, arm):
    return prior.prepare(f"jm1896_{tag}", arm)


def propose(tag, entry):
    menus = prior.paired.proposals({f"jm1896_{tag}": entry}, f"jm1896_{tag}")
    menu = menus[f"jm1896_{tag}"]
    if menu["status"] != "COMPLETE":
        raise TimeoutError(f"Frozen proposer did not complete: {menu['status']}")
    return menu


def archive_comparison(menu, reference):
    assert menu["selection"]["index"] == reference["selection"]["index"]
    found = []
    for new, old in zip(menu["rows"], reference["rows"], strict=True):
        assert (new["index"], new["hits"], new["loss"]) == (old["index"], old["hits"], old["loss"])
        found.append(dict(index=new["index"], hits=new["hits"], loss=new["loss"],
                          proposal_digest_equal=new["proposal"]["sha256"] == old["proposal"]["sha256"]))
    return dict(selected_index=menu["selection"]["index"], rows=found)


def domains(tag, packet, mask, menu):
    selected = read(checked(menu["selection"]["proposal"]))["T"]
    union = [{} for _ in selected]
    starts = sorted(menu["rows"], key=lambda row: (-row["hits"], row["loss"], row["index"]))
    for index, start in enumerate(starts):
        proposal = read(checked(start["proposal"]))
        assert len(proposal["T"]) == len(proposal["rankings"]) == len(union)
        for x, options in enumerate(proposal["rankings"]):
            assert proposal["T"][x] in options
            for rank, row in enumerate(options):
                value = tuple(row)
                if value in union[x]:
                    best, count, first = union[x][value]
                    union[x][value] = (min(best, rank), count - 1, first)
                else:
                    union[x][value] = (rank, -1, index)
    union = [list(map(list, sorted(options, key=lambda row: (row != tuple(held), *options[row]))))
             for held, options in zip(selected, union, strict=True)]
    weak = prior.weak_rows(packet, mask)
    choices = {"A": [rows if x in weak["flagged"] else [selected[x]]
                     for x, rows in enumerate(union)], "B": union}
    specs = {}
    for arm, rows in choices.items():
        path = local(tag, f"menu-{arm}")
        write(path, rows)
        sizes = list(map(len, rows))
        specs[arm] = dict(input=pin(path), sizes=sizes, product=prod(sizes))
    return dict(arms=specs, weakness=weak)


def evaluator_membership(packet, truth, union):
    """Opened grading only. Construct and physically replay an exact-text key."""
    known = bans(packet["crib"], packet["ciphertext"], packet["a"])
    result = {}
    for arm, spec in union["arms"].items():
        domains = read(checked(spec["input"]))
        rows = truth["T"].copy()
        if arm == "A":
            weak = set(union["weakness"]["flagged"])
            fixed = [x for x in range(packet["a"]) if x not in weak]
            held = [domains[x][0] if x in fixed else row for x, row in enumerate(rows)]
            # Evaluate the held schedule with all flagged moves restored at once.
            try:
                physical(packet, truth | {"T": held}, frozen_law=False)
            except AssertionError:
                pass
            else:
                rows = held
        for x, options in enumerate(domains):
            if rows[x] in options:
                continue
            chosen = next((row for row in options
                           if equivalent_row(packet, truth | {"T": rows}, x, row, known[x])), None)
            if chosen is None:
                result[arm] = dict(status="NO_WITNESS_CONSTRUCTED", blocked_row=x)
                break
            rows[x] = chosen
        else:
            witness = truth | {"T": rows}
            result[arm] = dict(status="EXACT_TEXT_WITNESS",
                               replay=physical(packet, witness, frozen_law=False),
                               sha256=exposure.digest(witness),
                               changed_planted_rows=row_grades(packet, truth, rows)["equivalent_letters"])
    return result


def setup():
    if not receipt("START").exists():
        elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(LAUNCHED_UTC)).total_seconds()
        write(receipt("START"), dict(utc=LAUNCHED_UTC, start_awake=awake() - elapsed,
                                     clock="CLOCK_UPTIME_RAW", awake_limit=AWAKE_LIMIT,
                                     cpu_limit=CPU_LIMIT, workers_max=2))
    begin("STAGE0", ledger=ledger())
    with patch.multiple(exposure, WORK=WORK, OUT=OUT, local=local,
                        begin=lambda label: None,
                        checkpoint=lambda label, **fields: checkpoint("INTAKE", **fields),
                        ledger=lambda: {"reference": receipt("STAGE0_START").name},
                        remaining=remaining, RUNGS={"FA": (480, 360), "FB": (480, 360), "EN1": (600,)}):
        exposure.setup()
    configure()
    prepare_fa()


def prepare_fa():
    inputs = read(receipt("INTAKE"))["decks"]
    fa = inputs["FA"]["frozen"]["480"]
    packet, mask, truth = map(exposure.load, (fa["packet"], fa["mask"], inputs["FA"]["truth"]))
    replay = physical(packet, truth, frozen_law=False)
    input_spec = read(receipt("FA_PROPOSER_INPUT")) or prepare(PILOT, fa)
    write(receipt("FA_PROPOSER_INPUT"), input_spec)
    menu = propose(PILOT, input_spec)
    reference = read(ROOT / "results/altmenu_1894_20261127/am1894_ARCHIVE_PROPOSALS.json")
    comparison = archive_comparison(menu, reference["menus"][prior.RUN_A])
    domain_info = domains(PILOT, packet, mask["mask"], menu)
    assert domain_info["weakness"]["flagged"] == [1, 2, 3, 5, 6, 9, 16, 17, 22, 23, 25]
    membership = evaluator_membership(packet, truth, domain_info)
    earlier = read(receipt("FA_MENUS"))
    prep_cpu = earlier["prepared_cpu_seconds"] if earlier else cpu()
    checkpoint("FA_MENUS", status="READY", replay=replay, comparison=comparison,
               proposal_cpu_seconds=menu["cpu_seconds"], prepared_cpu_seconds=prep_cpu,
               proposals=[row["proposal"] for row in menu["rows"]],
               domains=domain_info, evaluator_only_membership=membership)


def capacity_toy(real_sizes, mask):
    """Test prefix propagation at full dimensions on an independent synthetic puzzle."""
    from jm1896_solver import filtered, propagate_prefix
    from jm1896_toys import encode

    started = process_time()
    rng = Random(18960002)
    n, a = 83, 27
    identity = list(range(n))

    def move():
        row = identity.copy()
        support = rng.sample(identity, rng.choice((2, 3, 4)))
        for s, t in zip(support, support[1:] + support[:1], strict=True):
            row[s] = t
        return tuple(row)

    choices = [[identity]]
    for count in real_sizes[1:]:
        menu = dict.fromkeys([tuple(identity)])
        while len(menu) < count:
            menu[move()] = None
        choices.append(list(map(list, menu)))
    rows = [rng.choice(menu) for menu in choices]
    sites = [n * x // a for x in range(a)]
    text = [[rng.randrange(a) for _ in codes] for codes in mask]
    crib = [[x if supply else None for x, supply in zip(body, codes, strict=True)]
            for body, codes in zip(text, mask, strict=True)]
    reset = rng.sample(identity, n)
    packet = dict(n=n, a=a, sites=sites, names=[], moves=[[0, identity]], crib=crib,
                  ciphertext=encode(text, reset, rows, sites))
    viable, slots, history = propagate_prefix(packet, filtered(packet, choices))
    assert viable and all(row in menu for row, menu in zip(rows, viable, strict=True))
    assert all(slots[g] & (1 << site) for site, g in enumerate(reset))
    elapsed = process_time() - started
    sizes = list(map(len, viable))
    admitted = elapsed <= 60 and sum(sizes) <= 4 * a and prod(sizes) <= 10 ** 10
    return dict(seed=18960002, product=prod(real_sizes), initial_sizes=real_sizes,
                remaining_sizes=sizes, remaining_product=prod(sizes), passes=len(history),
                cpu_seconds=elapsed, admits_B=admitted,
                criterion="The independent full-width practice packet propagates in at most 60 CPU seconds "
                          "to at most 108 options across all rows and product at most 10^10.")


def build_shuffle(fa, detector):
    packet, windows = map(exposure.load, (fa["frozen"]["480"]["packet"], fa["windows"]))
    seed = ladder.seed("FA", "shuffle")
    with patch.object(geometry, "DETECTOR", checked(detector)), patch.object(
            cr1413_prepare, "matched_null", ladder.shuffle_with_fixed_messages):
        control, audit = ties.shuffle(packet, windows, seed)
    archived = read(exposure.OLD / "fl1887_STAGE1.json")["decks"]["FA"]["rungs"]["480"]
    assert exposure.digest(control) == archived["shuffle"]["sha256"]
    assert all(control[k] == packet[k] for k in packet if k != "ciphertext")
    path = local("shuffle-480", "packet")
    write(path, control)
    return fa["frozen"]["480"] | dict(packet=pin(path), audit=audit, starting_seed=seed,
                                     ciphertext_sha256=exposure.digest(control["ciphertext"]),
                                     archive_matched=True)


def freeze():
    import pysat
    from jm1896_solver import CONFLICT_BATCH, EXTENSION, PREFIX_SWEEPS, TIERS
    from jm1896_toys import checks

    intake, pilot = map(lambda label: read(receipt(label)), ("INTAKE", "FA_MENUS"))
    stage0 = checkpoint(
        "STAGE0", status="PASS", intake=pin(receipt("INTAKE")), pilot=pin(receipt("FA_MENUS")),
        toys=checks(), capacity_toy=capacity_toy(pilot["domains"]["arms"]["B"]["sizes"],
                                                 exposure.load(intake["decks"]["FA"]["frozen"]["480"]["mask"])["mask"]))
    begin("STAGE1")
    deck_inputs = {f"{tag}-{quota}": deck["frozen"][quota] | {"ciphertext_sha256": deck["ciphertext_sha256"]}
                   for tag, deck in intake["decks"].items() for quota in ("480", "360", "600")
                   if f"{tag}-{quota}" in (PILOT, *MAIN)}
    shuffle = build_shuffle(intake["decks"]["FA"], intake["detector"])
    deck_inputs["shuffle-480"] = shuffle
    protocol = read(exposure.OLD / "fl1887_FREEZE.json")
    code = protocol["code"] + [pin(ROOT / "scripts" / f"{stem}.py") for stem in
                              ("jm1896_run", "jm1896_solver", "jm1896_toys", "am1894_run", "ex1890_exposure",
                               "fl1887_intake", "if1878_floor")]
    for spec in code:
        verify(spec)
    checkpoint("STAGE1", status="SHUFFLE_MATCHED", audit=shuffle["audit"],
               packet=shuffle["packet"], previous_480_shuffle_matched=True)
    checkpoint(
        "FREEZE", status="FROZEN_BEFORE_FA_SOLVER", scope="Opened synthetic W4, no owner gate credit.",
        solver=dict(name="Incremental CaDiCaL 1.9.5 via PySAT", pysat_version=pysat.__version__,
                    prefix_sweeps=PREFIX_SWEEPS, suffix_batch=EXTENSION, conflicts_per_call=CONFLICT_BATCH,
                    rank_tiers_cpu_seconds=TIERS, final_tier="All options within the remaining arm budget.",
                    rank="Selected first, then best rank across starts, more occurrences, first start by "
                         "descending hit count and ascending loss and index. Ties keep input order."),
        code=code, assets=intake["native_assets"], archived_proposer=protocol["starts"],
        data=deck_inputs, pilot=PILOT, main=MAIN, primary_menus=pilot["domains"],
        weakness_rule=prior.WEAK_RULE, threshold=prior.WEAK_LIMIT,
        arms=["A", "B"] if stage0["capacity_toy"]["admits_B"] else ["A"],
        arm_rule="Search arm A first, holding all rows outside the ciphertext-only flag. If it yields "
                 "no read and the full-width independent propagation toy admits B, run the unrestricted "
                 "menu union if the full allowance fits. On the shuffle, try the admitted arms until "
                 "a legal key is found or they are exhausted.",
        matched_control_rule="Any legal shuffle key fails the control. A cap remains unresolved. "
                             "Reuse the FA menus only when shuffled proposer prefixes, evidence and root match.",
        verdict="A deck reads with at least 98% correct plaintext and an 1887 Check A certification "
                "of every differing cell. Its legal key must re-encrypt all nine messages exactly. "
                "An alternative key returning the same text qualifies.",
        budget=dict(arm_cpu=ARM_CPU, proposal_cpu=PROPOSAL_CPU, root_cpu=100,
                    total_cpu=CPU_LIMIT, total_awake=AWAKE_LIMIT, closeout_reserve=RESERVE,
                    simultaneous_workers=1, cpu_guard_margin=1),
        fallback_proposer="EN1 uses 19 verified archived tied proposals if present; regenerate otherwise.",
        checks=pin(receipt("STAGE0")))
    paths = [receipt("FREEZE"), *sorted(p for p in OUT.glob("jm1896_*.json") if p != receipt("FREEZE")),
             SCRIPT, ROOT / "scripts/jm1896_solver.py", ROOT / "scripts/jm1896_toys.py"]
    revision = prior.runtime.push("Freeze step 1896 W4 joint menu-union solver", paths)
    assert revision == confirm_pushed(receipt("FREEZE"))
    checkpoint("FREEZE_PUSHED", status="ORIGIN_VERIFIED", revision=revision,
               cumulative_cpu_seconds=pilot["prepared_cpu_seconds"] + cpu())
    return read(receipt("FREEZE"))


def fit(cost, baseline):
    """Check the entire next allowance against both budgets before admitting it."""
    return (remaining() >= 2 * cost + RESERVE
            and CPU_LIMIT - baseline - cpu() >= cost + 30)


def archived_english():
    record = read(ties.receipt("STAGE1_PROPOSALS"))
    try:
        entries = read(checked(record["proposal_state"]))["cp1876_en1-tied"]
        starts = [entries[str(index)] for index in prior.runner.STARTS]
        for start in starts:
            checked(start["proposal"])
    except (OSError, ValueError, KeyError):
        return None
    selected = record["cases"]["en1-tied"]["selection"]
    assert prior.runner.choose(starts) == selected
    return dict(status="COMPLETE", cpu_seconds=0, selection=selected, rows=starts)


def main_menus(tag, arm, baseline):
    if tag == "EN1-600":
        menu = archived_english()
        if menu:
            assert fit(ARM_CPU, baseline)
            return menu, "Verified step 1876 tied archive"

    if tag == "shuffle-480" and fit(100 + ARM_CPU, baseline):
        entry = prepare(tag, arm)
        original = read(receipt("FA_PROPOSER_INPUT"))
        if ties.has_equal_menus(original, entry):
            starts = [dict(row, proposal=proposal) for row, proposal in zip(
                read(receipt("FA_MENUS"))["comparison"]["rows"],
                read(receipt("FA_MENUS"))["proposals"], strict=True)]
            return dict(status="COMPLETE", cpu_seconds=0, rows=starts,
                        selection=prior.runner.choose(starts)), "Identical proposer inputs to FA-480"
    else:
        entry = None

    if not fit(ARM_CPU + PROPOSAL_CPU + (0 if entry else 100), baseline):
        return None, "A complete proposal and solver allowance did not fit"
    return propose(tag, entry or prepare(tag, arm)), "Regenerated using the unchanged 19-start proposer"


def invoke_solver(packet, menu, tag, arm):
    output = WORK / "solve" / f"jm1896_{tag}.{arm}.json"
    log = WORK / "logs" / f"jm1896_{tag}.{arm}.solver.log"
    deadline = awake() + remaining() - RESERVE
    with_budget = (checked(packet), checked(menu), output, deadline, ARM_CPU - 1)
    child = Child("jm1896_solver.py", with_budget, log, deadline - awake())
    stopped = None
    try:
        while True:
            _, used, _ = task_info(child.proc.pid)
            if used is not None and used >= ARM_CPU - .5:
                stopped = "cpu"
            timing = child.poll(stopped)
            if timing:
                break
            sleep(.2)
    finally:
        if child.result is None:
            child.poll("interrupted")
    assert timing["cpu_seconds"] <= ARM_CPU, timing
    progress = output.with_suffix(".progress.json")
    if timing["watchdog"] or read(output) is None:
        if timing["watchdog"] is None:
            raise RuntimeError(f"Solver failed. See {log.relative_to(ROOT)}.")
        raw = (read(progress) or {}) | {"status": "CAPPED", "reason": timing["watchdog"] + " watchdog"}
    else:
        assert timing["returncode"] == 0, timing
        raw = read(output)
    assert raw["status"] in {"CAPPED", "PROVED_KEYLESS", "LEGAL_KEY"}, raw["status"]
    return raw, timing


def grade(deck, packet, key):
    if deck is None:
        return dict(replay=physical(packet, key, frozen_law=False))
    truth = exposure.load(deck["truth"])
    with patch.object(ladder, "remaining", remaining):
        certificate = ladder.certify(packet, truth, key)
    certificate["row_replay_equivalence"] = row_grades(packet, truth, key["T"])
    return certificate


def test_deck(tag, packet, domains, deck, protocol, baseline):
    outcomes = {}
    for arm in protocol["arms"]:
        if not fit(ARM_CPU, baseline):
            outcomes[arm] = dict(status="SKIPPED_BUDGET", cpu_seconds=0)
            break
        begin(f"{tag}_{arm}", packet=packet, menu=domains["arms"][arm]["input"])
        raw, timing = invoke_solver(packet, domains["arms"][arm]["input"], tag, arm)
        key = raw.pop("key", None)
        status = raw["status"]
        certificate = witness = None
        if key:
            selected = read(checked(domains["arms"][arm]["input"]))
            assert all(row in choices for row, choices in zip(key["T"], selected, strict=True))
            path = local(f"{tag}-{arm}", "witness")
            write(path, key)
            witness = pin(path)
            certificate = grade(deck, exposure.load(packet), key)
            if deck is not None:
                status = "READ" if certificate["read"] else "WRONG_KEY"
        outcomes[arm] = checkpoint(f"{tag}_{arm}", status=status,
                                   cpu_seconds=timing["cpu_seconds"], timing=timing,
                                   search=raw, witness=witness, grade=certificate)
        if status in {"READ", "LEGAL_KEY"}:
            break
    return outcomes


def run():
    freeze_pin = read(receipt("FREEZE_PUSHED"))
    assert confirm_pushed(receipt("FREEZE")) == freeze_pin["revision"]
    protocol = read(receipt("FREEZE"))
    for spec in protocol["code"]:
        verify(spec)
    deck_inputs = read(receipt("INTAKE"))["decks"]
    pilot = read(receipt("FA_MENUS"))
    baseline = freeze_pin["cumulative_cpu_seconds"]
    begin("STAGE2", freeze_revision=freeze_pin["revision"])
    outcomes = test_deck(PILOT, protocol["data"][PILOT]["packet"], pilot["domains"],
                         deck_inputs["FA"], protocol, baseline)
    read_pilot = any(row["status"] == "READ" for row in outcomes.values())
    checkpoint("STAGE2", status="READ" if read_pilot else "MISS",
               outcomes={arm: row["status"] for arm, row in outcomes.items()},
               evaluator_only_membership=pilot["evaluator_only_membership"],
               cumulative_cpu_seconds=baseline + cpu())
    begin("STAGE3")
    summary = {}
    if read_pilot:
        configure()
        for tag in MAIN:
            if not fit(ARM_CPU, baseline):
                summary[tag] = dict(status="SKIPPED_BUDGET", qualification="Full solver allowance did not fit")
                continue
            begin(f"{tag}_MENUS")
            arm = protocol["data"][tag]
            deck = deck_inputs[tag.split("-")[0]] if tag != "shuffle-480" else None
            menu, source = main_menus(tag, arm, baseline)
            if not menu:
                summary[tag] = dict(status="SKIPPED_BUDGET", qualification=source)
                continue
            options = domains(tag, exposure.load(arm["packet"]), exposure.load(arm["mask"])["mask"], menu)
            checkpoint(f"{tag}_MENUS", status="READY", menu_source=source,
                       proposal_cpu_seconds=menu["cpu_seconds"], domains=options,
                       selected_index=menu["selection"]["index"],
                       proposals=[row["proposal"] for row in menu["rows"]])
            attempts = test_deck(tag, arm["packet"], options, deck, protocol, baseline)
            summary[tag] = dict(arms={name: row["status"] for name, row in attempts.items()},
                                solver_cpu_seconds=sum(row["cpu_seconds"] for row in attempts.values()),
                                proposal_cpu_seconds=menu["cpu_seconds"])
    else:
        summary = {tag: dict(status="NOT_RUN", qualification="Pilot did not read") for tag in MAIN}
    checkpoint("STAGE3", status="COMPLETE" if read_pilot else "GATED_BY_PILOT",
               outcomes=summary, cumulative_cpu_seconds=baseline + cpu())


def main():
    action = sys.argv[1]
    if action == "worker":
        ties.WORK = WORK
        ties.worker(*sys.argv[2:])
        return
    environment(WORK / "tmp")
    if action == "prepare":
        setup()
    elif action == "resume-proposals":
        configure()
        prepare_fa()
    elif action == "freeze":
        # Reassemble the persisted starts under the final menu order, without rerunning them.
        if "prepared_cpu_seconds" not in read(receipt("FA_MENUS")):
            prepared = read(receipt("FA_MENUS"))
            prepared["prepared_cpu_seconds"] = prepared["invocation_cpu_seconds"]
            write(receipt("FA_MENUS"), prepared)
        configure()
        prepare_fa()
        freeze()
    elif action == "run":
        run()
    else:
        raise ValueError(action)


if __name__ == "__main__":
    main()
