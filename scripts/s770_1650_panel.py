"""Run the opened recovered key and fresh 770-letter development panel."""

from collections import Counter
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path
from random import Random
import shutil
import sys
from unittest.mock import patch

from br1619_prefix import independent_positions
from cf1583_worker import prefix_packet
from fm1577_common import LENGTHS, ROOT, awake, decrypt, encrypt, read, replay, write
from ore1638_checks import legal_witness
from ps1648_selector import load_model
from s770_1650_run import (
    CUTS, HIST, OUT, RULE, SITES, STOP, WORK, assert_pin, child, decision, history, pack,
    pin, pool, recipe, stage,
)

ARCHIVE = ROOT / "results/boundaryread29_1619_20261122"
SCHEDULE = (("en0", "en", 84), ("fi0", "fi", 11940), ("en1", "en", 345), ("fi1", "fi", 13580))


def check_crop(packet):
    assert packet["sites"] == SITES
    assert tuple(map(len, packet["ciphertext"])) == LENGTHS
    cropped = prefix_packet(packet)
    assert tuple(map(len, cropped["crib"])) == CUTS and sum(CUTS) == 770
    return cropped


def clear_replay(packet, key):
    readings = [decrypt([cipher], key["q"], key["T"], SITES) for cipher in packet["ciphertext"]]
    return [body[0] if body is not None else None for body in readings]


def weak_body(text, language):
    table = load_model(HIST / f"model_{language}.ngram.gz")[RULE["order"]]

    def mean(line, cut):
        if line is None:
            return None
        scores = []
        for end in range(cut, len(line)):
            code = 0
            for letter in line[end-4:end+1]:
                code = 27*code + letter
            scores.append(float(table[code]))
        return sum(scores)/len(scores)

    means = [mean(body, cut) for body, cut in zip(text, CUTS, strict=True)]
    weak = min(range(len(means)), key=lambda b: (float("-inf") if means[b] is None else means[b], b))
    return weak, means


def digest(text):
    return sha256(b"".join(map(bytes, text))).hexdigest()


def grade(packet, truth, certificate):
    if certificate is None:
        return dict(qualified=False, correct=None, exact_messages=0, certified_differences=None)
    n = legal_witness(packet, certificate)
    assert n == replay(packet, certificate, "W4") == 9
    residuals = [[b+1, i] for b, (actual, original) in enumerate(zip(
        certificate["plaintext"], truth["plaintext"], strict=True))
        for i, (got, want) in enumerate(zip(actual, original, strict=True)) if got != want]
    correct = sum(LENGTHS) - len(residuals)
    return dict(qualified=correct >= 1007, correct=correct, certified_differences=len(residuals),
                exact_messages=n, residuals_body_one_based_position_zero_based=residuals,
                reading_sha256=digest(certificate["plaintext"]))


def shuffle_body(packet, weak, seed):
    label = "select770"
    with patch.object(recipe, "CUTS", CUTS), patch.dict(recipe.CONTROL_SEEDS, {label: seed}):
        control, evidence = recipe.make_control(packet, weak, label)
    assert check_crop(packet) == check_crop(control)
    assert all(Counter(before[cut:]) == Counter(after[cut:]) for before, after, cut in
               zip(packet["ciphertext"], control["ciphertext"], CUTS, strict=True))
    return control, evidence | dict(seed=seed)


def compact_pool(result):
    summary = {k: v for k, v in result.items() if k != "profiles"}
    if result["status"] == "COMPLETE":
        model = result["profiles"]["5"]
        summary |= dict(evidence=model["evidence"], highest_sha256=model["sha256"])
    return summary


def pool_panel(label, index, packet, key, text, weak, language):
    fixed = [crib if body == weak or line is None else line for body, (crib, line) in
             enumerate(zip(packet["crib"], text, strict=True))]
    roles = {"query": packet}
    evidence = {}
    for j in range(3):
        role = f"null{j}"
        roles[role], evidence[role] = shuffle_body(packet, weak, 1650300 + 100*index + 4*weak + j)
    group = f"{label}-b{weak+1}"
    results = {role: pool(f"{group}-{role}", case, key, fixed, weak, language)
               for role, case in roles.items()}
    base_refs = {role: result["profiles"]["5"]["evidence"] for role, result in results.items()
                 if role != "query" and result["status"] == "COMPLETE"}
    sealed = {}
    for role, result in results.items():
        refs = {name: profile for name, profile in base_refs.items() if name != role}
        pick, reason, thresholds = decision(result, list(refs.values()))
        if pick is not None:
            assert legal_witness(roles[role], pick) == replay(roles[role], pick, "W4") == 9
            path = WORK / "keys" / f"{group}-{role}-selection.json"
            write(path, pick)
            pick = pin(path)
        sealed[role] = compact_pool(result) | dict(reason=reason, thresholds=thresholds,
                                                  references=list(refs), selection=pick)
    record = dict(body_one_based=weak+1, null_shuffles=evidence, pools=sealed,
                  unknown_bodies_one_based=[b+1 for b, line in enumerate(fixed) if None in line])
    write(OUT / f"POOL_{group}.json", record)
    return record


def selected(record):
    spec = record["pools"]["query"]["selection"]
    return read(ROOT / spec["path"]) if spec else None


def archived():
    frozen = read(ARCHIVE / "FREEZE.json")
    assert tuple(frozen["cuts"]) == CUTS
    paths = frozen["roots"]["EN0"]
    lane1 = ROOT.parent / "NoitaEyePuzzle"
    historical = lane1 / ARCHIVE.relative_to(ROOT) / "PREFIX_EN0-unchanged.json"
    assert historical.read_bytes() == (ARCHIVE / historical.name).read_bytes()
    folder = OUT / "generated/opened_1619"
    folder.mkdir(parents=True, exist_ok=True)
    archive_key = folder / historical.name
    shutil.copyfile(historical, archive_key)
    archive_key.chmod(0o400)
    earlier = read(archive_key)
    assert earlier["status"] == "SAT"
    key = recipe.expand(earlier["key"], 29)

    allowed = dict(public="generated/fg1605/public/W4-29-EN0-floor.json",
                   opened_answer="generated/fg1605/sealed/W4-29-EN0-floor.answer.json")
    opened = {}
    for role, expected in allowed.items():
        assert paths[role]["path"] == expected
        content = (lane1 / expected).read_bytes()
        assert (len(content), sha256(content).hexdigest()) == (paths[role]["bytes"], paths[role]["sha256"])
        opened[role] = json.loads(content)
    source, truth = opened["public"], opened["opened_answer"]
    assert source["sites"] == SITES and tuple(source["known_letter_masks"]["770"]) == CUTS
    packet = pack(truth["plaintext"]) | dict(ciphertext=source["ciphertext"])
    cropped = check_crop(packet)
    copies = {}
    for role, payload in (("full", packet), ("crop", cropped)):
        path = folder / f"EN0-{role}.json"
        write(path, payload)
        assert_pin(path, paths[role])
        path.chmod(0o400)
        copies[role] = pin(path)
    assert legal_witness(packet, truth) == replay(packet, truth, "W4") == 9
    cropped_cert = key | dict(plaintext=cropped["crib"])
    prefix_replay = independent_positions(cropped, cropped_cert)
    text = clear_replay(packet, key)
    weak, means = weak_body(text, "en")
    damaged = [body for body, (before, after) in enumerate(zip(text, truth["plaintext"], strict=True))
               if before != after]
    panels = {}
    for b in dict.fromkeys([weak, *damaged]):
        panels[str(b+1)] = pool_panel("opened-en0", 0, packet, key, text, b, "en")
    start_cert = key | dict(plaintext=text) if None not in text else None
    write(OUT / "OPENED.json", dict(
        copied_key=pin(archive_key), copies=copies, original_inputs={k: paths[k] for k in allowed},
        historical_prefix_awake_seconds=earlier["first_verified_awake_seconds"],
        historical_prefix_cpu_seconds=earlier["run"]["cpu_seconds"], prefix_replay=prefix_replay,
        weakest_one_based=weak+1, damaged_one_based=[b+1 for b in damaged], suffix_scores=means,
        starting_read=grade(packet, truth, start_cert), selected={
            b: grade(packet, truth, selected(panel)) for b, panel in panels.items()},
        highest_unselected={
            b: grade(packet, truth, read(WORK / "tmp" / f"opened-en0-b{b}-query-output.json"
                                      )["profiles"]["5"]["best"])
            for b, panel in panels.items() if panel["pools"]["query"]["status"] == "COMPLETE"}))


def prefix_freeze():
    frozen = read(ARCHIVE / "FREEZE.json")
    assert frozen["budgets"]["prefix"] == 900
    assert tuple(frozen["cuts"]) == CUTS
    stock = read(ROOT / "results/freshgate960_1605_20261122/PINS.json")
    versions = frozen["versions"]
    assert (sys.version, version("numpy"), version("python-sat")) == (
        versions["python"], versions["numpy"], versions["sat"])
    import pysolvers

    expected = versions["native"]
    native = Path(pysolvers.__file__)
    assert str(native) == expected["path"]
    actual = sha256(native.read_bytes()).hexdigest()
    assert (native.stat().st_size, actual) == (expected["bytes"], expected["sha256"])
    solver_code = [spec for spec in (*stock["files"], *frozen["code"])
                   if spec["path"].startswith("scripts/")]
    for spec in solver_code:
        assert_pin(ROOT / spec["path"], spec)
    return dict(versions=versions, code_pins_verified=len(solver_code), solver="step 1619 unchanged arm (CaDiCaL 3)",
                budget_seconds=900, boundary_glyphs=False)


def fresh_source(work, language):
    catalog = f"https://www.gutenberg.org/ebooks/{work}"
    local = WORK / f"sources/pg{work}.txt"
    urls = [f"https://www.gutenberg.org/cache/epub/{work}/pg{work}.txt"]
    mirror = f"https://ftp.gwdg.de/pub/misc/gutenberg/{'/'.join(str(work)[:-1])}/{work}"
    urls += [f"{mirror}/{work}{variant}.txt" for variant in ("-0", "-8", "")]
    error = None
    for i, url in enumerate(urls):
        try:
            child(f"fetch-{work}-{i}", ["curl", "-fsSL", "--max-time", "45", "--max-filesize",
                                       "5000000", url, "-o", local], 50)
            with patch.object(history, "source", return_value=(local, catalog, url, None)):
                corpus, meta = history.work_text(work)
            assert meta["language"].lower() == {"fi": "finnish", "en": "english"}[language]
        except (AssertionError, RuntimeError, TypeError) as failed:
            error = failed
        else:
            return corpus, meta
    raise RuntimeError(f"No readable public text for Project Gutenberg {work}") from error


def fresh_inputs():
    stock = prefix_freeze()
    historical_sources = [meta for group in read(HIST / "SOURCES.json").values()
                          for rows in group.values() for meta in rows]
    sources = {}
    for label, language, work in SCHEDULE:
        corpus, meta = fresh_source(work, language)
        for previous in [*historical_sources, *(item[1] for item in sources.values())]:
            for field in ("work", "title", "catalog", "normalized_sha256"):
                assert meta[field] != previous[field], (field, previous[field])
            assert meta["raw"]["sha256"] != previous["raw"]["sha256"]
        sources[label] = corpus, meta
    write(OUT / "FRESH_FREEZE.json", dict(
        prefix=stock, model_freeze=pin(HIST / "FREEZE.json"), plan=pin(OUT / "PLAN.md"), cuts=CUTS,
        task_files=[pin(ROOT / "scripts" / f"s770_1650_{name}.py")
                    for name in ("run", "panel", "pool", "prefix")],
        schedule=[dict(label=label, language=lang, work=work, seed=1650100+i)
                  for i, (label, lang, work) in enumerate(SCHEDULE)],
        sources={label: item[1] for label, item in sources.items()},
        historical_work_count=len(historical_sources), weak_nulls_per_group=3,
        shuffle_sources=("en0", "fi0"), shuffle_seeds=(1650200, 1650201), pool_budget_seconds=300))

    cases, receipts = {}, {}
    for i, (label, lang, _) in enumerate(SCHEDULE):
        corpus, _ = sources[label]
        rng = Random(1650100+i)
        starts = [rng.randrange(len(corpus)*b//9, len(corpus)*(b+1)//9-length)
                  for b, length in enumerate(LENGTHS)]
        text = [list(corpus[at:at+length]) for at, length in zip(starts, LENGTHS, strict=True)]
        truth = recipe.plant_key(text, SITES, rng, min(STOP-180, awake()+60))
        packet = pack(text)
        packet["ciphertext"] = encrypt(text, truth["q"], truth["T"], SITES)
        assert all(x != y for line in packet["ciphertext"] for x, y in zip(line, line[1:]))
        assert legal_witness(packet, truth) == replay(packet, truth, "W4") == 9
        case_file = WORK / "packets" / f"{label}.json"
        answer_file = WORK / "keys" / f"{label}-planted.json"
        write(case_file, packet)
        write(answer_file, truth)
        receipts[label] = dict(packet=pin(case_file), answer=pin(answer_file), known_key_replayed=9,
                               glyphs=sum(LENGTHS), windows=starts, seed=1650100+i)
        cases[label] = packet
    for i, label in enumerate(("en0", "fi0")):
        role = label[:2] + "-shuffle"
        rng = Random(1650200+i)
        packet = cases[label]
        control, shuffles = packet, []
        for b in range(9):
            control, evidence = shuffle_body(control, b, rng.getrandbits(64))
            shuffles.append(evidence)
        assert check_crop(control) == check_crop(packet)
        assert all(a != b for a, b in zip(control["ciphertext"], packet["ciphertext"], strict=True))
        path = WORK / "packets" / f"{role}.json"
        write(path, control)
        cases[role] = control
        receipts[role] = dict(packet=pin(path), source=label, seed=1650200+i, shuffles=shuffles)
    write(OUT / "FRESH_INPUTS.json", receipts)
    return cases


def prefix(label, packet):
    cropped = check_crop(packet)
    path, output = (WORK / "tmp" / f"{label}-prefix-{role}.json" for role in ("input", "output"))
    write(path, cropped)
    run = child(label + "-prefix", lambda stop: [
        sys.executable, "-B", "scripts/s770_1650_prefix.py", output, stop, 900, path
    ], 900, uses_deadline=True, allowed_cap=True)
    raw = read(output) if output.exists() else {}
    key = raw.get("certificate")
    first = raw.get("first_verified_awake_seconds")
    if run["status"] != "EXIT":
        # A timely, durable verified result remains creditable if teardown
        # is killed at the cap.
        status = "SAT" if key and first is not None and first < 900 else "TIME_CAP"
    else:
        status = raw["status"]
    run |= dict(solver_status=status, build_seconds=raw.get("build_seconds"), first_verified_awake_seconds=first,
                cnf=raw.get("current_cnf"), sat=raw.get("sat"), input=pin(path),
                raw_output=pin(output) if output.exists() else None)
    if status == "SAT":
        assert first is not None and first < 900
        run["verified_replay"] = independent_positions(cropped, key)
        assert run["verified_replay"] == raw["independent_replay"]
        key_path = WORK / "keys" / f"{label}-recovered-prefix.json"
        write(key_path, key)
        run["key"] = pin(key_path)
    else:
        key = None
    write(OUT / f"PREFIX_{label}.json", run)
    return run, recipe.key_only(key) if key else None


def fresh():
    with stage("stage 3 source checks and four round trips"):
        cases = fresh_inputs()
    rows = {}
    for index, (label, packet) in enumerate(cases.items(), 1):
        with stage(f"stage 3 {label} pipeline"):
            run, key = prefix(label, packet)
            row = rows[label] = dict(prefix=run, pool_ran=False)
            if key is not None:
                text = clear_replay(packet, key)
                weak, means = weak_body(text, label[:2])
                group = pool_panel(label, index, packet, key, text, weak, label[:2])
                row |= dict(pool_ran=True, weak_body_one_based=weak+1, suffix_scores=means,
                            pool_receipt=pin(OUT / f"POOL_{label}-b{weak+1}.json"))
            if index == 2 and all(item["prefix"]["solver_status"] == "TIME_CAP" for item in rows.values()):
                break
    stop = len(rows) == 2
    write(OUT / "FRESH_SEAL.json", dict(
        status="STOP_AFTER_TWO_PREFIX_CAPS" if stop else "COMPLETE",
        outcomes=rows, unrun=[label for label in cases if label not in rows]))
    grades, null_tested, null_picks, shuffle_tested, shuffle_picks = {}, 0, 0, 0, 0
    for label, row in rows.items():
        is_shuffle = label.endswith("-shuffle")
        shuffle_tested += is_shuffle
        if not row["pool_ran"]:
            continue
        group = read(ROOT / row["pool_receipt"]["path"])
        controls = [pool for name, pool in group["pools"].items() if name != "query"]
        null_tested += sum(pool["status"] == "COMPLETE" for pool in controls)
        null_picks += sum(pool["selection"] is not None for pool in controls)
        selection = selected(group)
        if is_shuffle:
            shuffle_picks += selection is not None
            continue
        packet = cases[label]
        truth = read(WORK / "keys" / f"{label}-planted.json")
        key = read(ROOT / row["prefix"]["key"]["path"])
        text = clear_replay(packet, key)
        grades[label] = dict(prefix_key=grade(packet, truth, key | dict(plaintext=text) if None not in text else None),
                             selector=grade(packet, truth, selection))

    found = sum(row["prefix"]["solver_status"] == "SAT" for label, row in rows.items()
                if not label.endswith("-shuffle"))
    direct = sum(row["prefix_key"]["qualified"] for row in grades.values())
    picked = sum(row["selector"]["qualified"] for row in grades.values())
    incomplete_controls = any(
        p["status"] != "COMPLETE"
        for row in rows.values() if row["pool_ran"]
        for p in read(ROOT / row["pool_receipt"]["path"])["pools"].values())
    write(OUT / "FRESH_GRADES.json", dict(
        attempted_plants=sum(not label.endswith("-shuffle") for label in rows), prefix_keys_found=found,
        qualifying_direct_replays=direct, qualifying_selector_picks=picked, total_plants=4,
        completed_matched_null_pools=null_tested, matched_null_picks=null_picks,
        full_shuffles_attempted=shuffle_tested, full_shuffle_picks=shuffle_picks,
        passed=picked >= 3 and null_picks == shuffle_picks == 0 and shuffle_tested == 2
        and not incomplete_controls, grades=grades))


if __name__ == "__main__":
    assert read(OUT / "CHECKS.json")["status"] == "PASS"
    task, = sys.argv[1:]
    if task == "opened":
        with stage("stage 2 opened 770 positive"):
            archived()
    elif task == "fresh":
        with stage("stage 3 fresh development row"):
            fresh()
    else:
        raise ValueError("Expected opened or fresh")
