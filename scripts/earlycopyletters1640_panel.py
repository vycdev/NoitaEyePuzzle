"""Freeze, pack, run and grade the single-worker step 1640 practice panel."""

from collections import Counter
from ctypes import CDLL
from hashlib import file_digest, sha256
import os
from pathlib import Path
from random import Random
import re
import resource
import shutil
import subprocess
import sys
from time import process_time, sleep
import unicodedata

from earlycopyletters1640_checker import precheck, witness_check
from earlycopyletters1640_rules import CopyRules, at
from fm1577_common import GIB, LENGTHS, PYTHON, ROOT, awake, draw_row, encrypt, read, utc, write
from pf1474_select import GUARDS

WORK = ROOT / "generated/earlycopyletters1640"
OUT = ROOT / "results/earlycopyletters_1640_20261122"
ASSETS = WORK / "assets"
ARCHIVE = ROOT.parent / "NoitaEyePuzzle/generated/sf1593/assets"
CUTS = (86, 89, 103, 88, 119, 108, 103, 104, 99)
SOURCES = {
    "EN0": "results/near_class_replication_20261025/generated/sources/pg1400.txt",
    "FI0": "results/near_class_replication_20261025/generated/sources/pg11940.txt",
    "EN1": "data/reference_texts/kalevala_english_pg5186.txt",
    "FI1": "data/reference_texts/kalevala_finnish_pg7000.txt",
}
PAIRS = (("EN0", "FI0"), ("EN1", "FI1"))
ARMS = ("lazy", "early")
READERS = [29*x//27 for x in range(27)]
OPENING = 56
COPY = 20
CAP = 120


def pin(path):
    with path.open("rb") as stream:
        digest = file_digest(stream, "sha256").hexdigest()
    return dict(path=str(path.relative_to(ROOT)), bytes=path.stat().st_size, sha256=digest)


def stage_clock(stage, **fields):
    row = read(OUT / "START.json")
    spent = awake() - row["monotonic"]
    assert spent < row["hard_awake_seconds"], "Hard measured-awake deadline"
    record = dict(utc=utc(), awake_seconds=spent, **fields)
    write(OUT / f"{stage}.json", record)
    print(stage, round(spent, 3), fields.get("status", ""), flush=True)


def disk_check():
    free = shutil.disk_usage(WORK).free
    assert free >= 6*GIB
    return free


def packet_path(label):
    return WORK / "inputs" / f"{label}.json"


def answer_path(label):
    return WORK / "checker" / f"{label}.json"


def copies_geometry():
    spans = []
    for base in (0, 3, 6):
        ends = [CUTS[base]-1, CUTS[base+1], CUTS[base+2]+1]
        for k in (0, 1):
            i, j = base+k, base+k+1
            spans.extend(((f"opening:{i}-{j}", i, 0, j, 0, OPENING),
                          (f"tail:{i}-{j}", i, ends[k]-COPY, j, ends[k+1]-COPY, COPY)))
    return spans


def configure():
    CDLL(None).pthread_set_qos_class_self_np(9, 0)
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


def freeze():
    assert sum(CUTS) == 899 and sum(LENGTHS) == 1027
    assert not (OUT / "FREEZE.json").exists()
    scores = read(ROOT / "results/cribsteer29_1590_20261122/SCORER_1520.json")
    assets = []
    for spec in scores["score_tables"]:
        name = Path(spec["path"]).name
        if not (ASSETS / name).exists():
            shutil.copyfile(ARCHIVE / name, ASSETS / name)
        local = pin(ASSETS / name)
        assert all(local[k] == spec[k] for k in ("bytes", "sha256"))
        assets.append(local)
    script_dir = ROOT / "scripts"
    filenames = ("earlycopyletters1640_panel.py", "earlycopyletters1640_checker.py",
                 "earlycopyletters1640_rules.py", "earlycopyletters1640_worker.py",
                 "lg1603_worker.py", "cp1589_worker.py", "wd1579_lazy.py", "sc1409_sat.py",
                 "pf1474_select.py", "lf1458_grade.py", "lr1434_score.py", "fm1577_common.py")
    write(OUT / "FREEZE.json", dict(
        utc=utc(), parent=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                                   text=True).strip(),
        scripts=[pin(script_dir / name) for name in filenames],
        protocol=pin(OUT / "PROTOCOL.md"), guards=pin(Path(GUARDS)), assets=assets,
        sources={label: pin(ROOT / path) for label, path in SOURCES.items()},
        geometry=copies_geometry(), cuts=CUTS, lengths=LENGTHS, readers=READERS,
        arms=ARMS, paired_panel=PAIRS, cap_awake_seconds=CAP, workers=1))


def seed(label, purpose):
    return int.from_bytes(sha256(f"Noita practice | EARLYCOPYLETTERS | 1640 | {label} | {purpose}"
                                 .encode()).digest(), "big")


def normalized(path):
    source = path.read_text(encoding="utf-8-sig")
    opening = re.search(r"(?im)^\*\*\* START OF .*\n", source)
    closing = re.search(r"(?im)^\*\*\* END OF ", source)
    assert opening and closing and opening.end() < closing.start()
    source = unicodedata.normalize("NFKD", source[opening.end():closing.start()].lower())
    source = "".join(x for x in source if not unicodedata.combining(x))
    return re.sub("[^a-z]+", " ", source).strip()


def body_sources(label):
    rng = Random(seed(label, "source"))
    corpus = normalized(ROOT / SOURCES[label])

    def sample(size, end_at_space=False):
        for _ in range(4096):
            start = rng.randrange(5000, len(corpus)-size-1000)
            if corpus[start-1] == " " and (not end_at_space or corpus[start+size-1] == " "):
                return corpus[start:start+size], start
        raise AssertionError("No source segment fits fixed geometry")

    texts, offsets = [], []
    alphabet = "abcdefghijklmnopqrstuvwxyz "
    for base in (0, 3, 6):
        ends = [CUTS[base]-1, CUTS[base+1], CUTS[base+2]+1]
        tails = [LENGTHS[base+k]-end+COPY for k, end in enumerate(ends)]
        opening, opening_start = sample(OPENING, True)
        tail, tail_start = sample(max(tails))
        for k, end in enumerate(ends):
            middle, middle_start = sample(end-COPY-OPENING, True)
            text = opening + middle + tail[:tails[k]]
            texts.append([alphabet.index(letter) for letter in text])
            offsets.append(dict(opening=opening_start, middle=middle_start, tail=tail_start))
    assert tuple(map(len, texts)) == LENGTHS
    return texts, offsets


def pack_plant(label, spans):
    text, offsets = body_sources(label)
    rng = Random(seed(label, "key"))
    successors = [set() for _ in READERS]
    for body in text:
        for left, right in zip(body, body[1:]):
            successors[left].add(right)
    crib = [body[:cut] + [None]*(len(body)-cut) for cut, body in zip(CUTS, text, strict=True)]
    for draw in range(1, 129):
        q, rows = rng.sample(range(29), 29), []
        for letter, following in enumerate(successors):
            for _ in range(4096):
                row = draw_row(rng, 29, "W4")
                if all((row[READERS[x]]+1) % 29 != READERS[letter] for x in following):
                    rows.append(row)
                    break
            else:
                raise AssertionError("No W4 row preserved distinct adjacent emissions")
        cipher = encrypt(text, q, rows, READERS)
        assert all(x != y for body in cipher for x, y in zip(body, body[1:]))
        guarded = CopyRules(cipher, spans)
        summary = guarded.summary(crib)
        if summary["useful_bridge_equalities"]:
            break
    else:
        raise AssertionError("No bridge equality in frozen key draw limit")
    packet = dict(n=29, a=27, sites=READERS, names=[], moves=[], lm="-", source_model="-",
                  ciphertext=cipher, crib=crib)
    key = dict(q=q, T=rows, plaintext=text)
    assert all(rule.holds(at(text)) for rule in guarded.projected)
    assert summary["direct_tie_known"] == 902
    assert witness_check(packet, spans, key) == 9
    write(answer_path(label), key)
    write(packet_path(label), packet)

    protected = [set(range(cut)) for cut in CUTS]
    for _, i, s, j, t, width in spans:
        protected[i].update(range(s, s+width))
        protected[j].update(range(t, t+width))
    rng = Random(seed(label, "shuffle"))
    control, changed = [], []
    for row, fixed, cut in zip(cipher, protected, CUTS, strict=True):
        free = [i for i in range(len(row)) if i not in fixed]
        original = [row[i] for i in free]
        for _ in range(4096):
            permuted = original[:]
            rng.shuffle(permuted)
            if permuted != original:
                break
        else:
            raise AssertionError("No actual control change")
        line = row[:]
        for i, value in zip(free, permuted, strict=True):
            line[i] = value
        assert all(line[i] == row[i] for i in fixed)
        assert Counter(line[cut:]) == Counter(row[cut:])
        changed.append(sum(x != y for x, y in zip(line, row, strict=True)))
        control.append(line)
    null = packet | {"ciphertext": control}
    write(packet_path(label+"-shuffle"), null)
    return dict(plant=pin(packet_path(label)), shuffle=pin(packet_path(label+"-shuffle")),
                answer=pin(answer_path(label)), source_offsets=offsets,
                accepted_key_draw=draw, exact_plant_bodies=9, plant_relations=summary,
                shuffle_relations=CopyRules(control, spans).summary(crib),
                changed_shuffle_glyphs=changed, protected_glyphs=list(map(len, protected)))


def pack():
    assert (OUT / "EXACT.json").is_file()
    assert read(OUT / "EXACT.json")["status"] == "PASS"
    cpu = process_time()
    freeze()
    spans = copies_geometry()
    write(WORK / "inputs" / "copies.json", spans)
    rows = {label: pack_plant(label, spans) for label in SOURCES}
    stage_clock("PACK", status="PASS", copies=pin(WORK / "inputs" / "copies.json"), cases=rows,
                worker_cpu_seconds=process_time()-cpu)


def environment():
    env = os.environ.copy()
    env.update({var: "1" for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                                    "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS")})
    env.update({var: str(WORK / "tmp") for var in ("TMPDIR", "TMP", "TEMP")})
    env.update(XDG_CACHE_HOME=str(WORK / "cache"), PYTHONDONTWRITEBYTECODE="1")
    return env


def run(label, arm):
    started = read(OUT / "START.json")
    assert awake()+CAP < started["monotonic"]+started["hard_awake_seconds"]
    language = label[:2].lower()
    base = WORK / "outputs" / f"{label}-{arm}"
    output, log_path = base.with_suffix(".json"), base.with_suffix(".log")
    assert not output.exists() and not log_path.exists()
    free = disk_check()
    with log_path.open("x") as log:
        launch_utc, launch = utc(), awake()
        stop = launch + CAP
        command = [PYTHON, "-B", ROOT / "scripts/earlycopyletters1640_worker.py",
                   packet_path(label), WORK / "inputs/copies.json", output, ASSETS,
                   language, arm, str(launch), str(stop)]
        proc = subprocess.Popen(command, cwd=ROOT, env=environment(),
                                stdout=log, stderr=subprocess.STDOUT)
        killed = False
        try:
            while True:
                pid, status, usage = os.wait4(proc.pid, os.WNOHANG)
                if pid:
                    break
                remaining = stop-awake()
                if remaining <= 0:
                    proc.kill()
                    killed = True
                    _, status, usage = os.wait4(proc.pid, 0)
                    break
                sleep(min(.25, remaining))
        except BaseException:
            proc.kill()
            os.wait4(proc.pid, 0)
            raise
        proc.returncode = os.waitstatus_to_exitcode(status)
    end = awake()
    if proc.returncode and not killed:
        raise RuntimeError(f"{label} {arm} worker failed: {log_path.read_text()[-3500:]}")
    raw = read(output) if output.exists() else {}
    on_time = raw.get("elapsed_seconds", float("inf")) <= CAP
    timed_status = raw.get("status") if on_time else None
    state = timed_status if timed_status in {"C1_PICK", "UNSAT"} else "TIME_CAP"
    result = {k: v for k, v in raw.items() if k not in ("witness", "certificate", "pool")}
    result.update(status=state, label=label, arm=arm, launch_utc=launch_utc,
                  inclusive_worker_awake_seconds=raw["elapsed_seconds"] if state != "TIME_CAP"
                  else min(CAP, end-launch), reaped_awake_seconds=end-launch,
                  worker_cpu_seconds=usage.ru_utime+usage.ru_stime, reaped_peak_rss_bytes=usage.ru_maxrss,
                  watchdog_kill=killed, free_disk_bytes=free,
                  sealed_output=pin(output) if output.exists() else None)
    print(label, arm, state, round(end-launch, 2), raw.get("endings_found", 0),
          result.get("counters", {}).get("terminal_rejections", 0), flush=True)
    return result


def grade(rows):
    rows = [dict(row) for row in rows]
    for row in rows:
        label = row["label"]
        output = row["sealed_output"]
        raw = read(ROOT / output["path"]) if output else {}
        if output:
            assert pin(ROOT / output["path"]) == output
        packet = read(packet_path(label))
        spans = read(WORK / "inputs/copies.json")
        for field in ("witness", "certificate"):
            if raw.get(field):
                assert witness_check(packet, spans, raw[field]) == 9
        row.update(exact_replayed_bodies=9 if raw.get("witness") else 0,
                   false_selection=False, qualifies=False, residuals=[], correct=None)
        if label.endswith("-shuffle"):
            row["completed_silent"] = row["status"] == "UNSAT" and not raw.get("endings_found", 0)
            row["false_selection"] = row["status"] == "C1_PICK"
            continue
        # Withheld truth stays in the evaluator until the entire stage is sealed.
        truth = read(answer_path(label))
        assert witness_check(packet, spans, truth) == 9
        if row["status"] == "C1_PICK":
            assert raw["certificate"] is not None
            text = raw["certificate"]["plaintext"]
            residuals = [(m+1, i+1) for m, (observed, expected) in
                         enumerate(zip(text, truth["plaintext"], strict=True))
                         for i, (x, y) in enumerate(zip(observed, expected, strict=True)) if x != y]
            qualifies = 1027-len(residuals) >= 1007
            row.update(correct=1027-len(residuals), qualifies=qualifies, false_selection=not qualifies,
                       residuals=residuals, equivalent_residuals=len(residuals),
                       examples=[render(text[m][CUTS[m]:]) for m in range(9)] if qualifies else [])
    return rows


def render(letters):
    return "".join("abcdefghijklmnopqrstuvwxyz "[x] for x in letters)


def comparison(grades, labels):
    indexed = {(row["label"], row["arm"]): row for row in grades}
    gains, losses = [], []
    for label in labels:
        lazy, early = (indexed[label, arm] for arm in ARMS)
        if lazy["qualifies"] and not early["qualifies"]:
            losses.append(label)
        if early["qualifies"] and (not lazy["qualifies"] or
                2*early["inclusive_worker_awake_seconds"] <= lazy["inclusive_worker_awake_seconds"]):
            gains.append(label)
    return dict(gains=gains, losses=losses, passed=bool(gains) and not losses)


def run_stage(name, labels):
    stage_clock(f"{name}_START", status="RUNNING", labels=labels, free_disk_bytes=disk_check())
    rows = [run(label, arm) for label in labels for arm in ARMS]
    stage_clock(f"{name}_SEAL", status="SEALED", rows=rows)
    sealed = read(OUT / f"{name}_SEAL.json")
    grades = grade(sealed["rows"])
    pair = PAIRS[0] if name == "PILOT" else PAIRS[1]
    decision = comparison(grades, pair)
    silent = {arm: sum(row.get("completed_silent", False) for row in grades if row["arm"] == arm)
              for arm in ARMS}
    decision["completed_silent"] = silent
    decision["handoff"] = name == "CONFIRM" and decision["passed"] and all(x == 4 for x in silent.values())
    stage_clock(name, status="PASS" if decision["passed"] else "STOP", grades=grades, decision=decision)
    return decision


def main():
    configure()
    mode, = sys.argv[1:]
    if mode == "exact":
        stage_clock("EXACT_START", status="RUNNING", free_disk_bytes=disk_check())
        cpu, began = process_time(), awake()
        rows = precheck()
        stage_clock("EXACT", status="PASS", cases=len(rows), rows=rows,
                    stage_awake_seconds=awake()-began, worker_cpu_seconds=process_time()-cpu)
    elif mode == "pack":
        stage_clock("PACK_START", status="RUNNING", free_disk_bytes=disk_check())
        pack()
    else:
        assert mode == "panel" and (OUT / "PACK.json").is_file()
        pilot = run_stage("PILOT", PAIRS[0])
        if pilot["passed"]:
            labels = (*(label+"-shuffle" for label in PAIRS[0]),
                      *PAIRS[1], *(label+"-shuffle" for label in PAIRS[1]))
            run_stage("CONFIRM", labels)
        else:
            stage_clock("CONFIRM", status="NOT_RUN_PILOT_RULE", decision=dict(handoff=False),
                        planned_controls_per_arm=4, attempted_controls_per_arm=0)


if __name__ == "__main__":
    main()
