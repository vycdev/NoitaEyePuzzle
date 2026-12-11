"""Verify cited opening contradictions directly from CSV cells and masks."""
from collections import defaultdict
import csv
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

from frame import NAMES, ORDER, TRIGRAMS
from ft1578_runtime import pin, read, verify, write
from run_eye import FOLDER
from verify_build import RESULTS, utc

N = 83
SPACE = 26
READER = 'Distinct readers forced to coincide'
CYCLE = 'Nonzero reader-offset cycle'
BOARD = 'Two glyphs forced to one board slot'


@dataclass(frozen=True)
class Read:
    anchor: tuple[int, ...]
    glyph: int
    token: int
    shift: int


def contradiction(observations):
    """Close the modular difference constraints induced by these observations."""
    readers = {p.token for p in observations}
    distance = {(r, r): 0 for r in readers}
    shared_boards = [(a, b) for a, b in combinations(observations, 2) if a.anchor == b.anchor]

    def put(a, b, delta):
        old = distance.setdefault((a, b), delta)
        return old == delta

    for a, b in shared_boards:
        if a.glyph != b.glyph:
            continue
        delta = (a.shift - b.shift) % N
        if not put(a.token, b.token, delta) or not put(b.token, a.token, -delta % N):
            return CYCLE
    for via in readers:
        for start in readers:
            if (start, via) not in distance:
                continue
            for end in readers:
                if (via, end) not in distance:
                    continue
                total = (distance[start, via] + distance[via, end]) % N
                if not put(start, end, total):
                    return CYCLE
    if any(a != b and delta == 0 for (a, b), delta in distance.items()):
        return READER
    for a, b in shared_boards:
        if a.glyph != b.glyph and distance.get((a.token, b.token)) == (a.shift - b.shift) % N:
            return BOARD
    return None


def controls():
    root, other = (), (66,)
    collision = [Read(root, 10, 4, 0), Read(root, 10, 6, 0)]
    offsets = [Read(root, 11, 4, 0), Read(root, 11, 6, 2),
               Read(other, 12, 4, 1), Read(other, 12, 6, 4)]
    board = [Read(other, 11, 4, 0), Read(other, 12, 4, 0)]
    consistent = offsets[:-1] + [Read(other, 12, 6, 3)]
    two_boards = [Read(root, 11, 4, 0), Read(other, 12, 4, 0)]
    outcomes = [contradiction(points) for points in (collision, offsets, board, consistent, two_boards)]
    assert outcomes == [READER, CYCLE, BOARD, None, None]
    return outcomes


def minimal(observations, expected):
    for count in range(2, len(observations) + 1):
        for keys in combinations(observations, count):
            if contradiction([observations[k] for k in keys]) == expected:
                return keys
    raise AssertionError(f'No cited subset proves {expected}')


def verify_points(points, raw, masks, wire):
    verified = {}
    anchor_masks = {}
    for body, cell, glyph, token, given_shift in points:
        mask = masks[body - 1]
        assert raw[body - 1][cell] == glyph == wire[body - 1][cell - 1]
        assert mask[cell - 1] == token
        preceding = mask[:cell - 1]
        last_space = max((i for i, t in enumerate(preceding, 1) if t == SPACE), default=0)
        anchor = tuple(raw[body - 1][i] for i in range(1, 1 + last_space))
        assert anchor_masks.setdefault(anchor, mask[:last_space]) == mask[:last_space]
        shift = cell - 1 - last_space
        assert shift == given_shift
        verified[body, cell] = Read(anchor, glyph, token, shift)
    return verified


def main():
    control_outcomes = controls()
    audit = read(RESULTS / 'audit.json')
    verify(audit['seal'])
    packet = read(FOLDER / 'packet.json')
    raw = defaultdict(dict)
    with TRIGRAMS.open(newline='', encoding='utf-8') as stream:
        for row in csv.DictReader(stream):
            raw[row['message']][int(row['index'])] = int(row['value'])
    assert set(raw) == set(NAMES)
    raw = [raw[name] for name in NAMES]
    report = {}
    for template, proof in audit['opening_certificates'].items():
        mask = packet['masks'][int(template) - 1]
        cited = set(tuple(point) for point in proof.get('observations', []))
        cited.update(tuple(point) for path in proof.get('paths', []) for link in path for point in link)
        checked = verify_points(sorted(cited), raw, mask, packet['glyphs'])
        assert contradiction(list(checked.values())) == proof['kind']
        keys = minimal(checked, proof['kind'])
        report[template] = dict(kind=proof['kind'], cited_cells=len(checked), minimum_cells=len(keys),
                                observations=[dict(panel=ORDER[b - 1], body_cell_1based=t,
                                                   raw_cell_0based=t, glyph=checked[b, t].glyph,
                                                   token=checked[b, t].token, offset=checked[b, t].shift,
                                                   space_anchor_body_cell_1based=len(checked[b, t].anchor))
                                              for b, t in keys])
    assert len(report) == 4
    write(RESULTS / 'certificates.json',
          dict(utc=utc(), audit=pin(RESULTS / 'audit.json'), verifier=pin(Path(__file__)),
               control_outcomes=control_outcomes, verified=report))


if __name__ == '__main__':
    main()
