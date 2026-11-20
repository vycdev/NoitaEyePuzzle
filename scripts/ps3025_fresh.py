"""Seal fresh 30-card puzzle packets and run the frozen pipeline on admission."""
from pathlib import Path
from random import Random
import secrets
import shutil
import sys

import hy1497_run as hybrid
import hy1497_watch as watch
import hy3025_fresh as sampler
import hy3025_run as search
import pin1503_run as pinned
from hy1497_io import pin, read, verify, write
from hy1497_packets import replay
from hy3025b_run import original_freeze, run_searches
from pin1503_select import decide, enumerate_pool
import pf1474_select as c1
from ps3025_common import INPUTS, OUT, WORK, checkpoint, remaining, setup, stage
from ps3025_run import grade_views, load_pools, pins_for

PLAN = OUT / "FRESH_PLAN.json"
PACKETS = OUT / "FRESH_PACKETS.json"
SOURCE = OUT / "SOURCE_RESERVATION.json"
VAULT = WORK / "answers" / "fresh_seeds.json"
SOLVER = (WORK / "fresh_solver").resolve()
PREVIOUS = Path("results/hybrid30_25_1509_20261120/FREEZE.json")
MIN_ENTRY = 9000
ARMS = ("H59", "H14")
COMMAND = "~/eyeloop/venv/bin/python -B scripts/ps3025_fresh.py handoff"


def root_batch(jobs):
    timing = hybrid.batch(jobs)
    # This pinned exporter also writes native search sidecars in root mode.
    # Archive them outside the solver directory before checking its manifest.
    archive = WORK / "root_export_sidecars"
    archive.mkdir(exist_ok=True)
    for job in jobs:
        tag = job.name.removeprefix("root_")
        for suffix in ("root.json", "observation.json", "texts.jsonl", "expansions.jsonl"):
            path = SOLVER / "inputs" / f"{tag}.root.json.{suffix}"
            path.rename(archive / path.name)
    return timing


def configure():
    setup()
    sampler.WORK, sampler.OUT, sampler.SEEDS, sampler.SOLVER = WORK, OUT, VAULT, SOLVER
    sampler.batch, sampler.checkpoint = root_batch, checkpoint
    sampler.read = lambda path: read(PREVIOUS if Path(path) == OUT / "FREEZE.json" else path)
    search.WORK = WORK


def publish(paths, message):
    hybrid.publish([Path("scripts/ps3025_fresh.py"), *paths], message)
    for path in paths:
        hybrid.published(path)


def admit():
    hybrid.published(OUT / "STAGE2.json")
    assert read(OUT / "STAGE2.json")["status"] == "PASS"
    original_freeze()


def permute(plan):
    packets, keys, offsets, attempts = sampler.generate(plan)
    tags = sorted(packets)
    Random(read(VAULT)["order"]).shuffle(tags)
    def label(i, tag):
        return f"fresh_{'fi' if tag.startswith('fresh_fi') else 'en'}_packet{i + 1}"
    labels = {label(i, tag): tag for i, tag in enumerate(tags)}
    return {name: packets[tag] for name, tag in labels.items()}, dict(
        labels=labels, keys=keys, offsets=offsets, shuffle_attempts=attempts)


def seal():
    admit()
    stage("FRESH", 5 * 60)
    assert not VAULT.exists() and not PACKETS.exists()
    model = read(sampler.SOURCE)
    for source in model["source_model_pins"]:
        verify(source)
    assets = read(OUT / "STAGE0.json")["assets"]
    books, audit = sampler.reserve(assets)
    checkpoint("SOURCE_RESERVATION", status="ALIAS_CHECKED", books=books, audit=audit)
    seeds = {tag: dict(source=secrets.randbits(80), key=secrets.randbits(80)) for tag in sampler.PLANTS}
    seeds[sampler.SHUFFLE], seeds["order"] = secrets.randbits(80), secrets.randbits(80)
    write(VAULT, seeds)
    VAULT.chmod(0o600)
    frozen = read(PREVIOUS)
    plan = checkpoint("FRESH_PLAN", status="FROZEN_BEFORE_GENERATION", books=books,
                      seed_sha256=sampler.commitment(seeds), generator=pin(sampler.SOURCE),
                      source_reservation=pin(SOURCE), development=pin(OUT / "STAGE2.json"),
                      framing=dict(model["framing"], cards=30, readers=frozen["readers"],
                                   known_fraction="2/5", known_prefixes=frozen["prefixes"], known_characters=410),
                      budgets=dict(hybrid_seconds=1200, hybrid_texts=400, pin_seconds=900, pin_texts=2000),
                      gate=dict(minimum_correct=1007, passes=3, exact_messages=9, silent_shuffle=True))
    publish([OUT / "FRESH_START.json", SOURCE, PLAN], "Freeze step 1514 fresh puzzle sources and seeds")
    packets, truth = permute(plan)
    VAULT.chmod(0)
    checkpoint("FRESH_PACKETS", status="SEALED", packets=packets, plan=pin(PLAN),
               packet_sha256={tag: sampler.commitment(packet) for tag, packet in packets.items()},
               evaluator_sha256=sampler.commitment(truth),
               search_order=list(packets), handoff_command=COMMAND)
    publish([PACKETS], "Seal step 1514 fresh puzzle packets")
    if remaining() < MIN_ENTRY:
        checkpoint("STAGE3", status="SEALED_HANDOFF", reason="Fewer than 150 awake minutes after sealing",
                   packets=pin(PACKETS), handoff_command=COMMAND, solver_calls=0)
        publish([OUT / "STAGE3.json"], "Hand off the sealed step 1514 puzzle packets")
    else:
        result = solve()
        checkpoint("STAGE3", status=result["status"], grade=pin(OUT / "FRESH_GRADE.json"),
                   packets=pin(PACKETS), passes=result["passes"])


def solve():
    admit()
    hybrid.published(PACKETS)
    checkpoint("FRESH_RUN_START", status="RUNNING", required_seconds=MIN_ENTRY)
    if watch.remaining() < MIN_ENTRY or shutil.disk_usage(WORK).free < 6 * watch.GIB:
        raise RuntimeError("FRESH_RUN: insufficient awake time or free disk")
    assert VAULT.stat().st_mode & 0o777 == 0
    try:
        with VAULT.open("rb"):
            raise RuntimeError("Evaluator seed vault remained readable")
    except PermissionError:
        pass
    sealed = read(PACKETS)
    control = read(INPUTS)
    binary = control["root_exporter"]
    control["assets"] = read(OUT / "STAGE0.json")["assets"]
    control["root_exporter"] = verify(dict(binary, path="generated/hy3025b_1511/root_export"))
    sampler.ORDER = sealed["search_order"]
    entries = sampler.export(sealed, control)
    engine = Path("scripts/pin1503_engine.py")
    target = SOLVER / engine
    shutil.copyfile(engine, target)
    verify(dict(pin(engine), path=str(target)))
    pairs = {}
    for tag, entry in entries.items():
        pairs[tag] = run_searches("fresh", tag, entry, ARMS, 1200, SOLVER)
        checkpoint("FRESH_" + tag.upper(), status="SEALED", arms=pairs[tag])
    checkpoint("FRESH_HYBRIDS", status="SEALED", cases=pairs)
    pools = load_pools({tag: dict(packet=entry["clause"], pools=pairs[tag])
                        for tag, entry in entries.items()})
    specs = {tag: (entries[tag]["clause"], entries[tag]["root"], pins_for(template.case, arms))
             for tag, (template, arms, _) in pools.items()}
    solves = pinned.pin_solve("fresh_pins", specs, solver_dir=SOLVER)
    decisions = {}
    for tag, (template, arms, _) in pools.items():
        more = enumerate_pool(template, solves[tag])
        decisions[tag] = decide(template, arms, more, WORK / "outputs" / f"fresh_pick_{tag}")
    checkpoint("FRESH_DECISIONS", status="SEALED", cases=decisions, solves=solves)
    publish([OUT / f"{name}.json" for name in ("FRESH_RUN_START", "FRESH_ROOTS", "FRESH_HYBRIDS", "FRESH_DECISIONS")]
            + [OUT / f"FRESH_{tag.upper()}.json" for tag in pairs],
            "Seal fresh step 1514 puzzle pools and picks")

    VAULT.chmod(0o600)
    packets, truth = permute(read(PLAN))
    assert packets == sealed["packets"] and sampler.commitment(truth) == sealed["evaluator_sha256"]
    refs = {}
    null = None
    for label, tag in truth["labels"].items():
        if tag == sampler.SHUFFLE:
            null = label
            continue
        case = pools[label][0].case
        key = truth["keys"][tag]
        refs[label] = replay(case.packet(), key)
        assert refs[label] == c1.verify_key(case, key)
    assert null and len(refs) == 4
    checkpoint("FRESH_REVEAL", status="VERIFIED", labels=truth["labels"], offsets=truth["offsets"],
               shuffle_attempts=truth["shuffle_attempts"], seeds=read(VAULT))
    views = {tag: (template, arms) for tag, (template, arms, _) in pools.items()}
    solves = {tag: dict(timing=None) | spec | {"tag": tag} for tag, spec in solves.items()}
    rows = grade_views(views, solves, decisions, refs)
    complete = all(row["evaluable"] for row in rows.values()) and all(
        arm["evaluable"] for _, _, stats in pools.values() for arm in stats.values())
    passes = sum(row["qualifies"] for row in rows.values())
    silent = not rows[null]["pick"] and rows[null]["readable"] == 0
    result = "PASS" if complete and passes >= 3 and silent else "FAIL" if complete else "INCOMPLETE"
    record = checkpoint("FRESH_GRADE", status=result, passes=passes, shuffle_silent=silent, cases=rows)
    publish([OUT / "FRESH_REVEAL.json", OUT / "FRESH_GRADE.json"], "Record the step 1514 fresh puzzle grade")
    return record


def handoff():
    hybrid.published(OUT / "STAGE3.json")
    assert read(OUT / "STAGE3.json")["status"] == "SEALED_HANDOFF"
    clock = WORK / "handoff_clock.json"
    assert not clock.exists()
    write(clock, dict(awake_clock=watch.awake(), utc=watch.utc(), limit_seconds=12600,
                      free_bytes=shutil.disk_usage(WORK).free))
    # A handoff is a separate authorized run with its own awake-time limit.
    started = read(clock)["awake_clock"]
    watch.started = lambda: started
    watch.remaining = lambda: started + 12600 - watch.awake()
    solve()


if __name__ == "__main__":
    configure()
    action, = sys.argv[1:]
    {"seal": seal, "handoff": handoff}[action]()
