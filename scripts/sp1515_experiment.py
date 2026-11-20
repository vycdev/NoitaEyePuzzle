"""Generate paired practice packets, seal solver outputs, and grade exact replays."""
from collections import Counter
from dataclasses import dataclass, replace
from fractions import Fraction
from functools import cache
from hashlib import sha256
from itertools import combinations, product
from math import comb, prod
from pathlib import Path
from random import Random
import secrets

from sp1515_run import (
    CAP, LB, LIMIT, MINIMUM, OUT, ROOT, WORK, checkpoint, configure,
    elapsed, headroom, pin, read, solve, verify, write,
)

from cl1466_engine import LayoutCase, load_case
from ds1484_packets import decrypt
from fg1389_sources import normalized_body
from lf1458_family import make_context
from lb1510_sources import ALPHABET, table
from lo1505_common import agreement, decoded, eligible, merge, physical
from lr1434_score import Model
from pf1474_select import save_case
from rv1454_grade import GUARDS
import pf1474_select as c1

KNOWN = ROOT / "results/known25_1493_20261120"
FRESH = ROOT / "results/fresh25_1498_20261120"
OLD_FI = ROOT / "results/freshgate38_1438_20261118"
CLONES = (ROOT, ROOT.with_name("NoitaEyePuzzle-lane2"), ROOT.with_name("NoitaEyePuzzle"))
PARENTS = ("German1", "English1", "Finnish1")
ARMS = ("T1", "K1", "T2", "K2")
SLOT = CAP + 60
CLOSEOUT = 240


@dataclass
class Parent:
    packet: Path
    case: object
    answer: dict
    book: dict
    language: str
    root: dict
    provenance: list


def digest(value):
    from json import dumps

    return sha256(dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def branch(nonce, label):
    return int.from_bytes(sha256(nonce + label.encode("ascii")).digest(), "big")


def locate(spec):
    for base in CLONES:
        candidate = base / spec["path"]
        if candidate.is_file() and candidate.stat().st_size == spec["bytes"]:
            if pin(candidate)["sha256"] == spec["sha256"]:
                return candidate
    raise FileNotFoundError(f"Pinned public or decoder input: {spec['path']}")


@cache
def ring(readers):
    return make_context(list(readers))


def regenerated(case, seed):
    api = ring(tuple(case.readers))
    key, _ = api["keygen"](seed, case.n)
    plaintext = decrypt(case.ciphertext, key["q"], key["T"], case.readers, case.crib)
    assert plaintext is not None and api["legal"](key, case.n)
    answer = dict(key, plaintext=plaintext)
    assert physical(case, answer) == bytes(x for row in plaintext for x in row)
    return answer


@cache
def parent(label):
    if label in {"German1", "German2", "Swedish2"}:
        index, lang = {"German1": ("p0", "German"), "German2": ("p2", "German"),
                       "Swedish2": ("p3", "Swedish")}[label]
        files = [LB / (name + ".json") for name in ("STAGE2", "STAGE2_INPUTS", "STAGE2_PLAN", "STAGE2_POOLS")]
        grade, seal, plan, pools = map(read, files)
        assert grade["status"] == "FAIL" and grade["exact_input_replay"]
        packet = verify(seal["paths"][index])
        case = load_case(packet)
        seed = bytes.fromhex(grade["revealed_seed_hex"])
        assert sha256(seed).hexdigest() == seal["seed_commitment"]["sha256"]
        answer = regenerated(case, branch(seed, "key:" + index))
        assert digest(answer) == seal["commitments"][index]
        return Parent(packet, case, answer, plan["sources"][index], lang,
                      pools["cases"][index]["root"], list(map(pin, files)))

    if label == "English1":
        files = [FRESH / "FRESH_GRADE.json", KNOWN / "FRESH_PLAN.json", FRESH / "FRESH_ROOTS.json"]
        grade, plan, roots = map(read, files)
        assert grade["status"] == "PASS" and grade["exact_input_regeneration"]
        index = "fresh_en0"
        assert digest(grade["revealed_seeds"]) == plan["seeds_sha256"]
        entry = roots["cases"][index]
        packet = locate(entry["packet"])
        case = load_case(packet)
        answer = regenerated(case, grade["revealed_seeds"][index]["key_seed"])
        assert digest(answer) == grade["answer_sha256"][index]
        return Parent(packet, case, answer, plan["cases"][index], "en", entry["root"],
                      list(map(pin, files)))

    assert label == "Finnish1"
    files = [KNOWN / "STAGE2.json", KNOWN / "CONTROL_INPUTS.json", OLD_FI / "GENERATION_FREEZE.json",
             OLD_FI / "FRESH_CHOICE.json"]
    grade, control, history, sources = map(read, files)
    assert grade["status"] == "PASS" and grade["cases"]["opened_fi1"]["arms"]["eager"]["best_correct"] == 995
    entry = control["cases"]["opened_fi1"]
    seed = next(row for row in history["cases"] if row["case"] == "fi1" and row["id"] == "PG:79308")
    book = next(row for row in sources["books"] if row["id"] == seed["id"])
    packet = locate(entry["packet"])
    case = load_case(packet)
    answer = regenerated(case, seed["key_seed"])
    return Parent(packet, case, answer, book, "fi", entry["root"], list(map(pin, files)))


@cache
def score_assets(label):
    """Use supplied-language assets with unchanged C1 code and thresholds."""
    if label in ("English1", "Finnish1"):
        assets = read(LB / "FREEZE.json")["assets"]
        lang = "en" if label == "English1" else "fi"
        lm, model = (verify(next(row for row in assets if row["path"].endswith(f"/{name}_{lang}.bin")))
                     for name in ("lm", "S"))
        assert lm.parent == model.parent
        return lang, lm, model

    index = {"German1": "p2", "German2": "p0", "Swedish2": "p1"}[label]
    training = read(LB / "STAGE2_PLAN.json")["sources"][index]
    source = verify(training["body"])
    directory = WORK / "score" / label
    directory.mkdir(parents=True, exist_ok=True)
    lm, model = directory / "lm_en.bin", directory / "S_en.bin"
    seal = directory / "tables.json"
    if seal.is_file():
        receipt = read(seal)
        assert verify(receipt["source"]) == source
        assert verify(receipt["lm"]) == lm and verify(receipt["model"]) == model
    else:
        table([source.read_text()], model)
        with model.open("rb") as stream:
            lm.write_bytes(stream.read(8 * sum(27**order for order in range(1, 5))))
        write(seal, dict(source=pin(source), work=training["title"], lm=pin(lm), model=pin(model),
                         guard_language="en"))
    # File names retain the English cutoff identifier. Scores come from the
    # German or Swedish book, and C1 runs byte-identically.
    return "en", lm, model


def decide(label, run, language_case):
    configure()
    case = load_case(verify(run["packet"]))
    timing = run["search_child"]
    raw = read(verify(run["output"])) if run["output"] else {}
    valid = (timing["watchdog"] in (None, "time") and
             (timing["returncode"] == 0 or timing["watchdog"] == "time") and
             raw.get("status") in {"CAPPED", "EXHAUSTED", "TEXT_LIMIT", "UNSAT", "UNSAT_ROOT"} and
             not raw.get("replay_rejections"))
    certs = eligible(raw, CAP) if valid else []
    pool = merge({"E+P": decoded(case, certs)})
    lang, lm, model = score_assets(language_case)
    score_case = replace(case, lm=str(lm), source_model=str(model))
    scorer = Model(score_case)
    for row in pool:
        text = row["witness"]["plaintext"]
        row.update(S=scorer.score(text, 5), old4=scorer.score(text, 4))
    c1.ASSETS = lm.parent
    assert c1.language(score_case) == lang
    selector_pool = c1.Pool(None, score_case, pool, {})
    picked, rule = c1.choose_c1(selector_pool, c1.ranked(selector_pool))
    decision = dict(evaluable=bool(valid), stop=raw.get("status"), cases=len(pool), rule=rule,
                    selected_sha256=picked["text_sha256"] if picked else None,
                    assets=[pin(lm), pin(model)], guard=pin(GUARDS), guard_language=lang,
                    first_model_seconds=raw.get("first_model_seconds"), sat=raw.get("sat"))
    write(WORK / "runs" / label / "decision.json", decision)
    return decision


def grade(label, run, decision, answer):
    assert read(WORK / "runs" / label / "decision.json") == decision
    case = load_case(verify(run["packet"]))
    flat = physical(case, answer)
    raw = read(verify(run["output"])) if run["output"] else {}
    records = eligible(raw, CAP) if decision["evaluable"] else []
    pool = decoded(case, records)
    assert len(pool) == decision["cases"]
    matches = [agreement(row, flat) for row in pool]
    selected = decision["selected_sha256"]
    c1_entry = next((row for row in pool if row["text_sha256"] == selected), None) if selected else None
    assert not selected or c1_entry is not None
    best = max(matches, default=None)
    correct = agreement(c1_entry, flat)
    eligible_times = [record["seconds"] + raw["solver_startup_seconds"]
                      for record, count in zip(records, matches, strict=True) if count >= MINIMUM]
    result = dict(evaluable=decision["evaluable"], status=decision["stop"],
                  solve=bool(eligible_times) if decision["evaluable"] else None,
                  first_qualifying_s=min(eligible_times, default=None),
                  endpoint_awake_s=run["search_child"]["awake_seconds"],
                  certificates=len(pool), qualifying_certificates=len(eligible_times), best_correct=best,
                  sat=decision["sat"], c1=dict(rule=decision["rule"], correct=correct, selected_sha256=selected,
                                             exact_reencrypted_messages=9 if selected else None),
                  exact_reencrypted_per_cert=9 if pool else None)
    return result


def baseline(timing_seal, name, run):
    expected = parent(name)
    label = name + "-original"
    decision = decide(label, run, name)
    timing_seal[label] = dict(run=run, decision=pin(WORK / "runs" / label / "decision.json"))
    write(OUT / "BASELINE_SEALS.json", timing_seal)
    return grade(label, run, decision, expected.answer)


def pilot_grade():
    headroom(120)
    frozen = read(KNOWN / "FREEZE.json")
    scorer_paths = {"scripts/pf1474_select.py", "scripts/lf1458_grade.py",
                    "scripts/lr1434_score.py", "scripts/rv1454_grade.py", "scripts/lb1394_common.py"}
    scorer_pins = [spec for spec in frozen["deps"] if spec["path"] in scorer_paths]
    assert {spec["path"] for spec in scorer_pins} == scorer_paths
    for spec in scorer_pins:
        verify(spec)
    pools = read(OUT / "PILOT_POOLS.json")["cases"]
    timing_seal, grades = {}, {}
    for name in ("German1", "German2"):
        grades[name] = baseline(timing_seal, name, pools[name + "-original"])
    if grades["German1"]["solve"]:
        if LIMIT - elapsed() >= SLOT + CLOSEOUT:
            item = parent("English1")
            grades["English1"] = baseline(timing_seal, "English1", solve("English1-original", item.packet))
        status = "REPEAT_SOLVED"
    elif grades["German2"]["solve"] and grades["German1"]["solve"] is False:
        status = "PASS"
    else:
        status = "INCONCLUSIVE"
        if grades["German1"]["solve"] is False and LIMIT - elapsed() >= SLOT + CLOSEOUT:
            item = parent("Swedish2")
            grades["Swedish2"] = baseline(timing_seal, "Swedish2",
                                          solve("Swedish2-original", item.packet, archived_root=item.root))
            if grades["Swedish2"]["solve"]:
                status = "PASS"
    checkpoint("STAGE1", status=status, cases=grades, scorer_pins=scorer_pins)


def new_case(case, ciphertext):
    return LayoutCase(case.n, case.a, case.names, case.moves, ciphertext, case.crib, "-", "-", case.readers)


def text_swap(case, original, body, rng, reserved):
    text, offsets = [], []
    original_lines = ["".join(ALPHABET[x] for x in line) for line in original]
    for line, crib in zip(original, case.crib, strict=True):
        known = crib.index(None)
        size = len(line) - known
        for _ in range(10000):
            start = rng.randrange(len(body) - size + 1)
            stop = start + size
            if any(left < stop and start < right for left, right in reserved):
                continue
            window = body[start:stop]
            if any(window in line for line in original_lines):
                continue
            reserved.append((start, stop))
            offsets.append(start)
            text.append(line[:known] + [ALPHABET.index(symbol) for symbol in window])
            break
        else:
            raise RuntimeError("Could not draw a distinct nonoverlapping public suffix")
    return text, offsets


def make_arms(name, arms):
    item = parent(name)
    source = locate(item.book["body"])
    body = normalized_body(source.read_text())
    api = ring(tuple(item.case.readers))
    original = item.answer["plaintext"]
    old_key = {k: item.answer[k] for k in ("q", "T")}
    known = [line.index(None) for line in item.case.crib]
    reserved, keys, text_hashes, seals = [], {digest(old_key)}, {digest(original)}, {}
    nonce_file = WORK / "evaluator" / name / "nonce.bin"
    nonce_file.parent.mkdir(parents=True, exist_ok=True)
    if not nonce_file.exists():
        nonce_file.write_bytes(secrets.token_bytes(32))
        nonce_file.chmod(0o600)
    nonce = nonce_file.read_bytes()
    for arm in arms:
        stamp = branch(nonce, name + "/" + arm)
        is_text = arm.startswith("T")
        if is_text:
            text, offsets = text_swap(item.case, original, body, Random(stamp), reserved)
            assert digest(text) not in text_hashes
            text_hashes.add(digest(text))
            key = old_key
        else:
            text, offsets = original, None
            key, _ = api["keygen"](stamp, 29)
            assert digest(key) not in keys
            keys.add(digest(key))
        assert all(line[:k] == orig[:k] for line, orig, k in zip(text, original, known, strict=True))
        assert tuple(map(len, text)) == tuple(map(len, original))
        cipher = api["encrypt"](text, key, 29)
        assert api["legal"](key, 29) and api["decrypt"](cipher, key, 29) == text
        if is_text:
            assert all(line[:k] == old[:k] and line[k:] != old[k:]
                       for line, old, k in zip(cipher, item.case.ciphertext, known, strict=True))
        case = new_case(item.case, cipher)
        answer = dict(key, plaintext=text)
        assert physical(case, answer) == bytes(x for line in text for x in line)
        label = name + "-" + arm
        packet = WORK / "solver/inputs" / f"{label}.json"
        packet.parent.mkdir(parents=True, exist_ok=True)
        save_case(case, packet)
        assert load_case(packet) == case
        answer_file = nonce_file.with_name(arm + ".json")
        write(answer_file, answer)
        answer_file.chmod(0o600)
        seals[arm] = dict(packet=pin(packet), answer_sha256=digest(answer),
                          key_sha256=digest(key), text_sha256=digest(text))
        write(nonce_file.with_name(arm + "_draw.json"), dict(offsets=offsets))
    return dict(parent_packet=pin(item.packet), parent_answer_sha256=digest(item.answer),
                parent_provenance=item.provenance, original_key_sha256=digest(old_key),
                original_text_sha256=digest(original), public_work=item.book["title"],
                public_source=pin(source), nonce_commitment=pin(nonce_file), arms=seals)


def verdict(rows):
    if set(rows) != set(ARMS) or any(row["solve"] is None for row in rows.values()):
        return "unclear"
    texts, keys = [rows[arm]["solve"] for arm in ("T1", "T2")], [rows[arm]["solve"] for arm in ("K1", "K2")]
    if all(texts) and not any(keys):
        return "text-driven"
    if all(keys) and not any(texts):
        return "key-driven"
    if any(texts) != all(texts) or any(keys) != all(keys):
        return "mixed"
    return "unclear"


def pairs():
    pilot = read(OUT / "STAGE1.json")
    if pilot["status"] != "PASS":
        checkpoint("STAGE2_START", status="NOT_ADMITTED")
        checkpoint("STAGE2", status="SKIPPED", reason=pilot["status"], cases={})
        return
    checkpoint("STAGE2_START", status="RUNNING", protocol=pin(OUT / "PROTOCOL.md"))
    cases, omissions, reveals = {}, {}, {}
    for index, name in enumerate(PARENTS):
        # A full five-child block is required for the third parent. Preserve
        # both swaps on the earlier parents whenever time permits.
        minimum = (2 + (index > 0)) if index < 2 else 5
        if LIMIT - elapsed() < minimum * SLOT + CLOSEOUT:
            omissions[name] = "Awake time insufficient for reserved complete children"
            continue
        item = parent(name)
        baseline_seal = read(OUT / "BASELINE_SEALS.json")
        if index:
            base = baseline(baseline_seal, name, solve(name + "-original", item.packet))
        else:
            base = pilot["cases"][name]
        cases[name] = dict(baseline=base, arms={}, verdict="unclear")
        if base["solve"] is not False:
            cases[name]["verdict"] = "repeat solved" if base["solve"] else "invalid repeat"
            checkpoint("STAGE2_PROGRESS", status="RUNNING", cases=cases, omissions=omissions)
            continue
        arms = ARMS if LIMIT - elapsed() >= 4 * SLOT + CLOSEOUT else ARMS[:2]
        if len(arms) < 4:
            omissions[name] = "Awake-time reserve dropped T2 and K2"
        intake_file = OUT / (name.upper() + "_INPUTS.json")
        if intake_file.is_file():
            intake = read(intake_file)
            verify(intake["protocol"])
        else:
            intake = checkpoint(name.upper() + "_INPUTS", status="SEALED_BEFORE_SEARCH",
                                protocol=pin(OUT / "PROTOCOL.md"), **make_arms(name, arms))
        original_root = read(WORK / "runs" / (name + "-original") / "run.json")["root"]
        seals, decisions = {}, {}
        for arm, seal in intake["arms"].items():
            label = name + "-" + arm
            run = solve(label, verify(seal["packet"]),
                        archived_root=original_root if arm.startswith("T") else None)
            decision = decide(label, run, name)
            decisions[arm] = decision
            seals[arm] = dict(run=run, decision=pin(WORK / "runs" / label / "decision.json"))
            write(WORK / "runs" / name / "seal_progress.json", seals)
        checkpoint(name.upper() + "_POOLS", status="SEALED_BEFORE_AGREEMENT",
                   intake=pin(OUT / (name.upper() + "_INPUTS.json")), arms=seals)
        for arm, seal in seals.items():
            directory = WORK / "evaluator" / name
            answer = read(directory / (arm + ".json"))
            assert digest(answer) == intake["arms"][arm]["answer_sha256"]
            cases[name]["arms"][arm] = grade(name + "-" + arm, seal["run"], decisions[arm], answer)
        cases[name]["verdict"] = verdict(cases[name]["arms"])
        reveals[name] = dict(nonce_hex=verify(intake["nonce_commitment"]).read_bytes().hex(),
                             suffix_offsets={arm: read(directory / (arm + "_draw.json"))["offsets"]
                                             for arm in intake["arms"] if arm.startswith("T")})
        checkpoint("STAGE2_PROGRESS", status="RUNNING", cases=cases, omissions=omissions)
    checkpoint("STAGE2", status="COMPLETE" if not omissions else "BOUNDED",
               cases=cases, omissions=omissions, generation_replay=reveals)


def predictor(case):
    counts, lengths = [], []
    for line, crib in zip(case.ciphertext, case.crib, strict=True):
        known = crib.index(None)
        prefix = set(line[:known])
        counts.append(sum(glyph not in prefix for glyph in line[known:]))
        lengths.append(len(line) - known)
    return Fraction(sum(counts), sum(lengths))


def archive_packets(row):
    panel, label = row["panel"], row["case"]
    if panel == "1510":
        return verify(read(LB / "STAGE2_INPUTS.json")["paths"][label])
    receipt = FRESH / "FRESH_ROOTS.json" if panel == "1498" else KNOWN / "CONTROL_INPUTS.json"
    return locate(read(receipt)["cases"][label]["packet"])


def auc(scores, labels, groups):
    positives = sum(labels)
    negatives = len(labels) - positives
    if not positives or not negatives:
        return None
    double_ranks = [sum(2 if value > other else 1 if value == other else 0 for other in scores)
                    for value in scores]
    observed = sum(rank for rank, stall in zip(double_ranks, labels, strict=True) if stall)
    blocks = [(ids, sum(labels[i] for i in ids)) for group in dict.fromkeys(groups)
              if (ids := [i for i, value in enumerate(groups) if group == value])]
    assignments = prod(comb(len(ids), n) for ids, n in blocks)
    if assignments <= 100000:
        options = [[sum(double_ranks[i] for i in picked) for picked in combinations(ids, n)]
                   for ids, n in blocks]
        exceed = sum(sum(pieces) >= observed for pieces in product(*options))
        trials, p, method = assignments, exceed / assignments, "exact block permutation"
    else:
        rng = Random(1515)
        trials = 10000
        exceed = sum(sum(double_ranks[i] for ids, n in blocks for i in rng.sample(ids, n)) >= observed
                     for _ in range(trials))
        p, method = (exceed + 1) / (trials + 1), "seeded block permutation"
    return dict(auc=(observed - positives**2) / (2 * positives * negatives),
                p=p, method=method, exceed=exceed, permutations=trials, stalls=positives, solves=negatives)


def predict():
    headroom(90)
    stage = read(OUT / "STAGE2.json")
    checkpoint("STAGE3_START", status="CHECKING_ADMISSION")
    if not any(row["verdict"] in {"text-driven", "key-driven"} for row in stage["cases"].values()):
        checkpoint("STAGE3", status="SKIPPED", reason="No clear two-by-two directional verdict")
        return
    observations = []
    for label, row in read(OUT / "STAGE0.json")["inventory"].items():
        packet = archive_packets(row)
        observations.append((label, row["panel"], "archive", predictor(load_case(packet)),
                             row["classification"] == "stall"))
    for name, row in stage["cases"].items():
        for arm, result in row["arms"].items():
            if result["solve"] is not None:
                label = name + "-" + arm
                case = load_case(WORK / "solver/inputs" / (label + ".json"))
                observations.append((label, name, "swap", predictor(case), not result["solve"]))
    metrics = {}
    for scope in ("all", "archive", "swap"):
        picked = [row for row in observations if scope == "all" or row[2] == scope]
        metrics[scope] = auc([row[3] for row in picked], [row[4] for row in picked], [row[1] for row in picked])
    checkpoint("STAGE3", status="COMPLETE", metrics=metrics,
               observations=[dict(case=label, block=block, group=group, predictor=str(score), stall=stall)
                             for label, block, group, score, stall in observations])
