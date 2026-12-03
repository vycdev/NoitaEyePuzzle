"""Enumerate legal source starts for capped synthetic bodies and audit phase capacity."""

from itertools import permutations, product
import json
from pathlib import Path
import time

from phase_lag import LENGTHS, NOTE, RESULTS, SOURCE, build_pair, chart_book, read_runes, sha, utc
from source_null import BANDS, REFERENCE

OUTPUT = RESULTS / "CAP_AUDIT.json"


def literal_support(packet, charts):
    return all(glyph in charts[t % 2][:2] for body in packet for t, glyph in enumerate(body))


def tiny_capacity():
    bodies = [row for row in product(range(3), repeat=3) if row[0] != row[1] and row[1] != row[2]]
    keys = list(product(permutations(range(3)), repeat=2))
    feasible = 0
    for packet in product(bodies, repeat=2):
        bound = max(len({glyph for body in packet for glyph in body[r::2]}) for r in range(2))
        search = any(literal_support(packet, charts) for charts in keys)
        assert search == (bound <= 2)
        feasible += search
    return {"packets": len(bodies) ** 2, "keys_per_packet": len(keys), "feasible": feasible}


def legal_start_count(poems, names, charts, length, forbidden):
    period = len(charts)
    allowed = accepted = 0
    for name in names:
        source = poems[name]
        prefixes = []
        for residue in range(period):
            total = 0
            counts = [0]
            prev = charts[-residue % period][source[0]]
            for i, plain in enumerate(source[1:], 1):
                glyph = charts[(i - residue) % period][plain]
                total += prev == glyph
                counts.append(total)
                prev = glyph
            prefixes.append(counts)
        for start in range(len(source) - length + 1):
            stop = start + length
            if any(name == other and start < hi and lo < stop for other, lo, hi in forbidden):
                continue
            allowed += 1
            counts = prefixes[start % period]
            zero = counts[stop - 1] == counts[start]
            candidate = [charts[t % period][letter] for t, letter in enumerate(source[start:stop])]
            direct = all(candidate[t] != candidate[t - 1] for t in range(1, len(candidate)))
            assert zero == direct
            accepted += direct
    return allowed, accepted


def main():
    start = utc()
    clock = time.perf_counter()
    section = NOTE.read_text().split("### Follow-up G — Exhaustive cap and capacity checks\n", 1)[1]
    section = section.split("\n## Results\n", 1)[0].split("\n### Follow-up", 1)[0]
    source = SOURCE.read_bytes()
    ref_bytes = REFERENCE.read_bytes()
    ref = json.loads(ref_bytes)
    assert ref["source_sha256"] == sha(source)
    poems = read_runes(source)
    audit = []
    for cell, data in ref["cells"].items():
        period, band = map(int, cell.split("/"))
        names = BANDS[band]
        namespace = f"W062-source-null-reference-band-{band}"
        for missing in data["incomplete"]:
            number = missing["number"]
            _, _, pair = build_pair(poems, period, number, namespace, names)
            assert json.loads(json.dumps(pair["phase"]["bodies"])) == missing["bodies"]
            charts = chart_book("phase", period, number, namespace)
            for capped in missing["bodies"]:
                if capped["status"] == "complete":
                    continue
                body = capped["body"]
                forbidden = [row["window"] for arm in ("phase", "feedback")
                             for row in pair[arm]["bodies"]
                             if row["body"] < body and row["status"] == "complete"]
                allowed, accepted = legal_start_count(
                    poems, names, charts, LENGTHS[body - 1], forbidden
                )
                audit.append({"cell": cell, "number": number, "body": body, "attempts": capped["attempts"],
                              "legal_starts": allowed, "no_double_starts": accepted})
    receipt = {
        "start_utc": start, "end_utc": utc(),
        "elapsed_seconds": time.perf_counter() - clock,
        "script_sha256": sha(Path(__file__).read_bytes()), "protocol_sha256": sha(section.encode()),
        "verse_reference_sha256": sha(ref_bytes),
        "reference_body_caps": audit, "tiny_capacity": tiny_capacity(),
    }
    OUTPUT.write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt), flush=True)


if __name__ == "__main__":
    main()
