"""Independently replay observed coordinates and shifted packet scores."""

import json
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from random import Random
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W048"
sys.path.insert(0, str(ROOT / "scripts"))
import corpus


def load_physical_bodies():
    raw = corpus.load()
    packet = []
    for name in corpus.NAMES:
        trigrams = corpus.triangles(raw[name]["rows"])
        rebuilt = [glyph["value"] for glyph in trigrams]
        assert rebuilt == raw[name]["values"], name
        packet.append(rebuilt[1:])
    return packet


def label_groups(packet, width, end):
    def anchor(body):
        return len(body) if end else len(body) // 2 + width // 2

    for offset in range(width):
        groups = defaultdict(list)
        for panel, body in enumerate(packet):
            coordinate = anchor(body) - (width - offset)
            groups[body[coordinate]].append((panel, coordinate))
        yield offset, groups


def replay_hits(packet, width, end):
    hits = []
    for offset, groups in label_groups(packet, width, end):
        for glyph, members in groups.items():
            for (p, x), (q, y) in combinations(members, 2):
                hits.append([p, q, offset, x, y, glyph])
    return sorted(hits)


def match_count(packet, width, end):
    return sum(len(group) * (len(group) - 1) // 2
               for _, groups in label_groups(packet, width, end) for group in groups.values())


def legal_orbit(body, start):
    size = len(body) - start
    orbit = {}
    for shift in range(size):
        rotated = body[:start] + [body[start + (cell + shift) % size] for cell in range(size)]
        if all(a != b for a, b in zip(rotated[1:], rotated)):
            orbit[shift] = rotated
    return orbit


def replay(packet, result, widths, start, draws):
    observed_hit_count = 0
    orbits = [legal_orbit(body, start) for body in packet]
    assert [len(orbit) for orbit in orbits] == result["legal_shift_counts"]
    assert len(result["shift_vectors"]) == draws
    for width in widths:
        at_width = result["widths"][str(width)]
        end_hits = replay_hits(packet, width, True)
        middle_hits = replay_hits(packet, width, False)
        assert end_hits == sorted(at_width["end_hits"])
        assert middle_hits == sorted(at_width["middle_hits"])
        assert len(end_hits) - len(middle_hits) == at_width["difference"]
        observed_hit_count += len(end_hits) + len(middle_hits)

    rng = Random(result["seed"])
    rejections = [0] * len(packet)
    for draw, recorded_shifts in enumerate(result["shift_vectors"]):
        shifted = []
        for panel, (body, orbit) in enumerate(zip(packet, orbits)):
            while True:
                shift = rng.randrange(len(body) - start)
                if shift in orbit:
                    break
                rejections[panel] += 1
            assert shift == recorded_shifts[panel]
            shifted.append(orbit[shift])
        for width in widths:
            expected = match_count(shifted, width, True) - match_count(shifted, width, False)
            assert expected == result["widths"][str(width)]["null_differences"][draw]
    assert rejections == result["rejected_offsets"]

    for width in widths:
        at_width = result["widths"][str(width)]
        histogram = Counter(at_width["null_differences"])
        tail_count = sum(count for score, count in histogram.items() if score >= at_width["difference"])
        assert {str(score): count for score, count in histogram.items()} == at_width["null_histogram"]
        assert tail_count == at_width["inclusive_exceedances"]
        assert (tail_count + 1) / (draws + 1) == at_width["inclusive_tail"]
    return {"observed_hits": observed_hit_count, "null_packet_differences": len(widths) * draws,
            "accepted_rotation_offsets": len(packet) * draws}


def main():
    started = perf_counter()
    result = json.loads((OUT / "windows.json").read_text(encoding="utf-8"))
    eye = load_physical_bodies()
    assert corpus.NAMES == result["names"]
    assert [len(body) for body in eye] == result["lengths"]
    packets = {"eye": eye, "closing_control": result["control_bodies"]["end"],
               "middle_only_control": result["control_bodies"]["middle"]}
    audit = {name: replay(packet, result[name], result["widths"], result["suffix_start"], result["null_draws"])
             for name, packet in packets.items()}
    audit["status"] = "passed"
    (OUT / "replay.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(f"Independent replay passed in {perf_counter() - started:.3f} s")


if __name__ == "__main__":
    main()
