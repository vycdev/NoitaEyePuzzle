"""Run the pinned W4 puzzle reader on opened synthetic decks."""

from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
from shutil import copy2
from stat import S_IMODE
from subprocess import check_output
import sys
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write

WORK = ROOT / "generated/siteprop_1862"
OUT = ROOT / "results/siteprop_1862_20261126"
ARCHIVE = ROOT / "results/sitesw4_1853_20261126"
PANEL = ROOT / "results/sealw4na2_1791_20261125"
FREEZE = ROOT / "results/w4repair_1784_20261125/FREEZE.json"
LANE1 = ROOT.parent / "NoitaEyePuzzle"
CASES = ("pilot-en", "pilot-fi")
TOTAL_CPU = 3000
EXACT_CPU = 2400
VERSION = "sp1862-v1 / wr1784@5abe84da8"


def git(*args):
    return check_output(["git", *args], cwd=ROOT, timeout=60)


def from_commit(path, commit):
    assert path.read_bytes() == git("show", f"{commit}:{path.relative_to(ROOT)}"), path
    return pin(path)


def remaining():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"] - awake()


def checkpoint(stage, **data):
    start = read(OUT / "START.json")
    result = dict(utc=utc(), awake_seconds=round(awake() - start["start_awake"], 3),
                  remaining_awake_seconds=round(remaining(), 3), **data)
    write(OUT / f"{stage}.json", result)
    print(stage, data.get("status"), result["awake_seconds"], flush=True)
    return result


def begin(stage, **data):
    assert remaining() > 240
    checkpoint(f"{stage}_START", status="RUNNING", **data)


def configure():
    import wr1784_rule as rule
    import wr1784_run as runner
    import wr1784_runtime as runtime

    for folder in ("assets", "inputs", "solve", "logs", "sp1862_tmp"):
        (WORK / folder).mkdir(parents=True, exist_ok=True)
    for module in (runner, runtime, rule):
        module.WORK, module.OUT = WORK, OUT
    runtime.ASSETS = rule.ASSETS = WORK / "assets"
    runtime.SOUND_ROOT = rule.SOUND_ROOT = rule.ASSETS / "sound-root.dylib"
    runtime.remaining = runner.remaining = remaining
    runtime.checkpoint = runner.checkpoint = checkpoint
    runtime.setup()
    environment(WORK / "sp1862_tmp")
    command = runtime.stock.frozen.command

    def local_worker(phase, cap, *args):
        argv = command(phase, cap, *args)
        entry = argv.index(str(ROOT / "scripts/wr1784_worker.py"))
        argv[entry:entry + 1] = [str(Path(__file__).resolve()), "worker"]
        return argv

    runtime.stock.frozen.command = local_worker
    assert tuple(runtime.STARTS) == runner.STARTS == tuple(read(FREEZE)["start_order"])
    return runner, runtime


def worker(*args):
    import wr1784_rule as rule
    import wr1784_worker

    rule.WORK = WORK
    rule.ASSETS = WORK / "assets"
    rule.SOUND_ROOT = rule.ASSETS / "sound-root.dylib"
    wr1784_worker.main(*args)


def opened(label):
    case = read(ARCHIVE / "STAGE2_SEALED.json")["cases"][label]
    packet, answer = case["decision"]["packet"], case["answer"]
    verify(packet)
    path = ROOT / answer["path"]
    assert S_IMODE(path.stat().st_mode) == 0
    path.chmod(0o400)
    try:
        verify(answer)
        key = read(path)
    finally:
        path.chmod(0)
    guesses = case["decision"]["guesses"]
    anchor = case["decision"]["anchor"]
    data = read(ROOT / packet["path"])
    assert data["crib"] == key["plaintext"]
    assert sum(map(len, data["crib"])) == 1027 and len(data["crib"]) == 9
    counts = Counter(x for body in data["crib"] for x in body)
    assert anchor == min(counts, key=lambda x: (-counts[x], x))
    assert len(guesses) == 3 and all(g["sites"][anchor] == 0 for g in guesses)
    return data, key, dict(packet=packet, answer=answer, anchor=anchor, used_letters=len(counts),
                          proposal_count=len(guesses),
                          proposal_sha256=sha256(json.dumps(guesses, sort_keys=True,
                                                           separators=(",", ":")).encode()).hexdigest())


def ledger():
    records = (
        "JOINTLAYOUT_20261125", "FREESITE_20261125", "FREESITE2_20261126",
        "FREESITE3_20261126", "FREESITE4_20261126", "FREESITE5_20261126",
        "FREESITE6_20261126", "FREESITE7_20261126", "FREESITE8_20261126",
        "FREESITE9_20261126", "RETREFUTE_20261126", "SITESW4_20261126", "SITEFIX_20261126",
    )
    paths = [ROOT / "notes" / f"{name}.md" for name in records]
    paths.extend(ROOT / name for name in (
        "notes/IDEAS.md", "data/research-map.json", "notes/pending/step1853_IDEAS_ROWS.md",
        "notes/pending/step1858_IDEAS_ROWS.md", "scripts/jl1778_outer.py",
        "scripts/jl1778_signal.py",
    ))
    return dict(files=[pin(path) for path in paths], duplicate=False,
                findings=dict(jointlayout_1778="Ranked W4 sites with survival-weighted returns. "
                              "Measured whole-proposal misses after seeded layout perturbations. "
                              "The proposal's move-fit statistic did not score its site search.",
                              freesite_1795_1830="L1249 site menus and joint move/site releases.",
                              retrefute_1849="L1249 return-based SAT branch refutations.",
                              sitesw4_1853="Three layout hints from the 1778 ranker, then free-site SAT.",
                              sitefix_1858="Exact W4 one-site assumption probes and core checks."))


def assets(runtime):
    build = read(PANEL / "BUILD.json")
    old_build = ROOT / build["source"]["path"]
    verify(build["source"])
    old_specs = read(old_build)["files"]
    specs = {Path(s["path"]).name: s for s in build["files"]}
    assert set(specs) == set(old_specs)
    for name, spec in specs.items():
        assert old_specs[name]["rebuilt"]["sha256"] == spec["sha256"]
    predecessor = read(ROOT / "results/layoutw4_1780_20261125/PINS.json")
    required = list(predecessor["inherited_assets"].values()) + [predecessor["adapted_root"]["source"]]
    missing = [spec["path"] for spec in required if not (ROOT / spec["path"]).is_file()]
    rebuilt = False
    if not missing:
        runtime.build()
        runtime.extend_launcher()
        try:
            for name, spec in specs.items():
                verify(spec, WORK / "assets" / name)
            rebuilt = True
        except ValueError:
            missing = ["local rebuild differs from pinned binary bytes"]
    kept = {}
    for name, spec in specs.items():
        target = WORK / "assets" / name
        if not rebuilt:
            source = LANE1 / spec["path"]
            verify(spec, source)
            copy2(source, target)
        kept[name] = verify(spec, target)
    return dict(rebuilt=rebuilt, local_rebuild_dependencies_unavailable=missing,
                archive_location=str(LANE1) if not rebuilt else None, files=kept)


def stage0(runtime):
    from lw1780_layout import audit, physical

    begin("STAGE0")
    overlap = ledger()
    assert not overlap["duplicate"]
    freeze = read(FREEZE)
    pins = read(PANEL / "PINS.json")
    verify(pins["freeze"], FREEZE)
    relevant = {s["path"]: s for s in freeze["code"] + freeze["inherited_code"]}
    assert len(relevant) == pins["code_count"] == 119
    for name, spec in relevant.items():
        verify(spec)
        from_commit(ROOT / name, "5abe84da8")
    additional = {
        "32cbd6d22": ("results/sealw4na2_1791_20261125/BUILD.json",
                      "results/sealw4na2_1791_20261125/PINS.json"),
        "6aa980583": ("scripts/sw1791_floor.py",),
        "940aaad91": ("scripts/sw1791_panel.py", "scripts/sw1791_oracle.py"),
        "b701f3369": ("scripts/na1790_panel.py",),
        "f3906be62": ("scripts/sf1858_reader.py",
                      "results/sitefix_1858_20261126/STAGE1_SETTINGS.json"),
        "9d463fe98": ("scripts/sf1858_run.py",),
        "bc6db2937": ("results/sitesw4_1853_20261126/STAGE2_SEALED.json",),
    }
    versions = {rev: dict(commit=git("rev-parse", rev).decode().strip(),
                          files=[from_commit(ROOT / name, rev) for name in files])
                for rev, files in additional.items()}
    host = assets(runtime)
    bridge = ROOT / "generated/sitesw4_1853/deadline.dylib"
    expected = next(s for s in read(ARCHIVE / "RETENTION.json")["files"] if ROOT / s["path"] == bridge)
    verify(expected)
    packet, key, archive = opened(CASES[0])
    packet.update(sites=key["sites"], lm="-", source_model="-")
    known = physical(packet, key, frozen_law=False)
    known_path = WORK / "inputs/sp1862_known.packet.json"
    write(known_path, packet)
    root, timing = runtime.export_root("sp1862_known", known_path)
    known.update(root_audit=audit(known_path, key, read(root)), root=pin(root), timing=timing)
    assert all(known[k] for k in ("forward", "reverse", "decoded")) and known["letters"] == 1027
    archive_other = opened(CASES[1])[2]
    checkpoint("STAGE0", status="PASS", ledger=overlap, code_pins=list(relevant.values()),
               freeze=from_commit(FREEZE, "5abe84da8"), freeze_commit=git("rev-parse", "5abe84da8").decode().strip(),
               versions=versions, assets=host, deadline=expected,
               decks=dict(zip(CASES, (archive, archive_other), strict=True)), known_key=known)


def stage1(runner, runtime):
    from lw1780_layout import check_packet
    from s83_1739_work import proposal_inputs, proposal_signature
    from sw1853_reader import certify

    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    begin("STAGE1", version=VERSION, starts=list(runner.STARTS), known_letters=1027,
          internal_reader_cpu_seconds=EXACT_CPU, whole_deck_cpu_seconds=TOTAL_CPU,
          budget_policy="Charge root, proposals and exact read to the 3000 CPU-second outer limit. "
                        "Keep the internal 2400 CPU-second exact-reader settings and stop earlier "
                        "if required by the whole-deck ceiling.")
    inputs, tally, cases = {}, {}, {}
    for label in CASES:
        tag = f"sp1862_{label}"
        packet, planted, _ = opened(label)
        packet.update(sites=planted["sites"], lm="-", source_model="-")
        check_packet(packet, 83)
        path = WORK / "inputs" / f"{tag}.packet.json"
        write(path, packet)
        root, timing = runtime.export_root(tag, path)
        prefix, _ = proposal_inputs((path, root), WORK / "inputs" / f"{tag}.prefix.json")
        inputs[tag] = dict(packet=pin(path), domains=pin(root), prefix=pin(prefix),
                           root_timing=timing, signature=proposal_signature((prefix, root)))
    checkpoint("STAGE1_INPUTS", status="VERIFIED", inputs=inputs)
    rows = runner.proposals(inputs, tags=tuple(inputs), state_name="sp1862_stage1_proposals")
    for tag, starts in rows.items():
        assert len(starts) == 19
        root_cpu = inputs[tag]["root_timing"]["cpu_seconds"]
        proposal_cpu = sum(row["timing"]["cpu_seconds"] for row in starts.values())
        tally[tag] = dict(root_cpu_seconds=root_cpu, proposal_cpu_seconds=proposal_cpu,
                          proposal_starts=len(starts),
                          proposal_scores=[{k: row[k] for k in ("index", "hits", "loss")}
                                           for row in starts.values()])
    checkpoint("STAGE1_PROPOSALS", status="COMPLETE", cases=tally,
               state=pin(WORK / "solve/sp1862_stage1_proposals.json"))

    def launch(tag):
        item = inputs[tag]
        packet, root = (ROOT / item[k]["path"] for k in ("packet", "domains"))
        selection = runner.choose(rows[tag].values())
        paths = [ROOT / rows[tag][str(index)]["proposal"]["path"] for index in runner.STARTS]
        balance = TOTAL_CPU - sum(tally[tag][k] for k in ("root_cpu_seconds", "proposal_cpu_seconds"))
        assert balance > 0
        native_worker = runner.worker

        def capped_worker(tag, phase, cap, args, *, cpu_ceiling):
            return native_worker(tag, phase, min(cap, balance - runner.CAP_RESERVE), args,
                                 cpu_ceiling=min(cpu_ceiling, balance))

        with patch.object(runner, "worker", capped_worker):
            return (*runner.reader_job(tag, packet, root, selection, paths, EXACT_CPU), packet, selection,
                    balance)

    def collect(tag, job, args, timing):
        output, packet, selection, balance = args
        result = runner.result(job, output, timing, packet)
        label = tag.removeprefix("sp1862_")
        planted_data, planted_key, _ = opened(label)
        exact = None
        if result["witness"]:
            key = read(ROOT / result["witness"]["path"])
            exact = certify(planted_data, key | {"sites": planted_key["sites"]})
        costs = tally[tag]
        total = sum(costs[k] for k in ("root_cpu_seconds", "proposal_cpu_seconds")) + result["reader_cpu_seconds"]
        cases[label] = checkpoint(f"STAGE1_{label}", **result, **costs, selection=selection,
                                  total_cpu_seconds=total, reader_outer_cpu_seconds=balance,
                                  exact_nine_message_replay=exact,
                                  qualifies=bool(exact and total <= TOTAL_CPU))

    runner.collect_parallel(tuple(inputs), launch, collect)
    qualified = sum(c["qualifies"] for c in cases.values())
    checkpoint("STAGE1", status="PASS" if qualified == 2 else "POWER_STOP",
               qualified=qualified, cases={label: pin(OUT / f"STAGE1_{label}.json") for label in cases})


if __name__ == "__main__":
    if sys.argv[1] == "worker":
        worker(*sys.argv[2:])
    else:
        environment(WORK / "sp1862_tmp")
        runner, runtime = configure()
        if sys.argv[1] in ("stage0", "stage01"):
            stage0(runtime)
        if sys.argv[1] in ("stage1", "stage01"):
            stage1(runner, runtime)
