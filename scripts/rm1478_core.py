"""Replay the public Eye repeat coordinates and run the bounded experiment."""
from collections import Counter
from datetime import datetime, timezone
from hashlib import file_digest
import json
import os
from pathlib import Path
import shutil
import subprocess
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
REPLAY = os.environ.get("RM1478_REPLAY") == "1"
WORK = ROOT / ("generated/rm1478/replay" if REPLAY else "generated/rm1478")
OUT = WORK / "receipts" if REPLAY else ROOT / "results/repeatmatch_1478_20261119"
S3 = "results/coreskel3_1225_20261109/SKELETON1225.json"
DIFF = "results/cleanroom_1242_20261110/SKELETON_DIFF1242.json"
WINDOWS = "results/overlap_1251_20261110/WINDOWS.json"
CONTRACT = "results/overlap_1251_20261110/REBUILT_CONTRACT.json"
CENSUS = "results/overlap_1251_20261110/EYE_CENSUS.json"
EYES = "data/derived/messages.json"
A27 = "abcdefghijklmnopqrstuvwxyz "
MODES = ("letters", "spaces", "a27")
START_UTC = (datetime.now(timezone.utc) if REPLAY else
             datetime.fromisoformat("2026-11-19T17:38:43+00:00"))
# macOS on this never-sleeping machine. Charge the elapsed setup to the same cap.
LIMIT = 10800


def read(path):
    return json.loads((ROOT / path).read_bytes())


def write(path, data, compact=False):
    (ROOT / path).write_text(json.dumps(data, ensure_ascii=False, sort_keys=True,
                                        indent=None if compact else 2) + "\n", encoding="utf-8")


def pin(path):
    path = ROOT / path
    with path.open("rb") as stream:
        digest = file_digest(stream, "sha256").hexdigest()
    return {"path": str(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path),
            "bytes": path.stat().st_size, "sha256": digest}


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def clock(stage, **details):
    now = datetime.now(timezone.utc)
    start_file = OUT / "CLOCK.jsonl"
    if start_file.exists():
        first = json.loads(start_file.open().readline())
        elapsed = first["awake_seconds"] + awake() - first["monotonic"]
    else:
        elapsed = (now - START_UTC).total_seconds()
    row = dict(stage=stage, utc=now.isoformat(), awake_seconds=elapsed,
               monotonic=awake(), remaining_seconds=LIMIT-elapsed,
               free_bytes=shutil.disk_usage(ROOT).free, **details)
    with start_file.open("a") as stream:
        stream.write(json.dumps(row, sort_keys=True) + "\n")
    if elapsed >= LIMIT:
        raise TimeoutError(f"Task clock expired at {stage}")
    return row


def words(text):
    """NFC casefold; count Unicode letters and split at nonletter boundaries."""
    tokens, word = [], []
    text = unicodedata.normalize("NFC", unicodedata.normalize("NFC", text).casefold())
    for char in text:
        if char.isalpha():
            word.append(char)
        elif word and not unicodedata.category(char).startswith("M"):
            tokens.append("".join(word))
            word.clear()
    if word:
        tokens.append("".join(word))
    return tokens


def ascii_word(word):
    return "".join(c for c in unicodedata.normalize("NFKD", word) if "a" <= c <= "z")


def forms(text):
    tokens = words(text)
    return ("".join(tokens), " ".join(tokens),
            " ".join(ascii_tokens(tokens)))


def ascii_tokens(tokens):
    return list(filter(None, map(ascii_word, tokens)))


def partition(seq):
    ids = {}
    return tuple(ids.setdefault(x, len(ids)) for x in seq)


def coords(w):
    return w["i"], w["s"], w["j"], w["t"], w["n"]


def frames():
    ms = sorted(read(EYES)["messages"].values(), key=lambda r: r["engine_id"])
    assert [m["engine_id"] for m in ms] == list(range(9))
    return [m["values"][1:] for m in ms]


def stage0():
    WORK.mkdir(parents=True,exist_ok=True)
    OUT.mkdir(parents=True,exist_ok=True)
    initial_df = shutil.disk_usage(ROOT).free if REPLAY else 78_000_000*1024
    clock("0_before", start_utc=START_UTC.isoformat(), initial_df_available_bytes=initial_df)
    checks = [
        ("", (0, 0, 0)), ("One", (3, 3, 3)), (" A  B\tC ", (3, 5, 5)),
        ("Ää Öö!", (4, 5, 5)), ("A\u0308 A", (2, 3, 3)), ("a1b-c", (3, 5, 5)),
        ("你好, world", (7, 8, 5)), ("Straße", (7, 7, 7)),
        ("a\n\n b", (2, 3, 3)), ("東京 123", (2, 2, 0)),
    ]
    for value, expected in checks:
        assert tuple(map(len, forms(value))) == expected, (value, forms(value), expected)
    expected_s3 = subprocess.check_output(["git", "show", f"02816852c:{S3}"], cwd=ROOT)
    assert (ROOT / S3).read_bytes() == expected_s3
    public, s3, diff = read(WINDOWS), read(S3), read(DIFF)
    contract, census = read(CONTRACT), read(CENSUS)
    bodies = frames()
    assert list(map(len, bodies)) == s3["body_lengths"]
    by_id = {w["id"]: w for w in public["windows"]}
    old = {w["clause"]: (w["i"], w["start"], w["j"], w["other_start"], w["length"])
           for w in s3["windows"]}
    assert old == {k: coords(by_id[k]) for k in public["selections"]["S3"]}
    assert set(old.values()) == {(*w["left"], *w["right"], w["length"]) for w in diff["windows"]}
    discovered = (set(old.values()) - set(map(tuple, diff["selected_missing_original"]))) | {
        tuple(w) for w in diff["selected_extra"]}
    assert discovered == {coords(by_id[k]) for k in public["selections"]["discovery"]}
    assert public["selections"]["discovery"] == public["selections"]["D"]
    assert len(old) == 18 and len(discovered) == 25
    receipt = {}
    for name in ("S3", "D"):
        selected = [by_id[k] for k in public["selections"][name]]
        conflicts = [sorted(c["not_all"]) for c in contract["selections"][name]["copy_flag_clauses"]]
        tally = census["selections"][name]
        assert len(conflicts) == tally["minimal_conflict_count"]
        assert sorted(c for c in conflicts if len(c) == 2) == sorted(tally["pairwise_conflicts"])
        assert dict(Counter(str(len(c)) for c in conflicts)) == tally["core_size_histogram"]
        replayed = []
        for w in selected:
            i, s, j, t, n = coords(w)
            a, b = bodies[i][s:s+n], bodies[j][t:t+n]
            assert len(a) == len(b) == n and partition(a) == partition(b)
            assert len(set(zip(a, b))) == len(set(a)) == len(set(b))
            if s > 0 and t > 0:
                assert partition(bodies[i][s-1:s+n]) != partition(bodies[j][t-1:t+n])
            if s+n < len(bodies[i]) and t+n < len(bodies[j]):
                assert partition(bodies[i][s:s+n+1]) != partition(bodies[j][t:t+n+1])
            replayed.append(dict(w, distinct_glyphs=len(set(a))))
        receipt[name] = dict(windows=replayed, length_hist=dict(Counter(w["n"] for w in selected)),
                             within_message=sum(w["i"] == w["j"] for w in selected),
                             conflicts_by_size=dict(Counter(map(len, conflicts))),
                             conflicts=conflicts)
    write(OUT / "STAGE0.json", dict(selections=receipt, checks=checks, alphabet=A27,
                                   inputs=[pin(f) for f in (EYES, WINDOWS, S3, DIFF, CENSUS, CONTRACT)]))
    clock("0_after", checked_windows=43, checked_lengths=10)


if __name__ == "__main__":
    stage0()
