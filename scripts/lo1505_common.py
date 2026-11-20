"""Local clock, frozen language tables and physical replay for LANGOFF."""
import ctypes
from datetime import datetime, timezone
from functools import cache
from hashlib import file_digest, sha256
import json
import os
from pathlib import Path
import shutil
import time

ROOT = Path.cwd()
LANE1 = ROOT.with_name("NoitaEyePuzzle")
LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
WORK = Path("generated/lo1505")
OUT = Path("results/langoff_1505_20261120")
GIB = 1 << 30
LIMIT = 10800
MINIMUM = 1007
LANGUAGES = ("en", "fi")
ASSETS = LANE2 / "generated/kn25_1493/assets"

for variable in ("TMPDIR", "TMP", "TEMP", "XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX"):
    os.environ[variable] = str((WORK / ("tmp" if variable in ("TMPDIR", "TMP", "TEMP") else "cache")).resolve())
for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                 "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[variable] = "1"
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)


def read(path):
    return json.loads(Path(path).read_bytes())


def write(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = WORK / "tmp" / (path.name + ".writing")
    temp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    temp.replace(path)


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def utc():
    return datetime.now(timezone.utc).isoformat()


@cache
def start():
    return read(WORK / "clock.json")


def elapsed():
    data = start()
    start_wall = datetime.fromisoformat(data["start_utc"]).timestamp()
    return awake() - data["anchor_awake"] + data["anchor_utc"] - start_wall


def headroom(seconds=0):
    remaining = LIMIT - elapsed()
    free = shutil.disk_usage(WORK).free
    if remaining < seconds or free < 6 * GIB:
        raise RuntimeError(f"Resource limit: {remaining:.1f}s awake and {free / GIB:.2f} GiB free")
    return free


def checkpoint(name, **data):
    row = dict(utc=utc(), start_utc=start()["start_utc"], start_free_bytes=start()["free_start_bytes"],
               awake_seconds=round(elapsed(), 3), remaining_seconds=round(LIMIT - elapsed(), 3),
               free_bytes=shutil.disk_usage(WORK).free, **data)
    write(OUT / f"{name}.json", row)
    print(f'{name} {row.get("status", "")} at {row["awake_seconds"]:.1f}s', flush=True)
    return row


def path_allowed(path):
    # Reject excluded paths before opening or hashing any archive pin.
    full = Path(path).resolve()
    assert any(full.is_relative_to(base) for base in (ROOT, LANE1, LANE2)), full
    assert not any(any(term in part.lower() for term in ("ro25_1504", "pin1503", "scratch", "longjob", "long-job"))
                   for part in full.parts), full
    return full


@cache
def pin(path):
    path = Path(path)
    full = path_allowed(path)
    with full.open("rb") as stream:
        return dict(path=str(path), bytes=full.stat().st_size, sha256=file_digest(stream, "sha256").hexdigest())


def same_pin(a, b):
    return (a["bytes"], a["sha256"]) == (b["bytes"], b["sha256"])


def locate(spec, *bases):
    raw = Path(spec["path"])
    choices = (raw,) if raw.is_absolute() else tuple(base / raw for base in bases or (ROOT,))
    for path in choices:
        if path_allowed(path).is_file() and same_pin(pin(path), spec):
            return path
    raise FileNotFoundError(f'Exact archived bytes unavailable for {spec["path"]}: {choices}')


def checked_read(spec, *bases):
    return read(locate(spec, *bases))


def same(actual, expected, label):
    if actual != expected:
        raise AssertionError(f"{label}: replay {actual!r} differs from published {expected!r}")


from dataclasses import replace
from ds1484_packets import replay
from cl1466_engine import load_case
from sc1409_replay_io import parse
from lb1394_common import FLOOR, LENGTHS
from lr1434_score import Model, select as score_select
from rv1454_grade import R0_MARGIN
import pf1474_select as c1

c1.ASSETS = ASSETS


def case_at(path):
    return parse(path) if path.suffix == ".txt" else load_case(path)


def language(case):
    lang = c1.language(case)
    assert lang in LANGUAGES, (lang, case.lm)
    return lang


def physical(case, key):
    flat = replay(case.packet(), key)
    assert len(flat) == sum(LENGTHS)
    if case.n == 29:
        assert c1.verify_key(case, key) == flat
    return flat


def eligible(raw, budget):
    assert not raw.get("replay_rejections", 0)
    startup = raw.get("solver_startup_seconds", 0)
    return [r for r in raw.get("certificates", ()) if
            r["seconds"] + startup <= budget and r["peak_rss_bytes"] < 4 * GIB]


def decoded(case, records):
    rows = []
    seen = set()
    for record in records:
        key = record["witness"]
        flat = physical(case, key)
        digest = sha256(flat).hexdigest()
        same(digest, record["text_sha256"], "witness digest")
        assert flat not in seen
        seen.add(flat)
        rows.append(dict(flat=flat, witness=key, text_sha256=digest))
    return rows


def merge(arms):
    rows = {}
    for arm, records in arms.items():
        for row in records:
            flat = row["flat"]
            if flat in rows:
                rows[flat]["engines"].append(arm)
            else:
                rows[flat] = dict(row, rank=len(rows) + 1, engines=[arm], arm=arm)
    return list(rows.values())


def agreement(row, truth):
    if row is None or truth is None:
        return None
    return sum(x == y for x, y in zip(row["flat"], truth, strict=True))


def summary(row, rule, truth):
    result = dict(rule=rule, correct=agreement(row, truth))
    if row is None:
        return result
    fields = ("text_sha256", "rank", "arm", "engines", "old4", "S", "worst", "lomo")
    return result | {name: row[name] for name in fields if name in row}


@cache
def thresholds():
    return read(c1.GUARDS)["cutoffs"]["worst_message"]


class LanguageScore:
    def __init__(self, case, lang):
        self.case = replace(case, lm=c1.paths(lang)[0], source_model=c1.paths(lang)[1])
        self.lang = lang
        self.model = Model(self.case)
        self.cache = {}

    def scores(self, records):
        result = []
        for row in records:
            if row["flat"] not in self.cache:
                text = row["witness"]["plaintext"]
                self.cache[row["flat"]] = dict(old4=self.model.score(text, 4), S=self.model.score(text, 5))
            result.append(row | self.cache[row["flat"]])
        return result

    def c1(self, rows):
        pool = c1.Pool(None, self.case, rows, {})
        ordered = c1.ranked(pool)
        return c1.choose_c1(pool, ordered)

    def score_select(self, records):
        indices, scores = score_select(self.model, records, thresholds())
        return indices, scores
