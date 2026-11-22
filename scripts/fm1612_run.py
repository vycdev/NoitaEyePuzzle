"""Freeze and run the serial FORKMASK83 benchmark and gated public count."""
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

from fm1612_filter import partition
from fm1612_practice import check_toys, count_case, mask_case, material
from tr1611_clauses import scan
from tr1611_packets import (
    CUTOFF, GEOMETRY, LANGUAGES, L, MAX_SHUFFLE_TRIES, N, NAMES, READERS, SHUFFLE_PREFIXES,
    books, read,
)

WORK = Path("generated/fm1612")
OUT = Path("results/forkmask83_1612_20261122")
PYTHON = Path.home() / "eyeloop/venv/bin/python"
PUBLIC = Path("data/derived/messages.json")
PRIOR = Path("results/triplereturn83_1611_20261122/PROTOCOL.json")
OWN_CODE = tuple(Path(f"scripts/fm1612_{part}.py") for part in ("filter", "practice", "run"))
DISK_FLOOR, RSS_CEILING = 6 * 2**30, 2 * 2**30
HARD_CAP, CLOSEOUT_RESERVE = 7200, 180
CAPS = dict(toys=120, mask_pilot=180, mask_confirm=240, count_pilot=120,
            count_confirm=600, eye=30)


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def utc():
    return datetime.now(timezone.utc).isoformat()


def write(name, content):
    scratch = WORK / "tmp" / f"{name}.writing"
    scratch.write_text(json.dumps(content, indent=2, sort_keys=True, allow_nan=False) + "\n")
    scratch.replace(OUT / f"{name}.json")


def digest(content):
    return sha256(json.dumps(content, separators=(",", ":"), sort_keys=True).encode()).hexdigest()


def pin(path):
    data = Path(path).read_bytes()
    return dict(path=str(path), bytes=len(data), sha256=sha256(data).hexdigest())


def clock_check():
    elapsed = awake() - read(OUT / "START.json")["start_uptime_seconds"]
    if elapsed >= HARD_CAP:
        raise TimeoutError("7,200-second awake cap")
    return elapsed


def stamp():
    return dict(utc=utc(), awake_seconds=round(clock_check(), 3),
                free_bytes=shutil.disk_usage(WORK).free)


def freeze():
    assert not (OUT / "PROTOCOL.json").exists()
    pinned = read(PRIOR)
    assert pinned["count"]["cutoff"] == CUTOFF and tuple(pinned["format"]["readers"]) == READERS
    assert all(pin(p["path"]) == p for p in pinned["pins"])
    write("PROTOCOL", dict(
        **stamp(), predecessor_commits=["dbab8c573", "97a181ba3"],
        pins=[pin(p) for p in (*OWN_CODE, PRIOR)] + pinned["pins"],
        deck=dict(n=N, readers=READERS, lengths=L, body_order=NAMES, cutoff=CUTOFF),
        framing="Pinned opened 1279 repaired S3/T(q=.75), two books per language alternated",
        seeds=dict(mask_pilot=1612000000, mask_confirm=1612100000, count_confirm=1612200000,
                   count_pilot="same inputs as mask_pilot",
                   base_rule="stage base + 1000*language_index (EN 0, FI 1) + packet index",
                   reset_offset=10000, W4_offset=20000, C0nd_offset=30000, shuffle_offset=40000),
        pairs=dict(
            baseline_A="Both sightings of the glyph on at least one common message",
            extension_B="A plus incompatible pairs with incomparable pre-emission histories",
            other="Comparable prefixes without co-occurrence stay outside both arms",
            edges="Symmetric difference of root paths, IDs name child prefixes",
            phase="site + depth, because pure advance sends old site s to s-1",
            duplicate_key=["glyph", "edge set"],
            subsumption="Mark a fork clause when some A clause for the same glyph has a subset of its edges",
            guard="Reject only when all of its path edges are specified and forbid the glyph"),
        proposal=dict(
            fork_edges=16, max_wrong_masks=32, min_wrong_masks=16, proposal_attempts=256,
            edit_edges=16, edits_per_edge=2, seed_offset=50000,
            scope="Union of first 16 edges of each body path leaving each branching node; fix before scan",
            law="Sample up to 16 distinct selected movable edges without replacement; replace two touched glyphs at each by two uniformly sampled glyphs outside its true set. Specify all selected edges, even empty ones",
            uniqueness="Keep first distinct changed proposals; no clause-driven selection; artificial masks only"),
        masks=dict(
            pilot_n_per_language=4, confirm_n_per_language=8, min_A_survivors=8,
            min_pilot_additional=2, pilot_min_total=6, pilot_min_each_language=2,
            confirm_ratio=[1, 5], confirm_min_each_language=6,
            pure="Matched pure-advance geometry, same source and reset, zero raw fork clauses in both stages",
            all_true_required=True, stop_on_mismatch_or_true_key_rejection=True,
            min_wrong_masks_required_each_packet=True),
        count=dict(
            measure="Distinct glyphs with at least one unique fork clause not subsumed by A",
            arms=["W4", "C0nd"], probe_order="After mask confirmation",
            pilot_n_per_language=4, min_pilot_strict=7, both_languages=True,
            confirm_n_per_language=24, min_confirm_strict_each=18,
            tie="Not a strict win; direction frozen from passing pilot",
            paired="Same source and reset naming", shuffle="Pinned opening-preserving W4 suffix shuffle",
            shuffle_prefixes=SHUFFLE_PREFIXES, shuffle_draw_cap=MAX_SHUFFLE_TRIES),
        eye=dict(
            input=str(PUBLIC), attempts=1, prerequisite="Both mask stages and both count control stages pass",
            read="Same pinned public framing, strip one leading value, emit only frozen statistic/ranks",
            ranks="Add-one inclusive lower and upper ranks against each language and arm; shuffle descriptive",
            numbered_fact="Only if positive and strictly outside both C0nd full ranges on the same side, enabling a concrete conditional clause-filter handoff"),
        runtime=dict(child_stage_awake_caps_seconds=CAPS, hard_awake_seconds=HARD_CAP,
                     closeout_reserve_seconds=CLOSEOUT_RESERVE, disk_floor_bytes=DISK_FLOOR,
                     child_rss_ceiling_bytes=RSS_CEILING, worker_processes=1),
    ))


def verify_protocol():
    plan = read(OUT / "PROTOCOL.json")
    assert all(pin(p["path"]) == p for p in plan["pins"])
    return plan


def stage(name, run):
    started = stamp()
    end = min(awake() + CAPS[name], ACTIVE_DEADLINE)
    cpu = time.process_time()

    def check():
        clock_check()
        if awake() >= end:
            raise TimeoutError(f"{name} reached its frozen awake limit")

    check()
    print(name, started["utc"], flush=True)
    try:
        result = run(check)
        check()
    except Exception as error:
        write(name.upper(), dict(**stamp(), start=started, status="ERROR",
                                 error=f"{type(error).__name__}: {error}"))
        raise
    write(name.upper(), dict(**stamp(), start=started, stage_cpu_seconds=time.process_time() - cpu, **result))
    print(name, result["status"], flush=True)
    return result


def mask_panel(check, plan, corpus, pilot):
    name = "mask_pilot" if pilot else "mask_confirm"
    cfg = plan["masks"]
    n = cfg["pilot_n_per_language"] if pilot else cfg["confirm_n_per_language"]
    source_hashes, rows, fixture = set(), [], None

    def take_fixture(value):
        nonlocal fixture
        if fixture is None:
            fixture = value

    for language in LANGUAGES:
        for i in range(n):
            check()
            row, text, reset = material(corpus, language, i, plan["seeds"][name])
            text_hash = digest(text)
            assert text_hash not in source_hashes
            source_hashes.add(text_hash)
            row.update(text_sha256=text_hash, reset_sha256=digest(reset), **mask_case(
                text, reset, row["seed"], plan["proposal"], digest,
                save_fixture=take_fixture if not pilot and fixture is None else None))
            a, additional = row["A_survivors"], row["incremental_rejections"]
            rate_check = (additional >= cfg["min_pilot_additional"] if pilot else
                          additional * cfg["confirm_ratio"][1] >= a * cfg["confirm_ratio"][0])
            row["has_enough_masks"] = row["wrong_masks"] >= plan["proposal"]["min_wrong_masks"]
            row["qualifies"] = row["has_enough_masks"] and a >= cfg["min_A_survivors"] and rate_check
            rows.append(row)
    assert len({row[tag] for row in rows for tag in ("ciphertext_sha256", "pure_sha256")}) == 2*len(rows)
    if not pilot:
        previous = read(OUT / "MASK_PILOT.json")["rows"]
        assert source_hashes.isdisjoint(row["text_sha256"] for row in previous)
    qualifying = {lang: sum(r["qualifies"] for r in rows if r["language"] == lang) for lang in LANGUAGES}
    count_checks = (sum(qualifying.values()) >= cfg["pilot_min_total"]
                    and min(qualifying.values()) >= cfg["pilot_min_each_language"] if pilot
                    else min(qualifying.values()) >= cfg["confirm_min_each_language"])
    pure_zero = sum(r["pure_counts"]["fork"] + r["pure_counts"]["fork_subsumed"] == 0 for r in rows)
    passed = count_checks and pure_zero == len(rows) and all(r["has_enough_masks"] for r in rows)
    if passed and not pilot:
        assert fixture is not None
        write("FIXTURE", fixture)
    return dict(status="PASS" if passed else "STOP", qualifying=qualifying, pure_zero=pure_zero,
                all_true_survive=True, rows=rows)


def count_panel(check, plan, corpus, pilot, prior_direction=None):
    name = "mask_pilot" if pilot else "count_confirm"
    cfg = plan["count"]
    n = cfg["pilot_n_per_language"] if pilot else cfg["confirm_n_per_language"]
    rows = []
    mask_pilot = read(OUT / "MASK_PILOT.json")["rows"]
    previous = mask_pilot if pilot else mask_pilot + read(OUT / "MASK_CONFIRM.json")["rows"]
    old_sources = {r["text_sha256"] for r in previous}
    current_sources = set()
    for li, language in enumerate(LANGUAGES):
        for i in range(n):
            check()
            row, text, reset = material(corpus, language, i, plan["seeds"][name])
            text_hash, reset_hash = digest(text), digest(reset)
            assert text_hash not in current_sources
            current_sources.add(text_hash)
            arms = count_case(text, reset, row["seed"], not pilot, digest)
            if pilot:
                paired = mask_pilot[li*n+i]
                assert (paired["text_sha256"], paired["reset_sha256"]) == (text_hash, reset_hash)
                assert paired["ciphertext_sha256"] == arms["W4"]["ciphertext_sha256"]
                assert paired["distinct_strict_fork_glyphs"] == arms["W4"]["distinct_strict_fork_glyphs"]
            else:
                assert text_hash not in old_sources
            delta = arms["W4"]["distinct_strict_fork_glyphs"] - arms["C0nd"]["distinct_strict_fork_glyphs"]
            rows.append(dict(**row, text_sha256=text_hash, reset_sha256=reset_hash,
                             arms=arms, delta_W4_minus_C0nd=delta))

    def direction_counts(direction):
        return {lang: sum(direction*r["delta_W4_minus_C0nd"] > 0 for r in rows if r["language"] == lang)
                for lang in LANGUAGES}

    counts = {str(direction): direction_counts(direction) for direction in (1, -1)}
    ties = sum(r["delta_W4_minus_C0nd"] == 0 for r in rows)
    if pilot:
        direction = next((d for d in (1, -1) if sum(counts[str(d)].values()) >= cfg["min_pilot_strict"]
                          and min(counts[str(d)].values()) > 0), None)
        passed = direction is not None
    else:
        direction = prior_direction
        passed = min(counts[str(direction)].values()) >= cfg["min_confirm_strict_each"]
    return dict(status="PASS" if passed else "STOP", direction=direction, wins=counts,
                ties=ties, rows=rows)


def public_count(check, count_confirm):
    assert not (OUT / "EYE_ATTEMPT.json").exists()
    for stage_name in ("MASK_PILOT", "MASK_CONFIRM", "COUNT_PILOT", "COUNT_CONFIRM"):
        assert read(OUT / f"{stage_name}.json")["status"] == "PASS"
    check()
    write("EYE_ATTEMPT", dict(**stamp(), path=str(PUBLIC), operation="One key-free count"))
    data = read(PUBLIC)["messages"]
    cipher = [data[name]["values"][1:] for name in NAMES]
    assert tuple(map(len, cipher)) == L and all(0 <= g < N for row in cipher for g in row)
    observed = partition(scan(cipher, N, READERS, CUTOFF)).glyph_count
    ranks = []
    for lang in LANGUAGES:
        for arm in ("W4", "C0nd", "SHUFFLE"):
            values = [r["arms"][arm]["distinct_strict_fork_glyphs"]
                      for r in count_confirm["rows"] if r["language"] == lang]
            assert len(values) == 24
            ranks.append(dict(
                language=lang, arm=arm, reference_n=len(values), minimum=min(values), maximum=max(values),
                lower_rank=[1+sum(v <= observed for v in values), 1+len(values)],
                upper_rank=[1+sum(v >= observed for v in values), 1+len(values)]))
    free = [r for r in ranks if r["arm"] == "C0nd"]
    separated = all(observed < r["minimum"] for r in free) or all(observed > r["maximum"] for r in free)
    return dict(status="PASS", observed_count=observed, ranks=ranks, fact_eligible=observed > 0 and separated)


def worker(deadline):
    global ACTIVE_DEADLINE
    ACTIVE_DEADLINE = deadline
    plan = verify_protocol()
    stage("toys", lambda check: dict(status="PASS", **check_toys(check)))
    corpus = books()
    for pilot in (True, False):
        name = "mask_pilot" if pilot else "mask_confirm"
        masks = stage(name, lambda check: mask_panel(check, plan, corpus, pilot))
        if masks["status"] != "PASS":
            write("STOP", dict(**stamp(), stage=name, eye_attempted=False))
            return
    if awake() + CAPS["count_pilot"] + CAPS["count_confirm"] + CAPS["eye"] >= deadline:
        write("STOP", dict(**stamp(), stage="count", reason="Insufficient frozen allocation",
                           eye_attempted=False))
        return
    cp = stage("count_pilot", lambda check: count_panel(check, plan, corpus, True))
    if cp["status"] != "PASS":
        write("STOP", dict(**stamp(), stage="count_pilot", eye_attempted=False))
        return
    cc = stage("count_confirm", lambda check: count_panel(check, plan, corpus, False, cp["direction"]))
    if cc["status"] != "PASS":
        write("STOP", dict(**stamp(), stage="count_confirm", eye_attempted=False))
        return
    stage("eye", lambda check: public_count(check, cc))


def supervise():
    clock_check()
    assert not (OUT / "LAUNCH.json").exists()
    initial = stamp()
    if initial["free_bytes"] < DISK_FLOOR:
        raise OSError("Worker cannot launch below 6 GiB free space")
    started = awake()
    cap = min(sum(CAPS.values()) + 30, HARD_CAP - initial["awake_seconds"] - CLOSEOUT_RESERVE)
    if cap < CAPS["toys"] + CAPS["mask_pilot"] + CAPS["mask_confirm"]:
        raise TimeoutError("Insufficient hard-budget allocation for the primary mask panels")
    deadline = started + cap
    write("LAUNCH", dict(**initial, worker_cap_seconds=cap))
    libproc = ctypes.CDLL("/usr/lib/libproc.dylib")
    buffer = ctypes.create_string_buffer(256)
    peak, stopped = 0, None
    with (WORK / "tmp" / "worker.log").open("w") as log:
        proc = subprocess.Popen([str(PYTHON), "-B", __file__, "worker", str(deadline)],
                                stdout=log, stderr=subprocess.STDOUT)
        status = None
        try:
            while True:
                pid, code, usage = os.wait4(proc.pid, os.WNOHANG)
                if pid:
                    status = code
                    break
                size = libproc.proc_pidinfo(proc.pid, 4, 0, buffer, len(buffer))
                if size >= 16:
                    peak = max(peak, int.from_bytes(buffer.raw[8:16], "little"))
                if peak >= RSS_CEILING or awake() >= deadline:
                    stopped = "rss" if peak >= RSS_CEILING else "time"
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
    worker_status = "PASS" if proc.returncode == 0 and stopped is None and peak < RSS_CEILING else "ERROR"
    write("WORKER", dict(**stamp(), status=worker_status, reaped=True, watchdog=stopped,
                         worker_peak_rss_bytes=peak, worker_awake_seconds=awake()-started,
                         worker_cpu_seconds=usage.ru_utime+usage.ru_stime,
                         supervisor_cpu_seconds=time.process_time(), returncode=proc.returncode))
    print((WORK / "tmp" / "worker.log").read_text(), end="")
    if worker_status != "PASS":
        raise SystemExit(1)


def configure():
    tmp = str((WORK / "tmp").resolve())
    os.environ.update(TMPDIR=tmp, TMP=tmp, TEMP=tmp, PYTHONDONTWRITEBYTECODE="1",
                      XDG_CACHE_HOME=str((WORK / "cache").resolve()))
    for name in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "BLIS", "RAYON"):
        os.environ[f"{name}_NUM_THREADS"] = "1"
    os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)


if __name__ == "__main__":
    configure()
    if sys.argv[1:] == ["freeze"]:
        freeze()
    elif sys.argv[1:] == ["run"]:
        supervise()
    elif len(sys.argv) == 3 and sys.argv[1] == "worker":
        worker(float(sys.argv[2]))
    else:
        raise SystemExit("Use freeze or run")
