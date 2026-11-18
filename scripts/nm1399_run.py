"""Run and verify NAMES83 on the hash-pinned synthetic DECK83 packets."""
from collections import Counter
from contextlib import closing
import ctypes
from datetime import datetime, timezone
import difflib
import hashlib
from itertools import islice, permutations
import json
import os
from pathlib import Path
import random
import re
import select
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
REPLAY = os.environ.get("NM1399_REPLAY")
if REPLAY and not re.fullmatch(r"[A-Za-z0-9_-]+", REPLAY):
    raise ValueError("invalid NM1399_REPLAY tag")
WORK = ROOT / "generated/nm1399"
BULK = WORK / "replays" / REPLAY if REPLAY else WORK
OUT = BULK / "receipts" if REPLAY else ROOT / "results/names83_1399_20261118"
SPARSE = ROOT / "results/sparse83_1397_20261118"
FREQ = ROOT / "generated/fq1395/inputs"
LANGUAGES = ("en", "fi")
GLYPHS = "abcdefghijklmnopqrstuvwxyz "
STAGE0_CAP = 1800
HARD_CAP = 10800
RESERVE = 120
GRACE = 10
RSS_CAP = 4 << 30
BRANCH_COUNT = 64
ROOT_CAP = 180
WRONG_SEEDS = {"en": 139908301, "fi": 139908302}
SUBSET_SEEDS = {"en": 139908351, "fi": 139908352}
TOY_SEED = 1397007
BUILD_ARGS = ["clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations", "-I", "scripts"]


def load(path):
    return json.loads(path.read_text())


def save(name, record):
    tmp = BULK / "tmp" / (name + ".json")
    tmp.write_text(json.dumps(record, indent=2, sort_keys=True, allow_nan=False) + "\n")
    tmp.replace(OUT / tmp.name)


def utc():
    return datetime.now(timezone.utc).isoformat()


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def age():
    return awake() - load(OUT / "START.json")["start_awake"]


def log(event, **fields):
    record = dict(event=event, utc=utc(), awake_seconds=age(), **fields)
    with (OUT / "CLOCK.jsonl").open("a") as f:
        f.write(json.dumps(record) + "\n")


def clock(event, limit=HARD_CAP, reserve=0):
    remaining = limit - age()
    log(event, remaining_seconds=remaining, reserved_seconds=reserve)
    if remaining < reserve:
        raise TimeoutError(f"{event}: {remaining:.2f}s remain, {reserve}s required")


def checkpoint(name, **fields):
    save(name, dict(utc=utc(), awake_seconds=age(), **fields))
    log(name + "_checkpoint", status=fields.get("status"))


def pin(path):
    with path.open("rb") as f:
        return dict(path=str(path.relative_to(ROOT)), bytes=path.stat().st_size,
                    sha256=hashlib.file_digest(f, "sha256").hexdigest())


def verify(path, expected):
    observed = pin(path)
    assert all(observed[k] == expected[k] for k in ("sha256", "bytes")), (observed, expected)
    return observed


def setup():
    if REPLAY and BULK.exists():
        raise FileExistsError(f"choose an unused NM1399_REPLAY tag: {REPLAY}")
    WORK.mkdir(exist_ok=True)
    (WORK / ".gitignore").write_text("*\n")
    for directory in (BULK / "tmp", BULK / "cache", BULK / "inputs", BULK / "outputs", OUT):
        directory.mkdir(parents=True, exist_ok=True)
    if not (OUT / "START.json").exists():
        save("START", dict(start_utc=utc(), start_awake=awake(), awake_cap=HARD_CAP,
                           stage0_awake_cap=STAGE0_CAP, workers=1, synthetic_only=True))
    for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                 "NUMEXPR_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[name] = "1"
    os.environ.update(TMPDIR=str(BULK / "tmp"), TMP=str(BULK / "tmp"), TEMP=str(BULK / "tmp"),
                      XDG_CACHE_HOME=str(BULK / "cache"),
                      CLANG_MODULE_CACHE_PATH=str(BULK / "cache/clang"))
    # Darwin QOS_CLASS_BACKGROUND. The native decoder also requests it.
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)


class ProcessUsage(ctypes.Structure):
    # Darwin rusage_info_v0. Only the current native child is sampled.
    _fields_ = [("uuid", ctypes.c_uint8 * 16)] + [(field, ctypes.c_uint64) for field in
        ("user", "system", "package_idle", "interrupts", "pageins", "wired", "resident",
         "physical", "start", "exit")]


def resident_bytes(pid):
    usage = ProcessUsage()
    if ctypes.CDLL(None).proc_pid_rusage(pid, 0, ctypes.byref(usage)) == 0:
        return usage.resident
    return 0


def run_child(args, tag, cap, limit):
    clock("before_" + tag, limit, cap + GRACE)
    started = awake()
    logfile = BULK / "tmp" / (tag + ".log")
    watchdog = memory_exceeded = False
    with logfile.open("w") as f, subprocess.Popen(
            [str(arg) for arg in args], cwd=ROOT, stdout=f, stderr=subprocess.STDOUT) as child:
        log("child_started", tag=tag, pid=child.pid, cap_seconds=cap, memory_cap_bytes=RSS_CAP)
        try:
            with closing(select.kqueue()) as queue:
                event = select.kevent(child.pid, filter=select.KQ_FILTER_PROC,
                                      flags=select.KQ_EV_ADD | select.KQ_EV_ONESHOT,
                                      fflags=select.KQ_NOTE_EXIT)
                try:
                    events = queue.control([event], 1, 0)
                    while not events:
                        remaining = cap + GRACE - (awake() - started)
                        watchdog = remaining <= 0
                        memory_exceeded = resident_bytes(child.pid) >= RSS_CAP
                        if watchdog or memory_exceeded:
                            break
                        events = queue.control([], 1, min(2, remaining))
                except ProcessLookupError:
                    pass
            if watchdog or memory_exceeded:
                try:
                    child.kill()
                except ProcessLookupError:
                    pass
            _, status, usage = os.wait4(child.pid, 0)
            child.returncode = os.waitstatus_to_exitcode(status)
        finally:
            if child.returncode is None:
                child.kill()
                child.wait()
            log("child_reaped", tag=tag, pid=child.pid, returncode=child.returncode)
    detail = dict(awake_seconds=awake() - started, returncode=child.returncode,
                  peak_rss_bytes=usage.ru_maxrss, memory_exceeded=memory_exceeded,
                  watchdog_timeout=watchdog)
    assert not memory_exceeded and usage.ru_maxrss <= RSS_CAP, detail
    if child.returncode and not watchdog:
        raise RuntimeError((tag, child.returncode, logfile.read_text()[-2000:]))
    return detail


def build_and_bind():
    old = load(SPARSE / "BUILD.json")
    pins = [verify(ROOT / old[k]["path"], old[k]) for k in ("sparse_source", "sparse_index")]
    dependency = load(ROOT / "results/freq83_1395_20261118/BUILD.json")["evaluation_dependency"]
    pins.append(verify(ROOT / dependency["path"], dependency))
    source = ROOT / "scripts/nm1399_decode.cpp"
    base = ROOT / pins[0]["path"]
    diff = OUT / "NAMES.diff"
    diff.write_text("".join(difflib.unified_diff(
        base.read_text().splitlines(True), source.read_text().splitlines(True),
        fromfile=pins[0]["path"], tofile=str(source.relative_to(ROOT)))))
    run_child([*BUILD_ARGS, source, "-o", BULK / "decode"], "build", 90, STAGE0_CAP)
    compiler = subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0]
    checkpoint("BUILD", status="PASS", baseline=pins, changed=pin(source), binary=pin(BULK / "decode"),
               compiler=compiler, flags=BUILD_ARGS, diff=pin(diff))

    frozen = load(SPARSE / "FREEZE.json")
    tables = {name: verify(ROOT / item["path"], item) for name, item in frozen["tables"].items()}
    deck = load(ROOT / "results/deck83_1366_20261117/STAGE0.json")
    packets = {}
    for lang in LANGUAGES:
        plant = next(item for item in deck["plants"] if item["language"] == lang)
        for name, field in ((lang + "75", "input"), (lang + "_answer", "answer")):
            packets[name] = verify(FREQ / (name + ".json"), plant[field])
    inputs = {}
    history = {}
    for lang in LANGUAGES:
        for suffix in ("100_600", "_round"):
            tag = lang + suffix
            receipt = SPARSE / ("SEAL_" + tag + ".json")
            seal = load(receipt)
            item = seal["files"][0]
            inputs[tag] = verify(ROOT / item["path"], item)
            history[tag] = pin(receipt)
    assert frozen["mode"] == "frequent"
    assert frozen["frontier_width"] == 20000 and frozen["frontier_bytes"] == 256 << 20
    assert frozen["readers"] == [3 * glyph for glyph in range(27)]
    checkpoint("FREEZE", status="PASS", model="L1249", exposed_synthetic_practice=True,
               tables=tables, plants=packets, inputs=inputs, historical_receipts=history,
               readers=frozen["readers"], lengths=frozen["lengths"], mode=frozen["mode"],
               frontier_width=frozen["frontier_width"], frontier_bytes=frozen["frontier_bytes"],
               memory_cap_bytes=RSS_CAP, regression_prefix_records=BRANCH_COUNT,
               wrong_seeds=WRONG_SEEDS, subset_seeds=SUBSET_SEEDS, subset_counts=[42, 21],
               toy_seed=TOY_SEED, budgets=dict(regression=300, toy=60, rounds=300, roots=ROOT_CAP,
               full=[600, 1800], wrong=600, subsets=600, partial_text=1200, moves=600),
               success="legal key, supplied information obeyed, exact all-message re-encryption; grade against plant")
    return tables, inputs


def packet_for(lang, known):
    packet = load(FREQ / (lang + "75.json"))
    truth = load(FREQ / (lang + "_answer.json"))
    if known == 100:
        packet["crib"] = truth["plaintext"]
    elif known == 0:
        packet["crib"] = [[None] * len(row) for row in packet["ciphertext"]]
    assert len(packet["ciphertext"]) == 9 and sum(map(len, packet["ciphertext"])) == 1027
    return packet, truth


def make_input(tag, cap, tables, packet=None, base=None, names=None, moves=None, stop_first=False):
    """Retarget the historical inputs or serialize the same prefix format."""
    if base is not None:
        records = (ROOT / base["path"]).read_text().splitlines()
        header = list(map(int, records[0].split()))
        n, a = header[:2]
        header[3] = cap
        records[0] = " ".join(map(str, header))
        records[1] = " ".join(["-1"] * n)
        for x in range(a):
            records[2 + x] = " ".join(map(str, (moves or {}).get(x, [-1] * n)))
        for i, record in enumerate(records):
            if Path(record).name in tables:
                records[i] = str(ROOT / tables[Path(record).name]["path"])
    else:
        n, a = packet["n"], packet["a"]
        ids = {(): 0}
        edges, observations = [], []
        for crib, cipher in zip(packet["crib"], packet["ciphertext"]):
            prefix = ()
            length = next((i for i, x in enumerate(crib) if x is None), len(crib))
            assert all(x is None for x in crib[length:])
            for i in range(length):
                x = crib[i]
                observations.append((ids[prefix], packet["readers"][x], cipher[i]))
                if i + 1 < length:
                    following = prefix + (x,)
                    if following not in ids:
                        ids[following] = len(ids)
                        edges.append((ids[prefix], ids[following], x))
                    prefix = following
        rows = [[n, a, 4, cap, int(stop_first), 1350, 0], [-1] * n]
        rows.extend((moves or {}).get(x, [-1] * n) for x in range(a))
        rows.extend([[len(ids), len(edges), len(observations)], *edges, *observations,
                     [0], [len(packet["ciphertext"])]])
        for crib, cipher in zip(packet["crib"], packet["ciphertext"]):
            rows.append([len(cipher), *cipher, *(-1 if x is None else x for x in crib)])
        records = [" ".join(map(str, row)) for row in rows]
        lang = packet["language"]
        records.extend([str(ROOT / tables[f"lm_{lang}.bin"]["path"]), "0", "-",
                        str(ROOT / tables[f"S_{lang}.bin"]["path"]), "20000", "- 0 frequent"])
    if names is not None:
        records.append(f"names {len(names)}")
        records.extend(f"{card} {glyph}" for card, glyph in sorted(names.items()))
    path = BULK / "inputs" / (tag + ".txt")
    path.write_text("\n".join(records) + "\n")
    return path


def read_jsonl(path):
    if path.is_file():
        with path.open() as f:
            return [json.loads(line) for line in f]
    return []


def run_native(tag, inp, cap, mode=None, limit=HARD_CAP - RESERVE):
    out = BULK / "outputs" / (tag + ".json")
    assert not out.exists(), out
    args = [BULK / "decode", inp, out]
    if mode:
        args.append(mode)
    child = run_child(args, tag, cap, limit)
    raw = load(out) if out.is_file() else {}
    root_path = Path(str(out) + ".root.json")
    root = load(root_path) if root_path.is_file() else None
    metrics = {k: v for k, v in raw.items() if not isinstance(v, (list, dict))}
    status = "WATCHDOG_CAPPED" if child["watchdog_timeout"] else raw["status"]
    elapsed = raw.get("elapsed_seconds", child["awake_seconds"])
    receipt = dict(status=status, cap_seconds=cap, child=child, native=metrics, root=root,
                   nodes_per_second=raw.get("nodes", 0) / elapsed,
                   files=[pin(inp), *[pin(path) for path in sorted(out.parent.glob(out.name + "*"))]])
    save("SEAL_" + tag, receipt)
    print(f"{tag} {status} {elapsed:.3f}s, {raw.get('nodes', 0)} nodes, "
          f"{raw.get('certified_completions', 0)} certificates", flush=True)
    return receipt, out


def legal_row(row, n, readers, x):
    identity = list(range(n))
    if sorted(row) != identity or (x == 0 and list(row) != identity):
        return False
    # An allowed nonidentity is a 3-cycle or two disjoint swaps.
    changed = [i for i, v in enumerate(row) if i != v]
    if len(changed) not in (0, 3, 4):
        return False
    if len(changed) == 4 and any(row[row[i]] != i for i in changed):
        return False
    return all((row[r] + 1) % n != readers[x] for r in readers)


def encrypt(packet, q, rows, text):
    cipher = []
    n, readers = packet["n"], packet["readers"]
    for message in text:
        deck = list(q)
        body = []
        for letter in message:
            body.append(deck[readers[letter]])
            deck = [deck[(site + 1) % n] for site in rows[letter]]
        cipher.append(body)
    return cipher


def decrypt(packet, q, rows):
    n = packet["n"]
    readers = {site: x for x, site in enumerate(packet["readers"])}
    initial = {glyph: site for site, glyph in enumerate(q)}
    updates = [{(old + 1) % n: new for new, old in enumerate(row)} for row in rows]
    text = []
    for cipher in packet["ciphertext"]:
        positions = initial.copy()
        body = []
        for glyph in cipher:
            letter = readers[positions[glyph]]
            body.append(letter)
            positions = {g: updates[letter][site] for g, site in positions.items()}
        text.append(body)
    return text


def physical(packet, key, text, names=None, moves=None):
    q, rows = key["q"], key["T"]
    n, a = packet["n"], packet["a"]
    assert sorted(q) == list(range(n)) and len(rows) == a
    assert all(legal_row(row, n, packet["readers"], x) for x, row in enumerate(rows))
    assert all(q[card] == glyph for card, glyph in (names or {}).items())
    assert all(rows[x] == row for x, row in (moves or {}).items())
    assert encrypt(packet, q, rows, text) == packet["ciphertext"]
    assert decrypt(packet, q, rows) == text
    for crib, body in zip(packet["crib"], text, strict=True):
        assert all(x is None or x == y for x, y in zip(crib, body, strict=True))


def grade(tag, receipt, out, packet, truth, names=None, moves=None):
    for item in receipt["files"]:
        verify(ROOT / item["path"], item)
    metadata = {item["rank"]: item for item in read_jsonl(Path(str(out) + ".certificates.jsonl"))}
    witnessed = read_jsonl(Path(str(out) + ".texts.jsonl"))
    assert len(metadata) == receipt["native"].get("distinct_texts", 0)
    assert len(witnessed) == min(1000, len(metadata))
    grades = []
    total = sum(map(len, packet["ciphertext"]))
    for item in witnessed:
        witness = item["witness"]
        text = witness["plaintext"]
        physical(packet, witness, text, names, moves)
        digest = hashlib.sha256(bytes(x for row in text for x in row)).hexdigest()
        meta = metadata[item["rank"]]
        assert meta["text_sha256"] == digest
        correct = sum(x == y for body, ref in zip(text, truth["plaintext"], strict=True)
                      for x, y in zip(body, ref, strict=True))
        grades.append(dict(rank=item["rank"], correct=correct, total=total, all_messages_exact=True,
                           exact_plaintext=correct == total, seconds=meta["seconds"],
                           text_sha256=digest, old4=meta["old4"]))
    best = max(grades, key=lambda row: row["correct"], default=None)
    result = dict(status=receipt["status"], native_certificates=receipt["native"].get("certified_completions", 0),
                  distinct_texts=len(metadata), verified_certificates=len(grades), best=best,
                  all_witness_grades=grades, known=sum(x is not None for row in packet["crib"] for x in row),
                  supplied_names=len(names or {}), supplied_moves=sorted(moves or {}),
                  supplied_move_letters=[GLYPHS[x] for x in sorted(moves or {})],
                  elapsed_seconds=receipt["native"].get("elapsed_seconds", receipt["child"]["awake_seconds"]),
                  cap_seconds=receipt["cap_seconds"], nodes=receipt["native"].get("nodes", 0),
                  nodes_per_second=receipt["nodes_per_second"], depth=receipt["native"].get("maximum_depth"),
                  peak_rss_bytes=receipt["child"]["peak_rss_bytes"])
    save("GRADE_" + tag, result)
    return result


def regression(tables, inputs):
    tag = "en100_unused_300"
    inp = make_input(tag, 300, tables, base=inputs["en100_600"])
    seal, out = run_native(tag, inp, 300, limit=STAGE0_CAP)
    historical = load(SPARSE / "SEAL_en100_600.json")
    ref = historical["root"]
    observed = seal["root"]
    assert seal["status"] == "CAPPED"
    for field in ("complete", "consistent", "counts_reconciled", "initial_rows", "rows",
                  "posting_ids", "universal_rows"):
        assert observed[field] == ref[field], field
    for a, b in zip(observed["passes"], ref["passes"], strict=True):
        assert {k: v for k, v in a.items() if k != "seconds"} == {k: v for k, v in b.items() if k != "seconds"}
    suffix = ".expansions.jsonl"
    artifact = next(item for item in historical["files"] if item["path"].endswith(suffix))
    with (ROOT / artifact["path"]).open("rb") as past, Path(str(out) + suffix).open("rb") as new:
        reference = list(islice(past, BRANCH_COUNT))
        actual = list(islice(new, BRANCH_COUNT))
    assert len(reference) == len(actual) == BRANCH_COUNT
    for i, (a, b) in enumerate(zip(actual, reference, strict=True), start=1):
        assert a == b, f"branch record {i} differs"
    return dict(records=BRANCH_COUNT, prefix_sha256=hashlib.sha256(b"".join(actual)).hexdigest(),
                historical_log_seal=artifact, initial_rows=sum(ref["initial_rows"]),
                root_rows=sum(ref["rows"]), all_pass_counts_match=True, nodes=seal["native"]["nodes"],
                nodes_per_second=seal["nodes_per_second"])


def toy(tables):
    tag = "toy_all_names"
    n, a = 7, 2
    identity = list(range(n))
    key = dict(q=[2, 4, 0, 6, 1, 3, 5], T=[identity, [0, 2, 5, 3, 4, 1, 6]])
    rng = random.Random(TOY_SEED)
    text = [[rng.randrange(a) for _ in range(30)] for _ in range(4)]
    packet = dict(n=n, a=a, readers=[0, 3], language="en", crib=text)
    packet["ciphertext"] = encrypt(packet, key["q"], key["T"], text)
    names = dict(enumerate(key["q"]))
    physical(packet, key, text, names)
    oracle = set()
    tested = 0
    for row in permutations(range(n)):
        if legal_row(row, n, packet["readers"], 1):
            tested += 1
            if encrypt(packet, key["q"], [identity, row], text) == packet["ciphertext"]:
                oracle.add(row)
    inp = make_input(tag, 60, tables, packet=packet, names=names)
    root, out = run_native(tag + "_root", inp, 60, "root-rows", STAGE0_CAP)
    groups = [set()]
    for line in Path(str(out) + ".rows").read_text().splitlines():
        if line:
            groups[-1].add(tuple(map(int, line.split())))
        else:
            groups.append(set())
    assert root["status"] == "ROOT_COMPLETE" and groups == [{tuple(identity)}, oracle, set()]
    assert len(oracle) == 1  # The solver retains a witness per distinct text.
    found, out = run_native(tag, inp, 60, limit=STAGE0_CAP)
    grade_row = grade(tag, found, out, packet, dict(plaintext=text), names)
    witnesses = read_jsonl(Path(str(out) + ".texts.jsonl"))
    assert found["status"] == "ALL" and grade_row["native_certificates"] == len(oracle)
    assert {tuple(row["witness"]["T"][1]) for row in witnesses} == oracle
    # Inspect the installed singletons for a strict subset as well.
    subset = {1: names[1], 6: names[6]}
    partial_inp = make_input("toy_subset_names", 60, tables, packet=packet, names=subset)
    partial, partial_out = run_native("toy_subset_names", partial_inp, 60, "root", STAGE0_CAP)
    assert partial["status"] == "ROOT_COMPLETE"
    domains = load(partial_out)["root_domains"]
    assert all(domains[a * n + card] == 1 << glyph for card, glyph in subset.items())
    return dict(permutations=5040, legal_move_rows=tested, surviving_rows=list(map(len, groups[:-1])),
                exact_certificates=len(oracle), subset_singletons=len(subset))


def case(tag, cap, tables, inputs, lang, known=100, names=None, moves=None, mode=None,
         limit=HARD_CAP - RESERVE, grade_output=True):
    packet, truth = packet_for(lang, known)
    physical(packet, truth["key"], truth["plaintext"])
    base_key = lang + ("100_600" if known == 100 else "_round")
    inp = make_input(tag, cap, tables, packet=packet, base=inputs[base_key] if known != 75 else None,
                     names=names, moves=moves)
    receipt, out = run_native(tag, inp, cap, mode, limit)
    if grade_output:
        return grade(tag, receipt, out, packet, truth, names, moves)
    return receipt, out


def stage0(tables, inputs):
    clock("before_stage0", STAGE0_CAP)
    prefix = regression(tables, inputs)
    check = toy(tables)
    rounds = {}
    for lang in LANGUAGES:
        _, truth = packet_for(lang, 0)
        key = truth["key"]
        rounds[lang] = case(lang + "_round", 300, tables, inputs, lang, 0, dict(enumerate(key["q"])),
                            dict(enumerate(key["T"])), limit=STAGE0_CAP)
        assert rounds[lang]["verified_certificates"] == 1
        assert rounds[lang]["best"]["correct"] == 1027 and rounds[lang]["best"]["all_messages_exact"]
    checkpoint("STAGE0", status="PASS", regression=prefix, toy=check, round_trips=rounds)


def name_maps():
    all_names, wrong_maps = {}, {}
    for lang in LANGUAGES:
        _, truth = packet_for(lang, 100)
        q = truth["key"]["q"]
        all_names[lang] = dict(enumerate(q))
        rng = random.Random(WRONG_SEEDS[lang])
        wrong = q[:]
        while any(w == r for w, r in zip(wrong, q)):
            rng.shuffle(wrong)
        wrong_maps[lang] = dict(enumerate(wrong))
    return all_names, wrong_maps


def stage1(tables, inputs, all_names, wrong_maps):
    clock("before_stage1")
    outcomes = {}
    for lang in LANGUAGES:
        packet, truth = packet_for(lang, 100)
        n, a = packet["n"], packet["a"]
        right, out = case(lang + "_root_right", ROOT_CAP, tables, inputs, lang, names=all_names[lang],
                          mode="root", grade_output=False)
        root = right["root"]
        assert right["status"] == "ROOT_COMPLETE" and root["complete"] and root["counts_reconciled"]
        domains = load(out)["root_domains"]
        planted = [all(domains[x * n + r] & (1 << ((v + 1) % n)) for r, v in enumerate(row))
                   for x, row in enumerate(truth["key"]["T"])]
        assert len(planted) == a and all(planted), (lang, planted)
        assert all(domains[a * n + card] == 1 << glyph for card, glyph in all_names[lang].items())
        wrong, _ = case(lang + "_root_wrong", ROOT_CAP, tables, inputs, lang, names=wrong_maps[lang],
                        mode="root", grade_output=False)
        wrong_openings = sum(wrong_maps[lang][packet["readers"][text[0]]] != cipher[0]
                             for text, cipher in zip(packet["crib"], packet["ciphertext"], strict=True))
        outcomes[lang] = dict(right=root, wrong=wrong["root"], wrong_status=wrong["status"],
                              wrong_conflicting_openings=wrong_openings, planted_survived=planted,
                              right_root_seconds=right["native"]["root_seconds"],
                              wrong_root_seconds=wrong["native"]["root_seconds"],
                              historical_unknown=load(SPARSE / f"SEAL_{lang}100_600.json")["root"]["rows"])
    checkpoint("STAGE1", status="PASS", cases=outcomes)


def stage2(tables, inputs, all_names, wrong_maps):
    clock("before_stage2")
    initial = {lang: case(lang + "_all_600", 600, tables, inputs, lang, names=all_names[lang])
               for lang in LANGUAGES}
    control = case("en_wrong_600", 600, tables, inputs, "en", names=wrong_maps["en"])
    retries = {lang: case(lang + "_all_1800", 1800, tables, inputs, lang, names=all_names[lang])
               for lang in LANGUAGES if not initial[lang]["verified_certificates"]}
    qualified = [lang for lang in LANGUAGES if initial[lang]["verified_certificates"]
                 or retries.get(lang, {}).get("verified_certificates")]
    status = "CONTROL_CERTIFIED" if control["verified_certificates"] else (
        "CERTIFIED" if qualified else "NO_CERTIFICATES")
    checkpoint("STAGE2", status=status, initial=initial, retries=retries, control=control,
               qualified_languages=qualified)
    return qualified


def stage3(tables, inputs, all_names, qualified):
    clock("before_stage3")
    results, skipped = {}, {}
    if not qualified:
        _, truth = packet_for("en", 100)
        counts = Counter(x for row in truth["plaintext"] for x in row)
        order = sorted(range(len(GLYPHS)), key=lambda x: (-counts[x], x))
        for k in (3, 9):
            tag = f"en_all_top{k}_600"
            if k == 9 and age() + 600 + GRACE + RESERVE >= HARD_CAP:
                skipped[tag] = "insufficient awake time for the 600 s rung plus closeout"
                continue
            moves = {x: truth["key"]["T"][x] for x in order[:k]}
            results[tag] = case(tag, 600, tables, inputs, "en", names=all_names["en"], moves=moves)
        checkpoint("STAGE3", status="PASS", pathway="move_ladder", results=results, skipped=skipped,
                   frequency_order=order, smallest_certifying_name_count=None)
        return

    partial_successes = []
    for lang in qualified:
        order = list(all_names[lang])
        random.Random(SUBSET_SEEDS[lang]).shuffle(order)
        for count in (42, 21):
            tag = f"{lang}_random{count}_600"
            names = {card: all_names[lang][card] for card in order[:count]}
            results[tag] = case(tag, 600, tables, inputs, lang, names=names)
            if results[tag]["verified_certificates"]:
                partial_successes.append((lang, count))

    # Try the optional ordering only with time reserved for any partial-text run.
    for lang in qualified:
        packet, _ = packet_for(lang, 100)
        counts = Counter(glyph for row in packet["ciphertext"] for glyph in row)
        order = sorted(all_names[lang], key=lambda card: (-counts[all_names[lang][card]], card))
        for count in (42, 21):
            tag = f"{lang}_frequent{count}_600"
            if age() + 600 + 1200 + 2 * GRACE + RESERVE >= HARD_CAP:
                skipped[tag] = "insufficient awake time after reserving a possible 75% text rung"
                continue
            names = {card: all_names[lang][card] for card in order[:count]}
            results[tag] = case(tag, 600, tables, inputs, lang, names=names)
            if results[tag]["verified_certificates"]:
                partial_successes.append((lang, count))

    if partial_successes:
        lang = next(lang for lang in LANGUAGES if any(x == lang for x, _ in partial_successes))
        tag = lang + "75_all_1200"
        results[tag] = case(tag, 1200, tables, inputs, lang, 75, all_names[lang])
    checkpoint("STAGE3", status="PASS", pathway="name_ladder", results=results, skipped=skipped,
               smallest_certifying_name_count=min([count for _, count in partial_successes] or [83]))


def manifest():
    files = [pin(path) for folder in ("inputs", "outputs") for path in sorted((BULK / folder).iterdir())
             if path.is_file()]
    files.append(pin(BULK / "decode"))
    files.extend(pin(path) for path in sorted((BULK / "tmp").glob("*.log")))
    save("BULK_MANIFEST", dict(files=files))


def main():
    setup()
    try:
        clock("before_stage0_build", STAGE0_CAP)
        tables, inputs = build_and_bind()
        stage0(tables, inputs)
        all_names, wrong_maps = name_maps()
        stage1(tables, inputs, all_names, wrong_maps)
        qualified = stage2(tables, inputs, all_names, wrong_maps)
        stage3(tables, inputs, all_names, qualified)
        manifest()
        clock("before_closeout")
        checkpoint("COMPUTE_COMPLETE", status="PASS")
    except Exception as error:
        checkpoint("STOP", status="FAIL", error=type(error).__name__, detail=str(error))
        if (BULK / "decode").exists():
            manifest()
        raise


if __name__ == "__main__":
    main()
