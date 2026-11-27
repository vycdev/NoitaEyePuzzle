"""Prepare, freeze, and measure the opened 16-card separator reader."""

from collections import Counter
from hashlib import sha256
from itertools import permutations, product
import json
from math import ceil, log2
from random import Random
import subprocess
import sys
from time import sleep
from urllib.request import urlopen

from cd1917_intake import encode
from cz1759_model import prefix_lengths
from cz1760_packets import practice_recipe
from fm1577_common import decrypt
from ft1578_runtime import ROOT, awake, environment, pin, read, verify, write
from nj1775_model import separated
from nj1775_run import parse_body
from ra1941_intake import FRAME, check_clock, checkpoint
from ra1941_model import A, N, derangement, key
from ra1941_run import git, seed
from ra1941_sources import OUT, WORK, books, public_book

BINARY = WORK / "reader"
SOURCE = ROOT / "scripts/ra1941_reader.cpp"
CASES = ("EN1", "EN2", "FI1", "FI2")
RUNGS = (0, 50, 120)
CASE_CPU = (300, 500, 700)
WIDTH = 16
KEY_LIMIT = 8
IDENTITY = list(range(N))
FREEZE = OUT / "PRACTICE_FREEZE.json"
SYNTHETIC_DIR = WORK / "practice"
BUILD = ("clang++", "-O3", "-std=c++20", "-Wall", "-Wextra", "-Werror")
STAGE3_DEPS = (
    "scripts/ra1941_reader.cpp", "scripts/ra1941_practice.py", "scripts/ra1941_books.py",
    "scripts/ra1941_model.py", "scripts/cd1917_search.cpp", "scripts/cd1917_intake.py",
    "scripts/dw1923_search.patch", "scripts/fm1577_common.py", "scripts/ft1578_runtime.py",
    "scripts/cz1760_packets.py", "scripts/eg1279_generator.py",
    "results/recoverafter_1941_20261127/PRACTICE_SOURCES.json",
    "results/recoverafter_1941_20261127/STAGE2.json",
    "results/recoverafter_1941_20261127/PRACTICE_TOYS.json",
)
TOYS = 32


def deadline_time():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"] - 240


def call_cpu(executable, paths, limit, cutoff, count):
    wire, keys, status = paths
    return [str(executable), str(wire), str(keys), str(status), str(limit), repr(cutoff), str(count)]


def build():
    subprocess.run([*BUILD, str(SOURCE.relative_to(ROOT)), "-o", str(BINARY)],
                   check=True, timeout=90, cwd=ROOT)


def packet(n, a, width, cipher, crib, **key_fields):
    return dict(n=n, a=a, width=width, ciphertext=cipher, crib=crib, **key_fields)


def wire(path, case, rank):
    n, a = case["n"], case["a"]
    parts = [[n, a, case["width"], len(case["ciphertext"])],
             case.get("sites", [-1] * a), case.get("q", [-1] * n),
             case.get("separator_row", [-1] * n)]
    for row, known in zip(case["ciphertext"], case["crib"], strict=True):
        parts.append([len(row)])
        parts.extend([-1 if x is None else x, g] for x, g in zip(known, row, strict=True))
    parts.extend(rank)
    path.write_text("".join(" ".join(map(str, p)) + "\n" for p in parts))


def tokens(prose):
    return [26 if x == " " else ord(x) - 97 for x in prose]


def language_ranks():
    selected = {}
    for language in ("en", "fi"):
        main = [tokens(public_book(spec)) for tag, spec in books(1774).items()
                if tag.startswith(language)]
        uni, bi, tri = Counter(), Counter(), Counter()
        for body in main:
            uni.update(body)
            bi.update(zip(body, body[1:]))
            tri.update(zip(body, body[1:], body[2:]))
        overall = sum(uni.values()) + A
        matrix = []
        for first, second in product(range(A + 1), repeat=2):
            second_mass = sum(bi[second, x] for x in range(A))
            context_mass = sum(tri[first, second, x] for x in range(A))
            weights = []
            for x in range(A):
                p1 = (uni[x] + 1) / overall
                p2 = (bi[second, x] + 32 * p1) / (second_mass + 32)
                p3 = (tri[first, second, x] + 32 * p2) / (context_mass + 32)
                weights.append(round(1000 * log2(p3)))
            matrix.append(weights)
        selected[language] = matrix
    path = WORK / "practice_rank_tables.json"
    write(path, selected)
    return selected, pin(path)


def witness(case, found):
    n, a = case["n"], case["a"]
    cipher, crib = case["ciphertext"], case["crib"]
    sites = found["sites"]
    q, sep, word = (found[x] for x in ("q", "separator_row", "plaintext"))
    assert len(sites) == a and all(0 <= p < n for p in sites) and separated(sites, n)
    assert sorted(q) == sorted(sep) == list(range(n))
    assert sum(p != s for p, s in enumerate(sep)) == case["width"]
    for field, actual in (("sites", sites), ("q", q), ("separator_row", sep)):
        if field in case:
            assert all(x == y or x < 0 for x, y in zip(case[field], actual, strict=True))
    assert all(x is None or x == l for left, right in zip(crib, word, strict=True)
               for x, l in zip(left, right, strict=True))
    rows = [list(range(n))] * (a - 1) + [sep]
    assert encode(sites, q, rows, word) == cipher
    assert decrypt(cipher, q, rows, sites) == word
    # Re-trace every read to its reset card, independently of physical replay.
    for line, plain in zip(cipher, word, strict=True):
        for t, x in enumerate(plain):
            pos = sites[x]
            for u in range(t - 1, -1, -1):
                pos = (rows[plain[u]][pos] + 1) % n
            assert q[pos] == line[t]
    return sum(map(len, cipher))


def native_paths(label):
    path = SYNTHETIC_DIR / label
    path.mkdir(exist_ok=True, parents=True)
    return path / "packet.txt", path / "keys.jsonl", path / "receipt.json"


def witnesses(paths, case):
    _, output, status = paths
    result = read(status)
    found = [json.loads(r) for r in output.read_text().splitlines()]
    assert result["witnesses"] == len(found)
    allowed = {"KEY"} if found else {"KEYLESS", "CAPPED"}
    assert result["status"] in allowed
    for entry in found:
        witness(case, entry)
    return result, found


def run_small(label, case, rank, cap=8):
    paths = native_paths(label)
    wire(paths[0], case, rank)
    subprocess.run(call_cpu(BINARY, paths, cap, deadline_time(), 1), check=True, timeout=25)
    return witnesses(paths, case)


def brute(case):
    """Enumerate complete named banks, exact-width rows, and independent reset decks."""
    n, a, width = (case[x] for x in ("n", "a", "width"))
    ident = tuple(range(n))
    rows = [row for row in permutations(ident) if sum(p != s for p, s in enumerate(row)) == width]
    banks = [(0, *rest) for rest in permutations(range(1, n), a - 1)
             if separated((0, *rest), n)]
    for sites, move, q in product(banks, rows, permutations(ident)):
        readers = dict(zip(sites, range(a), strict=True))
        valid = True
        for glyphs, known in zip(case["ciphertext"], case["crib"], strict=True):
            deck = q
            for glyph, clue in zip(glyphs, known, strict=True):
                letter = readers.get(deck.index(glyph))
                if letter is None or (clue is not None and letter != clue):
                    valid = False
                    break
                advanced = deck[1:] + deck[:1]
                deck = tuple(advanced[p] for p in move) if letter == a - 1 else advanced
            if not valid:
                break
        if valid:
            return True
    return False


def toys():
    checkpoint("PRACTICE_TOYS_START", status="RUNNING")
    build()
    suite = []
    for trial in range(TOYS):
        check_clock()
        rng = Random(seed(f"practice/toy/{trial}"))
        n = 5 + (trial % 3 != 0)
        a = 2 if n == 5 or trial % 2 else 3
        width = 2 + trial % 2
        sites = rng.choice([(0, *rest) for rest in permutations(range(1, n), a - 1)
                            if separated((0, *rest), n)])
        sep = derangement(rng, rng.sample(range(n), width))[:n]
        q = rng.sample(range(n), n)
        plain = [[rng.randrange(a) for _ in range(4 + trial % 3)] for _ in range(3)]
        rows = [list(range(n))] * (a - 1) + [sep]
        glyphs = encode(sites, q, rows, plain)
        known = [[x if rng.randrange(4) == 0 else None for x in row] for row in plain]
        if trial % 4 == 0:
            known = [[None] * len(row) for row in plain]
        elif trial % 4 == 2:
            rng.shuffle(glyphs[1])
        elif trial % 4 == 3:
            glyphs[1][0] = glyphs[0][0]
            known[0][0], known[1][0] = 0, 1
        case = packet(n, a, width, glyphs, known)
        expected = brute(case)
        stats, found = run_small(f"toy{trial:02d}", case, [[0] * a] * (a + 1)**2)
        assert stats["status"] in ("KEY", "KEYLESS") and bool(found) == expected
        suite.append(dict(trial=trial, n=n, a=a, width=width, exhaustive_has_key=expected,
                          native=stats))
    assert any(x["exhaustive_has_key"] for x in suite) and any(
        not x["exhaustive_has_key"] for x in suite)
    checkpoint("PRACTICE_TOYS", status="PASS", count=len(suite), trials=suite,
               native_keys=sum(x["exhaustive_has_key"] for x in suite),
               native_source=pin(SOURCE))


def freeze():
    sources = read(OUT / "PRACTICE_SOURCES.json")
    assert sources["status"] == "PASS"
    validation = read(OUT / "PRACTICE_TOYS.json")
    if validation is None:
        toys()
    else:
        assert validation["status"] == "PASS"
        verify(validation["native_source"])
    _, ranking = language_ranks()
    model = read(OUT / "STAGE2.json")
    best = max(model["passing_settings"], key=lambda s: model["configs"][s]["ratio_L1249"])
    assert best == "Separator16"
    checkpoint("PRACTICE_FREEZE", status="FROZEN", version="ra1941-v1", setting=best,
               width=WIDTH, reader_count=A, reset=True, rows="All ordinary letters use the same advance, with one exact-width post-advance permutation for space.",
               implementation="cd1917 shared ciphertext trie and backward pulls, dw1923 partial reset binding, plus lazy nonadjacent reader assignment, interval crib filters and exact support completion.",
               dependency_pins=[pin(ROOT / name) for name in STAGE3_DEPS],
               compiler=subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0],
               rank_table=ranking, executable=pin(BINARY), book_pins=sources["selected"],
               plant_labels=CASES,
               seeds={tag: {purpose: seed(f"practice/{tag}/{purpose}") for purpose in
                            ("source", "bank", "move", "shuffle")} for tag in CASES},
               corpus="Fresh English/Finnish middle-half prose under the inherited P opening tree; no independent shifted-window planting.",
               rungs=RUNGS, solver_cpu_seconds_per_rung=CASE_CPU, solver_cpu_seconds_per_case=sum(CASE_CPU),
               supplied="Exactly the first 0, 50 or 120 distinct chronological ciphertext-trie events, tied openings deduced by the reader. No reader coordinates, reset names or separator pulls supplied.",
               matched_controls="Per-row suffix shuffle preserving all 120 disclosed coordinates, the complete exact ciphertext opening tree, each histogram, and per-row adjacent-double totals.",
               witness_limit=KEY_LIMIT, winner="Highest independent corpus trigram total among at most eight exact replayed keys; ties keep first.",
               read_rule="At least 1007/1027 matches to the opened answer, exact forward/reverse replay under a legal key for every remaining difference. A case is read if any rung passes. Four matched shuffles must yield zero witnesses. Report capped shuffles separately.",
               stage3_goal=">=3/4 read plants with zero shuffle witnesses. Opened feasibility, not the sealed Eye recovery gate.",
               workers=2, deadline="First step-1941 CLOCK_UPTIME_RAW start + 14,400 seconds, reserving four minutes for closeout.")


def committed():
    commit = git("log", "-1", "--format=%H", "--", str(FREEZE.relative_to(ROOT)))
    git("merge-base", "--is-ancestor", commit, "origin/main")
    plan = read(FREEZE)
    assert plan["status"] == "FROZEN"
    for spec in plan["dependency_pins"]:
        verify(spec)
    _, scoring = language_ranks()
    assert scoring == plan["rank_table"]
    if not BINARY.exists():
        build()
    verify(plan["executable"])
    return plan, commit


def supply_positions(glyphs):
    seen, positions = set(), []
    for t in range(max(map(len, glyphs))):
        for i, row in enumerate(glyphs):
            if t >= len(row):
                continue
            label = tuple(row[:t + 1])
            if label not in seen:
                seen.add(label)
                positions.append((i, t))
    assert len(positions) > max(RUNGS)
    return positions


def adjacent_count(row):
    return sum(x == y for x, y in zip(row, row[1:]))


def shuffle_match(cipher, fixed, opening, shuffle_seed):
    rng = Random(shuffle_seed)
    parents = [max(d for i, j, d in opening if b in (i, j)) for b in range(len(cipher))]
    result, attempts = [], []
    for i, glyphs in enumerate(cipher):
        forbidden = {t for b, t in fixed if b == i} | set(range(parents[i] + 1))
        mutable = [t for t in range(len(glyphs)) if t not in forbidden]
        tail = [glyphs[t] for t in mutable]
        row = glyphs.copy()
        for k in range(1, 1025):
            rng.shuffle(tail)
            for t, g in zip(mutable, tail, strict=True):
                row[t] = g
            if row != glyphs and adjacent_count(row) == adjacent_count(glyphs):
                break
        else:
            raise RuntimeError(f"No matched shuffle for row {i}")
        assert Counter(row) == Counter(glyphs) and all(row[t] == glyphs[t] for t in forbidden)
        result.append(row)
        attempts.append(k)
    assert prefix_lengths(result) == opening
    return result, attempts


def practice_book(spec):
    path = ROOT / spec["raw"]["path"]
    assert path.is_relative_to(WORK / "sources")
    if not path.exists():
        path.parent.mkdir(exist_ok=True, parents=True)
        with urlopen(spec["fetch_url"], timeout=30) as stream:
            payload = stream.read(spec["raw"]["bytes"] + 1)
        assert len(payload) == spec["raw"]["bytes"]
        assert sha256(payload).hexdigest() == spec["raw"]["sha256"]
        path.write_bytes(payload)
    verify(spec["raw"], path)
    body = parse_body(path.read_text(encoding="utf-8-sig"))[1]
    assert sha256(body.encode()).hexdigest() == spec["normalized_sha256"]
    return tokens(body[len(body)//4:3*len(body)//4])


def make_cases():
    plan, commit = committed()
    ranks = read(WORK / "practice_rank_tables.json")
    frame = read(ROOT / FRAME)["framing"]
    opening = [tuple(x) for x in frame["opening_pairs"]]
    recipe = practice_recipe(opening, frame["opening_tree"])
    recipe["A"] = A
    checkpoints, packets = {}, {}
    for tag in CASES:
        check_clock()
        spec = plan["book_pins"][tag]
        data = practice_book(spec)
        seeds = plan["seeds"][tag]
        plain, offsets = recipe["tree_source"](data, seeds["source"], "P")
        q, rows, sites = key("Separator16", seeds["bank"], seeds["move"])
        cipher = encode(sites, q, rows, plain)
        assert list(map(len, cipher)) == frame["lengths"]
        assert prefix_lengths(plain) == prefix_lengths(cipher) == opening
        known = supply_positions(cipher)
        shuffled, attempts = shuffle_match(cipher, known[:max(RUNGS)], opening, seeds["shuffle"])
        answer = dict(q=q, sites=sites, separator_row=rows[-1], plaintext=plain)
        path = SYNTHETIC_DIR / f"{tag}_opened_answer.json"
        write(path, answer)
        oracle = packet(N, A, WIDTH, cipher, plain, q=q, sites=sites, separator_row=rows[-1])
        stats, found = run_small(f"known_{tag}", oracle, ranks[tag[:2].lower()])
        assert found and found[0]["plaintext"] == plain and witness(oracle, found[0]) == 1027
        checkpoints[tag] = dict(public_edition=spec["id"], answer=pin(path), plaintext_offsets=offsets,
                                known_key_control=stats, shuffles_per_row=attempts,
                                changed=sum(x != y for row, other in zip(cipher, shuffled, strict=True)
                                            for x, y in zip(row, other, strict=True)),
                                adjacent_count_by_row=list(map(adjacent_count, cipher)))
        for name, glyphs in ((tag, cipher), (f"{tag}-shuffle", shuffled)):
            for rung in RUNGS:
                cribs = [[None] * len(row) for row in glyphs]
                for i, t in known[:rung]:
                    cribs[i][t] = plain[i][t]
                case = packet(N, A, WIDTH, glyphs, cribs)
                label = f"{name}_{rung}"
                paths = native_paths(label)
                case_file = paths[0].with_suffix(".json")
                write(case_file, case)
                wire(paths[0], case, ranks[tag[:2].lower()])
                packets[label] = dict(packet=pin(case_file), wire=pin(paths[0]), case=name,
                                      rung=rung, control=name != tag)
    checkpoint("PRACTICE_DRAWS", status="PASS", pushed_freeze=commit,
               plants=checkpoints, solve_inputs=packets, opened=True)


def correct_count(observed, truth):
    return sum(x == y for left, right in zip(observed, truth, strict=True)
               for x, y in zip(left, right, strict=True))


def grade(label, info, paths, cpu_cap):
    verify(info["wire"], paths[0])
    case = read(paths[0].with_suffix(".json"))
    assert sum(x is not None for r in case["crib"] for x in r) == info["rung"]
    stats, found = witnesses(paths, case)
    chosen = max(found, key=lambda key: key["language_score"]) if found else None
    correct = None
    if chosen is not None and not info["control"]:
        truth = read(SYNTHETIC_DIR / f"{info['case']}_opened_answer.json")
        correct = correct_count(chosen["plaintext"], truth["plaintext"])
    passed = correct is not None and correct >= ceil(0.98 * 1027)
    receipt = dict(**info, native=stats, keys=pin(paths[1]), native_receipt=pin(paths[2]),
                   cpu_cap_seconds=cpu_cap, correct_letters=correct, read=passed,
                   equivalent_differences=1027-correct if passed else None,
                   selected_language_score=chosen["language_score"] if chosen else None,
                   exactly_replayed_witnesses=len(found))
    checkpoint(f"LADDER_{label}", status="READ" if passed else stats["status"], **receipt)
    return receipt


def run():
    plan, commit = committed()
    if not (OUT / "PRACTICE_DRAWS.json").is_file():
        make_cases()
    draws = read(OUT / "PRACTICE_DRAWS.json")
    assert draws["status"] == "PASS" and draws["pushed_freeze"] == commit
    checkpoint("PRACTICE_LADDER_START", status="RUNNING", pushed_freeze=commit,
               awake_deadline=deadline_time(), rungs=RUNGS, case_cpu=CASE_CPU)
    work = []
    for rung, cap in zip(RUNGS, CASE_CPU, strict=True):
        for tag in CASES:
            for name in (tag, f"{tag}-shuffle"):
                label = f"{name}_{rung}"
                work.append((label, draws["solve_inputs"][label], cap))
    checks, active, expired = {}, {}, []
    try:
        while work or active:
            cutoff = deadline_time()
            while work and len(active) < 2 and awake() + 2 < cutoff:
                label, info, cap = work.pop(0)
                existing = read(OUT / f"LADDER_{label}.json")
                if existing is not None:
                    checks[label] = existing
                    continue
                paths = native_paths(label)
                verify(info["wire"], paths[0])
                args = call_cpu(BINARY, paths, cap, cutoff, KEY_LIMIT)
                proc = subprocess.Popen(args, cwd=ROOT, stdout=subprocess.DEVNULL)
                active[proc] = (label, info, paths, cap)
            for proc, (label, info, paths, cap) in list(active.items()):
                status = proc.poll()
                if status is None:
                    continue
                del active[proc]
                if status != 0:
                    raise RuntimeError(f"{label} solver exited with {status}")
                checks[label] = grade(label, info, paths, cap)
            if work and awake() + 2 >= cutoff:
                expired += [label for label, _, _ in work]
                work.clear()
            if active:
                sleep(1)
    finally:
        for proc in active:
            if proc.poll() is None:
                proc.terminate()
                proc.wait(timeout=10)
    successes = [tag for tag in CASES if any(checks.get(f"{tag}_{rung}", {}).get("read") for rung in RUNGS)]
    shuffle_witnesses = sum(value["exactly_replayed_witnesses"] for value in checks.values()
                            if value["control"])
    finished = len(checks) == len(CASES) * 2 * len(RUNGS)
    checkpoint("STAGE3", status=("SUCCESS" if finished and len(successes) >= 3 and not shuffle_witnesses
                                  else "COMPLETE_NEGATIVE" if finished else "TIME_LIMIT"),
               passed_plant_cases=successes, recovered_plants=len(successes), shuffle_witnesses=shuffle_witnesses,
               exact_checks_without_witness=sum(x["native"]["status"] == "KEYLESS" for x in checks.values()),
               capped=sum(x["native"]["status"] == "CAPPED" for x in checks.values()),
               unrun_awake_limit=expired, checks=len(checks), case_solver_cpu_seconds=CASE_CPU,
               total_solver_cpu_seconds=round(sum(x["native"]["solver_cpu_seconds"]
                                                  for x in checks.values()), 6),
               details=checks, pushed_freeze=commit)


if __name__ == "__main__":
    environment(WORK)
    {"toys": toys, "freeze": freeze, "run": run}[sys.argv[1]]()
