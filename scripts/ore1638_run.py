"""Run and grade the frozen 840-known one-row practice comparison."""

from collections import Counter
from hashlib import file_digest, sha256
import json
from math import isclose
from os import environ
from pathlib import Path
from random import Random
import re
from resource import RUSAGE_CHILDREN, getrusage
from shutil import disk_usage
import subprocess
import sys
from time import process_time
import unicodedata

from fm1577_common import LENGTHS, ROOT, awake, decrypt, draw_row, encrypt, read, utc, write
from ore1638_checks import legal_witness, literal_read, run_toys
from ore1638_search import (CAP, CUTS, WORK, body_evidence, c1, choose, constraints,
                            model_for, pool_receipt, score, text_hash)

OUT = ROOT / "results/onerowending840_1638_20261122"
LANE1 = ROOT.parent / "NoitaEyePuzzle"
ASSETS = LANE1 / "generated/sf1593/assets"
PREVIOUS = ROOT / "results/prefix840long_1628_20261122"
ROBUST = ROOT / "results/robustending840_1631_20261122"
POSITIVE = "W4-29-FI1-floor"
SOURCES = {
    "en": "results/near_class_replication_20261025/generated/sources/pg1400.txt",
    "fi": "data/reference_texts/kalevala_finnish_pg7000.txt",
}
SEEDS = {"en": 1638101, "fi": 1638102}
CONTROL_SEEDS = {"en": 1638201, "fi": 1638202, "FI1": 1638203}
PILOT_WEAK = {"en": 6, "fi": 7}
MARKERS = (16, 22, 23, 25, 9, 5, 2, 1, 6)
SOURCE_LIMIT, ROW_LIMIT, SHUFFLE_LIMIT = 2048, 4096, 2048
TRUTH_SCORE = (-2.42, -2.20)
MIN_DAMAGE = 18
REQUIRED = 1007
MIN_DISK = 6 << 30
ENV = dict(environ, OPENBLAS_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1",
           OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1",
           TMPDIR=str(WORK), XDG_CACHE_HOME=str(WORK / "cache"))


def digest(path):
    with path.open("rb") as source:
        return file_digest(source, "sha256").hexdigest()


def pin(path, base=ROOT):
    return dict(path=str(path.relative_to(base)), bytes=path.stat().st_size, sha256=digest(path))


def checked(spec, path, base=ROOT):
    assert spec["path"] == path
    local = base / path
    assert pin(local, base) == spec, path
    return local


def pack_cipher(text, key, sites):
    return encrypt(text, key["q"], key["T"], sites)


def json_sha(data):
    return sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def key_only(candidate):
    return {field: candidate[field] for field in ("q", "T")}


def make_certificate(packet, key):
    text = decrypt(packet["ciphertext"], key["q"], key["T"], packet["sites"])
    if text is None:
        return None
    out = key | {"plaintext": text}
    assert legal_witness(packet, out) == 9
    return out


def grade(packet, truth, candidate):
    assert legal_witness(packet, truth) == 9
    if candidate is None:
        return dict(passed=False, correct=None, exact_messages=0)
    exact = legal_witness(packet, candidate)
    residuals = [dict(body_one_based=b + 1, position_zero_based=t, status="SAT")
                 for b, (left, right) in enumerate(zip(candidate["plaintext"], truth["plaintext"], strict=True))
                 for t, (x, y) in enumerate(zip(left, right, strict=True)) if x != y]
    assert sum(map(len, candidate["plaintext"])) == 1027
    correct = 1027 - len(residuals)
    return dict(passed=correct >= REQUIRED and exact == 9, correct=correct, exact_messages=exact,
                residuals=residuals, equivalence="exact" if not residuals else "both legal keys replay all nine")


def normalized(path):
    raw = path.read_text()
    start = re.search(r"^\*\*\* START .*\n", raw, flags=re.M).end()
    end = re.search(r"^\*\*\* END ", raw, flags=re.M).start()
    source = unicodedata.normalize("NFKD", raw[start:end].lower())
    source = "".join(x for x in source if not unicodedata.combining(x))
    return [26 if x == " " else ord(x) - ord("a")
            for x in re.sub("[^a-z]+", " ", source).strip()]


def shape(text=None):
    sites = [29 * x // 27 for x in range(27)]
    return dict(n=29, a=27, sites=sites, names=[], moves=[],
                ciphertext=[[0] * length for length in LENGTHS],
                crib=[(body[:cut] if text is not None else [0] * cut) + [None] * (length - cut)
                      for body, cut, length in zip(text or [None] * 9, CUTS, LENGTHS, strict=True)],
                lm="-", source_model="-")


def scores_pass(model, text, language):
    return min(body_evidence(model, text, language)["means"]) >= read(c1.GUARDS)["cutoffs"]["worst_message"][language]


def draw_source(language, deadline):
    corpus = normalized(ROOT / SOURCES[language])
    rng = Random(SEEDS[language])
    weak = PILOT_WEAK[language]
    _, model = model_for(shape(), language, ASSETS)
    for draw in range(1, SOURCE_LIMIT + 1):
        assert awake() < deadline
        offsets = [rng.randrange(len(corpus) * j // 9, len(corpus) * (j + 1) // 9 - length)
                   for j, length in enumerate(LENGTHS)]
        text = [corpus[start:start + length] for start, length in zip(offsets, LENGTHS, strict=True)]
        used = {x for line in text for x in line}
        marker = next((x for x in MARKERS if x not in used), None)
        if marker is None:
            continue
        text[weak][CUTS[weak] - 1] = marker
        old4 = model.score(text, 4)
        if TRUTH_SCORE[0] <= old4 <= TRUTH_SCORE[1] and scores_pass(model, text, language):
            return text, marker, dict(source_draw=draw, windows=offsets, plant_old4=old4), rng
    raise ValueError(f"No {language} source within the frozen {SOURCE_LIMIT} draws")


def plant_key(text, sites, rng, deadline):
    q = rng.sample(range(29), 29)
    followers = [set() for _ in sites]
    for line in text:
        for x, y in zip(line, line[1:]):
            followers[x].add(y)
    rows = []
    for x, followers_x in enumerate(followers):
        for _ in range(ROW_LIMIT):
            assert awake() < deadline
            row = draw_row(rng, 29, "W4")
            if all((row[sites[y]] + 1) % 29 != sites[x] for y in followers_x):
                rows.append(row)
                break
        else:
            raise ValueError(f"No repeat-free practice row in {ROW_LIMIT} draws")
    return dict(q=q, T=rows, plaintext=text)


def pilot_plant(language, deadline):
    weak = PILOT_WEAK[language]
    text, marker, provenance, rng = draw_source(language, deadline)
    packet = shape(text)
    truth = plant_key(text, packet["sites"], rng, deadline)
    packet["ciphertext"] = pack_cipher(text, truth, packet["sites"])
    assert legal_witness(packet, truth) == 9
    case, model = model_for(packet, language, ASSETS)
    assert choose(case, [score(model, truth)])[1] == "R2"
    cut = CUTS[weak]
    assert [(b, t) for b, line in enumerate(text) for t, x in enumerate(line) if x == marker] == [(weak, cut - 1)]
    for draw in range(1, ROW_LIMIT + 1):
        assert awake() < deadline
        row = draw_row(rng, 29, "W4")
        if row == truth["T"][marker]:
            continue
        key = key_only(truth)
        key["T"] = truth["T"].copy()
        key["T"][marker] = row
        decoded = decrypt(packet["ciphertext"], key["q"], key["T"], packet["sites"])
        if decoded is None or any(decoded[b] != text[b] for b in range(9) if b != weak):
            continue
        if decoded[weak][:cut] != text[weak][:cut]:
            continue
        damage = [t for t, (x, y) in enumerate(zip(decoded[weak], text[weak], strict=True)) if x != y]
        if len(damage) < MIN_DAMAGE:
            continue
        evidence = body_evidence(model, decoded, language)
        if not evidence["eligible"] or evidence["weak_one_based"] != weak + 1:
            continue
        seed = key | dict(plaintext=decoded)
        if choose(case, [score(model, seed)])[1] != "abstain":
            continue
        assert legal_witness(packet, seed) == 9
        assert cut <= damage[0] < len(text[weak])
        return packet, seed, truth, weak, provenance | dict(alternate_draw=draw, marker=marker,
                row_update_clock_one_based=cut, first_changed_letter_one_based=damage[0]+1,
                seed_residuals=len(damage))
    raise ValueError(f"No {language} legal weak seed within the frozen {ROW_LIMIT} draws")


def make_control(packet, weak, label):
    rng = Random(CONTROL_SEEDS[label])
    ct = packet["ciphertext"]
    prefix, suffix = ct[weak][:CUTS[weak]], ct[weak][CUTS[weak]:]
    for draw in range(1, SHUFFLE_LIMIT + 1):
        shuffled = rng.sample(suffix, len(suffix))
        line = prefix + shuffled
        if shuffled != suffix and all(x != y for x, y in zip(line, line[1:])):
            break
    else:
        raise ValueError(f"No changed, repeat-free shuffle within {SHUFFLE_LIMIT} draws")
    control = packet | dict(ciphertext=ct.copy())
    control["ciphertext"][weak] = line
    assert Counter(shuffled) == Counter(suffix)
    assert [bytes(b[:cut]) for b, cut in zip(control["ciphertext"], CUTS, strict=True)] == [
        bytes(b[:cut]) for b, cut in zip(ct, CUTS, strict=True)]
    assert all(bytes(a) == bytes(b) for i, (a, b) in enumerate(zip(control["ciphertext"], ct, strict=True))
               if i != weak)
    return control, dict(weak_body_one_based=weak+1, draw=draw, glyph_multiset=sorted(Counter(suffix).items()),
                         changed=sum(x != y for x, y in zip(suffix, shuffled, strict=True)),
                         crop_sha256=json_sha([body[:cut] for body, cut in zip(ct, CUTS, strict=True)]))


def compact(key):
    if key is None:
        return None
    return dict(reset=key["q"], displaced_rows=[[(i, x) for i, x in enumerate(row) if i != x]
                                                  for row in key["T"]])


def expand(record, n):
    rows = []
    for edits in record["displaced_rows"]:
        row = list(range(n))
        for site, old in edits:
            row[site] = old
        rows.append(row)
    return dict(q=record["reset"], T=rows)


class Run:
    def __init__(self):
        self.clock = read(WORK / "clock.json")
        self.stop = self.clock["start_awake"] + self.clock["cap_seconds"]
        self.events = []
        self.workers = []
        self.cpu_start = process_time()

    def mark(self, name, state, reserve=0):
        now = awake()
        assert now + reserve < self.stop, f"Awake limit prevents {name}"
        event = dict(stage=name, state=state, utc=utc(), elapsed_awake_s=now - self.clock["start_awake"],
                     remaining_awake_s=self.stop - now)
        self.events.append(event)
        write(OUT / "STAGES.json", dict(clock=self.clock, stages=self.events))
        print(event, flush=True)
        return event

    def freeze(self):
        self.mark("freeze", "started", reserve=60)
        binding = read(ROBUST / "RULE_FREEZE.json")
        prior = read(PREVIOUS / "FREEZE.json")
        prior_pins = read(ROOT / "results/freshgate960_1605_20261122/PINS.json")["files"]
        assets = binding["language_assets"]
        for spec in assets:
            assert spec in prior_pins
            checked(spec, spec["path"], LANE1)
        checked(binding["guards"], str(c1.GUARDS.relative_to(ROOT)))
        sources = binding["sources"]["pilot"]
        for language, path in SOURCES.items():
            checked(sources[language], path)
        assert prior["cuts"] == list(CUTS) and sum(CUTS) == 840
        archive = read(ROBUST / "ARCHIVE_840_SEAL.json")
        assert archive["inputs"]["plant"] == prior["inputs"]["FI1"]["plant"]
        pinned_code = ("ore1638_search.cpp", "ore1638_search.py", "ore1638_run.py", "ore1638_checks.py",
                       "fm1577_common.py", "pf1474_select.py", "rv1454_grade.py", "lf1458_grade.py",
                       "lb1394_common.py", "lr1434_score.py", "lg1603_worker.py")
        relevant = [PREVIOUS / filename for filename in ("FREEZE.json", "PREFLIGHT.json", "SEAL_FI1.json",
                                                         "CASE_FI1.json", "PREFIX_FI1.json")]
        relevant.extend(ROBUST / filename for filename in ("RULE_FREEZE.json", "POSITIVE_899.json",
                                                               "ARCHIVE_840_SEAL.json"))
        positive = read(ROBUST / "POSITIVE_899.json")
        write(OUT / "FREEZE.json", dict(utc=utc(), cuts=CUTS, code=[pin(ROOT / "scripts" / x) for x in pinned_code],
                   protocol=pin(OUT / "PLAN.md"), historical_receipts=[pin(path) for path in relevant],
                   read_only_lane_1=str(LANE1), language_assets=assets, guards=binding["guards"], sources=sources,
                   archive_FI1_inputs={k: prior["inputs"]["FI1"][k]
                                       for k in ("plant", "prefix", "opened_answer")},
                   positive_899_inputs=positive["inputs"],
                   build=pin(WORK / "sweep.dylib"),
                   toy_seeds=[1638001, 1638002], pilot_seeds=SEEDS, weak_bodies_one_based={
                       l: i+1 for l, i in PILOT_WEAK.items()}, control_seeds=CONTROL_SEEDS,
                   marker_order=MARKERS, source_limit=SOURCE_LIMIT, row_limit=ROW_LIMIT, shuffle_limit=SHUFFLE_LIMIT,
                   plant_4gram_range=TRUTH_SCORE, min_seed_residuals=MIN_DAMAGE,
                   inclusive_cap_seconds=CAP, thresholds=dict(known=840, accurate=REQUIRED)))
        self.mark("freeze", "checkpointed")

    def positive(self):
        self.mark("toy and 899 replay", "started", reserve=60)
        cpu = process_time()
        toy = run_toys(min(self.stop-60, awake()+45))
        write(OUT / "TOYS.json", dict(cases=toy, total=len(toy),
              key_comparisons=sum(row["keys_tested"] for row in toy),
              legal_witnesses=sum(row["matches"] for row in toy),
              worker_cpu_seconds=process_time()-cpu))
        spec = read(ROBUST / "POSITIVE_899.json")
        prior = read(PREVIOUS / "PREFLIGHT.json")
        assert spec["status"] == "PASS"
        pins = {x["path"]: x for x in spec["inputs"]}
        full_path = f"generated/fg1605/inputs/899-{POSITIVE}.json"
        prefix_path = f"generated/fg1605/outputs/899-{POSITIVE}-prefix.json"
        packet = read(checked(pins[full_path], full_path, LANE1))
        prefix = read(checked(pins[prefix_path], prefix_path, LANE1))["certificate"]
        assert sum(x is not None for body in packet["crib"] for x in body) == 899
        case, model = model_for(packet, "fi", ASSETS)
        key = key_only(prefix)
        cert = make_certificate(packet, key)
        assert cert["plaintext"] == literal_read(packet, key, packet["crib"])
        entries = [score(model, cert)]
        picked, rule = choose(case, entries)
        assert picked and rule == "R2" == spec["rule"]
        # Record the fresh replay before reading the archived selection or answer.
        sealed = dict(rule=rule, exact_messages=legal_witness(packet, cert), score=pool_receipt(entries),
                      witness=compact(cert), text_sha256=text_hash(cert["plaintext"]))
        write(OUT / "POSITIVE_899_SEAL.json", sealed)
        selection, grade_pin = prior["saved_positive"], prior["archived_grade"]
        assert selection == pins[selection["path"]] and grade_pin == pins[grade_pin["path"]]
        chosen = read(checked(selection, f"generated/fg1605/outcomes/899-{POSITIVE}-selection.json", LANE1))
        assert cert == chosen["certificate"]
        saved_grade = read(checked(grade_pin, f"generated/fg1605/grades/899-{POSITIVE}.json", LANE1))
        answer_path = f"generated/fg1605/sealed/{POSITIVE}.answer.json"
        answer = read(checked(pins[answer_path], answer_path, LANE1))
        result = grade(packet, answer, cert)
        assert result["correct"] == saved_grade["correct"] == spec["grade"]["correct"] == 1027
        assert result["exact_messages"] == 9 and not result["residuals"]
        assert prior["stock_899_grade"] == spec["grade"]
        write(OUT / "POSITIVE_899.json", dict(grade=result, matched_published_certificate=True,
                                             worker_cpu_seconds=process_time()-cpu))
        self.mark("toy and 899 replay", "checkpointed")

    def pair(self, stage, label, packet, seed, weak, language, control_label):
        control, shuffled = make_control(packet, weak, control_label)
        key = key_only(seed)
        fixed = constraints(packet, seed["plaintext"], weak)
        manifest = {}
        for role, case in (("plant", packet), ("control", control)):
            path = WORK / f"{label}-{role}-input.json"
            write(path, dict(packet=case, key=key, fixed=fixed, weak=weak, language=language))
            manifest[role] = dict(packet=pin(path), ciphertext_sha256=json_sha(case["ciphertext"]))
        record = dict(stage=stage, label=label, inputs=manifest, control=shuffled,
                      common_constraints_sha256=json_sha(fixed), common_key_sha256=json_sha(key))
        return record

    def launch(self, label, role):
        self.mark(f"{label} {role}", "started", reserve=CAP+30)
        request = WORK / f"{label}-{role}-input.json"
        result_path = WORK / f"{label}-{role}-output.json"
        command = [sys.executable, "-B", str(ROOT / "scripts/ore1638_search.py"),
                   str(request), str(result_path), str(ASSETS)]
        free = disk_usage(WORK).free
        assert free >= MIN_DISK, "Insufficient free disk for the single owned worker"
        usage = getrusage(RUSAGE_CHILDREN)
        start = awake()
        deadline = start + CAP
        with (WORK / f"{label}-{role}.log").open("wb") as log:
            try:
                proc = subprocess.run([*command, repr(deadline)], cwd=ROOT, env=ENV, stdout=log,
                                      stderr=subprocess.STDOUT, timeout=max(0.01, deadline-awake()), check=False)
                external = False
                if proc.returncode:
                    raise RuntimeError(f"{label}-{role} worker exited {proc.returncode}: {log.name}")
            except subprocess.TimeoutExpired:
                external = True
        end = awake()
        final = getrusage(RUSAGE_CHILDREN)
        cpu = final.ru_utime + final.ru_stime - usage.ru_utime - usage.ru_stime
        decision = read(result_path) if result_path.exists() else dict(sweep=None)
        if external or end > deadline:
            decision.update(status="TIME_CAP", selected=None, selected_text_sha256=None, rule="abstain")
        assert decision["status"] in {"COMPLETE", "TIME_CAP"}
        stats = dict(label=label, role=role, cap_seconds=CAP, awake_seconds=end-start, cpu_seconds=cpu,
                     free_disk_bytes=free, watchdog=external, reaped=True)
        self.workers.append(stats)
        receipt = {field: value for field, value in decision.items() if field != "selected"}
        receipt.update(stats, selected_witness=compact(decision["selected"]), raw_decision=pin(result_path)
                       if result_path.exists() else None)
        write(OUT / f"SEAL_{label}_{role}.json", receipt)
        self.mark(f"{label} {role}", "checkpointed")
        return decision, receipt

    def pilot(self):
        self.mark("pilot construction", "started", reserve=4*CAP+180)
        pairs = []
        for language in ("en", "fi"):
            packet, seed, truth, weak, build = pilot_plant(language, min(self.stop-4*CAP-180, awake()+120))
            record = self.pair("pilot", language, packet, seed, weak, language, language)
            answer = WORK / f"{language}-checker-answer.json"
            write(answer, truth)
            pairs.append(record | dict(construction=build, checker_only_answer=pin(answer)))
        write(OUT / "PILOT_INPUTS.json", pairs)
        self.mark("pilot construction", "checkpointed")
        decisions = {}
        for language in ("en", "fi"):
            decisions[language] = {role: self.launch(language, role)[0] for role in ("plant", "control")}
        self.mark("pilot grading", "started")
        grades = {}
        for pair in pairs:
            language = pair["label"]
            case = read(WORK / f"{language}-plant-input.json")["packet"]
            truth = read(checked(pair["checker_only_answer"], f"generated/ore1638/{language}-checker-answer.json"))
            plant, null = (decisions[language][role] for role in ("plant", "control"))
            selected = grade(case, truth, plant["selected"])
            plant_done = plant["status"] == "COMPLETE"
            seed = make_certificate(case, read(WORK / f"{language}-plant-input.json")["key"])
            challenge = pair["construction"]
            weak, marker = pair["control"]["weak_body_one_based"] - 1, challenge["marker"]
            assert [x for x, (a, b) in enumerate(zip(truth["T"], seed["T"], strict=True)) if a != b] == [marker]
            assert truth["q"] == seed["q"] and legal_witness(case, seed) == 9
            assert seed["plaintext"][weak][CUTS[weak]-1] == marker
            assert all(seed["plaintext"][b] == truth["plaintext"][b] for b in range(9) if b != weak)
            assert seed["plaintext"][weak][CUTS[weak]:] != truth["plaintext"][weak][CUTS[weak]:]
            assert plant.get("seed_rule", "abstain") == "abstain"
            completed_silent = null["status"] == "COMPLETE" and null["selected"] is None
            if null["selected"] is not None:
                legal_witness(read(WORK / f"{language}-control-input.json")["packet"], null["selected"])
            grades[language] = dict(new_qualifies=plant_done and selected["passed"], plant=selected,
                                    seed=grade(case, truth, seed), control_completed_silent=completed_silent,
                                    control_read=null["selected"] is not None, restoring_row_exercised=True)
        passed = all(row["new_qualifies"] and row["control_completed_silent"] for row in grades.values())
        write(OUT / "PILOT.json", dict(passed=passed, cases=grades))
        self.mark("pilot grading", "checkpointed")
        return passed

    def archive(self):
        self.mark("FI1 construction", "started", reserve=2*CAP+120)
        previous = read(PREVIOUS / "FREEZE.json")["inputs"]["FI1"]
        robust = read(ROBUST / "ARCHIVE_840_SEAL.json")
        seal = read(checked(robust["inputs"]["seal"], "results/prefix840long_1628_20261122/SEAL_FI1.json"))
        prefix = read(checked(robust["inputs"]["prefix_witness"],
                             "results/prefix840long_1628_20261122/PREFIX_FI1.json"))
        case = read(checked(robust["inputs"]["stock_case"], "results/prefix840long_1628_20261122/CASE_FI1.json"))
        packet = read(checked(previous["plant"], "generated/rung1624/inputs/FI1.json", LANE1))
        crop = read(checked(previous["prefix"], "generated/rung1624/inputs/FI1-prefix.json", LANE1))
        assert crop["ciphertext"] == [line[:cut] for line, cut in zip(packet["ciphertext"], CUTS, strict=True)]
        assert crop["crib"] == [line[:cut] for line, cut in zip(packet["crib"], CUTS, strict=True)]
        assert case["status"] == "SELECTOR_ABSTAINED" and seal["selected"] is None and len(seal["pool"]) == 1
        packed = seal["highest_ranked"]
        assert packed == robust["compact_witness"] == prefix["key"]
        key = expand(packed, packet["n"])
        seed = make_certificate(packet, key)
        assert text_hash(seed["plaintext"]) == seal["pool"][0]["text_sha256"]
        assert legal_witness(crop, key | {"plaintext": crop["crib"]}) == 9
        case_c1, model = model_for(packet, "fi", ASSETS)
        evidence = body_evidence(model, seed["plaintext"], "fi")
        assert evidence["eligible"]
        weak = evidence["weak_one_based"] - 1
        entries = [score(model, seed)]
        assert choose(case_c1, entries)[1] == "abstain"
        for field in ("old4", "S", "worst"):
            assert isclose(entries[0][field], seal["pool"][0][field], abs_tol=1e-12, rel_tol=0)
        record = self.pair("archive", "FI1", packet, seed, weak, "fi", "FI1")
        write(OUT / "FI1_INPUTS.json", record | dict(seed_witness=packed, seed_bodies=evidence,
              seed_score=pool_receipt(entries), prefix_caps_1628=dict(prefix=900, ending=90),
              actual_awake_1628=dict(prefix=case["phase_a"]["seconds"], ending=case["phase_b"]["seconds"])))
        self.mark("FI1 construction", "checkpointed")
        plant, plant_record = self.launch("FI1", "plant")
        null, _ = self.launch("FI1", "control")
        self.mark("FI1 grading", "started")
        answer = read(checked(previous["opened_answer"], f"generated/fg1605/sealed/{POSITIVE}.answer.json", LANE1))
        seed_grade = grade(packet, answer, seed)
        assert seed_grade["correct"] == case["unselected_witness_grade"]["correct"] == 1007
        assert {r["body_one_based"] for r in seed_grade["residuals"]} == {weak+1}
        selected = grade(packet, answer, plant["selected"])
        if null["selected"] is not None:
            legal_witness(read(WORK / "FI1-control-input.json")["packet"], null["selected"])
        completed_silent = null["status"] == "COMPLETE" and null["selected"] is None
        pass_branch = plant["status"] == "COMPLETE" and selected["passed"] and completed_silent
        status = ("PASS" if pass_branch else "UNRESOLVED" if "TIME_CAP" in (null["status"], plant["status"])
                  else "EXHAUSTED_NO_C1_READ" if plant["selected"] is None else "COMPLETED_NONQUALIFYING")
        write(OUT / "FI1.json", dict(status=status, seed=seed_grade, plant=selected,
                                    control_completed_silent=completed_silent, control_read=null["selected"] is not None,
                                    historical_seed_source=robust["inputs"], selected_rule=plant_record["rule"]))
        self.mark("FI1 grading", "checkpointed")
        return status

    def run(self):
        self.freeze()
        self.positive()
        if self.pilot():
            status = self.archive()
        else:
            status = "UNRUN_PILOT_GATE"
            write(OUT / "FI1.json", dict(status=status, plants_attempted=0, controls_attempted=0))
        timing = self.mark("research", "checkpointed")
        write(OUT / "TIMING.json", dict(start_utc=self.clock["start_utc"], hard_awake_seconds=self.clock["cap_seconds"],
              research_awake_seconds=timing["elapsed_awake_s"], executable_children=len(self.workers),
              search_cpu_seconds=sum(x["cpu_seconds"] for x in self.workers),
              search_awake_seconds=sum(x["awake_seconds"] for x in self.workers), workers=self.workers,
              coordinator_and_checks_cpu_seconds=process_time()-self.cpu_start, archive_status=status,
              recovery_gate_credit=0, sealed_frontier=899))


if __name__ == "__main__":
    Run().run()
