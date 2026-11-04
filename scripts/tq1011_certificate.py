"""Constructive leading-letter certificates, separate from the puzzle search.

Only the leading-symbol class proved in step1008 is credited here. An unrelated
legal alternative is reported UNCERTIFIED even when both puzzle keys replay.
"""
import sys
sys.dont_write_bytecode = True
from tq1011_common import *
from tol1001_physical import physical_key,encrypt,decode

MODEL = 'M61_A4'

def legal(key,A):
    return (isinstance(key,dict) and sorted(key.get('q',[])) == list(range(83))
            and len(key.get('w',[])) == 4 and key['w'][2:] == [0,0]
            and all(type(a) is int and 0 <= a < A for a in key['w'][:2]))

def construct(planted,beta,A):
    """h' = M_beta^-1 M_a h, expressed back in the frozen engine chart."""
    a = planted['text'][0][0]
    rs,h,moves = physical_key(MODEL,planted['w'],planted['q'],A)
    assert moves[a][rs[a]] == moves[beta][rs[beta]]
    _,chart,_ = physical_key(MODEL,planted['w'],list(range(83)),A)
    inverse_chart = [chart.index(p) for p in range(83)]
    inverse_move = [moves[beta].index(p) for p in range(83)]
    physical = [inverse_move[moves[a][p]] for p in h]
    q = [inverse_chart[p] for p in physical]
    text = [b[:] for b in planted['text']]
    for b in text:b[0] = beta
    return dict(w=planted['w'][:],q=q,text=text),dict(
        a=a,beta=beta,reader_sites=[rs[a],rs[beta]],
        common_postread_site=moves[a][rs[a]],
        physical_initial_sha256=digest(h),constructed_physical_sha256=digest(physical),
        constructed_q=q,entire_postfirst_deck_equal=(
            [moves[a][p] for p in h] == [moves[beta][p] for p in physical]))

def certificate(selected,planted,ct,A):
    result = dict(A=A,status='UNCERTIFIED',certified=False,correct=0,total=sum(map(len,ct)),
                  residual=[],selected_reencrypts=False,planted_reencrypts=False)
    if not legal(selected,A) or not legal(planted,A):
        result['reason'] = 'ILLEGAL_KEY';return result
    if (len(ct) != 9 or any(not b for b in ct) or
        list(map(len,selected.get('text',[]))) != list(map(len,ct)) or
        list(map(len,planted.get('text',[]))) != list(map(len,ct)) or
        any(type(a) is not int or not 0 <= a < A for k in [selected,planted] for b in k['text'] for a in b)):
        result['reason'] = 'TEXT_OR_RESET_SHAPE';return result
    residual = [[b,t,a,z] for b,(x,y) in enumerate(zip(planted['text'],selected['text']))
                for t,(a,z) in enumerate(zip(x,y)) if a != z]
    result.update(residual=residual,correct=result['total']-len(residual))
    result['selected_reencrypts'] = encrypt(MODEL,selected['w'],selected['q'],selected['text'],A) == ct
    result['planted_reencrypts'] = encrypt(MODEL,planted['w'],planted['q'],planted['text'],A) == ct
    result['selected_key_sha256'] = digest([selected['w'],selected['q']])
    result['planted_key_sha256'] = digest([planted['w'],planted['q']])
    result['ciphertext_sha256'] = digest(ct)
    if not result['selected_reencrypts'] or not result['planted_reencrypts']:
        result['reason'] = 'PHYSICAL_REENCRYPTION_MISMATCH';return result
    if not residual:
        result.update(status='EXACT',certified=True,reason='TRIVIAL_PLAINTEXT_CLASS')
        return result
    a,beta = planted['text'][0][0],selected['text'][0][0]
    if selected['w'] != planted['w'] or any(b[0] != a for b in planted['text']) or any(b[0] != beta for b in selected['text']):
        result['reason'] = 'OUTSIDE_FROZEN_LEADING_CLASS';return result
    if residual != [[b,0,a,beta] for b in range(9)]:
        result['reason'] = 'RESIDUAL_NOT_NINE_COMMON_LEADERS';return result
    rs,_,moves = physical_key(MODEL,planted['w'],planted['q'],A)
    if moves[a][rs[a]] != moves[beta][rs[beta]]:
        result['reason'] = 'DISTINCT_POSTREAD_SITES';return result
    built,proof = construct(planted,beta,A)
    proof['constructed_text_matches_selected'] = built['text'] == selected['text']
    proof['constructed_key_reencrypts'] = encrypt(MODEL,built['w'],built['q'],built['text'],A) == ct
    proof['constructed_key_decodes'] = decode(MODEL,built['w'],built['q'],ct,A) == selected['text']
    proof['selected_q_equals_construction'] = built['q'] == selected['q']
    result['construction'] = proof
    if not all(proof[k] for k in ['entire_postfirst_deck_equal','constructed_text_matches_selected',
                                  'constructed_key_reencrypts','constructed_key_decodes']):
        result['reason'] = 'CONSTRUCTION_FAILED';return result
    result.update(status='CERTIFIED_LEADING',certified=True,
                  reason='M_beta_inverse_M_a_on_initial_deck',
                  residual_certificates=[dict(coordinate=r[:2],class_id='1008_LEADING',
                                               constructed_key_sha256=digest([built['w'],built['q']])) for r in residual])
    return result

def passes(c):
    return bool(c['certified'] and c['selected_reencrypts'] and c['planted_reencrypts']
                and 100*c['correct'] >= 98*c['total'])
