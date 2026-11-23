"""Join hidden practice ciphertext to the existing eager prefix formula."""
from dataclasses import replace

from cf1583_pins import cuts_of
from cg1426_pool import MeteredFormula
from cl1466_engine import LayoutCase
from fm1577_common import decrypt, replay
from fm1577_encoding import MovePool, assumptions, opening_root
from sc1409_replay_sat import TRUE
from sm1645_prefix import key_projection
from wd1579_lazy import LazyMovePool

HIDDEN_LIMIT = {'J-all': None, 'J-k': 8}


def clipped(packet, limit):
    if limit is None:
        return packet
    lengths = [cut + limit for cut in cuts_of(packet['crib'])]
    return packet | {field: [row[:length] for row, length in zip(packet[field], lengths, strict=True)]
                     for field in ('crib', 'ciphertext')}


class JointPool(LazyMovePool):
    """Reuse the same crop clause order and install only additional transport."""

    def __init__(self, solver, crop, packet, variant):
        self.pending = {}
        self.port_rows = None
        self.rounds = []
        case = LayoutCase(**(crop | {field: dict(crop[field]) for field in ('names', 'moves')}))
        MovePool.__init__(self, MeteredFormula(solver), case, opening_root(case, 'W4'), 'W4')
        solver.attach(self)
        self.crop_cnf = self.formula.counts()
        self.clipped = clipped(packet, HIDDEN_LIMIT[variant])
        self.installed_edges = 0
        if self.names is None:
            return
        paths = [path + [tuple(body[:i]) for i in range(len(path), len(body)+1)]
                 for path, body in zip(self.paths, self.clipped['ciphertext'], strict=True)]
        self.case = replace(case, crib=self.clipped['crib'], ciphertext=self.clipped['ciphertext'])
        self.paths = paths
        self.prepare('A')
        for edge in tuple(self.pending):
            self.copy_edge(edge)
            self.installed_edges += 1
        for slot in range(self.n):
            self.decks[()].bits(slot)
        self.register_bits()
        assert not self.pending and not self.deferred_copies

    def move_deck(self, source, destination, move):
        # During prefix construction, match the stock eager copies exactly.
        MovePool.move_deck(self, source, destination, move)


def block_key(pool, key):
    with pool.formula.section('verified_key_block'):
        pool.formula.add(*(-lit for lit in assumptions(pool, key['q'], key['T']) if lit != TRUE))


def verify_candidate(pool, values, full):
    """Return a legal full ending, or exclude a J-k key that fails beyond its window."""
    key = key_projection(pool, values) | dict(sites=full['sites'])
    selected = pool.check(values)
    assert selected is not None and all(selected[k] == key[k] for k in ('q', 'T'))
    short = selected['plaintext']
    assert replay(pool.clipped, key | dict(plaintext=short), 'W4') == len(short)
    ending = decrypt(full['ciphertext'], key['q'], key['T'], key['sites'])
    if ending is None:
        assert pool.clipped != full
        block_key(pool, key)
        return None
    assert replay(full, key | dict(plaintext=ending), 'W4') == len(ending)
    return key | dict(plaintext=ending)
