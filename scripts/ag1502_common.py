"""Lane-local setup, puzzle certificate replay and publication."""
from pathlib import Path
import shutil
from importlib.metadata import version
import subprocess

from ag1502_select import distance
from hy1497_case import load_case
from hy1497_formula import awake
from hy1497_grade import eligible
from hy1497_io import pin, read, text_hash, verify, write
from hy1497_packets import replay
from hy1497_run import batch, publish, published
import hy1497_run as prior
import hy1497_watch as watch
from lb1394_common import FLOOR
from lr1434_score import Model
import pf1474_select as c1

WORK = Path("generated/ag1502")
OUT = Path("results/agree38_1502_20261120")
HYBRID = Path("results/hybrid38_1497_20261120")
LANE2 = Path.cwd().with_name("NoitaEyePuzzle-lane2")
DEV = prior.DEV
NULL = prior.SHUFFLE
PREFIXES = prior.PREFIXES
MINIMUM = prior.MINIMUM
CAP = prior.SOLVE_CAP
TEXT_CAP = prior.TEXT_CAP
ENGINE_REVISION = "0ecb9db27"
ENGINE_MODULES = ("blocks", "case", "engine", "formula", "io", "paths", "physical", "pool", "sat", "transport")
PYTHON = watch.PYTHON
GIB = watch.GIB
Job = watch.Job


def remaining():
    return read(OUT / "START.json")["awake_clock"] + 14400 - awake()


def setup():
    watch.WORK, watch.OUT, watch.remaining = WORK, OUT, remaining
    prior.WORK, prior.OUT, prior.remaining = WORK, OUT, remaining
    watch.setup()


def checkpoint(name, **data):
    return watch.checkpoint(name, **data)


def stage(name, needed):
    left = remaining()
    disk = shutil.disk_usage(WORK).free
    checkpoint(name, status="START", required_seconds=needed)
    if left < needed or disk < 6 * GIB:
        raise RuntimeError(f"{name}: {left:.1f}s remaining, {disk} free bytes")


def relocate(item, base):
    return verify(dict(item, path=str(base / item["path"])))


def commit_bytes(revision, path):
    return subprocess.check_output(["git", "show", f"{revision}:{path}"], timeout=30)


def frozen_engine():
    spec = HYBRID / "FREEZE.json"
    assert commit_bytes(ENGINE_REVISION, spec) == spec.read_bytes()
    frozen = read(spec)
    assert {name: version(name) for name in frozen["versions"]} == frozen["versions"]
    engine = []
    for module in ENGINE_MODULES:
        path = Path("scripts") / f"hy1497_{module}.py"
        assert commit_bytes(ENGINE_REVISION, path) == path.read_bytes(), path
        engine.append(pin(path))
    assets = [verify(item) for item in frozen["selector_files"]]
    return engine, assets


def verify_freeze():
    path = OUT / "FREEZE.json"
    published(path)
    frozen = read(path)
    for group in ("engine", "assets", "scripts", "protocol_inputs"):
        for item in frozen[group]:
            verify(item)
    return frozen



def pool_for(packet, seals):
    """Use the frozen C1 tables and verify every retained text by two replays."""
    packet = Path(verify(packet)["path"])
    case = load_case(packet)
    case.lm, case.source_model = c1.paths(c1.language(case))
    scorer = Model(case)
    arms, stats = [], {}
    score_cache = {}
    for label, seal in seals.items():
        item = seal["output"]
        timing = seal["timing"]
        raw = read(verify(item)["path"]) if item else {}
        rows, seen = [], set()
        for row in eligible(raw, timing["budget_seconds"]):
            key = row["witness"]
            flat = replay(case.packet(), key)
            assert len(flat) == 1027 and c1.verify_key(case, key) == flat
            assert flat not in seen and row["text_sha256"] == text_hash(key["plaintext"])
            seen.add(flat)
            if flat not in score_cache:
                score_cache[flat] = (scorer.score(key["plaintext"], 4), scorer.score(key["plaintext"], 5))
            old4, five = score_cache[flat]
            rows.append(dict(rank=len(rows) + 1, flat=flat, witness=key, old4=old4, S=five,
                             text_sha256=row["text_sha256"], arm=label))
        assert len(rows) <= TEXT_CAP
        arms.append(rows)
        stats[label] = dict(certificates=len(rows), status=raw.get("status", "BEFORE_SNAPSHOT"),
                            evaluable=bool(raw and timing["reaped"] and timing["watchdog"] in (None, "time")),
                            peak_rss_bytes=timing["peak_rss_bytes"], watchdog=timing["watchdog"],
                            readable=sum(row["old4"] >= FLOOR for row in rows))
    return c1.Pool(packet, case, [], {}), tuple(arms), stats


def correct(row, reference):
    return len(reference) - distance(row["flat"], reference) if reference is not None and row else None



def selected_record(template, selected, rule, folder):
    if selected is None:
        return dict(rule=rule, selected=None)
    key = selected["witness"]
    assert replay(template.case.packet(), key) == c1.verify_key(template.case, key) == selected["flat"]
    folder.mkdir(parents=True, exist_ok=True)
    result = c1.summarize_pick(selected, "selected", folder)
    result.update(arm=selected["arm"], fourgram=selected["old4"], fivegram=selected["S"])
    return dict(rule=rule, selected=result)


def grade(template, arms, stats, decision, answer):
    reference = replay(template.case.packet(), answer) if answer is not None else None
    if reference is not None:
        assert len(reference) == 1027 and c1.verify_key(template.case, answer) == reference
    for arm, rows in zip(stats.values(), arms, strict=True):
        arm["best_correct"] = max((correct(row, reference) for row in rows), default=None) if reference else None
    record = decision["selected"]
    if record:
        key = read(verify(record["witness"])["path"])
        flat = replay(template.case.packet(), key)
        assert flat == c1.verify_key(template.case, key)
        assert record["text_sha256"] == text_hash(key["plaintext"])
        assert any(row["flat"] == flat for row in arms[0] + arms[1])
        residual = [i for i, (a, b) in enumerate(zip(flat, reference, strict=True)) if a != b] if reference else None
        record = dict(record, correct=len(reference) - len(residual) if reference else None,
                      residual_positions=residual, residuals_certified=len(residual) if reference else None)
    is_pass = bool(record and reference and record["correct"] >= MINIMUM)
    silence = (record is None and all(row["evaluable"] and row["readable"] == 0 for row in stats.values())
               if reference is None else None)
    reason = None
    if reference and not is_pass:
        available = max((row["best_correct"] or 0 for row in stats.values()), default=0)
        if available < MINIMUM:
            reason = "pools lacked a 98% text"
        else:
            reason = "selector refused the 98% text" if record is None else "selector picked a text below 98%"
    return dict(arms=stats, rule=decision["rule"], selected=record, passed=is_pass,
                null_silent=silence, miss=reason)
