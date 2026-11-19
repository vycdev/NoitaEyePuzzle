"""Build the frozen repeat pilot and perform the two local Eye checks."""
from collections import Counter, defaultdict
from hashlib import sha256
from importlib.metadata import version
import json
import math
import random

from cl1479_controls import independent_emit, random_rows
from cl1479_model import A27, FREE, L1249, W4, emit, pattern, relabel_agrees
from cl1479_run import (ROOT, OUT, WORK, SYNTHETIC_SCRIPTS, batch, clock, pin,
                        read, remaining, write)

OLD = "results/repeatmatch_1478_20261119"
CACHE = "generated/rm1478"
OLD_RANK = f"{CACHE}/ranked_cribs.json"
MESSAGE_INPUT = "data/derived/messages.json"
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
PLANT_WINDOWS = (0, 3, 11, 8, 4, 9, 2, 17)
PILOT_SEED = 14791120261119
SHUFFLE_SEED = 14791220261119
STAGE2_SEED = 14790320261119
PILOT_PREDECESSORS = (
    f"{OLD}/STAGE0.json", f"{OLD}/DESIGN.json", f"{OLD}/MANIFEST.json",
    f"{OLD}/EYE_VERDICTS.json", f"{CACHE}/corpus.jsonl",
    f"{CACHE}/length_candidates.jsonl", f"{CACHE}/joint_candidates.jsonl",
    f"{CACHE}/repeat_rows.tsv", "scripts/rm1478_core.py", "scripts/rm1478_run.py",
    "scripts/rm1478_pilot.py", "scripts/w4l1473_moves.py",
)
# Same primary bound for both the fixed crib and the stage-1 W4 comparison.
PILOT_CAP = 90
EYE_CAP = 35
FREE_CAP = 75


def shapes():
    sets = read(f"{OLD}/STAGE0.json")["selections"]
    return {w["id"]: w for group in sets.values() for w in group["windows"]}, sets["S3"]["windows"]


def rank_bank(ids, geometry_windows):
    """Reproduce 1478's rank criteria using its pinned public-text source cache."""
    from rm1478_pilot import crib_projection
    from rm1478_run import scope, surface

    _, geometry, _ = scope()
    tags = read(f"{OLD}/DESIGN.json")
    cached = {row["path"]: row for row in read(f"{OLD}/MANIFEST.json")["generated"]}
    for file in ("length_candidates.jsonl", "joint_candidates.jsonl", "repeat_rows.tsv", "corpus.jsonl"):
        assert pin(f"{CACHE}/{file}") == cached[f"{CACHE}/{file}"]
    high, low, medium, lengths = (defaultdict(set) for _ in range(4))

    with (ROOT/CACHE/"joint_candidates.jsonl").open() as stream:
        for pair, mode, da, db, phrases, blocked in map(json.loads, stream):
            if blocked:
                continue
            _, a, b, _, _ = tags["joint_geometries"][pair]
            projected = list(map(crib_projection, phrases))
            if all(projected):
                for item, phrase in zip((a,b), projected, strict=True):
                    if item in ids:
                        high[item, phrase].add((pair, da, db))
    with (ROOT/CACHE/"length_candidates.jsonl").open() as stream:
        for row in map(json.loads, stream):
            if phrase := crib_projection(row[5]):
                for item in ids.intersection(row[-1]):
                    lengths[item, phrase].add(row[0])
    anchored = defaultdict(list)
    with (ROOT/CACHE/"repeat_rows.tsv").open() as stream:
        for line in stream:
            kind, family, mode, w, a, s, b, t = line.rstrip().split("\t")
            if kind != "repeat" or int(family) != len(tags["families"])-1 or int(w) not in ids:
                continue
            anchored[int(a)].append(tuple(map(int, (mode, w, s, b))))
    whole_shapes = defaultdict(list)
    for g, (_, a, b, _, n, m, delta, blocked) in enumerate(geometry):
        if not blocked and delta-n in (0,1) and (a in ids or b in ids):
            whole_shapes[delta-n, n, m].append((g, a, b))
    with (ROOT/CACHE/"corpus.jsonl").open() as stream:
        for d, doc in enumerate(map(json.loads, stream)):
            if d not in anchored and len(doc["units"]) < 2:
                continue
            for mode in range(3):
                total, lines = surface(doc, mode)
                for fmode, w, s, b in anchored[d]:
                    if fmode == mode:
                        raw = total[s:s+geometry_windows[w]["n"]]
                        if phrase := crib_projection(raw):
                            medium[w, phrase].add((d, b))
                for (u, first), (_, second) in zip(lines, lines[1:]):
                    for g, a, b in whole_shapes.get((mode != 0, len(first), len(second)), []):
                        x, y = crib_projection(first), crib_projection(second)
                        if x and y:
                            if a in ids:
                                low[a,x].add((g,d,u))
                            if b in ids:
                                low[b,y].add((g,d,u))

    def row(item):
        w, phrase = item
        return dict(window=w, phrase=phrase, joint=len(high[item]), whole_pair=len(low[item]),
                    repeat=len(medium[item]), source_documents=len(lengths[item]))

    def ordering(r):
        return (-r["joint"], -r["whole_pair"], -r["repeat"], -r["source_documents"],
                r["window"], sha256(r["phrase"].encode()).hexdigest())

    banks = defaultdict(list)
    for candidate in sorted(map(row, set(high)|set(medium)|set(lengths)), key=ordering):
        banks[candidate["window"]].append(candidate)
    return banks


def phrase_at_length(corpus, n, rng):
    words = corpus.split()
    options = []
    for start in range(len(words)):
        length = -1
        for stop in range(start, len(words)):
            length += 1+len(words[stop])
            if length >= n:
                if length == n:
                    chunk = words[start:stop+1]
                    arrangements = math.factorial(len(chunk))
                    for count in Counter(chunk).values():
                        arrangements //= math.factorial(count)
                    if arrangements >= 11:
                        options.append(chunk)
                break
    assert options, f"No suitable {n}-character passage in the reserved work"
    return rng.choice(options)


def source_packets(windows, sources):
    rng, shuffler = random.Random(PILOT_SEED), random.Random(SHUFFLE_SEED)
    case_books = [book for lang in ("en","fi") for book in sources if book["language"] == lang]
    assert len(case_books) == 8
    results = []
    for i, (w, book) in enumerate(zip(windows, case_books, strict=True)):
        corpus = (ROOT/book["normalized"]["path"]).read_text()
        n = w["n"]
        words = phrase_at_length(corpus, n, rng)
        phrase = " ".join(words)
        starts = [rng.randrange(len(corpus)-length+1) for length in LENGTHS]
        body = [list(corpus[s:s+length]) for s, length in zip(starts, LENGTHS)]
        placements = [(w["i"],w["s"]), (w["j"],w["t"])]
        for b, s in placements:
            assert len(body[b][s:s+n]) == n
            body[b][s:s+n] = phrase
        plain = [[A27.index(c) for c in line] for line in body]
        readers = rng.sample(range(83), 27)
        moves = []
        for r in readers:
            while True:
                move, = random_rows(rng, 83, 1, uniform=True)
                if move[(r+1)%83] not in readers:
                    moves.append(move)
                    break
        deck = rng.sample(range(83), 83)
        cipher = [emit(line, deck, readers, moves) for line in plain]
        assert cipher == [independent_emit(line, deck, readers, moves) for line in plain]
        assert all(x != y for line in cipher for x,y in zip(line,line[1:]))
        copies = [cipher[b][s:s+n] for b,s in placements]
        assert relabel_agrees(copies)
        assert all("".join(A27[x] for x in plain[b][s:s+n]) == phrase for b,s in placements)

        shuffles = []
        while len(shuffles) < 10:
            alternate = words.copy()
            shuffler.shuffle(alternate)
            candidate = " ".join(alternate)
            if candidate != phrase and candidate not in shuffles:
                shuffles.append(candidate)
        results.append(dict(case=f"{book['language']}{i%4}", book=book["title"], window=w["id"],
                            placements=placements, length=n, copies=copies, true=phrase,
                            shuffled=shuffles, distinct_true_letters=len(set(phrase)),
                            ciphertext_sha256=sha256(bytes(sum(cipher, []))).hexdigest(),
                            corpus_starts=starts,
                            independent_replay_characters=sum(LENGTHS)))
    return results


def pilot_inputs():
    protocol = read(OUT/"PROTOCOL.json")
    for receipt in protocol["scripts"] + protocol["inputs"]:
        assert pin(receipt["path"]) == receipt
    windows, _ = shapes()
    cases = source_packets([windows[k] for k in PLANT_WINDOWS], read(OUT/"SOURCES.json")["books"])
    banks = rank_bank(set(PLANT_WINDOWS), windows)
    for case in cases:
        candidates = [row for row in banks[case["window"]] if row["phrase"] != case["true"]]
        assert len(candidates) >= 10
        assert all(len(row["phrase"]) == case["length"] for row in candidates[:10])
        case["wrong"] = candidates[:10]
        case["eligible_wrong"] = len(candidates)
    write(WORK/"PILOT_INPUTS.json", cases)
    return cases


def freeze():
    from cl1479_orbits import tiny_audit

    assert read(OUT/"STAGE0.json")["pass_gate"]
    assert read(OUT/"SOURCES.json")["en"] == read(OUT/"SOURCES.json")["fi"] == 4
    old = read(f"{OLD}/EYE_VERDICTS.json")
    paths = [f"scripts/{name}" for name in SYNTHETIC_SCRIPTS]
    config = dict(
        primary_gate=dict(wrong_unsat_min=40, denominator=80, true_sat_required=8,
                          timeouts="count as not rejected", max_per_check_seconds=600,
                          frozen_child_seconds=PILOT_CAP),
        stage2=dict(hard_limit_letters=27, initial_child_seconds=FREE_CAP,
                    retry_child_seconds=210, sweep=(1,2,3,4,5,8,13,27),
                    priority="Exact 1-letter orbit, then increasing at-most-k feasibility. "
                             "L1249 witnesses can supply FREE upper bounds.",
                    synthetic_and_C0nd=True),
        stage3=dict(enabled_only_after_pass=True, rank=old["proposed_crib_receipt"],
                    max_child_seconds=EYE_CAP, both_copies="Exact relabelling reduction.",
                    verdict_only=True, row_count=200),
        children=dict(max_workers=2, RSS_bytes=4*(1<<30), min_free_bytes=6*(1<<30)),
        software={name:version(name) for name in ("ortools","psutil")},
        orbit_oracle=tiny_audit(),
        seed=dict(plants=PILOT_SEED, shuffles=SHUFFLE_SEED, C0nd=STAGE2_SEED),
        plant_window_ids=PLANT_WINDOWS,
        plant_source="One natural A27 passage at the two real geometry offsets in each of eight "
                     "fresh nine-body plants. All other letters and keys withheld from solver.",
        source_rank="Same pinned 1478 cache, normalization and per-window four-tier rank. "
                    "For each selected geometry take its first 10 distinct proposals other than "
                    "the plant, with the original SHA-256 tie-break.",
        copy_start="Separate unconstrained charts at both window starts, same rows and readers.",
        drop_order=["W4 descriptive arm", "shuffled controls", "extra Finnish plants beyond two"],
        scripts=[pin(path) for path in paths],
        inputs=[pin(path) for path in (*PILOT_PREDECESSORS, OUT/"SOURCES.json", OUT/"STAGE0.json")])
    write(OUT/"PROTOCOL.json", config)
    clock("stage1_frozen", raw_eye_reads=0, pilot_child_seconds=PILOT_CAP,
          eye_crib_rows_expected=200, exact_gate="40/80 wrong, 8/8 true")


def pilot_payload(case, phrase, law):
    return dict(n=83, law=law, crib=phrase, copies=case["copies"], replay=True)


def trial_plan(cases, law, group):
    jobs, metadata = [], {}
    for case in cases:
        rows = {"true": [case["true"]], "wrong": [x["phrase"] for x in case["wrong"]],
                "shuffle": case["shuffled"]}
        for category in group:
            for i, crib in enumerate(rows[category]):
                label = f"pilot_{law}_{case['case']}_{category}_{i}"
                jobs.append((label, pilot_payload(case, crib, law)))
                metadata[label] = dict(case=case["case"], category=category, arm=law,
                                       length=case["length"], repeated_letters=len(crib)-len(set(crib)),
                                       sha256=sha256(crib.encode()).hexdigest())
    return jobs, metadata


def counts(rows, arm, category):
    verdicts = Counter(row["verdict"] for row in rows if row["arm"] == arm and row["category"] == category)
    return {value: verdicts[value] for value in ("SAT","UNSAT","TIMEOUT","SKIPPED")}


def curve(rows, arm, by):
    out = {}
    for row in rows:
        if row["arm"] != arm or row["category"] != "wrong":
            continue
        status = out.setdefault(row[by], Counter())
        status[row["verdict"]] += 1
    return dict(sorted(out.items()))


def stage1():
    clock("stage1_before", raw_eye_reads=0)
    assert read(OUT/"STAGE0.json")["pass_gate"]
    if not (OUT/"PROTOCOL.json").is_file():
        freeze()
    cases = pilot_inputs()
    clock("stage1_inputs_frozen", plants=len(cases), wrong=80, shuffled=80, raw_eye_reads=0)
    rows = []
    summaries = [dict(case=case["case"], book=case["book"], window=case["window"],
                      placements=case["placements"], length=case["length"],
                      repeated_glyphs=case["length"]-len(set(case["copies"][0])),
                      distinct_true_letters=case["distinct_true_letters"],
                      ciphertext_sha256=case["ciphertext_sha256"],
                      eligible_wrong=case["eligible_wrong"],
                      independent_replay_characters=case["independent_replay_characters"])
                 for case in cases]

    def save():
        totals = {law: {group:counts(rows,law,group) for group in ("true","wrong","shuffle")}
                  for law in (L1249,W4)}
        passed = (totals[L1249]["wrong"]["UNSAT"] >= 40 and
                  totals[L1249]["true"]["SAT"] == 8 and
                  sum(totals[L1249]["wrong"][s] for s in ("SAT","UNSAT","TIMEOUT")) == 80)
        write(OUT/"PILOT.json", dict(pass_gate=passed, totals=totals, cases=summaries,
               by_length={law:curve(rows,law,"length") for law in (L1249,W4)},
               by_letter_repetitions={law:curve(rows,law,"repeated_letters") for law in (L1249,W4)},
               rows=rows, input=pin(WORK/"PILOT_INPUTS.json"),
               raw_eye_reads=0))
        return passed, totals

    def run(law, groups, reserve):
        jobs, metadata = trial_plan(cases, law, groups)
        for offset in range(0,len(jobs),8):
            current = jobs[offset:offset+8]
            if remaining() < reserve + math.ceil(len(current)/2)*PILOT_CAP:
                rows.extend(metadata[label] | dict(id=label, verdict="SKIPPED",
                            reason="Three-hour cap with required downstream time reserved")
                            for label, _ in jobs[offset:])
                break
            for label, result in batch(current, job_cap=PILOT_CAP):
                rows.append(metadata[label] | result | {"id":label})
            if offset % 24 == 0:
                save()

    # Required cases first. Alternate the true and real-source trials by case.
    run(L1249, ("true","wrong"), 2800)
    primary, totals = save()
    clock("stage1_primary_checkpoint", passed=primary, primary_totals=totals[L1249])
    run(L1249, ("shuffle",), 3200 if not primary else 5200)
    run(W4, ("true","wrong","shuffle"), 3750 if not primary else 5650)
    passed, totals = save()
    clock("stage1_after", totals=totals, passed=passed, raw_eye_reads=0)


def target(stage):
    assert read(OUT/"STAGE0.json")["pass_gate"]
    if stage == "stage2":
        stage2()
    elif stage == "stage3":
        stage3()
    else:
        raise ValueError(stage)


def public_copies(s3_only=False):
    """Read the published bodies and project only each listed window."""
    from rm1478_core import frames

    windows, s3 = shapes()
    bodies = frames()
    assert tuple(map(len, bodies)) == LENGTHS
    copies = {}
    for w in s3 if s3_only else windows.values():
        identifier = w["id"]
        i,s,j,t,n = (w[k] for k in ("i","s","j","t","n"))
        x,y = bodies[i][s:s+n],bodies[j][t:t+n]
        assert len(x) == len(y) == n and relabel_agrees([x,y])
        assert len(set(x)) == w["distinct_glyphs"]
        copies[identifier] = (pattern(x), pattern(y))
    return copies, s3


def c0nd(case, rng):
    readers = rng.sample(range(83), 27)
    moves = []
    for r in readers:
        while True:
            push = rng.sample(range(83), 83)
            if push[(r+1)%83] not in readers:
                moves.append(push)
                break
    deck = rng.sample(range(83), 83)
    phrase = [A27.index(c) for c in case["true"]]
    glyphs = independent_emit(phrase, deck, readers, moves)
    assert glyphs == emit(phrase, deck, readers, moves)
    assert all(a != b for a,b in zip(glyphs,glyphs[1:]))
    return glyphs


def stage2():
    frozen = read(OUT/"PROTOCOL.json")
    for script in frozen["scripts"]:
        assert pin(script["path"]) == script
    assert (OUT/"PILOT.json").is_file()  # Stage 1 is checkpointed before opening windows.
    clock("stage2_before", raw_eye_reads=0)
    copies, s3 = public_copies(s3_only=True)
    pilot = read(WORK/"PILOT_INPUTS.json")
    null_rng = random.Random(STAGE2_SEED)
    items = {f"eye_{w['id']}": dict(cohort="S3", window=w["id"],
                                    glyphs=copies[w["id"]][0], known={})
             for w in s3}
    for case in pilot:
        letter_count = case["distinct_true_letters"]
        items[f"plant_{case['case']}"] = dict(cohort="plant", glyphs=case["copies"][0],
                                              known={L1249:letter_count,FREE:letter_count})
        items[f"c0nd_{case['case']}"] = dict(cohort="C0nd", glyphs=c0nd(case, null_rng),
                                             known={FREE:letter_count})
    bounds = {name: {law:[1,item["known"].get(law,28)] for law in (L1249,FREE)}
              for name,item in items.items()}
    rows = defaultdict(dict)
    reserve = 3750 if read(OUT/"PILOT.json")["pass_gate"] else 150
    # A hard family verdict is possible only on an actual UNSAT at 27.
    # Upper 28 is a marker for "no certified upper bound".
    def update(name, law, k, verdict):
        if verdict == "SAT":
            bounds[name][law][1] = min(bounds[name][law][1], k)
            if law == L1249:
                bounds[name][FREE][1] = min(bounds[name][FREE][1], k)
        elif verdict == "UNSAT":
            bounds[name][law][0] = max(bounds[name][law][0], k+1)
            if law == FREE:
                bounds[name][L1249][0] = max(bounds[name][L1249][0], k+1)
        assert all(lo <= hi for lo,hi in bounds[name].values())

    def save():
        catalogue = []
        for name,item in items.items():
            arms = {}
            for law,(lo,hi) in bounds[name].items():
                arms[law] = dict(lower=lo, upper=hi if hi < 28 else None,
                                 minimum=lo if 1 <= lo == hi <= 27 else None,
                                 verdict="UNSAT" if lo > 27 else "SAT" if hi <= 27 else "TIMEOUT",
                                 checks=rows[name].get(law, []))
            catalogue.append(dict(id=name, cohort=item["cohort"], window=item.get("window"),
                                  length=len(item["glyphs"]), glyphs=len(set(item["glyphs"])),
                                  planted_upper=item["known"], arms=arms))
        write(OUT/"STAGE2.json", dict(cases=catalogue,
              inputs=[pin(f"{OLD}/STAGE0.json"), pin(MESSAGE_INPUT), pin(WORK/"PILOT_INPUTS.json")],
              one_copy=True, witness_returned=False))
        return catalogue

    def sweep(caps, ks, revisit=False):
        for k in ks:
            for law in (L1249,FREE):
                tasks = []
                for name,item in items.items():
                    low,high = bounds[name][law]
                    used = rows[name].get(law, [])
                    if not low <= k < high or (revisit and not any(
                        r["letters_at_most"] == k and r["verdict"] == "TIMEOUT" for r in used)):
                        continue
                    label = f"size_{name}_{law}_{k}_{int(revisit)}"
                    data = dict(n=83, law=law, size=k,
                                copies=[item["glyphs"]], eye=item["cohort"]=="S3",
                                replay=item["cohort"]!="S3")
                    tasks.append((label,data,name))
                for start in range(0,len(tasks),4):
                    part = tasks[start:start+4]
                    if remaining() < reserve + math.ceil(len(part)/2)*caps:
                        save()
                        return
                    names = {label:name for label,_,name in part}
                    jobs = [(label,data) for label,data,_ in part]
                    for label,result in batch(jobs, job_cap=caps):
                        name = names[label]
                        rows[name].setdefault(law, []).append(result | dict(letters_at_most=k))
                        update(name, law, k, result["verdict"])
                    save()

    sweep(frozen["stage2"]["initial_child_seconds"], frozen["stage2"]["sweep"])
    unresolved_low = sorted({lo for pairs in bounds.values() for lo,hi in pairs.values() if lo < hi})
    if unresolved_low:
        sweep(frozen["stage2"]["retry_child_seconds"], tuple(unresolved_low), revisit=True)
    catalogue = save()
    eye = [x for x in catalogue if x["cohort"] == "S3"]
    clock("stage2_after", exact={law:sum(x["arms"][law]["minimum"] is not None for x in eye)
                                 for law in (L1249,FREE)},
          hard={law:sum(x["arms"][law]["verdict"] == "UNSAT" for x in eye)
                for law in (L1249,FREE)})


def stage3():
    pilot = read(OUT/"PILOT.json")
    clock("stage3_before", pilot_pass=pilot["pass_gate"])
    if not pilot["pass_gate"]:
        write(OUT/"STAGE3.json", dict(ran=False, trials=0,
              reason="Frozen primary power gate failed; shortlisted cribs remained untested."))
        clock("stage3_after", ran=False, trials=0)
        return
    frozen = read(OUT/"PROTOCOL.json")
    assert all(pin(x["path"]) == x for x in frozen["scripts"])
    assert pin(OLD_RANK) == frozen["stage3"]["rank"]
    ranked = read(OLD_RANK)
    assert len(ranked) == 200
    copies, _ = public_copies()
    rows = [dict(rank=i+1, window=row["window"], sha256=sha256(row["phrase"].encode()).hexdigest(),
                 length=len(row["phrase"])) for i,row in enumerate(ranked)]
    for row in ranked:
        assert set(row["phrase"]) <= set(A27)
        assert len(row["phrase"]) == len(copies[row["window"]][0])

    def save():
        totals = {}
        for law in (L1249,W4):
            totals[law] = {mode:dict(Counter(row[law][mode] for row in rows if law in row))
                           for mode in ("one","both")}
        write(OUT/"STAGE3.json", dict(ran=True, ranked=pin(OLD_RANK), rows=rows,
              totals=totals, tests=sum(L1249 in x for x in rows), keys_returned=0,
              not_refuted=[i+1 for i,r in enumerate(rows)
                           if r.get(L1249,{}).get("one") == "NOT REFUTED"]))
        return totals

    for law in (L1249,W4):
        jobs = []
        for i,(row,result) in enumerate(zip(ranked,rows,strict=True)):
            if law == W4 and result[L1249]["one"] == "NOT REFUTED":
                result[W4] = dict(one="NOT REFUTED", both="NOT REFUTED", method="L1249 entails W4")
            else:
                # Each both-copy verdict is provided by the single exact
                # check and the verified bijection, without a second search.
                jobs.append((f"eye_crib_{law}_{i}", dict(n=83, law=law, crib=row["phrase"],
                             copies=list(copies[row["window"]]), replay=False, eye=True)))
        for start in range(0,len(jobs),8):
            part = jobs[start:start+8]
            if remaining() < 150 + math.ceil(len(part)/2)*EYE_CAP:
                for label,_ in jobs[start:]:
                    item = rows[int(label.rsplit("_",1)[1])]
                    item[law] = dict(one="TIMEOUT", both="TIMEOUT", method="total time limit")
                break
            for label,result in batch(part, job_cap=EYE_CAP):
                status = {"SAT":"NOT REFUTED","UNSAT":"REFUTED","TIMEOUT":"TIMEOUT"}[result["verdict"]]
                item = rows[int(label.rsplit("_",1)[1])]
                item[law] = dict(one=status, both=status, timing=result["timing"])
            save()
    clock("stage3_after", ran=True, totals=save())
