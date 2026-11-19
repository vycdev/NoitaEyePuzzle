"""Replay physical witnesses and apply the unchanged C1 rules after each run."""
import hashlib
import math
import struct
from itertools import zip_longest

from lb1394_common import FLOOR, READERS, parse_packet, rows, select_r2
from rv1454_common import ASSETS, WORK, load
from rd1452_stage0 import GUARDS

R0_MARGIN = 0.00533242767891994


def verify(witness, packet, arm):
    deck, moves, text = (witness[k] for k in ('q', 'T', 'plaintext'))
    r = tuple(witness.get('readers', READERS))
    n, a = len(deck), len(r)
    assert (n, a) == (29, 27) and len(moves) == a
    assert sorted(deck) == list(range(n)) and len(set(r)) == a and all(0 <= x < n for x in r)
    assert moves[0] == list(range(n))
    if arm == 'spaced':
        assert len({(v-u) % n for u, v in zip(r, r[1:])}) == 1
    if arm != 'clamped':
        assert r[0] == 0 and 'readers' in witness
    positions = {site: x for x, site in enumerate(r)}
    forward, backward = [], []
    for x, m in enumerate(moves):
        assert sorted(m) == list(range(n))
        diff = [j for j in range(n) if m[j] != j]
        assert len(diff) in (0, 3, 4) and (len(diff) != 4 or all(m[m[j]] == j for j in diff))
        pull = [(j+1) % n for j in m]
        assert all(pull[j] != r[x] for j in r)
        forward.append(pull)
        backward.append([pull.index(j) for j in range(n)])

    for ct, crib, body in zip(packet['ciphertext'], packet['crib'], text, strict=True):
        cards = list(deck)
        sites = [cards.index(g) for g in range(n)]
        for g, known, x in zip(ct, crib, body, strict=True):
            assert 0 <= x < a and (known < 0 or x == known)
            assert cards[r[x]] == g and positions[sites[g]] == x
            cards = [cards[j] for j in forward[x]]
            sites = [backward[x][j] for j in sites]
    return bytes(x for body in text for x in body)


def gram_score(text, packet, table, order):
    offsets = [sum(27**i for i in range(1, k+1)) for k in range(order)]
    total, count, body_means = 0.0, 0, []
    for body, crib in zip(text, packet['crib'], strict=True):
        value, terms = 0.0, 0
        for t, (x, known) in enumerate(zip(body, crib, strict=True)):
            if known >= 0:
                continue
            code = 0
            for y in body[max(0, t-order+1):t+1]:
                code = 27*code+y
            offset = offsets[min(t, order-1)]
            lp = struct.unpack_from('<d', table, (offset+code)*8)[0]
            value += lp
            total += lp
            terms += 1
            count += 1
        if terms:
            body_means.append(value/terms)
    return total/max(1, count), min(body_means, default=0.0)


def evaluations(case, arm, native, cutoffs):
    packet = parse_packet(WORK/'packets'/f'{case}.txt')
    answer = WORK/'answers'/f'{case}.json'
    truth = load(answer) if answer.exists() else None
    planted = verify(truth, packet, 'clamped') if truth is not None else None
    meta = list(rows(native.with_suffix('.json.certificates.jsonl')))
    assert [m['rank'] for m in meta] == list(range(1, len(meta)+1))
    assert len(meta) == load(native)['distinct_texts']
    assert [m['seconds'] for m in meta] == sorted(m['seconds'] for m in meta)
    top_ranks = set()
    slices = {}
    for cutoff in cutoffs:
        eligible = [m for m in meta if m['seconds'] <= cutoff]
        ordered = sorted(eligible, key=lambda m: (-m['S'], m['rank']))[:20]
        slices[cutoff] = (eligible, ordered)
        top_ranks.update(m['rank'] for m in ordered)
    lm = (ASSETS/f"lm_{packet['language']}.bin").read_bytes() if meta else b''
    threshold = load(GUARDS)['cutoffs']['worst_message'][packet['language']]
    candidates = {}
    for m, record in zip_longest(meta, rows(native.with_suffix('.json.alltexts.jsonl'))):
        assert m is not None and record is not None
        if m['rank'] not in top_ranks:
            continue
        witness = record['witness']
        flat = verify(witness, packet, arm)
        four, worst = gram_score(witness['plaintext'], packet, lm, 4)
        assert witness['S_unknown_mean'] == m['S']
        assert hashlib.sha256(flat).hexdigest() == m['text_sha256']
        assert math.isclose(four, m['old4'], rel_tol=0, abs_tol=1e-12)
        candidates[m['rank']] = flat, worst
    output = []
    for cutoff, (eligible, ordered) in slices.items():
        r2 = select_r2([(m, candidates[m['rank']][0]) for m in ordered])
        r0 = None
        if ordered:
            top = ordered[0]
            if ((len(ordered) == 1 or top['S']-ordered[1]['S'] > R0_MARGIN) and
                    top['old4'] >= FLOOR and candidates[top['rank']][1] >= threshold):
                r0 = top
        selected = r2 or r0
        correct = None
        residuals = []
        if selected is not None and planted is not None:
            actual = candidates[selected['rank']][0]
            residuals = [i for i, (x, y) in enumerate(zip(actual, planted, strict=True)) if x != y]
            correct = len(planted)-len(residuals)
        readable = sum(m['old4'] >= FLOOR for m in eligible)
        output.append(dict(seconds=cutoff, certificates=len(eligible), readable_certificates=readable,
                           best_certified_correct=(max((sum(x == y for x, y in zip(planted, candidates[m['rank']][0],
                                                     strict=True)) for m in ordered), default=None)
                                                   if planted is not None else None),
                           r2='return' if r2 else 'abstain', guarded_r0='return' if r0 else 'abstain',
                           C1='R2' if r2 else 'guarded R0' if r0 else 'abstain',
                           selected=selected, correct=correct, residuals=residuals,
                           exact_nine=selected is not None, passes=correct is not None and correct >= 1007,
                           clean_control=(selected is None and readable == 0) if planted is None else None))
    return output
