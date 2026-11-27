"""Regenerate and widen the step 1791 W4 practice puzzle menus."""

from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import re
from resource import RUSAGE_CHILDREN, getrusage
import sys
from time import process_time
from unittest.mock import patch

import cp1876_pilot as ties
import ex1890_exposure as expose
import fl1887_intake as ladder
import fl1887_run as paired
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from se1731_panel import checked
import wr1784_rule as rule
import wr1784_run as runner
import wr1784_runtime as runtime

WORK = ROOT / "generated/altmenu_1894"
OUT = ROOT / "results/altmenu_1894_20261127"
SCRIPT = Path(__file__).resolve()
START = "2026-11-27T03:49:22+00:00"
AWAKE_LIMIT = 12600
CPU_LIMIT = 12000
PROPOSAL = READER = 1500
RESERVE = 240
CPU_START = process_time()
WEAK_LIMIT = 4
WEAK_RULE = ("A mutable row is weak when its first-letter uses directly followed by another "
             "originally supplied letter total at most four, the maximum number of moved "
             "sites in W4. A pair must have different ciphertext glyphs. No answer or "
             "proposal participates. Copied letters remain hard legality constraints.")
RUN_A = "am1894_FA-480-frozen"
RUN_B = "am1894_FA-480-oracle"


def receipt(label):
    return OUT / f"am1894_{label}.json"


def local(tag, kind):
    return WORK / "inputs" / f"am1894_{tag}.{kind}.json"


def remaining():
    return read(receipt("START"))["start_awake"] + AWAKE_LIMIT - awake()


def cpu():
    children = getrusage(RUSAGE_CHILDREN)
    return process_time() - CPU_START + children.ru_utime + children.ru_stime


def checkpoint(label, **fields):
    left = remaining()
    row = dict(utc=utc(), awake_seconds=round(AWAKE_LIMIT - left, 3),
               awake_remaining=round(left, 3), process_and_children_cpu_seconds=round(cpu(), 6), **fields)
    write(receipt(label), row)
    print(label, fields.get("status"), row["awake_seconds"], flush=True)
    return row


def begin(label, **fields):
    if remaining() <= RESERVE:
        raise TimeoutError(f"Reached the awake closeout reserve before {label}")
    return checkpoint(label + "_START", status="RUNNING", free_bytes=free_disk(), **fields)


def ledger():
    patterns = re.compile(
        r"(?:exhaustive|complete|all legal).{0,42}(?:move|row).{0,18}(?:menu|list|set)|"
        r"(?:weak|low.exposure).{0,40}(?:row|move|menu)|"
        r"\b(?:1797-ROWGEN|1797-REACH|1797-FLOOR600-DEV|1798-REPAIR|1812-WINDOWS|"
        r"1819-ORACLE|1819-RANK|1870-DIAGNOSIS|1889-EN0)\b",
        re.I,
    )
    entries = {}
    for name in ("notes/IDEAS.md", "data/research-map.json", "research-map.html"):
        path = ROOT / name
        hits = []
        for number, line in enumerate(path.read_text().splitlines(), 1):
            for match in patterns.finditer(line):
                hits.append([number, line[max(0, match.start() - 24):match.end() + 42]])
        entries[name] = dict(file=pin(path), hits=hits)
    return dict(sources=entries, identical=0, closest=[
        "1797 prefix-only additions using a frequency-selected common held schedule at English 600",
        "1798 conflict-driven row release with exact relisting",
        "1812 sparse suffix constraints and one-row oracle diagnostics",
        "1819 ranked or oracle release from the full W4 domains",
        "1870 L1249 restriction and retained proposal rankings",
        "1889 bounded L1249 grouped release",
    ])


def configure():
    for folder in ("inputs", "solve", "logs", "assets"):
        (WORK / folder).mkdir(exist_ok=True)
    for module in (runner, runtime, rule, paired):
        module.WORK, module.OUT = WORK, OUT
    runtime.ASSETS = rule.ASSETS = WORK / "assets"
    runtime.SOUND_ROOT = rule.SOUND_ROOT = rule.ASSETS / "sound-root.dylib"
    paired.remaining = runner.remaining = runtime.remaining = remaining
    paired.AWAKE_RESERVE = runner.RESERVE = runtime.RESERVE = RESERVE
    paired.PROPOSAL = PROPOSAL
    runtime.setup()
    command = runtime.stock.frozen.command

    def enter_worker(phase, cap, *args):
        argv = command(phase, cap, *args)
        index = argv.index(str(ROOT / "scripts/wr1784_worker.py"))
        argv[index:index + 1] = [str(SCRIPT), "worker"]
        return argv

    runtime.stock.frozen.command = enter_worker


def setup():
    start = datetime.fromisoformat(START)
    elapsed = (datetime.now(timezone.utc) - start).total_seconds()
    if not receipt("START").exists():
        write(receipt("START"), dict(utc=START, start_awake=awake() - elapsed,
                                     clock="CLOCK_UPTIME_RAW", awake_limit=AWAKE_LIMIT,
                                     cpu_limit=CPU_LIMIT, workers=2))
    begin("STAGE0", weakness_rule=WEAK_RULE, threshold=WEAK_LIMIT,
          ledger=ledger(), scope="Opened synthetic W4 practice puzzles")
    with patch.multiple(expose, WORK=WORK, OUT=OUT, receipt=setup_receipt, local=local,
                        begin=lambda *_args: None, checkpoint=setup_checkpoint, ledger=ledger,
                        remaining=remaining, RUNGS={"FA": (480, 360), "FB": (480, 360), "EN1": (600,)}):
        expose.setup()

    setup_data = read(receipt("INTAKE"))
    old = read(expose.receipt("STAGE1"))["decks"]["FA"]["oracle"]["480"]
    fa = setup_data["decks"]["FA"]
    packet, mask, added = expose.make_packet(expose.load(fa["frozen"]["480"]["packet"]),
                                              expose.load(fa["truth"]), expose.load(fa["windows"]),
                                              old["cuts"])
    assert expose.digest(packet) == old["packet"]["sha256"]
    assert expose.digest(mask) == old["mask"]["sha256"]
    assert old["mask_codes"] == ["".join(map(str, row)) for row in mask["mask"]]
    with patch.multiple(expose, local=local):
        oracle = expose.record_arm("FA", 480, "oracle", packet, mask, added, "1890 oracle diagnosis")
    frozen = fa["frozen"]["480"]
    for tag, arm in ((RUN_A, frozen), (RUN_B, oracle)):
        arm["weak"] = weak_rows(expose.load(arm["packet"]), check_mask(arm))
        print(tag, arm["weak"], flush=True)
    checkpoint("INPUTS", status="MATCHED", decks=setup_data["decks"], oracle=oracle,
               intake=pin(receipt("INTAKE")), cpu_including_setup=round(cpu(), 6))


def setup_receipt(label):
    return receipt("INTAKE" if label == "STAGE0" else label)


def setup_checkpoint(label, **fields):
    return checkpoint("INTAKE" if label == "STAGE0" else label, **fields)


def check_mask(arm):
    return expose.load(arm["mask"])["mask"]


def weak_rows(packet, mask):
    uses = Counter()
    for text, glyphs, codes in zip(packet["crib"], packet["ciphertext"], mask, strict=True):
        for x, left, right, a, b in zip(text, glyphs, glyphs[1:], codes, codes[1:]):
            if a == b == 1 and left != right:
                uses[x] += 1
    fixed = set(dict(packet["moves"])) | {0}
    counts = [uses[x] for x in range(packet["a"])]
    return dict(adjacent_uses=counts, flagged=[x for x, count in enumerate(counts)
                                              if x not in fixed and count <= WEAK_LIMIT])


def prepare(tag, arm):
    from s83_1739_work import proposal_inputs

    packet_path = checked(arm["packet"])
    packet = read(packet_path)
    root, timing = runtime.export_root(tag, packet_path)
    contiguous, prefix = local(tag, "contiguous"), local(tag, "prefix")
    evidence = prefix.with_suffix(".evidence.json")
    write(contiguous, ties.clean_prefix(packet))
    proposal_inputs((contiguous, root), prefix)
    proposal_inputs((packet_path, root), evidence)
    return dict(packet=pin(packet_path), domains=pin(root), prefix=pin(prefix), evidence=pin(evidence),
                root_timing=timing)


def proposal_replays():
    inputs = read(receipt("INPUTS"))
    begin("ARCHIVE_PROPOSALS")
    configure()
    w4 = read(expose.OLD / "fl1887_RUNG_480_PROPOSALS.json")["menus"]["fl1887_FA-480"]
    oracle = read(expose.receipt("PILOT_PROPOSALS"))["menus"]["ex1890_FA-480-oracle"]
    archived = {RUN_A: w4, RUN_B: oracle}
    arms = {RUN_A: inputs["decks"]["FA"]["frozen"]["480"], RUN_B: inputs["oracle"]}
    entries = {tag: prepare(tag, arm) for tag, arm in arms.items()}
    if not read(receipt("ARCHIVE_STARTS")):
        checkpoint("ARCHIVE_STARTS", status="ROOTS_EXPORTED", entries=entries,
                   archived={tag: {"selected_start": arm["selection"]["index"],
                                   "starts": [row["proposal"] for row in arm["rows"]]}
                             for tag, arm in archived.items()})
    menus = paired.proposals(entries, "am1894_archive")
    comparison = {}
    for tag, menu in menus.items():
        assert menu["status"] == "COMPLETE"
        previous = {Path(row["proposal"]["path"]).stem.rsplit(".start", 1)[1]:
                    row for row in archived[tag]["rows"]}
        grades = []
        for row in menu["rows"]:
            old = previous[f'{row["index"]:02}']
            assert row["hits"] == old["hits"] and row["loss"] == old["loss"], (tag, row, old)
            grades.append(dict(index=row["index"], hits=row["hits"], loss=row["loss"],
                               proposal_sha256_equal=row["proposal"]["sha256"] == old["proposal"]["sha256"]))
        assert menu["selection"]["index"] == archived[tag]["selection"]["index"]
        comparison[tag] = dict(starts=grades, selected_index=menu["selection"]["index"])
    checkpoint("ARCHIVE_PROPOSALS", status="REPLAYED", menus=menus, entries=entries, comparison=comparison)


if __name__ == "__main__":
    action = sys.argv[1]
    if action == "worker":
        ties.WORK = WORK
        ties.worker(*sys.argv[2:])
    else:
        environment(WORK / "tmp")
        {"setup": setup, "proposals": proposal_replays}[action]()
