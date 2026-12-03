"""Reconstruct selected dose traces and export just their disclosed Latin cells."""

from collections import Counter
from hashlib import sha256

from common import DISCLOSED, GENERATED, ORDER, RESULTS, digest, read_json, write_json
from dose import ARMS, DOSES, load_templates
from prepare import BOOKS, inverse, opaque_id, read_runes, rng_for


def restore_traces(metadata, runes, templates):
    lang, case = metadata["language"], metadata["case"]
    offset = metadata["offset"]
    source = runes[metadata["rune"]][offset:offset + DOSES[-1]]
    assert len(source) == DOSES[-1]
    assert sha256(source.encode()).hexdigest() == metadata["source_sha256"]
    rng = rng_for("dose", lang, case, "chart")
    alphabet = sorted(set(source))
    assignment = dict(zip(alphabet, rng.sample(range(ORDER), len(alphabet))))
    shift = rng.randrange(ORDER)
    assert shift == metadata["shift"]
    glyphs = rng.sample(range(ORDER), ORDER)
    reset = glyphs[rng.randrange(ORDER)]
    chart = inverse(glyphs)
    cyclic_rng = rng_for("dose", lang, case, "cyclic-chart")
    r, names, sy = [cyclic_rng.sample(range(ORDER), ORDER) for _ in range(3)]
    sequence = [assignment[char] for char in source]
    q, n = metadata["slopes"]
    a, sparse = templates[metadata["template"]]
    assert a == metadata["sparse_affine_slope"]

    traces = {}
    for arm in ARMS:
        trail = [reset]
        for b in sequence:
            if arm == "cyclic":
                after = sy[(r[trail[-1]] + names[b]) % ORDER]
            else:
                x = chart[trail[-1]]
                d = (b - x) % ORDER
                slope = q if pow(d, (ORDER - 1) // 2, ORDER) == 1 else n
                delta = {"quadratic": slope * d, "sparse": sparse[d], "affine": a * d}[arm]
                after = glyphs[(x + shift + delta) % ORDER]
            trail.append(after)
        assert digest(trail) == metadata["trace_sha256"][arm]
        traces[arm] = list(zip(trail, sequence, trail[1:]))
    return traces


def restore_case(metadata, runes, templates):
    traces = restore_traces(metadata, runes, templates)
    cells = {arm: sorted(set(trace[:DISCLOSED])) for arm, trace in traces.items()}
    assert all(len(rows) == metadata["arms"][arm]["reports"][str(DISCLOSED)]["cells"]
               for arm, rows in cells.items())
    return cells


def build_cyclic_packets():
    templates = load_templates()
    arm_hits = Counter()
    packets, truth = {}, {}
    for language in BOOKS:
        runes, _ = read_runes(language)
        previous = read_json(RESULTS / f"dose_cases_{language}.json")
        for meta in previous:
            case = meta["case"]
            cells = restore_case(meta, runes, templates)
            for arm in ARMS:
                dose = meta["arms"][arm]["reports"][str(DISCLOSED)]
                forced = bool(dose["forced_pairs"])
                if arm in ("cyclic", "affine"):
                    group = "completion_control" if case <= 4 else None
                elif not forced:
                    group = "quiet"
                elif arm_hits[arm] < 4:
                    group = "contradiction_control"
                    arm_hits[arm] += 1
                else:
                    group = None
                if group:
                    packet = opaque_id("cyclic-completion", language, case, arm)
                    assert packet not in packets
                    packets[packet] = cells[arm]
                    truth[packet] = {
                        "language": language, "case": case, "arm": arm, "group": group,
                        "forced_pairs": dose["forced_pairs"], "forced_sha256": dose["forced_sha256"],
                    }
    assert Counter(entry["group"] for entry in truth.values()) == {
        "quiet": 37, "completion_control": 16, "contradiction_control": 8
    }
    return {"packets": packets, "commitment": digest(truth)}, truth


if __name__ == "__main__":
    frame, _ = build_cyclic_packets()
    write_json(GENERATED / "cyclic_packets.json", frame)
    print(f"{len(frame['packets'])} packets, canonical SHA-256 {digest(frame)}")
    print(f"omitted-data commitment {frame['commitment']}")
