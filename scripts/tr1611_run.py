"""Run frozen, serial TRIPLERETURN83 toy, practice and public-count stages."""
import ctypes
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

from tr1611_clauses import export_packet, pack_width, scan, summarize
from tr1611_packets import (
    A, CUTOFF, GEOMETRY, L, LANGUAGES, MAX_SHUFFLE_TRIES, N, NAMES, PRIOR_CODE,
    READERS, SHUFFLE_PREFIXES, SOURCE_RECEIPT, books, check_geometry, cross_check,
    encrypt, moves, physical_and_decode, read, shuffle, stage_toys, trial_material,
)

WORK = Path("generated/tr1611")
REPLAY = os.environ.get("TR1611_SYNTHETIC_REPLAY") == "1"
OUT = WORK / "replay" if REPLAY else Path("results/triplereturn83_1611_20261122")
PYTHON = Path.home() / "eyeloop/venv/bin/python"
GIB = 2**30
CEILING = 2 * GIB
DISK_FLOOR = 6 * GIB
EYE_INPUT = Path("data/derived/messages.json")
CAPS = {"toys": 240, "pilot": 240, "main": 600, "eye": 120}
SCRIPTS = tuple(f"scripts/tr1611_{part}.py" for part in ("clauses", "packets", "run"))
LIBPROC = ctypes.CDLL("/usr/lib/libproc.dylib")


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def utc():
    return datetime.now(timezone.utc).isoformat()


def write(path, value):
    tmp = WORK / "tmp" / f"{path.name}.writing"
    tmp.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False)+"\n")
    tmp.replace(path)


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":"), sort_keys=True).encode()).hexdigest()


def pin(path):
    p = Path(path)
    data = p.read_bytes()
    return dict(path=str(p), bytes=len(data), sha256=sha256(data).hexdigest())


def start():
    return read(OUT / "START.json")["start_uptime_seconds"]


def check_time():
    t = awake()-start()
    if t >= 7200:
        raise TimeoutError("7,200 s hard awake limit")
    return t


def checkpoint(name, **fields):
    row = dict(utc=utc(), awake_seconds=round(check_time(), 3),
               free_bytes=shutil.disk_usage(WORK).free, **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), row["awake_seconds"], flush=True)


def configure():
    for path in (OUT, WORK / "tmp", WORK / "cache"):
        path.mkdir(parents=True, exist_ok=True)
    ignore = WORK / ".gitignore"
    if not ignore.exists():
        ignore.write_text("*\n")
    scratch = str((WORK / "tmp").resolve())
    os.environ.update(TMPDIR=scratch, TMP=scratch, TEMP=scratch,
                      XDG_CACHE_HOME=str((WORK / "cache").resolve()), PYTHONDONTWRITEBYTECODE="1")
    for name in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "BLIS", "RAYON"):
        os.environ[f"{name}_NUM_THREADS"] = "1"
    os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    if REPLAY and not (OUT / "START.json").exists():
        write(OUT / "START.json", dict(start_utc=utc(), start_uptime_seconds=awake(),
                                       hard_awake_seconds=7200))


def run_child(stage):
    t = check_time()
    free = shutil.disk_usage(WORK).free
    if free < DISK_FLOOR:
        raise OSError(f"{stage} cannot launch below 6 GiB free disk")
    if t+CAPS[stage]+120 > 7200:
        raise TimeoutError(f"{stage} lacks its full child allocation plus closeout time")
    checkpoint(f"{stage.upper()}_START", status="RUNNING", disk_before_launch_bytes=free)
    launched = awake()
    status = None
    peak = 0
    watchdog = None
    log = WORK / "tmp" / f"{stage}.log"
    buffer = ctypes.create_string_buffer(256)
    with log.open("w") as stream:
        proc = subprocess.Popen([str(PYTHON), "-B", __file__, "worker", stage],
                                stdout=stream, stderr=subprocess.STDOUT)
        try:
            while True:
                pid, status, usage = os.wait4(proc.pid, os.WNOHANG)
                if pid:
                    break
                status = None
                size = LIBPROC.proc_pidinfo(proc.pid, 4, 0, buffer, len(buffer))
                if size >= 16:
                    peak = max(peak, int.from_bytes(buffer.raw[8:16], "little"))
                if peak >= CEILING or awake()-launched >= CAPS[stage]:
                    watchdog = "memory" if peak >= CEILING else "time"
                    proc.kill()
                    _, status, usage = os.wait4(proc.pid, 0)
                    break
                time.sleep(0.075)
        finally:
            if status is None:
                proc.kill()
                proc.wait()
            else:
                proc.returncode = os.waitstatus_to_exitcode(status)
    peak = max(peak, usage.ru_maxrss)
    if peak >= CEILING:
        watchdog = "memory"
    result = dict(status="PASS" if proc.returncode == 0 and watchdog is None else "STOP",
                  returncode=proc.returncode, watchdog=watchdog, reaped=True, peak_rss_bytes=peak,
                  cpu_seconds=usage.ru_utime+usage.ru_stime, child_cap_seconds=CAPS[stage],
                  child_awake_seconds=round(awake()-launched, 6))
    checkpoint(f"{stage.upper()}_END", **result)
    if result["status"] != "PASS":
        raise RuntimeError(f"{stage} stopped. {log.read_text()[-3500:]}")


def protocol():
    src = read(SOURCE_RECEIPT)
    paths = [b["body"] for b in src["books"]]
    assert all(pin(item["path"]) == item for item in paths)
    reference = read(GEOMETRY.with_name("PROTOCOL.json"))
    assert pin(GEOMETRY) == reference["geometry"]
    refs = {r["path"]: r for r in reference["code_pins"]}
    assert all(pin(path) == refs[path] for path in PRIOR_CODE)
    plan = dict(
        frozen_utc=utc(), public_read_allowlist=str(EYE_INPUT), public_file_read_before_freeze=False,
        model="Pre-move read at floor(83*a/27), 27 injective readers, common reset, shared right actions",
        phase="If T fixes old site minus one, physical destination is old site minus one. Phase is site plus depth.",
        source="1279 T(q=.75), pinned selected S3 repair, two opened works per language alternated; no source screening",
        format=dict(cards=N, letters=A, readers=READERS, lengths=L, order=NAMES),
        pins=[pin(path) for path in (*SCRIPTS, *PRIOR_CODE, SOURCE_RECEIPT, GEOMETRY)]+paths,
        toy="Exhaust small supplied keys by literal push and independently compare prefix-tuple and bitmask clauses",
        count=dict(cutoff=CUTOFF, units="Distinct glyphs with at least one strict-new triple",
                   sightings="One per (pre-edge ciphertext-prefix node, glyph). Zero-based depths.",
                   pair="Empty two-domain intersection; report glyphs and clause count at same cutoff",
                   triple="All pairs compatible, all three incompatible; union of minimal connecting paths",
                   strict="Exclude a triple if any pair clause for the glyph has edge set contained in it",
                   width="For each emitted pair or strict triple edge set, count distinct glyphs with a clause contained in it. Report max ceil(glyphs/edges) and witness."),
        seeds=dict(pilot="1611000000+1000*language_index+i, i=0..3 each",
                   main="1611100000+1000*language_index+i, i=0..23 each",
                   offsets=dict(reset=10000, W4=20000, C0nd=30000, shuffle=40000),
                   languages=LANGUAGES, book_index="i%2"),
        laws=dict(PURE="All 27 pure +1 pull rotations, automatically no-double on floor readers",
                  W4="Exact 1279 wide_key with floor readers, row0 pure and each other row exactly four perturbation sites, reject rows breaking any of the 729 possible letter transitions",
                  C0nd="Exact 1279 C0nd with floor readers, all 27 uniform full rows independently conditioned on all 729 possible letter transitions; row0 is free"),
        pairing="Same projected letters, floor readers and independently seeded reset across encoding laws; ignore sampler-provided reset",
        pilot=dict(pairs=8, arms=["W4", "PURE"], minimum_W4_nonzero=6, require_all_PURE_zero=True,
                   require_all_planted_clauses_and_round_trips=True, failure="Stop; no main/Eye"),
        main=dict(pairs_per_language=24, arms=["W4", "C0nd", "SHUFFLE"],
                  shuffle="One per W4 parent. Independently reshuffle each suffix as a multiset; retain exact prefix, reject any adjacent double including prefix boundary and unchanged body.",
                  fixed_prefix_lengths=SHUFFLE_PREFIXES, cap_per_body=MAX_SHUFFLE_TRIES,
                  complete_required_before_eye=True, exact_oracle_check_every_packet=True),
        eye=dict(attempts=1, key_fit=False, copy_fit=False, statistic="Same single scan yields primary and paired descriptive counts, exported clauses, and their optional width witness",
                 rank="For each reference, inclusive lower=(1+#<=Eye)/(n+1), upper=(1+#>=Eye)/(n+1); report both and min(1,2*min(lower,upper)). Keep all 24 per cell.",
                 handoff="Primary positive and Eye strictly outside both C0nd ranges on the same side, each inclusive two-sided rank <= .10; W4 and shuffle placement descriptive."),
        runtime=dict(child_caps_seconds=CAPS, child_rss_bytes=CEILING, workers=1,
                     disk_floor_bytes=DISK_FLOOR, no_recovery_gate_credit=True))
    write(OUT / "PROTOCOL.json", plan)


def checked_protocol():
    plan = read(OUT / "PROTOCOL.json")
    assert all(pin(r["path"]) == r for r in plan["pins"])
    return plan


def practice(pilot):
    corpus = books()
    rows, exemplar, hashes, source_hashes = [], None, set(), set()
    for language in LANGUAGES:
        for i in range(4 if pilot else 24):
            text, reset, base, book, source = trial_material(corpus, language, i, pilot)
            text_hash = digest(text)
            assert text_hash not in source_hashes
            source_hashes.add(text_hash)
            w4_cipher = None
            for arm in ("W4", "PURE") if pilot else ("W4", "C0nd", "SHUFFLE"):
                if arm == "SHUFFLE":
                    cipher, attempts = shuffle(w4_cipher, base)
                else:
                    pulls, attempts = moves(arm, base)
                    cipher = encrypt(text, reset, pulls, READERS)
                    if arm == "W4":
                        w4_cipher = cipher
                check_geometry(cipher)
                ciphertext_hash = digest(cipher)
                assert ciphertext_hash not in hashes, ("Repeated ciphertext", language, i, arm)
                hashes.add(ciphertext_hash)
                result = scan(cipher, N, READERS, CUTOFF)
                cross_check(cipher, N, READERS, CUTOFF, result, covariance=pilot)
                metrics = summarize(result)
                clause_hash = digest(export_packet(result))
                checked = None
                if arm != "SHUFFLE":
                    checked, _ = physical_and_decode(cipher, text, reset, pulls, READERS, result)
                if pilot and arm == "W4" and metrics["primary"] and exemplar is None:
                    exemplar = dict(language=language, index=i, cipher=cipher, format=export_packet(result))
                rows.append(dict(language=language, index=i, arm=arm, source_seed=base, book=book,
                                 source=source, text_sha256=text_hash, reset_sha256=digest(reset),
                                 ciphertext_sha256=ciphertext_hash, clauses_sha256=clause_hash,
                                 checked_planted_clauses=checked, draw_attempts=attempts, **metrics))
    out = dict(rows=rows, distinct_source_packets=len(source_hashes), packets=len(rows),
               oracle_matches=len(rows), planted_round_trips=sum(r["arm"] != "SHUFFLE" for r in rows))
    if pilot:
        w4_positive = sum(r["primary"] > 0 for r in rows if r["arm"] == "W4")
        pure_zero = sum(r["primary"] == r["pairs"] == r["triples"] == 0
                        for r in rows if r["arm"] == "PURE")
        status = "PASS" if w4_positive >= 6 and pure_zero == 8 else "PILOT_STOP"
        if exemplar:
            write(OUT / "PRACTICE_EXAMPLE.json", exemplar)
        checkpoint("PILOT", status=status, W4_positive=w4_positive, pure_zero=pure_zero, **out)
    else:
        checkpoint("MAIN", status="COMPLETE", **out)


def score_eye():
    assert not REPLAY
    assert read(OUT / "PILOT.json")["status"] == "PASS"
    main = read(OUT / "MAIN.json")
    assert main["status"] == "COMPLETE" and len(main["rows"]) == 144
    attempt = OUT / "EYE_ATTEMPT.json"
    assert not attempt.exists(), "Only one public measurement is authorized"
    checkpoint("EYE_ATTEMPT", status="ONE_KEY_FREE_COUNT", input=str(EYE_INPUT))
    inp = read(EYE_INPUT)["messages"]
    cipher = [inp[name]["values"][1:] for name in NAMES]
    assert tuple(map(len, cipher)) == L
    result = scan(cipher, N, READERS, CUTOFF)
    score = summarize(result)
    width = pack_width(result)
    payload = export_packet(result)
    # Only export the edge identifiers required to replay actual clauses. An edge's
    # representative (body, depth) also identifies its full public prefix.
    used = {edge for family in ("pairs", "triples") for clause in payload[family] for edge in clause["edges"]}
    payload["edges"] = [e for e in payload["edges"] if e["id"] in used]
    write(OUT / "EYE_CLAUSES.json", payload)
    ranks = []
    observed = score["primary"]
    for language in LANGUAGES:
        for arm in ("W4", "C0nd", "SHUFFLE"):
            values = [r["primary"] for r in main["rows"] if (r["language"], r["arm"]) == (language, arm)]
            assert len(values) == 24
            lower, upper = sum(x <= observed for x in values), sum(x >= observed for x in values)
            n = len(values)
            ranks.append(dict(language=language, arm=arm, min=min(values), max=max(values), counts=values,
                              lower_matches=lower, upper_matches=upper,
                              lower_rank=[1+lower, n+1], upper_rank=[1+upper, n+1],
                              two_sided_rank=[min(n+1, 2*(1+min(lower, upper))), n+1]))
    free = [r for r in ranks if r["arm"] == "C0nd"]
    separated = all(observed < r["min"] for r in free) or all(observed > r["max"] for r in free)
    handoff = observed > 0 and separated and all(10*r["two_sided_rank"][0] <= r["two_sided_rank"][1]
                                               for r in free)
    checkpoint("EYE", status="COMPLETE", **score, width_witness=width, ranks=ranks,
               handoff_numbered_fact=handoff, clause_sha256=digest(payload))


def worker(stage):
    checked_protocol()
    if stage == "toys":
        checkpoint("TOYS", status="PASS", **stage_toys())
    elif stage == "pilot":
        assert read(OUT / "TOYS.json")["status"] == "PASS"
        practice(True)
    elif stage == "main":
        assert read(OUT / "PILOT.json")["status"] == "PASS"
        practice(False)
    else:
        assert stage == "eye"
        score_eye()


def run():
    checked_protocol()
    for stage in ("toys", "pilot", "main"):
        if not (OUT / f"{stage.upper()}_END.json").exists():
            run_child(stage)
        assert read(OUT / f"{stage.upper()}_END.json")["status"] == "PASS"
        if stage == "pilot" and read(OUT / "PILOT.json")["status"] != "PASS":
            checkpoint("STOP", status="PILOT_STOP", eye_attempted=False)
            return
    if not REPLAY and not (OUT / "EYE_END.json").exists():
        run_child("eye")


if __name__ == "__main__":
    configure()
    if sys.argv[1:] == ["freeze"]:
        assert not (OUT / "PROTOCOL.json").exists()
        protocol()
    elif sys.argv[1:] == ["run"]:
        run()
    elif len(sys.argv) == 3 and sys.argv[1] == "worker":
        worker(sys.argv[2])
    else:
        raise SystemExit("Use freeze or run")
