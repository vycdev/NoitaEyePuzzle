"""Verify the frozen W133 source windows and packet commitments after grading."""

from collections import Counter
import importlib
import re
from tempfile import TemporaryDirectory
import unicodedata
from unittest.mock import patch
from pathlib import Path

from packets import BOOKS, GENERATED, LENGTH, PREFIX, ROOT, RESULTS, digest, dump, generate, load, make_tiny


COHORTS = {
    "base": "plant", "phase": "plant", "crib": "plant", "inverse": "plant",
    "overlap": "zero", "inverse_alias": "plant", "slopes": "plant", "full_slopes": "plant",
    "repair": "clean",
}
EN = "XXI XXII XXIII XXIV XXV XXVI XXVII XXVIII XXIX XXX XXXI".split()
FI = (
    "Yhdeskolmatta Kahdeskolmatta Kolmaskolmatta Neljäskolmatta Viideskolmatta "
    "Kuudeskolmatta Seitsemäskolmatta Kahdeksaskolmatta Yhdeksäskolmatta "
    "Kolmaskymmenes Yhdesneljättä"
).split()


def source_index(edition):
    filename, expected_hash, _ = BOOKS[edition]
    path = ROOT / "data/reference_texts" / filename
    assert digest(path) == expected_hash
    lines = unicodedata.normalize("NFC", path.read_text(encoding="utf-8")).splitlines()
    if edition == "EN":
        expression = re.compile(r"RUNE (" + "|".join(EN) + r")\.")
        headings = EN
    else:
        expression = re.compile(r"(" + "|".join(FI) + r") runo")
        headings = FI
    segments = {}
    current = None
    title = False
    for line_no, line in enumerate(lines, start=1):
        matched = expression.fullmatch(line.strip())
        if matched:
            current = headings.index(matched.group(1)) + 21
            if current > 30:
                break
            assert current not in segments
            segments[current] = []
            title = edition == "EN"
            continue
        if current is None or not line.strip():
            continue
        if title:
            title = False
            continue
        for character in line.upper():
            if "A" <= character <= "Z":
                rank = ord(character) - ord("A")
            elif edition == "FI" and character in "ÅÄÖ":
                rank = {"Å": 26, "Ä": 27, "Ö": 28}[character]
            else:
                continue
            segments[current].append((rank % 4, line_no))
    assert sorted(segments) == list(range(21, 31))
    return segments


def reproduce_packets():
    checked = {}
    with TemporaryDirectory(prefix="replay_", dir=GENERATED) as path:
        directory = Path(path)
        public = directory / "public.json"
        answers = directory / "answers.json"
        for cohort in COHORTS:
            if cohort == "base":
                public_cases, evaluator = generate()
                dump(public, public_cases)
                dump(answers, evaluator)
            else:
                module = importlib.import_module(cohort)
                with patch.multiple(module, PUBLIC=public, ANSWERS=answers):
                    module.generate()
            checked[cohort] = {
                "public_sha256": digest(public), "answers_sha256": digest(answers),
            }
            assert public.read_bytes() == (GENERATED / f"{cohort}.public.json").read_bytes()
            assert answers.read_bytes() == (GENERATED / f"{cohort}.answers.json").read_bytes()
        tiny = directory / "tiny.json"
        dump(tiny, list(make_tiny()))
        assert tiny.read_bytes() == (GENERATED / "tiny.public.json").read_bytes()
        return checked, digest(tiny)


def compare_base_gauges(public, forecasts, answers):
    correct = 0
    for packet in public:
        if packet["arm"] != "plant":
            continue
        case = packet["case"]
        actual = answers[case]
        q = packet["q"]
        declared = list(dict.fromkeys(glyph for window in packet["windows"] for glyph in window["seen"]))
        x, y = [actual["chart"][glyph] for glyph in declared[:2]]
        scale = pow((y - x) % q, -1, q)
        true_chart = {glyph: scale * (actual["chart"][glyph] - x) % q for glyph in declared}
        secret = [scale * r % q for r in actual["selectors"]]
        secret.extend(scale * (v - x) % q for v in actual["resets"])
        outcome = forecasts["packets"][f"{case}/plant"]["models"]["joint"]
        assert outcome["status"] == "SAT"
        for witness in outcome["witnesses"]:
            assert witness["selectors_and_resets"] == secret
            assert dict(witness["partial_chart"]) == true_chart
        for forecast, true in zip(outcome["forecasts"], actual["emissions"]):
            assert len(forecast) == len(true) - PREFIX
            for prediction, label in zip(forecast, true[PREFIX:]):
                assert prediction is None or prediction == label
                correct += prediction is not None
    return correct


def audit():
    books = {edition: source_index(edition) for edition in BOOKS}
    seen = {edition: {} for edition in BOOKS}
    all_projected = set()
    receipt = {}
    for cohort, arm in COHORTS.items():
        public_path = GENERATED / f"{cohort}.public.json"
        forecasts_path = GENERATED / f"{cohort}.forecasts.json"
        answers_path = GENERATED / f"{cohort}.answers.json"
        commitment = load(GENERATED / f"{cohort}.seal.json")
        graded = load(RESULTS / f"{cohort}.json")
        assert commitment == {
            "public_sha256": digest(public_path), "forecasts_sha256": digest(forecasts_path),
        }
        assert all(graded[key] == value for key, value in commitment.items())
        assert graded["answers_sha256"] == digest(answers_path)

        full_public = load(public_path)
        positives = {packet["case"]: packet for packet in full_public if packet["arm"] == arm}
        answers = load(answers_path)
        stats = Counter()
        for name, actual in answers.items():
            edition = name[:2]
            for lane, source in enumerate(actual["sources"]):
                rune, start = source["rune"], source["index"]
                data = books[edition][rune]
                chunk = data[start:start + LENGTH]
                assert len(chunk) == LENGTH
                assert (chunk[0][1], chunk[-1][1]) == (source["line"], source["last_line"])
                actions = [value for value, _ in chunk]
                assert actions == source["actions"], (cohort, name, lane)
                if name in positives:
                    disclosed_actions = positives[name]["windows"][lane]["actions"]
                    assert len(disclosed_actions) in (PREFIX, LENGTH)
                    assert disclosed_actions == actions[:len(disclosed_actions)]
                previous = seen[edition].setdefault(rune, [])
                assert all(abs(start - old) >= LENGTH for old in previous), (cohort, name, lane)
                previous.append(start)
                all_projected.add(tuple(actions))
                stats[edition] += 1
        receipt[cohort] = {"positive_packets": len(positives), "public_packets": len(full_public),
                           "windows": stats, **commitment, "answers_sha256": digest(answers_path)}
        if cohort == "base":
            receipt[cohort]["directly_verified_forecasts"] = compare_base_gauges(
                full_public, load(forecasts_path), answers,
            )
    regenerated, tiny = reproduce_packets()
    dump(RESULTS / "verification.json", {
        "cohorts": receipt, "total_distinct_projected_windows": len(all_projected),
        "total_source_windows": sum(len(positions) for book in seen.values() for positions in book.values()),
        "regenerated": regenerated, "tiny_public_sha256": tiny,
    })
    print(f"Verified the three commitments in each of {len(receipt)} cohorts and "
          f"checked {sum(len(positions) for book in seen.values() for positions in book.values())} source windows.")


if __name__ == "__main__":
    audit()
