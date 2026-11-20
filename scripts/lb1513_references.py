"""Regenerate the opened synthetic references without reading answer files."""
from functools import cache
from hashlib import sha256
import random
from random import Random

from ds1484_packets import decrypt
import eg1279_priors
from lf1458_family import make_context
from lo1505_common import LANE1, LANE2, locate, physical
from fg1389_sources import normalized_body
from lb1513_run import ROOT, read

RESULTS = ROOT / 'results'
ALPHABET = 'abcdefghijklmnopqrstuvwxyz '


@cache
def receipt(directory, name):
    return read(RESULTS / directory / (name + '.json'))


@cache
def seed_catalog():
    seeds = {}
    rows = receipt('rowgate_1351_20261117', 'SEALED_INPUTS')['plants']
    seeds[29, 'PG:3688'] = next(row['key_seed'] for row in rows if row['tag'] == 'EN_a')
    rows = receipt('bank2_1358_20261117', 'FRESH_FREEZE')['cases']
    seeds[29, 'PG:3137'] = next(row['key_seed'] for row in rows if row['tag'] == 'EN_c')
    for directory in ('freshgate38_1438_20261118', 'freshgate716c_1412_20261118'):
        rows = receipt(directory, 'GENERATION_FREEZE')['cases']
        seeds.update({(29, row['id']): row['key_seed'] for row in rows})
    ids = dict(en0='PG:78045', en1='PG:77959', fi0='PG:74503', fi1='PG:76529')
    rows = receipt('deckstep30_1484_20261119', 'PLAN')['seeds']
    seeds.update({(30, identity): rows[label]['key_seed'] for label, identity in ids.items()})
    rows = receipt('deckladder2_1457_20261119', 'PLANTS')['sizes']['31']
    seeds.update({(31, identity): rows[label]['key_seed'] for label, identity in ids.items()})
    plan = receipt('known25_1493_20261120', 'FRESH_PLAN')
    grade = receipt('fresh25_1498_20261120', 'FRESH_GRADE')
    seeds.update({(29, row['id']): grade['revealed_seeds'][label]['key_seed']
                  for label, row in plan['cases'].items()})
    protocol = receipt('readersoff30b_1496_20261120', 'FREEZE')
    rng = Random(protocol['seeds']['development']['draws'])
    for label in ('en0', 'en1', 'fi0', 'fi1'):
        rng.getrandbits(64)
        key_seed = rng.getrandbits(64)
        if label == 'en1':
            seeds[30, 'PG:72893'] = key_seed
        if label == 'fi0':
            seeds[30, 'URN:NBN:fi-fd2010-00000548'] = key_seed
    return seeds


@cache
def fresh_tags():
    return {label: True for label in receipt('known25_1493_20261120', 'FRESH_PLAN')['cases']}


def key_reference(case, seed, *, copyrung=False):
    if copyrung:
        eg1279_priors.random = random
        generated = eg1279_priors.uniform_key(seed, case.n, case.a)
        key = {name: generated[name] for name in ('q', 'T')}
    else:
        context = make_context(case.readers)
        key, _ = context['keygen'](seed, case.n)
    text = decrypt(case.ciphertext, key['q'], key['T'], case.readers, case.crib)
    assert text is not None, 'Synthetic seed did not regenerate a legal text'
    return physical(case, dict(key, plaintext=text)), dict(key, plaintext=text)


@cache
def sealed_window_body(identity):
    rows = receipt('eagersuffix30_1487_20261120', 'GATE_FREEZE')['sources']
    row = next(row for row in rows if f"PG:{row['pg']}" == identity)
    body = normalized_body(locate(row['body'], ROOT, LANE1, LANE2).read_text())
    assert len(body) == row['normalized_size']
    assert sha256(body.encode()).hexdigest() == row['normalized_sha256']
    return body


def window_reference(case, identity):
    body = sealed_window_body(identity)
    result = bytearray()
    intervals = []
    for known in case.crib:
        prefix = ''.join(ALPHABET[x] for x in known if x is not None)
        assert known == [ALPHABET.index(x) for x in prefix] + [None] * (len(known) - len(prefix))
        start = body.find(prefix)
        end = start + len(known)
        assert start >= 0 and end <= len(body) and body.find(prefix, start + 1) == -1
        assert all(end <= left or start >= right for left, right in intervals)
        intervals.append((start, end))
        result.extend(ALPHABET.index(letter) for letter in body[start:end])
    return bytes(result)


def reference(case, identity):
    if case.n == 29 and identity in ('PG:74503', 'PG:77959'):
        name = {'PG:74503': 'fi0', 'PG:77959': 'en1'}[identity]
        seed = receipt('copyrung_1413_20261118', 'PROTOCOL')['seed_plan'][name]['key']
        return key_reference(case, seed, copyrung=True)[0]
    seed = seed_catalog().get((case.n, identity))
    if seed is not None:
        return key_reference(case, seed)[0]
    assert case.n == 30
    return window_reference(case, identity)
