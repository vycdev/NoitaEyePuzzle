"""Timed 1309 puzzle warm-start arms; exact legal rounding and certificates."""
from ls1339_data import *
import math
from scipy.optimize import linear_sum_assignment
from ls1339_soft import prepare

api = model_api()
globals().update({name: api[name] for name in ("readers", "inverse", "defect", "legal", "keygen", "encrypt", "decrypt", "certificate")})
defs(ROOT / "scripts/tq1283_child.py", {"parse"}, globals())
defs(ROOT / "scripts/ti1301_run.py", {"native_input", "violations", "propagated"}, globals())
defs(ROOT / "scripts/rx1254_soft.py", {"sinkhorn", "evidence", "initialise"}, globals())
defs(ROOT / "scripts/nh1266_soft.py", {"hard", "anchors", "model_banks", "bootstrap", "joint_step"}, globals())
BASE = Path("/Users/vycdev/code/NoitaEyePuzzle/generated/tc1309")
TAGS = ["en_25_NONE_1309001", "en_25_NONE_1309002", "fi_25_NONE_1309001", "fi_25_NONE_1309002"]
for directory in (G / "inputs", G / "outputs", G / "evaluation"):
    directory.mkdir(exist_ok=True)


def read(path):
    return json.loads(Path(path).read_text())


def child(args, tag, timeout):
    clock("solver_child_before_" + tag)
    started = time.monotonic()
    with (G / "tmp" / (tag + ".log")).open("w") as stream:
        c = subprocess.Popen(list(map(str, args)), stdout=stream, stderr=subprocess.STDOUT)
        try:
            status = c.wait(timeout=max(.1, timeout))
        finally:
            if c.poll() is None:
                c.kill()
                c.wait()
            with (R / "CHILDREN.jsonl").open("a") as record:
                record.write(json.dumps(dict(tag=tag, pid=c.pid, reaped=True, returncode=c.returncode,
                    seconds=time.monotonic() - started)) + "\n")
    assert status == 0, (tag, status)


def setup():
    clock("solver_setup_before")
    rows = []
    for language in ("en", "fi"):
        for extension in ("bin", "npz"):
            source = BASE / f"lm_{language}.{extension}"
            if not (G / source.name).exists():
                shutil.copyfile(source, G / source.name)
        p = read(BASE / "inputs" / f"p29_{language}.json")
        answer = read(BASE / "answers" / f"p29_{language}.json")
        p["ties"] = [[[b, t]] for b, n in enumerate(L) for t in range(n)]
        stem = G / "outputs" / ("known_" + language)
        native_input(p, str(stem) + ".in")
        Path(str(stem) + ".warm").write_text(" ".join(map(str, answer["key"]["q"] + sum(answer["key"]["T"], []))))
        child([G / "search", str(stem) + ".in", G / f"lm_{language}.bin", str(stem) + ".out", "0", "1339", str(stem) + ".warm"], "known_" + language, 15)
        out = parse(str(stem) + ".out")
        assert out["plaintext"] == answer["plaintext"]
        assert certificate(p, out["key"], out["plaintext"])
        assert independent_encrypt(out["plaintext"], out["key"]) == p["ciphertext"]
        rows.append(dict(language=language, characters=1027, native_known_key_exact=True, independent_replay=True))
    for tag in TAGS:
        p = read(BASE / "inputs" / (tag + ".json"))
        write(G / "inputs" / (tag + ".json"), p)
        write(G / "evaluation" / (tag + ".json"), read(BASE / "answers" / (tag + ".json")))
    write(R / "SOLVER_CHECKS.json", dict(status="PASS", rows=rows,
        inherited_native=pin(BASE / "search.cpp"), copied_native=pin(ROOT / "scripts/ls1339_search.cpp"),
        binary=pin(G / "search"), soft_original=pin(ROOT / "scripts/tc1309_soft.py"),
        soft_owned=pin(ROOT / "scripts/ls1339_soft.py"), only_math_patch="add network log probabilities to chronological local letter score for W only"))
    clock("solver_setup_checkpoint")


def neural(p):
    from ls1339_network import Net, encode, mx
    frozen = read(os.environ.get("LS1339_WEIGHTS_FREEZE", str(R / "WEIGHTS_FREEZE.json")))
    assert pin(frozen["weights"]["path"]) == frozen["weights"]
    for item in frozen.get("code", []) + frozen.get("language_tables", []):
        assert pin(item["path"]) == item, ("FROZEN_SETTING_CHANGED", item["path"])
    if "native" in frozen:
        assert pin(frozen["native"]["path"]) == frozen["native"]
    model = Net()
    model.load_weights(frozen["weights"]["path"])
    features = [mx.array(x[None]) for x in encode(p["ciphertext"], p["crib"])]
    logits = model(features)
    scores = np.array(logits - mx.logsumexp(logits, axis=-1, keepdims=True))[0]
    result, offset = [], 0
    for n in L:
        result.append(scores[offset:offset + n])
        offset += n
    raw = [np.argmax(row, axis=-1).astype(int).tolist() for row in result]
    raw = [[v if supplied is None else supplied for v, supplied in zip(row, known)] for row, known in zip(raw, p["crib"])]
    return result, raw


def solve(tag, arm, cap=1200., label=None):
    import signal
    def interrupted(*_):
        raise TimeoutError("OWN_SOLVER_CONTROLLER_TERMINATED")
    signal.signal(signal.SIGTERM, interrupted)
    priority()
    clock("solver_arm_before_" + tag + "_" + arm)
    started = time.monotonic()
    remaining = lambda: cap - (time.monotonic() - started)
    p = read(G / "inputs" / (tag + ".json"))
    output_label = arm if label is None else label
    stem = G / "outputs" / (tag + "_" + output_label)
    native_input(p, str(stem) + ".in")
    network, raw = neural(p) if arm == "W" else (None, None)
    tables = np.load(G / f'lm_{p["language"]}.npz')
    # Materialize the tiny conditional tables once, avoiding repeated zip I/O.
    tables = {key: tables[key] for key in tables.files}
    soft_api = dict(npz=tables, Path=Path, write=write, violations=violations, network=network,
        evidence=evidence, initialise=initialise, bootstrap=bootstrap, joint_step=joint_step, sinkhorn=sinkhorn)
    candidates = []
    for label, soft in prepare(propagated(p), stem, 333, 158, p["seed"], soft_api):
        warm = str(stem) + "." + label + ".warm"
        initial = str(stem) + "." + label + ".initial"
        child([G / "search", "--round", soft, warm], tag + arm + label + "_round", min(30, remaining() - 5))
        child([G / "search", str(stem) + ".in", G / f'lm_{p["language"]}.bin', initial, "0", str(p["seed"]), warm], tag + arm + label + "_initial", min(15, remaining() - 5))
        out = parse(initial)
        assert legal(out["key"], 29) and not violations(out["plaintext"], p["ties"])
        candidates.append((out["objective"], label, warm, out))
    _, selected, warm, initial = max(candidates, key=lambda value: value[0])
    write(str(stem) + ".warm.json", dict(selected=selected, raw_network=raw,
        candidates=[dict(label=value[1], objective=value[0]) for value in candidates], **initial))
    child([G / "search", str(stem) + ".in", G / f'lm_{p["language"]}.bin', str(stem) + ".native",
        str(max(.01, remaining() - 2)), str(p["seed"]), warm], tag + arm + "_anneal", remaining() - .5)
    out = parse(str(stem) + ".native")
    assert legal(out["key"], 29) and not violations(out["plaintext"], p["ties"])
    out.update(seconds=time.monotonic() - started, arm=arm, tag=tag,
        certificate=certificate(p, out["key"], out["plaintext"]))
    assert out["seconds"] <= cap
    write(str(stem) + ".json", out)
    write(R / ("SEAL_" + tag + "_" + output_label + ".json"), dict(output=pin(str(stem) + ".json"),
        native=pin(str(stem) + ".native"), warm=pin(str(stem) + ".warm.json")))
    clock("solver_arm_checkpoint_" + tag + "_" + arm)


def grade():
    for tag in TAGS:
        for arm in ("C", "W"):
            seal = read(R / ("SEAL_" + tag + "_" + arm + ".json"))
            assert pin(seal["output"]["path"]) == seal["output"]
    rows = []
    for tag in TAGS:
        p = read(G / "inputs" / (tag + ".json"))
        truth = read(G / "evaluation" / (tag + ".json"))
        def metrics(out):
            cert = certificate(p, out["key"], out["plaintext"])
            if cert:
                assert independent_encrypt(out["plaintext"], out["key"]) == p["ciphertext"]
            count = sum(x == y for a, b in zip(out["plaintext"], truth["plaintext"]) for x, y in zip(a, b))
            return dict(correct=count, names=sum(x == y for x, y in zip(out["key"]["q"], truth["key"]["q"])),
                moves=sum(x == y for x, y in zip(out["key"]["T"], truth["key"]["T"])),
                legal_key=legal(out["key"], 29), exact_reencryption=cert, certified_98=cert and count >= 1007)
        for arm in ("C", "W"):
            seal = read(R / ("SEAL_" + tag + "_" + arm + ".json"))
            assert pin(seal["output"]["path"]) == seal["output"]
            stem = G / "outputs" / (tag + "_" + arm)
            out = read(str(stem) + ".json")
            warm = read(str(stem) + ".warm.json")
            row = dict(tag=tag, arm=arm, language=p["language"], warm=metrics(warm), final=metrics(out),
                selected=warm["selected"], seconds=out["seconds"], proposals=out["proposals"])
            if warm["raw_network"] is not None:
                row["raw_network_correct"] = sum(x == y for a, b in zip(warm["raw_network"], truth["plaintext"]) for x, y in zip(a, b))
            rows.append(row)
    w = [row["final"]["correct"] for row in rows if row["arm"] == "W"]
    c = [row["final"]["correct"] for row in rows if row["arm"] == "C"]
    gain = float(np.median(w) - np.median(c))
    passed = sum(row["final"]["certified_98"] for row in rows if row["arm"] == "W")
    write(R / "DEVELOPMENT.json", dict(rows=rows, median_final_gain=gain, warm_certificates=passed,
        GO=passed >= 1 or gain >= 150, fresh_gate_credit=0, distinct_underlying_texts=2, solver_seeds_per_text=2))


def prepare_null():
    protocol = dict(frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(), seed=133999002,
        rule="independently permute each development English ciphertext suffix after the supplied prefix; preserve every glyph count and supplied ciphertext prefix; reject adjacent equalities, including the boundary",
        parent="en_25_NONE_1309001", cap=1200, arm="W", fresh_gate_credit=0,
        null_failure="any exact legal all-nine decode counts as null failure; supplied readable prefixes do not count as newly recovered text")
    write(R / "NULL_PROTOCOL.json", protocol)
    p = read(G / "inputs/en_25_NONE_1309001.json")
    rng = random.Random(protocol["seed"])
    tries = []
    for b, row in enumerate(p["ciphertext"]):
        count = sum(x is not None for x in p["crib"][b])
        suffix = row[count:]
        attempt = 0
        while True:
            attempt += 1
            assert attempt < 100000, "NULL_REJECTION_CAP"
            shuffled = suffix[:]
            rng.shuffle(shuffled)
            candidate = row[:count] + shuffled
            if all(x != y for x, y in zip(candidate, candidate[1:])):
                break
        assert collections.Counter(candidate) == collections.Counter(row)
        assert candidate[:count] == row[:count]
        p["ciphertext"][b] = candidate
        tries.append(attempt)
    p["seed"] = protocol["seed"]
    p["kind"] = "shuffled_ciphertext_development_null"
    write(G / "inputs/null25.json", p)
    write(R / "NULL_INPUT.json", dict(input=pin(G / "inputs/null25.json"), protocol=pin(R / "NULL_PROTOCOL.json"), attempts=tries))


def grade_null():
    p = read(G / "inputs/null25.json")
    out = read(G / "outputs/null25_W.json")
    seal = read(R / "SEAL_null25_W.json")
    assert pin(seal["output"]["path"]) == seal["output"]
    cert = certificate(p, out["key"], out["plaintext"])
    if cert:
        assert independent_encrypt(out["plaintext"], out["key"]) == p["ciphertext"]
    write(R / "NULL.json", dict(legal_key=legal(out["key"], 29), exact_reencryption=cert,
        no_valid_readable_output=not cert, conservative_null_pass=not cert, reader_hits=out["reader_hits"],
        seconds=out["seconds"], supplied_prefix_excluded_from_readability=True,
        witness=out if cert else None, scope="development null; not a fresh owner-gate control"))


if __name__ == "__main__":
    if sys.argv[1] == "setup":
        setup()
    elif sys.argv[1] == "controls":
        for tag in TAGS:
            solve(tag, "C")
    elif sys.argv[1] == "solve":
        solve(sys.argv[2], sys.argv[3], label=sys.argv[4] if len(sys.argv) > 4 else None)
    elif sys.argv[1] == "grade":
        grade()
    elif sys.argv[1] == "prepare-null":
        prepare_null()
    elif sys.argv[1] == "grade-null":
        grade_null()
