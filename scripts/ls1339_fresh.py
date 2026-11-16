"""Frozen fresh-practice protocol and procedural seal-before-grade helpers.

This step may write the protocol on GO without enough time to run five calls.
Generating or running it remains conditional on that documented GO rule.
"""
from ls1339_data import *

TAGS = ["fresh_en0", "fresh_en1", "fresh_fi0", "fresh_fi1"]
NULL = "fresh_null"


def read(path):
    return json.loads(Path(path).read_text())


def freeze():
    dev = read(R / "DEVELOPMENT.json")
    assert dev["GO"], "FRESH_GO_NOT_MET"
    model = read(R / "WEIGHTS_FREEZE.json")
    books = read(R / "SOURCES.json")["books"]
    cases = []
    for index, tag in enumerate(TAGS):
        language = "en" if index < 2 else "fi"
        book = [b for b in books if b["language"] == language and b["role"] == "fresh"][index % 2]
        cases.append(dict(tag=tag, language=language, book=book["id"], body=book["body"],
            generation_seed=1339991000000 + index, solver_seed=133999100 + index))
    write(R / "FRESH_PROTOCOL.json", dict(frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
        model=model, framing="9 reset messages; lengths98/102/117/101/136/123/118/119/113;1027 A27 letters",
        family="L1249 p29; emit, advance+1, then identity/3cycle/two disjoint swaps; identity letter0; reader no-double constraints",
        names="unknown random permutation", readers=[29 * j // 27 for j in range(27)],
        known_fraction=.25, known_letters=253, cases=cases,
        null=dict(tag=NULL, parent="fresh_en0", shuffle_seed=133999200,
            rule="permute each unknown ciphertext suffix; preserve known prefix, glyph counts, no adjacent duplicate including boundary"),
        solver="same1339 W: prefix333/chrono158; network log probability coefficient1; exact Hungarian and exhaustive legal action rounding; inherited objective selects start; unchanged1283/1309 annealer",
        cap_seconds_inclusive=1200, max_workers=2, minimum_wall_seconds_five_calls=3600,
        success="at least3of4 have >=1007/1027 correct and independent exact all-nine re-encryption under a legal key respecting supplied prefixes; all residuals thus ciphertext-equivalent",
        null_success="no exact legal all-nine decode; any such decode is conservatively a null failure",
        sealing="all5 outputs and warm keys SHA256 sealed before opening any fresh evaluator answer; procedural separation, not OS blinding",
        source_protocol=pin(R / "TRAINING_PROTOCOL.json"), source_isolation=pin(R / "DATA_ISOLATION.json"),
        actual_input_run_authorized_by_this_task=False))


def make():
    protocol = read(R / "FRESH_PROTOCOL.json")
    assert read(R / "DEVELOPMENT.json")["GO"]
    assert pin(protocol["model"]["weights"]["path"]) == protocol["model"]["weights"]
    assert all(not (G / "inputs" / (tag + ".json")).exists() for tag in TAGS + [NULL]), "FRESH_ALREADY_GENERATED"
    from ls1339_network import Practice
    data = Practice()
    folder = G / "fresh_evaluation"
    folder.mkdir(exist_ok=True)
    pins = []
    for case in protocol["cases"]:
        book = next(b for b in data.books if b["id"] == case["book"])
        body = G / "books" / Path(case["body"]["path"]).name
        assert hashlib.sha256(body.read_bytes()).hexdigest() == case["body"]["sha256"]
        text = data.text(book, case["generation_seed"])
        key = data.keys.draw(random.Random(case["generation_seed"]))
        ct = data.api["encrypt"](text, key, 29)
        assert data.api["decrypt"](ct, key, 29) == text
        p = dict(n=29, a=27, readers=protocol["readers"], ciphertext=ct,
            crib=[[x if t < int(.25 * len(row)) else None for t, x in enumerate(row)] for row in text],
            language=case["language"], seed=case["solver_seed"],
            ties=[[[b, t]] for b, n in enumerate(L) for t in range(n)])
        path = G / "inputs" / (case["tag"] + ".json")
        write(path, p)
        answer = folder / (case["tag"] + ".json")
        write(answer, dict(plaintext=text, key=key, book=book["id"]))
        pins.append(dict(input=pin(path), sealed_answer=pin(answer)))
    null = read(G / "inputs/fresh_en0.json")
    rng = random.Random(protocol["null"]["shuffle_seed"])
    for b, row in enumerate(null["ciphertext"]):
        n = sum(x is not None for x in null["crib"][b])
        for _ in range(100000):
            suffix = row[n:]
            rng.shuffle(suffix)
            candidate = row[:n] + suffix
            if all(x != y for x, y in zip(candidate, candidate[1:])):
                null["ciphertext"][b] = candidate
                break
        else:
            raise RuntimeError("NULL_REJECTION_CAP")
    null["seed"] = protocol["null"]["shuffle_seed"]
    write(G / "inputs/fresh_null.json", null)
    write(R / "FRESH_INPUT_SEAL.json", dict(rows=pins, null=pin(G / "inputs/fresh_null.json"),
        protocol=pin(R / "FRESH_PROTOCOL.json"), answers_not_opened_for_selection=True))


def grade():
    from ls1339_solver import certificate, independent_encrypt
    # Validate the entire output seal set before reading any new answer.
    for tag in TAGS + [NULL]:
        seal = read(R / ("SEAL_" + tag + "_W.json"))
        assert pin(seal["output"]["path"]) == seal["output"]
    rows = []
    for tag in TAGS:
        p = read(G / "inputs" / (tag + ".json"))
        truth = read(G / "fresh_evaluation" / (tag + ".json"))
        out = read(G / "outputs" / (tag + "_W.json"))
        correct = sum(x == y for a, b in zip(out["plaintext"], truth["plaintext"]) for x, y in zip(a, b))
        cert = certificate(p, out["key"], out["plaintext"])
        if cert:
            assert independent_encrypt(out["plaintext"], out["key"]) == p["ciphertext"]
        rows.append(dict(tag=tag, correct=correct, exact_reencryption=cert, certified_98=cert and correct >= 1007))
    p = read(G / "inputs/fresh_null.json")
    out = read(G / "outputs/fresh_null_W.json")
    null_cert = certificate(p, out["key"], out["plaintext"])
    if null_cert:
        assert independent_encrypt(out["plaintext"], out["key"]) == p["ciphertext"]
    passed = sum(row["certified_98"] for row in rows)
    write(R / "FRESH_RESULT.json", dict(rows=rows, certified=passed, fresh_cases=4,
        null_exact_decode=null_cert, pass_3of4_and_null=passed >= 3 and not null_cert,
        actual_input_run_performed=False))


if __name__ == "__main__":
    {"freeze": freeze, "make": make, "grade": grade}[sys.argv[1]]()
