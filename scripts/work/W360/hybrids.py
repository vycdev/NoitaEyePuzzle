"""Literal follow-up separating native row block boundaries from key restarts."""

import json
import time

from scripts.work.W360 import inventory, model, oracle, trial
from scripts.work.W360.qualification import qualify

SEED = model.SEED * 100 + 6
COUPLED_LAYOUTS = ("row-blocks-continuous-key", "body-blocks-row-key")
COUNTERPART = dict(zip(COUPLED_LAYOUTS, ("row-pair", "body")))


def hand_layouts():
    _, geometry = oracle.plant_panel((8, 8, 7))
    expected = {
        ("coupled", "row-blocks-continuous-key"): ((2, 0), (5, 1), (8, 2), (11, 3),
                                                  (14, 4), (16, 5), (19, 6), (22, 7)),
        ("late", "row-blocks-continuous-key"): ((2, None), (3, 0), (6, 1), (8, None),
                                               (9, 2), (12, 3), (15, 4), (16, None),
                                               (17, 5), (20, 6)),
        ("coupled", "body-blocks-row-key"): ((2, 0), (5, 1), (8, 0), (11, 1),
                                             (14, 2), (17, 0), (20, 1)),
        ("late", "body-blocks-row-key"): ((2, None), (3, 0), (6, 1), (9, 0),
                                          (12, 1), (15, 2), (18, 0), (21, 1)),
    }
    for (law, reset), target in expected.items():
        spec = model.Setting(law, reset, 0)
        live = list(oracle.layout(geometry, spec))
        assert tuple((cells[0], ordinal) for cells, _, ordinal in live) == target
        ids = tuple(row[0] for row in geometry[2:])
        assert [(tuple(i + 2 for i in cells), key) for cells, key in model.blocks(ids, spec)] == [
            (cells, key) for cells, key, _ in live
        ]


def clock_witnesses(atlas):
    witnesses = {}
    for spec in model.HYBRID_MENU:
        original = model.Setting(spec.law, COUNTERPART[spec.reset], spec.rotation)
        for name, (_, geometry) in zip(trial.SHORT_NAMES, atlas):
            before = list(oracle.layout(geometry, original))
            after = list(oracle.layout(geometry, spec))
            assert [idx for idx, *_ in before] == [idx for idx, *_ in after]
            changed = next(((old, new) for old, new in zip(before, after)
                            if len(old[0]) > 1 and old[1] != new[1]), None)
            if changed:
                old, new = changed
                matrix_before = oracle.forward_matrix(len(old[0]), old[1], spec.law == "parallel")
                matrix_after = oracle.forward_matrix(len(new[0]), new[1], spec.law == "parallel")
                if matrix_before == matrix_after:
                    continue
                witnesses[spec.label] = {"panel": name, "indices_raw": old[0],
                                         "original_ordinal_and_key": [old[2], old[1]],
                                         "alternate_ordinal_and_key": [new[2], new[1]]}
                break
        assert spec.label in witnesses
    return witnesses


def evaluate_controls(records, raw, atlas, chart, row_ids, arm):
    metrics, best, bulk = [], {}, []
    for i, record in enumerate(records):
        packet = tuple(map(tuple, record["raw"]))
        trial.verify_control(raw, packet, arm)
        texts = trial.run_packet(packet, atlas, chart, row_ids, menu=model.HYBRID_MENU)
        metrics.append(inventory.rollup(inventory.packet_metrics(texts, independent=i in (0, 38))))
        for label, output in texts.items():
            score = trial.ordinary(output)
            if label not in best or score > best[label]["letters_and_spaces"]:
                best[label] = {"case": i + 1, "letters_and_spaces": score, "texts": output}
        bulk.append({"case": record["case"], "readouts": texts})
    return metrics, best, bulk


def load_outputs(filename):
    return json.loads((model.GENERATED / filename).read_text(encoding="utf-8"))


def main():
    before = time.monotonic()
    hand_layouts()
    plants = qualify(model.HYBRID_MENU, SEED)
    qualified = time.monotonic()
    raw, atlas, chart, row_ids, _ = trial.eye_input()
    witnesses = clock_witnesses(atlas)
    original = load_outputs("literal_outputs.json")
    assert trial.run_packet(raw, atlas, chart, row_ids, observed=True) == original["eye"]["readouts"]
    texts = trial.run_packet(raw, atlas, chart, row_ids, observed=True, menu=model.HYBRID_MENU)
    metrics = inventory.packet_metrics(texts, independent=True)
    full = {"eye": texts}
    output_files = []
    read_out = []
    for label, strings in texts.items():
        read_out.extend(trial.lines(label, strings))
    output_files.append(trial.write(model.GENERATED / "hybrid-eye-readout.txt", "\n".join(read_out)))
    all_nulls = {}
    distinct = {}
    selected = {}
    for arm, records in (("euler", original["controls"]),
                         ("histogram", load_outputs("histogram_outputs.json"))):
        all_nulls[arm], best, full[arm] = evaluate_controls(records, raw, atlas, chart, row_ids, arm)
        selected[arm] = {label: row["case"] for label, row in best.items()}
        distinct[arm] = len({tuple(row["texts"]) for row in best.values()})
        output_files.append(trial.write(model.GENERATED / f"hybrid-{arm}-selected.txt",
                                        trial.selected_readout(best)))
    output_files.append(trial.write_json(model.GENERATED / "hybrid_outputs.json", full))
    receipt = {"seed": SEED, "plants": plants, "plant_seconds": qualified - before,
               "literal_menu": [s.label for s in model.HYBRID_MENU], "clock_witnesses": witnesses,
               "distinct_eye_packets": len({tuple(v) for v in texts.values()}),
               "distinct_eye_bodies": len({body for v in texts.values() for body in v}),
               "selected_nulls": selected, "distinct_selected_nulls": distinct,
               "eye_descriptives": {label: trial.ordinary(output) for label, output in texts.items()},
               "inventory_by_setting": metrics, "inventory_rollup": inventory.rollup(metrics),
               "null_inventory_rollups": all_nulls, "outputs": output_files,
               "seconds": time.monotonic() - before}
    trial.write_json(model.RESULTS / "hybrids.json", receipt)
    print(receipt["inventory_rollup"], receipt["seconds"])


if __name__ == "__main__":
    main()
