"""Exchange the route tapes and add a native-row-conditioned comparison."""

import json
import random
import time
from collections import Counter
from dataclasses import replace

from work.W440 import trial


INVERSE = tuple(replace(setting, name="inverse_" + setting.name, inverse=True)
                for setting in trial.PRIMARY)


def row_twin(panel, rng):
    original = panel.values
    spans = []
    start = trial.FRAME
    for width in panel.widths:
        end = start + width
        mutable_start = max(start, trial.PREFIX + 1)
        if mutable_start < end:
            spans.append((mutable_start, end, list(original[mutable_start:end])))
        start = end
    assert start == len(original)
    for attempt in range(1, trial.HISTOGRAM_CAP + 1):
        trial_values = list(original)
        for start, end, mutable in spans:
            rng.shuffle(mutable)
            trial_values[start:end] = mutable
        if trial.no_doubles(trial_values[1:]):
            return tuple(trial_values), attempt
    raise RuntimeError("Row histogram control reached its cap")


def row_controls(panels, chart, tables, auditors):
    master = random.Random(20261210440)
    menu = trial.MENU + INVERSE
    draws, selected, seen = [], {}, set()
    path = trial.BULK / "row_controls.jsonl"
    with path.open("w", encoding="utf-8") as bulk:
        for draw in range(1, trial.REPLICATES + 1):
            seed = master.getrandbits(64)
            rng = random.Random(seed)
            packet, attempts, changed = [], [], []
            for panel in panels:
                twin, tries = row_twin(panel, rng)
                original = panel.values
                assert twin[:trial.PREFIX + 1] == original[:trial.PREFIX + 1]
                start = trial.FRAME
                for width in panel.widths:
                    end = start + width
                    assert Counter(twin[start:end]) == Counter(original[start:end])
                    start = end
                packet.append(twin)
                attempts.append(tries)
                changed.append(sum(x != y for x, y in zip(twin, original)))
            packet = tuple(packet)
            assert sum(changed) and packet not in seen
            seen.add(packet)
            output = trial.grade_packet(packet, panels, chart, menu, tables, auditors)
            bulk.write(json.dumps({"draw": draw, "output": output}, ensure_ascii=False) + "\n")
            draws.append({"draw": draw, "seed": seed, "attempts": attempts, "changed": changed,
                          "scores": {name: record["score"] for name, record in output.items()},
                          "wire_sha256": trial.digest(b"".join(map(bytes, packet)))})
            for name, record in output.items():
                if name not in selected or record["score"] > selected[name]["score"]:
                    selected[name] = {"draw": draw, **record}
        for name in selected:
            best = min(draws, key=lambda row: (-row["scores"][name], row["draw"]))
            assert selected[name]["draw"] == best["draw"]
        assert selected["identity"] == selected["unit_forward"]
    return {"draws": draws, "selected": selected, "bulk_controls_sha256": trial.digest(path.read_bytes()),
            "replayed_panels": len(draws) * len(menu) * len(panels)}


def main():
    started = trial.utc()
    start = time.perf_counter()
    tables, auditors, heldout, pins = trial.establish_score_models()
    preflight = trial.validate_routes(heldout, INVERSE)
    panels, chart = trial.load_eyes()
    additional = trial.run_menu(panels, chart, INVERSE, tables, auditors, "inverse")
    row_arm = row_controls(panels, chart, tables, auditors)
    receipt = {"start_utc": started, "end_utc": trial.utc(), "elapsed_seconds": time.perf_counter() - start,
               "w060_pins": pins, "preflight": preflight, "inverse": additional, "row_arm": row_arm}
    print(trial.write_json(trial.RESULTS / "inverse.json", receipt), receipt["elapsed_seconds"])


if __name__ == "__main__":
    main()
