"""Check W451 framing, legal replay, query accounting and opening certificates."""
from collections import Counter
import json
from pathlib import Path
from random import Random
import sys

from frame import NAMES, ORDER, frame_controls, inverse_panel, load_panels
from ft1578_runtime import ROOT, pin, read, verify, write
from run_eye import FOLDER, TICKET
from schedule import forward_wire
from source import LENGTHS
from verify_build import GATE, RESULTS, utc
from wrong_root_audit import prove

N = 83
SPACE = 26
ALPHABET = 'abcdefghijklmnopqrstuvwxyz '
WIDTHS = set(range(8, 17))


def replay(key, plain, glyphs):
    """Check legal shape, backward card origins and ciphertext-driven decoding."""
    reset, move, sites = (key[field] for field in ('physical', 'row', 'sites'))
    assert key['advance'] == 1 and sorted(reset) == sorted(move) == list(range(N))
    width = sum(p != q for p, q in enumerate(move))
    assert width in WIDTHS and len(sites) == len(set(sites)) == 27
    assert all(0 <= p < N and (p + 1) % N not in sites and (move[p] + 1) % N != sites[SPACE]
               for p in sites)
    assert list(map(len, plain)) == list(map(len, glyphs))
    encodings = []
    for expected, wire in zip(plain, glyphs, strict=True):
        assert all(0 <= token <= SPACE for token in expected)
        backtracked = []
        for offset, token in enumerate(expected):
            origin = sites[token]
            for previous in reversed(expected[:offset]):
                origin = ((move[origin] if previous == SPACE else origin) + 1) % N
            backtracked.append(reset[origin])
        assert backtracked == wire

        card_position = [reset.index(glyph) for glyph in range(N)]
        push = [move.index(pos) for pos in range(N)]
        site_token = {p: token for token, p in enumerate(sites)}
        decoded = []
        for glyph in wire:
            token = site_token[card_position[glyph]]
            decoded.append(token)
            card_position = [(pos - 1) % N for pos in card_position]
            if token == SPACE:
                card_position = [push[pos] for pos in card_position]
        assert decoded == expected
        encodings.append(backtracked)
    return width, encodings


def opening_mask(plain):
    seen = []
    result = []
    for body in plain:
        values = []
        for token in body[:30]:
            if token == SPACE:
                values.append(SPACE)
            else:
                if token not in seen:
                    seen.append(token)
                values.append(seen.index(token))
        result.append(values)
    return result


def controls():
    """Exercise the independent replay and contradiction check on known inputs."""
    masks = [entry['mask'] for entry in read(GATE / 'menu.json')['entries']]
    rng = Random(45120261211)
    diagonals, crossovers, wrong_on_purpose = [], [], []
    replayed = 0
    for template, mask in enumerate(masks, 1):
        reset = rng.sample(range(N), N)
        move = list(range(N))
        move[60:68] = move[61:68] + [60]
        sites = [*range(2, 54, 2), 0]
        key = dict(physical=reset, row=move, sites=sites, advance=1)
        plain = [head + [rng.randrange(27) for _ in range(length - 30)]
                 for head, length in zip(mask, LENGTHS, strict=True)]
        cipher = forward_wire(reset, move, sites, plain)
        width, encoding = replay(key, plain, cipher)
        assert width == 8 and encoding == cipher and opening_mask(plain) == mask
        replayed += sum(map(len, cipher))
        diagonal = prove(dict(glyphs=cipher, crib=mask))
        assert diagonal['kind'] == 'UNKNOWN'  # A fully replayed key rules out a valid refutation.
        diagonals.append(diagonal['kind'])
        wrong = [row.copy() for row in mask]
        wrong[1][0] = (wrong[1][0] + 1) % 27
        bad = prove(dict(glyphs=cipher, crib=wrong))
        assert bad['kind'] == 'Conflicting reads at one wire prefix'
        wrong_on_purpose.append(bad['kind'])
        crossovers += [dict(wire_template=template, test_template=other, result=prove(
            dict(glyphs=cipher, crib=crib))['kind'])
                       for other, crib in enumerate(masks, 1) if other != template]
    write(RESULTS / 'controls.json', dict(utc=utc(), passed=True, replayed_ciphertext_cells=replayed,
                                          matching_openings=diagonals, inconsistent=wrong_on_purpose,
                                          mismatched_openings=crossovers, physical_cells=frame_controls(),
                                          audit_code=pin(Path(__file__))))


def query_accounting(events, moves, proposal, ending):
    live = {}
    stats = {index: dict(rejected_at_build=0, calls=0, sat=0, unsat=0, unknown=0)
             for index in range(1, 5)}
    last = 0
    for event in events:
        index = event['template']
        detail = stats[index]
        if event['kind'] == 'build':
            assert list(live) == list(range(1, index))
            assert set(event['widths']).isdisjoint(map(int, event['rejected']))
            assert set(event['widths']) | set(map(int, event['rejected'])) == WIDTHS
            live[index] = list(event['widths'])
            detail.update(rejected_at_build=len(event['rejected']), shape=event['shape'],
                          reasons=dict(Counter(event['rejected'].values())))
            continue
        cycle = [*range(last + 1, 5), *range(1, last + 1)]
        assert index == next(j for j in cycle if live[j])
        last = index
        widths = live[index]
        shared = detail['calls'] % 2 == 0 and len(widths) > 1
        assert event['width'] == (None if shared else widths[0])
        detail['calls'] += 1
        assert event['call'] == detail['calls'] and event['cpu_s'] >= event['cpu_before_s']
        if event['status'] is False:
            detail['unsat'] += 1
            if shared:
                widths.clear()
            else:
                widths.pop(0)
        else:
            detail['sat' if event['status'] is True else 'unknown'] += 1
            if not shared:
                widths.append(widths.pop(0))
    assert len({(row['template'], row['width'], tuple(row['move'])) for row in moves}) == len(moves)
    if ending is not None:
        assert {int(k): values for k, values in ending['unclosed'].items()} == live
        assert ending['counts'] == [sum(row['template'] == index for row in moves) for index in stats]
    if proposal['status'] == 'EXHAUSTED':
        assert len(live) == 4 and not any(live.values())
        assert sum(detail['sat'] for detail in stats.values()) == len(moves)
    elif proposal['status'] == 'MOVE_CAP':
        assert len(moves) == 12
    return stats, live


def lines(name):
    file = FOLDER / name
    if not file.exists():
        return []
    return [json.loads(line) for line in file.read_text().splitlines(keepends=True)
            if line.endswith('\n')]


def audit():
    sealed = read(RESULTS / 'seal.json')
    assert sealed['ticket'] == TICKET
    verify(sealed['admission'])
    for spec in sealed['files']:
        verify(spec)
    admission = read(RESULTS / 'admission.json')
    verify(admission['packet'])
    packet = read(FOLDER / 'packet.json')
    wire, messages, framing = load_panels()
    assert wire == packet['glyphs']
    assert framing == {k: admission[k] for k in framing}
    assert packet['masks'] == [entry['mask'] for entry in read(GATE / 'menu.json')['entries']]
    summary = read(FOLDER / 'summary.json')
    report = dict(utc=utc(), seal=pin(RESULTS / 'seal.json'), physical_replay=framing)
    if summary is None:
        write(RESULTS / 'audit.json', report | dict(summary_status='MISSING'))
        return

    moves = lines('moves.jsonl')
    queries = lines('queries.jsonl')
    assert len(moves) == summary['verified']
    assert [row['order'] for row in moves] == list(range(1, len(moves) + 1))
    shaped, live = query_accounting(queries, moves, summary['proposal'],
                                    read(FOLDER / 'proposal_end.json'))
    report.update(proposal=summary['proposal'], per_template=shaped, unclosed=live,
                  verified_moves=len(moves), run_awake_s=summary['awake_s'],
                  continuation={k: summary['continuation'][k] for k in ('status', 'cpu_s', 'trials', 'native')})
    for move in moves:
        template = packet['masks'][move['template'] - 1]
        assert move['witness_sites'][-1] == 0
        for deck in (move['witness_deck'], move['deck']):
            replay(dict(physical=deck, row=move['move'], sites=move['witness_sites'], advance=1),
                   template, [body[:30] for body in wire])

    continuation = summary['continuation']
    selected = continuation['selected']
    matching = [offer for offer in continuation['offers'] if offer['matches']]
    assert matching[:1] == ([selected] if selected else [])
    offer_results = []
    for offer in continuation['offers']:
        plain = offer['plaintext']
        width, encoded = replay(offer['key'], plain, wire)
        correct_mask = opening_mask(plain) == packet['masks'][offer['template'] - 1]
        assert correct_mask == offer['matches']
        restored = []
        for name, body, panel in zip(NAMES, encoded, framing['panels'], strict=True):
            physical = messages[name]['rows']
            values = [panel['metadata'], *body]
            assert inverse_panel(values, list(map(len, physical))) == physical
            restored.append(len(values))
        offer_results.append(dict(template=offer['template'], selected=offer == selected,
                                  matches=correct_mask, stage=offer['stage'], width=width,
                                  body_order=ORDER, bodies=[''.join(ALPHABET[t] for t in text)
                                                           for text in plain],
                                  restored_cells=sum(restored), legal_replay_cells=sum(map(len, encoded))))
    report['offers'] = offer_results

    if not moves:
        report['opening_certificates'] = {
            index: prove(dict(glyphs=wire, crib=mask))
            for index, mask in enumerate(packet['masks'], 1)
        }
    write(RESULTS / 'audit.json', report)
    print(summary['proposal']['status'], continuation['status'], len(offer_results))


if __name__ == '__main__':
    if sys.argv[1:] == ['controls']:
        controls()
    else:
        audit()
