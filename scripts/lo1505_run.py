"""Audit frozen C1, compare blinded selectors and grade sealed synthetic puzzles."""
from collections import Counter
from hashlib import sha256
from math import log
from pathlib import Path
import signal
import subprocess
import sys

from lo1505_common import (
    ASSETS, FLOOR, LANGUAGES, LENGTHS, LIMIT, MINIMUM, OUT, R0_MARGIN, ROOT, WORK, LanguageScore,
    agreement, case_at, checkpoint, decoded, eligible, elapsed, headroom, language, locate, merge, physical,
    pin, read, same, summary, thresholds, write,
)
from lo1505_archive import admission, audit_one, views
from lo1505_plants import (
    BOOKS, CAP, CARDS, ENGINE, PREFIXES, READERS, ROOT_CAP, TEXT_CAP, engine_pins, generate,
    reserve_sources, roundtrip, solve,
)

RULES = ("a_both", "b_margin", "c_lomo")
ARMS = ("supplied", "swapped", *RULES)
LANG_MARGIN = 0.05
METHOD = {
    "supplied": "C1 with the recorded language and, where originally used, its watchdog admission.",
    "swapped": "C1 with the other language and watchdog admission recomputed in that language.",
    "a_both": "Run C1 independently with each asset, accepting a sole pick or the same exact text from both.",
    "b_margin": "Compare the top admitted certificate's raw mean five-gram score per language. Run C1 "
                "with the higher language if the difference is greater than 0.05 nats per character. "
                "If only one language admits any rows, use it. A chosen language's C1 can abstain.",
    "c_lomo": "Rank by mean natural-log conditional 3-gram score minus its unigram baseline at hidden "
              "positions. For each of the nine held-out messages, train on all characters of the other "
              "eight. Add 0.1 per unigram and interpolate the lower-order suffix model with mass 10. "
              "Keep encounter order for ties. Require a score strictly above the maximum among every "
              "certificate in the truth-removed archive. Shuffles and full views do not set the cutoff.",
}
MODEL_DATA = (
    Path("results/tcladder_1283_20261110/v2/LM.json"),
    Path("results/tcladder_1283_20261110/v2/SOURCES.json"),
    Path("results/lmbest_1370_20261117/S_FREEZE.json"),
    Path("results/freshgate716c_1412_20261118/RUN_FREEZE.json"),
)
LOOKUP_PATHS = (
    Path("results/rowgate_1351_20261117/SOURCES.json"),
    Path("results/bank2_1358_20261117/FRESH_SOURCE_SELECTION.json"),
    Path("results/freshgate38_1438_20261118/FRESH_CHOICE.json"),
    Path("results/freshgate716c_1412_20261118/FRESH_CHOICE.json"),
    Path("results/known25_1493_20261120/FRESH_PLAN.json"),
    Path("results/readersoff30b_1496_20261120/SOURCES.json"),
    Path("results/eagersuffix30_1487_20261120/GATE_FREEZE.json"),
)


def source_work(view):
    if not view.answer:
        return None
    if "source_id" in view.answer:
        return view.answer["source_id"]
    parts = view.label.split("/")
    tag = parts[-2] if parts[-1] in {"full", "600"} else parts[-1]
    tag = tag.removeprefix("H59_").removeprefix("H14_").removeprefix("sanity_")
    known = {"dev_EN_a": "PG:3688", "dev_EN_c": "PG:3137", "dev_en1": "PG:77959",
             "dev_fi0": "PG:74503", "opened_en0": "PG:78976", "opened_en1": "PG:79291",
             "opened_fi0": "PG:77355", "opened_fi1": "PG:79308", "en1": "PG:77959",
             "fi0": "PG:74503", "deck31_fi0": "PG:74503"}
    if parts[0] == "1500":
        if parts[1] in {"M2", "M3"}:
            rows = read(LOOKUP_PATHS[-2])["books"]["dev"]
            case = {"M2": "en1", "M3": "fi0"}[parts[1]]
            return next(row["id"] for row in rows if row["case"] == case)
        return {"M4": "PG:74503"}[parts[1]]
    return known[tag]


def provenance():
    from fg1389_sources import descriptors, evidence_record, title_keys
    from rv1454_grade import GUARDS

    lm, registry, five, reference = map(read, MODEL_DATA)
    works = {row["id"]: row for row in registry["books"]}
    training = {}
    for model in lm["models"]:
        lang = model["language"]
        training[f"lm_{lang}.bin"] = [works[key] for key in model["training"]]
        locate(model["native_table"] | {"path": str(ASSETS / f"lm_{lang}.bin")})
    for lang in LANGUAGES:
        training[f"S_{lang}.bin"] = [row for row in five["training"] if row["language"] == lang]
        item = next(row for row in five["tables"] if Path(row["path"]).name == f"S_{lang}.bin")
        locate(item | {"path": str(ASSETS / f"S_{lang}.bin")})
    pins = {}
    for item in reference["assets"]:
        file = Path(item["path"]).name
        if file in training:
            pins[file] = pin(locate(dict(item, path=str(ASSETS / file))))
    metadata = {row["id"]: row for path in LOOKUP_PATHS for row in descriptors(read(path))}
    for row in read(LOOKUP_PATHS[-2])["books"]["dev"]:
        metadata[row["id"]] = row
    for row in read(LOOKUP_PATHS[-1])["sources"]:
        metadata[f'PG:{row["pg"]}'] = row | {"id": f'PG:{row["pg"]}'}
    for books in training.values():
        metadata.update({row["id"]: row for row in books})
    inputs = {
        "shared": ["Ordered eligible distinct certificate plaintexts with nine message boundaries",
                   "Encounter order for ties and a crib mask that selects hidden score positions",
                   "Known prefix letters from the certified candidate as n-gram history",
                   "Per-case language token inferred from lm filename and matched model paths",
                   "lm_<language>.bin order-4 conditional log tables for -2.46 readability",
                   "S_<language>.bin order-5 conditional log tables for descending top-20 ranking"],
        "R2": ["Full flattened texts (including known positions) of top 20 by mean hidden five-gram",
               "Modal plaintext letter by position, rank breaks ties. Return closest text to consensus "
               "if within 2% of every top-20 text and at or above the order-4 floor"],
        "R0_guarded": ["Best certificate, runner-up score or singleton, five-gram margin "
                       f"strictly greater than {R0_MARGIN} when there is a runner-up",
                       f"Mean four-gram floor {FLOOR} and minimum per-message hidden four-gram mean",
                       "Frozen language-specific worst-message cutoffs"],
        "C1": ["R2 first, guarded R0 second",
               "Upstream intake validates witness key, ciphertext, readers and crib, and filters by "
               "arm budget including startup and memory at certificate time",
               "1498/1501 watchdog-stopped arms enter the union only if standalone C1 returns under supplied assets",
               "Grading reads the synthetic truth after selection to measure accuracy and certify equivalence"],
        "guard_cutoffs": thresholds(),
        "guard_pin": pin(Path(GUARDS)),
        "guard_calibration_public_works": [
            {key: row[key] for key in ("id", "title", "language")} for row in read(
                "results/guard38_1404_20261118/CALIBRATION_SOURCES.json")["books"]],
    }

    def leaks(identity):
        if not identity:
            return []
        plant = evidence_record(metadata.get(identity, {"id": identity}))
        hits = []
        for asset, books in training.items():
            for book in books:
                setup = evidence_record(book)
                if (plant["ids"] & setup["ids"] or plant["hashes"] & setup["hashes"]
                        or title_keys(plant["titles"]) & title_keys(setup["titles"])):
                    hits.append(asset)
        return hits

    train = {key: {"pin": pins[key], "works": [{field: row[field] for field in ("id", "title", "language")}
                                             for row in rows]} for key, rows in training.items()}
    return inputs, train, leaks


def audit():
    headroom(120)
    intake, training, leaks = provenance()
    checks = roundtrip()
    rows = {}
    seen = {}
    try:
        for view in views():
            headroom(120)
            lang = language(view.case)
            identity = source_work(view)
            scorer = LanguageScore(view.case, lang)
            result = audit_one(view, scorer)
            if view.label.startswith("1502/dev/"):
                same(result["rule"] if result["rule"] in ("R2", "guarded R0") else None,
                     result["rule"] if result["rule"] != "abstain" else None, "1502 fallback")
            rows[view.label] = result | dict(language=lang, source=identity, own_work_in_assets=leaks(identity))
            if identity:
                seen[identity] = leaks(identity)
    except Exception as error:
        checkpoint("STAGE0", status="STOPPED", reason=f"{type(error).__name__}: {error}", views=rows,
                   intake=intake, assets=training, roundtrip=checks, work_overlap=seen)
        raise
    return checkpoint("STAGE0", status="PASS", views=rows, view_count=len(rows), intake=intake, assets=training,
                      roundtrip=checks, work_overlap=seen, leak=any(seen.values()),
                      provenance=[pin(path) for path in (*MODEL_DATA, *LOOKUP_PATHS)])


def freeze():
    headroom(120)
    audit_path = OUT / "STAGE0.json"
    same(read(audit_path)["status"], "PASS", "Stage 0 prerequisite")
    return checkpoint("FREEZE", status="FROZEN_BEFORE_LANGUAGE_WITHHELD_SCORING", stage0=pin(audit_path),
                      code=[pin(Path(f"scripts/lo1505_{name}.py")) for name in ("common", "archive", "run", "plants")],
                      methods=METHOD, language_margin_nats=LANG_MARGIN, languages=LANGUAGES,
                      correctness=MINIMUM, qualification="Zero truth-removed and shuffle picks and "
                      "at least supplied correct count minus one. Maximize correct count, then use declared order.",
                      tie_order=RULES, truth_removed="Remove every certified text at 1007/1027 or above.",
                      gate=dict(engine=engine_pins(), cap=CAP, limit=TEXT_CAP, workers=1, cards=CARDS,
                                prefix=PREFIXES, readers=READERS, law="L1249", sources=list(BOOKS),
                                pass_rule="At least three of four correct selections, all nine messages "
                                "re-encrypt, every residual certified equivalent, zero wrong and shuffle silent."),
                      counting="Count each distinct verified ciphertext, crib, reader and ordered eligible "
                      "certificate-pool view once. Report aliases and all archive views. Deduplicate "
                      "identical null ciphertext and pool views, and count repeated search configurations "
                      "on the same plant when the ordered pool or admission policy differs.",
                      admission="For 1498/1501 replay, each asset independently applies the frozen watchdog "
                      "admission after any truth-removed filtering. C uses all physically eligible records.")


def lomo(case, row):
    text = row["witness"]["plaintext"]
    grams = [tuple(Counter(zip(*(message[offset:] for offset in range(order)))) for order in (1, 2, 3))
             for message in text]
    totals = []
    for order in range(3):
        run = Counter()
        for message in grams:
            run.update(message[order])
        totals.append(run)
    terminal = [Counter(tuple(message[-order:]) for message in text) for order in (1, 2)]
    total = 0.0
    terms = 0
    alphabet = 27
    for message, crib, own in zip(text, case.crib, grams, strict=True):
        for pos, known in enumerate(crib):
            if known is not None:
                continue
            x = message[pos]
            u = (totals[0][(x,)] - own[0][(x,)] + .1) / (sum(LENGTHS) - len(message) + 2.7)
            p = u
            for order in range(2, min(3, pos + 1) + 1):
                gram = tuple(message[pos-order+1:pos+1])
                context = gram[:-1]
                found = totals[order-1][gram] - own[order-1][gram]
                # Count outgoing characters, excluding any terminal context.
                support = totals[order-2][context] - own[order-2][context]
                support -= terminal[order-2][context] - (tuple(message[-(order-1):]) == context)
                p = (found + 10*p) / (support + 10)
            total += log(p/u)
            terms += 1
    return total / terms


def run_language(view, arms, scorers):
    rows = {}
    choices = {}
    for lang, scorer in scorers.items():
        pool = admission(view, scorer, arms)
        rows[lang] = scorer.scores(merge(pool))
        choices[lang] = scorer.c1(rows[lang])
    return rows, choices


def both(choices):
    left, right = (choices[lang][0] for lang in LANGUAGES)
    if left and right:
        return (left, "same text") if left["flat"] == right["flat"] else (None, "disagreement")
    return (left, "en only") if left else (right, "fi only") if right else (None, "abstain")


def margin(rows, choices):
    best = {lang: max((row["S"] for row in options), default=float("-inf")) for lang, options in rows.items()}
    en, fi = LANGUAGES
    if best[en] > best[fi] + LANG_MARGIN:
        pick, _ = choices[en]
        return pick, "en margin" if pick else "abstain"
    if best[fi] > best[en] + LANG_MARGIN:
        pick, _ = choices[fi]
        return pick, "fi margin" if pick else "abstain"
    return None, "abstain"


def free_pick(case, arms, cutoff, cache):
    rows = merge(arms)
    for row in rows:
        flat = row["flat"]
        if flat not in cache:
            cache[flat] = lomo(case, row)
        row["lomo"] = cache[flat]
    top = max(rows, key=lambda row: row["lomo"], default=None)
    pick = top if top is not None and top["lomo"] > cutoff else None
    return (pick, "LOMO" if pick else "abstain"), top


def decisions(view, arms, scorers, truth, cutoff, cache):
    rows, choices = run_language(view, arms, scorers)
    lang = language(view.case)
    alternate = next(name for name in LANGUAGES if name != lang)
    picks = dict(supplied=choices[lang], swapped=choices[alternate], a_both=both(choices),
                 b_margin=margin(rows, choices))
    if cutoff is not None:
        picks[RULES[2]] = free_pick(view.case, arms, cutoff, cache)[0]
    return {name: summary(row, rule, truth) for name, (row, rule) in picks.items()}


def signature(view):
    data = view.case.packet()
    digs = [row["text_sha256"] for row in merge(view.arms)]
    # Keep separate views only where whole-pool order or language-dependent admission differs.
    if view.watchdog:
        digs = [(arm, arm in view.watchdog, [r["text_sha256"] for r in rows])
                for arm, rows in view.arms.items()]
    return sha256(repr((data, digs)).encode()).hexdigest()


def stage1():
    headroom(120)
    frozen = read(OUT / "FREEZE.json")
    same(frozen["status"], "FROZEN_BEFORE_LANGUAGE_WITHHELD_SCORING", "freeze")
    for item in (frozen["stage0"], *frozen["code"]):
        locate(item)
    audit_rows = read(OUT / "STAGE0.json")["views"]
    allow_c = LIMIT - elapsed() >= 5100
    loaded = list(views())
    caches, reduced, truths, signatures = {}, {}, {}, {}
    identities = {}
    for view in loaded:
        ident = signature(view)
        signatures[view.label] = identities.setdefault(ident, view.label)
        truth = view.truth
        truths[view.label] = truth
        if truth is not None:
            reduced[view.label] = {arm: [r for r in arm_rows if agreement(r, truth) < MINIMUM]
                                   for arm, arm_rows in view.arms.items()}
    cutoff = None
    cut_label = None
    if allow_c:
        for view in loaded:
            if view.label not in reduced or signatures[view.label] != view.label:
                continue
            headroom(120)
            cache = caches.setdefault(view.packet, {})
            _, top = free_pick(view.case, reduced[view.label], float("-inf"), cache)
            if top and (cutoff is None or top["lomo"] > cutoff):
                cutoff, cut_label = top["lomo"], view.label
        assert cutoff is not None
    evaluated = RULES if allow_c else RULES[:2]
    total = {arm: Counter() for arm in ("supplied", "swapped", *evaluated)}
    results = {}
    for view in loaded:
        headroom(120)
        label = view.label
        truth = truths[label]
        scorers = {lang: LanguageScore(view.case, lang) for lang in LANGUAGES}
        cache = caches.setdefault(view.packet, {})
        full = decisions(view, view.arms, scorers, truth, cutoff, cache)
        audited = audit_rows[label]
        for field in ("rule", "correct", "text_sha256", "S", "old4"):
            same(full["supplied"].get(field), audited.get(field), f"{label} supplied {field}")
        row = dict(certificates=len(merge(view.arms)),
                   best_certified=max((agreement(r, truth) for r in merge(view.arms)), default=None) if truth else None,
                   language=language(view.case), source=audit_rows[label]["source"], counted_as=signatures[label])
        if truth is not None:
            row["full"] = full
            row["truth_removed"] = decisions(view, reduced[label], scorers, truth, cutoff, cache)
            row["truth_removed_retained"] = len(merge(reduced[label]))
        else:
            row["shuffle"] = full
        results[label] = row
        if label != signatures[label]:
            continue
        for arm, result in full.items():
            count = total[arm]
            if truth is None:
                count["shuffle_picks"] += "text_sha256" in result
            else:
                correct = result["correct"]
                count["correct"] += correct is not None and correct >= MINIMUM
                count["wrong"] += correct is not None and correct < MINIMUM
                count["abstain"] += correct is None
                count["truth_removed_picks"] += "text_sha256" in row["truth_removed"][arm]
    supplied = total["supplied"]["correct"]
    qualified = [name for name in evaluated if not (total[name]["truth_removed_picks"] or total[name]["shuffle_picks"])
                 and total[name]["correct"] >= supplied - 1]
    winner = max(qualified, key=lambda name: total[name]["correct"], default=None)
    kinds = dict(plants=sum(truths[label] is not None for label in identities.values()),
                 shuffles=sum(truths[label] is None for label in identities.values()))
    return checkpoint("STAGE1", status="QUALIFIED" if winner else "C1 needs the language",
                      totals={name: {k: count[k] for k in ("correct", "wrong", "abstain",
                                                           "truth_removed_picks", "shuffle_picks")}
                              for name, count in total.items()},
                      counts=kinds, archive_views=len(loaded), qualified=qualified, winner=winner,
                      lomo_cutoff=cutoff, lomo_cutoff_view=cut_label, cases=results)


def verify_committed(path):
    raw = subprocess.check_output(["git", "show", f"HEAD:{path}"], timeout=30)
    same(sha256(raw).hexdigest(), pin(path)["sha256"], str(path))


def plan_stage2():
    headroom(120)
    history = read(OUT / "STAGE1.json")
    if history["winner"] is None:
        return checkpoint("STAGE2", status="SKIPPED", verdict="C1 needs the language",
                          reason="No frozen language-blind rule qualified on the archives.")
    for name in ("FREEZE", "STAGE1"):
        verify_committed(OUT / f"{name}.json")
    order = tuple(BOOKS)
    try:
        headroom(5 * (CAP + ROOT_CAP) + 360)
    except RuntimeError:
        headroom(3 * (CAP + ROOT_CAP) + 360)
        order = order[:2]
    sources, audit = reserve_sources(order)
    return checkpoint("STAGE2_PLAN", status="FROZEN_BEFORE_GENERATION", winner=history["winner"],
                      cutoff=history["lomo_cutoff"], stage1=pin(OUT / "STAGE1.json"),
                      freeze=pin(OUT / "FREEZE.json"), engine=engine_pins(), order=order,
                      sources=sources, aliases=audit, pilot=len(order) == 2, cap=CAP, text_cap=TEXT_CAP,
                      report_only_own_language="Omitted to preserve the frozen one-worker schedule.")


def stage2_search():
    headroom(120)
    plan_path = OUT / "STAGE2_PLAN.json"
    verify_committed(plan_path)
    plan = read(plan_path)
    assert plan["winner"] in RULES
    same(engine_pins(), plan["engine"], "frozen engine stack")
    for item in (plan["stage1"], plan["freeze"]):
        locate(item)
    inputs_path = OUT / "STAGE2_INPUTS.json"
    inputs = read(inputs_path) if inputs_path.is_file() else generate(plan)
    return solve(plan, inputs)


def stage2_grade():
    headroom(120)
    seal_path = OUT / "STAGE2_SEAL.json"
    verify_committed(seal_path)
    sealed = read(seal_path)
    plan = read(OUT / "STAGE2_PLAN.json")
    inputs = read(locate(sealed["inputs"]))
    picks = {}
    checked = {}
    for label, run in sealed["cases"].items():
        entry = inputs["cases"][label]
        case = case_at(locate(entry["packet"]))
        raw = read(locate(run["output"])) if run["output"] else {}
        timing = run["timing"]
        records = decoded(case, eligible(raw, CAP))
        arms = {"E+P": records}
        rows = merge(arms)
        scorers = {lang: LanguageScore(case, lang) for lang in LANGUAGES}
        scored = {lang: scorer.scores(rows) for lang, scorer in scorers.items()}
        choice = {lang: scorer.c1(scored[lang]) for lang, scorer in scorers.items()}
        winner = plan["winner"]
        if winner == RULES[0]:
            pick, rule = both(choice)
        elif winner == RULES[1]:
            pick, rule = margin(scored, choice)
        else:
            (pick, rule), _ = free_pick(case, arms, plan["cutoff"], {})
        picks[label] = (pick, rule)
        checked[label] = (case, rows, choice)
    selection = {label: summary(pick, rule, None) for label, (pick, rule) in picks.items()}
    checkpoint("STAGE2_SELECTION", status="SEALED_SELECTION_BEFORE_ANSWER", seal=pin(seal_path), cases=selection)
    # Grade only after all certificate pools and the answer-free picks are fixed.
    rows = {}
    for label, (case, candidates, choice) in checked.items():
        entry = inputs["cases"][label]
        answer = read(locate(entry["answer"])) if entry["answer"] else None
        truth = physical(case, answer) if answer else None
        pick, rule = picks[label]
        residual = [i for i, (a, b) in enumerate(zip(pick["flat"], truth, strict=True)) if a != b] if pick and truth else None
        best = max(candidates, key=lambda r: agreement(r, truth), default=None) if truth else None
        rows[label] = dict(pick=summary(pick, rule, truth), certificates=len(candidates),
                           best_certified=summary(best, "report-only", truth),
                           en=summary(*choice["en"], truth), fi=summary(*choice["fi"], truth),
                           residual_positions=residual, equivalence_certified=residual is not None,
                           exact_messages=9 if pick else None)
    correct = sum((row["pick"]["correct"] or 0) >= MINIMUM and row["equivalence_certified"] for row in rows.values())
    wrong = sum("text_sha256" in row["pick"] and (row["pick"]["correct"] or 0) < MINIMUM
                for label, row in rows.items() if label != "shuffle")
    silence = "text_sha256" not in rows["shuffle"]["pick"]
    shuffle_timing = sealed["cases"]["shuffle"]["timing"]
    clean = silence and sealed["cases"]["shuffle"]["output"] is not None and (
        shuffle_timing["returncode"] == 0 or shuffle_timing["watchdog"] == "time")
    verdict = "PILOT" if plan["pilot"] else "PASS" if correct >= 3 and not wrong and clean else "FAIL"
    return checkpoint("STAGE2", status=verdict, rule=plan["winner"], correct=correct, wrong=wrong,
                      shuffle_silent=silence, shuffle_evaluable=clean, cases=rows, seal=pin(seal_path),
                      eye_run_credit=0)


def interrupt(signum, _frame):
    raise KeyboardInterrupt(f"Received signal {signum}")


if __name__ == "__main__":
    for signum in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
        signal.signal(signum, interrupt)
    steps = {"audit": audit, "freeze": freeze, "stage1": stage1, "plan": plan_stage2,
             "search": stage2_search, "grade": stage2_grade}
    steps[sys.argv[1]]()
