"""Pinned synthetic sheets, word-length prior, and retained step 2021 inputs."""
from dataclasses import dataclass
from hashlib import sha256
from math import log
from random import Random

from ds2017_schedules import opening_nodes
from ft1578_runtime import ROOT, read, verify
from md2014_data import OUT as MD, PLANTS
from nj1775_run import parse_body
from wb2008_model import prefix_schedule

OUT = ROOT / "results/banktree_2021_20261128"
WORK = OUT / "generated"
DS = ROOT / "results/deckseed_2017_20261128"
CO = ROOT.with_name("NoitaEyePuzzle-lane3")
WB = ROOT.with_name("NoitaEyePuzzle-lane2")
CO_PROTOCOL = "results/cipheronly_2000_20261128/PROTOCOL.json"
WB_RESULTS = "results/windowbank_2008_20261128"
CONTROLS = {"W4": "fi1", "shuffle": "en1"}
CASES = (*PLANTS, *CONTROLS)
POSITIONS = (10, 25, 50, 75, 100)
BLOCK = 8
DRAWS = 200
TAIL = 32
MIX_FLAT = .02


def rng_for(label):
    return Random(int.from_bytes(sha256(f"bt2021/{label}".encode()).digest()[:8], "big"))


def archive(spec, source=ROOT):
    path = source / spec["path"]
    verify(spec, path)
    return read(path)


def prior():
    try:
        protocol = read(CO / CO_PROTOCOL)["training_pins"]
    except TypeError:
        protocol = read(ROOT / CO_PROTOCOL)["training_pins"]
    models = {}
    for language, specs in protocol.items():
        length_counts = [0] * (TAIL + 1)
        tokens = spaces = 0
        tail_extensions = 0
        for spec in specs.values():
            path = CO / spec["path"]
            if not path.is_file():
                path = ROOT / spec["path"]
            verify(spec, path)
            _, body = parse_body(path.read_text(encoding="utf-8-sig"))
            tokens += len(body)
            spaces += body.count(" ")
            for word in body.split(" "):
                size = len(word)
                length_counts[min(size, TAIL)] += 1
                tail_extensions += max(0, size - TAIL)
        hazard = [(spaces + .5) / (tokens + 1)]
        for age in range(TAIL + 1):
            suffix = sum(length_counts[age:]) + (tail_extensions if age == TAIL else 0)
            hazard.append((length_counts[age] + .5) / (suffix + 1))
        models[language] = dict(hazard=hazard, pins=specs, normalized_chars=tokens, spaces=spaces,
                                length_counts=length_counts, tail_extensions=tail_extensions)
    mixed = [(1 - MIX_FLAT) * (en + fi) / 2 + MIX_FLAT / 2
             for en, fi in zip(models["en"]["hazard"], models["fi"]["hazard"], strict=True)]
    return dict(by_language=models, hazard=mixed, flat_weight=MIX_FLAT, tail_age=TAIL)


@dataclass
class Sheet:
    packet: dict
    nodes: tuple
    reference: str
    source: str
    ends: list

    def flags(self, bits):
        flags = [[-1] * len(body) for body in self.packet["ciphertext"]]
        for (clock, bodies), bit in zip(self.nodes, bits):
            for body in bodies:
                flags[body][clock] = int(bit)
        return flags


def make_sheet(packet, plaintext, source):
    ceiling = prefix_schedule(packet, plaintext)
    ends = [sum(flag >= 0 for flag in row) for row in ceiling]
    nodes = tuple(opening_nodes(packet["ciphertext"], ends))
    reference = "".join(str(ceiling[bodies[0]][clock]) for clock, bodies in nodes)
    sheet = Sheet(packet, nodes, reference, source, ends)
    assert sheet.flags(reference) == ceiling
    return sheet


def sheets():
    specs = read(MD / "STAGE2_PACKETS.json")["cases"]
    keys = {case: archive(specs[case]["answer"]) for case in PLANTS}
    result = {}
    for case in CASES:
        source = CONTROLS.get(case, case)
        packet = archive(specs[case]["packet"])
        original_packet = archive(specs[case]["archive_packet"], WB)
        assert {k: packet[k] for k in original_packet} == original_packet
        result[case] = make_sheet(packet, keys[source]["plaintext"], source)
    return result, keys, specs


def extension_ages(nodes, prefix, body_count):
    ages = [-1] * body_count
    for (_, bodies), bit in zip(nodes, prefix):
        for body in bodies:
            ages[body] = 0 if bit == "1" else max(1, ages[body] + 1)
    return ages


def extensions(sheet, depth, width, hazard, label):
    prefix = sheet.reference[:depth - width]
    truth = sheet.reference[depth - width:depth]
    window = sheet.nodes[depth - width:depth]
    prior_ages = extension_ages(sheet.nodes, prefix, len(sheet.ends))
    random = rng_for(label)

    def priority(bits):
        ages = prior_ages.copy()
        log_p = 0.0
        for (_, bodies), bit in zip(window, bits, strict=True):
            age = ages[bodies[0]]
            assert all(ages[body] == age for body in bodies)
            p = hazard[min(age + 1, len(hazard) - 1)]
            log_p += log(p if bit == "1" else 1 - p)
            for body in bodies:
                ages[body] = 0 if bit == "1" else max(1, age + 1)
        return log(-log(1.0 - random.random())) - log_p, bits

    universe = (format(n, f"0{width}b") for n in range(1 << width))
    wrong = sorted(priority(bits) for bits in universe if bits != truth)
    return prefix, [truth, *(bits for _, bits in wrong)]


def tree_wire(sheet, hazard, mode, cap, deadline, windows=()):
    glyphs = sheet.packet["ciphertext"]
    offsets = [0]
    for row in glyphs:
        offsets.append(offsets[-1] + len(row))
    rows = [[mode, cap, deadline], [len(glyphs), 0], *([len(row), *row] for row in glyphs)]
    if mode != "phase":
        rows.append(sheet.packet["move"])
    rows.extend(([len(sheet.nodes), len(hazard)], hazard))
    rows.extend([len(bodies), *(offsets[body] + clock for body in bodies)]
                for clock, bodies in sheet.nodes)
    if mode in ("curve", "phase"):
        rows.append([len(windows)])
        for prefix, candidates in windows:
            rows.append([prefix or "-", len(candidates), *(bits or "-" for bits in candidates)])
    return "".join(" ".join(map(str, row)) + "\n" for row in rows)
