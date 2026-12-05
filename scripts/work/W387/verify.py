"""Verify the persisted transcripts and compressed contradiction witnesses."""

import json
from time import perf_counter

import clocks
import copies
import palettes
import replay
import trial


OUT = clocks.OUT


def load(name):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


def transcripts(file):
    entries = {}
    for line in (OUT / file).read_text(encoding="utf-8").splitlines():
        if line.startswith("=== "):
            key = int(line.split(maxsplit=2)[1])
            assert key not in entries
            entries[key] = []
        elif line:
            name, content = line.split(" |", 1)
            assert name == trial.PANELS[len(entries[key])] and content.endswith("|")
            entries[key].append(content[:-1])
    return entries


def powers(value, shift):
    source = (value // 25, value // 5 % 5, value % 5)
    for power in range(1, 6):
        digits = "".join(str((digit + power * d) % 5) for digit, d in zip(source, shift))
        arrived = int(digits, 5)
        if arrived < 83:
            return arrived
    raise AssertionError("first return missing")


def verify_text(packet, schedule, reset, frames, chart, physical):
    assert tuple(map(len, packet)) == trial.LENGTHS
    for text, frame, (rows, coords, _, raw) in zip(packet, frames, physical):
        ciphertext = [frame]
        position = 0
        for width in clocks.ref_lengths(coords, reset):
            for step in range(width):
                source_rank = trial.ALPHABET.index(text[position + step])
                rank = powers(source_rank, schedule[step % len(schedule)])
                ciphertext.append(chart[rank])
            position += width
        assert position == len(text)
        assert ciphertext == raw and replay.pack(ciphertext, coords, list(map(len, rows))) == rows


def expand_receipt(encoded, direction):
    single, linked = encoded
    numbers = []
    for chunk in single.split(",") if single else []:
        ends = tuple(map(int, chunk.split("-")))
        numbers.extend(range(ends[0], ends[-1] + 1))
    return [[i] for i in numbers[::direction]] + linked


def verify_cores(result, coords, labels, table):
    total = 0
    for item, direction in zip(result, (1, -1)):
        pairs, sites, encoding = item
        cores = expand_receipt(encoding, direction)
        assert pairs == len(cores)
        used = set()
        touched = set()
        verified_sites = 0
        for core in cores:
            assert 0 < len(core) == len(set(core)) and all(0 <= i < len(coords) for i in core)
            assert used.isdisjoint(core)
            used.update(core)
            assert not copies.independent_images([labels[i] for i in core], table, 83)[0]
            endpoints = {(a, t) for i in core for a, t in (coords[i][:2], coords[i][2:])}
            if touched.isdisjoint(endpoints):
                touched.update(endpoints)
                verified_sites += 1
        assert sites == verified_sites
        total += len(cores)
    return total


def audit_repairs(physical, oracle):
    rows = copies.windows()
    groups = dict(rows, EARLY=copies.union(list(rows.values())[:5]),
                  LATE=copies.union(list(rows.values())[5:]), ALL=copies.union(rows.values()))
    raw = [entry[3][1:] for entry in physical]
    total = 0
    for file in ("repair_shared.json", "repair_loose.json"):
        loose = "loose" in file
        for (reset, name, direction, beat), scopes in load(file)["data"]:
            schedule = palettes.remapped_schedule(name, direction, trial.IDENTITY, beat)
            period = len(schedule)
            table = copies.pair_tables(schedule, oracle)
            clock = [[i % period for n in clocks.ref_lengths(panel[1], reset) for i in range(n)]
                     for panel in physical]
            for key, result in scopes.items():
                coords = groups[key]
                if loose:
                    a, _, b, _ = coords[0]
                    origins = [copies.origins_for(x, y, a, b) for x in range(period) for y in range(period)]
                    assert len(origins) == len(result)
                else:
                    origins, result = [copies.origins_for()], [result]
                for vector, case in zip(origins, result):
                    labels = [(raw[a][t], raw[b][u], (clock[a][t] + vector[a]) % period,
                               (clock[b][u] + vector[b]) % period) for a, t, b, u in coords]
                    total += verify_cores(case, coords, labels, table)
    return total


def main():
    start = perf_counter()
    _, frames, chart, physical, pins = trial.read_eye()
    primary = load("primary.json")
    primary_outputs = transcripts("literal_readout.txt")
    primary_outputs.update(transcripts("control_readout.txt"))
    assert set(primary_outputs) == set(range(6)) | {primary["selected_control"]}
    for index, text in primary_outputs.items():
        record = primary["settings"][index]
        assert trial.fingerprint(text) == record["output_sha256"]
        verify_text(text, replay.schedule(*record["setting"]), "body", frames, chart, physical)

    followup = load("clocks.json")
    extra = transcripts("clock_readout.txt")
    assert len(extra) == followup["new_packets"]
    for index, text in extra.items():
        record = followup["records"][index]
        assert trial.fingerprint(text) == record["sha256"]
        reset, name, direction, beat = record["setting"]
        schedule = replay.schedule(name, direction, trial.IDENTITY)
        verify_text(text, schedule[beat:] + schedule[:beat], reset, frames, chart, physical)

    witnesses = audit_repairs(physical, replay.cycle_tables())
    names = ("primary.json", "literal_readout.txt", "control_readout.txt", "clocks.json", "clock_readout.txt",
             "palettes.json", "copies.json", "doubles.json", "repair_shared.json", "repair_loose.json",
             "repertoire.json", "repertoire_proof.json")
    sizes = {name: (OUT / name).stat().st_size for name in names}
    assert max(sizes.values()) < 2**20 and sum(sizes.values()) < 5 * 2**20
    trial.write_json(OUT / "verification.json", {
        "sha256": pins, "readouts_verified": len(primary_outputs) + len(extra), "conflicts_verified": witnesses,
        "results_bytes": sizes, "wall_seconds": perf_counter() - start,
    })


if __name__ == "__main__":
    main()
