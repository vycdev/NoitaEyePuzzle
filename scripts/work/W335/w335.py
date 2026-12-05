"""Frozen W335 field, chart and transcript conventions."""

from hashlib import sha256
from itertools import product
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/work/W317'))
from common import CPU_CAP, DIRECTIONS, FIT, HELD, P, TRADE, charts, pin, read_json, repair_cells, write_json

BULK = ROOT / 'generated/work_W335'
RESULTS = ROOT / 'results/work/W335'
RESERVE = tuple(cell for cell in HELD if cell not in FIT)
SEED = 20261205335
DEPTH = 12
ARMS = ('adaptive', 'static')
popcount = getattr(int, 'bit_count', lambda mask: bin(mask).count('1'))


def flat(cell, p=P):
    x, y = cell
    return x*p + y


def eligibility(cells, p=P, fit=FIT, reserve=RESERVE):
    avoid = {flat(cell, p) for cell in (*cells, *fit, *reserve)}
    return [cell for cell in range(p*p) if cell not in avoid]


def read_edits():
    return {tuple(row[:2]): row[2] for row in read_json(TRADE)['trade']}


def set_bits(indices):
    mask = 0
    for index in indices:
        mask |= 1 << index
    return mask


def iter_bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def mask_digest(masks, p=P):
    width = (len(charts(p)) + 7) // 8
    payload = b''.join(mask.to_bytes(width, 'little') for mask in masks)
    return sha256(payload).hexdigest()


def repair_digest(rows, p=P):
    memo = {}
    digest = sha256()
    for row in rows:
        if row not in memo:
            memo[row] = bytes.fromhex(mask_digest(row, p))
        digest.update(memo[row])
    return digest.hexdigest()


def proof(masks, p=P):
    return {'worlds': sum(map(popcount, masks)),
            'tables': sum(bool(mask) for mask in masks), 'digest': mask_digest(masks, p)}


def affine(axes, x, y, p=P):
    (a, b), (c, d), (e, f) = axes
    return (e*(a*x + b + c*y + d) + f) % p


def coordinates(p=P):
    return product(range(p), repeat=2)
