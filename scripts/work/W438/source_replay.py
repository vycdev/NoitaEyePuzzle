"""Reconstruct the public head and holdout source text independently after sealing."""
from collections import defaultdict
from hashlib import sha256
from random import Random
import re
from unicodedata import combining, normalize

from ft1578_runtime import ROOT, awake, pin, read, verify, write
from run import utc
from source import (LENGTHS, NAMESPACE, RESULTS, WORK, assert_disjoint, decode, packets,
                    prior_sources, source_frame)
from sz1996_practice import digest


def public_book():
    """Find runo title lines and implement the as-published A27 projection."""
    records = {}
    rune = None
    lines = iter(packets.BOOK.read_text().splitlines())
    for line in lines:
        match = re.fullmatch(r'RUNE ([IVXL]+)\.', line)
        if match:
            rune = match[1]
            records[rune] = []
            next(lines)
        elif line == 'GLOSSARY':
            break
        elif rune:
            records[rune].append(line)
    assert len(records) == 50
    result = {}
    for rune, content in records.items():
        decomposed = normalize('NFKD', '\n'.join(content).lower())
        bare = ''.join(ch for ch in decomposed if not combining(ch))
        result[rune] = ' '.join(re.findall('[a-z]+', bare))
    return result


def copy_components(windows):
    neighborhood = defaultdict(set)
    for i, a, j, b, length in windows:
        for clock in range(length):
            one, two = (i, a+clock), (j, b+clock)
            neighborhood[one].add(two)
            neighborhood[two].add(one)
    pending = set(neighborhood)
    groups = []
    while pending:
        head = min(pending)
        members = {head}
        queue = [head]
        while queue:
            new = neighborhood[queue.pop()] - members
            queue.extend(new)
            members.update(new)
        pending.difference_update(members)
        groups.append(sorted(members))
    return groups


def reconstruct(book, runos, label, admissions, frame, head_text=None):
    raw = ''.join(book[rune] for rune in runos)
    offsets = {}
    next_start = 0
    for rune in runos:
        offsets[rune] = next_start
        next_start += len(book[rune])
    candidate = admissions['source_attempt'] - 1
    seed = int.from_bytes(sha256(f'pl1988-v1/{label}/source/{candidate}'.encode()).digest(), 'big')
    rng = Random(seed)
    windows = iter(admissions['windows'])
    forced = []

    def next_window():
        rune, at, stop = next(windows)
        absolute = rng.randrange(len(raw)-136)
        assert absolute == offsets[rune] + at and stop == at + 136
        chunk = book[rune][at:stop]
        assert len(chunk) == 136 and chunk == raw[absolute:absolute+136]
        return chunk

    initial = next_window()
    rows = {i: initial for i in range(9)}
    alphabet = 'abcdefghijklmnopqrstuvwxyz '
    for clock, siblings in frame['opening_tree']:
        prefix = rows[siblings[0][0]][:clock]
        used = set()
        for branch in siblings:
            next_fragment = next_window()
            fork_letter = next_fragment[clock]
            if fork_letter in used:
                replacement = rng.choice([candidate for candidate in alphabet if candidate not in used])
                forced.append([branch, clock, fork_letter, replacement])
                fork_letter = replacement
            used.add(fork_letter)
            for i in branch:
                rows[i] = prefix + fork_letter + next_fragment[clock+1:]
    assert next(windows, None) is None
    assert {row[0] for row in rows.values()} == {admissions['start']} == {'t'}
    plain = [list(rows[i][:n]) for i, n in enumerate(LENGTHS)]
    if head_text is not None:
        for i, head in enumerate(head_text):
            plain[i][:30] = head

    transferred = []
    for group in copy_components(frame['planted_windows']):
        (j, s), *aliases = group
        for i, t in aliases:
            if head_text is not None and t < 30:
                assert plain[i][t] == plain[j][s]
                continue
            if head_text is not None and s < 30:
                transferred.append([i, t, j, s])
            plain[i][t] = plain[j][s]
    return [''.join(row) for row in plain], sorted(transferred), forced


def main():
    menu = read(RESULTS / 'menu.json')['entries']
    reveal = read(WORK / 'reveal.json')
    seal = read(ROOT / verify(reveal['seal'])['path'])
    registered = {case['ticket']: case for case in read(ROOT / verify(seal['inputs'])['path'])['cases']}
    frame = source_frame()
    book = public_book()
    dev_checks = []
    for entry in menu:
        label = f"{NAMESPACE}/development/source-draw/{entry['draw']}"
        text, _, splits = reconstruct(book, list(book)[16:25], label, entry['source'], frame)
        assert [line[:30] for line in text] == entry['heads']
        dev_checks.append(dict(template=entry['index'], head_cells=270, forced_split_letters=splits))
    fresh_checks = []
    prior, _ = prior_sources(frame, packets.runos(), awake()+60.)
    for ticket, answer in reveal['answers'].items():
        assert digest(answer) == registered[ticket]['answer_commitment']
        if answer['arm'] != 'plant':
            continue
        detail = answer['details']
        label = f"{NAMESPACE}/fresh/stratum/{detail['group']}/continuation"
        head = menu[detail['template']-1]['heads']
        text, transfers, splits = reconstruct(book, detail['runos'], label, detail['source'], frame, head)
        assert text == decode(answer['plain']) and transfers == sorted(detail['transferred'])
        fresh_checks.append(dict(group=detail['group'], source_cells=sum(map(len, text)),
                                 copy_transfers=transfers, forced_split_letters=splits))
    reservations = [w for detail in reveal['admissions'] for w in detail['source']['windows']]
    assert len(prior) == 224 and len(reservations) == 56
    assert_disjoint(prior + reservations)
    write(RESULTS / 'source_replay.json',
          dict(utc=utc(), script=pin(ROOT / 'scripts/work/W438/source_replay.py'),
               seal=reveal['seal'], development=dev_checks, fresh=sorted(fresh_checks, key=lambda a:a['group']),
               fresh_windows=len(reservations), prior_windows=len(prior)))


if __name__ == '__main__':
    main()
