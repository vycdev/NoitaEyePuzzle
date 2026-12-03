"""Reconstruct the synthetic frames and audit the frozen offset predictions."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, cycle, islice
import json
from pathlib import Path
from random import Random
import subprocess
from time import perf_counter
import unicodedata


ROOT = Path(__file__).resolve().parents[3]
BOOK = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
OUT = ROOT / "results/work/W186"
MODULUS = 83
ARMS = ("nominal", "block_permutation", "receiver_plus_one")


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def digest(values):
    return sha256(bytes(values)).hexdigest()


def letters():
    """Scan character categories instead of using W151's word matcher."""
    runo = 0
    verses = defaultdict(list)
    for line in BOOK.read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("*** END OF THE PROJECT GUTENBERG"):
            break
        parts = line.strip().split()
        if len(parts) == 2 and parts[1] == "runo" and parts[0].isalpha():
            runo += 1
        elif runo >= 16:
            verses[runo].extend(ch for ch in unicodedata.normalize("NFC", line).casefold()
                                if ch.isalpha())
    assert runo == 50 and set(verses) == set(range(16, 51))
    return {runo: "".join(chars) for runo, chars in verses.items()}


def primitive(key):
    n = len(key)
    for size in range(1, n + 1):
        copies, leftover = divmod(n, size)
        if not leftover and key[:size] * copies == key:
            return size
    raise AssertionError("Unreachable")


def grouped_menu(key, width):
    wrapped = key + key[:width - 1]
    distinct = defaultdict(list)
    for start in range(len(key)):
        distinct[tuple(wrapped[start:start + width])].append(start)
    result = []
    for occurrences in distinct.values():
        for a, b in combinations(occurrences, 2):
            result.extend(([a, b, (b - a) % len(key)], [b, a, (a - b) % len(key)]))
    return sorted(result)


def independent_seed(root, label, period, index):
    value = sha256("|".join(map(str, (root, label, period, index))).encode("ascii")).hexdigest()
    return Random(int(value, 16))


def frame_replay(key, sites, copies, origin, receipt, filler):
    length = len(filler)
    shifts = list(islice(cycle(key), length))
    occupied = {}
    for (a, b, width, _), source in zip(sites, copies):
        assert b + origin - a > width
        assert len(source) == width
        for start in (a, b + origin):
            for position, symbol in enumerate(source, start):
                assert 0 <= position < length and position not in occupied
                occupied[position] = symbol
    plain = [occupied.get(i, value) for i, value in enumerate(filler)]
    cipher = [(value + delta) % MODULUS for value, delta in zip(plain, shifts)]
    assert (digest(plain), digest(cipher)) == (receipt["plain_sha256"], receipt["cipher_sha256"])
    assert [(rank - delta) % MODULUS for rank, delta in zip(cipher, shifts)] == plain
    differences, results = [], []
    for (a, b, width, _), spans in zip(sites, receipt["cipher_spans"]):
        b += origin
        observed = []
        for k in range(width):
            assert (cipher[a + k], cipher[b + k]) == (spans[0][k], spans[1][k])
            delta = (spans[1][k] - spans[0][k]) % MODULUS
            assert delta == (shifts[b + k] - shifts[a + k]) % MODULUS
            observed.append(delta)
        differences.append(observed)
        results.append(observed == [0] * width)
    assert receipt["observed"] == results
    return differences, results


def audit_case(plan, case, runes, alphabet, root, used_windows, used_literals):
    n = plan["period"]
    assert (case["period"], case["index"]) == (n, plan["index"])
    key, permuted = plan["key"], plan["shuffled"]
    a, b = plan["block_starts"]
    assert 8 <= (b - a) % n <= n - 8
    doubled = [key[(a + i) % n] for i in range(7)]
    assert len(set(doubled)) == 7
    assert Counter(key) == Counter(permuted) and key != permuted
    for repeat, label in enumerate(doubled):
        assert [i for i in range(n) if key[i] == label] == sorted(((a + repeat) % n, (b + repeat) % n))
    assert len(set(key)) == n - 7
    assert primitive(key) == primitive(permuted) == n
    for width in (6, 7):
        assert grouped_menu(key, width) == plan["off_period_menu"][str(width)]

    sites = plan["sites"]
    assert len(sites) == len(case["sources"]) == 12
    assert Counter((width, off) for _, _, width, off in sites) == {
        (6, True): 3, (6, False): 3, (7, True): 3, (7, False): 3,
    }
    copies, phases = [], []
    for i, ((a, b, width, off), (runo, window, start)) in enumerate(zip(sites, case["sources"])):
        assert window % 96 == 0 and window <= start <= window + 96 - width
        assert window + 96 <= len(runes[runo])
        literal = runes[runo][start:start + width]
        assert (runo, window) not in used_windows and literal not in used_literals
        used_windows.add((runo, window))
        used_literals.add(literal)
        copies.append([alphabet.index(char) for char in literal])
        phases.append(a % n == b % n)
        assert phases[-1] != off
        assert i * 5 * n <= a < (i * 5 + 1) * n
        assert 1 <= b // n - i * 5 <= 3
        if off:
            assert [a % n, b % n, (b - a) % n] in plan["off_period_menu"][str(width)]
    assert phases == case["phase_predictions"]
    rng = independent_seed(root, "filler", n, plan["index"])
    filler = [rng.randrange(MODULUS) for _ in range(60 * n)]
    shifts = dict(zip(ARMS, (key, permuted, key)))
    vectors = {}
    for label in ARMS:
        _, vectors[label] = frame_replay(shifts[label], sites, copies, int(label == ARMS[2]),
                                        case["arms"][label], filler)
    # Regenerating each arm independently yields the signature for that same proposal.
    assert vectors == case["signatures"]
    subsets = {"all": [True] * 12, "on": phases, "off": [not flag for flag in phases],
               "width6": [width == 6 for _, _, width, _ in sites],
               "width7": [width == 7 for _, _, width, _ in sites]}
    for label, cipher_equality in vectors.items():
        receipt = case["arms"][label]
        assert receipt["phase_score"] == 12 - (sum(x != y for x, y in zip(phases, cipher_equality)))
        assert receipt["word_score"] == sum(cipher_equality)
        for group, mask in subsets.items():
            def projected(vector):
                return tuple(value for value, included in zip(vector, mask) if included)

            fits = [name for name, vector in vectors.items() if projected(vector) == projected(cipher_equality)]
            assert fits == receipt["fits"][group]
    return 3 * sum(width for _, _, width, _ in sites), 3 * len(filler)


def main():
    start, clock = utc(), perf_counter()
    path = OUT / "plan.json"
    plan_bytes = path.read_bytes()
    bundle = json.loads(plan_bytes)
    receipts = json.loads((OUT / "primary.json").read_text())
    assert bundle["book_sha256"] == digest(BOOK.read_bytes())
    assert receipts["plan_sha256"] == digest(plan_bytes)
    runes = letters()
    windows, literals = set(), set()
    alphabet = sorted(set().union(*map(set, runes.values())))
    assert alphabet == receipts["alphabet"]
    assert len(bundle["cases"]) == len(receipts["cases"]) == 64
    sites = characters = 0
    counts = Counter()
    for plan, case in zip(bundle["cases"], receipts["cases"]):
        differences, length = audit_case(plan, case, runes, alphabet, bundle["seed_root"], windows, literals)
        sites += differences
        characters += length
        for label in ARMS:
            counts[plan["period"], label] += sum(case["arms"][label]["observed"]) >= 10
    for n in (17, 34):
        for label in ARMS:
            assert counts[n, label] == receipts["summary"][str(n)][label]["word_at_least_ten"]
    report = {"start_utc": start, "end_utc": utc(), "seconds": perf_counter() - clock,
              "unique_source_windows": len(windows), "unique_donors": len(literals),
              "cipher_rank_differences": sites, "whole_frame_roundtrip_characters": characters,
              "minimal_periods_checked": 2 * len(bundle["cases"]),
              "offset_menus_rebuilt": 2 * len(bundle["cases"]),
              "selector_sets_rebuilt": 15 * len(bundle["cases"])}
    (OUT / "replay.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report)


if __name__ == "__main__":
    main()
