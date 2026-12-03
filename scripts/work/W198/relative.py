"""Relative-setting control for the same row indicators, charts and signs."""

import hashlib
import json
import random
from collections import deque
from itertools import accumulate, combinations, product
from time import perf_counter

import inventory
import trial

MENU = tuple(product(trial.KEYWORDS, trial.SIGNS, ("row", "late")))
SEED = 2026120319806
RECEIPT = trial.ROOT / "results/work/W198/relative.json"
OUTPUT = trial.ROOT / "generated/work_W198/relative_candidates.json"


def decrypt(raw, word, sign, mode):
    chart = trial.keyed_chart(word)
    marker = int(mode == "late")
    body = trial.body_rows(raw)
    cumulative = accumulate(row[marker] for row in body)
    return tuple("".join(chart[(glyph - sign * delta) % 83] for col, glyph in enumerate(row) if col != marker)
                 for row, delta in zip(body, cumulative))


def encrypt_plain(text_rows, word, sign, mode, markers, frame):
    disk = deque(trial.replay.disk(word))
    index = int(mode == "late")
    output = []
    for text, indicator in zip(text_rows, markers):
        disk.rotate(sign * indicator)
        glyphs = [disk.index(char) for char in text]
        glyphs.insert(index, indicator)
        if not output:
            glyphs.insert(0, frame)
        output.append(tuple(glyphs))
    assert len(text_rows) == len(markers)
    return tuple(output)


def positives():
    rng = random.Random(SEED)
    tested = 0
    for word, sign in product(trial.KEYWORDS, trial.SIGNS):
        for panel, source in enumerate(trial.PLAIN):
            mode = ("row", "late")[panel % 2]
            start = 0
            fragments = []
            while start < len(source):
                fragments.append(source[start:start + rng.randrange(6, 24)])
                start += len(fragments[-1])
            indicators = [rng.randrange(1, 83)] + [rng.randrange(83) for _ in fragments[1:]]
            frame = rng.randrange(83)
            raw = encrypt_plain(fragments, word, sign, mode, indicators, frame)
            decoded = decrypt(raw, word, sign, mode)
            absolute = trial.decode(raw, word, sign, mode)
            assert tuple(fragments) == decoded
            assert decoded[0] == absolute[0] and decoded[1:] != absolute[1:]
            assert encrypt_plain(decoded, word, sign, mode, indicators, frame) == raw
            tested += 1
    return tested


def census(panels, physical=None):
    results = {}
    for word, sign, mode in MENU:
        label = f"{word}/{sign:+d}/{mode}"
        projected = {}
        pupils = 0
        for name, raw in panels.items():
            fragments = decrypt(raw, word, sign, mode)
            assert fragments[0] == trial.decode(raw, word, sign, mode)[0]
            index = int(mode == "late")
            markers = [row[index] for row in trial.body_rows(raw)]
            encrypted = encrypt_plain(fragments, word, sign, mode, markers, raw[0][0])
            assert encrypted == raw
            if physical is not None:
                pupils += trial.replay.verify_picture(physical[name], encrypted)
            projected[name] = "".join(fragments)
        min_outside = min(inventory.count_bounds(left + right, (39,))["outside"][0]
                          for left, right in combinations(projected.values(), 2))
        results[label] = {"panels": projected, "minimum_pair_outside_39": min_outside, "pupils_replayed": pupils,
                          "allowed": sum(char in trial.ALLOWED for text in projected.values() for char in text)}
    return results


def common_receipt(results):
    return {setting: {k: v for k, v in data.items() if k != "panels"} for setting, data in results.items()}


def regenerated_nulls(panels, seed_receipt):
    rng = random.Random(trial.SEED)
    for arm, freeze in (("baseline", False), ("indicator_fixed", True)):
        for (packet, regenerated), recorded in zip(trial.null_packets(panels, freeze, rng), seed_receipt[arm]):
            assert regenerated == {k: v for k, v in recorded.items() if k != "outputs"}
            yield arm, packet


def main():
    started = perf_counter()
    cases = positives()
    physical, json_panels = trial.replay.physical_input()
    panels = trial.load_csv(trial.CSV.read_bytes())
    assert panels == physical
    eye = census(panels, json_panels)
    baseline = json.loads(trial.RECEIPT.read_text(encoding="utf-8"))["nulls"]
    nulls = {arm: [] for arm in baseline}
    for arm, control in regenerated_nulls(panels, baseline):
        nulls[arm].append(census(control))
    selected = {}
    for arm, controls in nulls.items():
        assert len(controls) == trial.NULL_COUNT
        selected[arm] = {setting: 1 + max(range(len(controls)), key=lambda i: controls[i][setting]["allowed"])
                         for setting in eye}

    artifact = (json.dumps({"eye": eye, "nulls": nulls}, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    OUTPUT.write_bytes(artifact)
    receipt = {"seed": SEED, "qualified_panels": cases, "eye": common_receipt(eye), "selected": selected,
               "nulls": {arm: [common_receipt(control) for control in controls] for arm, controls in nulls.items()},
               "bulk_sha256": hashlib.sha256(artifact).hexdigest(), "bulk_bytes": len(artifact),
               "seconds": perf_counter() - started}
    RECEIPT.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"qualified_panels": cases, "seconds": receipt["seconds"]}))


if __name__ == "__main__":
    main()
