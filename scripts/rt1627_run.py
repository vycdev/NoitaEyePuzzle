"""Freeze, precheck and compile the anonymous step 1627 catalogue."""

from dataclasses import asdict, replace
from datetime import UTC, datetime
from hashlib import sha256
from itertools import product
import json
import os
from pathlib import Path
from random import Random
import resource
import shutil
import signal
import subprocess
import sys
import time

from rt1627_model import A, GAPS, N, READERS, candidates, construct, footprint, restricted_growth
from rt1627_verify import backward_oracle, check_witness, rename, replay, sparse_from_pulls, whole_deck_oracle


OUT = Path("results/returnties83_1627_20261122")
WORK = Path("generated/rt1627")
CODE = [Path("scripts") / f"rt1627_{part}.py" for part in ("model", "verify", "run")]
HARD_LIMIT, CLOSEOUT_RESERVE = 7200, 120
MIN_DISK, MEMORY_LIMIT = 6 << 30, 4 << 30
CAPS = {"PRECHECK": 120, "COMPILE_PILOT": 90, "COMPILE_TOTAL": 600,
        "PANEL_PILOT": 180, "CONFIRMATION": 360, "PUBLIC": 25}
REPLAY_SEED = 16270083


def packed(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode() + b"\n"


def path(name):
    return OUT / (name + ".json")


def read(name):
    return json.loads(path(name).read_bytes())


def write(name, result):
    raw = packed(result)
    assert len(raw) <= 1 << 20
    with path(name).open("xb") as out:
        out.write(raw)


def pin(file):
    raw = file.read_bytes()
    return dict(path=str(file), bytes=len(raw), sha256=sha256(raw).hexdigest())


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def stamp():
    return dict(utc=datetime.now(UTC).isoformat(), awake_seconds=round(awake() - read("START")["awake_origin_seconds"], 6),
                disk_free_bytes=shutil.disk_usage(WORK).free)


def freeze():
    before = stamp()
    assert before["disk_free_bytes"] >= MIN_DISK
    assert before["awake_seconds"] < HARD_LIMIT - CLOSEOUT_RESERVE
    write("FREEZE", dict(
        before=before, after=stamp(), step=1627, python=sys.version, code=[pin(p) for p in CODE],
        model=dict(card_sites=N, alphabet=A, floor_readers=READERS, arbitrary_start=True,
                   order="emit, move each card from s to s-1 mod 83, apply letter-specific site permutation",
                   W4="at most four moved sites including identity", FREE="any fixed permutation per letter",
                   adjacency="row sends its emitting card outside all 27 readers",
                   hidden="all intervening letters and glyphs free; execute every update"),
        compiler=dict(gaps=GAPS, footprints=[footprint(d) for d in GAPS],
                      enumeration="restricted-growth strings in lexicographic order within ascending gap; p[0]=p[3]",
                      skips="only impossible observed adjacent repeats; no additional generic prefilter",
                      verifier="independent physical replay; each surviving table row requires a checked W4-tied "
                               "impossibility plus replayed W4-untied and FREE-tied witnesses on the same layout and footprint",
                      caps="90 awake seconds in pilot, 600 including pilot overall; continue only on a checked entry",
                      capped_or_unchecked="no entry", table_frozen_before_packets=True),
        panels=dict(
            pairs_per_language={"PILOT": 4, "CONFIRMATION": 8},
            seed_bases={"PILOT": 1627000000, "CONFIRMATION": 1627100000},
            seeds_rule="stage base + 1000*language index (en=0, fi=1) + zero-based pair index; "
                       "reset +10000, W4 +20000, FREE +30000, SHUFFLE +40000",
            source_and_deck_recipe=pin(Path("scripts/mt1626_packets.py")),
            recipe="alternating the two pinned local books per language, T opening tree q=.75, nine bodies, "
                   "pair shares source, layout, lengths, initial deck and opening geometry; use the "
                   "predecessor's W4 and FREE row priors with the common no-double rule; one count-preserving "
                   "W4 suffix shuffle per pair at the predecessor's fixed prefix lengths",
            denominators="all complete windows with return at d and allowed retained pattern; count once per "
                         "(gap, zero-based start, full glyph prefix through final retained sighting) even when shared by bodies; "
                         "report eligible and hits by gap and endpoint truth for plants, unavailable truth for shuffle",
            selection="all such windows, no ranking or choice after inspection; compare pooled hits / eligible across gaps",
            gates="all arms eligible; W4 strictly higher than each paired FREE and SHUFFLE in at least "
                  "2/4 pilot and 5/8 confirmation pairs in each language; no W4 true-tie hits and every explicit "
                  "legal W4 same-letter return must miss; stop on incorrect witness or failed gate",
        ),
        public=dict(
            path="data/derived/messages.json", framing="values[1:] in predecessor order", attempts=1,
            prereqs="both panels pass with enough awake time left; drop public first",
            rule="frozen lookup only; require a replayable hit and a rate strictly above the maximum confirmation "
                 "rate separately for FREE and SHUFFLE in each language",
            output="body coordinates, pattern, proof identifier, layout, move assumptions, integration witness "
                   "and endpoint inequalities for lanes 1 and 2; append a controlled Eye fact only on pass",
            prior="fact 61 return gaps as described in the task, floor layout, predecessor length and opening framing",
            unexamined_prediction="whether verified endpoint exclusions are present and beat the matched null ranges",
        ),
        runtime=dict(caps=CAPS, memory_limit_bytes=MEMORY_LIMIT, min_disk_bytes=MIN_DISK,
                     hard_limit=HARD_LIMIT, closeout_reserve=CLOSEOUT_RESERVE,
                     worker_threads=1, start=pin(path("START"))),
        controls=dict(replay_seed=REPLAY_SEED,
                      tiny_oracles="exhaustive whole decks versus backwards site traces over every key and history",
                      tiny_cases=((5, (0, 2), 4, 5), (5, (0, 2), 7, 0), (5, (0, 2), 7, 2), (5, (0,), 4, 4)),
                      renaming="g -> (7*g + 19) mod 83"),
    ))


def toy_witness(item, size, readers, gap, pattern, tied):
    width, letters, pulls = item
    reset = tuple(range(size))
    moves = sparse_from_pulls(pulls, size)
    emitted = replay(reset, letters, moves, readers, width)
    assert rename(emitted[:3] + emitted[gap:]) == pattern
    assert (letters[0] == letters[gap]) == tied
    return dict(width=width, letters=letters, moves=moves, reset=reset, emissions=emitted)


def known_key_controls(check):
    rng = Random(REPLAY_SEED)
    reports = []
    pattern = (0, 1, 2, 0, 3, 4)
    for gap in GAPS:
        check()
        tied = construct(gap, pattern, tied=True)
        pulls = []
        for row in tied.moves:
            origins = {target: source for source, target in row}
            pulls.append(tuple((origins.get(site, site) + 1) % N for site in range(N)))
        prefix = tuple(rng.randrange(A) for _ in range(12))
        suffix = tuple(rng.randrange(A) for _ in range(12))
        reset = tied.reset
        for letter in reversed(prefix):
            reset = tuple(reset[pulls[letter].index(site)] for site in range(N))
        stream = prefix + tied.letters + suffix
        deck, emitted = reset, []
        for letter in stream:
            emitted.append(deck[READERS[letter]])
            deck = tuple(deck[site] for site in pulls[letter])
        assert tuple(emitted) == replay(reset, stream, tied.moves, READERS, 4)
        assert rename([emitted[len(prefix) + time] for time in footprint(gap)]) == pattern
        renamed = replace(tied, reset=tuple((7 * g + 19) % N for g in tied.reset))
        renamed_output = check_witness(renamed, gap, pattern, READERS, 4, True)
        original = check_witness(tied, gap, pattern, READERS, 4, True)
        assert renamed_output == tuple((7 * g + 19) % N for g in original)
        reports.append(dict(gap=gap, pattern=pattern, characters=len(stream),
                            witness=asdict(tied), extended_emissions_sha256=sha256(packed(emitted)).hexdigest()))
    return reports


def precheck(check):
    reports = []
    exact = []
    for size, readers, gap, max_width in ((5, (0, 2), 4, 5), (5, (0, 2), 7, 0),
                                          (5, (0, 2), 7, 2), (5, (0,), 4, 4)):
        check()
        keys, answers, counts = whole_deck_oracle(size, readers, gap, max_width, check)
        other_keys, other_widths, other_counts = backward_oracle(size, readers, gap, max_width, check)
        assert keys == other_keys and counts == other_counts
        assert {rel: value[0] for rel, value in answers.items()} == other_widths
        panels = [(tied, pattern) for tied, pattern in product((False, True), candidates(gap))
                  if max(pattern) < size]
        assert set(answers) <= set(panels)
        reports.append(dict(sites=size, readers=readers, gap=gap, max_width=max_width,
                            complete_keys=keys, full_letter_histories=keys * len(readers) ** (gap + 3),
                            matching_letter_histories=sum(counts.values()), graded_relations=len(panels),
                            verdicts=[(tied, pattern, other_widths.get((tied, pattern)), counts[tied, pattern])
                                      for tied, pattern in panels]))
        exact.append(answers)
    _, pure, narrow, one_reader = exact
    failure = min(pattern for tied, pattern in pure
                  if not tied and (True, pattern) not in pure and (True, pattern) in narrow)
    full_width_failure, full_width_positive = (0, 1, 2, 0, 1, 3), (0, 1, 2, 0, 1, 2)
    assert (True, full_width_failure) not in one_reader and (True, full_width_positive) in one_reader
    return dict(
        status="PASS", oracles=reports,
        nontrivial_failure=dict(sites=5, readers=(0, 2), gap=7, pattern=failure, tie_possible_width_zero=False,
                                untied=toy_witness(pure[False, failure], 5, (0, 2), 7, failure, False),
                                tied=toy_witness(narrow[True, failure], 5, (0, 2), 7, failure, True)),
        one_reader_cycle=dict(sites=5, readers=(0,), gap=4, width=4, impossible=full_width_failure,
                              positive=toy_witness(one_reader[True, full_width_positive], 5, (0,), 4,
                                                   full_width_positive, True)),
        known_key=known_key_controls(check),
    )


def compile_pilot(check):
    # Independent enumeration uses arbitrary labels followed by relabelling.
    tied_patterns = {rename((0, x, y, 0, z, w)) for x, y, z, w in product(range(5), repeat=4)}
    allowed = {p for p in tied_patterns if p[0] != p[1] != p[2] and p[3] != p[4] != p[5]}
    assert len(tied_patterns) == 52 and len(allowed) == 15
    rows, per_gap = [], []
    for gap in GAPS:
        check()
        selected = tuple(candidates(gap))
        assert selected == tuple(sorted(allowed))
        assert tuple(p for p in restricted_growth() if p[0] == p[3]) == tuple(sorted(tied_patterns))
        for pattern in sorted(tied_patterns - allowed):
            assert construct(gap, pattern, tied=True) is None
        for pattern in selected:
            check()
            controls = []
            for arm, tied, width in (("W4_TIED", True, 4), ("W4_UNTIED", False, 4), ("FREE_TIED", True, N)):
                witness = construct(gap, pattern, tied=tied, unrestricted=arm == "FREE_TIED")
                assert witness is not None
                check_witness(witness, gap, pattern, READERS, width, tied)
                largest = max(map(len, witness.moves))
                assert (largest > 4) == (arm == "FREE_TIED")
                controls.append(dict(arm=arm, moved_sites=largest, sha256=sha256(packed(asdict(witness))).hexdigest()))
            rows.append(dict(gap=gap, pattern=pattern, verdict="TIED_W4_SAT", controls=controls))
        per_gap.append(dict(gap=gap, return_patterns=len(tied_patterns), adjacent_skips=len(tied_patterns - allowed),
                            resolved=len(selected), untested=0))
    return dict(status="NO_CHECKED_ENTRY", counts=per_gap, patterns=rows, catalogue=[], cap_count=0)


def verify_freeze():
    protocol = read("FREEZE")
    assert protocol["code"] == [pin(p) for p in CODE] and protocol["runtime"]["start"] == pin(path("START"))


def worker(stage, deadline):
    try:
        resource.setrlimit(resource.RLIMIT_AS, (MEMORY_LIMIT, MEMORY_LIMIT))
        memory = "RLIMIT_AS and peak RSS guard"
    except (OSError, ValueError):
        memory = "Darwin rejected RLIMIT_AS; peak RSS guard and controller RSS watchdog"

    def check():
        if awake() >= deadline:
            raise TimeoutError("Awake cap")
        if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss >= MEMORY_LIMIT:
            raise MemoryError("4 GiB child RSS cap")

    check()
    verify_freeze()
    if stage == "PRECHECK":
        result = precheck(check)
    else:
        before = read("PRECHECK_CHECKPOINT")
        assert before["state"] == "PASS" and before["result"] == pin(path("PRECHECK"))
        result = compile_pilot(check)
    check()
    write(stage, dict(result, memory_enforcement=memory))


def launch(stage):
    import psutil

    before, cap = stamp(), CAPS[stage]
    if before["disk_free_bytes"] < MIN_DISK or before["awake_seconds"] + cap + CLOSEOUT_RESERVE >= HARD_LIMIT:
        write(stage + "_CHECKPOINT", dict(before=before, after=stamp(), cap=cap, state="RESOURCE_STOP"))
        return False
    work = str(WORK.resolve())
    env = dict(os.environ, TMPDIR=work, TEMP=work, TMP=work, XDG_CACHE_HOME=work,
               PYTHONDONTWRITEBYTECODE="1", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1",
               VECLIB_MAXIMUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")
    env.pop("PYTHONOPTIMIZE", None)
    log = WORK / (stage + ".log")
    with log.open("xb") as stream:
        started = awake()
        deadline = started + cap
        child = subprocess.Popen([sys.executable, "-B", __file__, "worker", stage, str(deadline)],
                                 stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT, env=env)
        monitored = psutil.Process(child.pid)
        stop = None
        rss_sample = 0

        def watch(_signum, _frame):
            nonlocal stop, rss_sample
            try:
                rss_sample = max(rss_sample, monitored.memory_info().rss)
                if rss_sample >= MEMORY_LIMIT:
                    stop = "MEMORY_CAP"
                elif awake() >= deadline:
                    stop = "AWAKE_CAP"
                if stop:
                    os.kill(child.pid, signal.SIGKILL)
                else:
                    signal.setitimer(signal.ITIMER_REAL, min(1, max(0.000001, deadline - awake())))
            except (psutil.NoSuchProcess, ProcessLookupError):
                pass

        previous = signal.signal(signal.SIGALRM, watch)
        signal.setitimer(signal.ITIMER_REAL, min(1, max(0.000001, deadline - awake())))
        try:
            _, status, usage = os.wait4(child.pid, 0)
            child.returncode = os.waitstatus_to_exitcode(status)
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
            signal.signal(signal.SIGALRM, previous)
            if child.returncode is None:
                child.kill()
                child.wait()
    elapsed = awake() - started
    rss = max(rss_sample, usage.ru_maxrss)
    state = stop or ("PASS" if child.returncode == 0 and elapsed <= cap and rss < MEMORY_LIMIT else "FAILED_OR_CAPPED")
    write(stage + "_CHECKPOINT", dict(before=before, after=stamp(), cap=cap, state=state,
                                    child_awake_seconds=round(elapsed, 6), child_cpu_seconds=round(usage.ru_utime + usage.ru_stime, 6),
                                    child_peak_rss_bytes=rss, child_exit=child.returncode, child_reaped=True,
                                    log_tail=log.read_text(errors="replace")[-2500:] if state != "PASS" else "",
                                    result=pin(path(stage)) if path(stage).exists() else None))
    print(stage, state, round(elapsed, 6), flush=True)
    return state == "PASS"


def run():
    freeze()
    stage = "PRECHECK"
    if launch(stage):
        stage = "COMPILE_PILOT"
        if launch(stage):
            result = read(stage)
            assert result["status"] == "NO_CHECKED_ENTRY" and result["catalogue"] == []
            write("CATALOGUE", dict(**stamp(), entries=[], freeze=pin(path("FREEZE")), compilation=pin(path(stage))))
            write("STOP", dict(**stamp(), after_stage=stage, reason="No checked entry; every eligible pattern is tied-W4 feasible.",
                               skipped=["compile continuation", "practice pilot", "practice confirmation", "public lookup",
                                        "lane endpoint constraints", "Eye fact"],
                               public_packet_reads=0, practice_packets=0, recovery_gate_credit=0))
            return
    write("STOP", dict(**stamp(), after_stage=stage, reason="Precheck or compile child did not complete successfully.",
                       checkpoint=pin(path(stage + "_CHECKPOINT")), public_packet_reads=0, practice_packets=0, recovery_gate_credit=0))
    raise SystemExit(1)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "worker":
        worker(sys.argv[2], float(sys.argv[3]))
    else:
        run()
