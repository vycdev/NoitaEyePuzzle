"""Run predeclared supplied-component diagnostics only on primary misses."""
from datetime import datetime
from time import process_time

from audit import independent_replay, inverse_origins
from cc2123_chain import seeded_deck
from cohort import RESULTS, START, WORK
from dr2012_model import N, SPACE
from ft1578_runtime import awake, environment, pin, read, verify, write
from jl1966_cases import pattern
from run import WIDTHS, gauged_move, utc
from schedule import continuation, forward_wire
from verify_run import json_lines, native_audit


def truth_starter(packet, planted):
    key, text = planted['key'], planted['plain']
    space = key['sites'][SPACE]
    move = gauged_move(key)
    sites = [(p-space) % N for p in key['sites']]
    truth_reset = key['physical'][space:] + key['physical'][:space]
    forced = {}
    prefixes = [body[:30] for body in text]
    wire = [body[:30] for body in packet['glyphs']]
    for body, glyphs in zip(prefixes, wire, strict=True):
        for origin, glyph in zip(inverse_origins(N, body, sites, move), glyphs, strict=True):
            assert forced.setdefault(origin, glyph) == glyph == truth_reset[origin]
    width = sum(i != v for i, v in enumerate(move))
    reset = seeded_deck(forced, packet['ticket'], width)
    assert forward_wire(reset, move, sites, prefixes) == wire
    return dict(width=width, move=move, deck=reset, witness_sites=sites), len(forced)


def single_offer(starter):
    widths = {str(width):dict(status='UNKNOWN', count_status='UNKNOWN', count=0) for width in WIDTHS}
    widths[str(starter['width'])].update(status='SAT', count=1)
    return dict(widths=widths, proposals={str(starter['width']):[starter]},
                shape={}, build_cpu_s=0, queries=0, awake_capped=False)


def exercise(packet, box, candidate, planted, kind, deadline):
    if deadline - awake() < 360.:
        return dict(kind=kind, status='NOT_RUN_AT_DEADLINE', diagnostic_pass=False)
    starter, count = candidate
    started = process_time()
    answer = continuation(packet, box, single_offer(starter), min(deadline, awake()+360), 118., 'early')
    score_checks, _ = native_audit(answer, box, packet, [starter])
    selected = answer['legal_key']
    differences = None
    crib_ok = None
    output = None
    if selected:
        text = selected['plaintext']
        assert independent_replay(selected['key'], text, packet['glyphs'], WIDTHS) == 1027
        crib_ok = pattern([row[:30] for row in text], SPACE)[0] == packet['crib']
        differences = [[i+1, j+1] for i, (gold, found) in enumerate(zip(planted['plain'], text, strict=True))
                       for j, (a, b) in enumerate(zip(gold, found, strict=True)) if a != b]
        output = [''.join('abcdefghijklmnopqrstuvwxyz '[a] for a in b) for b in text]
    cpu = process_time() - started - answer['host_cpu_s'] + answer['measured_cpu_s']
    correct = 0 if differences is None else 1027-len(differences)
    return dict(kind=kind, source_forced=count, cpu_s=cpu, capped=cpu > 120 or
                answer['status'] in ('CONTINUATION_CAP', 'AWAKE_LIMIT'), correct=correct, crib=crib_ok,
                selected=bool(selected), independent_scores=score_checks, differing_positions=differences,
                diagnostic_pass=bool(crib_ok and correct >= 1007 and cpu <= 120),
                best_depth=max((r['depth'] for r in answer['judges']+answer['repairs']), default=0),
                receipt=pin(box/'audit.json'), texts=output)


def main():
    environment(WORK / 'tmp')
    elapsed = (datetime.fromisoformat(utc()) - datetime.fromisoformat(START)).total_seconds()
    deadline = awake() + 9900 - elapsed
    grade = read(RESULTS / 'grades.json')['grades']
    reveal = read(WORK / 'reveal.json')
    verify(reveal['seal'])
    results = {}
    for ticket, row in grade.items():
        if row['arm'] != 'plant' or row['early']['qualified']:
            continue
        planted = reveal['truth'][ticket]
        case = WORK / 'tickets' / ticket
        packet = read(case / 'packet.json')
        assert independent_replay(planted['key'], planted['plain'], packet['glyphs'], WIDTHS) == 1027
        true = gauged_move(planted['key'])
        candidates = [move for move in json_lines(case/'early'/'events.jsonl')
                      if move['kind'] == 'move' and move['move'] == true]
        if candidates:
            witness = candidates[0]
            count = len({origin for body in packet['crib']
                         for origin in inverse_origins(N, body, witness['witness_sites'], true)})
            answer = exercise(packet, case/'diagnostic-sat', (witness, count), planted, 'SAT starter', deadline)
            results[ticket] = [answer]
            if answer['diagnostic_pass']:
                continue
        answer = exercise(packet, case/'diagnostic-readers', truth_starter(packet, planted), planted,
                          'Supplied placed readers', deadline)
        results.setdefault(ticket, []).append(answer)
    write(RESULTS/'diagnostics.json', dict(utc=utc(), cases=results))
    print(f'{utc()} diagnostic done for {len(results)} primary misses', flush=True)


if __name__ == '__main__':
    main()
