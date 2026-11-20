"""Reserve, seal and evaluate the conditional seven-eighteenths practice panel."""
from pathlib import Path
import secrets
import shutil
import sys

import k718_1520_run as experiment
from lb1394_common import LENGTHS, READERS, awake, utc
from sc1409_replay_io import pin, read, verify, write

generator = experiment.generator
previous = experiment.previous
run = experiment.run
watch = experiment.watch
OUT = experiment.OUT
WORK = experiment.WORK
FRESH_WORK = WORK / "fresh_run"
PLAN = OUT / "FRESH_PLAN.json"
CATALOG = OUT / "SOURCE_RESERVATION.json"
PACKETS = OUT / "FRESH_PACKETS.json"
VAULT = WORK / "answers" / "fresh_vault"
CANDIDATES = WORK / "fresh_candidates.json"
WRAPPER = Path(__file__).relative_to(Path.cwd())
DIRECT_HISTORY = (
    experiment.BASE / "SOURCE_RESERVATION.json",
    Path("results/copyrung_1413_20261118/PROTOCOL.json"),
    Path("results/freshgate38_1438_20261118/FRESH_CHOICE.json"),
    Path("results/bank2_1358_20261117/FRESH_SOURCE_SELECTION.json"),
    Path("results/rowgate_1351_20261117/SOURCES.json"),
)


def setup():
    experiment.setup()
    previous.WORK = FRESH_WORK
    previous.SOLVER = (FRESH_WORK / "fresh_solver").resolve()
    previous.PLAN, previous.PACKETS = PLAN, PACKETS
    previous.start = lambda: dict(read(OUT / "START.json"), stage2_seconds=1800)
    generator.SECRETS = VAULT / "seeds.json"
    previous.setup_run()
    assert read(OUT / "STAGE2.json")["status"] == "PASS"


def reserve_books():
    import pf1474_panel as sources
    from fg1389_sources import descriptors, evidence_record

    sources.PANEL = WORK / "fresh_books"
    inherited = [evidence_record(row) for path in DIRECT_HISTORY for row in descriptors(read(path))]
    assert inherited
    candidates = read(CANDIDATES)["books"]
    selected = []
    rejected = []
    for label in generator.PLANTS:
        language = label[6:8]
        for candidate in candidates:
            if candidate["language"] != language or candidate["id"] in {
                    book["id"] for book in selected + rejected}:
                continue
            try:
                book = sources.fetch(dict(candidate, case=label))
                evidence = evidence_record(book)
                assert not any(sources.aliases(evidence, row) for row in inherited), "Prior source alias"
                audit = sources.audit([*selected, book])
            except (AssertionError, RuntimeError) as exc:
                rejected.append(dict(id=candidate["id"], error=str(exc)))
                continue
            selected.append(book)
            break
        else:
            raise RuntimeError(f"No unused public book for {label}: {rejected}")
    return selected, dict(audit, direct_source_receipts=[pin(path) for path in DIRECT_HISTORY],
                          direct_source_records=len(inherited), rejected=rejected)


def prepare():
    assert not PLAN.exists() and not PACKETS.exists() and not VAULT.exists()
    watch.checkpoint("STAGE3_START", status="RESERVING", known=sum(experiment.PREFIXES))
    books, audit = reserve_books()
    run.environment()  # Historical source modules set their own environment upon import.
    protocol = read(generator.SAMPLER)
    for item in protocol["source_model_pins"]:
        verify(item)
    framing = dict(protocol["framing"], known_prefixes=list(experiment.PREFIXES),
                   known_characters=sum(experiment.PREFIXES))
    seeds = {tag: dict(source_seed=secrets.randbits(80), key_seed=secrets.randbits(80))
             for tag in generator.PLANTS}
    seeds[generator.NULL] = secrets.randbits(80)
    VAULT.mkdir(mode=0o700)
    write(generator.SECRETS, seeds)
    generator.SECRETS.chmod(0o600)
    write(CATALOG, dict(books=books, alias_audit=audit))
    watch.checkpoint("FRESH_PLAN", status="FROZEN", freeze=pin(experiment.BASE / "FREEZE.json"),
                     generator=pin(generator.SAMPLER), framing=framing, readers=READERS,
                     alias_audit=pin(CATALOG), source_reservation=pin(CATALOG),
                     cases=dict(zip(generator.PLANTS, books, strict=True)), seeds_sha256=generator.digest(seeds),
                     null_parent=generator.PLANTS[0], frozen_diff=experiment.FROZEN_DIFF,
                     rule=dict(minimum=1007, minimum_passes=3, messages=9,
                               seconds_per_engine=experiment.CAP, texts_per_engine=run.TEXT_CAP))
    run.publish([WRAPPER, CATALOG, PLAN, OUT / "STAGE3_START.json", OUT / "STAGE2.json"],
                "Freeze step 1520 fresh Noita sources and blind seed commitment")


def seal():
    run.published(PLAN)
    plan = read(PLAN)
    packets, keys, _, attempts = generator.generate(plan)
    parent, null = (packets[tag] for tag in (plan["null_parent"], generator.NULL))
    assert parent["crib"] == null["crib"]
    for packet in packets.values():
        assert (packet["n"], packet["a"], tuple(packet["readers"])) == (29, 27, READERS)
        assert tuple(map(len, packet["ciphertext"])) == tuple(map(len, packet["crib"])) == LENGTHS
        assert tuple(row.index(None) for row in packet["crib"]) == experiment.PREFIXES
        assert all(a != b for row in packet["ciphertext"] for a, b in zip(row, row[1:]))
    for a, b, k in zip(parent["ciphertext"], null["ciphertext"], experiment.PREFIXES, strict=True):
        assert a[:k] == b[:k] and a[k:] != b[k:] and sorted(a[k:]) == sorted(b[k:])
    watch.checkpoint("FRESH_PACKETS", status="SEALED", plan=pin(PLAN), cases=packets,
                     answer_sha256={tag: generator.digest(key) for tag, key in keys.items()}, null_attempts=attempts)
    run.environment()
    run.publish([PACKETS], "Seal the step 1520 seven-eighteenths Noita practice packets")


def solve():
    run.published(PACKETS)
    control = read(experiment.BASE / "CONTROL_INPUTS.json")
    status = previous.stage1(control, WORK / "root_export")
    if status != "SEALED":
        watch.checkpoint("STAGE3", status="PARTIAL", blocker=read(OUT / "FRESH_SEAL.json")["blocker"])


def grade():
    receipt = OUT / "FRESH_GRADE.json"
    if not receipt.exists():
        previous.stage2()  # It checks the remote output seal before opening evaluator inputs.
    result = read(receipt)
    misses = {}
    for tag in generator.PLANTS:
        row = result["cases"][tag]
        if not row["passed"]:
            best = max((arm["best_correct"] for arm in row["arms"].values()
                        if arm["best_correct"] is not None), default=0)
            misses[tag] = "selection" if best >= 1007 else "search"
    watch.checkpoint("STAGE3", status=result["status"], grade=pin(receipt), misses=misses,
                     c1_passes=result["c1_passes"], null_silent=result["null_silent"])


def run_or_handoff():
    available = previous.remaining()
    if available >= 6000:
        solve()
        if read(OUT / "FRESH_SEAL.json")["status"] == "SEALED":
            grade()
        return
    run.published(PACKETS)
    watch.checkpoint("STAGE3", status="SEALED_HANDOFF", fresh_solver_children=0,
                     entry_remaining_seconds=available, minimum_fresh_seconds=6000, seal=pin(PACKETS))
    handoff = OUT / "FRESH_HANDOFF.md"
    handoff.write_text(
        "# Sealed 7/18 practice panel\n\n"
        "Run from the same checkout with the original vault and pinned public source bodies. "
        "The command starts a fresh four-hour awake clock, publishes both engines and C1, "
        "then opens the vault to grade a full panel.\n\n"
        "```sh\n~/eyeloop/venv/bin/python -B scripts/k718_1520_fresh.py handoff\n```\n"
    )
    run.publish([OUT / "STAGE3.json", handoff], "Hand off the sealed step 1520 Noita practice panel")


def handoff():
    assert read(OUT / "STAGE3.json")["status"] == "SEALED_HANDOFF"
    anchor = OUT / "HANDOFF_START.json"
    assert not anchor.exists()
    write(anchor, dict(utc=utc(), awake_clock=awake(), stage2_seconds=1800, hard_seconds=14400,
                       free_bytes=shutil.disk_usage(WORK).free))
    previous.start = lambda: read(anchor)
    watch.started = lambda: previous.start()["awake_clock"]
    watch.checkpoint("FRESH_HANDOFF_RESUMED", status="RUNNING")
    run.publish([anchor, OUT / "FRESH_HANDOFF_RESUMED.json"], "Start the sealed step 1520 practice handoff")
    solve()
    if read(OUT / "FRESH_SEAL.json")["status"] == "SEALED":
        grade()
    paths = [OUT / "STAGE3.json"]
    if (OUT / "FRESH_GRADE.json").is_file():
        paths += [OUT / "FRESH_GRADE_START.json", OUT / "FRESH_GRADE.json"]
    run.publish(paths, "Report the sealed step 1520 practice handoff")


if __name__ == "__main__":
    action, = sys.argv[1:]
    setup()
    if action == "handoff":
        with previous.deadline(14400 - 15):
            handoff()
    else:
        with previous.deadline(previous.remaining() - 15):
            {"prepare": prepare, "seal": seal, "run": run_or_handoff, "grade": grade}[action]()
