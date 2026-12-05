"""Run the frozen W419 menu, selected nulls, and native/atlas repertoire audits."""

import json
import random
from collections import Counter
from time import perf_counter

from wheel import (
    ALPHABET, GENERATED, HERE, MENU, NOTE, RESULTS, ROOT, Wheel, cursor_schedule,
    eye_data, plant_suite, reference_schedule, sha, source_data, utc, write_json,
)
from scripts.latin_homophonic_search import constrained_shuffle
from scripts.work.W306.sampling import euler_reorder

SEED = 20261205419
PREFIX = 24
N_NULLS = 39


def pairwise(values):
    return zip(values, values[1:])


def reference_sources(sources):
    return {language: (set(text), set(pairwise(text))) for language, text in sources.items()}


def build_exposures(bodies, geometry, passages):
    native = {"native-within": [], "native-join": []}
    for panel, body in bodies.items():
        for i in range(len(body) - 2):
            name = "native-within" if geometry[panel][i][0] == geometry[panel][i + 1][0] else "native-join"
            native[name].append(((panel, i), (panel, i + 1)))
    atlas = {}
    for row in passages:
        left, right = row.legs
        atlas[row.identifier] = [
            ((left[0], left[1] + i - 1), (right[0], right[1] + i - 1))
            for i in range(row.width) if min(left[1] + i, right[1] + i) > 0
        ]
    all_atlas = [pair for row in atlas.values() for pair in row]
    unique = tuple(dict.fromkeys(tuple(sorted(pair)) for pair in all_atlas))
    return dict(native, **{"atlas-all": all_atlas, "atlas-unique": unique}), atlas


def exposure(rows, plain, wire, schedules, sources):
    pairs, equal_ranks, count = set(), set(), Counter()
    for (p, i), (q, j) in rows:
        a, b = plain[p][i], plain[q][j]
        c, d = wire[p][i], wire[q][j]
        left, right = schedules[p][i], schedules[q][j]
        pairs.add((a, b))
        count["cells"] += 1
        count["source_equal"] += a == b
        count["glyph_equal"] += c == d
        if a == b:
            equal_ranks.add(a)
        for key, same in (
            ("absolute", left.absolute_state == right.absolute_state),
            ("phase", left.chart_state == right.chart_state),
            ("effective", left.coefficients == right.coefficients),
        ):
            if same:
                assert a == b if c == d else a != b
                count[key + "_opportunities"] += 1
                count[key + "_equal"] += a == b
        for language, (letters, digraphs) in sources.items():
            count[language + "_unknown_endpoints"] += int(a not in letters) + int(b not in letters)
            count[language + "_unknown_pairs"] += (a, b) not in digraphs
    for field in ("cells", "source_equal", "glyph_equal", "absolute_opportunities",
                  "absolute_equal", "phase_opportunities", "phase_equal",
                  "effective_opportunities", "effective_equal"):
        count[field] += 0
    return dict(
        count, ranks=sorted({rank for ab in pairs for rank in ab}),
        ordered_pairs=len(pairs), equal_ranks=sorted(equal_ranks),
    )


def independent_exposure(rows, plain, wire, schedules, sources, result):
    pairs = [(plain[p][i], plain[q][j]) for (p, i), (q, j) in rows]
    ranks = sorted(set(sum((list(pair) for pair in set(pairs)), [])))
    assert ranks == result["ranks"] and len(set(pairs)) == result["ordered_pairs"]
    equal = {}
    for (p, i), (q, j) in set(rows):
        a, b = schedules[p][i].coefficients
        c, d = schedules[q][j].coefficients
        equal[(p, i), (q, j)] = c * (wire[p][i] - b) % 83 == a * (wire[q][j] - d) % 83
    assert sum(equal[location] for location in rows) == result["source_equal"]
    assert sorted({p for p, q in pairs if p == q}) == result["equal_ranks"]
    for language, (letters, digraphs) in sources.items():
        assert sum(rank not in letters for pair in pairs for rank in pair) == result[
            language + "_unknown_endpoints"
        ]
        assert sum(pair not in digraphs for pair in pairs) == result[language + "_unknown_pairs"]
    for name in ("absolute", "phase", "effective"):
        def state(visit):
            if name == "effective":
                return visit.coefficients
            cursor = visit.cursors if name == "absolute" else tuple(j % 12 for j in visit.cursors)
            return visit.direction, cursor

        matched = [location for location in rows if
                   state(schedules[location[0][0]][location[0][1]]) ==
                   state(schedules[location[1][0]][location[1][1]])]
        assert len(matched) == result[name + "_opportunities"]
        assert sum(equal[location] for location in matched) == result[name + "_equal"]
    return len(rows)


def histogram_packet(bodies, seed):
    rng = random.Random(seed)
    attempted = []
    cuts = [body[PREFIX:] for body in bodies.values()]
    for _ in range(100):
        attempt_seed = rng.getrandbits(64)
        tails, calls = constrained_shuffle(cuts, attempt_seed)
        attempted.append((attempt_seed, calls))
        if all(body[PREFIX - 1] != tail[0] for body, tail in zip(bodies.values(), tails)):
            return {p: body[:PREFIX] + tuple(tail) for (p, body), tail in zip(bodies.items(), tails)}, attempted
    raise RuntimeError("Fixed histogram join redraw budget exhausted")


def euler_packet(bodies, seed):
    rng = random.Random(seed)
    return {p: euler_reorder(body, rng, protected=PREFIX - 1) for p, body in bodies.items()}, []


def check_null(bodies, packet, preserve_edges):
    changes = {}
    for panel, body in bodies.items():
        control = packet[panel]
        assert len(control) == len(body) and control[:PREFIX] == body[:PREFIX]
        assert Counter(control) == Counter(body)
        assert all(a != b for a, b in pairwise(control))
        if preserve_edges:
            assert control[-1] == body[-1]
            assert Counter(pairwise(control)) == Counter(pairwise(body))
        changes[panel] = sum(a != b for a, b in zip(body, control))
    return changes


def analyse(packet, chart, exposure_sets, atlas, wheels, schedules, source_refs, physical=None):
    chart_inverse = {glyph: rank for rank, glyph in enumerate(chart)}
    wire = {p: tuple(chart_inverse[c] for c in body[1:]) for p, body in packet.items()}
    plain, rows = {}, {}
    audit = Counter()
    for setting in MENU:
        name = setting.name
        wheel, schedule = wheels[name], schedules[name]
        outputs = {}
        for panel, cipher in wire.items():
            path = schedule[panel]
            outputs[panel] = wheel.decode(cipher, path)
            assert wheel.encode(outputs[panel], path) == cipher
            if physical:
                csv_cells, ref_schedules, images = physical
                ref = ref_schedules[name][panel]
                assert path == ref and outputs[panel] == wheel.reference_decode(cipher, ref)
                encoded = wheel.reference_encode(outputs[panel], ref)
                framed = (csv_cells[panel][0].glyph, 66, *(chart[c] for c in encoded))
                assert images[panel].paint(framed) == images[panel].rows
                audit["physical_digits"] += sum(map(len, images[panel].rows))
                audit["replayed_panels"] += 1
        summary = {k: exposure(loc, outputs, wire, schedule, source_refs)
                   for k, loc in exposure_sets.items()}
        if physical:
            summary["atlas-by-row"] = {k: exposure(loc, outputs, wire, schedule, source_refs)
                                       for k, loc in atlas.items()}
            for group, exposures in (*exposure_sets.items(), *atlas.items()):
                result = summary[group] if group in exposure_sets else summary["atlas-by-row"][group]
                audit["independent_exposures"] += independent_exposure(
                    exposures, outputs, wire, physical[1][name], source_refs, result
                )
        plain[name] = {p: "".join(ALPHABET[rank] for rank in seq) for p, seq in outputs.items()}
        rows[name] = dict(
            letters_spaces=sum(rank < 30 for seq in outputs.values() for rank in seq),
            repertoire=sorted({rank for seq in outputs.values() for rank in seq}),
            exposures=summary,
        )
    return plain, rows, dict(audit)


def numeric(summary):
    flat = {"letters_spaces": summary["letters_spaces"], "repertoire": len(summary["repertoire"])}
    for group, row in summary["exposures"].items():
        if group == "atlas-by-row":
            continue
        for key, value in row.items():
            flat[f"{group}.{key}"] = len(value) if isinstance(value, list) else value
    return flat


def compact_nulls(nulls, eye_stats):
    summary = {}
    for setting in MENU:
        name = setting.name
        target = numeric(eye_stats[name])
        columns = [numeric(packet[name]) for packet in nulls]
        summary[name] = {
            field: [min(values), max(values), sum(v <= eye for v in values), sum(v >= eye for v in values)]
            for field, eye in target.items() for values in [[row[field] for row in columns]]
        }
    return summary


def main():
    before, clock = utc(), perf_counter()
    note = NOTE.read_text()
    protocol = note.split("## Test as fixed before running\n", 1)[1].split("## What was run\n", 1)[0].strip()
    freeze = dict(
        utc=before,
        protocol_sha256=sha(protocol.encode()),
        sources={path.name: sha(path.read_bytes()) for path in (HERE / "wheel.py", HERE / "trial.py")},
        seed=SEED, n_per_family=N_NULLS, opening_canonical=PREFIX,
        menu=[setting.name for setting in MENU],
    )
    write_json(GENERATED / "primary_freeze.json", freeze)
    sources, hashes = source_data()
    source_refs = reference_sources(sources)
    plants = plant_suite(sources)
    qualified = utc()

    csv_cells, native, reference, bodies, chart, passages, eye_hashes = eye_data()
    hashes.update(eye_hashes)
    exposure_sets, atlas = build_exposures(bodies, reference, passages)
    wheels = {s.name: Wheel(s) for s in MENU}
    schedules = {s.name: {p: tuple(cursor_schedule(cells[2:], s)) for p, cells in csv_cells.items()}
                 for s in MENU}
    references = {s.name: {p: tuple(reference_schedule(layout, s)) for p, layout in reference.items()}
                  for s in MENU}
    outputs, eye_stats, audit = analyse(
        bodies, chart, exposure_sets, atlas, wheels, schedules, source_refs,
        physical=(csv_cells, references, native),
    )

    rng = random.Random(SEED)
    null_summaries, null_details, null_compact = {}, {}, {}
    for label, generator in (("histogram", histogram_packet), ("euler", euler_packet)):
        null_details[label] = []
        null_summaries[label] = []
        best = {}
        for serial in range(1, N_NULLS + 1):
            seed = rng.getrandbits(64)
            packet, attempts = generator(bodies, seed)
            changes = check_null(bodies, packet, label == "euler")
            null_details[label].append(dict(serial=serial, seed=seed, attempts=attempts, changes=changes,
                                            sha256=sha(json.dumps(packet).encode())))
            reading, stats, _ = analyse(packet, chart, exposure_sets, atlas, wheels, schedules, source_refs)
            null_summaries[label].append(stats)
            for name in reading:
                count = stats[name]["letters_spaces"]
                if name not in best or count > best[name]["letters_spaces"]:
                    best[name] = dict(serial=serial, letters_spaces=count, panels=reading[name])
        null_compact[label] = compact_nulls(null_summaries[label], eye_stats)
        outputs[label] = best

    read_files = []
    for setting in MENU:
        name = setting.name
        lines = [f"=== {name} | Eye ==="]
        for panel, body in outputs[name].items():
            lines.append(f"{panel} | {body}")
        for label in ("histogram", "euler"):
            selected = outputs[label][name]
            lines.append(f"=== {name} | {label} {selected['serial']} | {selected['letters_spaces']}/1018 ===")
            for panel, body in selected["panels"].items():
                lines.append(f"{panel} | {body}")
        read_files.append(write_json(GENERATED / f"reading_{name}.json", lines))
    full_nulls = write_json(GENERATED / "null_exposures.json", null_summaries)
    selections = {label: {name: {k: v for k, v in entry.items() if k != "panels"}
                          for name, entry in outputs[label].items()} for label in ("histogram", "euler")}
    result = dict(
        freeze=freeze, qualified_utc=qualified, end_utc=utc(), seconds=perf_counter() - clock,
        hashes=hashes, chart=chart, plants=plants,
        sources={key: dict(cells=len(sources[key]), ranks=sorted(ranks), pairs=len(pairs))
                 for key, (ranks, pairs) in source_refs.items()},
        audit=audit, exposure_counts={key: len(rows) for key, rows in exposure_sets.items()},
        row_pairs={p: dict(Counter(c.row for c in cells[2:])) for p, cells in csv_cells.items()},
        eye=eye_stats, null_range_columns=["min", "max", "null_le_eye", "null_ge_eye"],
        null_ranges=null_compact, null_details=null_details, selections=selections,
        reading_files=read_files, bulk=[full_nulls],
    )
    receipt = write_json(RESULTS / "primary.json", result)
    print(receipt)
    print({k: result[k] for k in ("qualified_utc", "end_utc", "seconds", "audit", "exposure_counts", "sources")})
    print(selections)


if __name__ == "__main__":
    main()
