"""Run the frozen W360 literal menu, including independent physical replay."""

import hashlib
import json
import random
import time
from collections import Counter

from scripts.latin_homophonic_search import constrained_shuffle
from scripts.work.W306.sampling import euler_reorder
from scripts.work.W337.trial import SHORT_NAMES, no_doubles
from scripts.work.W360 import model, oracle
from scripts.work.W360.qualification import qualify

PREFIX = 24
COUNT = 39


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = content.encode("utf-8")
    path.write_bytes(data)
    return {"path": str(path.relative_to(model.ROOT)), "bytes": len(data), "sha256": digest(data)}


def write_json(path, value):
    return write(path, json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def eye_input():
    csv, json_bytes = model.CSV.read_bytes(), model.JSON.read_bytes()
    raw, records = model.read_csv(csv)
    atlas, _ = oracle.read_physical(json_bytes, model.NAMES, records)
    for (rows, _), panel in zip(atlas, raw):
        assert oracle.physical_values(rows) == panel
        assert panel[1] == model.MARKER and no_doubles(panel[1:])
    chart = tuple(sorted({glyph for panel in raw for glyph in panel[1:]}))
    assert len(chart) == model.SIZE
    row_ids = tuple(tuple(record[1] for record in records[name][2:])
                    for name in model.NAMES)
    return raw, atlas, chart, row_ids, {"csv_sha256": digest(csv), "json_sha256": digest(json_bytes)}


def verify_control(original, packet, arm):
    for parent, null in zip(original, packet):
        assert null[:2] == parent[:2] and len(null) == len(parent)
        assert Counter(null) == Counter(parent) and no_doubles(null[1:])
        if arm == "euler":
            assert null[:PREFIX + 1] == parent[:PREFIX + 1]
            assert null[-1] == parent[-1]
            assert Counter(zip(null, null[1:])) == Counter(zip(parent, parent[1:]))


def controls(raw, arm="euler", count=COUNT, seed=model.SEED):
    rng = random.Random(seed)
    used = {raw}
    for case in range(1, count + 1):
        excluded = []
        for _ in range(100):
            packet_seed = rng.getrandbits(64)
            if arm == "euler":
                draws = random.Random(packet_seed)
                null = tuple(
                    (panel[0],) + tuple(euler_reorder(panel[1:], draws, protected=PREFIX - 1))
                    for panel in raw
                )
                attempts = None
            else:
                shuffled, attempts = constrained_shuffle([body[2:] for body in raw], packet_seed)
                null = tuple(body[:2] + tuple(tail) for body, tail in zip(raw, shuffled))
                if any(body[2] == model.MARKER for body in null):
                    excluded.append({"seed": packet_seed, "reason": "marker seam"})
                    continue
            if null in used:
                excluded.append({"seed": packet_seed, "reason": "duplicate"})
                continue
            verify_control(raw, null, arm)
            used.add(null)
            yield case, null, {
                "case": case, "seed": packet_seed, "excluded": excluded,
                "body_shuffle_attempts": attempts,
                "changed_by_body": [sum(a != b for a, b in zip(parent, new))
                                    for parent, new in zip(raw, null)],
            }
            break
        else:
            raise RuntimeError(f"{arm} enrollment capped before case {case}")


def run_packet(raw, atlas, chart, row_ids, observed=False, menu=model.MENU):
    chart_index = {glyph: rank for rank, glyph in enumerate(chart)}
    physical = tuple(panel[0] if observed else oracle.draw_rows(body, panel)
                     for body, panel in zip(raw, atlas))
    assert all(oracle.physical_values(rows) == body for rows, body in zip(physical, raw))
    outputs = {}
    for setting in menu:
        texts = []
        for body, ids, panel, expected_rows in zip(raw, row_ids, atlas, physical):
            layout = [(tuple(i + 2 for i in indices), coeff)
                      for indices, coeff in model.blocks(ids, setting)]
            assert layout == [(indices, coeff) for indices, coeff, _ in oracle.layout(panel[1], setting)]
            ranks = model.decode(body, ids, setting, chart_index)
            assert ranks == oracle.replay(body, panel[1], setting, chart)
            reconstructed = oracle.replay(ranks, panel[1], setting, chart, body[0])
            assert reconstructed == body
            assert oracle.draw_rows(reconstructed, panel) == expected_rows
            texts.append(model.spell(ranks))
        outputs[setting.label] = texts
    return outputs


def ordinary(texts):
    return sum(c.isalpha() or c == " " for text in texts for c in text)


def lines(label, texts):
    return [label] + [f"{name} {text}" for name, text in zip(SHORT_NAMES, texts)] + [""]


def run_nulls(raw, atlas, chart, row_ids, arm, count, seed):
    records, selected, bulk = [], {}, []
    for case, packet, record in controls(raw, arm=arm, count=count, seed=seed):
        output = run_packet(packet, atlas, chart, row_ids)
        counts = {label: ordinary(texts) for label, texts in output.items()}
        for label, score in counts.items():
            if label not in selected or score > selected[label]["letters_and_spaces"]:
                selected[label] = {"case": case, "letters_and_spaces": score, "texts": output[label]}
        records.append({**record, "letters_and_spaces": counts})
        bulk.append({"case": case, "raw": packet, "readouts": output})
    return records, selected, bulk


def selected_readout(selected):
    rendered = []
    seen = set()
    for label, data in selected.items():
        key = tuple(data["texts"])
        if key in seen:
            continue
        seen.add(key)
        rendered.extend(lines(f'{label} draw {data["case"]}', data["texts"]))
    return "\n".join(rendered)


def main():
    start = time.monotonic()
    plants = qualify()
    qualified = time.monotonic()
    raw, atlas, chart, row_ids, source = eye_input()
    eye = run_packet(raw, atlas, chart, row_ids, observed=True)
    records, selected, bulk = run_nulls(raw, atlas, chart, row_ids, arm="euler",
                                        count=COUNT, seed=model.SEED)
    rendered = []
    for label, texts in eye.items():
        rendered.extend(lines(label, texts))
    eye_read = write(model.GENERATED / "eye-readout.txt", "\n".join(rendered))
    null_read = write(model.GENERATED / "euler-selected.txt", selected_readout(selected))
    output_manifest = write_json(model.GENERATED / "literal_outputs.json",
                                 {"eye": {"raw": raw, "readouts": eye}, "controls": bulk})
    summary = {
        label: {"letters_and_spaces": ordinary(texts),
                "alphabet_head_and_space": sum(c in model.ALPHABET[:30] for t in texts for c in t),
                "longest_letter_run": max(len(s) for t in texts for s in "".join(
                    c if c.isalpha() else " " for c in t).split()),
                "bodies": [len(text) for text in texts]}
        for label, texts in eye.items()
    }
    receipt = {
        "input": source, "rank_chart": chart, "alphabet": model.ALPHABET,
        "delimiter": model.MARKER, "raw_frame": [row[0] for row in raw],
        "raw_triangles": sum(map(len, raw)),
        "physical_payload_widths": [list(Counter(ids).values()) for ids in row_ids],
        "menu": [{"label": setting.label, "word_order": setting.words} for setting in model.MENU],
        "plants": plants, "plant_seconds": qualified - start,
        "controlling_seed": model.SEED, "null_prefix_canonical": PREFIX,
        "controls": records,
        "selected_controls": {label: {k: v for k, v in data.items() if k != "texts"}
                              for label, data in selected.items()},
        "eye_descriptives": summary,
        "distinct_eye_packets": len({tuple(texts) for texts in eye.values()}),
        "distinct_eye_bodies": len({text for texts in eye.values() for text in texts}),
        "distinct_selected_null_packets": len({tuple(data["texts"]) for data in selected.values()}),
        "full_replays": {"eye": len(model.MENU) * 9, "null": len(records) * len(model.MENU) * 9},
        "outputs": [eye_read, null_read, output_manifest], "runtime_seconds": time.monotonic() - start,
    }
    write_json(model.RESULTS / "literal.json", receipt)
    print(f'{len(model.MENU)} settings, {len(records)} null packets, {receipt["runtime_seconds"]:.3f}s')


if __name__ == "__main__":
    main()
