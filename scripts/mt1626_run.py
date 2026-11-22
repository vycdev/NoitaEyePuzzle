"""Serial stages, frozen gates, and compact receipts for Noita step 1626."""

from datetime import UTC, datetime
from hashlib import sha256
import json
import os
from pathlib import Path
import resource
import shutil
import signal
import subprocess
import sys
import time

from mt1626_packets import (
    ARMS, FRAMING, LANGUAGES, MAX_TRIES, OPENINGS, PAIRS, PREDECESSOR, PUBLIC, SEEDS,
    SHUFFLE_PREFIXES, SOURCES, WINS, canonical, panel, precheck, public_packet, read_prose,
)

WORK = Path("generated/mt1626")
OUT = Path("results/matchtouch83_1626_20261122")
CODE = [Path(f"scripts/mt1626_{stem}.py") for stem in ("match", "packets", "run")]
CAPS = {"PRECHECK": 180, "PILOT": 300, "CONFIRM": 900, "PUBLIC": 25}
MIN_DISK = 6 * 2**30
HARD_LIMIT, CLOSEOUT_RESERVE, START_ALLOWANCE = 7200, 120, 24


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def read(path):
    return json.loads(path.read_bytes())


def receipt(name):
    return OUT / f"{name}.json"


def stamp():
    recorded = read(receipt("START"))["awake_ns"] / 1e9
    return dict(utc=datetime.now(UTC).isoformat(), awake_seconds=round(awake() - recorded + START_ALLOWANCE, 6),
                disk_free_bytes=shutil.disk_usage(WORK).free)


def write(name, value):
    data = canonical(value) + b"\n"
    assert len(data) <= 2**20
    with receipt(name).open("xb") as out:
        out.write(data)


def pin(path):
    data = path.read_bytes()
    return dict(path=str(path), bytes=len(data), sha256=sha256(data).hexdigest())


def stage_status(stage):
    checkpoint = read(receipt(f"{stage}_CHECKPOINT"))
    if checkpoint["state"] == "PASS":
        assert checkpoint["result"] == pin(receipt(stage))
    return checkpoint["state"]


def freeze():
    state = stamp()
    assert stage_status("PRECHECK") == "PASS"
    assert state["disk_free_bytes"] >= MIN_DISK
    assert state["awake_seconds"] < HARD_LIMIT - CLOSEOUT_RESERVE
    assert not receipt("FREEZE").exists()
    parent = read(PREDECESSOR)
    assert parent["framing"] == FRAMING and parent["public"]["path"] == str(PUBLIC)
    read_prose()  # Pin verification only. No source offsets have been drawn.
    precheck_code = read(receipt("PRECHECK_CHECKPOINT"))["code"]
    assert precheck_code == [pin(path) for path in CODE]
    write("FREEZE", dict(
        **stamp(), step=1626, software=dict(python=sys.version, code=precheck_code),
        framing=FRAMING, predecessor=pin(PREDECESSOR), precheck=pin(receipt("PRECHECK")),
        source=dict(books=SOURCES, opening_tree=OPENINGS, normalization="lowercase NFKD, remove combining marks, "
                    "collapse non-a-z runs to spaces, space=26",
                    recipe="T q=.75 opening tree from step 1616, no S3 copy projection; one draw per body before "
                           "copying branch parents, disjoint branch letters at each fork",
                    book_selection="index modulo two within each language"),
        priors=dict(W4="row zero pure, other rows uniform exact-four support with uniform derangement on it, "
                       "conditioned on no-double at floor readers",
                    FREE="all 27 rows independent uniform pull permutations conditional on the same no-double rule",
                    PURE="all rows pure advance", SHUFFLE="W4 parent's suffix permutations, per-body counts and "
                         "fixed prefix, reject duplicates of original and adjacent repeats including boundary",
                    shuffle_prefix_lengths=SHUFFLE_PREFIXES, rejection_attempts_per_row=MAX_TRIES),
        panels=dict(arms=ARMS, languages=LANGUAGES, pairs_per_language=PAIRS, strict_free_wins_per_language=WINS,
                    seeds=SEEDS, seeds_rule="stage base + 1000*language index + pair index; offsets reset +10000, "
                    "W4 +20000, FREE +30000, SHUFFLE +40000",
                    rule="Complete controls, all planted positive cuts and held-out empty domains pass physical replay, "
                         "all pure scores zero; ties do not count as wins; stop on either failed stage"),
        statistic=dict(rule="Largest Hall deficit over all trie nodes, on nonempty glyph domains only; "
                       "smallest first-encounter ancestor ID on ties",
                       observations="Deduplicate (before-emission prefix, outgoing glyph); keep depths 0 through 32. "
                       "Path ends before the sighting's outgoing emission edge.",
                       slots="Intersect (reader+edge-distance) mod 83 for each sighting of a glyph",
                       baseline="Count empty domains separately as single-glyph cuts, no addition to Hall deficit",
                       proof="Feasible matching and Hall subset at each ancestor, raw prefix replay, "
                             "each positive plant cut graded on its own exact physical glyph/edge guard"),
        public=dict(path=str(PUBLIC), attempts=1, framing="body values[1:] in step 1616 order",
                    prereqs="Both power gates pass and PUBLIC child cap plus closeout reserve remains",
                    handoff="Positive maximum Hall deficit lies within both pooled W4 ranges inclusive and below "
                            "both pooled FREE and both pooled SHUFFLE minima strictly. Pool pilot and confirmation "
                            "per language and arm. Otherwise record without adding a fact.",
                    prior_information="Step 1616 framing and reader layout, public opening tree, and fact 61's "
                                      "short repeated-glyph observations. No public glyph values or copy chart used "
                                      "for synthetic stages.",
                    unexamined_prediction="Maximum nonempty-domain Hall deficit at a public prefix under depth 32, "
                                          "with a finite matched-control comparison"),
        runtime=dict(child_caps_seconds=CAPS, disk_floor_bytes=MIN_DISK, single_thread=True, reaped_children=True,
                     hard_awake_seconds=HARD_LIMIT, start_allowance_seconds=START_ALLOWANCE,
                     closeout_reserve_seconds=CLOSEOUT_RESERVE),
    ))


def check_frozen():
    frozen = read(receipt("FREEZE"))
    assert frozen["software"]["code"] == [pin(path) for path in CODE]
    assert frozen["precheck"] == pin(receipt("PRECHECK"))
    assert frozen["predecessor"] == pin(PREDECESSOR)
    assert frozen["framing"] == FRAMING and frozen["public"]["path"] == str(PUBLIC)


def worker(stage, deadline):
    def check():
        if awake() >= deadline:
            raise TimeoutError(f"{stage} awake cap")
    check()
    if stage == "PRECHECK":
        result = precheck(check)
    else:
        check_frozen()
        if stage in PAIRS:
            if stage == "CONFIRM":
                assert stage_status("PILOT") == "PASS"
            result = panel(stage, check)
        else:
            assert stage == "PUBLIC" and stage_status("PILOT") == stage_status("CONFIRM") == "PASS"
            write("PUBLIC_ATTEMPT", dict(**stamp(), path=str(PUBLIC)))
            result = public_packet(check, read(receipt("PILOT")), read(receipt("CONFIRM")))
    check()
    write(stage, result)


def reap_with_cap(child, remaining):
    def expire(_signum, _frame):
        raise TimeoutError("Child stage cap")

    previous = signal.signal(signal.SIGALRM, expire)
    try:
        signal.setitimer(signal.ITIMER_REAL, max(remaining, 0.000001))
        child.wait()
    except TimeoutError:
        pass
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)
        if child.returncode is None:
            child.kill()
            child.wait()
    return child.returncode


def launch(stage):
    before = stamp()
    assert not receipt(stage).exists() and not receipt(f"{stage}_CHECKPOINT").exists()
    if stage != "PRECHECK":
        check_frozen()
    for prerequisite in {"CONFIRM": ["PILOT"], "PUBLIC": ["PILOT", "CONFIRM"]}.get(stage, []):
        assert stage_status(prerequisite) == "PASS"
    cap = CAPS[stage]
    if before["disk_free_bytes"] < MIN_DISK or before["awake_seconds"] + cap + CLOSEOUT_RESERVE > HARD_LIMIT:
        write(f"{stage}_CHECKPOINT", dict(before=before, after=stamp(), cap=cap, state="RESOURCE_STOP"))
        return
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1",
               MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1",
               TMPDIR=str(WORK.resolve()), TMP=str(WORK.resolve()), TEMP=str(WORK.resolve()),
               XDG_CACHE_HOME=str(WORK.resolve()))
    started = awake()
    logpath = WORK / f"{stage}.log"
    with logpath.open("xb") as log:
        child = subprocess.Popen([sys.executable, "-B", __file__, "worker", stage, str(started + cap)],
                                 stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, env=env)
        exit_code = reap_with_cap(child, started + cap - awake())
    elapsed = awake() - started
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    if exit_code != 0 or elapsed > cap:
        state = "FAILED_OR_CAPPED"
    elif stage in PAIRS and not read(receipt(stage))["gate"]:
        state = "POWER_STOP"
    else:
        state = "PASS"
    after = stamp()
    write(f"{stage}_CHECKPOINT", dict(
        before=before, after=after, cap=cap, state=state, child_reaped=True, child_exit=exit_code,
        child_awake_seconds=round(elapsed, 6), child_cpu_seconds=round(usage.ru_utime + usage.ru_stime, 6),
        child_peak_rss_bytes=usage.ru_maxrss, code=[pin(path) for path in CODE],
        result=pin(receipt(stage)) if receipt(stage).exists() else None,
        tail=logpath.read_text(errors="replace")[-4000:] if state == "FAILED_OR_CAPPED" else "",
    ))
    print(stage, state, round(elapsed, 3))


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    if action == "freeze":
        freeze()
    elif action == "worker":
        worker(args[0], float(args[1]))
    elif action in CAPS:
        launch(action)
    else:
        raise ValueError(action)
