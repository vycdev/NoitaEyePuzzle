"""Run the frozen paired supplied-site L1249 and W4 practice experiment."""

from pathlib import Path
import shutil
import sys

from ft1578_runtime import ROOT, awake, free_disk, pin, read, utc, verify, write
from ml1870_data import FRAME, OUT, PANEL, WORK

READER_FREEZE = ROOT / "results/w4repair_1784_20261125/FREEZE.json"
READER_REVISION = "5abe84da8baecad047673c88c349cb37cb382535"
READER_CPU = 1500
CLOSEOUT_SECONDS = 180
STAGE_ZERO_RECORDS = (
    "results/sealw4na_1790_20261125/OPENED_PROTOCOL.json",
    "results/eyelike_1774_20261125/PROTOCOL.json",
    "results/noadj_1775_20261125/PROTOCOL.json",
    "results/layoutw4_1780_20261125/PROTOCOL.json",
    "results/sealw4na2_1791_20261125/FLOOR_PROTOCOL.json",
)
GENERATOR_FILES = (
    "scripts/el1774_model.py", "scripts/nj1775_model.py", "scripts/lw1780_data.py",
    "scripts/cz1759_packets.py", "scripts/cz1759_sources.py", "scripts/cz1760_packets.py",
    "scripts/fm1577_common.py", "scripts/rr1769_measure.py", "scripts/nj1606_common.py",
    "scripts/cr1413_prepare.py", "scripts/ml1870_data.py",
)
END = None


def hard_end():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"]


def remaining():
    limit = hard_end() - CLOSEOUT_SECONDS
    return min(END, limit) - awake() if END else limit - awake()


def checkpoint(tag, **details):
    start = read(OUT / "START.json")
    result = dict(utc=utc(), awake_seconds=round(awake() - start["start_awake"], 3),
                  remaining_awake_seconds=round(hard_end() - awake(), 3), **details)
    write(OUT / f"{tag}.json", result)
    print(tag, details.get("status"), result["awake_seconds"], flush=True)
    return result


def begin(number, seconds):
    global END
    label = f"STAGE{number}_START"
    previous = read(OUT / f"{label}.json")
    if previous:
        END = previous["deadline_awake"]
    else:
        start = read(OUT / "START.json")
        anchor = awake() if number else start["start_awake"]
        END = min(anchor + seconds, hard_end() - CLOSEOUT_SECONDS)
        checkpoint(label, status="RUNNING", deadline_awake=END, free_bytes=free_disk())
    if remaining() <= 0:
        raise TimeoutError(f"Stage {number} awake limit reached")


def configure():
    import sw1791_panel
    import wr1784_run as runner
    import wr1784_runtime as runtime

    sw1791_panel.WORK, sw1791_panel.OUT = WORK, OUT
    sw1791_panel.remaining, sw1791_panel.checkpoint = remaining, checkpoint
    sw1791_panel.configure()
    command = runtime.stock.frozen.command

    def local(phase, cap, *args):
        argv = command(phase, cap, *args)
        script = argv.index(str(ROOT / "scripts/sw1791_panel.py"))
        argv[script] = str(Path(__file__).resolve())
        return argv

    runtime.stock.frozen.command = local
    # The local stage clock already includes the run's closeout reserve.
    runner.RESERVE = runtime.RESERVE = runtime.stock.RESERVE = 0
    return runner, runtime


def worker(*args):
    from contextlib import nullcontext
    import ml1870_arm
    import wr1784_rule as rule
    import wr1784_worker

    rule.WORK = WORK
    rule.ASSETS = WORK / "assets"
    rule.SOUND_ROOT = rule.ASSETS / "sound-root.dylib"
    output_index = {"proposal": 4, "reader": 6, "oracle": 6}.get(args[1])
    output = Path(args[output_index]).name if output_index is not None else ""
    with ml1870_arm.install() if output.startswith("l1249-") else nullcontext():
        wr1784_worker.main(*args)


def stage0():
    from ml1870_data import control_source, draw, practice, save_draw
    from sw1791_panel import prior
    from se1731_panel import confirm_pushed

    begin(0, 1200)
    frozen = read(READER_FREEZE)
    assert confirm_pushed(READER_FREEZE) == READER_REVISION
    code = [verify(row) for row in frozen["code"] + frozen["inherited_code"]]
    assert len({row["path"] for row in code}) == 119
    pipeline = [pin(ROOT / f"scripts/{name}.py") for name in
                ("sw1791_panel", "sw1791_floor", "na1790_panel")]
    assert tuple(read(PANEL / "FLOOR_PROTOCOL.json")["cuts"]) == prior.SPREAD_720
    assets = []
    for spec in read(PANEL / "BUILD.json")["files"]:
        source = ROOT / verify(spec)["path"]
        target = WORK / "assets" / source.name
        shutil.copy2(source, target)
        assets.append(verify(spec, target))
    source = control_source()
    packet, truth, draw_receipt = draw(practice({"control": source}), source, 1870000001, 1027)
    control = save_draw("l1249-full", packet, truth)
    assert remaining() > 0
    checkpoint("STAGE0", status="PASS", frozen_reader=READER_REVISION, reader_freeze=pin(READER_FREEZE),
               code=code, pipeline=pipeline, generators=[pin(ROOT / p) for p in GENERATOR_FILES],
               framing=pin(FRAME), history=[pin(ROOT / p) for p in STAGE_ZERO_RECORDS],
               assets=assets, control=control | draw_receipt | {"source": source, "seed": 1870000001},
               ledger=dict(ledger=pin(ROOT / "notes/IDEAS.md"), map=pin(ROOT / "data/research-map.json"),
                           previous_below_720=False, shift=0,
                           related="1767 measured row exposure at 720+; 1796 used W4 moves and menus at 600; "
                                   "1822 withheld sites at 720; map ji1728-opened83-900 used L1249 plants "
                                   "at 900. The 600-letter L1249 narrow-menu, supplied-site pair is distinct."),
               free_bytes=free_disk())


def main():
    from ft1578_runtime import environment

    if sys.argv[1] == "worker":
        worker(*sys.argv[2:])
        return
    environment(WORK / "tmp")
    action = sys.argv[1]
    if action == "stage0":
        stage0()
    else:
        import ml1870_stages
        getattr(ml1870_stages, action)(*configure())


if __name__ == "__main__":
    sys.modules["ml1870_run"] = sys.modules[__name__]
    main()
