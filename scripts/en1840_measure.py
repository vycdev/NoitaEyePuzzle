"""Rebuild receipt-based Eye cases and evaluate the frozen one-digit statistic."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/editneigh_1840_20261126"
TEMP = OUT / "generated"
CORPUS = "data/derived/messages.json"
CSV = "data/derived/trigrams.csv"
SKELETON = "results/coreskel3_1225_20261109/SKELETON1225.json"
REPAIRS = "results/editcells_1267_20261110/REPAIRED_CONTRACT.json"
WINDOWS = "results/overlap_1251_20261110/WINDOWS.json"
GEOMETRY = "results/eyegeom_1279_20261110/EYE_GEOMETRY.json"
PRIOR_BOOKS = "results/eyelike_1774_20261125/PROTOCOL.json"
LANE2 = "results/errtol_1836_20261126"
LANE2_REV = "e396e8065"
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
LABELS = frozenset(range(83))
A, B, C, REPAIR = "a_strict_s3", "b_fork_pairs", "c_other_s3", "s3_1267_branch"
STAGE_SECONDS = (1500, 1200, 3000, 1200)
SOURCES = (CORPUS, CSV, SKELETON, WINDOWS, REPAIRS, GEOMETRY, "data/README.md",
           "data/derived/source_audit.json", PRIOR_BOOKS)
CODE = ("scripts/en1840_measure.py", "scripts/en1840_pilot.py", "scripts/el1774_model.py",
        "scripts/nj1775_model.py", "scripts/tq1283_common.py", "scripts/wd1259_model.py",
        "scripts/eg1279_generator.py", "scripts/cz1759_packets.py",
        "scripts/cz1760_packets.py", "scripts/cz1759_model.py", "scripts/cz1759_sources.py",
        "scripts/fm1577_common.py", "scripts/ls1748_data.py", "scripts/cr1413_common.py",
        "scripts/jp1746_model.py", "scripts/rr1769_measure.py")


def read(path):
    return json.loads((ROOT / path).read_bytes())


def dump(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def write(path, value):
    temporary = TEMP / f"{path.name}.tmp"
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    temporary.replace(path)


def digest(value):
    return sha256(dump(value)).hexdigest()


def pin(path):
    payload = (ROOT / path).read_bytes()
    return dict(path=str(path), bytes=len(payload), sha256=sha256(payload).hexdigest())


def git(*args):
    return subprocess.check_output(["git", "-c", "pack.threads=1", *args], cwd=ROOT,
                                   timeout=30)


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def stage_start(stage):
    start = read(OUT / "START.json")["awake_anchor"]
    deadline = min(start + 9000, start + 1500 if stage == 0
                   else awake() + STAGE_SECONDS[stage])
    checkpoint(f"stage{stage}_start", deadline)
    return deadline


def checkpoint(event, deadline, **details):
    now = awake()
    start = read(OUT / "START.json")["awake_anchor"]
    row = dict(event=event, utc=datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
               awake_seconds=round(now - start, 3), deadline_awake=deadline,
               remaining_stage_seconds=round(deadline - now, 3),
               **details)
    with (OUT / "CLOCK.jsonl").open("ab") as stream:
        stream.write(dump(row))
    if now >= deadline:
        raise TimeoutError(f"Awake deadline at {event}")
    return row


def digits(label):
    return label // 25, label // 5 % 5, label % 5


def one_step(x, y):
    delta = [abs(a - b) for a, b in zip(digits(x), digits(y), strict=True)]
    return sum(delta) == 1


def neighbour_map():
    # Lane 2 calls any of the four replacements a direction change. This
    # screen uses the narrower numeric one-step subset within that channel.
    broad = {}
    narrow = {}
    for x in LABELS:
        broad[x] = {y for y in LABELS if sum(a != b for a, b in zip(digits(x), digits(y))) == 1}
        narrow[x] = {y for y in broad[x] if one_step(x, y)}
    for graph in (broad, narrow):
        assert graph.keys() == LABELS
        assert all(x != y and y in LABELS and x in graph[y] for x, ys in graph.items() for y in ys)
    by_coordinate = {x: set() for x in LABELS}
    for x in LABELS:
        for index, value in enumerate(digits(x)):
            for replacement in (value - 1, value + 1):
                if 0 <= replacement <= 4:
                    candidate = x + (replacement - value) * 5 ** (2 - index)
                    if candidate in LABELS:
                        by_coordinate[x].add(candidate)
    assert narrow == by_coordinate
    return broad, narrow


def lane2_inputs():
    records = []
    data = {}
    for name in ("PROTOCOL", "GLYPH_NEIGHBOURS"):
        path = f"{LANE2}/{name}.json"
        payload = git("show", f"{LANE2_REV}:{path}")
        assert payload == (ROOT / path).read_bytes()
        records.append(dict(path=path, bytes=len(payload), sha256=sha256(payload).hexdigest()))
        data[name] = json.loads(payload)
    return records, data


def rebuild():
    with (ROOT / CSV).open(newline="") as stream:
        published = list(csv.DictReader(stream))
    records = {(row["message"], int(row["index"])): row for row in published}
    packet = []
    names = []
    headers = []
    total_eyes = 0
    messages = read(CORPUS)["messages"]
    for name, message in sorted(messages.items(), key=lambda item: item[1]["engine_id"]):
        geometrical = []
        for r in range(0, len(message["rows"]), 2):
            upper, lower = message["rows"][r:r + 2]
            for c in range(0, len(upper), 3):
                geometrical.append(((r, c), (r, c + 1), (r + 1, c)))
                if c + 2 < len(upper):
                    geometrical.append(((r + 1, c + 2), (r + 1, c + 1), (r, c + 2)))
        archived = message["trigrams"]
        seen = set()
        row = []
        for index, (geometry, trigram) in enumerate(zip(geometrical, archived, strict=True)):
            assert seen.isdisjoint(geometry)
            seen.update(geometry)
            assert [list(cell) for cell in geometry] == trigram["coordinates"]
            physical_digits = tuple(message["rows"][r][c] for r, c in geometry)
            value = int("".join(map(str, physical_digits)), 5)
            reference = records[name, index]
            assert physical_digits == tuple(trigram["digits"]) == digits(value)
            assert reference["digits_base5"] == "".join(map(str, physical_digits))
            assert trigram["value"] == value == int(reference["value"])
            row.append(value)
        assert row == message["values"]
        assert len(seen) == sum(map(len, message["rows"]))
        total_eyes += len(seen)
        names.append(name)
        headers.append(row[0])
        packet.append(row[1:])
    assert len(records) == len(published) == 1036 and total_eyes == 3108
    assert tuple(map(len, packet)) == LENGTHS and set().union(*map(set, packet)) == LABELS
    assert all(row[0] == 66 for row in packet)
    assert all(x != y for row in packet for x, y in zip(row, row[1:]))
    return packet, names, headers, total_eyes


def s3_windows():
    fixed = read(WINDOWS)
    archive = [fixed["windows"][i] for i in fixed["selections"]["S3"]]
    skeleton = read(SKELETON)["windows"]
    assert archive == [dict(id=w["clause"], i=w["i"], j=w["j"], s=w["start"],
                            t=w["other_start"], n=w["length"]) for w in skeleton]
    assert archive == read(REPAIRS)["selections"]["S3"]["original_windows"]
    assert len(archive) == 18
    return archive


def aligned_runs(windows):
    occupied = defaultdict(dict)
    for window in windows:
        i, j, s, t, n = (window[k] for k in "ijstn")
        for p in range(s, s + n):
            occupied[i, j, t - s].setdefault(p, []).append(window["id"])
    for (i, j, offset), cells in sorted(occupied.items()):
        run = []
        for p, ids in sorted(cells.items()):
            if run and p != run[-1][0][1] + 1:
                yield run
                run = []
            run.append(((i, p), (j, p + offset), sorted(ids)))
        yield run


def bijective(arrows):
    distinct = set(arrows)
    return len({x for x, _ in distinct}) == len(distinct) == len({y for _, y in distinct})


def context(packet, target):
    i, p = target
    return [packet[i][q] for q in (p - 1, p + 1) if 0 <= q < len(packet[i])]


def glyph(packet, target):
    i, p = target
    return packet[i][p]


def scan(packet, runs, holes=frozenset()):
    predictions = defaultdict(list)
    census = Counter(no_repeated_source=0, same_prediction=0, tied_prediction=0,
                     mismatch_rows=0, exact_runs=0, runs=0, offsets=0)
    for run in runs:
        sequence = [(glyph(packet, left), glyph(packet, right)) for left, right, _ in run]
        punctures = {k for k, (left, right, _) in enumerate(run) if left in holes or right in holes}
        census.update(runs=1, offsets=len(run), exact_runs=bijective(sequence))
        for k, (left, right, ids) in enumerate(run):
            if holes and k not in punctures:
                continue
            excluded = punctures | {k}
            remaining = [(q, pair) for q, pair in enumerate(sequence) if q not in excluded]
            consistent = bijective(pair for _, pair in remaining)
            for direction in (0, 1):
                source, target = (left, right) if direction == 0 else (right, left)
                if holes and target not in holes:
                    continue
                supports = [(q, pair[1 - direction]) for q, pair in remaining
                            if pair[direction] == glyph(packet, source)]
                votes = Counter(y for _, y in supports).most_common()
                if not votes:
                    census["no_repeated_source"] += 1
                elif len(votes) > 1 and votes[0][1] == votes[1][1]:
                    census["tied_prediction"] += 1
                else:
                    y = votes[0][0]
                    x = glyph(packet, target)
                    if x == y:
                        census["same_prediction"] += 1
                        continue
                    side_support = {q < k for q, value in supports if value == y}
                    strict = consistent and side_support == {False, True}
                    predictions[target].append(dict(x=x, y=y, source=list(source), windows=ids,
                                                    strict=strict, run_cells=len(run)))
                    census["mismatch_rows"] += 1
    out = []
    disagreements = 0
    for target, rows in sorted(predictions.items()):
        if len({row["y"] for row in rows}) != 1:
            disagreements += 1
            continue
        out.append(dict(target=list(target), x=rows[0]["x"], y=rows[0]["y"],
                        context=context(packet, target), strict=any(row["strict"] for row in rows),
                        witnesses=rows))
    census["multiple_prediction_targets"] = disagreements
    census["distinct_scored_targets"] = len(out)
    return out, dict(census)


def fork_cases(packet):
    cases = []
    for i, j in combinations(range(len(packet)), 2):
        p = next(q for q, (x, y) in enumerate(zip(packet[i], packet[j])) if x != y)
        cases.append(dict(source=[i, p], target=[j, p], x=packet[i][p], y=packet[j][p],
                          context=context(packet, (j, p))))
    return cases


def assemble():
    packet, names, headers, eyes = rebuild()
    windows = s3_windows()
    assert all(bijective((packet[w["i"]][w["s"] + off], packet[w["j"]][w["t"] + off])
                          for off in range(w["n"])) for w in windows)
    runs = list(aligned_runs(windows))
    candidates, census = scan(packet, runs)
    repair = read(REPAIRS)["selections"]["S3"]
    holes = set(map(tuple, repair["best_edit_cells"]))
    branch, branch_census = scan(packet, runs, holes)
    forks = fork_cases(packet)
    geometry = read(GEOMETRY)
    opening_pairs = [[row["source"][0], *row["target"]] for row in forks]
    assert opening_pairs == geometry["opening_pairs"]
    distinct_forks = {(row["target"][1], *sorted((row["x"], row["y"]))) for row in forks}
    frame = dict(lengths=list(LENGTHS), opening_pairs=opening_pairs,
                 opening_tree=geometry["opening_tree"],
                 planted_windows=[[w[k] for k in "isjtn"] for w in windows])
    cases = {A: [row for row in candidates if row["strict"]], B: forks,
             C: [row for row in candidates if not row["strict"]], REPAIR: branch}
    return cases, dict(frame=frame, body_names=names, body_lengths=list(map(len, packet)),
                       physical_eyes=eyes, replayed_trigrams=sum(map(len, packet)) + len(headers),
                       observed_labels=len(LABELS), individual_bijective_windows=len(windows),
                       scan=census, selected_1267_scan=branch_census,
                       selected_1267_strict_targets=sum(row["strict"] for row in branch),
                       distinct_fork_label_pairs=len(distinct_forks),
                       fork_depth_counts=dict(sorted(Counter(row["target"][1] for row in forks).items())))


def allowed(row):
    return LABELS - {row["x"], *row["context"]}


def chance(row, graph):
    choices = allowed(row)
    return len(graph[row["x"]] & choices), len(choices)


def distribution(rates):
    counts = [1]
    denominator = 1
    for hits, alternatives in rates:
        new = [0] * (len(counts) + 1)
        for k, count in enumerate(counts):
            new[k] += count * (alternatives - hits)
            new[k + 1] += count * hits
        counts = new
        denominator *= alternatives
    assert sum(counts) == denominator
    return counts, denominator


def fraction_record(value):
    return dict(decimal=float(value), numerator=value.numerator, denominator=value.denominator)


def grade(rows, graph, include_hits=False):
    rates = [chance(row, graph) for row in rows]
    counts, denominator = distribution(rates)
    hit_rows = [row for row in rows if row["y"] in graph[row["x"]]]
    observed = len(hit_rows)
    tail = Fraction(sum(counts[observed:]), denominator)
    result = dict(cases=len(rows), hits=observed, expected=float(sum(Fraction(a, b) for a, b in rates)),
                  tail=fraction_record(tail), flag=observed >= 3 and tail <= Fraction(1, 100),
                  outside_no_double_null=sum(row["y"] not in allowed(row) for row in rows))
    if include_hits:
        result.update(hit_cells=[
            dict(target=row["target"], x=row["x"], y=row["y"],
                 digit=next(i for i, (x, y) in enumerate(zip(digits(row["x"]), digits(row["y"])), 1)
                            if x != y))
            for row in hit_rows])
    return result


def exact_controls():
    tests = 0
    for n in range(5):
        for rates in product(((0, 2), (1, 2), (1, 3), (3, 3)), repeat=n):
            expected = [0] * (n + 1)
            for draw in product(*(range(b) for _, b in rates)):
                expected[sum(value < a for value, (a, _) in zip(draw, rates, strict=True))] += 1
            counts, denominator = distribution(rates)
            assert counts == expected and denominator == sum(expected)
            tests += 1
    packet = [[1, 2, 1], [7, 5, 7]]
    run = [[((0, p), (1, p), [0]) for p in range(3)]]
    assert not scan(packet, run)[0]
    packet = [[1, 1, 1], [7, 5, 7]]
    rows, _ = scan(packet, run)
    assert len(rows) == 1 and rows[0]["strict"] and rows[0]["y"] == 7
    return tests


def stage0():
    deadline = stage_start(0)
    sources, pinned = lane2_inputs()
    broad, narrow = neighbour_map()
    archived = pinned["GLYPH_NEIGHBOURS"]
    assert "one of its four other values" in archived["rule"]
    assert {row["label"] for row in archived["labels"]} == LABELS
    assert all(tuple(row["digits"]) == digits(row["label"]) and
               row["undetectable"] == len(broad[row["label"]]) and
               row["detectable"] + row["undetectable"] == 12 for row in archived["labels"])
    assert sum(map(len, broad.values())) == archived["total_inside"]
    assert pinned["PROTOCOL"]["scope"].startswith("Synthetic")
    cases, audit = assemble()
    counts = {name: len(rows) for name, rows in cases.items()}
    receipt = dict(**audit, case_counts=counts, sealed_case_sha256=digest(cases),
                   pinned_lane2=sources, inputs=[pin(path) for path in SOURCES],
                   broad_edges_directed=sum(map(len, broad.values())),
                   one_step_edges_directed=sum(map(len, narrow.values())),
                   exact_ledger_repeat=False,
                   ledger_predecessors=["P3 opening sibling labels: any changed digit, 11 distinct "
                                        "label pairs, packet-wide permutation.",
                                        "1743: per-digit copy-map arrows and gap-return neighbours.",
                                        "1824: copy and fork positions relative to row seams."])
    write(TEMP / "CASES.json", cases)
    write(OUT / "STAGE0.json", receipt)
    checkpoint("stage0_complete", deadline, case_counts=counts)
    print(json.dumps(counts, sort_keys=True))


def freeze():
    deadline = stage_start(1)
    stage0_receipt = read(OUT / "STAGE0.json")
    cases = read(TEMP / "CASES.json")
    assert digest(cases) == stage0_receipt["sealed_case_sha256"]
    _, graph = neighbour_map()
    rates = {name: [chance(row, graph) for row in rows] for name, rows in cases.items()}
    assert all(0 <= a <= b and b >= 80 for rows in rates.values() for a, b in rows)
    old_books = read(PRIOR_BOOKS)["books"]
    programs = [pin(path) for path in CODE]
    protocol = dict(
        step=1840, version=1, workers=1, status="FROZEN_BEFORE_PRACTICE_AND_EYE_SCORES",
        stage0=pin(OUT.relative_to(ROOT) / "STAGE0.json"), code=programs,
        graph="Numeric nonwrapping +/-1 in exactly one archived base-5 digit, inside 0..82. "
              "Validate lane 2's broader any-other-value graph and use its one-step subset.",
        graph_sha256=digest({x: sorted(ys) for x, ys in graph.items()}),
        case_rates_sha256=digest(rates), case_sha256=digest(cases),
        case_counts=stage0_receipt["case_counts"], frame=stage0_receipt["frame"],
        case_rule=dict(
            a="The whole remaining merged span is a partial bijection after omission of the "
              "single aligned cell, and the same directional prediction has pre- and post-cell support.",
            b="Every unordered pair of bodies at its first difference; x from lower body ID, "
              "redraw y in the higher body context.",
            c="All remaining predictable mismatches in the merged S3 spans. Omit the queried cell, "
              "use the unique most frequent same-source glyph mapping in each direction. "
              "Count each physical target once when its predictions agree. Tied or absent mapping "
              "does not supply a defined y.",
            repair="Separate selected S3 branch from step 1267; omit all incident offsets of the "
                   "two selected cells from prediction and score only those targets with a unique y. "
                   "U belongs to a separate source hypothesis and is outside this S3 test."),
        null="Hold x fixed. Draw y independently and uniformly from 0..82 excluding x and the "
             "immediate neighbours of the target cell. Probability is legal neighbours of x "
             "over total legal alternatives. Exact Poisson-binomial integer convolution. "
             "Log recorded predictions outside the no-double support separately. The reference "
             "does not model correlations from copy alignments, shared labels or sibling forks.",
        statistic="Inclusive upper-tail probability of the total number of exact one-step hits, "
                  "with individual p <= 0.01 and at least 3 hits. Forks and loose copy set are "
                  "diagnostics. A loose-set or branch flag cannot substitute for set a.",
        pilot=dict(
            books={name: {key: spec[key] for key in ("id", "title", "raw", "source_pin",
                                                    "normalized_sha256")}
                   for name, spec in old_books.items()},
            source_1774="5002df50e", source_1775="e0a7eebed",
            builder="1774 Practice.source and conditioned L1249/W4 rows; 1775 non-adjacent "
                    "reader bank. Five fresh keys per law and language; two public books alternate. "
                    "Use the committed S3 windows and opening tree.",
            matched_n="Plant the same counts as the S3 cases, using distinct nonadjacent "
                      "synthetic copy cells beyond the opening. Select a and branch subsets of "
                      "the matching size, without digit information. Evaluate known source edits "
                      "with a read at the same live deck state and original copied letter as y. "
                      "This gives the score the benefit of known alignment and predicted labels.",
            contamination="Ten base decks per language. Pair m=0 and m=4 variants per base "
                          "for the power rule (half contaminated), plus m=2 diagnostic companions. "
                          "All m=0 candidate cells change to real different letters. In m=2 or m=4, "
                          "restore that many randomly selected letters, replay the deck and "
                          "change those emitted glyphs by one legal numeric step. If a selected "
                          "cell has no legal neighbour, that packet fails its contamination arm.",
            seed="Unsigned first 64 bits of SHA256('EDITNEIGH1840/' + label), big endian.",
            success="In each language set a must flag at least 8/10 m=4 packets, with at most "
                    "1/10 m=0 flags. Show the same rates for c and the separate 1267 branch, and "
                    "clean controls for the 36 forks. No alternate analysis overrides the stop.",
        ),
        exact_convolution_oracles=exact_controls(),
    )
    write(TEMP / "RATES.json", rates)
    write(OUT / "PROTOCOL.json", protocol)
    checkpoint("stage1_frozen_local", deadline)
    print("Frozen protocol ready to commit and push. No Eye neighbour counts were opened.")


def confirm_freeze(revision):
    assert git("show", f"{revision}:{OUT.relative_to(ROOT)}/PROTOCOL.json") == (
        OUT / "PROTOCOL.json").read_bytes()
    subprocess.run(["git", "merge-base", "--is-ancestor", revision, "origin/main"],
                   cwd=ROOT, timeout=30, check=True)
    protocol = read(OUT / "PROTOCOL.json")
    assert all(pin(record["path"]) == record for record in [protocol["stage0"], *protocol["code"]])


def pushed(revision):
    confirm_freeze(revision)
    clock_rows = [json.loads(line) for line in (OUT / "CLOCK.jsonl").read_text().splitlines()]
    started = next(row for row in reversed(clock_rows) if row["event"] == "stage1_start")
    checkpoint("stage1_pushed", started["deadline_awake"], freeze_revision=revision)


def eye(revision):
    pilot = read(OUT / "PILOT.json")
    if not pilot["advance"]:
        raise SystemExit("Frozen pilot failed. Eye scores remain sealed.")
    deadline = stage_start(3)
    confirm_freeze(revision)
    cases, _ = assemble()
    protocol = read(OUT / "PROTOCOL.json")
    _, graph = neighbour_map()
    assert digest(cases) == protocol["case_sha256"]
    rates = {name: [chance(row, graph) for row in rows] for name, rows in cases.items()}
    assert digest(rates) == protocol["case_rates_sha256"]
    scores = {name: grade(rows, graph, include_hits=name == A) for name, rows in cases.items()}
    write(OUT / "EYE.json", dict(scores=scores,
                                  candidate_erasures=scores[A]["hit_cells"] if scores[A]["flag"] else [],
                                  naming_conflict=scores[B]["flag"]))
    checkpoint("stage3_complete", deadline)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stage0", "freeze", "pushed", "eye"))
    parser.add_argument("--freeze-revision")
    args = parser.parse_args()
    if args.stage == "stage0":
        stage0()
    elif args.stage == "freeze":
        freeze()
    elif args.stage == "pushed":
        pushed(args.freeze_revision)
    else:
        eye(args.freeze_revision)


if __name__ == "__main__":
    main()
