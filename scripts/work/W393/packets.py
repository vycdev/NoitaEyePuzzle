"""Synthetic W393 packet creation. The controller retains all answers in memory."""
from collections import Counter, defaultdict
from itertools import chain, pairwise
from pathlib import Path
from random import Random
import re
from time import process_time
from unittest.mock import patch

from cd2089_run import draw_cipher
from cz1759_model import prefix_lengths
from cz1759_sources import normalize
from dr2012_model import CELLS, LENGTHS, N, SPACE, replay
from ft1578_runtime import ROOT, awake, pin, read, write
from jl1966_cases import pattern
from ls1748_data import encode
from pl1988_model import Sheets, seed
from sz1996_practice import digest

NAMESPACE = 'W393/20261205/v1'
BOOK = ROOT / 'data/reference_texts/kalevala_english_pg5186.txt'
FRAME = ROOT / 'results/forkdrift3_1850_20261126/STAGE0.json'
RESULTS = ROOT / 'results/work/W393'
WORK = ROOT / 'generated/work_W393'


def runos():
    sections = re.split(r'^RUNE ([IVXL]+)\.\n[^\n]*\n', BOOK.read_text(), flags=re.M)
    sections[-1] = sections[-1].split('\nGLOSSARY\n', 1)[0]
    names = sections[1::2]
    assert len(names) == 50 and names[25] == 'XXVI' and names[-1] == 'L'
    return [(roman, encode(normalize(body), SPACE + 1))
            for roman, body in zip(names[25:], sections[52::2], strict=True)]


def draw_source(factory, runes, occupied, label, wanted, end):
    body = list(b''.join(fragment for _, fragment in runes))
    endpoints = []
    for rune, fragment in runes:
        start = endpoints[-1][2] if endpoints else 0
        endpoints.append((rune, start, start + len(fragment)))
    width = factory.width
    for attempt in range(16384):
        if awake() >= end:
            raise TimeoutError('Source admission ended at the task deadline')
        rows, offsets = factory.tree_source(body, seed(f'{label}/source/{attempt}'), 'P')
        first = rows[0][0]
        if first == SPACE or (first == ord('t') - ord('a')) != wanted:
            continue
        ordered = sorted([*occupied, *offsets])
        if any(b - a < width for a, b in pairwise(ordered)):
            continue
        windows = [[rune, offset - start, offset - start + width]
                   for offset in offsets for rune, start, end_pos in endpoints
                   if start <= offset and offset + width <= end_pos]
        if len(windows) != len(offsets):
            continue
        fragments = {digest(list(body[o:o + width])) for o in offsets}
        if len(fragments) != len(offsets) or not fragments.isdisjoint(factory.known_fragments):
            continue
        factory.known_fragments.update(fragments)
        occupied.extend(offsets)
        rows = list(map(list, rows))
        for (i, t), (j, s) in factory.copies:
            rows[i][t] = rows[j][s]
        assert prefix_lengths(rows) == factory.forks
        assert all(row[0] == first for row in rows)
        return rows, dict(windows=windows, source_attempt=attempt + 1, start=chr(first + ord('a')))
    raise RuntimeError(f'{label}: exhausted the fixed source admission menu')


def frame_ok(glyphs):
    return (list(map(len, glyphs)) == LENGTHS and all(row[0] == 66 for row in glyphs)
            and set(chain.from_iterable(glyphs)) == set(range(N))
            and all(a != b for row in glyphs for a, b in pairwise(row)))


def rename_wire(glyphs, key):
    first = glyphs[0][0]
    rename = list(range(N))
    rename[first], rename[66] = 66, first
    glyphs = [[rename[glyph] for glyph in row] for row in glyphs]
    key = key | {'physical': [rename[glyph] for glyph in key['physical']]}
    return glyphs, key, first


def euler_row(row, rng):
    adjacency = defaultdict(list)
    source = row[29:]
    for a, b in pairwise(source):
        adjacency[a].append(b)
    for successors in adjacency.values():
        rng.shuffle(successors)
    stack = [source[0]]
    trail = []
    while stack:
        successors = adjacency[stack[-1]]
        if successors:
            stack.append(successors.pop())
        else:
            trail.append(stack.pop())
    return row[:29] + trail[::-1]


def euler_sheet(glyphs, label):
    rows = []
    counts = []
    for i, row in enumerate(glyphs):
        rng = Random(seed(f'{label}/euler/{i}'))
        for attempt in range(1, 129):
            twin = euler_row(row, rng)
            if twin != row:
                break
        else:
            raise RuntimeError(f'{label}/{i}: no changed suffix in the Euler menu')
        assert twin[:30] == row[:30] and twin[-1] == row[-1]
        assert Counter(pairwise(twin)) == Counter(pairwise(row))
        rows.append(twin)
        counts.append(attempt)
    assert frame_ok(rows)
    return rows, counts


def create(folder, end):
    started = process_time()
    factory = Sheets(read(FRAME)['geometry']['frame'], ())
    runes = runos()
    tickets = []
    truth = {}
    admissions = []

    def check():
        if awake() >= end:
            raise TimeoutError('Packet admission ended at the task deadline')

    for i, (lo, hi) in enumerate(((0, 7), (7, 13), (13, 19), (19, 25))):
        label = f'{NAMESPACE}/cohort/{i + 1}'
        runes_here = runes[lo:hi]
        occupied = []
        plain, source = draw_source(factory, runes_here, occupied, f'{label}/plant', True, end)
        wrong, wrong_source = draw_source(factory, runes_here, occupied, f'{label}/wrong', False, end)
        width = Random(seed(f'{label}/width')).randint(8, 16)
        for attempt in range(1, 129):
            with patch('cd2089_run.check', check):
                key, raw, move_draws = draw_cipher(plain, NAMESPACE, f'{label}/key/{attempt}', width,
                                                   align_glyph=False)
            glyphs, key, first = rename_wire(raw, key)
            if frame_ok(glyphs):
                break
        else:
            raise RuntimeError(f'{label}: full inventory/framing admission failed')
        assert prefix_lengths(glyphs) == factory.forks
        assert replay(key, plain, glyphs) == LENGTHS
        assert sum(map(len, glyphs)) == CELLS
        crib = pattern([row[:30] for row in plain], SPACE)[0]
        wrong_crib = pattern([row[:30] for row in wrong], SPACE)[0]
        assert crib != wrong_crib
        euler, euler_draws = euler_sheet(glyphs, label)
        detail = dict(group=i+1, runos=[roman for roman, _ in runes_here], width=width,
                      source=source, wrong_source=wrong_source, key_attempt=attempt,
                      legal_move_draws=move_draws, label_before_rename=first, euler_draws=euler_draws)
        admissions.append(detail)
        for arm, wire, opening in (('plant', glyphs, crib), ('wrong', glyphs, wrong_crib), ('euler', euler, crib)):
            ticket = f'{seed(f"{label}/ticket/{arm}"):064x}'[:16]
            box = folder / ticket
            box.mkdir(parents=True, exist_ok=False)
            path = box / 'packet.json'
            write(path, dict(ticket=ticket, glyphs=wire, crib=opening))
            answer = dict(arm=arm, group=i+1, details=detail)
            if arm == 'plant':
                answer.update(key=key, plain=plain)
            truth[ticket] = answer
            tickets.append(dict(ticket=ticket, packet=pin(path), answer_commitment=digest(answer)))
    tickets.sort(key=lambda t: t['ticket'])
    write(RESULTS / 'inputs.json', dict(book=pin(BOOK), geometry=pin(FRAME), tickets=tickets,
                                       admission_cpu_s=process_time()-started))
    return tickets, truth, admissions
