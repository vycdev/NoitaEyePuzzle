"""Plant paired tickets and provide an exact-coordinate, budgeted oracle."""

import argparse
import json
from random import Random
import sys

from w335 import ARMS, BULK, DEPTH, FIT, P, RESERVE, ROOT, SEED, TRADE, eligibility, pin, read_edits, read_json, write_json
from common import relabel
from trade_faults import assert_trade

sys.path.insert(0, str(ROOT))
from scripts.work.W317.fixture import make_group


def generate():
    rng = Random(SEED)
    edits = read_edits()
    assert_trade([(x, y, z) for (x, y), z in edits.items()])
    entries = [pair for index in range(24) for pair in make_group(rng, index, edits)
               if pair[1]['arm'] != 'clean']
    rng.shuffle(entries)
    packets = []
    answers = {}
    oracle = {}
    forbidden = set(RESERVE)
    for idx, (public, answer) in enumerate(entries, 1):
        ticket = f'packet-{idx:02}'
        table = answer.pop('table')
        answer.pop('raw_held')
        answer['reserve'] = relabel([table[x][y] for x, y in RESERVE], answer['swap'])
        answers[ticket] = answer
        packets.append({'id': ticket, **public, 'axes': answer['axes']})
        exact = relabel([z for row in table for z in row], answer['swap'])
        oracle[ticket] = [z if divmod(cell, P) not in forbidden else None for cell, z in enumerate(exact)]
    answer_hash = write_json(BULK / 'answers.json', answers)
    oracle_hash = write_json(BULK / 'oracle.json', oracle)
    public = {'field': P, 'nominal_fit': FIT, 'reserve': RESERVE, 'seed': SEED,
              'answers_sha256': answer_hash, 'oracle_sha256': oracle_hash, 'packets': packets}
    public_hash = write_json(BULK / 'input.json', public)
    commitment = {'input_sha256': public_hash, 'oracle_sha256': oracle_hash, 'answers_sha256': answer_hash,
                  'trade': pin(TRADE), 'protocol': pin(ROOT / 'notes/work/WORK_W335.md'),
                  'sources': [pin(ROOT / 'scripts/work/W335' / path) for path in
                              ('w335.py', 'plant335.py', 'probe335.py', 'audit335.py', 'tiny335.py')]}
    write_json(BULK / 'commitment.json', commitment)
    print(f'Planted {len(packets)} opaque packets, input {public_hash}, answers {answer_hash}')


def serve():
    commitment = read_json(BULK / 'commitment.json')
    public = read_json(BULK / 'input.json', commitment['input_sha256'])
    values = read_json(BULK / 'oracle.json', commitment['oracle_sha256'])
    allowed = {packet['id']: set(eligibility(tuple(map(tuple, packet['cells'])))) for packet in public['packets']}
    used = {(ticket, arm): set() for ticket in allowed for arm in ARMS}
    for line in sys.stdin:
        ticket, arm, where = json.loads(line)
        seen = used[ticket, arm]
        if len(seen) == DEPTH or where not in allowed[ticket] or where in seen:
            raise ValueError(f'Ineligible probe {ticket} {arm} {where}')
        seen.add(where)
        value = values[ticket][where]
        assert 0 <= value < P
        print(value, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('generate', 'serve'))
    args = parser.parse_args()
    (generate if args.stage == 'generate' else serve)()
