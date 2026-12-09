"""Generate W438's menu and fresh packets without reading either Eye carrier."""
from collections import Counter
from itertools import chain, combinations, pairwise
from random import Random
import re
from unittest.mock import patch

from audit import check_twin, independent_replay
from cz1759_sources import normalize
from ft1578_runtime import ROOT, awake, pin, read, write
from jl1966_cases import pattern
from ls1748_data import encode
import packets
from pl1988_model import Sheets, seed
from run import WIDTHS, utc
from schedule import forward_wire
from sz1996_practice import digest

WORK = ROOT / 'generated/work_W438'
RESULTS = ROOT / 'results/work/W438'
NAMESPACE = 'W438/20261209/v1'
ALPHABET = 'abcdefghijklmnopqrstuvwxyz '
DEPTH = 30
STRATA = ((0, 7), (7, 13), (13, 19), (19, 25))
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
PUBLIC_FORKS = [(i, j, 2 if i < 3 <= j else 24 if j < 3 else
                 20 if i >= 6 else 9 if i == 4 and j >= 6 else 5)
                for i, j in combinations(range(9), 2)]
OLD_W412 = 'W412/20261205/early-v1'


def decode(rows):
    return [''.join(ALPHABET[value] for value in row) for row in rows]


def codes(rows):
    return [[ALPHABET.index(letter) for letter in row] for row in rows]


def head_mask(plain):
    return pattern([row[:DEPTH] for row in plain], 26)[0]


def check_forks(rows):
    for i, j, at in PUBLIC_FORKS:
        assert rows[i][:at] == rows[j][:at] and rows[i][at] != rows[j][at]


def check_frame(rows):
    assert tuple(map(len, rows)) == LENGTHS
    assert {row[0] for row in rows} == {66}
    assert sorted(Counter(chain.from_iterable(rows))) == list(range(83))
    assert not any(a == b for row in rows for a, b in pairwise(row))
    check_forks(rows)
    return sum(row[1:].count(66) for row in rows)


def replay_key(key, plain, glyphs):
    assert forward_wire(key['physical'], key['row'], key['sites'], plain) == glyphs
    return independent_replay(key, plain, glyphs, WIDTHS)


def source_frame():
    frame = read(packets.FRAME)['geometry']['frame']
    assert tuple(frame['lengths']) == LENGTHS
    assert list(map(tuple, frame['opening_pairs'])) == PUBLIC_FORKS
    return frame


def development_runos():
    sections = re.split(r'^RUNE ([IVXL]+)\.\n[^\n]*\n', packets.BOOK.read_text(), flags=re.M)
    names = sections[1::2]
    assert len(names) == 50 and names[16:25] == [
        'XVII', 'XVIII', 'XIX', 'XX', 'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV']
    return [(name, encode(normalize(body), 27))
            for name, body in zip(names[16:25], sections[2::2][16:25], strict=True)]


def menu(end):
    factory = Sheets(source_frame(), ())
    occupied = []
    entries = []
    dev = []
    runos = development_runos()
    for draw in range(1, 17):
        label = f'{NAMESPACE}/development/source-draw/{draw}'
        plain, source = packets.draw_source(factory, runos, occupied, label, True, end)
        heads = [row[:DEPTH] for row in plain]
        mask = head_mask(heads)
        assert tuple(map(len, heads)) == (DEPTH,) * 9
        check_forks(heads)
        if any(mask == entry['mask'] for entry in entries):
            continue
        dev.append(plain)
        entries.append(dict(index=len(entries) + 1, draw=draw, heads=decode(heads),
                            mask=mask, source=source))
        if len(entries) == 4:
            break
    if len(entries) != 4:
        raise RuntimeError(f'Only {len(entries)} distinct public head masks in 16 source draws')
    return entries, dev


def prior_sources(frame, runos, end):
    """Regenerate public source offsets only. No prior ciphertext or key access."""
    factory = Sheets(frame, ())
    windows = []
    for namespace in (packets.NAMESPACE, OLD_W412):
        for i, (start, stop) in enumerate(STRATA, 1):
            group = runos[start:stop]
            occupied = offsets_from_windows(group, windows)
            for arm in ('plant', 'wrong'):
                _, admission = packets.draw_source(
                    factory, group, occupied, f'{namespace}/cohort/{i}/{arm}', arm == 'plant', end)
                windows.extend(admission['windows'])
    assert len(windows) == 224
    return windows, factory.known_fragments


def offsets_from_windows(runos, windows):
    offset = 0
    occupied = []
    for name, body in runos:
        occupied.extend(offset + lo for rune, lo, _ in windows if rune == name)
        offset += len(body)
    return occupied


def graft(factory, template, rows):
    heads = codes(template['heads'])
    plain = [head + tail[DEPTH:] for head, tail in zip(heads, rows, strict=True)]
    transferred = []
    for (i, t), (j, s) in factory.copies:
        if t < DEPTH:
            assert plain[i][t] == plain[j][s]
        else:
            if s < DEPTH:
                transferred.append([i, t, j, s])
            plain[i][t] = plain[j][s]
    assert [row[:DEPTH] for row in plain] == heads and head_mask(plain) == template['mask']
    check_forks(plain)
    return plain, transferred


def make_packet(plain, label, end):
    width = Random(seed(f'{label}/width')).randint(8, 16)

    def check_deadline():
        if awake() >= end:
            raise TimeoutError('Packet admission deadline')

    for attempt in range(1, 129):
        with patch('cd2089_run.check', check_deadline):
            key, raw, move_draws = packets.draw_cipher(
                plain, NAMESPACE, f'{label}/key/{attempt}', width, align_glyph=False)
        wire, key, former = packets.rename_wire(raw, key)
        if packets.frame_ok(wire):
            break
    else:
        raise RuntimeError(f'{label}: exhausted the fixed 128-key admission menu')
    later_66 = check_frame(wire)
    assert replay_key(key, plain, wire) == 1027
    twin, draws = packets.euler_sheet(wire, label)
    assert all(original != changed for original, changed in zip(wire, twin, strict=True))
    changed = check_twin(wire, twin)
    twin_later_66 = check_frame(twin)
    assert later_66 == twin_later_66
    return wire, twin, key, dict(width=width, key_attempt=attempt, move_draws=move_draws,
                                 label_before_rename=former, later_66=later_66,
                                 euler_draws=draws, euler_changed=changed)


def assert_disjoint(windows):
    for _, grouped in group_by_rune(windows).items():
        spans = sorted(grouped)
        assert all(end - start == 136 for start, end in spans)
        assert all(left[1] <= right[0] for left, right in pairwise(spans))


def group_by_rune(windows):
    grouped = {}
    for rune, start, stop in windows:
        grouped.setdefault(rune, []).append((start, stop))
    return grouped


def create_fresh(entries, end):
    frame = source_frame()
    runos = packets.runos()
    prior, known = prior_sources(frame, runos, end)
    factory = Sheets(frame, known)
    selected = list(range(4))
    Random(seed(f'{NAMESPACE}/fresh/template-permutation')).shuffle(selected)
    masks = [entry['mask'] for entry in entries]
    cases = []
    answers = {}
    admissions = []
    for group_index, ((lo, hi), opening) in enumerate(zip(STRATA, selected, strict=True), 1):
        template = entries[opening]
        label = f'{NAMESPACE}/fresh/stratum/{group_index}'
        group = runos[lo:hi]
        rows, detail = packets.draw_source(factory, group, offsets_from_windows(group, prior),
                                          f'{label}/continuation', True, end)
        plain, transferred = graft(factory, template, rows)
        wire, twin, key, framing = make_packet(plain, label, end)
        details = dict(group=group_index, template=template['index'], runos=[roman for roman, _ in group],
                       source=detail, transferred=transferred, **framing)
        admissions.append(details)
        for arm, glyphs in (('plant', wire), ('euler', twin)):
            ticket = f'{seed(f"{label}/ticket/{arm}"):064x}'[:16]
            folder = WORK / 'tickets' / ticket
            folder.mkdir(parents=True)
            path = folder / 'packet.json'
            write(path, dict(ticket=ticket, glyphs=glyphs, masks=masks))
            answer = dict(arm=arm, details=details)
            if arm == 'plant':
                answer.update(key=key, plain=plain)
            answers[ticket] = answer
            cases.append(dict(ticket=ticket, packet=pin(path), answer_commitment=digest(answer)))
    assert_disjoint(prior + [window for detail in admissions for window in detail['source']['windows']])
    cases.sort(key=lambda result: result['ticket'])
    write(RESULTS / 'inputs.json', dict(utc=utc(), cases=cases, prior_windows=len(prior),
                                       fresh_windows=sum(len(d['source']['windows']) for d in admissions)))
    return cases, answers, admissions
