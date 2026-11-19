"""Run ordered repeat matching stages and write compact provenance and control receipts."""
from array import array
from collections import Counter, defaultdict
from contextlib import closing
import csv
import ctypes
from hashlib import sha256
from itertools import combinations, product
import json
import math
import os
from pathlib import Path
import select
import signal
import subprocess
import sys
import time

from rm1478_core import ROOT, WORK, OUT, MODES, ascii_word, read, write, pin, clock

BIN = WORK / "scan"
CORPUS = WORK / "corpus.bin"
SELECTIONS = ("S3", "D")


def documents():
    with (WORK / "corpus.jsonl").open(encoding="utf-8") as stream:
        return [json.loads(row) for row in stream]


def scope():
    sets = read(OUT / "STAGE0.json")["selections"]
    windows = {w["id"]: w for rows in sets.values() for w in rows["windows"]}
    assert set(windows) == set(range(len(windows)))
    windows = [windows[k] for k in sorted(windows)]
    geometry = []
    paired = []
    for k, name in enumerate(SELECTIONS):
        rows = sets[name]
        blocked = {tuple(c) for c in rows["conflicts"] if len(c) == 2}
        for a, b in combinations(rows["windows"], 2):
            conflict = int(tuple(sorted((a["id"], b["id"]))) in blocked)
            side_a = [(a["i"], a["s"]), (a["j"], a["t"])]
            side_b = [(b["i"], b["s"]), (b["j"], b["t"])]
            for (i, s), (j, t) in product(side_a, side_b):
                if i == j:
                    x, y = (a, b) if s <= t else (b, a)
                    geometry.append([k, x["id"], y["id"], i, x["n"], y["n"], abs(t-s), conflict])
            if (a["i"], a["j"]) == (b["i"], b["j"]):
                paired.append([k, a["id"], b["id"], 0, conflict])
            elif (a["i"], a["j"]) == (b["j"], b["i"]):
                paired.append([k, a["id"], b["id"], 1, conflict])
    return windows, geometry, paired


def origin(doc):
    source = doc["source"]
    name = source.partition(":")[2] if source.startswith(("current:", "oct2020:")) else source
    # Different transcriptions of an inscription are one physical text.
    return (doc["family"], name, "" if doc["family"] == "inscriptions" else doc["locator"])


def export(docs, path, windows, geometry, paired, families):
    word_ids, origins = {}, {}
    rows = [
        (families.index(d["family"]), origins.setdefault(origin(d), len(origins)),
         [[word_ids.setdefault(w, len(word_ids)) for w in unit[3]] for unit in d["units"]])
        for d in docs
    ]
    data = array("I", [1478, len(families), len(word_ids)])
    assert data.itemsize == 4 and sys.byteorder == "little"
    for w in word_ids:
        for text in (w, ascii_word(w)):
            data.append(len(text))
            data.extend(map(ord, text))
    data.append(len(rows))
    for family, group, lines in rows:
        data.extend((family, group, len(lines)))
        for line in lines:
            data.append(len(line))
            data.extend(line)
    data.append(len(windows))
    for w in windows:
        data.extend(w[k] for k in ("id", "s", "t", "n"))
    for table in (geometry, paired):
        data.append(len(table))
        for row in table:
            data.extend(row)
    with path.open("wb") as stream:
        data.tofile(stream)


def run_child(label, args, cap=2500):
    current = clock(f"{label}_child_before")
    assert current["free_bytes"] >= 5 * 1024**3
    limit = min(cap, current["remaining_seconds"] - 120)
    assert limit > 0
    env = os.environ | {"TMPDIR": str(WORK), "TEMP": str(WORK), "TMP": str(WORK),
                        "XDG_CACHE_HOME": str(WORK / "cache"), "PYTHONDONTWRITEBYTECODE": "1",
                        "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1",
                        "VECLIB_MAXIMUM_THREADS": "1", "MKL_NUM_THREADS": "1"}
    libproc = ctypes.CDLL("/usr/lib/libproc.dylib")
    libproc.proc_pidinfo.argtypes = (ctypes.c_int, ctypes.c_int, ctypes.c_uint64,
                                    ctypes.c_void_p, ctypes.c_int)
    buffer = ctypes.create_string_buffer(256)
    peak = 0
    began = time.clock_gettime(time.CLOCK_UPTIME_RAW)
    watchdog = None
    with (WORK / f"{label}.log").open("wb") as log, closing(select.kqueue()) as queue:
        proc = subprocess.Popen(list(map(str,args)), cwd=ROOT, env=env, stdin=subprocess.DEVNULL,
                                stdout=log, stderr=log, start_new_session=True)
        try:
            try:
                queue.control([select.kevent(proc.pid, filter=select.KQ_FILTER_PROC,
                                             flags=select.KQ_EV_ADD, fflags=select.KQ_NOTE_EXIT)], 0, 0)
            except ProcessLookupError:
                pass
            while True:
                size = libproc.proc_pidinfo(proc.pid, 4, 0, buffer, len(buffer))
                if size >= 16:
                    peak = max(peak, int.from_bytes(buffer.raw[8:16], "little"))
                pid,status,usage = os.wait4(proc.pid, os.WNOHANG)
                if pid:
                    proc.returncode = os.waitstatus_to_exitcode(status)
                    peak = max(peak, usage.ru_maxrss)
                    break
                elapsed = time.clock_gettime(time.CLOCK_UPTIME_RAW) - began
                if peak >= 4 * 1024**3 or elapsed >= limit:
                    watchdog = "RSS_4_GiB" if peak >= 4 * 1024**3 else "AWAKE_TIMEOUT"
                    break
                queue.control(None,1,0.25)
        finally:
            if proc.returncode is None:
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                _,status,usage = os.wait4(proc.pid,0)
                proc.returncode = os.waitstatus_to_exitcode(status)
                peak = max(peak, usage.ru_maxrss)
    if peak >= 4 * 1024**3:
        watchdog = "RSS_4_GiB"
    clock(f"{label}_child_after", reaped=True, returncode=proc.returncode, watchdog=watchdog,
          peak_rss_bytes=peak, cap_seconds=limit,
          child_awake_seconds=time.clock_gettime(time.CLOCK_UPTIME_RAW)-began)
    if watchdog or proc.returncode:
        raise RuntimeError(f"{label} failed ({watchdog or proc.returncode}). See {WORK / (label+'.log')}")


def normalized(tokens, mode):
    if mode == 2:
        tokens = [w for token in tokens if (w := ascii_word(token))]
    return ("" if mode == 0 else " ").join(tokens)


def surface(doc, mode):
    units = [(k, s) for k, row in enumerate(doc["units"]) if (s := normalized(row[3], mode))]
    return ("" if mode == 0 else " ").join(text for _, text in units), units


def metrics(path):
    with path.open() as stream:
        for kind, draw, family, mode, metric, item, count in csv.reader(stream, delimiter="\t"):
            yield int(kind), int(draw), (int(family), int(mode), metric, int(item)), int(count)


def stage1():
    if not (OUT / "SOURCES.json").exists():
        from rm1478_sources import collect
        clock("1_before")
        collect()
    docs = documents()
    families = sorted({d["family"] for d in docs})
    windows, geometry, paired = scope()
    write(OUT / "DESIGN.json", dict(families=[*families, "all"], modes=MODES,
          sets=SELECTIONS, window_order=[w["id"] for w in windows],
          geometry_order=["set_index", "first_window_id", "second_window_id", "message",
                          "length_first", "length_second", "start_delta", "conflict"],
          geometries=geometry, joint_order=["set_index", "window_a", "window_b", "reversed", "conflict"],
          joint_geometries=paired, shuffle_replicates_each_family=200,
          shuffle_seed_seq=[1478,20261119,"kind","draw","family_index"],
          sentence_null="Permute nonempty sentence/line units within each text.",
          word_null="Permute words within each text and refill each original unit's word slots.",
          evidence_rule="Strictly exceed both empirical 97.5% bounds and both simultaneous one-sided max-statistic p values <= .05; length evidence is descriptive.",
          start_conventions=["Single-body stage 1 scans any common translation of the two offsets over consecutive units. Absolute body-anchored fits are counted separately.",
                             "Contained stage 1 includes pairs within a unit or in two consecutive units, at least one substring proper. Each projected break contributes zero letters or one space.",
                             "Two-body joint stage 2 places both windows at their exact respective body starts in two distinct nonalias texts. Each span must stay within one unit.",
                             "Between-text single-window literal repeat stage 2 uses exact body starts with at least 25 letters after projection. These spans can cross unit boundaries."]))
    export(docs, CORPUS, windows, geometry, paired, families)
    run_child("compile", ["clang++", "-std=c++17", "-O3", "-DNDEBUG", ROOT/"scripts/rm1478_scan.cpp",
                          "-o", BIN], cap=80)
    run_child("length", [BIN, CORPUS, "length", WORK/"length"], cap=300)
    observed = {key: n for _, _, key, n in metrics(WORK/"length.tsv")}
    count_by_source = defaultdict(Counter)
    entries = Counter()
    with (WORK/"length_candidates.jsonl").open("w", encoding="utf-8") as items:
        for d, doc in enumerate(docs):
            for m in range(3):
                _, spans = surface(doc, m)
                at = 0
                for line, text in spans:
                    n = len(text)
                    if 23 <= n <= 36:
                        by = [doc["source"], *doc["aliases"]]
                        for source in by:
                            count_by_source[source, doc["language"], m][n] += 1
                        entries[families.index(doc["family"]), m, "length", n] += 1
                        record = [d, m, doc["units"][line][:2], at, n, text,
                                  sorted(w["id"] for w in windows if w["n"] == n)]
                        items.write(json.dumps(record, ensure_ascii=False)+"\n")
                    at += n + (m != 0)
    assert all(observed[key] == n for key,n in entries.items())
    with (WORK/"length_by_source.jsonl").open("w", encoding="utf-8") as stream:
        for (src, lang, m), counts in sorted(count_by_source.items()):
            stream.write(json.dumps([src,lang,MODES[m],counts], ensure_ascii=False)+"\n")
    with (WORK/"source_index.jsonl").open("w", encoding="utf-8") as stream:
        for d, row in enumerate(docs):
            stream.write(json.dumps([d, *(row[k] for k in ("family","source","locator","language","aliases"))],
                                    ensure_ascii=False)+"\n")
    verify_length_rows(docs, observed, families, windows, geometry)
    rollup = {}
    selections = read(OUT/"STAGE0.json")["selections"]
    for name in SELECTIONS:
        ids = {w["id"] for w in selections[name]["windows"]}
        rollup[name] = [dict(id=w["id"], n=w["n"], counts={
            family: {MODES[m]: observed[f,m,"length",w["n"]] for m in range(3)}
            for f, family in enumerate([*families,"all"])},
            off_by={str(d): {MODES[m]: observed[len(families),m,"length",w["n"]+d] for m in range(3)}
                    for d in (-2,-1,1,2)}) for w in windows if w["id"] in ids]
    write(OUT/"LENGTH.json", rollup)
    write(OUT/"MULTI_LENGTH.json", {
        family: {MODES[m]: {name: {metric: observed[f,m,metric,k] for metric in
                                  ("whole","contained","blocked_whole","blocked_contained")}
                           for k,name in enumerate(SELECTIONS)} for m in range(3)}
        for f, family in enumerate([*families,"all"])})
    clock("1_after", source_texts=len(docs), window_counts=43)


def placement(left, right, sep, n, m, d):
    return max(0, left + sep - d), min(left-n, left+sep-d+right-m)


def verify_length_rows(docs, observed, families, windows, geometry):
    """Recount from line intervals grouped by length, with all observed source witnesses."""
    family_totals = defaultdict(int)
    with (WORK/"multi_source_fits.tsv").open("w") as witness:
        for doc_id, doc in enumerate(docs):
            f = families.index(doc["family"])
            for mode in range(3):
                sep = int(mode != 0)
                lens = [(k,len(text)) for k,text in surface(doc,mode)[1]]
                offset = 0
                for u,(line,left) in enumerate(lens):
                    right = lens[u+1][1] if u+1 < len(lens) else 0
                    if max(left,right) < 25:
                        offset += left+sep
                        continue
                    for g,(selection,a,b,body,n,m,delta,blocked) in enumerate(geometry):
                        one = max(0,left-max(n,delta+m)+1)
                        lo,hi = placement(left,right,sep,n,m,delta)
                        adjacent = max(0,hi-lo+1) if right else 0
                        whole = int(left == n and right == m and delta == n+sep)
                        if not one and not adjacent:
                            continue
                        for key,count in (("whole",whole),("contained",one+adjacent-whole)):
                            family_totals[f,mode,("blocked_" if blocked else "")+key,selection] += count
                        w = windows[a]
                        start_a = w["s"] if w["i"] == body else w["t"]
                        exact_origin = start_a-offset
                        anchored = (0 <= exact_origin < one or
                                    (adjacent and lo <= exact_origin <= hi))
                        witness.write(f"{doc_id}\t{mode}\t{g}\t{line}\t{one}\t"
                                      f"{lo}\t{hi}\t{adjacent}\t{whole}\t{int(anchored)}\n")
                    offset += left+sep
    for f in range(len(families)):
        for key,n in observed.items():
            family,mode,metric,selection = key
            if family == f and metric != "length":
                assert n == family_totals[key], (key,n,family_totals[key])


def quantile(values, q):
    vals = sorted(values)
    return vals[math.ceil(q*len(vals))-1]


if __name__ == "__main__":
    globals()[sys.argv[1]]()
