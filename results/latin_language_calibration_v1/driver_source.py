import collections
import hashlib
import json
import math
import random
import subprocess
import sys
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
ALPHABET = "ABCDEFGHIKLMNOPQRSTVXYZ"
LENGTHS = (110, 120, 100, 130, 115, 105, 125, 118)
PLANT_SEEDS = (850204, 850205, 850206)
RESTARTS, PROPOSALS = 12, 200000
TEMP_START, TEMP_END, SWAP = 20.0, 0.05, 0.2


def sha(path):
    data = Path(path).read_bytes()
    return hashlib.sha256(data).hexdigest(), len(data)


def normalize(s):
    s = unicodedata.normalize("NFC", unicodedata.normalize("NFC", s).upper())
    s = s.replace("U", "V")
    return "".join(c for c in s if c in ALPHABET)


def read_books(path):
    ns = {"t": "http://www.tei-c.org/ns/1.0"}
    root = ET.parse(path).getroot()
    edition = root.find("t:text/t:body/t:div", ns)
    books = {}
    for book in edition.findall("t:div[@subtype='book']", ns):
        number = int(book.attrib["n"])
        paragraphs = [normalize("".join(p.itertext())) for p in book.findall(".//t:p", ns)]
        books[number] = "".join(paragraphs)
    if sorted(books) != list(range(1, 9)):
        raise ValueError(f"expected books 1..8, found {sorted(books)}")
    return books


def make_model(books):
    counts = collections.Counter()
    frequencies = collections.Counter()
    for number in range(1, 7):
        text = books[number]
        frequencies.update(text)
        for i in range(len(text) - 3):
            counts[text[i:i+4]] += 1
    if set(frequencies) - set(ALPHABET):
        raise ValueError("model contains symbols outside fixed alphabet")
    index = {c: i for i, c in enumerate(ALPHABET)}
    weights = [0.0] * (len(ALPHABET) ** 4)
    for quad, count in counts.items():
        a, b, c, d = map(index.__getitem__, quad)
        at = ((a * 23 + b) * 23 + c) * 23 + d
        weights[at] = math.log(count + 1.0)
    return weights, frequencies, len(counts)


def plant(plaintexts, frequencies, seed):
    rng = random.Random(seed)
    extra = 83 - 2 * len(ALPHABET)
    total = sum(frequencies.values())
    quotas = {c: extra * frequencies[c] / total for c in ALPHABET}
    sizes = {c: 2 + math.floor(quotas[c]) for c in ALPHABET}
    left = 83 - sum(sizes.values())
    order = sorted(ALPHABET, key=lambda c: (-(quotas[c] - math.floor(quotas[c])), ALPHABET.index(c)))
    for c in order[:left]:
        sizes[c] += 1
    cards = list(range(83))
    rng.shuffle(cards)
    pools, key, pos = {}, [None] * 83, 0
    for c in ALPHABET:
        pool = cards[pos:pos + sizes[c]]
        pos += sizes[c]
        pools[c] = pool
        for card in pool:
            key[card] = ALPHABET.index(c)
    if pos != 83 or any(v is None for v in key):
        raise ValueError("homophone key does not cover all 83 labels")
    ciphers = []
    for plain in plaintexts:
        body, previous = [], None
        for c in plain:
            choices = [label for label in pools[c] if label != previous]
            if not choices:
                raise ValueError("no-repeat plant has no available homophone")
            previous = rng.choice(choices)
            body.append(previous)
        if len(body) != len(plain) or any(a == b for a, b in zip(body, body[1:])):
            raise ValueError("plant length or no-repeat invariant failed")
        ciphers.append(body)
    return ciphers, key, sizes


def shuffle_null(bodies, seed):
    rng, shuffled, attempts = random.Random(seed), [], []
    for body in bodies:
        for attempt in range(1, 10001):
            candidate = list(body)
            rng.shuffle(candidate)
            if all(a != b for a, b in zip(candidate, candidate[1:])):
                shuffled.append(candidate)
                attempts.append(attempt)
                break
        else:
            raise RuntimeError("constrained shuffle exceeded fixed 10000 attempts")
    return shuffled, attempts


def score(bodies, key, weights):
    counts = [0] * 23
    total, positions = 0.0, 0
    for body in bodies:
        plain = [key[x] for x in body]
        positions += len(plain)
        for x in plain:
            counts[x] += 1
        for i in range(len(plain) - 3):
            a, b, c, d = plain[i:i+4]
            total += weights[((a * 23 + b) * 23 + c) * 23 + d]
    entropy = -sum((n / positions) * math.log(n / positions) for n in counts if n) / math.log(23) if positions else 0
    return {"quad_sum": total, "entropy": entropy, "score": total * entropy, "counts": counts}


def check_snapshot(result, key, bodies, weights, prefix):
    if result["map"] != key:
        raise ValueError("native key mismatch")
    expected = score(bodies, key, weights)
    for field in ("quad_sum", "entropy", "score"):
        got = result[prefix + field]
        if not math.isfinite(got) or not math.isclose(got, expected[field], rel_tol=1e-9, abs_tol=1e-8):
            raise ValueError(f"native independent rescore mismatch: {prefix}{field}")
    if result[prefix + "counts"] != expected["counts"]:
        raise ValueError(f"native independent count mismatch: {prefix}counts")


def run_native(kernel, weights, bodies, seed):
    train, hold = bodies[:6], bodies[6:]
    header = f"HOMOPHONIC_ANNEAL_V1\n23\n{seed} {RESTARTS} {PROPOSALS}\n{TEMP_START} {TEMP_END} {SWAP}\n"
    wire = header + " ".join(format(x, ".17g") for x in weights) + "\n6 2\n"
    wire += "\n".join(str(len(b)) + " " + " ".join(map(str, b)) for b in bodies) + "\n"
    p = subprocess.run([str(kernel)], input=wire, text=True, capture_output=True, check=True, timeout=60)
    result = json.loads(p.stdout)
    key = result["map"]
    if len(key) != 83 or any(type(v) is not int or not 0 <= v < 23 for v in key):
        raise ValueError("invalid native 83-label key")
    check_snapshot(result, key, train, weights, "train_")
    check_snapshot(result, key, hold, weights, "holdout_")
    rr = result["restart_results"]
    if len(rr) != RESTARTS:
        raise ValueError("native restart count mismatch")
    for item in rr:
        check_snapshot(item, item["map"], train, weights, "train_")
    winner = max(rr, key=lambda r: r["train_score"])
    if winner["map"] != key:
        raise ValueError("native selected map is not best fitting restart")
    return result


def assess(ciphers, plaintexts, planted_key, found_key):
    train_seen = sorted({x for body in ciphers[:6] for x in body})
    pred = ["".join(ALPHABET[found_key[x]] for x in body) for body in ciphers]
    fit_key_accuracy = sum(found_key[x] == planted_key[x] for x in train_seen) / len(train_seen)
    hold_positions = sum(map(len, plaintexts[6:]))
    hold_correct = sum(a == b for p, q in zip(plaintexts[6:], pred[6:]) for a, b in zip(p, q))
    return {"fit_observed_labels": len(train_seen), "fit_observed_key_accuracy": fit_key_accuracy,
            "holdout_character_accuracy": hold_correct / hold_positions,
            "exact_holdout_plaintext": pred[6:] == plaintexts[6:],
            "decoded": pred}


def main():
    if sys.flags.optimize:
        raise RuntimeError("run Python without optimization")
    xml = ROOT / "scratch/latin_caesar_source_v1/data__phi0448__phi001__phi0448.phi001.perseus-lat2.xml"
    kernel = ROOT / "scratch/prefix_language_native_v1/homophonic_anneal.exe"
    receipt = ROOT / "scratch/latin_caesar_source_v1/source_receipt.json"
    books = read_books(xml)
    weights, frequencies, distinct_quads = make_model(books)
    passages = [books[7][:n] for n in LENGTHS[:6]]
    at = 0
    passages = []
    for n in LENGTHS[:6]:
        passages.append(books[7][at:at+n]); at += n
    holdouts = []
    at = 0
    for n in LENGTHS[6:]:
        holdouts.append(books[8][at:at+n]); at += n
    plaintexts = passages + holdouts
    if [len(x) for x in plaintexts] != list(LENGTHS):
        raise ValueError("fixed passage lengths unavailable")
    if len(weights) != 23**4 or distinct_quads == 0:
        raise ValueError("bad model weights")
    allcases = []
    for seed in PLANT_SEEDS:
        planted, key, pool_sizes = plant(plaintexts, frequencies, seed)
        planted_run = run_native(kernel, weights, planted, seed + 2000000)
        planted_assessment = assess(planted, plaintexts, key, planted_run["map"])
        null, attempts = shuffle_null(planted, seed + 1000000)
        null_run = run_native(kernel, weights, null, seed + 2000000)
        allcases.append({"plant_seed": seed, "optimizer_seed": seed+2000000,
                         "shuffle_seed": seed+1000000, "pool_sizes": pool_sizes,
                         "fit_cipher_label_coverage": len({x for b in planted[:6] for x in b}),
                         "holdout_cipher_label_coverage": len({x for b in planted[6:] for x in b}),
                         "planted": {"native": planted_run, "assessment": planted_assessment},
                         "paired_shuffle": {"attempts_per_body": attempts, "native": null_run}})
    positives = [x["planted"]["assessment"] for x in allcases]
    status = "RECOVERY_THRESHOLD_MET" if all(x["holdout_character_accuracy"] >= .95 and
             x["fit_observed_key_accuracy"] >= .95 for x in positives) else "RECOVERY_THRESHOLD_NOT_MET"
    result = {"schema": "latin-native-homophone-calibration-v1", "status": status,
      "scope": {"calibration_only": True, "Eye_data_used": False, "private_fixture_used": False,
                "ninth_accessed": False, "score_is_heuristic": True},
      "normalization": {"alphabet": ALPHABET, "rule": "NFC uppercase; U->V; retain alphabet only; concatenate normalized p elements"},
      "source": {"xml": {"sha256": sha(xml)[0], "size_bytes": sha(xml)[1]},
                 "receipt": {"sha256": sha(receipt)[0], "size_bytes": sha(receipt)[1]},
                 "books_1_6_model": True, "book7_fit": True, "book8_holdout": True},
      "model": {"quad_table_entries": len(weights), "distinct_observed_quads": distinct_quads,
                "weight": "log(count+1)", "paragraph_boundaries": "concatenated for both model and passage streams"},
      "passages": {"book7_fit_lengths": list(LENGTHS[:6]), "book7_offset": 0,
                   "book8_holdout_lengths": list(LENGTHS[6:]), "book8_offset": 0,
                   "extraction": "consecutive windows after concatenating normalized paragraph content within each book"},
      "settings": {"plant_seeds": list(PLANT_SEEDS), "restarts": RESTARTS, "proposals_per_restart": PROPOSALS,
                   "optimizer_seed_offset": 2000000, "shuffle_seed_offset": 1000000,
                   "temperature_start": TEMP_START, "temperature_end": TEMP_END, "swap_probability": SWAP,
                   "criterion": "ALL three positives: held-out character accuracy >=0.95 AND fit-observed label key accuracy >=0.95; exact held-out reported separately"},
      "binary": {"sha256": sha(kernel)[0], "size_bytes": sha(kernel)[1]},
      "script": {"sha256": sha(__file__)[0], "size_bytes": sha(__file__)[1]},
      "cases": allcases,
      "exact_holdout_all_three": all(x["exact_holdout_plaintext"] for x in positives)}
    out = OUT / "result.json"
    with out.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=2)
        f.write("\n")
    print(json.dumps({"status": status, "result": str(out), "sha256": sha(out)[0]}, sort_keys=True))


if __name__ == "__main__":
    main()
