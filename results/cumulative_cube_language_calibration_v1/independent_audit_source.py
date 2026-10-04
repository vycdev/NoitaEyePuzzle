"""Independent source/model/plant/score core for the conditional 24-state calibration.

No producer, optimizer, Eye input, or prior numeric result is imported or read.
The frozen-result schema adapter will be connected only after the coordinator
marks the new producer and calibration result ready.
"""
from collections import Counter
import argparse
import hashlib
import json
import math
from pathlib import Path
import random
import re
import unicodedata
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
EN = ("English", "ABCDEFGHIJKLMNOPQRSTUVWXYZ ",
      "data/reference_texts/kalevala_english_pg5186.txt",
      "e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017", 870311)
FI = ("Finnish", "ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ",
      "data/reference_texts/kalevala_finnish_pg7000.txt",
      "23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631", 658382)
LATIN = ("Latin", "ABCDEFGHIKLMNOPQRSTVXYZ",
         "scratch/latin_caesar_source_v1/data__phi0448__phi001__phi0448.phi001.perseus-lat2.xml",
         "15ec3ef2a36352742ddb75d4f7da23a143899b6b60ee3a7ca3192d4917ca1568", 691991)
DEFAULT_LENGTHS = (110, 120, 100, 130, 115, 105, 125, 118)


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def read_pinned(path, expected_sha, expected_size):
    blob = Path(path).read_bytes()
    if len(blob) != expected_size or sha(blob) != expected_sha:
        raise ValueError(f"pinned public source identity mismatch: {path}")
    return blob


def pg_body(text):
    starts = list(re.finditer(r"^\*\*\* START OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$", text, re.M))
    ends = list(re.finditer(r"^\*\*\* END OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$", text, re.M))
    if len(starts) != 1 or len(ends) != 1 or starts[0].end() >= ends[0].start():
        raise ValueError("public text must have one ordered outer Gutenberg envelope")
    return text[starts[0].end():ends[0].start()]


def normalize_english_finnish(text, spaced_alphabet):
    """NFC uppercase; retain allowed letters/whitespace; collapse, then remove spaces."""
    text = unicodedata.normalize("NFC", unicodedata.normalize("NFC", text).upper())
    allowed = set(spaced_alphabet)
    kept = "".join(c if c in allowed else " " if c.isspace() else "" for c in text)
    return "".join(" ".join(kept.split()).split())


def load_english_finnish(spec):
    language, spaced_alphabet, rel, digest, size = spec
    blob = read_pinned(ROOT / rel, digest, size)
    text = normalize_english_finnish(pg_body(blob.decode("utf-8")), spaced_alphabet)
    if any(c not in spaced_alphabet[:-1] for c in text):
        raise ValueError("normalization left a codepoint outside the letter alphabet")
    return {"language": language, "alphabet": spaced_alphabet[:-1], "text": text,
            "source": {"path": rel, "sha256": digest, "size_bytes": size}}


def normalize_latin(text, alphabet=LATIN[1]):
    text = unicodedata.normalize("NFC", unicodedata.normalize("NFC", text).upper())
    text = text.replace("U", "V")
    return "".join(c for c in text if c in alphabet)


def load_latin(spec=LATIN):
    language, alphabet, rel, digest, size = spec
    blob = read_pinned(ROOT / rel, digest, size)
    root = ET.fromstring(blob)
    ns = {"t": "http://www.tei-c.org/ns/1.0"}
    edition = root.find("t:text/t:body/t:div", ns)
    if edition is None:
        raise ValueError("Latin TEI edition body is missing")
    books = {}
    for book in edition.findall("t:div[@subtype='book']", ns):
        number = int(book.attrib["n"])
        books[number] = "".join(normalize_latin("".join(p.itertext()), alphabet)
                                for p in book.findall(".//t:p", ns))
    if sorted(books) != list(range(1, 9)):
        raise ValueError("expected eight Caesar/Hirtius books")
    return {"language": language, "alphabet": alphabet, "books": books,
            "source": {"path": rel, "sha256": digest, "size_bytes": size}}


def english_finnish_model(text, alphabet, passage_lengths=DEFAULT_LENGTHS):
    """60/20/20 split with four-codepoint boundary buffers; LM uses prefix only."""
    n = len(text)
    cut1, cut2 = 3 * n // 5, 4 * n // 5
    lm = text[:cut1]
    fit_part, hold_part = text[cut1 + 4:cut2], text[cut2 + 4:]
    passages, offsets = [], []
    for part, lengths, split in ((fit_part, passage_lengths[:6], "fit"),
                                 (hold_part, passage_lengths[6:], "holdout")):
        at = 0
        for length in lengths:
            if at + length > len(part):
                raise ValueError("fixed passage extends beyond its partition")
            passages.append(part[at:at + length])
            offsets.append({"partition": split, "offset_in_partition": at, "length": length})
            at += length
    segments = (lm,)
    split_meta = {"cut1": cut1, "cut2": cut2, "buffer": 4,
                  "lm_codepoints": len(lm), "fit_partition_codepoints": len(fit_part),
                  "holdout_partition_codepoints": len(hold_part), "passages": offsets,
                  "quad_weight": "log(reference_count+1); unseen weight zero"}
    weights, qcounts = quad_weights(segments, alphabet)
    return {"lm_segments": segments, "fit_partition": fit_part, "holdout_partition": hold_part,
            "passages": passages, "split": split_meta, "quad_counts": qcounts,
            "weights": weights}


def latin_model(books, passage_lengths=DEFAULT_LENGTHS):
    """LM counts quads within books 1-6; passages are from books 7 and 8."""
    alphabet = LATIN[1]
    fit, hold = books[7], books[8]
    passages, offsets = [], []
    for book, lengths, split in ((7, passage_lengths[:6], "fit"),
                                 (8, passage_lengths[6:], "holdout")):
        text = books[book]
        at = 0
        for length in lengths:
            if at + length > len(text):
                raise ValueError(f"book {book} too short for passage menu")
            passages.append(text[at:at + length])
            offsets.append({"book": book, "offset": at, "length": length, "partition": split})
            at += length
    weights, qcounts = quad_weights(tuple(books[i] for i in range(1, 7)), alphabet)
    split_meta = {"model_books": [1,2,3,4,5,6], "fit_book": 7, "fit_offset": 0,
                  "holdout_book": 8, "holdout_offset": 0,
                  "passages": ([{"partition": "fit", "offset_in_partition": sum(passage_lengths[:i]), "length": n}
                                for i, n in enumerate(passage_lengths[:6])] +
                               [{"partition": "holdout", "offset_in_partition": sum(passage_lengths[6:6+i]), "length": n}
                                for i, n in enumerate(passage_lengths[6:])]),
                  "distinct_observed_quads": len(qcounts)}
    return {"lm_segments": tuple(books[i] for i in range(1, 7)), "fit_partition": fit,
            "holdout_partition": hold, "passages": passages, "split": split_meta,
            "quad_counts": qcounts, "weights": weights}


def quad_weights(segments, alphabet):
    size = len(alphabet)
    index = {c: i for i, c in enumerate(alphabet)}
    qcounts = Counter()
    for segment in segments:
        for i in range(len(segment)-3):
            qcounts[segment[i:i+4]] += 1
    weights = [0.0] * size**4
    for quad, count in qcounts.items():
        a, b, c, d = map(index.__getitem__, quad)
        weights[((a * size + b) * size + c) * size + d] = math.log(count + 1.0)
    return weights, qcounts


def balanced_plant(plaintexts, alphabet, state_count, seed):
    """Deterministic frequency-balanced shared homophone map over latent states."""
    rng = random.Random(seed)
    counts = Counter("".join(plaintexts[:6]))
    chars = sorted(counts)
    if len(chars) > state_count or not set("".join(plaintexts[6:])) <= set(chars):
        raise ValueError("plant needs no more fit characters than states and no unseen holdout char")
    sizes = {c: 1 for c in chars}
    while sum(sizes.values()) < state_count:
        eligible = [c for c in chars if sizes[c] < counts[c]]
        if not eligible:
            raise ValueError("not enough repeated fit characters to allocate all states")
        c = max(eligible, key=lambda x: (counts[x] / (sizes[x] + 1), -ord(x)))
        sizes[c] += 1
    cards = list(range(state_count))
    rng.shuffle(cards)
    key = [None] * state_count
    pools, at = {}, 0
    for c in chars:
        pools[c] = cards[at:at+sizes[c]]
        at += sizes[c]
        for state in pools[c]:
            key[state] = alphabet.index(c)
    if at != state_count or any(x is None for x in key):
        raise ValueError("balanced plant failed complete state map")
    used = Counter()
    bodies = []
    for text in plaintexts:
        body = []
        for c in text:
            least = min(used[s] for s in pools[c])
            body.append(rng.choice([s for s in pools[c] if used[s] == least]))
            used[body[-1]] += 1
        bodies.append(body)
    decoded = ["".join(alphabet[key[s]] for s in body) for body in bodies]
    if decoded != plaintexts:
        raise ValueError("balanced plant key does not recover source passages")
    fit_seen = set(s for body in bodies[:6] for s in body)
    if fit_seen != set(range(state_count)):
        raise ValueError("fit passages failed to cover all latent states")
    return bodies, key, sizes


def count_shuffle(bodies, seed, no_repeat=False, max_attempts=10000):
    rng, result, attempts = random.Random(seed), [], []
    for body in bodies:
        if not no_repeat:
            candidate = list(body)
            rng.shuffle(candidate)
            result.append(candidate)
            attempts.append(1)
            if Counter(candidate) != Counter(body):
                raise ValueError("per-body shuffle changed state counts")
            continue
        for attempt in range(1, max_attempts + 1):
            candidate = list(body)
            rng.shuffle(candidate)
            if all(a != b for a, b in zip(candidate, candidate[1:])):
                result.append(candidate)
                attempts.append(attempt)
                break
        else:
            raise ValueError("fixed constrained-shuffle cap exhausted")
    return result, attempts


def direct_score(bodies, key, alphabet, weights):
    size = len(alphabet)
    counts = [0] * size
    quad_sum = 0.0
    windows = positions = 0
    for body in bodies:
        plain = [key[state] for state in body]
        positions += len(plain)
        for x in plain:
            counts[x] += 1
        for i in range(len(plain)-3):
            a, b, c, d = plain[i:i+4]
            quad_sum += weights[((a*size+b)*size+c)*size+d]
            windows += 1
    entropy = -sum((n/positions)*math.log(n/positions) for n in counts if n)/math.log(size) if positions else 0.0
    return {"quad_sum": quad_sum, "entropy": entropy, "score": quad_sum*entropy,
            "counts": counts, "positions": positions, "windows": windows}


def recovery_metrics(bodies, plaintexts, planted_key, found_key, alphabet):
    if len(found_key) != len(planted_key):
        raise ValueError("state-map cardinality mismatch")
    fit_states = set(s for body in bodies[:6] for s in body)
    hold_states = set(s for body in bodies[6:] for s in body)
    decoded = ["".join(alphabet[found_key[s]] for s in body) for body in bodies]
    compared = [(x, y) for a, b in zip(plaintexts[6:], decoded[6:]) for x, y in zip(a, b)]
    correct = sum(x == y for x, y in compared)
    return {"fit_distinct_states": len(fit_states), "holdout_distinct_states": len(hold_states),
            "holdout_only_states": sorted(hold_states-fit_states),
            "holdout_unseen_state_positions": sum(s not in fit_states for b in bodies[6:] for s in b),
            "fit_observed_state_key_accuracy": sum(found_key[s] == planted_key[s] for s in fit_states)/len(fit_states) if fit_states else None,
            "all_observed_state_key_accuracy": sum(found_key[s] == planted_key[s] for s in fit_states|hold_states)/len(fit_states|hold_states) if fit_states|hold_states else None,
            "holdout_character_accuracy": correct/len(compared) if compared else None,
            "exact_holdout_text": decoded[6:] == plaintexts[6:], "decoded": decoded}


def earliest_best_fit(restarts):
    """First restart wins score ties; holdout scores do not participate."""
    if not restarts:
        raise ValueError("missing restart maps")
    return max(enumerate(restarts), key=lambda item: (item[1]["train_score"], -item[0]))[1]


def close_score(got, expected, rel=1e-9, abs_tol=1e-8):
    return math.isclose(float(got), float(expected), rel_tol=rel, abs_tol=abs_tol)


def adapt_and_audit(result_path, started_path, output_path):
    """Independently audit the explicitly supplied, newly completed calibration."""
    result_path, started_path = Path(result_path).resolve(), Path(started_path).resolve()
    result = json.loads(result_path.read_text(encoding="utf-8"))
    started = json.loads(started_path.read_text(encoding="utf-8"))
    if result.get("schema") != "cumulative-cube-language-calibration-v1":
        raise ValueError("unexpected result schema")
    settings = result.get("settings")
    if started.get("calibration_settings") != settings or started.get("authorities") != result.get("authorities"):
        raise ValueError("STARTED/result authority or settings mismatch")
    expected_lengths = (98, 102, 117, 101, 136, 123, 118, 119)
    if tuple(settings.get("lengths", ())) != expected_lengths or settings.get("alphabet_states") != 24:
        raise ValueError("calibration settings differ from assigned fixed menu")
    if result.get("scope", {}).get("eye_input_used") is not False:
        raise ValueError("result does not declare synthetic-only scope")
    if result.get("scope", {}).get("ninth_accessed") is not False:
        raise ValueError("result does not explicitly preserve the no-ninth boundary")
    if result.get("status") != "RECOVERY_THRESHOLD_MET":
        raise ValueError("producer did not report the nine-positive threshold met")

    refs = {"English": EN, "Finnish": FI, "Latin": LATIN}
    loaded = {"English": load_english_finnish((EN[0], EN[1], EN[2], EN[3], EN[4])),
              "Finnish": load_english_finnish((FI[0], FI[1], FI[2], FI[3], FI[4]))}
    latin = load_latin()
    models = {}
    for name in ("English", "Finnish"):
        src = loaded[name]
        models[name] = english_finnish_model(src["text"], src["alphabet"], expected_lengths)
    models["Latin"] = latin_model(latin["books"], expected_lengths)
    alphabets = {"English": EN[1][:-1], "Finnish": FI[1][:-1], "Latin": LATIN[1]}
    plaintexts = {name: models[name]["passages"] for name in models}
    language_rows = {x["language"]: x for x in result.get("languages", [])}
    if set(language_rows) != set(models):
        raise ValueError("language model metadata missing or duplicated")
    for name, row in language_rows.items():
        if row.get("alphabet") != alphabets[name] or row.get("model_split") != models[name]["split"]:
            raise ValueError(f"independent normalization/split differs for {name}")
        if row.get("reference", {}).get("sha256") != refs[name][3]:
            raise ValueError(f"pinned source binding differs for {name}")
        result_ref_path = Path(row.get("reference", {}).get("path", ""))
        expected_ref_path = (ROOT / refs[name][2]).resolve()
        if result_ref_path.resolve() != expected_ref_path:
            raise ValueError(f"reference path binding differs for {name}")
    authority_hashes = {x.get("sha256") for x in result.get("authorities", [])}
    if any(refs[name][3] not in authority_hashes for name in refs):
        raise ValueError("one or more pinned public sources are absent from authority hashes")
    # The E/F model sees only prefix [0, cut1); fit and holdout are separately
    # buffered partitions. Latin uses complete disjoint books for model/fit/holdout.
    split_checks = {}
    for name in ("English", "Finnish"):
        meta = models[name]["split"]
        total = len(loaded[name]["text"])
        if not (0 <= meta["cut1"] < meta["cut1"]+4 <= meta["cut2"] < meta["cut2"]+4 <= total):
            raise ValueError(f"language partition overlap for {name}")
        split_checks[name] = {"lm_range": [0, meta["cut1"]],
                              "fit_range": [meta["cut1"]+4, meta["cut2"]],
                              "holdout_range": [meta["cut2"]+4, total], "nonoverlap": True}
    split_checks["Latin"] = {"lm_books": [1,2,3,4,5,6], "fit_book": 7,
                             "holdout_book": 8, "nonoverlap": True}

    artifacts = result.get("case_artifacts", [])
    expected_names = {f"cal_{li}_{rep}_{kind}.json" for li in range(3) for rep in range(3)
                      for kind in ("positive", "state_shuffle")}
    if set(artifacts) != expected_names or len(artifacts) != len(expected_names):
        raise ValueError("case artifact set is not the frozen 18-case menu")
    case_dir = result_path.parent
    positive_by_key = {}
    case_checks = []
    for lang_i, name in enumerate(("English", "Finnish", "Latin")):
        alpha, plain = alphabets[name], plaintexts[name]
        for rep in range(3):
            seed = 860500 + 1000*lang_i + rep
            plant, planted_key, pool_sizes = balanced_plant(plain, alpha, 24, seed)
            shuffled = [list(x) for x in plant]
            rng = random.Random(seed + 1000000)
            for body in shuffled:
                rng.shuffle(body)
            for kind, expected_bodies in (("positive", plant), ("state_shuffle", shuffled)):
                filename = f"cal_{lang_i}_{rep}_{kind}.json"
                record = json.loads((case_dir / filename).read_text(encoding="utf-8"))
                if record.get("language") != name or record.get("language_index") != lang_i or record.get("replicate") != rep:
                    raise ValueError(f"case identity mismatch in {filename}")
                if record.get("seed") != seed or record.get("optimizer_seed") != seed + 2000000:
                    raise ValueError(f"seed mismatch in {filename}")
                if record.get("state_bodies") != expected_bodies:
                    raise ValueError(f"independently regenerated bodies differ in {filename}")
                key = record.get("native_map_83")
                if (not isinstance(key, list) or len(key) != 83 or
                    any(type(x) is not int or not 0 <= x < len(alpha) for x in key)):
                    raise ValueError(f"invalid state map in {filename}")
                native = record.get("native", {})
                restarts = native.get("restart_results", [])
                if len(restarts) != 12:
                    raise ValueError(f"expected 12 restart maps in {filename}")
                fit_expected = direct_score(expected_bodies[:6], key, alpha, models[name]["weights"])
                hold_expected = direct_score(expected_bodies[6:], key, alpha, models[name]["weights"])
                checks = record.get("score_checks", {})
                for part, expected in (("fit", fit_expected), ("holdout", hold_expected)):
                    for field in ("score", "quad_sum", "entropy", "counts"):
                        if field not in checks.get(part, {}):
                            raise ValueError(f"missing {part} score component {field} in {filename}")
                        got = checks[part][field]
                        if field == "counts":
                            if got != expected[field]:
                                raise ValueError(f"independent {part} counts differ in {filename}")
                        elif not close_score(got, expected[field]):
                            raise ValueError(f"independent {part} {field} differs in {filename}")
                # Producer uses its base helper's equivalent normalized score.
                for part, expected in (("train", fit_expected), ("holdout", hold_expected)):
                    for field, want in (("score", expected["score"]), ("quad_sum", expected["quad_sum"]), ("entropy", expected["entropy"])):
                        got = native.get(f"{part}_{field}")
                        if got is not None and not close_score(got, want):
                            raise ValueError(f"selected {part} {field} mismatch in {filename}")
                    for field in ("positions", "windows"):
                        if native.get(f"{part}_{field}") != expected[field]:
                            raise ValueError(f"selected {part} {field} mismatch in {filename}")
                restart_scores = []
                for ri, restart in enumerate(restarts):
                    rkey = restart.get("map")
                    if not isinstance(rkey, list) or len(rkey) != 83 or any(type(x) is not int or not 0 <= x < len(alpha) for x in rkey):
                        raise ValueError(f"invalid restart map {ri} in {filename}")
                    recomputed = direct_score(expected_bodies[:6], rkey, alpha, models[name]["weights"])
                    if not close_score(restart.get("train_score"), recomputed["score"]):
                        raise ValueError(f"restart fit score mismatch {ri} in {filename}")
                    restart_scores.append(float(restart["train_score"]))
                best = max(range(12), key=lambda i: (restart_scores[i], -i))
                if key != restarts[best]["map"]:
                    raise ValueError(f"native map is not earliest best-fit restart in {filename}")
                decoded = ["".join(alpha[key[s]] for s in body) for body in expected_bodies]
                if record.get("decoded_full_bodies") != decoded:
                    raise ValueError(f"independent decoded texts differ in {filename}")
                covfit = len({s for b in expected_bodies[:6] for s in b})
                covhold = len({s for b in expected_bodies[6:] for s in b})
                if record.get("coverage") != {"distinct_fit_states": covfit, "distinct_holdout_states": covhold}:
                    raise ValueError(f"label coverage mismatch in {filename}")
                if kind == "positive":
                    if record.get("planted_plaintext_bodies") != plain or record.get("planted_state_key_24") != planted_key:
                        raise ValueError(f"plant key/plaintext mismatch in {filename}")
                    if record.get("plant_pool_sizes") != pool_sizes:
                        raise ValueError(f"plant pool allocation mismatch in {filename}")
                    recovery = record.get("recovery", {})
                    fit_states = sorted({s for b in plant[:6] for s in b})
                    held_chars = sum(map(len, plain[6:]))
                    char_acc = sum(a == b for p, q in zip(plain[6:], decoded[6:]) for a, b in zip(p, q))/held_chars
                    key_acc = sum(key[s] == planted_key[s] for s in fit_states)/len(fit_states)
                    if (recovery.get("fit_observed_states") != len(fit_states) or
                        not close_score(recovery.get("held_character_accuracy"), char_acc) or
                        not close_score(recovery.get("fit_seen_key_accuracy"), key_acc) or
                        recovery.get("exact_heldout_bodies") != (decoded[6:] == plain[6:]) or
                        recovery.get("decoded_full_bodies") != decoded):
                        raise ValueError(f"recovery metrics differ in {filename}")
                    positive_by_key[(lang_i, rep)] = {"held_character_accuracy": char_acc,
                        "fit_seen_key_accuracy": key_acc, "all_24_states_seen_in_fit": covfit == 24,
                        "exact_heldout_bodies": decoded[6:] == plain[6:], "artifact": filename}
                case_checks.append({"artifact": filename, "winner_restart_index": best,
                                    "fit_score": fit_expected["score"], "holdout_score": hold_expected["score"],
                                    "fit_states": covfit, "holdout_states": covhold})
    summaries = result.get("positive_summaries", [])
    expected_summaries = [dict(language=name, language_index=li, replicate=rep, **positive_by_key[(li, rep)])
                          for li, name in enumerate(("English", "Finnish", "Latin")) for rep in range(3)]
    for row in expected_summaries:
        row["fit_alphabet_size"] = len(set("".join(plaintexts[row["language"]][:6])))
    if summaries != expected_summaries:
        raise ValueError("positive summary rows differ from independently recomputed metrics")
    if not all(row["held_character_accuracy"] >= .95 and row["fit_seen_key_accuracy"] >= .95 and
               row["all_24_states_seen_in_fit"] for row in expected_summaries):
        raise ValueError("independently recomputed nine-positive threshold fails")
    output = {"schema": "cube-language-calibration-independent-audit-v1", "status": "PASS",
              "result_path": str(result_path), "started_path": str(started_path),
              "result_sha256": sha(result_path.read_bytes()), "started_sha256": sha(started_path.read_bytes()),
              "scope": "synthetic calibration only; no Eye input or native optimizer rerun",
              "source_bindings": {name: {"path": refs[name][2], "sha256": refs[name][3],
                                           "size_bytes": refs[name][4]} for name in refs},
              "partition_checks": split_checks,
              "same_source_repetition_limitation": "three plants per language reuse the same pinned source model and disjoint fit/hold passages; plants are not independent source texts",
              "languages": list(models), "positive_cases": len(positive_by_key),
              "case_artifacts_checked": len(case_checks), "restart_maps_checked": len(case_checks)*12,
              "cases": case_checks, "independent_positive_summaries": expected_summaries}
    Path(output_path).write_text(json.dumps(output, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--result", type=Path, required=True)
    ap.add_argument("--started", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    adapt_and_audit(args.result, args.started, args.output)


if __name__ == "__main__":
    main()
