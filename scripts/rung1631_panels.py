"""Build controlled legal candidate pools, then grade their sealed decisions."""

from collections import Counter
from hashlib import sha256
import math
from pathlib import Path
from random import Random
import re
import struct
import unicodedata

from fm1577_common import LENGTHS, awake, decrypt, encrypt, replay
from gp1581_grade import grade_plant, key_replay
from gp1581_pack import distinct_adjacent, openings, root_key
from rung1631_run import CUTS, ROOT, WORK, pin, read, verify, write

SOURCES = {
    "pilot": {
        "en": "results/near_class_replication_20261025/generated/sources/pg1400.txt",
        "fi": "data/reference_texts/kalevala_finnish_pg7000.txt",
    },
    "confirm": {
        "en": "data/reference_texts/kalevala_english_pg5186.txt",
        "fi": "data/raw/gutenberg_45046_finnish.txt",
    },
}
SEEDS = {"pilot": {"en": 163101, "fi": 163102}, "confirm": {"en": 163103, "fi": 163104}}
BODIES = {"pilot": ((4,), (7,), (4, 5, 8)), "confirm": ((5,), (8,), (3, 6, 7))}
ROWS_LIMIT = 4096
SOURCE_LIMIT = 256
SHUFFLE_LIMIT = 2048


def source_letters(path):
    raw = path.read_text()
    start = re.search(r"^\*\*\* START .*\n", raw, flags=re.M).end()
    end = re.search(r"^\*\*\* END ", raw, flags=re.M).start()
    body = unicodedata.normalize("NFKD", raw[start:end].lower())
    body = "".join(ch for ch in body if not unicodedata.combining(ch))
    clean = re.sub("[^a-z]+", " ", body).strip()
    return [26 if ch == " " else ord(ch) - 97 for ch in clean]


def source_root(corpus, rng, bands, affected):
    for _ in range(SOURCE_LIMIT):
        offsets = [rng.randrange(left, right - length) for (left, right), length in zip(bands, LENGTHS, strict=True)]
        text = [corpus[start:start + length] for start, length in zip(offsets, LENGTHS, strict=True)]
        used = {letter for body in text for letter in body}
        marker = next((letter for letter in (16, 22, 23, 25, 9, 5, 2, 1, 6) if letter not in used), None)
        if marker is not None:
            for body in affected:
                text[body][CUTS[body] - 1] = marker
            return text, offsets, marker
    raise ValueError("No independent windows with an absent marker within the frozen bounds")


def alternatives(packet, truth, marker, affected, rng, deadline):
    from fm1577_common import draw_row

    ciphertext, readers = packet["ciphertext"], packet["sites"]
    text, q, rows = (truth[field] for field in ("plaintext", "q", "T"))
    before = {}
    for body in affected:
        deck = q[:]
        for letter in text[body][:CUTS[body] - 1]:
            deck = [deck[(old + 1) % 29] for old in rows[letter]]
        before[body] = deck
    found = {}
    targets = {"near", "concentrated"} if len(affected) == 1 else {"multiple"}
    for draw in range(1, ROWS_LIMIT + 1):
        if awake() >= deadline:
            raise TimeoutError("Pool construction reached the 45-minute deadline")
        new = draw_row(rng, 29, "W4")
        moves = rows[:]
        moves[marker] = new
        altered = text[:]
        counts = []
        for body in affected:
            cut = CUTS[body]
            deck = [before[body][(old + 1) % 29] for old in new]
            suffix = decrypt([ciphertext[body][cut:]], deck, moves, readers)
            if suffix is None:
                break
            altered[body] = text[body][:cut] + suffix[0]
            counts.append(sum(a != b for a, b in zip(altered[body], text[body], strict=True)))
        if len(counts) != len(affected):
            continue
        if len(counts) == 1:
            group = "near" if 18 <= counts[0] <= 20 else "concentrated" if counts[0] >= 21 else None
        else:
            group = "multiple" if min(counts) >= 5 and sum(counts) > 20 else None
        if group and group not in found:
            key = dict(q=q, T=moves, plaintext=altered)
            assert replay(packet, key, "W4") == 9
            found[group] = (key, draw)
        if found.keys() == targets:
            break
    required = targets - {"concentrated"}
    if not required <= found.keys():
        raise ValueError(f"Missing required categories {sorted(required - found.keys())}")
    return found


def shuffled(packet, truth, rng, deadline):
    full, text, attempts = [], [], []
    q, rows, readers = truth["q"], truth["T"], packet["sites"]
    for body, cut in zip(packet["ciphertext"], CUTS, strict=True):
        prefix, suffix = body[:cut], body[cut:]
        for attempt in range(1, SHUFFLE_LIMIT + 1):
            if awake() >= deadline:
                raise TimeoutError("Shuffle construction reached the 45-minute deadline")
            tail = rng.sample(suffix, len(suffix))
            candidate = prefix + tail
            if tail == suffix or not distinct_adjacent([candidate]):
                continue
            decoded = decrypt([candidate], q, rows, readers)
            if decoded is not None:
                assert Counter(tail) == Counter(suffix)
                full.append(candidate)
                text.extend(decoded)
                attempts.append(attempt)
                break
        else:
            raise ValueError("No legal suffix shuffle within the frozen bound")
    control = packet | {"ciphertext": full}
    key = truth | {"plaintext": text}
    assert replay(control, key, "W4") == 9
    return control, key, attempts


def make_panel(panel, specs, deadline):
    directory = WORK / "eval" / panel
    directory.mkdir()
    index = []
    generation = []
    for language, seed in SEEDS[panel].items():
        rng = Random(seed)
        corpus = source_letters(verify(specs[language], SOURCES[panel][language]))
        # Each root has its own third of the book. Within it all nine messages
        # have nonoverlapping sampling bands.
        for i, affected in enumerate(BODIES[panel]):
            root = f"{language}{i + 1}"
            lo, hi = len(corpus) * i // 3, len(corpus) * (i + 1) // 3
            bands = [(lo + (hi - lo) * j // 9, lo + (hi - lo) * (j + 1) // 9) for j in range(9)]
            text, offsets, marker = source_root(corpus, rng, bands, affected)
            master = sha256(f"1631/{panel}/{language}/{seed}".encode()).digest()
            cipher, q, rows, sites, _ = root_key(root, "floor", 29, text,
                                                 {"opening_pairs": openings(text)}, master, deadline)
            truth = dict(q=q, T=rows, plaintext=text)
            packet = dict(n=29, a=27, sites=sites, names=[], moves=[], ciphertext=cipher,
                          crib=[line[:cut] + [None] * (len(line) - cut)
                                for line, cut in zip(text, CUTS, strict=True)],
                          lm="-", source_model="-")
            assert replay(packet, truth, "W4") == 9
            variants = alternatives(packet, truth, marker, affected, rng, deadline)
            plant_path, answer_path = [directory / f"{root}-{tag}.json" for tag in ("packet", "answer")]
            write(plant_path, packet)
            write(answer_path, truth)

            def add(tag, keys, path=plant_path, answer=answer_path):
                pool_path = directory / f"{root}-{tag}-pool.json"
                write(pool_path, keys)
                index.append(dict(id=f"{root}-{tag}", language=language, kind=tag,
                                  packet=pin(path), candidates=pin(pool_path), count=len(keys),
                                  answer=pin(answer) if answer else None))

            record = dict(root=root, source_offsets=offsets, marker=marker,
                          modified_messages=[i + 1 for i in affected],
                          row_draws={kind: draw for kind, (_, draw) in variants.items()})
            generation.append(record)
            if len(affected) > 1:
                add("multiple", [variants["multiple"][0]])
                continue
            near = variants["near"][0]
            add("intact", [truth])
            add("near", [near])
            if "concentrated" in variants:
                wrong = variants["concentrated"][0]
                add("concentrated", [wrong])
                add("competition", [near, wrong])
            null, null_key, draws = shuffled(packet, truth, rng, deadline)
            null_path = directory / f"{root}-shuffle.json"
            write(null_path, null)
            add("shuffle", [null_key], null_path, None)
            record["shuffle_draws"] = draws
    for language in SEEDS[panel]:
        counts = Counter(r["kind"] for r in index if r["language"] == language)
        assert all(counts[kind] == 2 for kind in ("intact", "near", "shuffle"))
        assert counts["multiple"] == 1
    return dict(pool=index, generation=generation)


def physical_packet(packet):
    return packet | dict(kind="plant", reader_condition="floor",
                         known_letter_masks={"840": list(CUTS)})


def grade_row(row, decisions):
    packet = physical_packet(read(verify(row["packet"])))
    candidates = read(verify(row["candidates"]))
    truth = read(verify(row["answer"])) if row["answer"] else None
    grades = []
    for key in candidates:
        proof = key_replay(packet, key["plaintext"], key)
        assert proof["legal"] and proof["exact_messages"] == 9 and proof["exact"]
        if truth is None:
            grades.append(dict(exact_messages=9, passed=False))
            continue
        grade = grade_plant(packet, truth, key, key["plaintext"], 840)
        assert grade["legal_key"] and grade["exact_messages"] == 9 and grade["crib_match"]
        assert all(residual["status"] == "SAT" for residual in grade["residuals"])
        grades.append(dict(correct=grade["correct"], exact_messages=grade["exact_messages"],
                           residuals=grade["residuals"], equivalence=grade["equivalence"],
                           passed=grade["passed"]))
    observed = [grade["passed"] for grade in grades]
    expected = {"intact": [True], "near": [True], "multiple": [False], "shuffle": [False],
                "concentrated": [False], "competition": [True, False]}
    assert observed == expected[row["kind"]]
    return dict(id=row["id"], language=row["language"], kind=row["kind"], grades=grades,
                comparison=decisions)


def tally(rows):
    result = {}
    for language in SEEDS["pilot"]:
        counts = Counter()
        for row in rows:
            if row["language"] != language:
                continue
            counts[f'{row["kind"]}_pools'] += 1
            candidates = row["grades"]
            decisions = row["comparison"]
            baseline, augmented = decisions["stock"], decisions["robust"]
            stock_read = baseline is not None and candidates[baseline]["passed"]
            robust_read = augmented is not None and candidates[augmented]["passed"]
            counts["stock_reads"] += stock_read
            counts["augmented_reads"] += robust_read
            counts["additional_reads"] += robust_read and not stock_read
            counts["lost_reads"] += stock_read and not robust_read
            counts["stock_false"] += baseline is not None and not stock_read
            counts["augmented_false"] += augmented is not None and not robust_read
            counts["new_false"] += augmented is not None and baseline != augmented and not robust_read
            counts["shuffle_alarms"] += row["kind"] == "shuffle" and augmented is not None
            counts["stock_intact"] += row["kind"] == "intact" and stock_read
            counts["augmented_intact"] += row["kind"] == "intact" and robust_read
        passed = (counts["stock_intact"] == counts["augmented_intact"] == counts["intact_pools"]
                  and counts["additional_reads"] >= 1 and counts["lost_reads"] == 0
                  and counts["new_false"] == counts["shuffle_alarms"] == 0)
        result[language] = dict(counts, passed=passed)
    return result


def scoring_check(decisions, path, candidates, assets, language):
    """Independently index raw four-gram cells across a masked boundary."""
    packet = read(path)
    text = candidates[0]["plaintext"]
    score = next(r for r in decisions["scores"] if r["index"] == 0)
    sums = []
    with (assets / f"lm_{language}.bin").open("rb") as stream:
        for row, cut in zip(text, CUTS, strict=True):
            values = []
            for pos in range(cut, len(row)):
                a, b, c, d = row[pos - 3:pos + 1]
                index = 27 + 27**2 + 27**3 + ((a * 27 + b) * 27 + c) * 27 + d
                stream.seek(8 * index)
                values.append(struct.unpack("<d", stream.read(8))[0])
            sums.append(math.fsum(values))
    counts = [length - cut for length, cut in zip(LENGTHS, CUTS, strict=True)]
    means = [s / n for s, n in zip(sums, counts, strict=True)]
    weak = means.index(min(means))
    kept = [i for i in range(9) if i != weak]
    pooled = math.fsum(sums[i] for i in kept) / sum(counts[i] for i in kept)
    assert all(math.isclose(l, r, rel_tol=0, abs_tol=1e-12)
               for l, r in zip(means, score["means"], strict=True))
    assert math.isclose(pooled, score["pooled"], rel_tol=0, abs_tol=1e-12)
    assert weak + 1 == score["weakest"]
    return sum(counts)


def build(output, request, stop):
    deadline = min(request["deadline"], stop)
    panels = {panel: make_panel(panel, specs, deadline) for panel, specs in request["sources"].items()}
    assert awake() < deadline
    write(output, dict(status="PASS", panels=panels))


def select(output, request_path, assets):
    import pf1474_select as c1
    from lg1603_worker import restrict
    from rung1631_select import compare

    request = read(request_path)
    c1.ASSETS = assets
    tables = [Path(path) for language in SEEDS["pilot"] for path in c1.paths(language)]
    allowed = [ROOT / row[field]["path"] for row in request for field in ("packet", "candidates")]
    restrict([output, output.with_suffix(".json.tmp"), request_path, *allowed, Path(c1.GUARDS), *tables])
    results, checks = {}, 0
    for row in request:
        path = verify(row["packet"])
        candidates = read(verify(row["candidates"]))
        decisions = compare(path, candidates, row["language"])
        checks += scoring_check(decisions, path, candidates, assets, row["language"])
        results[row["id"]] = decisions
    write(output, dict(status="PASS", decisions=results, independent_terms_checked=checks))


def grade(output, index_path, selected_path):
    from lg1603_worker import restrict

    index = read(index_path)
    allowed = [ROOT / spec["path"] for row in index for field in ("packet", "candidates", "answer")
               if (spec := row[field])]
    restrict([output, output.with_suffix(".json.tmp"), index_path, selected_path, *allowed])
    decisions = read(selected_path)["decisions"]
    rows = [grade_row(row, decisions[row["id"]]) for row in index]
    counts = tally(rows)
    write(output, dict(status="PASS", passed=all(row["passed"] for row in counts.values()),
                       counts=counts, rows=rows))


if __name__ == "__main__":
    import sys
    from lg1603_runtime import configure_worker
    import lg1603_runtime

    lg1603_runtime.WORK = WORK
    configure_worker()
    output, stop, action, *args = sys.argv[1:]
    output, *paths = map(Path, [output, *args])
    if action == "build":
        build(output, read(paths[0]), float(stop))
    elif action == "select":
        select(output, *paths)
    elif action == "grade":
        grade(output, *paths)
    else:
        raise ValueError(action)
