"""Physical qualification and indexed residual certificates for W231."""

import csv
import io
import json
import random
from copy import deepcopy


def framing_control(framing, fixtures, core):
    chart = [value for value in range(125) if value % 3 != 1]
    start = chart.index(66)
    ranks = [
        [start] + [(start + 1 + 2 * panel + t) % core.MOD for t in range(length - 1)]
        for panel, length in enumerate(core.LENGTHS)
    ]
    core.validate_packet(ranks)
    raw = [[124 - n] + [chart[rank] for rank in body] for n, body in enumerate(ranks)]
    messages = {name: fixtures.fixture_panel(row) for name, row in zip(framing.NAMES, raw)}
    stream = io.StringIO(newline="")
    writer = csv.writer(stream)
    writer.writerow(["message", "index", "digits_base5", "value"])
    for name in reversed(framing.NAMES):
        for index, value in reversed(list(enumerate(messages[name]["values"]))):
            writer.writerow([name, index, "".join(map(str, fixtures.digits(value))), value])
    csv_bytes = stream.getvalue().encode()
    json_bytes = json.dumps({"row_delimiter": 5, "messages": messages}).encode()
    packet, got_chart, observed, panels = framing.packet_from_inputs(csv_bytes, json_bytes)
    assert (packet["ciphertext"], got_chart, observed) == (ranks, chart, raw)
    replay = framing.verify_replay(ranks, chart, raw, panels)

    changed_rank = deepcopy(ranks)
    changed_rank[0][-1] = (changed_rank[0][-1] + 1) % core.MOD
    changed_glyph = deepcopy(panels)
    changed_glyph[0]["rows"][0][0] = (changed_glyph[0]["rows"][0][0] + 1) % 5
    extra_trim = [body[1:] for body in ranks]
    for changed, rows, error in (
        (changed_rank, panels, "encoded values disagree"),
        (ranks, changed_glyph, "reconstructed physical rows differ"),
        (extra_trim, panels, "wrong body lengths"),
    ):
        fixtures.require_rejection(lambda: framing.verify_replay(changed, chart, raw, rows), error)
    return {
        "body_cells": sum(core.LENGTHS),
        "physical_glyphs": sum(row["physical_glyphs"] for row in replay),
        "rejected_corruptions": ["changed rank", "changed physical glyph", "extra trim"],
    }


def support_certificates(packet, taps, modulus):
    rows = []
    for i, j, u, v in taps:
        first_occurrence = {}
        for panel, body in enumerate(packet):
            for t in range(j, len(body)):
                rank = (body[t] - u * body[t - i] - v * body[t - j]) % modulus
                first_occurrence.setdefault(rank, [panel, t, rank])
        rows.append({
            "taps": [i, j, u, v],
            "size": len(first_occurrence),
            "witnesses": list(first_occurrence.values())[:31],
        })
    return rows


def verify_support(rows, packet, core, audit):
    survivors = dict.fromkeys(core.PALETTES, 0)
    assert [tuple(row["taps"]) for row in rows] == list(core.TAPS)
    for row in rows:
        i, j, u, v = row["taps"]
        form = {
            (now + (core.MOD - u) * lag_i + (core.MOD - v) * lag_j) % core.MOD
            for body in packet for now, lag_i, lag_j in zip(body[j:], body[j-i:], body)
        }
        assert row["size"] == len(form)
        witnessed = set()
        for panel, t, residual in row["witnesses"]:
            assert 0 <= panel < len(packet)
            body = packet[panel]
            assert j <= t < len(body)
            assert (u * body[t - i] + v * body[t - j] + residual) % core.MOD == body[t]
            witnessed.add(residual)
        assert len(witnessed) == len(row["witnesses"]) == min(31, len(form))
        for language, palette in core.PALETTES.items():
            survivors[language] += len(form) <= len(palette)
    assert survivors == audit.tail_census(packet)
    sizes = [row["size"] for row in rows]
    return {"tail_survivors": survivors, "min_support": min(sizes), "max_support": max(sizes)}


def autokey_controls(core, audit, source, books, models, freeze):
    summaries = []
    keys = {"EN": (2, 8, 2, 1, 37, 42), "FI": (1, 3, -1, 2, 61, 17)}
    for language, key in keys.items():
        plant = source.plant(books[language], freeze["holdout_runes"][0], language, key,
                             random.Random(f"W231|positive|{language}"))
        packet = plant["cipher"]
        candidates = audit.chart_candidates(packet, models)
        assert any(row["key"] == list(key) and row["text"] == plant["text"]
                   and row["language"] == language for row in candidates)
        assert [audit.forward_y(text, key) for text in plant["text"]] == packet
        rows = support_certificates(packet, core.TAPS, core.MOD)
        qualification = verify_support(rows, packet, core, audit)
        assert qualification["tail_survivors"][language] >= 1
        summaries.append({
            "id": f"positive|{language}", "key": key, "legal_cells": len(candidates),
            "window_proposals": plant["proposals"], **qualification,
        })
        for kind in ("histogram", "euler"):
            rng = random.Random(f"W231|{kind}|{language}")
            if kind == "euler":
                null = source.euler_null(packet, rng)
            else:
                null, _ = source.histogram_null(packet, rng)
            core.validate_packet(null)
            paired = audit.paired_null_checks(packet, null, directed=(kind == "euler"))
            assert paired["changed_cells"] > 0
            assert audit.chart_candidates(null, models) == []
            rows = support_certificates(null, core.TAPS, core.MOD)
            qualification = verify_support(rows, null, core, audit)
            summaries.append({
                "id": f"{kind}|{language}", "legal_cells": 0, **paired, **qualification,
            })
    return summaries
