"""Run the crib proposal, short repair, full repair and naming on one sheet."""
from collections import deque
from random import Random
import sys
from time import process_time

from br2061_grade import literal
from cc2123_baseline import exact_score, exe, wire
from cc2123_common import SIZES, awake, pin, prepare, read, run_one, seed, write
from cc2123_continue import board_proofs
from cc2123_opening import Census, make_case
from dr2012_model import CELLS, LENGTHS, N, SPACE, make_key, replay, trace
from ft1578_runtime import interruptible
from jl1966_cases import pattern

SHEET_CPU = 2400
WIDTH_CPU = 125
MOVE_CAP = 2000
JUDGE_CPU = 7
REPAIR_RESERVE = 960
TOP = 3


def repair(case, folder, tag, deck, move, limit, end):
    data = wire(case, 2, deck, f'{case["ticket"]}/repair', limit, end, ([0, 0], move, ['K', 24]))
    text, receipt = run_one(exe('br2061-v1'), folder, tag, end, data)
    lines = text.splitlines()
    assert lines[0].startswith('basin ')
    kind, score, depth, cap = lines[1].split()
    assert kind == 'final'
    kind, *cards = lines[2].split()
    assert kind == 'deck'
    repaired = list(map(int, cards))
    checked = exact_score(case | {'key': make_key(repaired, 1, [0] * (SPACE+1), move)})
    assert checked == int(score)
    return dict(deck=repaired, score=checked, depth=int(depth), capped=bool(int(cap)), cpu_s=receipt['cpu_s'])


def name(case, folder, deck, move, bank, limit, end):
    sites = sorted(bank[:-1]) + [bank[-1]]
    data = wire(case, 1, deck, f'{case["ticket"]}/name', limit, end, (sites, move))
    text, receipt = run_one(exe('cc2123-namer'), folder, 'naming', end, data)
    lines = iter(text.splitlines())
    output = None
    for line in lines:
        tag, *fields = line.split()
        if tag != 'exact':
            continue
        mark, covered, score = next(lines).split()
        assert mark == 'witness' and int(covered) == CELLS
        q, locations, pull = [list(map(int, next(lines).split())) for _ in range(3)]
        key = make_key(q, 1, locations, pull)
        plain = trace(key, case['glyphs'])
        assert replay(key, plain, case['glyphs']) == LENGTHS and q == deck and pull == list(move)
        crib = pattern([row[:30] for row in plain], SPACE)[0]
        output = dict(key=key, plaintext=plain, score=float(score), crib_matches=crib == case['crib'],
                      bodies=9, cpu_s=receipt['cpu_s'])
    return output, receipt['cpu_s']


def try_read(case, folder, candidate, move, cpu_left, end):
    if candidate['depth'] != CELLS or cpu_left <= 1 or awake() >= end:
        return None, 0
    score, bank, paths = literal(case['glyphs'], candidate['deck'], list(move), 0)
    assert score == candidate['score']
    assert all(site in bank for path in paths for site in path)
    return name(case, folder, candidate['deck'], move, bank, min(cpu_left, 60), end)


def seeded_deck(forced, ticket, width):
    remaining = sorted(set(range(N)) - set(forced.values()))
    Random(seed(ticket, 'fill', width)).shuffle(remaining)
    fill = iter(remaining)
    return [forced[i] if i in forced else next(fill) for i in range(N)]


def search(case, folder, end):
    started = process_time()
    children = 0.0

    def cpu():
        return process_time() - started + children

    def save(state):
        state['cpu_s'] = round(cpu(), 6)
        write(folder / 'result.json', state)

    state = dict(status='RUNNING', widths={}, judges=[], repairs=[], legal_key=None)
    queues = {}
    def enumerate_width(width, cap):
        form = make_case(case['glyphs'], case['crib'], N, SPACE+1, width)
        census = Census(form, end, cap)
        try:
            info = census.measure(MOVE_CAP, keep_moves=True)
        finally:
            census.close()
        candidates = info.pop('moves', [])
        if candidates:
            # The order within each width is frozen independently of native scores.
            Random(seed(case['ticket'], 'candidate-order', width)).shuffle(candidates)
            units = board_proofs(form)['cards']
            assert all(info['forced_cards'].get(p, v) == v for p, v in units.items())
            deck = seeded_deck(info['forced_cards'] | units, case['ticket'], width)
            queues[width] = deck, deque(candidates)
        previous = state['widths'].get(width, {}).get('cpu_s', 0)
        state['widths'][width] = info | {'cpu_s': round(previous+process_time()-census.start, 6)}
        write(folder / f'moves-{width}.json', candidates)
        save(state)

    for width in SIZES:
        if awake() >= end:
            break
        enumerate_width(width, WIDTH_CPU)
    if not queues:
        pending = [width for width, row in state['widths'].items() if row['status']=='UNKNOWN']
        for i, width in enumerate(pending):
            spare = SHEET_CPU - cpu() - REPAIR_RESERVE
            cap = min(420, spare / (len(pending)-i))
            if cap <= WIDTH_CPU or awake() >= end:
                break
            enumerate_width(width, cap)
    if len(state['widths']) == len(SIZES) and all(row['status'] == 'UNSAT' for row in state['widths'].values()):
        state['status'] = 'PROVED_KEYLESS_AT_OPENING'
        save(state)
        return
    best = []
    while queues and cpu() + JUDGE_CPU < SHEET_CPU - REPAIR_RESERVE and awake() < end:
        for width, (deck, rows) in list(queues.items()):
            if cpu() + JUDGE_CPU >= SHEET_CPU - REPAIR_RESERVE or awake() >= end:
                break
            move = rows.popleft()
            if not rows:
                del queues[width]
            result = repair(case, folder, f'judge-{len(state["judges"]):04}', deck, move, JUDGE_CPU, end)
            children += result['cpu_s']
            record = dict(width=width, move=list(move), exact_S=result['score'], depth=result['depth'],
                          cpu_s=result['cpu_s'])
            state['judges'].append(record)
            best.append((result['score'], width, tuple(move), result))
            best.sort(key=lambda trial: trial[:3])
            best = best[:TOP]
            save(state)
            if result['depth'] == CELLS:
                key, cost = try_read(case, folder, result, move, SHEET_CPU-cpu()-1, end)
                children += cost
                if key:
                    state.update(legal_key=key, status='LEGAL_KEY')
                    save(state)
                    return
    for i, (_, width, move, short) in enumerate(best):
        if cpu() >= SHEET_CPU - 62 or awake() >= end:
            break
        cap = (SHEET_CPU - cpu() - 61) / (len(best)-i)
        result = repair(case, folder, f'repair-{i}', short['deck'], move, cap, end)
        children += result['cpu_s']
        state['repairs'].append(dict(width=width, move=list(move), exact_S=result['score'], depth=result['depth'],
                                     cpu_s=result['cpu_s'], capped=result['capped']))
        key, cost = try_read(case, folder, result, move, SHEET_CPU-cpu()-1, end)
        children += cost
        if key:
            state.update(legal_key=key, status='LEGAL_KEY')
            save(state)
            return
        save(state)
    state['status'] = 'AWAKE_LIMIT' if awake() >= end else 'UNRESOLVED'
    state['unjudged_moves'] = sum(len(rows) for _, rows in queues.values())
    save(state)


def main():
    from pathlib import Path

    prepare()
    interruptible()
    path, directory, end = sys.argv[1:]
    search(read(Path(path)), Path(directory), float(end))


if __name__ == '__main__':
    main()
