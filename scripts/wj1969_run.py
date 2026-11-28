"""Run and record the bounded Separator16 window experiment."""
from importlib.metadata import version
from secrets import randbits
import subprocess
import sys

from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
from jc1962_cases import PARENT_INPUTS
from jl1966_cases import at_zero, score
import jl1966_run as prior

OUT = ROOT / "results/windowjoin_1969_20261128"
WORK = OUT / "generated"
BASE = "7a33c9c97"
CAP = 900
PILOTS = ("EN1", "FI1")
LADDER = (36, 24, 18, 12, 6, 0)


def checkpoint(label, **details):
    start = read(OUT / "START.json")
    row = dict(utc=utc(), awake_seconds=round(awake() - start["start_awake"], 3),
               **details)
    write(OUT / f"{label}.json", row)
    print(label, row["awake_seconds"], flush=True)
    return row


def stage(label, intake=False):
    start = read(OUT / "START.json")
    deadline = start["start_awake"] + (1200 if intake else 12600 - 180)
    assert awake() < deadline, (label, "awake limit")
    checkpoint(f"{label}_START", free_bytes=free_disk(), deadline_awake=deadline)
    return deadline


def configure():
    environment(WORK / "tmp")
    interruptible()
    prior.guard.WORK = WORK
    prior.guard.LAUNCHER = WORK / "limit"
    prior.guard.launch = prior.launch


def replay():
    end = stage("STAGE0", intake=True)
    configure()
    archive = WORK / BASE
    archive.mkdir(exist_ok=True)
    names = ("jl1966_model.py", "jl1966_worker.py", "jl1966_limit.c", "sh1723_limit.c")
    for name in names:
        content = prior.git("show", f"{BASE}:scripts/{name}")
        (archive / name).write_bytes(content)
        assert content == (ROOT / "scripts" / name).read_bytes()
    old = read(prior.FREEZE)
    sources = [verify(row) for row in old["source"]]
    subprocess.run(["clang", "-O2", str(archive / "jl1966_limit.c"),
                    "-o", str(prior.guard.LAUNCHER)], check=True)
    subprocess.run(["clang", "-O2", "-dynamiclib", "-DSH1723_LIBRARY",
                    str(archive / "sh1723_limit.c"), "-o", str(WORK / "mf1956_vm.dylib")], check=True)
    path = prior.frozen_packet(WORK / "archive-replay", 36, "EN1")
    assert verify(old["practice_packets"])
    rows, _ = prior.batch(prior.jobs({"EN1": path}), end)
    row = rows["EN1"]
    score(row, "EN1", PARENT_INPUTS)
    reference = read(prior.OUT / "K36_v2.json")["cases"]["EN1"]
    hashes = {key: row[key]["sha256"] == reference[key]["sha256"] if row[key] else False
              for key in ("input", "witnesses")}
    assert row["read"] and row["reencrypted_messages"] == 9 and all(hashes.values()), row
    checkpoint("ARCHIVE_REPLAY", base=BASE, sources_verified=len(sources),
               archived_sources=[pin(archive / name) for name in names], hashes=hashes, case=row)


def changed_pilots(*selected):
    from wj1969_cases import emit, packet, physical
    from wj1969_windows import FIELDS, agrees, equalities, project

    selected = selected or PILOTS
    configure()
    end = read(OUT / "STAGE0_START.json")["deadline_awake"]
    old = read(prior.FREEZE)
    frame = read(ROOT / old["frame"]["path"])["framing"]
    planted = frame["planted_windows"]
    pilot_pins = read(PARENT_INPUTS.parent / "STAGE0.json")["plants"]
    result, files, bodies = {}, {}, {}
    evaluator = WORK / "pilot-evaluator"
    for tag in PILOTS:
        answer_path = PARENT_INPUTS / f"{tag}-answer.json"
        verify(pilot_pins[tag]["answer"], answer_path)
        answer = read(answer_path)
        plain = answer["plaintext"]
        result[tag] = dict(planted_windows=[], designed_copy_windows=0,
                           incidental_exact_geometry_windows=[w for w in planted
                                                              if agrees(plain, equalities([w]))])
        copied = answer | {"plaintext": project(plain, planted)}
        cipher = physical(copied, frame)
        emit(evaluator / f"{tag}-answer.json", copied)
        bodies[tag] = dict(ciphertext=cipher, planted_windows=planted)
        files[tag] = emit(WORK / "copied-v2-verified" / tag / "input.json",
                          packet(cipher, copied["plaintext"], 36))
    fresh = read(prior.OUT / "FRESH_DRAWS.json")["cases"]
    for tag, spec in fresh.items():
        answer = read(ROOT / verify(spec["encoder_answer"])["path"])
        result[tag] = dict(planted_windows=[], designed_copy_windows=0,
                           incidental_exact_geometry_windows=[w for w in planted
                                                              if agrees(answer["plaintext"], equalities([w]))])
    checkpoint("INTAKE_GEOMETRY", original=result, copied_pilots=pin(
        emit(OUT / "PILOT_CIPHERTEXT.json", bodies)), copied_planted_windows=planted,
        window_fields=FIELDS,
        geometry_order=["E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"],
        method="Retained each pilot's plaintext and key before applying the 1942 copy projection. "
               "The six archived draws used tree_source without that projection.")

    rows, _ = prior.batch(prior.jobs({tag: files[tag] for tag in selected}), end)
    for tag, row in rows.items():
        score(row, tag, evaluator)
        checkpoint(f"COPIED_V2_{tag}", case=row)




def geometry():
    return read(ROOT / read(prior.FREEZE)["frame"]["path"])["framing"]


def intake_summary():
    from wj1969_cases import packet

    rows = {tag: read(OUT / f"COPIED_V2_{tag}.json")["case"] for tag in PILOTS}
    bodies = read(OUT / "PILOT_CIPHERTEXT.json")
    patterns = {}
    for tag, item in bodies.items():
        answer = read(WORK / "pilot-evaluator" / f"{tag}-answer.json")
        patterns[tag] = {str(k): packet(item["ciphertext"], answer["plaintext"], k)["pattern"]
                         for k in LADDER}
        frozen = read(ROOT / rows[tag]["input"]["path"])
        assert frozen["pattern"] == patterns[tag]["36"]
    write(OUT / "PILOT_PATTERNS.json", patterns)
    checkpoint("STAGE0", cases=rows, reconstructed=True, patterns=pin(OUT / "PILOT_PATTERNS.json"),
               copy_geometry=pin(OUT / "INTAKE_GEOMETRY.json"),
               historical_replay=pin(OUT / "ARCHIVE_REPLAY.json"))


def detector():
    from wj1969_windows import Detector
    return Detector(WORK)


def books():
    old = read(prior.FREEZE)
    source = read(ROOT / old["source_plan"]["path"])["book_pins"]
    return old["fresh_books"], source


def calibration():
    from wj1969_cases import CALIBRATION, book_tokens, copied_draw, emit, physical
    from wj1969_windows import audit

    configure()
    stage("STAGE1")
    rule = checkpoint("DETECTOR_RULE", revision=BASE,
                      sources=[pin(ROOT / "scripts" / name) for name in (
                          "eg1279_detect.cpp", "fs1883_geometry.py", "wj1969_windows.py")],
                      rule="Committed raw maximal windows: at least 24 glyphs, three repeats, "
                           "at most a quarter literal labels, exclude the shared-prefix cut. "
                           "Use the full span before 1884's nine-cell trimming.",
                      units="Distinct aligned cell pairs. Precision grades actual plaintext "
                            "equality. Also report overlap precision and planted-cell recall.",
                      gate="Pooled planted-cell recall at least 80%; report each case.")
    scanner = detector()
    frame = geometry()
    truth = frame["planted_windows"]
    cases, ct_bundle = {}, {}
    pilots = read(OUT / "PILOT_CIPHERTEXT.json")
    for tag, record in pilots.items():
        cipher = record["ciphertext"]
        plain = read(WORK / "pilot-evaluator" / f"{tag}-answer.json")["plaintext"]
        cases[tag] = audit(scanner, cipher, plain, truth)
    raw, source = books()
    corpora = {tag: book_tokens(item, source[tag]) for tag, item in raw.items()}
    for tag, (edition, seed) in CALIBRATION.items():
        answer, offsets = copied_draw(frame, corpora[edition], seed)
        cipher = physical(answer, frame)
        save = emit(WORK / "detector-evaluator" / f"{tag}-answer.json", answer)
        ct_bundle[tag] = cipher
        cases[tag] = audit(scanner, cipher, answer["plaintext"], truth) | dict(
            seed=seed, source_edition=source[edition]["id"], source_offsets=offsets, truth=pin(save))
    fields = ("planted_cells", "detected_cells", "recovered_planted_cells", "equal_detected_cells")
    totals = {field: sum(row[field] for row in cases.values()) for field in fields}
    recall = totals["recovered_planted_cells"] / totals["planted_cells"]
    checkpoint("STAGE1", gate_pass=recall >= 0.8, rule=pin(OUT / "DETECTOR_RULE.json"),
               detected_planted_recall=recall,
               detected_plaintext_precision=totals["equal_detected_cells"] / totals["detected_cells"],
               detected_planted_precision=totals["recovered_planted_cells"] / totals["detected_cells"],
               case_count=len(cases), cases=cases, totals=totals,
               detection_ciphertexts=pin(emit(OUT / "DETECTOR_PACKETS.json", ct_bundle)))


def launch_v3(args, log, end, cap):
    free_disk()
    if awake() >= end:
        raise TimeoutError("No awake time remains to launch the solver")
    cmd = [str(prior.guard.LAUNCHER), str(5 << 30), str(cap), sys.executable, "-B",
           str(ROOT / "scripts/wj1969_worker.py"), str(WORK), *map(str, args)]
    with log.open("xb") as stream:
        child = subprocess.Popen(cmd, stdout=stream, stderr=subprocess.STDOUT, cwd=ROOT)
    return dict(process=child, utc=utc(), start=awake(), peak=0, threads=0, stdout=log,
                cpu_outer=cap)


def batch(files, end, mode="first"):
    from wj1969_windows import agrees, equalities

    prior.guard.launch = launch_v3
    prior.at_zero = lambda packet: at_zero({k: v for k, v in packet.items() if k != "windows"})
    jobs = [(tag, ("solve", path, mode), path.with_name("worker.log"), CAP)
            for tag, path in files.items()]
    raw = prior.guard.run_batch(jobs, end)
    rows = {}
    for tag, path in files.items():
        rows[tag] = row = prior.receipt(path, raw[tag], CAP)
        if row["witness_count"]:
            windows = read(path).get("windows", [])
            witness = read(ROOT / row["witnesses"]["path"])[0]
            assert agrees(witness["plaintext"], equalities(windows))
            row["copy_equalities_verified"] = len(set(equalities(windows)))
    return rows


def toys():
    configure()
    end = stage("STAGE2")
    prior.guard.launch = launch_v3
    target = OUT / "TOYS.json"
    log = WORK / "toys-validated.log"
    raw = prior.guard.run_batch([("toys", ("toys", target), log, 120)], end)
    assert raw["toys"]["returncode"] == 0 and read(target)["status"] == "PASS", raw
    checkpoint("TOY_PROCESS", case=raw["toys"])


def no_windows():
    configure()
    end = stage("STAGE2_ABLATION")
    files = {tag: prior.frozen_packet(WORK / "v3-windows-off" / tag, 36, tag) for tag in PILOTS}
    cases = batch(files, end)
    refs = read(prior.OUT / "K36_v2.json")["cases"]
    for tag, row in cases.items():
        score(row, tag, PARENT_INPUTS)
        row["archived_witness_hash_matches"] = bool(row["witnesses"] and
            row["witnesses"]["sha256"] == refs[tag]["witnesses"]["sha256"])
        assert row["read"] and row["reencrypted_messages"] == 9
    checkpoint("WINDOWS_OFF", cases=cases, k=36)


def freeze():
    configure()
    stage("FREEZE")
    assert read(OUT / "STAGE1.json")["gate_pass"]
    assert read(OUT / "TOYS.json")["status"] == "PASS"
    assert all(row["read"] for row in read(OUT / "WINDOWS_OFF.json")["cases"].values())
    old = read(prior.FREEZE)
    names = {item["path"] for item in old["source"]}
    names.update(f"scripts/{name}" for name in (
        "eg1279_detect.cpp", "fs1883_geometry.py", "jp1746_model.py", "ss1942_inputs.py",
        "ls1748_data.py", "el1774_model.py", "nj1775_model.py", "nj1775_run.py"))
    names.update(str(path.relative_to(ROOT)) for path in (ROOT / "scripts").glob("wj1969_*.py"))
    control_inputs = [pin(PARENT_INPUTS / f"{tag}-{law}-key.json")
                      for tag in PILOTS for law in ("W4", "L1249")]
    control_inputs += [pin(PARENT_INPUTS / f"{tag}-answer.json") for tag in ("EN2", "FI2")]
    checkpoint("FREEZE", solver="jc1969-v3", revision=BASE,
               source=[pin(ROOT / name) for name in sorted(names)],
               launcher=pin(prior.guard.LAUNCHER), detector=pin(WORK / "eg1279_detector.dylib"),
               compiler=prior.compiler_version(), python=sys.version,
               scipy=version("scipy"), python_sat=version("python-sat"),
               frame=old["frame"], public_corpora=old["fresh_books"], source_plan=old["source_plan"],
               pilots=pin(OUT / "PILOT_CIPHERTEXT.json"), pilot_patterns=pin(OUT / "PILOT_PATTERNS.json"),
               detector_rule=pin(OUT / "DETECTOR_RULE.json"),
               control_inputs=control_inputs, validated_toys=pin(OUT / "TOYS.json"),
               crib=old["crib"], gauge=old["gauge"], baseline=pin(prior.OUT / "K24_v2.json"),
               changes=["Assume one selector per detected window. Require the same reader site "
                        "at every aligned cell and read native UNSAT cores in window IDs.",
                        "Channel each observed glyph bijection in both directions across all slots "
                        "of the two entry decks. An inconsistent chart rules out that window.",
                        "For windows on the same message diagonal that overlap or touch, "
                        "reject both being true if their union has no glyph bijection."],
               cpu_cap=CAP, max_workers=2, hard_private_address_space_bytes=5 << 30,
               pilot="Report k=36 and test k=24. Stop if neither pilot reads at 24. "
                     "A pilot read requires exact plaintext up to one shared crib-anchored renaming, "
                     "with all nine messages independently re-encrypted.",
               ladder=LADDER,
               selection="Keep descending while at least one pilot reads. Select the lowest rung "
                         "with two pilot reads for controls, contamination, classes and fresh trials. "
                         "The 36 comparison remains eligible if at least one pilot reads at 24.",
               control_rule="Test W4, L1249, matched glyph shuffle, wrong opening, all right starts "
                            "shifted by one, and all right messages changed. For law and shuffle "
                            "controls detect windows on their own glyphs. Preserve the space mask "
                            "in the wrong pattern. If the donor leaves the pattern unchanged, flip "
                            "the equality of the first two nonspace cells, when present. Keyless "
                            "or witness-free CPU cap passes as quiet.",
               contamination="Add one known-false window to the 18 true planted windows. "
                             "Prefer the first bijective candidate from detections, re-pairs, then "
                             "right shifts. Record witness and native UNSAT core.",
               second="Block the first replay class and search to the same cap. Count one if proved "
                      "keyless, at least two if another is found, open if capped.",
               fresh=old["fresh_grade"], scope="Tier 1 synthetic practice only. No Eye ciphertext fit "
                     "or owner recovery-gate authorization.")
    checkpoint("STAGE2", frozen=True, freeze=pin(OUT / "FREEZE.json"))


def seed_draw():
    stage("SEEDS")
    freeze_path = OUT / "FREEZE.json"
    commit = prior.committed(freeze_path)
    assert not (OUT / "SEEDS.json").exists()
    subprocess.run(["git", "merge-base", "--is-ancestor", commit, "origin/main"], cwd=ROOT, check=True)
    checkpoint("SEEDS", freeze_commit=commit, freeze=pin(freeze_path),
               seeds={label: randbits(160) for label in ("fresh-EN1", "fresh-EN2", "fresh-FI1", "fresh-FI2")})


def audit_freeze():
    stage("VERIFY_FREEZE")
    plan = read(OUT / "FREEZE.json")
    for item in [*plan["source"], plan["launcher"], plan["detector"], plan["frame"],
                 plan["source_plan"], plan["pilots"], plan["pilot_patterns"], plan["detector_rule"],
                 plan["validated_toys"],
                 *plan["public_corpora"].values(), *plan["control_inputs"]]:
        verify(item)
    seeds = read(OUT / "SEEDS.json")
    verify(seeds["freeze"])
    subprocess.run(["git", "merge-base", "--is-ancestor", prior.committed(OUT / "SEEDS.json"),
                    "origin/main"], cwd=ROOT, check=True)
    checkpoint("VERIFY_FREEZE", sources_verified=len(plan["source"]), pushed_seeds=True)
    return seeds["seeds"]


def rung(k):
    from wj1969_cases import emit, packet

    end = stage(f"K{k}")
    files = {}
    scanner = detector()
    patterns = read(OUT / "PILOT_PATTERNS.json")
    detections = read(OUT / "STAGE1.json")["cases"]
    for tag, item in read(OUT / "PILOT_CIPHERTEXT.json").items():
        answer = read(WORK / "pilot-evaluator" / f"{tag}-answer.json")
        cipher = item["ciphertext"]
        windows = scanner(cipher)
        assert windows == list(map(tuple, detections[tag]["detected"]))
        inputs = packet(cipher, answer["plaintext"], k, windows)
        assert inputs["pattern"] == patterns[tag][str(k)]
        files[tag] = emit(WORK / "v3" / f"K{k}" / tag / "input.json", inputs)
    rows = batch(files, end)
    for tag, row in rows.items():
        score(row, tag, WORK / "pilot-evaluator")
    checkpoint(f"K{k}", cases=rows, k=k, reads=sum(row["read"] for row in rows.values()))
    return sum(row["read"] for row in rows.values())


def controls(k):
    from cm1959_run import DONORS
    from wj1969_cases import emit, packet, shuffled, wrong_windows
    from wj1969_model import chart
    from wj1969_windows import agrees, equalities

    end = stage("CONTROLS")
    scanner = detector()
    evaluator = WORK / "pilot-evaluator"
    frame = geometry()
    opening = list(map(tuple, frame["opening_pairs"]))
    files, wrong_added, unavailable = {}, {}, {}

    def save(tag, kind, cipher, plain, windows, donor=None):
        label = f"{tag}-{kind}"
        inputs = packet(cipher, plain, k, windows, donor)
        files[label] = emit(WORK / "controls" / label / "input.json", inputs)

    for label, (tag, item) in enumerate(read(OUT / "PILOT_CIPHERTEXT.json").items()):
        from cd1917_intake import encode

        plain = read(evaluator / f"{tag}-answer.json")["plaintext"]
        cipher = item["ciphertext"]
        windows = scanner(cipher)
        for law in ("W4", "L1249"):
            null_key = read(PARENT_INPUTS / f"{tag}-{law}-key.json")
            glyphs = encode(null_key["sites"], null_key["q"], null_key["rows"], plain)
            save(tag, law, glyphs, plain, scanner(glyphs))
        glyphs = shuffled(cipher, opening, k, 19694001 + label)
        save(tag, "shuffle", glyphs, plain, scanner(glyphs))
        donor = read(PARENT_INPUTS / f"{DONORS[tag]}-answer.json")["plaintext"]
        wrong_crib = packet(cipher, plain, k, donor=donor)["pattern"]
        if wrong_crib != packet(cipher, plain, k)["pattern"]:
            save(tag, "wrong-pattern", cipher, plain, windows, donor)
        else:
            unavailable[f"{tag}-wrong-pattern"] = ("Fewer than two ordinary opening cells "
                                                      "leave no equality to break.")
        shifted, repaired = wrong_windows(cipher, windows)
        save(tag, "shifted", cipher, plain, shifted)
        save(tag, "repaired", cipher, plain, repaired)
        truth = [tuple(w) for w in item["planted_windows"]]
        candidates = [w for w in [*windows, *repaired, *shifted]
                      if not agrees(plain, equalities([w]))]
        wrong = next((w for w in candidates if chart(cipher, w) is not None), candidates[0])
        wrong_added[f"{tag}-contaminated"] = dict(index=len(truth), window=wrong)
        save(tag, "contaminated", cipher, plain, [*truth, wrong])

    rows = batch(files, end)
    for tag, added in wrong_added.items():
        core = rows[tag]["progress"].get("window_core")
        rows[tag].update(added_window=added, names_wrong_window=added["index"] in (core or []))
    bundle = emit(OUT / "CONTROL_PACKETS.json", {tag: read(path) for tag, path in files.items()})
    checkpoint("CONTROLS", k=k, cases=rows, unavailable=unavailable, packet_bundle=pin(bundle),
               quiet=all(row["status"] in {"KEYLESS", "CAPPED"} and not row["witness_count"]
                         for row in rows.values()))


def second_classes(k):
    from wj1969_cases import emit

    end = stage("REPLAY_CLASSES")
    files = {}
    for tag, row in read(OUT / f"K{k}.json")["cases"].items():
        files[tag] = path = emit(WORK / "second" / tag / "input.json", read(ROOT / row["input"]["path"]))
        witness = read(ROOT / row["witnesses"]["path"])[0]
        emit(path.with_name("blocked_replay.json"), witness["plaintext"])
    rows = batch(files, end, "second")
    for row in rows.values():
        row.update(classes_lower_bound=1 + bool(row["witness_count"]),
                   count_exact=row["status"] == "NO_SECOND")
    checkpoint("REPLAY_CLASSES", k=k, cases=rows)


def fresh(k, seeds):
    from wj1969_cases import book_tokens, copied_draw, emit, packet, physical

    end = stage("FRESH")
    scanner = detector()
    frame = geometry()
    raw, source = books()
    files, draws, texts = {}, {}, []
    evaluator = WORK / "fresh-evaluator"
    for tag, seed in seeds.items():
        edition = tag.removeprefix("fresh-")
        corpus = book_tokens(raw[edition], source[edition])
        answer, offsets = copied_draw(frame, corpus, seed)
        assert answer["plaintext"] not in texts
        texts.append(answer["plaintext"])
        cipher = physical(answer, frame)
        answer_path = emit(evaluator / f"{tag}-answer.json", answer)
        files[tag] = emit(WORK / "fresh-solver" / tag / "input.json",
                          packet(cipher, answer["plaintext"], k, scanner(cipher)))
        draws[tag] = dict(source_edition=source[edition]["id"], seed=seed, source_offsets=offsets,
                          evaluator=pin(answer_path), input=pin(files[tag]))
    del texts, answer
    bundle = emit(OUT / "FRESH_PACKETS.json", {tag: read(path) for tag, path in files.items()})
    checkpoint("FRESH_DRAWS", k=k, cases=draws, packet_bundle=pin(bundle))
    rows = batch(files, end)
    checkpoint("FRESH_SEALED", k=k, cases=rows)
    for tag, row in rows.items():
        score(row, tag, evaluator, threshold=98)
    checkpoint("FRESH", k=k, cases=rows, reads=sum(row["read"] for row in rows.values()), cases_total=4)


def experiment():
    configure()
    seeds = audit_freeze()
    stage("STAGE3")
    at_36 = rung(36)
    at_24 = rung(24)
    reads = {36: at_36, 24: at_24}
    checkpoint("STAGE3", reads=reads, passes=at_24 > 0,
               v2_copied_baseline=pin(OUT / "STAGE0.json"),
               v2_historical_baseline=pin(prior.OUT / "K36_v2.json"))
    if not at_24:
        checkpoint("DECISION", selected_k=None, reads=reads, stop="Pilot power gate")
        return
    stage("STAGE4")
    for k in LADDER[2:]:
        reads[k] = rung(k)
        if not reads[k]:
            break
    selected = min((k for k, count in reads.items() if count == 2), default=None)
    checkpoint("DECISION", selected_k=selected, reads=reads, stop=None)
    if selected is None:
        checkpoint("STAGE4", selected_k=None, stop="No rung read both pilots")
        return
    controls(selected)
    second_classes(selected)
    checkpoint("STAGE4", selected_k=selected, reads=reads)
    fresh(selected, seeds)
    checkpoint("STAGE5", selected_k=selected, fresh=pin(OUT / "FRESH.json"))


if __name__ == "__main__":
    actions = (replay, changed_pilots, intake_summary, calibration, toys, no_windows,
               freeze, seed_draw, experiment)
    {action.__name__: action for action in actions}[sys.argv[1]](*sys.argv[2:])
