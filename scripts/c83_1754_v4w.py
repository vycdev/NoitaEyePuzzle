"""Run the frozen v4w schedule on the conditional opened 540-letter plant."""

from hashlib import sha256
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from c83_1754_runtime import BIN, GIB, WORK, checkpoint, deadline, run_worker, sync_write
from ft1578_runtime import ROOT, awake, pin, read, verify

V4W = WORK / "v4w"
ASSETS = V4W / "assets"
FROZEN = Path("results/sealed83_840_1739_20261124/V4W_FREEZE.json")
ASSET_FREEZE = Path("results/sealedhidden83_1723_20261124/FREEZE.json")
ASSET_ARCHIVE = Path("generated/shuffleproof43_1710/sp1710_assets")


def prepare():
    ASSETS.mkdir(parents=True, exist_ok=True)
    freeze = read(FROZEN)
    origin = subprocess.check_output(["git", "show", f"0bcc8255c:{FROZEN}"])
    assert FROZEN.read_bytes() == origin
    for row in freeze["code"]:
        verify(row)
    for name in ("rank.dylib", "deadline.dylib", "sp1710_root.dylib"):
        spec = read(ASSET_FREEZE)["assets"][name]
        verify(spec, ASSET_ARCHIVE / name)
        shutil.copyfile(ASSET_ARCHIVE / name, ASSETS / name)
        verify(spec, ASSETS / name)
    sources = [Path("scripts/fp1737_kernels.cpp"), Path("scripts/fp1737_rank.cpp")]
    kernels = V4W / "kernels.dylib"
    subprocess.run(["clang++", "-std=c++20", "-O3", "-ffp-contract=off", "-Wall", "-Wextra", "-Werror",
                    "-dynamiclib", *map(str, sources), "-framework", "Accelerate",
                    f"-Wl,-install_name,{kernels}", "-o", str(kernels)], check=True, timeout=45)
    return dict(freeze=pin(FROZEN), sources=list(map(pin, sources)), kernels=pin(kernels),
                assets=[pin(ASSETS / name) for name in ("rank.dylib", "deadline.dylib", "sp1710_root.dylib")])


def source():
    from hp1668_sources import norm, normalized_body

    receipts = [
        "results/jointpair_1746_20261124/OPENED_INPUTS.json",
        "results/jointpair_1746_20261124/SEALED_PROTOCOL.json",
        "results/copyladder_1751_20261125/STAGE2_START.json",
        "results/fastprop83_1737_20261124/OPENED_RULE.json",
        "results/bracket83_1749_20261125/BRACKET_PROTOCOL.json",
        str(FROZEN),
        "generated/hidden57_1712/opened-evaluator/sources.json",
        "generated/hidden57_1712/sealed-evaluator/sources.json",
        "generated/rename57_1718/sealed-evaluator/sources.json",
    ]
    prior = " ".join(Path(p).read_text() for p in receipts)
    for number in (74792, 74786, 74785, 74790, 74788, 74789, 74781, 74783, 74793):
        path = Path(f"generated/eg1279/books/PG{number}.txt")
        if not path.exists():
            continue
        raw = path.read_text(encoding="utf-8-sig")
        title = re.search(r"^Title:[ \t]*(.+)$", raw, re.M)[1].strip()
        start = re.search(r"^\*\*\*\s*START OF [^\n]+", raw, re.M).end()
        end = re.search(r"^\*\*\*\s*END OF [^\n]+", raw, re.M).start()
        body = raw[start:end]
        normalized = normalized_body(body)
        fingerprints = {pin(path)["sha256"], sha256(body.encode()).hexdigest(),
                        sha256(normalized.encode()).hexdigest()}
        if (len(normalized) < 25000 or str(number) in prior or norm(title) in norm(prior)
                or any(digest in prior for digest in fingerprints)):
            continue
        destination = V4W / f"pg{number}.body.txt"
        destination.write_text(body, encoding="utf-8")
        return dict(id=f"PG:{number}", title=title, body=pin(destination),
                    normalized_body_sha256=sha256(normalized.encode()).hexdigest(),
                    raw=pin(path), compared_receipts=list(map(pin, map(Path, receipts))))
    raise ValueError("No local public English book passed the earlier-panel title and body-hash checks")


def work(mode, *args):
    if mode == "v4w-proposal":
        import fp1737_native
        import he1699_engine
        import ji1728_continue
        import ji1728_joint
        import ms1705_worker
        from s83_1739_work import install_work
        from sh1723_run import SCHEDULE
        from wt1713_worker import proposal

        packet, root, output = map(Path, args[:3])
        index = int(args[3])
        ms1705_worker.ASSETS = he1699_engine.ASSETS = ASSETS.resolve()
        ji1728_continue.ARCHIVE = V4W.resolve()
        fp1737_native.WORK = V4W.resolve()
        fp1737_native.install()
        install_work()
        if index < 16:
            proposal(packet, root, SCHEDULE, output, index)
        elif index < 18:
            ji1728_joint.run(packet, root, output, ji1728_joint.STARTS[index - 16],
                             float("inf"), ASSETS.resolve() / "rank.dylib")
        else:
            ji1728_continue.run(packet, root, *map(Path, args[4:]), output)
    elif mode == "v4w-reader":
        import hl1720_read
        from sh1723_read_compat import install
        from sp1710_run import make_first

        phase, *paths, end = args
        packet, root, proposal, soft, output = map(Path, paths)
        hl1720_read.ASSETS = ASSETS.resolve()
        first = Path("-")
        if phase.startswith("repair"):
            install()
            first = make_first(read(proposal), soft, output.with_suffix(".first.json"))
        invoked = awake()
        hl1720_read.dispatch(phase, packet, root, proposal, soft, first, output,
                             str(invoked), str(float(end) - invoked), str(os.getppid()))
    else:
        raise ValueError(mode)


def stage3(reduced):
    from c83_1754_packets import plant_case, roots
    from c83_1754_run import joint
    from ji1728_run import choose, proposal_row
    from nj1606_common import grade
    from s83_1739_calibrate import check_work
    from s83_1739_work import proposal_inputs
    from sh1723_run import PHASE_CAPS, READ_CPU, SCHEDULE

    end = deadline()
    checkpoint("STAGE3_START", status="RUNNING", end_awake=end, supplied_letters=540, workers=1)
    assets = prepare()
    book = source()
    paths, draw = plant_case("en-540", book)
    files = dict(zip(("packet", "root", "answer"), map(str, paths), strict=True))
    checkpoint("STAGE3_INPUT", status="PASS", assets=assets, book=book, draw=draw,
               root=roots(paths, planted=True))
    packet, root = proposal_inputs(paths[:2], V4W / "en540.prefix.packet.json")
    order = read(FROZEN)["start_order"]
    schedule = read(SCHEDULE)["starts"]
    rows = []
    for index in order:
        deadline()
        output = V4W / f"start-{index:02}.json"
        base = ()
        if index == 18:
            prior = next(row for row in rows if row["index"] == 17)
            base = (prior["proposal"]["path"], prior["soft"]["path"])
        timing = run_worker(output.stem, ("v4w-proposal", packet, root, output, index, *base), 1800, end)
        row = proposal_row(packet, output, index, timing)
        rows.append(row)
        checkpoint("STAGE3_PROPOSALS", status=timing["status"], starts=rows)
        if timing["status"] != "FINISHED":
            return checkpoint("STAGE3", status=timing["status"], proposals_finished=len(rows) - 1)
        # Work counts are frozen. The guard leaves a safety ceiling well above a single start.
        check_work(row | {"timing": timing | {"cap_cpu_seconds": None}}, schedule)
    selected = choose(rows)
    proposal = selected["proposal"]["path"]
    soft = selected["soft"]["path"]
    files["proposal"] = proposal
    proposal_cpu = sum(row["timing"]["cpu_seconds"] for row in rows)
    trials, witness, scored = [], None, None
    for phase, limit in PHASE_CAPS:
        deadline()
        cap = min(limit, READ_CPU - sum(row["timing"]["cpu_seconds"] for row in trials))
        if cap <= 0.05:
            break
        output = V4W / f"reader-{phase}.json"
        horizon = min(end, awake() + 2 * cap)
        memory = (9 * GIB // 2) if phase == "engine" else (5 * GIB)
        timing = run_worker(output.stem, ("v4w-reader", phase, paths[0], root, proposal, soft, output, horizon),
                            cap, end, memory=memory)
        data = read(output) or {}
        status = data.get("status") if timing["status"] == "FINISHED" else timing["status"]
        trials.append(dict(phase=phase, status=status, timing=timing,
                           output=pin(output) if output.exists() else None))
        checkpoint("STAGE3_BASELINE_PROGRESS", status=status, trials=trials, selected=selected)
        if status in {"LEGAL_KEY", "REPLAY"}:
            key = data["key"] if status == "LEGAL_KEY" else data["certificate"]["witness"]
            path = V4W / "witness.json"
            sync_write(path, key)
            witness = pin(path)
            grade_all = grade(read(paths[0]), read(paths[2])["key"], key, "L1249")
            scored = {k: grade_all[k] for k in ("correct", "total", "messages", "residuals", "ciphertext_equivalent")}
            break
        if status in {"PROVED_KEYLESS", "BASE_ROOT_UNSAT", "UNSAT"}:
            break
        if phase == "v2" and status in {"IMPROVED", "UNCHANGED"}:
            proposal = output.with_suffix(".proposal.json")
    baseline = dict(selected=selected, trials=trials, witness=witness, grade=scored,
                    proposal_cpu_seconds=proposal_cpu,
                    read_cpu_seconds=sum(row["timing"]["cpu_seconds"] for row in trials))
    checkpoint("STAGE3_BASELINE", status="COMPLETE", **baseline)
    result = joint("en540-windows", files, True, reduce_links=reduced)
    return checkpoint("STAGE3", status="COMPLETE", v4w=baseline, joint=result)
