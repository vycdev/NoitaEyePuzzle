"""Frozen Stage 0 controls and paired 83-card TIEDCRIB pilot."""

from collections import Counter, defaultdict
from hashlib import sha256
from importlib.metadata import version
import random
import shutil

from tc1481_packets import (
    GEOMETRY, LENGTHS, OLD, REPEAT, alphabet, encode,
    geometry, key_draw, old_source_text, pilot_packets, positions,
)
from tc1481_run import (
    CLOSEOUT, GIB, LIMIT, OUT, ROOT, WORK, batch, clock, one_child, pin, read, remaining, write,
)

ARMS = ("T2", "T9")
GROUPS = ("true", "wrong", "shuffle")
VERDICTS = ("REFUTED", "NOT REFUTED", "TIMEOUT")
PILOT_CAP = 20
TOY_SEED = 14810020261119
CONTROL_SEED = 14810120261119
CONTRAST_SEED = 14810220261119
CONFIRM_SEEDS = (14810320261119, 14810420261119)
CONTRAST_CAP = 12
SHORT_BY_STANDER_CAP = 24
TIME_PREFLIGHT_THRESHOLD = 3
MISSING_S3_CAP = 16
CODE_FILES = ("tc1481_model.py", "tc1481_oracle.cpp", "tc1481_packets.py",
              "tc1481_run.py", "tc1481_stages.py", "tc1481_gates.py")


def bystanders(short, adjustment=0):
    caps = [MISSING_S3_CAP]*9
    for w in geometry().values():
        for b, s in positions(w, adjustment):
            caps[b] = max(caps[b], s+w["n"])
    return [min(c, SHORT_BY_STANDER_CAP) for c in caps] if short else caps


def payload(cipher, placements, phrase, arm, side_caps, prefix=None, **extra):
    if isinstance(phrase, str):
        phrase = alphabet(phrase)
    required = [0]*len(cipher)
    for b, s in placements:
        required[b] = max(required[b], s+len(phrase))
    if arm == "T2":
        sizes = required
    elif arm == "T9":
        sizes = [max(end, cap) for end, cap in zip(required, side_caps, strict=True)]
    else:
        raise ValueError(arm)
    shown, fixed = [], []
    for b, end in enumerate(sizes):
        if not end:
            continue
        assert end <= len(cipher[b])
        shown.append(cipher[b][:end])
        known = [None]*end
        for body, start in placements:
            if b == body:
                if prefix is not None:
                    known[:start] = prefix[b][:start]
                for t, a in enumerate(phrase, start):
                    assert known[t] in (None, a)
                    known[t] = a
        fixed.append(known)
    return {"messages": shown, "known": fixed, "n": 83, "alphabet": 27} | extra


def plant(rng, n, letters, lengths, coordinates, refrain, no_double=False):
    plain = [rng.choices(range(letters), k=length) for length in lengths]
    for b, s in coordinates:
        assert s+len(refrain) <= len(plain[b])
        plain[b][s:s+len(refrain)] = refrain
    key = key_draw(rng, n, letters, no_double)
    return plain, encode(plain, key), key


def toy_jobs():
    rng = random.Random(TOY_SEED)
    jobs = []
    for k in range(24):
        placements = [(0, 2+k%3), (1, 3+(k//3)%3)]
        true = rng.choices(range(2), k=4+k%2)
        lengths = [s+len(true) for _, s in placements] + [4+k%4]*7
        _, cipher, _ = plant(rng, 7, 2, lengths, placements, true)
        other = [1-a for a in true] if k%4 == 0 else true.copy()
        if k%4 != 0:
            i = rng.randrange(len(other))
            other[i] = 1-other[i]
        alternatives = [("true", true, cipher), ("alternate", other, cipher)]
        if k % 4 == 0:
            changed = [row.copy() for row in cipher]
            changed[3][0] = next(g for g in range(7) if g not in {row[0] for row in cipher})
            alternatives.append(("reset_violation", true, changed))
        for arm in ARMS:
            for category, phrase, text in alternatives:
                label = f"toy_{k:02}_{arm}_{category}"
                jobs.append((label, payload(text, placements, phrase, arm, lengths, n=7, alphabet=2)))
    return jobs


def run_oracle(jobs):
    binary = WORK/"oracle"
    compiler = shutil.which("clang++")
    if not compiler:
        raise ValueError("clang++ is required for the independent physical oracle")
    build = one_child("compile_oracle", [compiler, "-std=c++17", "-O3",
                      ROOT/"scripts/tc1481_oracle.cpp", "-o", binary], 90)
    path = WORK/"oracle.txt"
    with path.open("w") as stream:
        print(len(jobs), file=stream)
        for _, job in jobs:
            print(len(job["messages"]), file=stream)
            for m, k in zip(job["messages"], job["known"], strict=True):
                print(len(m), *m, *(-1 if a is None else a for a in k), file=stream)
    result = one_child("exhaustive_oracle", [binary, path], 120)
    return build, result


def stability():
    rng = random.Random(CONTROL_SEED)
    jobs, metadata = [], []
    for k, w in enumerate(list(geometry().values())[:10]):
        coords = positions(w)
        true = rng.choices(range(27), k=w["n"])
        _, cipher, key = plant(rng, 83, 27, LENGTHS, coords, true, True)
        item = dict(case=k, window=w["id"], key_replay_characters=sum(LENGTHS),
                    cipher_sha256=sha256(bytes(sum(cipher, []))).hexdigest())
        metadata.append(item)
        for arm in ARMS:
            jobs.append((f"full_{k:02}_{arm}", payload(
                cipher, coords, true, arm, bystanders(True), fixed_key=key)))
        if k in (0, 2, 5, 8):
            jobs.append((f"timing_{k:02}_T2", payload(cipher, coords, true, "T2", [])))
    return jobs, metadata


def stage0():
    if (OUT/"STAGE0.json").is_file():
        return read(OUT/"STAGE0.json")
    clock("stage0_correctness_before")
    jobs = toy_jobs()
    build, oracle = run_oracle(jobs)
    expected = dict(zip((label for label, _ in jobs), oracle.pop("rows"), strict=True))
    rows = {label: answer | {"oracle": expected[label]}
            for label, answer in batch(jobs, 20)}
    wrong = [label for label, row in rows.items() if row["verdict"] != row["oracle"]["verdict"]]
    assert not wrong, f"CP-SAT/oracle toy disagreements: {wrong}"
    assert all(row["verdict"] == "NOT REFUTED" for x, row in rows.items() if x.endswith("_true"))
    assert any(x.endswith("_alternate") and row["verdict"] == "REFUTED" for x, row in rows.items())
    full_jobs, full_metadata = stability()
    full = dict(batch(full_jobs, 20))
    true = {label: row for label, row in full.items() if label.startswith("full_")}
    timing = {label: row for label, row in full.items() if label.startswith("timing_")}
    short = any(row["verdict"] == "TIMEOUT" or row["timing"]["awake_seconds"] > TIME_PREFLIGHT_THRESHOLD
                for row in timing.values())
    assert all(row["verdict"] == "NOT REFUTED" for row in true.values()), "Full-size SAT control failed"
    result = dict(
        pass_gate=True, toy_seed=TOY_SEED, toys=24, toy_checks=len(rows), toy_rows=rows, toy_mismatches=0,
        oracle=oracle, oracle_build=build, full_seed=CONTROL_SEED, full_size_cases=full_metadata,
        full_checks=true, t2_timing=timing, use_short_bystander_cap=short,
        supplied_key_in_full_controls_only=True, raw_eye_reads=0,
    )
    write(OUT/"STAGE0.json", result)
    clock("stage0_correctness_after", toy_checks=len(rows), full_checks=len(true), short_bystanders=short)
    return result


def contrast():
    if (OUT/"PREFIX_CONTRAST.json").is_file():
        return read(OUT/"PREFIX_CONTRAST.json")
    from rm1478_pilot import bank_by_length, compare

    clock("stage0_prefix_contrast_before")
    banks = bank_by_length()
    old_books = read(f"{OLD}/SOURCES.json")["books"]
    rng = random.Random(CONTRAST_SEED)
    jobs, rows = [], {}
    # Two English and two Finnish sources with fresh draws. These geometries
    # precede pilot scoring. Supply both hosts' entire true prefixes.
    for k, book_index in enumerate((0, 1, 4, 5)):
        w = geometry()[(0, 3, 4, 9)[k]]
        coords = positions(w)
        source = old_source_text(old_books[book_index])
        starts = [rng.randrange(len(source)-length+1) for length in LENGTHS]
        plain = [alphabet(source[s:s+length]) for s, length in zip(starts, LENGTHS, strict=True)]
        b, s = coords[0]
        phrase = plain[b][s:s+w["n"]]
        c, t = coords[1]
        plain[c][t:t+w["n"]] = phrase
        cipher = encode(plain, key_draw(rng, 83, 27, True))
        wrong = rng.sample([row for row in banks[w["n"]] if list(row) != phrase], 20)
        for j, candidate in enumerate([phrase, *wrong]):
            label = f"contrast_{k}_{j:02}"
            p = payload(cipher, coords, candidate, "T2", [], prefix=plain)
            supplied = {(b, t): a for b, row in enumerate(p["known"])
                        for t, a in enumerate(row) if a is not None}
            reindexed = [(b, s) for b, (_, s) in enumerate(coords)]
            q = payload(cipher, coords, candidate, "T2", [])
            hidden_proof = compare(q["messages"], {}, *reindexed, candidate, 83)
            visible_proof = compare(p["messages"], supplied, *reindexed, candidate, 83)
            rows[label] = dict(case=k, index=j, window=w["id"], category="true" if j == 0 else "wrong",
                               crib_sha256=sha256(bytes(candidate)).hexdigest(),
                               prior_closure_hidden=hidden_proof, prior_closure_supplied=visible_proof)
            if visible_proof is not None:
                rows[label].update(verdict="REFUTED", proof="1478 exact equality implication")
            else:
                if j == 0:
                    # Certify the expected positive with its known key by
                    # deterministic independent re-emission above.
                    rows[label].update(verdict="NOT REFUTED", proof="planted legal physical replay")
                else:
                    jobs.append((label, p))
    checkpoint = WORK/"prefix_progress.json"
    completed = read(checkpoint) if checkpoint.is_file() else {}
    pending = [(label, job) for label, job in jobs if label not in completed]
    for label, result in batch(pending, CONTRAST_CAP):
        completed[label] = result
        write(checkpoint, completed)
    for label, result in completed.items():
        rows[label].update(result)
    wrong = [r for r in rows.values() if r["category"] == "wrong"]
    prior_cases = read(f"{REPEAT}/PILOT.json")["cases"]
    prior = {arm: sum(r["contradiction"] is not None for case in prior_cases
                      for r in case["arms"][arm]["wrong"])
             for arm in ("known_7_16", "eye_matched")}
    result = dict(
        draws=4, seed=CONTRAST_SEED, cap_seconds=CONTRAST_CAP, rows=rows,
        prior_29_card_supplied=prior["known_7_16"],
        prior_29_card_hidden=prior["eye_matched"],
        fresh_83_card_closure_supplied=sum(r["prior_closure_supplied"] is not None for r in wrong),
        fresh_83_card_closure_hidden=sum(r["prior_closure_hidden"] is not None for r in wrong),
        supplied_wrong=dict(Counter(r["verdict"] for r in wrong)),
        true_kept=sum(r["category"] == "true" and r["verdict"] == "NOT REFUTED" for r in rows.values()),
        raw_eye_reads=0,
    )
    assert result["true_kept"] == 4
    write(OUT/"PREFIX_CONTRAST.json", result)
    clock("stage0_after", contrast=result["supplied_wrong"], true_kept=result["true_kept"])
    return result


def metadata_for(label, row, arm, group, phrase, index):
    offsets = sorted(s for _, s in row["placements"])
    return dict(label=label, case=row["case"], arm=arm, group=group,
                index=index, window=row["window"], offsets=offsets, length=row["length"],
                repetitions=len(phrase)-len(set(phrase)), language=row["language"],
                sha256=sha256(phrase.encode()).hexdigest())


def plan_panel(cases, arms, config, groups, stage):
    jobs, info = [], {}
    for group in groups:
        for arm in arms:
            caps = config["bystanders_synthetic"] if arm == "T9" else []
            for row in cases:
                options = {"true": [row["true"]], "wrong": [x["phrase"] for x in row["wrong"]],
                           "shuffle": row["shuffled"]}[group]
                for i, phrase in enumerate(options):
                    label = f"{stage}_{arm}_{row['case']}_{group}_{i:02}"
                    jobs.append((label, payload(row["ciphertext"], row["placements"], phrase, arm, caps,
                                                profile=config["cp_profile"])))
                    info[label] = metadata_for(label, row, arm, group, phrase, i)
    return jobs, info


def summarize(info, done, arms):
    totals = {}
    curves = {}
    for arm in arms:
        cuts = {group: Counter() for group in GROUPS}
        bins = {field: defaultdict(Counter) for field in (
            "shorter_prefix", "longer_prefix", "prefix_pair", "per_copy_offset", "length", "repetitions")}
        for label, meta in info.items():
            if meta["arm"] != arm:
                continue
            verdict = done[label]["verdict"] if label in done else "UNRUN"
            cuts[meta["group"]][verdict] += 1
            if meta["group"] == "wrong":
                first, second = map(str, meta["offsets"])
                for field, value in (("shorter_prefix", first), ("longer_prefix", second),
                                     ("prefix_pair", first+"/"+second), ("per_copy_offset", first),
                                     ("per_copy_offset", second), ("length", str(meta["length"])),
                                     ("repetitions", str(meta["repetitions"]))):
                    bins[field][value][verdict] += 1
        totals[arm] = {group: {v: counter[v] for v in (*VERDICTS, "UNRUN")}
                       for group, counter in cuts.items()}
        curves[arm] = bins
    return totals, curves


def freeze(correctness, inputs, preflight):
    short = correctness["use_short_bystander_cap"]
    config = dict(
        stage1_gate={"wrong_refuted_min": 40, "wrong_denominator": 80, "true_kept": 8,
                     "timeouts_count_as_refuted": False, "arm_priority": list(ARMS)},
        stage2_gate={"wrong_refuted_min": 20, "wrong_denominator": 40, "true_kept": 4},
        confirm_seeds=CONFIRM_SEEDS, cap_seconds=PILOT_CAP, cp_profile=preflight["selected_profile"], watchdog_rss_bytes=4*GIB,
        free_disk_bytes_min=6*GIB, workers=2, awake_limit=LIMIT,
        arms={"T2": "Two hosts through the ends of the copies.",
              "T9": "All nine. Both target copies kept intact; other bounds follow the timing rule."},
        framing={"synthetic": "All glyphs from the step 1479 reset, including openings.",
                 "eyes": "Raw first glyph included. Add one to the step 1478 coordinates."},
        short_bystander_rule={"any_T2_preflight_above_seconds": TIME_PREFLIGHT_THRESHOLD,
                              "short_cap": SHORT_BY_STANDER_CAP, "use_short": short,
                              "no_S3_copy_cap": MISSING_S3_CAP},
        bystanders_synthetic=bystanders(short), bystanders_eyes=bystanders(short, 1),
        drop_priority=["word shuffles", "T9 beyond four plants", "Finnish plants beyond two"],
        scripts=[pin(f"scripts/{f}") for f in CODE_FILES],
        predecessors=[pin(path) for path in (GEOMETRY, f"{OLD}/PROTOCOL.json", f"{OLD}/PILOT.json",
                                            f"{OLD}/SOURCES.json", f"{REPEAT}/PILOT.json",
                                            f"{REPEAT}/EYE_VERDICTS.json", "scripts/cl1479_model.py",
                                            "scripts/cl1479_controls.py", "scripts/cl1479_pilot.py",
                                            "scripts/cl1479_sources.py", "scripts/rm1478_pilot.py")],
        inputs=inputs, preflight=pin(OUT/"PREFLIGHT.json"),
        software={x: version(x) for x in ("ortools", "psutil")},
    )
    write(OUT/"PROTOCOL.json", config)
    clock("stage1_frozen", cap_seconds=PILOT_CAP, bystanders=config["bystanders_synthetic"])
    return config


def pilot():
    clock("stage1_before", raw_eye_reads=0)
    correctness = read(OUT/"STAGE0.json")
    assert correctness["pass_gate"] and (OUT/"PREFIX_CONTRAST.json").is_file()
    cases, recovered, inputs = pilot_packets()
    assert len(cases) == 8
    preflight = read(OUT/"PREFLIGHT.json")
    config = (read(OUT/"PROTOCOL.json") if (OUT/"PROTOCOL.json").is_file()
              else freeze(correctness, inputs, preflight))
    assert config["inputs"] == inputs
    for stamp in config["scripts"]+config["predecessors"]:
        assert pin(stamp["path"]) == stamp
    jobs, info = plan_panel(cases, ARMS, config, GROUPS, "pilot")
    # Preserve at least two English and two Finnish cases in T9 if the hard
    # clock forces drops. All true rows come first; all shuffles come last.
    def order(job):
        row = info[job[0]]
        high = row["case"] in ("en0", "en1", "fi0", "fi1")
        if row["group"] == "true":
            return 0
        if row["group"] == "shuffle":
            return 5
        if row["arm"] == "T9":
            return 2 if high else 4
        return 1 if not row["case"].startswith("fi") or high else 3
    jobs.sort(key=order)
    path = OUT/"PILOT.json"
    done = {}
    if path.is_file():
        previous = read(path)
        assert previous["protocol"] == pin(OUT/"PROTOCOL.json")
        done = {r["label"]: {k: v for k, v in r.items() if k not in info[r["label"]]}
                for r in previous["rows"]}
    short_note = None

    def checkpoint():
        totals, curves = summarize(info, done, ARMS)
        selected = next((arm for arm in ARMS if totals[arm]["wrong"]["REFUTED"] >= 40 and
                         totals[arm]["wrong"]["UNRUN"] == 0 and
                         totals[arm]["true"]["NOT REFUTED"] == 8), None)
        rows = [meta | done[label] for label, meta in info.items() if label in done]
        value = dict(arm_selected=selected, pass_gate=selected is not None, totals=totals, curves=curves,
                     rows=rows, protocol=pin(OUT/"PROTOCOL.json"), regeneration=recovered,
                     inputs=inputs, raw_eye_reads=0, short_note=short_note)
        write(path, value)
        return value

    for priority in range(6):
        planned = [(label, job) for label, job in jobs
                   if label not in done and order((label, job)) == priority]
        if priority in (3, 4, 5) and not planned:
            continue
        # The list is presorted. Drop low priority work if even the full
        # capped batch cannot leave enough time for the mandatory closeout.
        if priority >= 3 and remaining() < CLOSEOUT+config["cap_seconds"]*((len(planned)+1)//2 + 2):
            short_note = "Low-priority controls dropped under the frozen time rule."
            checkpoint()
            continue
        try:
            for label, result in batch(planned, config["cap_seconds"]):
                done[label] = result
                checkpoint()
        except TimeoutError:
            short_note = "The hard awake clock reached the closeout reserve."
            break
        totals, _ = summarize(info, done, ARMS)
        clock("stage1_checkpoint", priority=priority, rows=len(done), totals=totals)
    result = checkpoint()
    clock("stage1_after", rows=len(done), totals=result["totals"], selected=result["arm_selected"])
    return result


def preflight():
    path = OUT/"PREFLIGHT.json"
    if path.is_file():
        return read(path)
    clock("stage0_search_preflight_before")
    correct = read(OUT/"STAGE0.json")
    toys = toy_jobs()
    full, _ = stability()
    check = [(label, inp) for label, inp in toys if label.startswith(("toy_00_", "toy_13_"))]
    check += [(label, inp) for label, inp in full
              if label.startswith(("full_02_", "full_08_", "timing_"))]
    jobs = [(f"lean_{label}", inp | {"profile": "lean"}) for label, inp in check]
    rows = {label.removeprefix("lean_"): result for label, result in batch(jobs, PILOT_CAP)}
    same = all(v["verdict"] == (correct["toy_rows"] | correct["full_checks"])[label]["verdict"]
               for label, v in rows.items() if not label.startswith("timing_"))
    default_timing = correct["t2_timing"]
    lean_timing = {label: row for label, row in rows.items() if label.startswith("timing_")}

    def score(attempts):
        return [sum(v["verdict"] == "NOT REFUTED" for v in attempts.values()),
                sum(v.get("branches", 0) > 0 for v in attempts.values())]
    # Use the lean profile only when it preserves the oracle and known-key
    # controls and makes greater progress on the four independent timing cases.
    lean = same and score(lean_timing) > score(default_timing)
    result = dict(selected_profile="lean" if lean else "default",
                  selection_criteria="Order by true SAT count, then cases with search branches; "
                  "require all lean toy and known-key rechecks to agree with Stage 0.",
                  lean_score=score(lean_timing), default_score=score(default_timing),
                  lean_correctness_same=same, cap_seconds=PILOT_CAP, rows=rows, raw_eye_reads=0)
    write(path, result)
    clock("stage0_search_preflight_after", selected_profile=result["selected_profile"],
          lean=result["lean_score"], default=result["default_score"])
    return result


def dispatch(command, args):
    if command == "stage0":
        stage0()
        contrast()
    elif command == "preflight":
        preflight()
    elif command == "pilot":
        preflight()
        pilot()
    elif command == "run":
        stage0()
        contrast()
        preflight()
        report = pilot()
        if report["pass_gate"]:
            from tc1481_gates import confirmed_run

            confirmed_run()
        else:
            clock("stage2_before", authorized=False)
            write(OUT/"STAGE2.json", dict(ran=False, reason="Neither frozen pilot arm passed.", raw_eye_reads=0))
            clock("stage2_after", plants=0)
            clock("stage3_before", authorized=False)
            write(OUT/"STAGE3.json", dict(ran=False, reason="Pilot and confirmation handoff closed.",
                                         verdicts=0, raw_eye_reads=0, readable_texts=0))
            clock("stage3_after", verdicts=0, raw_eye_reads=0)
    else:
        raise ValueError(f"Unknown command {command}")
