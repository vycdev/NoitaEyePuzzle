"""Freeze, run, and grade the 30-card readers-withheld puzzle experiment."""
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from random import Random
from secrets import randbits
import sys

import ro30b_1496_common as run
import numpy as np
from ds1484_packets import replay
from fg1389_run import ALPHABET, match_null
from fg1412_sources import audit_null
from lb1394_common import LENGTHS, PREFIXES
from sg1470_packets import normalized_hash

OUT, WORK = run.OUT, run.WORK
EVALUATOR = WORK / "evaluator"
SEEDS = EVALUATOR / "seeds.json"
HANDOFF_SECONDS = 6000
DEV_SEEDS = dict(layout=149630716, draws=149630717, shuffle=149630718)
SCRIPT_DIR = Path("scripts")


def protocol():
    checks = run.read(OUT / "STAGE0_CHECKS.json")
    sources = run.read(OUT / "SOURCES.json")
    assert checks["status"] == "PASS" and sources["status"] == "RESERVED"
    assert not run.FREEZE.exists() and not SEEDS.exists()
    EVALUATOR.mkdir(mode=0o700, exist_ok=True)
    fresh = {name: randbits(128) for name in DEV_SEEDS}
    assert fresh["layout"] != DEV_SEEDS["layout"]
    run.write(SEEDS, fresh)
    SEEDS.chmod(0o600)
    _, legal = run.family()
    generation = run.read(run.plants.FRAME)
    run.checkpoint("FREEZE", status="FROZEN",
                   qualification=run.pin(OUT / "STAGE0_CHECKS.json"), sources=run.pin(OUT / "SOURCES.json"),
                   inherited_freeze=run.pin(run.PARENT / "FREEZE.json"),
                   code=[run.pin(path) for path in sorted(SCRIPT_DIR.glob("ro30b_1496_*.py"))
                         if path.name != "ro30b_1496_close.py"],
                   assets=checks["assets"], family=run.pin(run.PARENT / "FAMILY.json"),
                   framing=dict(law="L1249", cards=30, alphabet=27, lengths=LENGTHS, known=PREFIXES,
                                known_count=449, total=1027, legal_layouts=legal, candidate_layouts=26),
                   prerequisite_source_pins=[run.pin(run.plants.FRAME), *generation["source_model_pins"]],
                   seeds=dict(development=DEV_SEEDS, fresh_sha256=normalized_hash(fresh)),
                   layout_draw="For each cohort independently, append one uniform draw from FAMILY legal order "
                               "to the three legal layouts and shuffle this list in place with the same Random instance. "
                               "Assign in order en0, en1, fi0, fi1. Draw seeds and the layout seed are separate.",
                   source_rule="Four distinct reserved English and four distinct reserved Finnish works, by title and "
                               "edition aliases and digests against current tracked historical source metadata. "
                               "Finnish editions are printed after 1870 for modern orthography.",
                   shuffle="Use the 1475 suffix shuffle of en0, preserving each known prefix, suffix histogram "
                           "and no adjacent repeats. Replay all nine shuffle draws independently.",
                   comparisons="The supplied-layout comparison uses the identical true-layout search when already "
                               "run, scoring just that layout. It runs separately only if not already run.",
                   solver="Run the unmodified 1492 refuter on all 26 layouts. Run pinned E+P on every survivor.",
                   selectors=dict(chain=["C1", "C2", "U"], original=["C1", "C2"],
                                  U="Exactly one distinct independently replayed text in the union. All survivors "
                                    "must be exhausted or UNSAT, with an in-budget UNSAT after text blocking on "
                                    "at least one survivor. Capped, omitted or text-limited survivors disallow U."),
                   verdict=dict(passing_plants=3, plants=4, correct=1007,
                                equivalence="Selected key is legal and independently re-encrypts all nine messages. "
                                            "For a proved singleton the return must additionally be exact.",
                                null="No return is silent. If any selector returns a text, review every distinct "
                                     "return's concealed suffixes before grading the plants. Count any coherent "
                                     "English passage of five consecutive words, or ambiguous readability, as a "
                                     "null failure. Ignore the supplied prefix.",
                                requirement="Every retained layout receives the frozen search. "
                                            "A planted return is counted if it meets the threshold in budget."),
                   budget=dict(workers=2, peak_bytes=4 * run.GIB, minimum_free_bytes=6 * run.GIB,
                               overall_awake_seconds=12600, survivor_awake_seconds=1200,
                               survivor_texts=400, root_seconds=90, prefix_prop_seconds=run.pipe.PROP_CAP,
                               prefix_clause_seconds=run.pipe.CLAUSE_CAP, fresh_handoff_below_seconds=HANDOFF_SECONDS),
                   separation="Generator writes published synthetic solver inputs and answer digests. "
                              "Only the seed stays in the evaluator directory. Solver children receive only their "
                              "inputs. Grade regenerates answers after the published output seal. Same local user.",
                   versions=run.versions(), synthetic_only=True)


def verify_protocol():
    revision = run.prior.published(run.FREEZE)
    spec = run.read(run.FREEZE)
    for key in ("code", "assets", "prerequisite_source_pins"):
        for item in spec[key]:
            run.pipe.checked(item)
    for key in ("inherited_freeze", "sources", "qualification", "family"):
        run.pipe.checked(spec[key])
    inherited = run.read(spec["inherited_freeze"]["path"])
    for key in ("files", "engine_dependencies", "refuter_and_pipeline", "selection_pins"):
        for item in inherited[key]:
            run.pipe.checked(item)
    assert run.versions() == spec["versions"]
    return revision, spec


def cohort_paths(cohort):
    prefix = "DEV" if cohort == "dev" else "FRESH"
    return (OUT / f"{prefix}_{kind}.json" for kind in ("INPUTS", "INPUT_SEAL", "OUTPUT_SEAL"))


def get_seeds(cohort, spec):
    if cohort == "dev":
        return spec["seeds"]["development"]
    seeds = run.read(SEEDS)
    assert normalized_hash(seeds) == spec["seeds"]["fresh_sha256"]
    return seeds


def generated(cohort, spec):
    """Generate in memory. No answer or source draw enters the solver package."""
    menu, legal = run.family()
    seeds = get_seeds(cohort, spec)
    rng = Random(seeds["layout"])
    chosen = [*legal, rng.choice(legal)]
    rng.shuffle(chosen)
    draws = Random(seeds["draws"])
    model = run.plants.public_model()
    books = run.read(OUT / "SOURCES.json")["books"][cohort]
    packets, answers, plan = {}, {}, {}
    for tag, layout, book in zip(run.LABELS, chosen, books, strict=True):
        assert book["case"] == tag and book["language"][:2] == tag[:2]
        source_seed, key_seed = draws.getrandbits(64), draws.getrandbits(64)
        body = Path(run.pipe.checked(book["body"])["path"]).read_text()
        plain, offsets = model["source"](body, source_seed)
        packet, answer, rejections = run.plants.pack(30, tag, menu[layout]["readers"], plain, key_seed)
        for key in ("lm", "source_model"):
            packet[key] = Path(packet[key]).name
        packets[tag] = packet
        answers[tag] = dict(layout=layout, answer=answer, offsets=offsets, row_rejections=rejections)
        plan[tag] = dict(layout=layout, source=book["id"], source_seed=source_seed, key_seed=key_seed)
    parent = packets["en0"]
    control, attempts = match_null(parent, seeds["shuffle"])

    def tuple_cipher(packet):
        return dict(packet, ciphertext=list(map(tuple, packet["ciphertext"])))

    audit_null(tuple_cipher(parent), tuple_cipher(control), seeds["shuffle"])
    packets["shuffle"] = control
    return packets, answers, plan, attempts


def make_packet(cohort):
    assert run.remaining() > 180
    revision, spec = verify_protocol()
    if cohort == "fresh":
        assert run.read(OUT / "STAGE1.json")["status"] == "PASS"
        start = run.checkpoint("STAGE2_START", status="BUILDING_SEALED_PACKET")
        intent = "SOLVE" if start["remaining_seconds"] >= HANDOFF_SECONDS else "HANDOFF"
    else:
        run.checkpoint("STAGE0", status="PASS", published_freeze=revision)
        run.checkpoint("STAGE1_START", status="BUILDING_DEV_PACKET")
        intent = "SOLVE"
    packet_file, seal, _ = cohort_paths(cohort)
    assert not packet_file.exists() and not seal.exists()
    packets, answers, _, attempts = generated(cohort, spec)
    run.write(packet_file, packets)
    run.write(seal, dict(packet=run.pin(packet_file), freeze=run.pin(run.FREEZE), freeze_commit=revision,
                         intent=intent, input_hashes={tag: normalized_hash(value) for tag, value in packets.items()},
                         answer_hashes={tag: normalized_hash(value) for tag, value in answers.items()},
                         shuffle_messages=len(attempts), readers_absent=True, plaintext_answers_on_disk=False))
    run.checkpoint("DEV_INPUTS_READY" if cohort == "dev" else "FRESH_INPUTS_READY",
                   status=intent, input_seal=run.pin(seal))


def input_cases(cohort, published=False):
    packet_file, seal, _ = cohort_paths(cohort)
    if published:
        run.prior.published(seal)
    info = run.read(seal)
    run.pipe.checked(info["packet"], packet_file)
    packets = run.read(packet_file)
    directory = WORK / "inputs" / cohort
    directory.mkdir(parents=True, exist_ok=True)
    cases = {}
    for tag, packet in packets.items():
        assert normalized_hash(packet) == info["input_hashes"][tag]
        language = "en" if tag == "shuffle" else tag[:2]
        assert (packet["lm"], packet["source_model"]) == (f"lm_{language}.bin", f"S_{language}.bin")
        path = directory / f"{tag}.json"
        run.write(path, packet)
        case = run.pipe.withheld(path)
        cases[tag] = replace(case, lm=str((run.pipe.ASSETS / case.lm).resolve()),
                             source_model=str((run.pipe.ASSETS / case.source_model).resolve()))
    assert tuple(cases) == run.CASES
    return cases


def handoff():
    verify_protocol()
    _, seal, output = cohort_paths("fresh")
    revision = run.prior.published(seal)
    assert run.read(seal)["intent"] == "HANDOFF" and not output.exists()
    input_cases("fresh")
    run.checkpoint("STAGE2", status="HANDOFF", input_seal=run.pin(seal), input_seal_commit=revision,
                   evaluator_seed_sha256=run.read(run.FREEZE)["seeds"]["fresh_sha256"],
                   reason="Fewer than 6,000 awake seconds remained at Stage 2 start.")


def compact_search(item):
    return dict(item, peak_rss_bytes=max((item[layer] or {}).get("peak_rss_bytes", 0)
                                          for layer in ("root", "timing")))


def exact_selected(case, menu, searches, selected):
    """Independently check the actual key for each sealed decision."""
    for method in ("C1", "C2", "U"):
        item = selected[method]
        if item is None:
            continue
        layout = item["layout"]
        native = searches[layout]
        target = Path(run.pipe.checked(native["native"])["path"])
        _, accepted = run.pipe.accepted(target, native["timing"])
        row = accepted[item["layout_rank"] - 1]
        letters = replay(run.pipe.clamped(case, menu[layout]).packet(), row["witness"])
        assert sha256(letters).hexdigest() == item["text_sha256"]
        item["reencrypted_messages"] = 9


def budget_proof(item):
    native = item["native"]
    if native is None or item["state"] not in {"EXHAUSTED", "UNSAT"}:
        return item
    snapshot = run.read(native["path"])
    timing = item["timing"]
    if (snapshot["elapsed"] + snapshot["solver_startup_seconds"] > timing["budget_seconds"]
            or len(snapshot["certificates"]) != item["certificates"]):
        return dict(item, state="PROOF_OUTSIDE_BUDGET")
    return item


def solve(cohort):
    verify_protocol()
    _, input_seal, output_seal = cohort_paths(cohort)
    assert run.read(input_seal)["intent"] == "SOLVE" and not output_seal.exists()
    cases = input_cases(cohort, published=cohort == "fresh")
    menu, _ = run.family()
    directory = WORK / "inputs" / cohort
    run.checkpoint(f"{cohort.upper()}_SEARCH_START", status="REFUTING", input_seal=run.pin(input_seal))
    scans = run.prior.run_tasks([(tag, run.pipe.refute(case, list(menu.values()), directory / tag / "refute",
                                                      f"{cohort}_{tag}_refute")) for tag, case in cases.items()])
    run.checkpoint(f"{cohort.upper()}_REFUTER", status="REAPED",
                   cases={tag: run.scan_summary(scan) for tag, scan in scans.items()})
    work = [(tag, name) for rank in range(max(len(scan["survivors"]) for scan in scans.values()))
            for tag in run.CASES for name in scans[tag]["survivors"][rank:rank + 1]]
    searches = {tag: {} for tag in cases}
    for i in range(0, len(work), 2):
        if run.remaining() < run.pipe.CAP + 90 + run.watch.RESERVE:
            break
        jobs = [((tag, name), run.pipe.search(cases[tag], menu[name], directory / tag / name,
                                             f"{cohort}_{tag}_{name}")) for tag, name in work[i:i + 2]]
        for (tag, name), item in run.prior.run_tasks(jobs).items():
            searches[tag][name] = compact_search(item)
            print(cohort, tag, name, item["state"], item["certificates"], flush=True)
        run.write(WORK / "outputs" / f"{cohort}_searches.json", searches)
    sealed = {}
    for tag, case in cases.items():
        raw = searches[tag]
        usable = {name: budget_proof(item) for name, item in raw.items()}
        scan = scans[tag]
        _, combined = run.pipe.pools(case, menu, raw)
        selected = run.decisions(combined, usable, scan["survivors"])
        exact_selected(case, menu, raw, selected)
        # Keep per-layout native/refuter receipts and hashes in ignored storage.
        sealed[tag] = dict(scan=run.scan_summary(scan),
                           scan_file=run.pin(directory / tag / "refute" / "scan.json"),
                           searches=raw, omissions=[name for name in scan["survivors"] if name not in raw],
                           decisions=selected)
    run.write(output_seal, dict(input_seal=run.pin(input_seal), cases=sealed, pre_grade=True))
    run.checkpoint(f"{cohort.upper()}_OUTPUT_READY", status="SEALED", output_seal=run.pin(output_seal))


def selected_score(summary, field):
    row = summary[field]
    return bool(row and row["correct"] >= run.MINIMUM and row["equivalence_certified"])


def null_returns(output):
    selected = output["cases"]["shuffle"]["decisions"]
    return {item["text_sha256"]: item for method in ("C1", "C2", "U") if (item := selected[method]) is not None}


def inspect_null(cohort):
    verify_protocol()
    _, _, output = cohort_paths(cohort)
    if cohort == "fresh":
        run.prior.published(output)
    sealed = run.read(output)
    case = input_cases(cohort)["shuffle"]
    menu, _ = run.family()
    searches = sealed["cases"]["shuffle"]["searches"]
    _, pool = run.pipe.pools(case, menu, searches)
    for digest in null_returns(sealed):
        i = next(i for i, item in enumerate(pool.records) if item["text_sha256"] == digest)
        print(digest)
        offset = 0
        for known, length in zip(PREFIXES, LENGTHS, strict=True):
            print("".join(ALPHABET[int(x)] for x in pool.texts[i][offset + known:offset + length]))
            offset += length


def finish_grade(cohort):
    _, spec = verify_protocol()
    _, input_seal, output_seal = cohort_paths(cohort)
    seal_commit = run.prior.published(output_seal) if cohort == "fresh" else None
    saved = run.read(output_seal)
    run.pipe.checked(saved["input_seal"], input_seal)
    inputs = run.read(input_seal)
    returns = null_returns(saved)
    review_file = OUT / f"{cohort.upper()}_NULL_REVIEW.json"
    if returns and not review_file.is_file():
        run.checkpoint(f"{cohort.upper()}_NULL_REVIEW_REQUIRED", status="PAUSE_BEFORE_TRUTH",
                       output_seal=run.pin(output_seal), returns=list(returns))
        return
    if returns:
        null_review = run.read(review_file)
        run.pipe.checked(null_review["output_seal"], output_seal)
        assert set(null_review["classified"]) == set(returns)
        null_silent = all(item == "UNREADABLE" for item in null_review["classified"].values())
    else:
        null_silent = True
    regenerated, answers, plan, shuffle_attempts = generated(cohort, spec)
    assert {tag: normalized_hash(value) for tag, value in regenerated.items()} == inputs["input_hashes"]
    cases = input_cases(cohort)
    menu, _ = run.family()
    result = {}
    for tag, answer in (*answers.items(), ("shuffle", None)):
        original = saved["cases"][tag]
        searches = original["searches"]
        for item in searches.values():
            if item["native"]:
                run.pipe.checked(item["native"])
        pools, combined = run.pipe.pools(cases[tag], menu, searches)
        decisions = run.decisions(combined, {name: budget_proof(item) for name, item in searches.items()},
                                  original["scan"]["survivors"])
        exact_selected(cases[tag], menu, searches, decisions)
        assert decisions == original["decisions"]
        layout = None if answer is None else answer["layout"]
        truth = None
        if answer is not None:
            assert normalized_hash(answer) == inputs["answer_hashes"][tag]
            truth = np.frombuffer(replay(run.pipe.clamped(cases[tag], menu[layout]).packet(), answer["answer"]),
                                  dtype=np.uint8)
        summary = run.grade(combined, decisions, truth)
        winner = summary["chain"]
        if layout and winner is not None and summary["uniqueness"]["proved_singleton"]:
            # The planted text is in the full legal space.
            assert winner["correct"] == 1027
        dispositions = {name: dict(state=item["state"], certificates=item["certificates"],
                                   peak_rss_bytes=item["peak_rss_bytes"],
                                   seconds=(item["timing"] or item["root"])["awake_seconds"])
                        for name, item in searches.items()}
        miss = None if not layout or selected_score(summary, "chain") else (
            "no model" if not combined.records else "selector abstain" if winner is None else
            "capped wrong" if any(s in {"CAPPED", "TIME", "TEXT_LIMIT", "time", "memory", "ROOT_CAPPED"}
                                  for s in (item["state"] for item in dispositions.values())) else "wrong return")
        result[tag] = dict(original["scan"], true_layout=layout,
                           true_layout_retained=layout in original["scan"]["survivors"] if layout else None,
                           searches=dispositions, omissions=original["omissions"], result=summary, miss=miss,
                           peak_rss_bytes=max([original["scan"]["peak_rss_bytes"]] +
                                              [item["peak_rss_bytes"] for item in dispositions.values()]))
    methods = {field: sum(selected_score(result[tag]["result"], field) for tag in run.LABELS)
               for field in ("C1", "C2", "chain")}
    complete = not any(item["omissions"] for item in result.values())
    status = "PASS" if methods["chain"] >= 3 and null_silent and complete else "FAIL"
    fields = dict(status=status, counts=methods, null_silent=null_silent, complete=complete, cases=result,
                  plan=plan, shuffle_attempts=shuffle_attempts, output_seal=run.pin(output_seal),
                  published_output=seal_commit, sealed_seed=get_seeds(cohort, spec) if cohort == "fresh" else None)
    run.checkpoint("STAGE1" if cohort == "dev" else "STAGE2", **fields)


def comparison():
    """With a supplied layout, reuse an identical solver call when available."""
    verify_protocol()
    stage = run.read(OUT / "STAGE1.json")
    _, _, output = cohort_paths("dev")
    sealed = run.read(output)["cases"]
    cases = input_cases("dev")
    menu, _ = run.family()
    run.checkpoint("SUPPLIED_START", status="COMPARING")
    fresh_jobs, prepared = [], {}
    for tag in run.LABELS:
        layout = stage["cases"][tag]["true_layout"]
        prior = sealed[tag]["searches"].get(layout)
        if prior is None and stage["status"] == "PASS" and run.remaining() > run.pipe.CAP + 90 + run.watch.RESERVE:
            directory = WORK / "inputs" / "dev_supplied" / tag
            fresh_jobs.append((tag, run.pipe.search(cases[tag], menu[layout], directory, f"supplied_{tag}")))
        prepared[tag] = layout, prior
    new = run.prior.run_tasks(fresh_jobs)
    _, answers, _, _ = generated("dev", run.read(run.FREEZE))
    rows = {}
    for tag, (layout, prior) in prepared.items():
        item = prior or new.get(tag)
        if item is None:
            rows[tag] = dict(status="NOT_RUN_AFTER_DEV_STOP" if stage["status"] != "PASS" else "AWAKE_LIMIT",
                             true_layout=layout)
            continue
        packet = Path(item["root"]["command"][1]).with_name("packet.json")
        expected = run.pipe.solver_data(cases[tag])
        assert run.read(packet) == dict(expected, sites=menu[layout]["readers"])
        _, pool = run.pipe.pools(cases[tag], menu, {layout: item})
        decision = run.decisions(pool, {layout: budget_proof(item)}, [layout])
        exact_selected(cases[tag], menu, {layout: item}, decision)
        truth = np.frombuffer(replay(run.pipe.clamped(cases[tag], menu[layout]).packet(),
                                     answers[tag]["answer"]), dtype=np.uint8)
        rows[tag] = dict(true_layout=layout, reused_same_search=prior is not None,
                         search_state=item["state"], result=run.grade(pool, decision, truth))
    run.checkpoint("SUPPLIED", status="REPORT_ONLY", cases=rows)


if __name__ == "__main__":
    run.setup()
    action, *args = sys.argv[1:]
    {"freeze": protocol, "generate": make_packet, "solve": solve, "inspect-null": inspect_null,
     "grade": finish_grade, "handoff": handoff, "supplied": comparison}[action](*args)
