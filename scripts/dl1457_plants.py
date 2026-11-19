"""Re-encrypt opened practice texts with the committed L1249 generator."""
from collections import Counter
import copy
from pathlib import Path
from statistics import mean
import random

from dl1457_grade import definitions
from dl1457_packets import encrypt, graph, legal_row, render, replay
from dl1457_replay import CASES, FG, FG_SEAL, TT, TT_AUDIT, opened, tracker
from dl1457_runtime import BINARY, BUILD, OUT, WORK, begin, checkpoint, children, committed, lines, load, native_path, pin, verify, write
from lb1394_common import LENGTHS, PREFIXES

SIZES = (31, 33, 35, 37)
GENERATOR = Path("scripts/tq1283_common.py")
SHUFFLE = Path("scripts/fg1389_run.py")
AUDIT_CAP = 100
KEY_CHECK_CAP = 30


def seeds():
    # Freeze one deterministic draw per cell. No key selection by tie count.
    return {str(n): {name: dict(
        key=None if name == "null" else 14_570_000_000 + n*10 + index,
        search=1_457_000_000 + n*10 + index,
        shuffle=14_571_000_000 + n if name == "null" else None,
    ) for index, name in enumerate((*CASES, "null"))} for n in SIZES}


def generation():
    historical = committed(FG_SEAL, FG / "GENERATION_FREEZE.json")
    pins = [verify(row) for row in historical["source_model_pins"]
            if row["path"] in (str(GENERATOR), str(SHUFFLE))]
    assert len(pins) == 2
    model = definitions(GENERATOR, {"readers", "inverse", "defect", "legal", "keygen", "encrypt", "decrypt"},
                        dict(random=random))
    model.update(definitions(SHUFFLE, {"match_null"}, dict(copy=copy, random=random)))
    return model, pins, historical


def audit_null(parent, candidate, seed, trials):
    rng = random.Random(seed)
    assert candidate["crib"] == parent["crib"]
    for old, new, k, expected_trials in zip(parent["ciphertext"], candidate["ciphertext"], PREFIXES, trials, strict=True):
        suffix, perm = old[k:], list(range(len(old)-k))
        for attempt in range(1, expected_trials + 1):
            for i in range(len(perm)-1, 0, -1):
                j = rng.randrange(i+1)
                perm[i], perm[j] = perm[j], perm[i]
            shuffled = [suffix[i] for i in perm]
            if shuffled != suffix and all(x != y for x, y in zip([old[k-1], *shuffled], shuffled)):
                assert attempt == expected_trials and new == old[:k] + shuffled
                assert Counter(suffix) == Counter(new[k:])
                break
        else:
            raise RuntimeError("Frozen suffix-shuffle replay failed")


def save_packet(n, name, packet, truth, search_seed, **fields):
    stem = WORK / "inputs" / f"practice_{n}_{name}"
    packet_path = stem.with_suffix(".json")
    write(packet_path, packet)
    truth_pin = None
    if truth is not None:
        truth_path = stem.with_suffix(".key.json")
        write(truth_path, truth)
        truth_pin = pin(truth_path)
    return dict(packet=pin(packet_path), key=truth_pin, seed=search_seed, **fields)


def generate():
    model, pins, historical = generation()
    source = {row["case"]: opened(row) for row in load(OUT / "STAGE0.json")["opened"]}
    for row in historical["cases"]:
        packet, truth, _ = source[row["case"]]
        key, trials = model["keygen"](row["key_seed"], 29)
        assert key == {part: truth[part] for part in ("q", "T")}
        assert trials == truth["row_rejections"]
        assert model["encrypt"](truth["plaintext"], key, 29) == packet["ciphertext"]
    plan = load(OUT / "PLAN.json")
    assert plan["seeds"] == seeds()
    outputs = {}
    for n in SIZES:
        readers = [n*x//27 for x in range(27)]
        assert readers == model["readers"](n)
        outputs[str(n)] = cohort = {}
        for name in CASES:
            _, original, _ = source[name]
            draw = plan["seeds"][str(n)][name]
            text = original["plaintext"]
            key, trials = model["keygen"](draw["key"], n)
            ciphertext = model["encrypt"](text, key, n)
            assert model["decrypt"](ciphertext, key, n) == text
            assert tuple(map(len, text)) == LENGTHS
            assert all(x != y for row in ciphertext for x, y in zip(row, row[1:]))
            packet = dict(ciphertext=ciphertext, n=n, a=27, language=name[:2], readers=readers,
                          crib=[body[:k] + [None]*(len(body)-k) for body, k in zip(text, PREFIXES, strict=True)])
            truth = dict(key, plaintext=text, source_id=original["source_id"])
            assert len(replay(packet, truth)) == 1027
            cohort[name] = save_packet(n, name, packet, truth, draw["search"],
                                       key_seed=draw["key"], row_rejections=trials, all_nine_replayed=True)
            if name == "en0":
                ndraw = plan["seeds"][str(n)]["null"]
                null, attempts = model["match_null"](packet, ndraw["shuffle"])
                audit_null(packet, null, ndraw["shuffle"], attempts)
                cohort["null"] = save_packet(n, "null", null, None, ndraw["search"],
                                             shuffle_seed=ndraw["shuffle"], attempts=attempts)
    return checkpoint("PLANTS", status="PASS", generator_pins=pins, law="L1249",
                      regenerated_original_keys=4, known=list(PREFIXES),
                      physical_plant_replays=144, independent_null_replays=36, sizes=outputs,
                      provenance="1456 produced only its baseline inputs; this task generated the ladder.")


def load_case(item):
    return (load(verify(item["packet"])["path"]), load(verify(item["key"])["path"]) if item["key"] else None,
            item["seed"])


def wrong_key(packet, truth, donor):
    for x in range(1, packet["a"]):
        row = donor["T"][x]
        if row == truth["T"][x]:
            continue
        assert legal_row(row, x, packet["readers"], packet["n"])
        altered = dict(truth, T=truth["T"][:])
        altered["T"][x] = row
        wrong = encrypt(truth["plaintext"], truth["q"], altered["T"], packet["readers"])
        first = next(((b, i) for b, k in enumerate(PREFIXES) for i in range(k)
                      if wrong[b][i] != packet["ciphertext"][b][i]), None)
        if first is not None:
            return altered, x, first
    raise RuntimeError("No wrong legal row forced a supplied-prefix conflict")


def check_keys(plants):
    jobs, cases = [], {}
    for n in SIZES:
        cohort = plants["sizes"][str(n)]
        for name in CASES:
            packet, truth, seed = load_case(cohort[name])
            tag = f"check_{n}_{name}"
            inputs = render(tag, packet, KEY_CHECK_CAP, seed, key=truth)
            jobs.append((tag, [BINARY, inputs, native_path(tag), "--frontier-3215"], KEY_CHECK_CAP))
            cases[tag] = packet, truth, None, None
        packet, truth, seed = load_case(cohort["en0"])
        _, donor, _ = load_case(cohort["en1"])
        tag = f"wrong_{n}_en0"
        key, letter, first = wrong_key(packet, truth, donor)
        inputs = render(tag, packet, KEY_CHECK_CAP, seed, key=key)
        jobs.append((tag, [BINARY, inputs, native_path(tag), "--frontier-3215"], KEY_CHECK_CAP))
        cases[tag] = packet, truth, letter, first
    times = children(jobs)
    checks = {}
    for tag, (packet, truth, letter, first) in cases.items():
        timing = times[tag]
        assert not timing["watchdog"] and timing["returncode"] == 0, timing
        native = load(native_path(tag))
        if letter is None:
            assert native["status"] == "ALL" and native["certified_completions"] == 1
            row, = lines(native_path(tag, ".texts.jsonl"))
            assert replay(packet, row["witness"]) == replay(packet, truth)
        else:
            assert native["status"] == "UNSAT" and native["certified_completions"] == 0
        checks[tag] = dict(status=native["status"], certificates=native["certified_completions"],
                           messages_replayed=9 if letter is None else 0,
                           wrong_legal_row=letter, first_known_mismatch=first, timing=timing,
                           native=pin(native_path(tag)))
    return checkpoint("KEY_CHECKS", status="PASS", checks=checks)


def tie_audit(plants):
    prior = committed(TT_AUDIT, TT / "STAGE1.json")
    assert prior["status"] == "PASS"
    historical = dict(n=43, case="1315001", known=920,
                      first_depth=prior["first_informative_depth"],
                      first_characters=prior["first_informative_characters"],
                      binary_ties=prior["tied_choice_factors"].count(2),
                      log2_product=prior["tied_choice_product"].bit_length()-1,
                      receipt=pin(TT / "STAGE1.json"))
    items = {row["case"]: row for row in load(OUT / "STAGE0.json")["opened"]}
    jobs, audits = [], {}
    for n in (29, *SIZES):
        for name in ("en0", "fi0"):
            packet, truth, seed = opened(items[name]) if n == 29 else load_case(plants["sizes"][str(n)][name])
            tag = f"audit_{n}_{name}"
            inputs = render(tag, packet, AUDIT_CAP, seed, tracker=tracker(tag, truth))
            jobs.append((tag, [BUILD / "tt1457", inputs, native_path(tag), "--audit-planted", "TIE=OFF"], AUDIT_CAP))
            audits[tag] = n, name, packet, truth
    times = children(jobs)
    scores = []
    for tag, (n, name, packet, truth) in audits.items():
        timing = times[tag]
        assert not timing["watchdog"] and timing["returncode"] == 0, timing
        native = load(native_path(tag))
        assert native["status"] == "AUDIT" and native["certified_completions"] == 1
        declog = native_path(tag, ".planted.jsonl")
        rows = lines(declog)
        assert [row["depth"] for row in rows] == list(range(len(rows)))
        assert all((following["decided"], following["priority"]) == (row["child_decided"], row["child_priority"])
                   for row, following in zip(rows, rows[1:]))
        assert rows[-1]["certificate"] and not any(row["certificate"] for row in rows[:-1])
        certificate, = lines(native_path(tag, ".texts.jsonl"))
        assert replay(packet, certificate["witness"]) == replay(packet, truth)
        first = next(row for row in rows if row["decided"] > 0)
        factors = [1 + row["other_tied_siblings"] for row in rows[:first["depth"]]]
        assert all(factor in (1, 2) for factor in factors)
        scores.append(dict(n=n, case=name, known=449, first_depth=first["depth"],
                           first_characters=first["decided"], binary_ties=factors.count(2),
                           log2_product=factors.count(2), product=2**factors.count(2),
                           certificate_depth=rows[-1]["depth"], trace=pin(declog), timing=timing))
    groups = {"pooled": scores, **{name: [r for r in scores if r["case"] == name]
                                    for name in ("en0", "fi0")}}
    return checkpoint("TIES", status="PASS", rows=scores, reference=historical,
                      fits={name: fit_ties(group) for name, group in groups.items()},
                      definition="For each parent before first suffix information, count a legal queued sibling whose priority exactly equals the planted child's.")


def fit_ties(rows):
    ns, counts = ([row[key] for row in rows] for key in ("n", "binary_ties"))
    xbar, ybar = mean(ns), mean(counts)
    slope = sum((x-xbar)*(y-ybar) for x, y in zip(ns, counts, strict=True))/sum((x-xbar)**2 for x in ns)
    intercept = ybar-slope*xbar
    error = sum((y-(intercept+slope*x))**2 for x, y in zip(ns, counts, strict=True))
    variation = sum((y-ybar)**2 for y in counts)
    return dict(form="ties = intercept + slope * N", observations=len(rows),
                intercept=intercept, slope=slope, r_squared=1-error/variation if variation else None,
                rmse=(error/len(rows))**.5, at_83=intercept+83*slope)
