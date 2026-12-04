"""Independent dense replay of W228, including encoder and revealed grades."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from math import fsum, log2, sqrt
from pathlib import Path
import hashlib
import json
import re
import subprocess
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[3]
BULK = ROOT / "generated/work_W228"
RESULTS = ROOT / "results/work/W228"
SIZE = 83
TIE = 1e-12
MENUS = ("2", "4", "8")
VOCABULARIES = {
    "EN": ("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "AEIOU"),
    "FI": ("ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖ", "AEIOUYÄÖ"),
}


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def corpus(path, language, names):
    alphabet, _ = VOCABULARIES[language]
    normalized = unicodedata.normalize("NFC", path.read_text(encoding="utf-8-sig"))
    marker = re.compile(r"RUNE ([IVXL]+)\." if language == "EN" else r"[A-ZÄÖ][a-zäö]+ runo")
    lists = []
    omit_title = False
    for line in normalized.splitlines():
        stripped = line.strip()
        if line == "EPILOGUE" or stripped.startswith("*** END OF THE PROJECT GUTENBERG EBOOK"):
            break
        match = marker.fullmatch(stripped)
        if match and (language == "EN" or 2 <= len(line) - len(line.lstrip(" ")) <= 4):
            if language == "EN":
                assert match[1] == names[len(lists)]
            lists.append([])
            omit_title = language == "EN"
        elif lists and stripped:
            if omit_title:
                omit_title = False
                continue
            lists[-1].extend(alphabet.index(c) for c in line.upper() if c in alphabet)
    assert len(lists) == len(names)
    return dict(zip(names, lists))


def context_vectors(bodies, period, successor):
    planes = [defaultdict(lambda: [0] * SIZE) for _ in range(period)]
    for body in bodies:
        for index, (first, second) in enumerate(zip(body, body[1:])):
            node, neighbor, at = (first, second, index) if successor else (second, first, index + 1)
            planes[at % period][node][neighbor] += 1
    return planes


def dense_js(first, second, plus_one=True, support=None):
    columns = range(SIZE) if support is None else support
    prior = int(plus_one)
    a = [first[index] + prior for index in columns]
    b = [second[index] + prior for index in columns]
    sa, sb = sum(a), sum(b)
    if all(x * sb == y * sa for x, y in zip(a, b)):
        return 0.0
    bits = []
    for x, y in zip(a, b):
        joint = x * sb + y * sa
        if joint == 0:
            continue
        if x:
            bits.append(x / sa * log2(2 * x * sb / joint))
        if y:
            bits.append(y / sb * log2(2 * y * sa / joint))
    return sqrt(max(0.0, fsum(bits) / 2))


def replay_clusters(rows, support=None, plus_one=True):
    labels = sorted(rows)
    if len(labels) < 2:
        return dict.fromkeys(labels, 0), labels
    table = {(a, a): 0.0 for a in labels}
    for a, b in combinations(labels, 2):
        table[a, b] = table[b, a] = dense_js(rows[a], rows[b], plus_one, support)
    pairs = list(combinations(labels, 2))
    largest = max(table[pair] for pair in pairs)
    current = next(pair for pair in pairs if table[pair] >= largest - TIE)
    for _ in range(128):
        roles = {
            label: 0 if table[label, current[0]] <= table[label, current[1]] + TIE else 1
            for label in labels
        }
        next_pair = list(current)
        for group in range(2):
            members = [label for label in labels if roles[label] == group]
            if members:
                candidates = [(label, fsum(table[label, member] for member in members)) for label in members]
                best = min(value for _, value in candidates)
                next_pair[group] = min(label for label, value in candidates if value <= best + TIE)
        if set(next_pair) == set(current):
            return roles, list(current)
        current = tuple(sorted(next_pair))
    raise AssertionError("Independent medoids failed to converge")


def replay_period(packet, period, support_rule=None):
    incoming_end, outgoing_end = packet["split"]
    bodies = packet["bodies"]
    views = [
        context_vectors(bodies[:incoming_end], period, False),
        context_vectors(bodies[incoming_end:outgoing_end], period, True),
    ]
    tested = [
        {label for body in bodies[outgoing_end:] for label in body[phase::period]}
        for phase in range(period)
    ]
    anchors = packet["anchors"][str(period)]
    phases, agreement, baseline, count = [], 0, 0, 0
    for phase in range(period):
        models = []
        for view in views:
            rows = view[phase]
            support = (
                [i for i in range(SIZE) if any(row[i] for row in rows.values())]
                if support_rule == "active" else None
            )
            models.append(replay_clusters(rows, support, support_rule != "unsmoothed"))
        (first, m1), (second, m2) = models
        intersect = sorted(set(first) & set(second))
        eligible = [
            glyph for glyph in intersect if glyph in tested[phase]
            and min(sum(view[phase][glyph]) for view in views) >= 3
        ]
        same = sum(first[glyph] == second[glyph] for glyph in intersect)
        flip = int(same < len(intersect) - same)
        anchor = anchors[phase]
        sign = int(anchor is not None and not first[anchor])
        incoming = [[label, first[label] ^ sign] for label in first]
        outgoing = [[label, second[label] ^ sign ^ flip] for label in second]
        agreements = sum(first[glyph] == second[glyph] ^ flip for glyph in eligible)
        from_first = Counter(first[glyph] for glyph in eligible)
        from_second = Counter(second[glyph] for glyph in eligible)
        count += len(eligible)
        agreement += agreements
        baseline += max(from_first[0], from_first[1], from_second[0], from_second[1])
        phases.append({"medoids": [m1, m2], "incoming": incoming, "outgoing": outgoing,
                       "align": flip, "signed": anchor is not None, "eligible": eligible})
    return {"score": str(Fraction(agreement - baseline, count)) if count else None,
            "eligible": count, "agreements": agreement, "majority": baseline, "phases": phases}


def audit_encryption(packet, truth, verses):
    arm, period = truth["arm"], truth["period"]
    charts = truth["charts"]
    assert len(charts) == (SIZE if arm == "history" else period)
    assert all(len(chart) == SIZE and set(chart) == set(range(SIZE)) for chart in charts)
    inverse = [{glyph: letter for letter, glyph in enumerate(chart)} for chart in charts]
    observations = 0
    seen = defaultdict(list)
    for source, cipher, row in zip(truth["source"], packet["bodies"], truth["bodies"]):
        rune, start, stop = row["window"]
        orig = verses[rune][start:stop]
        assert len(orig) == len(source) == len(cipher)
        assert all(stop <= lo or start >= hi for lo, hi in seen[rune])
        seen[rune].append((start, stop))
        if arm in ("order", "residue"):
            assert Counter(orig) == Counter(source)
        else:
            assert orig == source
        assert all(a != b for a, b in zip(cipher, cipher[1:]))
        plain_replay, cipher_replay = [], []
        for pos, (glyph, letter) in enumerate(zip(cipher, source)):
            if arm == "history":
                decode_chart = cipher[pos - period] if pos >= period else row["history"][pos]
                encode_chart = cipher_replay[pos - period] if pos >= period else row["history"][pos]
            else:
                decode_chart = encode_chart = pos % period
            plain_replay.append(inverse[decode_chart][glyph])
            cipher_replay.append(charts[encode_chart][letter])
        assert plain_replay == source and cipher_replay == cipher
        observations += len(cipher)
    return observations


def audit_anchors(packet, truth):
    alphabet, vowels = VOCABULARIES[truth["language"]]
    incoming = packet["split"][0]
    for phase_count, anchors in packet["anchors"].items():
        period = int(phase_count)
        for phase, observed in enumerate(anchors):
            letters = [
                (p[i], c[i]) for p, c in zip(truth["source"][:incoming], packet["bodies"][:incoming])
                for i in range(phase or period, len(p), period) if alphabet[p[i]] in vowels
            ]
            counter = Counter(letter for letter, _ in letters)
            favorite = sorted(counter, key=lambda a: (-counter[a], a))[:1]
            viable = [glyph for letter, glyph in letters if letter in favorite]
            assert observed == (viable[0] if viable else None)


def role_weights(packet, truth, fit):
    alphabet, vowels = VOCABULARIES[truth["language"]]
    withheld_start = packet["split"][1]
    period = truth["period"]
    bins = defaultdict(Counter)
    fits = fit["phases"]
    for plain, cipher in zip(truth["source"][withheld_start:], packet["bodies"][withheld_start:]):
        for i, glyph in enumerate(cipher):
            phase = i % period
            if glyph in fits[phase]["eligible"]:
                bins[phase, glyph][int(alphabet[plain[i]] in vowels)] += 1
    return {
        key: tuple(Fraction(counts[role], sum(counts.values())) for role in (0, 1))
        for key, counts in bins.items()
    }


def replay_accuracy(packet, truth, fit):
    weights = role_weights(packet, truth, fit)
    totals = [sum((pair[r] for pair in weights.values()), Fraction()) for r in range(2)]
    if not all(totals) or any(row["eligible"] and not row["signed"] for row in fit["phases"]):
        return None
    accuracies, correct = [], []
    for field in ("incoming", "outgoing"):
        rates = [Fraction(), Fraction()]
        for phase, row in enumerate(fit["phases"]):
            for glyph, role in row[field]:
                if (phase, glyph) in weights:
                    rates[role] += weights[phase, glyph][role]
        correct.append(list(map(str, rates)))
        accuracies.append(sum(value / total for value, total in zip(rates, totals)) / 2)
    return {"by_view": list(map(str, accuracies)), "mean": str(sum(accuracies) / 2),
            "role_weights": list(map(str, totals)), "correct": correct}


def max_score(rebuilt):
    ranked = sorted((Fraction(fit["score"]), int(period))
                    for period, fit in rebuilt.items() if fit["score"] is not None)
    if not ranked:
        return None, []
    high = ranked[-1][0]
    return high, sorted(period for score, period in ranked if score == high)


def run():
    started, clock = utc(), time.perf_counter()
    cutoff = read(RESULTS / "CUTOFF.json")
    blind_grade = read(RESULTS / "BLIND.json")
    grouped = defaultdict(list)
    counts = {}
    for split, seal_name in (("development", "DEVELOPMENT_SEAL.json"), ("blind", "BLIND_SEAL.json")):
        generation = read(BULK / f"{split}_generation.json")
        paths = {part: BULK / f"{split}_{part}.json" for part in ("inputs", "answers", "predictions")}
        seal = read(RESULTS / seal_name)
        for part, field in (("inputs", "input_sha256"), ("answers", "generator_answer_commitment"),
                            ("predictions", "predictions_sha256")):
            assert sha(paths[part]) == seal[field]
        if split == "development":
            assert sha(RESULTS / seal_name) == cutoff["development_seal_sha256"]
            development_runes = generation["runes"]
            blind_runes = read(BULK / "blind_generation.json")["runes"]
            poems = {}
            for language, source in generation["source"].items():
                path = ROOT / source["path"]
                assert sha(path) == source["sha256"]
                poems[language] = corpus(path, language, development_runes + blind_runes)
        raw_data = {part: read(path) for part, path in paths.items()}
        letters = fitted = bins = capped = 0
        trio = defaultdict(dict)
        for key, packet in raw_data["inputs"].items():
            truth, recorded = (raw_data[part][key] for part in ("answers", "predictions"))
            if packet is None:
                assert recorded is None and "issue" in truth
                capped += 1
                if split == "development" and truth["arm"] != "phase":
                    grouped[f'{truth["language"]}_{truth["arm"]}'].append("-1")
                elif split == "blind":
                    assert blind_grade["cases"][key]["issue"] == truth["issue"]
                continue
            assert recorded is not None
            letters += audit_encryption(packet, truth, poems[truth["language"]])
            assert all(row["window"][0] in generation["runes"] for row in truth["bodies"])
            audit_anchors(packet, truth)
            reconstructed = {p: replay_period(packet, int(p)) for p in MENUS}
            assert reconstructed == recorded, (split, key)
            fitted += len(reconstructed)
            bins += sum(fit["eligible"] for fit in reconstructed.values())
            score, winners = max_score(reconstructed)
            lang, arm, base = truth["language"], truth["arm"], truth["period"]
            trio[lang, base, truth["trio"]][arm] = truth
            if split == "development" and arm != "phase":
                grouped[f"{lang}_{arm}"].append(str(score) if score is not None else "-1")
            if split == "blind":
                observed = blind_grade["cases"][key]
                assert observed["winners"] == winners
                at_true = reconstructed[str(base)]
                accuracy = replay_accuracy(packet, truth, at_true)
                assert observed["accuracy_at_true_period"] == accuracy
                flagged = (len(winners) == 1 and reconstructed[str(winners[0])]["eligible"] >= 12
                           and score > Fraction(blind_grade["cutoff"]))
                credit = (arm == "phase" and winners == [base] and at_true["eligible"] >= 12
                          and accuracy is not None and Fraction(accuracy["mean"]) >= Fraction(7, 10))
                assert observed["flag"] == flagged and observed["credit"] == credit
        for arms in trio.values():
            assert arms["phase"]["charts"] == arms["order"]["charts"]
            assert arms["phase"]["source"] == arms["history"]["source"]
            assert all(phase["window"] == history["window"] == order["window"] and
                       Counter(plain) == Counter(shuffled)
                       for phase, history, order, plain, shuffled in zip(
                           *(arms[a]["bodies"] for a in ("phase", "history", "order")),
                           arms["phase"]["source"], arms["order"]["source"]))
        counts[split] = {"letters": letters, "fits": fitted, "eligible_bins": bins, "complete_trios": len(trio), "capped_packets": capped}
    assert dict(grouped) == cutoff["group_maxima"]
    quantiles = {group: sorted(map(Fraction, values))[-2] for group, values in grouped.items()}
    assert max(quantiles.values()) == Fraction(cutoff["cutoff_strictly_greater_than"])
    receipt = {"start_utc": started, "end_utc": utc(), "elapsed_seconds": time.perf_counter() - clock,
               "independent_script_sha256": sha(Path(__file__)),
               "cutoff": cutoff["cutoff_strictly_greater_than"], "counts": counts}
    with (RESULTS / "REPLAY.json").open("x") as file:
        json.dump(receipt, file, indent=2)
        file.write("\n")
    print(receipt, flush=True)


if __name__ == "__main__":
    run()
