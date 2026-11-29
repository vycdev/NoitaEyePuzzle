"""Step 2034 practice geometry and matched controls for the same-clock pilot."""

from collections import Counter
from hashlib import sha256
from random import Random

from cd1917_intake import encode as physical_encrypt
from el1774_model import universal_no_double
from fm1577_common import decrypt, encrypt
from ls1748_data import encode as tokens
from nj1775_model import bank
from nj1775_run import parse_body
from ra1941_model import derangement
from tz2034_model import layout
from wl2011_cases import draw_source, source_parts, validate_sheet

from sc2082k_counts import audit_basics

SIZES = (8, 12, 16)
ARMS = ('SEP8', 'SEP12', 'SEP16', 'INDEPENDENT', 'FREE16', 'SHUFFLE')
BOOKS = {
    'en': ((79525, 'The flapper wife'), (79731, 'On the edge of a moor')),
    'fi': ((79898, 'Jumalten ja ihmisten suosikit'), (79956, 'Setä Samulin ylioppilaana')),
}


def seed(label):
    return int.from_bytes(sha256(f'sc2082k-v1/{label}'.encode()).digest()[:16], 'big')


def make_key(arm, label, tick):
    readers = bank('no-adjacent', seed(f'{label}/bank'))
    reset = Random(seed(f'{label}/reset')).sample(range(83), 83)
    size = 16 if arm == 'FREE16' else int(arm[3:])
    moves, rejects = [], []
    for a in range(27):
        if a != 26 and arm != 'FREE16':
            row, retry = list(range(83)), 0
        else:
            rng = Random(seed(f'{label}/move/{a}'))
            for retry in range(1000):
                tick()
                row = derangement(rng, rng.sample(range(83), size))
                if universal_no_double(row, a, readers):
                    break
            else:
                raise RuntimeError(f'No-double move row cap for {label}, token {a}')
            assert sum(old != new for new, old in enumerate(row)) == size
        assert sorted(row) == list(range(83)) and universal_no_double(row, a, readers)
        moves.append(row)
        rejects.append(retry)
    return dict(q=reset, moves=moves, readers=readers), rejects


def key_args(key):
    return key['q'], key['moves'], key['readers']


def keyed_sheet(geometry, plain, arm, label, tick):
    key, rejected = make_key(arm, label, tick)
    cipher = encrypt(plain, *key_args(key))
    assert decrypt(cipher, *key_args(key)) == plain
    q, moves, readers = key_args(key)
    assert physical_encrypt(readers, q, moves, plain) == cipher
    assert len(validate_sheet(geometry, cipher)) == 18
    return dict(ciphertext=cipher, known_key=key, move_rejections=rejected)


def independent_sheet(geometry, parent, plain, ends, rng):
    """Independent reset decks conditioned on their literal framing emissions."""
    q, moves, readers = key_args(parent['known_key'])
    resets, ciphertext = [], []
    for clear, body, end in zip(plain, parent['ciphertext'], ends, strict=True):
        fixed = set(body[:end])
        spare = sorted(set(q) - fixed)
        rename = dict(zip(spare, rng.sample(spare, len(spare)), strict=True))
        reset = [rename.get(card, card) for card in q]
        trial, = encrypt([clear], reset, moves, readers)
        assert trial == [rename.get(card, card) for card in body]
        assert len(set(trial)) == len(set(body))
        assert sorted(Counter(trial).values()) == sorted(Counter(body).values())
        assert trial[:end] == body[:end]
        resets.append(reset)
        ciphertext.append(trial)
    assert len(set(map(tuple, resets))) == len(resets)
    audit_basics(ciphertext, geometry['lengths'], geometry['opening_pairs'])
    return dict(ciphertext=ciphertext, reset_decks=resets)


def read_book(path):
    prose = parse_body(path.read_text(encoding='utf-8-sig'))[1]
    # Keep bookends and paratext out of the prose pool.
    middle = prose[len(prose)//4:3*len(prose)//4]
    return list(tokens(middle, 27))
