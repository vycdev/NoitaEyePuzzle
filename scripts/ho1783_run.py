"""Hand 1778's proposed reader bank to the frozen supplied-site reader."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, task_info, utc, verify, write
import jl1778_data as old_data
import jl1778_joint as old_layout
import lr1776_data as plants
import lv1779_runtime as adapter
import sh1723_run as reader
from nj1606_common import mask

WORK = ROOT / "generated/handoff_1783"
OUT = ROOT / "results/handoff_1783_20261125"
ASSETS = WORK / "assets"
LAYOUT_REV = "51bafe70a4618709f2ff464e57810b0238d97400"
READER_REV = "d93b1ee69e8f87714cd7f6e62908304a8dbd75d9"
JOINT = ROOT / "results/jointlayout_1778_20261125"
SUPPLIED = ROOT / "results/layoutv4w_1779_20261125"
CUTS = (78, 81, 96, 81, 114, 102, 97, 98, 93)
FI = "fresh-fi-l1249"
STAGE_LIMITS = (1800, 4500, 4500)
ACTIVE = None


def clock():
    return read(OUT / "START.json")


def checkpoint(name, **fields):
    now = awake()
    start = clock()
    row = dict(utc=utc(), awake_seconds=round(now - start["start_awake"], 3),
               remaining_awake_seconds=round(start["start_awake"] + start["hard_awake_seconds"] - now, 3),
               stage_remaining_awake_seconds=round(ACTIVE - now, 3) if ACTIVE is not None else None,
               **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status"), row["awake_seconds"], flush=True)
    return row


def stage(index):
    global ACTIVE
    label = f"STAGE{index}_START"
    previous = read(OUT / f"{label}.json")
    now = awake()
    start = clock()
    if index == 0:
        now = start["start_awake"]
    ACTIVE = min(now + STAGE_LIMITS[index], start["start_awake"] + start["hard_awake_seconds"] - 180)
    if previous:
        ACTIVE = previous["deadline_awake"]
    if awake() >= ACTIVE:
        raise TimeoutError(f"Stage {index} awake limit")
    if not previous:
        checkpoint(label, status="RUNNING", deadline_awake=ACTIVE, free_bytes=free_disk())


def require_time(reserve=0):
    if awake() >= ACTIVE - reserve:
        raise TimeoutError("Stage awake limit")
    free_disk()


def git(*args):
    free_disk()
    return subprocess.check_output(["git", *args], cwd=ROOT)


def frozen_receipt(rev, path):
    relative = str(path.relative_to(ROOT))
    git("merge-base", "--is-ancestor", rev, clock()["origin"])
    blob = git("show", f"{rev}:{relative}")
    assert blob == path.read_bytes(), relative
    return read(path)


def verify_specs(rev, specs):
    for spec in specs:
        data = git("show", f"{rev}:{spec['path']}")
        assert (len(data), hashlib.sha256(data).hexdigest()) == (spec["bytes"], spec["sha256"]), spec
        verify(spec)


def build():
    # Reuse the frozen builder, redirecting only its owned output directories.
    joint = frozen_receipt(LAYOUT_REV, JOINT / "FREEZE.json")
    supplied = frozen_receipt(READER_REV, SUPPLIED / "FREEZE.json")
    verify_specs(LAYOUT_REV, joint["code"] + joint["dependencies"])
    verify_specs(READER_REV, supplied["code"] + [supplied["frozen_parent"]])
    assert supplied["cuts"] == list(CUTS)
    archived = read(SUPPLIED / "PINS.json")
    old_run = subprocess.run

    def compile_local(command, *args, **kwargs):
        if command[0] in ("clang", "clang++"):
            require_time()
            # Preserve the explicit root's frozen Mach-O install name.
            if Path(command[-1]).name == "explicit_root.dylib":
                original = archived["native"]["explicit_root.dylib"]["command"][-1]
                command = [*command[:-2], "-Wl,-install_name," + original, *command[-2:]]
            kwargs["timeout"] = min(kwargs.get("timeout", 90), ACTIVE - awake())
        return old_run(command, *args, **kwargs)

    with patch.object(subprocess, "run", compile_local):
        built = adapter.build_assets()
    for name, row in built["native"].items():
        verify(archived["native"][name]["actual"], ROOT / row["actual"]["path"])
    verify(archived["root_source"], ASSETS / "explicit_root.cpp")
    verify_specs(READER_REV, built["verified_pins"])
    return dict(layout_freeze=pin(JOINT / "FREEZE.json"), layout_revision=LAYOUT_REV,
                layout_source_pins=joint["code"] + joint["dependencies"],
                reader_freeze=pin(SUPPLIED / "FREEZE.json"), reader_revision=READER_REV, reader=built)


def setup():
    for directory in (ASSETS, WORK / "workers", WORK / "inputs", WORK / "sources", WORK / "tmp", OUT):
        directory.mkdir(parents=True, exist_ok=True)
    (WORK / ".gitignore").write_text("*\n")
    environment(WORK / "tmp")
    interruptible()
    adapter.WORK, adapter.OUT, adapter.ASSETS = WORK, OUT, ASSETS
    adapter.WORKERS = WORK / "workers"
    adapter.WORKER = ROOT / "scripts/ho1783_worker.py"
    adapter.deadline = lambda: ACTIVE + 90
    adapter.configure()
    base = reader.Worker

    class MeasuredWorker(base):
        def __init__(self, *args, **kwargs):
            self.threads = 0
            self.disk = free_disk()
            super().__init__(*args, **kwargs)

        def poll(self, stop=False):
            self.threads = max(self.threads, task_info(self.child.pid)[2])
            result = super().poll(stop)
            if result is not None:
                result.update(peak_sampled_threads=self.threads, free_bytes_before=self.disk)
                write(self.log.with_suffix(".timing.json"), result)
            return result

    reader.Worker = MeasuredWorker
    reader.deadline = lambda _: ACTIVE + 300


def simple_worker(tag, phase, cap, packet, output, *args):
    require_time()
    job = reader.Worker(tag, phase, cap, (packet, output, *args))
    result = reader.wait(job, ACTIVE)
    if result["status"] == "ERROR":
        raise RuntimeError((ROOT / result["log"]["path"]).read_text())
    return result


def practice(specs):
    with patch.object(old_data, "WORK", WORK):
        checked = {tag: old_data.restore_book(spec) for tag, spec in specs.items()}
    return plants.source_practice(checked), checked


def known_finnish():
    rule = read(JOINT / "FREEZE.json")
    model, books = practice({"fi": rule["books"]["fi"]})
    with patch.object(plants, "seed", old_layout.seed):
        packet, key, info = plants.draw(model, books["fi"], "L1249", "no-adjacent", FI)
    saved = read(JOINT / "DRAWS.json")["cases"][FI]
    path = WORK / "inputs" / f"{FI}.infer.json"
    answer = WORK / "inputs" / f"{FI}.truth.json"
    write(path, {k: packet[k] for k in ("ciphertext", "crib")})
    write(answer, key | {"sites": packet["sites"]})
    verified = [verify(saved["packet"], path), verify(saved["answer"], answer)]
    return packet, key, model, books["fi"], info, verified


def layout_case(tag, packet, cuts=None):
    text, cipher = packet["crib"], packet["ciphertext"]
    if cuts is not None:
        text = [row[:k] for row, k in zip(text, cuts, strict=True)]
        cipher = [row[:k] for row, k in zip(cipher, cuts, strict=True)]
    path = WORK / "inputs" / f"{tag}.layout-input.json"
    output = WORK / "workers" / f"{tag}.layout.json"
    output.unlink(missing_ok=True)
    write(path, dict(a=27, crib=text, ciphertext=cipher))
    timing = simple_worker(tag + "-layout", "layout", 35, path, output)
    return read(output) if timing["status"] == "FINISHED" else None, timing


def export(tag, packet):
    from s83_1739_work import proposal_inputs

    directory = WORK / "inputs"
    pair = tuple(directory / f"{tag}.{kind}.json" for kind in ("packet", "root"))
    write(pair[0], packet)
    pair[1].unlink(missing_ok=True)
    timing = simple_worker(tag + "-root", "root", 90, *pair)
    if timing["status"] != "FINISHED":
        raise TimeoutError(f"{tag} root ended {timing['status']}")
    return pair, proposal_inputs(pair, directory / f"{tag}.prefix.packet.json"), timing


def row_split(packet, key, root, selection):
    from lv1779_plants import row_witnesses
    from ch1704_inputs import audit_domains
    from wt1694_solver import stock

    active = sorted({x for body in key["plaintext"] for x in body[:-1]})
    law = row_witnesses(packet, key)
    permitted = selection and read(ROOT / selection["proposal"]["path"])["rankings"]
    ranks = {str(x): (permitted[x].index(key["T"][x]) + 1
                      if key["T"][x] in permitted[x] else None) for x in active} if permitted else {}
    try:
        masks = dict(compatible=True, checked=audit_domains(stock.load_case(root[0]), read(root[1]), key))
    except AssertionError as error:
        masks = dict(compatible=False, obstruction=str(error))
    return dict(used_rows=len(active), stricter_law=law, selected_menu_ranks=ranks,
                rows_in_selected_menu=sum(x is not None for x in ranks.values()), root_masks=masks)


def run_reader(tag, packet, key=None):
    from lv1779_opened import assess
    from lv1779_plants import row_witnesses

    pair, prefix, root_timing = export(tag, packet)
    result = dict(certified=False, root_timing=root_timing, proposal_cpu_seconds=0,
                  reader_cpu_seconds=0, starts=0)
    if not read(pair[1])["root_consistent"]:
        if key is not None:
            result["stricter_law"] = row_witnesses(packet, key)
        return result | dict(status="PROVED_KEYLESS", cpu_seconds=root_timing["cpu_seconds"])
    try:
        proposal = adapter.propose(tag, prefix)
        selection = proposal["selection"]
        result.update(proposal_cpu_seconds=proposal["cpu_seconds"], starts=len(proposal["starts"]),
                      selected_start=selection["index"], supplied_hits=selection["hits"])
        decision = reader.read_case(tag, 1, pair, selection)
    except TimeoutError:
        decision = None
        selection = None
    if decision is None:
        rows = read(WORK / "workers" / f"{tag}.starts.json") or []
        trials = read(WORK / "workers" / f"{tag}.phases.json") or {}
        stopped = [read(path) for path in (WORK / "workers").glob(f"{tag}*.timing.json")]
        stopped = [row for row in stopped if row["status"] == "SESSION_LIMIT"]
        interrupted_proposal = sum(row["cpu_seconds"] for row in stopped if row["cap_cpu_seconds"] is None)
        interrupted_reader = sum(row["cpu_seconds"] for row in stopped if row["cap_cpu_seconds"] is not None)
        result.update(status="AWAKE_LIMIT", starts=len(rows),
                      proposal_cpu_seconds=sum(r["timing"]["cpu_seconds"] for r in rows) + interrupted_proposal,
                      reader_cpu_seconds=sum(r["timing"]["cpu_seconds"] for r in trials.values()) + interrupted_reader,
                      interrupted_children=stopped)
        if rows:
            from ji1728_run import choose
            selection = choose(rows)
            result.update(selected_start=selection["index"], supplied_hits=selection["hits"])
    else:
        witness = decision["witness"]
        result.update(status=decision["status"], certified=witness is not None,
                      reader_cpu_seconds=decision["cpu_seconds"], trials=decision["trials"],
                      witness=witness, replay=decision["replay"])
        if witness and key is not None:
            grade = assess(packet, key, read(ROOT / witness["path"]))
            supplied = sum(letter is not None for body in packet["crib"] for letter in body)
            result["grade"] = grade | {"hidden_correct": grade["correct"] - supplied}
    result["cpu_seconds"] = sum((root_timing["cpu_seconds"], result["proposal_cpu_seconds"],
                                 result["reader_cpu_seconds"]))
    if key is not None:
        result["split"] = row_split(packet, key, pair, selection)
    return result


def stage0():
    stage(0)
    checks = build()
    checkpoint("BUILDS", status="VERIFIED", **checks)
    packet, key, model, book, info, verified = known_finnish()
    layout, timing = layout_case("replay-fi", packet)
    archived = read(JOINT / f"CASE_{FI}.json")["layout"]
    encoded = (json.dumps(archived, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    assert encoded == (WORK / "workers/replay-fi.layout.json").read_bytes()
    new, new_key, fresh = plants.draw(model, book, "L1249", "no-adjacent", "HANDOFF1783-round-trip")
    assert new["ciphertext"] != packet["ciphertext"]
    round_trip = plants.physical(new, new_key, "L1249")
    checkpoint("CHECKS", status="PASS", layout_replay=dict(byte_identical=True, timing=timing,
               output=pin(WORK / "workers/replay-fi.layout.json"),
               rank_one=old_layout.layout_grade(packet, layout["candidates"][0]["sites"], packet["sites"])),
               frozen_inputs=verified, archived_draw=info, fresh_round_trip=round_trip | {"draw": fresh})
    oracle = run_reader("oracle-fi-840", mask(packet, CUTS), key)
    checkpoint("STAGE0", status="PASS" if oracle["certified"] else "ORACLE_MISS", oracle=oracle)
    return oracle


def finish_oracle():
    """Grade a saved oracle after a controller interruption without rerunning it."""
    from ji1728_run import choose
    from lv1779_opened import assess

    assert read(OUT / "CHECKS.json")["status"] == "PASS"
    tag = "oracle-fi-840"
    pair = tuple(WORK / "inputs" / f"{tag}.{kind}.json" for kind in ("packet", "root"))
    key = read(WORK / "inputs" / f"{FI}.truth.json")
    packet = read(pair[0])
    rows = read(WORK / "workers" / f"{tag}.starts.json") or []
    trials = read(WORK / "workers" / f"{tag}.phases.json") or {}
    witness = WORK / "workers" / f"{tag}.witness.json"
    selected = choose(rows) if rows else None
    root_consistent = read(pair[1])["root_consistent"]
    oracle = dict(certified=witness.exists(), starts=len(rows), trials=trials,
                  selected_start=selected["index"] if selected else None,
                  supplied_hits=selected["hits"] if selected else None,
                  proposal_ledger=pin(WORK / "workers" / f"{tag}.starts.json") if rows else None,
                  root=pin(pair[1]), root_consistent=root_consistent,
                  proposal_cpu_seconds=sum(r["timing"]["cpu_seconds"] for r in rows),
                  reader_cpu_seconds=sum(r["timing"]["cpu_seconds"] for r in trials.values()),
                  status="PROVED_KEYLESS" if not root_consistent else "UNRESOLVED")
    oracle["split"] = row_split(packet, key, pair, selected) if root_consistent else None
    if oracle["certified"]:
        oracle.update(status="CERTIFIED", witness=pin(witness), grade=assess(packet, key, read(witness)))
    elif any(row["status"] in ("PROVED_KEYLESS", "BASE_ROOT_UNSAT", "UNSAT") for row in trials.values()):
        oracle["status"] = "PROVED_KEYLESS"
    elif len(rows) == 19 and oracle["reader_cpu_seconds"] >= 1499.5:
        oracle["status"] = "TIME_CAP"
    oracle["cpu_seconds"] = oracle["proposal_cpu_seconds"] + oracle["reader_cpu_seconds"]
    checkpoint("STAGE0", status="PASS" if oracle["certified"] else "ORACLE_MISS", oracle=oracle,
               recovered_checkpoint=True, cpu_excludes_root_export=True)
    return oracle


def main():
    setup()
    if sys.argv[1:] == ["finish-oracle"]:
        finish_oracle()
    else:
        assert not sys.argv[1:]
        stage0()


if __name__ == "__main__":
    main()
