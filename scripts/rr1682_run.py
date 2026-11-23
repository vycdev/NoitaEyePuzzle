"""Run the matched English practice-prefix experiment under measured awake limits."""

from collections import Counter
from datetime import datetime, timezone
from hashlib import file_digest
import json
import os
from pathlib import Path
from random import Random
import resource
import shutil
import signal
import subprocess
import sys
from time import process_time, sleep

from fm1577_common import GIB, LENGTHS, ROOT, awake, encrypt, read, replay, utc, write
from se1669_run import SITES, cuts
from wd1579_run import resident

WORK = ROOT / "generated/rarerows29_1682"
OUT = ROOT / "results/rarerows29_1682_20261123"
LANE = ROOT.with_name("NoitaEyePuzzle-lane3")
R76 = ROOT / "results/rung800_1676_20261123"
R78 = ROOT / "results/rung800b_1678_20261123"
R60 = ROOT / "results/fallback770_1660_20261123"
FLOOR, RSS, RESERVE = 6 * GIB, 5 * GIB, 180
LABELS = ("en0", "en1", "fi0", "fi1")
LIMIT = 900
WORKS = (15177, 16604, 53032, 8203, 36958, 10548, 1043, 1136)
URLS = ("https://www.gutenberg.org/cache/epub/{id}/pg{id}.txt",
        "https://gutenberg.pglaf.org/cache/epub/{id}/pg{id}.txt",
        "https://ftp.gwdg.de/pub/misc/gutenberg/{directory}{id}/{id}-0.txt")
SEEDS = (16820129, 16820229, 16820329, 16820429)
SHUFFLE_SEED = 16821229
START = read(OUT / "START.json")
STOP = START["start_awake"] + START["hard_awake_seconds"]
BASE_CPU = process_time()


def pin(path):
    path = Path(path)
    with path.open("rb") as stream:
        digest = file_digest(stream, "sha256").hexdigest()
    return dict(path=str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
                bytes=path.stat().st_size, sha256=digest)


def checked(spec, base=ROOT):
    path = base / spec["path"]
    actual = pin(path)
    assert all(actual[k] == spec[k] for k in ("bytes", "sha256")), path
    return path


def checkpoint(name, **fields):
    now = awake()
    record = dict(utc=utc(), elapsed_awake_seconds=now - START["start_awake"],
                  remaining_awake_seconds=STOP - now, **fields)
    write(OUT / f"{name}.json", record)
    print(name, record.get("status"), round(record["elapsed_awake_seconds"], 2), flush=True)
    return record


def before(name, **fields):
    if awake() >= STOP - RESERVE:
        raise TimeoutError(f"Closeout reserve reached before {name}")
    return checkpoint(f"{name}_START", status="RUNNING", free_disk_bytes=shutil.disk_usage(WORK).free, **fields)


def frequencies(crib):
    return Counter(x for body in crib for x in body if x is not None)


def letter(x):
    return chr(ord("a") + x) if x < 26 else "space"


def stats(crib):
    counts = frequencies(crib)
    rare = {letter(x): counts[x] for x in sorted(counts) if counts[x] <= 3}
    common = max((x for x in counts if x < 26), key=lambda x: (counts[x], -x))
    return dict(supplied_letters=counts.total(), distinct=len(counts), rare=rare,
                rare_uses=sum(rare.values()), most_common_letter=letter(common),
                most_common_letter_uses=counts[common], space_uses=counts[26])


def opened_rows():
    for step, directory, names, stem in (
        (1676, R76, LABELS, "dev-"),
        (1678, R78, LABELS, ""),
        (1678, R78, LABELS, "probe780-"),
    ):
        for name in names:
            receipt = directory / f"PREFIX_{stem}{name}.json"
            raw = read(receipt)
            crop = checked(raw["cropped"], LANE)
            yield dict(step=step, label=stem + name, language=name[:2],
                       seconds=raw["first_verified_awake_seconds"], receipt=pin(receipt),
                       crop=raw["cropped"], **stats(read(crop)["crib"]))
    receipt = R60 / "PREFIX_A-trial-en0.json"
    spec = read(R60 / "BENCH_PROTOCOL.json")["inputs"]["trial-en0"]["crop"]
    yield dict(step=1660, label="trial-en0", language="en",
               seconds=read(receipt)["first_verified_prefix_seconds"], receipt=pin(receipt),
               crop=spec, **stats(read(checked(spec, LANE))["crib"]))


def freeze():
    before("STAGE0")
    rows = list(opened_rows())
    assert awake() < START["start_awake"] + 1500
    checkpoint("STAGE0", status="DISTINCT", rows=rows, previous_work={
        "1575": "True frequent and rare rows supplied as an oracle on 43 cards, no rare-first partition.",
        "1622": "Defers rare rows then restores failed clauses, no branching on those rows.",
        "1651/1654": "Support-indicator split and recursive splits from four most used rows.",
        "1385/1395/1397": "Frequency order in L1249, no rare-first W4 support split.",
        "1354": "Receipt comparison only, with an opposite-direction rare-row association.",
        "research_map": "Step 1651 support split is linked. No rare-first W4 split found."})
    reservations = read(R78 / "FREEZE.json")["reservations"] + [
        pin(R78 / "SOURCES.json"), pin(R78 / "FREEZE.json"),
        pin(ROOT / "results/freshgate770b_1609_20261122/SOURCES.json"),
        pin(ROOT / "results/sealed37_1668_20261123/SOURCES.json"),
    ]
    checkpoint("FREEZE", status="FROZEN", step=1682,
        hypothesis="English uses more distinct letters. Rows used one to three times supply too few constraints. Removing these rows should at least halve time on three of four fresh plants, and rare-first support cubes should help.",
        alternative="English common letters have fewer sightings. Moving a matched number of mid-frequency occurrences to the most common A–Z letter may help.",
        source_candidates=WORKS, urls=URLS, source_reservations=reservations, seeds=SEEDS,
        seed_order="First four distinct English works that clear the frozen source audit, in catalogue order.",
        framing=dict(cards=29, law="W4", sites=SITES, body_lengths=LENGTHS, cuts=cuts(800)),
        build=("Nine seeded windows, one from each equal source stratum. Count the 800 supplied symbols. B edits all 1–3-use symbols in those cuts to the most common A–Z letter. C edits the same number of positions to the same letter, choosing cyclically across the middle third of other A–Z letters used at least four times, ordered by frequency and letter, in a seeded shuffle of each row's positions. Preserve at least four of each C row. Suffixes stay the same. Draw one fresh reset and W4 move key per trio conditioned on repeat-free output in the union of the three texts."),
        stock="Step 1652/1619 stock W4 prefix, no boundary glyphs, independently verified inclusive time, 900 awake seconds per child.",
        stage1_order=s1_jobs(),
        stage1_pass=("F-rare only if B at least 2x faster on at least 3/4 and C under 1.5x faster on at least 3/4. F-flat only if C at least 2x faster in 3/4 and B is positively established as under 2x faster in at least 2/4. Both or neither, or an unresolved condition, stop. Right-censored A may certify a speedup lower bound. RSS and process errors never count as time censoring."),
        rare="Step 1651 one-level stationary-first support split, up to ten eligible two-polarity indicators from used letters in ascending frequency, letter ID then site. At most three per letter. No true rows used.",
        flat="Step 1654 depth-two variant of 1651, root and eligible stalled children search all sites of the four most frequent used rows, up to ten per partition and three per letter, with unchanged ranking and 60-second stall trigger. No depth beyond two levels.",
        conflict_budgets=[8, 32, 128, 512, 2048], stage2_cap=900,
        stage2_cases=["four Stage 1 A plants", "1676 en0/en1 and fi0/fi1 at 780 via 1678 crop", "1660 EN0 at 770", "pair 0 A prefix shuffle"],
        shuffle="Seeded within-body supplied-ciphertext shuffle preserving multisets, opening glyph and repeat-free strings. Both arms must prove no prefix key. Tiny shuffles also preserve these properties.",
        shuffle_seed=SHUFFLE_SEED,
        stage2_pass=("All 6 complete projected key sets equal literal and stock. Require all 9 F plant witnesses, all returned keys independently replay 9 crops, and both shuffle arms UNSAT. Median F English <= 0.5 stock and every F/stock <= 1.5 including Finnish. Stock caps charged at 900 as conservative lower bounds. Early resource stops disqualify speed claims. Re-run stock on all cases."),
        stage3="F-rare only after Stage 2 passes and >=3600 awake seconds remain. Opened pilot-en only. 1665 partition with 1674 move-only failed-replay clauses, support candidates ranked by low used count, letter and site with at most three per row. 2400 awake seconds. Correct all 67 hidden letters and replay all nine full messages.",
        software=[pin(ROOT / "scripts" / name) for name in (
            "rr1682_run.py", "rr1682_worker.py", "rr1682_pilot.py", "br1619_prefix.py", "sr1652_prefix.py",
            "ls1649_prefix.py", "ls1649_checks.py", "cu1651_worker.py", "cb1654_worker.py",
            "sp1665_search.py", "sn1674_worker.py")])
    assert awake() < START["start_awake"] + 1500


def assert_frozen():
    spec = OUT / "FREEZE.json"
    historical = subprocess.check_output(["git", "show", "HEAD:" + str(spec.relative_to(ROOT))], cwd=ROOT)
    assert spec.read_bytes() == historical
    for path in read(spec)["software"]:
        checked(path)


def worker_env():
    env = os.environ.copy()
    for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS",
                 "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
        env[name] = "1"
    for name in ("TMPDIR", "TMP", "TEMP"):
        env[name] = str(WORK / "tmp")
    return env | dict(PYTHONDONTWRITEBYTECODE="1", XDG_CACHE_HOME=str(WORK / "cache"),
                      MallocSpaceEfficient="1")


def append_child(row):
    with (OUT / "CHILDREN.jsonl").open("a") as stream:
        stream.write(json.dumps(row) + "\n")
    print(row["tag"], row["status"], round(row["awake_seconds"], 2), flush=True)


def run_children(jobs, concurrency=2):
    """Collect only this controller's workers, with deadlines and RSS enforced by the parent."""
    jobs, active, records = list(jobs), {}, {}
    try:
        while jobs or active:
            while jobs and len(active) < concurrency:
                tag, cap, command, output, script = jobs.pop(0)
                now, free = awake(), shutil.disk_usage(WORK).free
                deadline = min(STOP - RESERVE, now + cap)
                log = WORK / "logs" / f"{tag}.log"
                row = dict(tag=tag, started_utc=utc(), free_disk_bytes=free, requested_cap=cap,
                           effective_cap=deadline-now, peak_rss_bytes=0)
                if free < FLOOR or deadline <= now:
                    row.update(status="DISK_FLOOR" if free < FLOOR else "GLOBAL_CAP",
                               launched=False, awake_seconds=0, cpu_seconds=0)
                    append_child(row)
                    records[tag] = row
                    continue
                with log.open("x") as stream:
                    proc = subprocess.Popen(list(map(str, command(now, deadline))), cwd=ROOT,
                                            env=worker_env(), stdout=stream, stderr=subprocess.STDOUT)
                active[tag] = (proc, now, deadline, row, output, script)
                print(tag, "START", flush=True)
            if active:
                sleep(.2)
            for tag, (proc, began, stop, row, output, script) in list(active.items()):
                pid, state, usage = os.wait4(proc.pid, os.WNOHANG)
                watchdog = None
                if not pid:
                    row["peak_rss_bytes"] = max(row["peak_rss_bytes"], resident(proc.pid))
                    if row["peak_rss_bytes"] >= RSS or awake() >= stop:
                        watchdog = "MEMORY_CAP" if row["peak_rss_bytes"] >= RSS else "TIME_CAP"
                        proc.kill()
                        _, state, usage = os.wait4(proc.pid, 0)
                    else:
                        continue
                proc.returncode = os.waitstatus_to_exitcode(state)
                del active[tag]
                peak = max(usage.ru_maxrss, row["peak_rss_bytes"])
                raw = read(output) if output is not None and output.exists() else {}
                status = "MEMORY_CAP" if peak >= RSS else watchdog
                status = status or ("ERROR" if proc.returncode else
                                    raw.get("status", "ERROR") if script else "EXIT")
                if status == "RUNNING":
                    status = "TIME_CAP" if awake() >= stop - 2 else "ERROR"
                metrics = {k: raw[k] for k in ("sat", "root", "open", "refuted", "solved", "depth",
                            "partition_depths", "split_variables", "root_open", "root_count",
                            "leaf_open", "prefix_models", "stage", "elapsed") if k in raw}
                row.update(status=status, launched=True, reaped=True, exit=proc.returncode,
                           peak_rss_bytes=peak, awake_seconds=awake()-began,
                           cpu_seconds=usage.ru_utime+usage.ru_stime,
                           seconds=raw.get("first_verified_awake_seconds"), metrics=metrics,
                           output=pin(output) if output is not None and output.exists() else None)
                if status == "ERROR":
                    row["error_tail"] = (WORK / "logs" / f"{tag}.log").read_text()[-1500:]
                append_child(row)
                records[tag] = row
    finally:
        for proc, *_ in active.values():
            proc.kill()
            _, state, _ = os.wait4(proc.pid, 0)
            proc.returncode = os.waitstatus_to_exitcode(state)
    return records


def s1_jobs():
    return [f"p{i}-{arm}" for i, arms in enumerate(("ABC", "BCA", "CAB", "ACB")) for arm in arms]


def get_sources(frozen):
    from lf1672_sources import SourceIdentity
    from sr1652_inputs import parse_text

    prior, selected, attempts = SourceIdentity(), [], []
    for path in frozen["source_reservations"]:
        prior.record(read(checked(path)))
    for work in frozen["source_candidates"]:
        if work in prior.works:
            attempts.append(dict(work=work, status="reserved"))
            continue
        path = WORK / "sources" / f"pg{work}.txt"
        catalog = f"https://www.gutenberg.org/ebooks/{work}"
        digits = "/".join(str(work)[:-1])
        for index, template in enumerate(frozen["urls"]):
            url = template.format(id=work, directory=digits + "/" if digits else "")
            tag = f"source-{work}-{index}"
            command = ["curl", "-fsSL", "--max-time", "20", "--max-filesize", "5000000", url, "-o", path]
            run = run_children([(tag, 23, lambda *_: command, None, False)], 1)[tag]
            if run["status"] != "EXIT":
                continue
            parsed = parse_text(work, "en", path, catalog, url)
            if parsed is None:
                continue
            text, meta = parsed
            if len(text) >= 12000 and not prior.overlap(work, meta):
                selected.append(parsed)
                prior.record(meta)
                attempts.append(dict(work=work, status="selected", meta=meta))
                break
            attempts.append(dict(work=work, status="short or reserved alias"))
            break
        if len(selected) == 4:
            break
    write(OUT / "SOURCES.json", dict(attempts=attempts))
    if len(selected) != 4:
        raise RuntimeError(f"Could retrieve only {len(selected)} non-overlapping public works")
    return selected


def build_trio(corpus, seed):
    from ore1638_run import plant_key

    rng = Random(seed)
    offsets = [rng.randrange(len(corpus)*b//9, len(corpus)*(b+1)//9 - length)
               for b, length in enumerate(LENGTHS)]
    a = [list(corpus[at:at + length]) for at, length in zip(offsets, LENGTHS, strict=True)]
    supplied = [line[:cut] for line, cut in zip(a, cuts(800), strict=True)]
    assert frequencies(supplied)[26] > 3
    counts = frequencies(supplied)
    most = min((x for x in counts if x < 26), key=lambda x: (-counts[x], x))
    rare = {x for x, count in counts.items() if 1 <= count <= 3}
    common = sorted((x for x in counts if x < 26 and x != most and counts[x] >= 4),
                    key=lambda x: (counts[x], x))
    middle = common[len(common)//3:(2*len(common)+2)//3]
    targets = {x: [] for x in middle}
    rare_positions = []
    for body, line in enumerate(supplied):
        for offset, x in enumerate(line):
            if x in rare:
                rare_positions.append((body, offset))
            if x in targets:
                targets[x].append((body, offset))
    assert rare_positions and middle
    for positions in targets.values():
        rng.shuffle(positions)
        del positions[len(positions)-4:]
    matched = []
    for i in range(max(map(len, targets.values()))):
        matched.extend(positions[i] for positions in targets.values() if len(positions) > i)
        if len(matched) >= len(rare_positions):
            break
    assert len(matched) >= len(rare_positions)
    chosen = matched[:len(rare_positions)]

    def edited(positions):
        text = [line[:] for line in a]
        for body, offset in positions:
            text[body][offset] = most
        return text

    b, c = edited(rare_positions), edited(chosen)
    key = plant_key(a + b + c, SITES, rng, min(STOP-RESERVE, awake()+60))
    return (a, b, c), dict(q=key["q"], T=key["T"]), dict(
        source_windows=offsets, most_common_letter=letter(most), mid_letters=list(map(letter, middle)),
        edits_each=len(chosen), positions={"B": rare_positions, "C": chosen})


def make_packets():
    from br1619_prefix import independent_positions
    from cf1583_worker import prefix_packet

    frozen = read(OUT / "FREEZE.json")
    panel, trios = {}, {}
    for i, ((text, meta), seed) in enumerate(zip(get_sources(frozen), SEEDS, strict=True)):
        variants, key, edits = build_trio(text, seed)
        trios[f"p{i}"] = dict(source=meta, seed=seed, **edits)
        for arm, plain in zip("ABC", variants, strict=True):
            label = f"p{i}-{arm}"
            truth = key | dict(plaintext=plain, sites=SITES)
            packet = dict(n=29, a=27, sites=SITES, names=[], moves=[], lm="-", source_model="-",
                          crib=[line[:cut] + [None]*(len(line)-cut)
                                for line, cut in zip(plain, cuts(800), strict=True)],
                          ciphertext=encrypt(plain, key["q"], key["T"], SITES))
            assert all(x != y for line in packet["ciphertext"] for x, y in zip(line, line[1:]))
            assert replay(packet, truth, "W4") == 9
            assert independent_positions(packet, truth)["messages"] == 9
            crop = prefix_packet(packet)
            paths = dict(packet=WORK / "packets" / f"{label}.json",
                         crop=WORK / "packets" / f"{label}-crop.json",
                         key=WORK / "keys" / f"{label}.answer.json")
            for name, value in zip(paths, (packet, crop, truth), strict=True):
                write(paths[name], value)
            panel[label] = {name: pin(path) for name, path in paths.items()} | stats(crop["crib"])
            panel[label]["known_key_replays"] = 9
    checkpoint("INPUTS", status="ROUND_TRIP_PASS", cases=panel, trios=trios)


def solver_job(tag, mode, packet=None, cap=LIMIT):
    output = WORK / "outputs" / (tag + ".json")
    def command(start, stop):
        return [sys.executable, "-B", "scripts/rr1682_worker.py", mode, output, start, stop,
                str(packet) if packet else "-"]
    return tag, cap, command, output, True


def grade_run(run, packet_path):
    from br1619_prefix import independent_positions

    if run["status"] == "SAT":
        raw = read(checked(run["output"]))
        assert 0 < run["seconds"] <= run["effective_cap"]
        key = raw["certificate"]
        packet = read(packet_path)
        count = replay(packet, key, "W4")
        assert count == independent_positions(packet, key)["messages"] == 9
        path = WORK / "keys" / f"{run['tag']}.found.json"
        write(path, key)
        run.update(replayed=count, found_key=pin(path))
    return run


def compare(a, b, threshold, at_least):
    # A cap is a lower bound on elapsed time to a certificate, including learning.
    def interval(row):
        if row["status"] == "SAT":
            return (row["seconds"],) * 2
        if row["status"] == "TIME_CAP" and row["effective_cap"] >= LIMIT-.01:
            return LIMIT, float("inf")
        return 0, float("inf")
    lo_a, hi_a = interval(a)
    lo_b, hi_b = interval(b)
    if at_least:
        return hi_b < float("inf") and lo_a >= threshold*hi_b
    return hi_a < float("inf") and hi_a < threshold*lo_b


def stage1():
    assert_frozen()
    before("STAGE1")
    if not (OUT / "INPUTS.json").exists():
        make_packets()
    inputs = read(OUT / "INPUTS.json")["cases"]
    paths = {label: checked(row["crop"]) for label, row in inputs.items()}
    runs = run_children([solver_job(label, "stock", paths[label]) for label in s1_jobs()])
    for label, row in runs.items():
        grade_run(row, paths[label])
    pairs = [{arm: runs[f"p{i}-{arm}"] for arm in "ABC"} for i in range(4)]
    b2 = sum(compare(p["A"], p["B"], 2, True) for p in pairs)
    c2 = sum(compare(p["A"], p["C"], 2, True) for p in pairs)
    c15 = sum(compare(p["A"], p["C"], 1.5, False) for p in pairs)
    b_under2 = sum(compare(p["A"], p["B"], 2, False) for p in pairs)
    complete = all(row["status"] in ("SAT", "TIME_CAP") for row in runs.values())
    arm = ("rare" if complete and b2 >= 3 and c15 >= 3 else
           "flat" if complete and c2 >= 3 and b_under2 >= 2 else None)
    checkpoint("STAGE1", status="ADVANCE" if arm else "STOP", chosen=arm, B_at_least_2=b2,
               C_at_least_2=c2, C_under_1_5=c15, B_under_2=b_under2, pairs=pairs,
               controller_cpu_seconds=process_time()-BASE_CPU)


def stage2_inputs():
    paths = {}
    inputs = read(OUT / "INPUTS.json")["cases"]
    for i in range(4):
        name = f"p{i}-A"
        paths[name] = checked(inputs[name]["crop"])
    for name in LABELS:
        raw = read(R78 / f"PREFIX_probe780-{name}.json")
        existing = checked(raw["cropped"], LANE)
        assert tuple(map(len, read(existing)["crib"])) == cuts(780)
        path = WORK / "packets" / f"1676-{name}-780-crop.json"
        shutil.copyfile(existing, path)
        paths[f"1676-{name}-780"] = path
    source = checked(read(R60 / "BENCH_PROTOCOL.json")["inputs"]["trial-en0"]["crop"], LANE)
    cap770 = WORK / "packets" / "1660-en0-770-crop.json"
    shutil.copyfile(source, cap770)
    paths["1660-en0-770"] = cap770

    packet = read(paths["p0-A"])
    rng = Random(SHUFFLE_SEED)
    cipher = []
    for line in packet["ciphertext"]:
        rest = line[1:]
        for _ in range(100000):
            rng.shuffle(rest)
            candidate = line[:1] + rest
            if candidate != line and all(x != y for x, y in zip(candidate, candidate[1:])):
                break
        else:
            raise ValueError("Repeat-free practice prefix shuffle generation cap")
        cipher.append(candidate)
    shuffle = WORK / "packets" / "p0-A-shuffle-crop.json"
    write(shuffle, packet | dict(ciphertext=cipher))
    paths["p0-A-shuffle"] = shuffle
    checkpoint("STAGE2_INPUTS", status="PINNED", crops={tag: pin(p) for tag, p in paths.items()})
    return paths


def stage2(arm):
    from statistics import median

    before("STAGE2", arm=arm)
    exact = run_children([solver_job("exact", f"exact-{arm}", cap=120)], 1)["exact"]
    exactness = read(checked(exact["output"])) if exact.get("output") else {}
    checkpoint("EXACT", status=exact["status"], worker=exact, exactness=exactness)
    if exact["status"] != "PASS":
        return checkpoint("STAGE2", status="STOP_EXACTNESS", arm=arm, attempted=0)
    paths = stage2_inputs()
    jobs = [solver_job(f"s2-{label}-{mode}", mode, path)
            for label, path in paths.items() for mode in ("stock", arm)]
    runs = run_children(jobs)
    pairs = {}
    for label, path in paths.items():
        pairs[label] = {mode: grade_run(runs[f"s2-{label}-{mode}"], path) for mode in ("stock", arm)}
    plant_labels = [label for label in pairs if not label.endswith("-shuffle")]
    english = [label for label in plant_labels if "-fi" not in label]

    def stock_lower(row):
        if row["status"] == "SAT":
            return row["seconds"]
        if row["status"] == "TIME_CAP" and row["effective_cap"] >= LIMIT - .01:
            return LIMIT
        return None

    lower = {label: stock_lower(pairs[label]["stock"]) for label in plant_labels}
    fixes = {label: pairs[label][arm]["seconds"] if pairs[label][arm]["status"] == "SAT" else None
             for label in plant_labels}
    stock_median = median(lower[label] for label in english) if all(lower[l] for l in english) else None
    fix_median = median(fixes[label] for label in english) if all(fixes[l] for l in english) else None
    ratios = {label: fixes[label]/lower[label] if fixes[label] and lower[label] else None
              for label in plant_labels}
    shuffle = pairs["p0-A-shuffle"]
    passed = (stock_median is not None and fix_median is not None and fix_median <= .5*stock_median
              and all(ratio is not None and ratio <= 1.5 for ratio in ratios.values())
              and all(run["status"] == "UNSAT" for run in shuffle.values()))
    return checkpoint("STAGE2", status="PASS" if passed else "STOP", arm=arm,
                      exact_cases=len(exactness["cases"]), stock_english_median_lower_bound=stock_median,
                      fix_english_median=fix_median, ratios_upper_bound=ratios, pairs=pairs,
                      controller_cpu_seconds=process_time()-BASE_CPU)


def stage3():
    import rr1682_pilot as pilot
    from nj1606_common import replay as replay37

    before("STAGE3")
    manifest = read(ROOT / "results/sealed37_1668_20261123/PACKETS.json")
    entry = manifest["inputs"]["pilot-en-960"]
    for name, path in (("packet", pilot.PACKET), ("root", pilot.ROOT_PACKET)):
        assert checked(entry[name]) == path
    assert checked(manifest["dependencies"]["bridge"]) == pilot.BRIDGE
    target = WORK / "outputs" / "s3-pilot-en.json"
    clauses = WORK / "tmp" / "s3-pilot-clauses.jsonl"

    def command(start, stop):
        return [sys.executable, "-B", "scripts/rr1682_pilot.py", target, clauses, start, stop-start, os.getpid()]

    job = run_children([("s3-pilot-en", 2400, command, target, True)], 1)["s3-pilot-en"]
    raw = read(target) if target.exists() else {}
    cert = (raw.get("certificate") or {}).get("witness")
    grade = None
    if cert:
        packet = read(pilot.PACKET)
        answer = read(checked(manifest["answers"]["pilot-en"]))
        messages = replay37(packet, cert, "L1249")
        hidden = [(a, b) for xs, ys, zs in zip(cert["plaintext"], answer["plaintext"], packet["crib"], strict=True)
                  for a, b, c in zip(xs, ys, zs, strict=True) if c is None]
        assert len(hidden) == 67
        grade = dict(messages=messages, hidden_correct=sum(a == b for a, b in hidden))
        write(WORK / "keys" / "s3-pilot-en-found.json", cert)
    checkpoint("STAGE3", status=job["status"], worker=job, grade=grade,
               pieces={k: raw.get(k) for k in ("root_closed", "root_total", "root_open",
                                               "leaf_closed", "leaf_open", "prefix_models")})


def remaining_stages():
    stage1()
    arm = read(OUT / "STAGE1.json")["chosen"]
    if not arm:
        checkpoint("STAGE2", status="SKIPPED_STAGE1")
        checkpoint("STAGE3", status="SKIPPED_STAGE1")
        return
    second = stage2(arm)
    if second["status"] == "PASS" and arm == "rare" and STOP - awake() >= 3600:
        stage3()
    else:
        reason = "FIX_GATE" if second["status"] != "PASS" else "FLAT_ARM" if arm == "flat" else "TIME_LEFT"
        checkpoint("STAGE3", status=f"SKIPPED_{reason}")


if __name__ == "__main__":
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))

    def terminate(signum, _frame):
        raise SystemExit(128 + signum)

    for signum in (signal.SIGINT, signal.SIGTERM):
        signal.signal(signum, terminate)
    {"freeze": freeze, "run": remaining_stages}[sys.argv[1]]()
