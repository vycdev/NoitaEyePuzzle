"""Calibrate exact common-start subset size under two matched randomizations."""

from collections import Counter
import json
from pathlib import Path
import random
import time

from controls import ALPHABET, PERIOD, no_doubles
from groups import GroupMenu
from literal import physical_bodies
from run import CPU_LIMIT, NOTE, OUT, digest, earlier_cpu, read, utc


def randomize(packet, kind, number):
    rng = random.Random(f"W136|sharing-null|{kind}|{number}")
    accepted = []
    proposals = []
    width = 1 if kind == "cell" else 11
    for body in packet:
        prefix, suffix = body[:24], body[24:]
        solid = len(suffix) // width * width
        movable = tuple(suffix[i:i + width] for i in range(0, solid, width))
        tail = suffix[solid:]
        for attempt in range(1, 2049):
            blocks = rng.sample(movable, len(movable))
            result = prefix + tuple(glyph for block in blocks for glyph in block) + tail
            if no_doubles(result):
                assert result[:24] == prefix and Counter(result) == Counter(body)
                assert result[24 + solid:] == tail
                assert Counter(result[i:i + width] for i in range(24, 24 + solid, width)) == Counter(movable)
                accepted.append(result)
                proposals.append(attempt)
                break
        else:
            return None, [*proposals, 2048]
    return tuple(accepted), proposals


def score(packet):
    packed = GroupMenu(packet, PERIOD, ALPHABET, False)
    literal = GroupMenu(packet, PERIOD, ALPHABET, True)
    assert packed.grades == literal.grades
    passing = [bin(mask).count("1") for mask, status in enumerate(packed.grades)
               if status == "passes"]
    return max(passing, default=0), len(passing)


def main():
    begin = time.process_time()
    start_utc = utc()
    wall = time.perf_counter()
    previous_cpu = earlier_cpu()
    for stage in ("beam", "activation", "residue_null", "groups"):
        previous_cpu += read(stage)["cpu_seconds"]
    previous_cpu += read("groups_attempt")["cpu_seconds_charged"]
    deadline = begin + min(180, CPU_LIMIT - previous_cpu - 1) - 1
    packet = physical_bodies()
    eye, eye_passes = score(packet)
    assert eye == read("groups")["common_subsets"]["maximum_subset_size"]
    data = {"eye_score": eye, "eye_passes": eye_passes, "subset_menu": 511, "cohorts": {}}
    for kind in ("cell", "block"):
        rows = []
        distribution = Counter()
        for number in range(1, 200):
            if time.process_time() >= deadline:
                rows.append({"number": number, "status": "CPU cap"})
                continue
            null, proposals = randomize(packet, kind, number)
            if null is None:
                rows.append({"number": number, "status": "shuffle cap", "proposals": proposals})
                continue
            maximum, count = score(null)
            distribution[maximum] += 1
            rows.append({
                "number": number, "score": maximum, "passing_subsets": count, "proposals": proposals,
                "body_sha256": digest(b"".join(map(bytes, null))),
            })
        known = sum(distribution.values())
        at_least_eye = sum(count for value, count in distribution.items() if value >= eye)
        numerator = [1 + at_least_eye, 1 + at_least_eye + 199 - known]
        data["cohorts"][kind] = {
            "distribution": dict(distribution), "rows": rows, "tail_numerators": numerator,
            "tail_denominator": 200,
        }
        print(kind, dict(sorted(distribution.items())), numerator, "of 200", flush=True)
    data["criterion_met"] = all(row["tail_numerators"][1] <= 10 for row in data["cohorts"].values())
    protocol = NOTE.read_text().split("### Follow-up E")[1].split("\n##", 1)[0].strip()
    cpu = time.process_time() - begin
    assert cpu < 180 and previous_cpu + cpu < CPU_LIMIT
    data.update(
        protocol_sha256=digest(protocol.encode()), script_sha256=digest(Path(__file__).read_bytes()),
        cpu_seconds=cpu, previous_cpu_seconds=previous_cpu,
        start_utc=start_utc, end_utc=utc(), wall_seconds=time.perf_counter() - wall,
    )
    output = OUT / "sharing_null.json"
    assert not output.exists()
    output.write_text(json.dumps(data, separators=(",", ":"), sort_keys=True) + "\n")
    print("sharing null", data["start_utc"], data["end_utc"], round(cpu, 3), flush=True)


if __name__ == "__main__":
    main()
