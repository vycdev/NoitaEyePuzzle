#!/usr/bin/env python3
"""Tier1 deterministic crib attack on an own F83[i] feedback adaptation.

Exact input paths only. No old module import, optimizer, scoring or source fetch.
Controls must precede the one canonical run; source bytes then stay unchanged.
"""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import platform
import random
import sys
import time

Q = 83
ZERO, ONE = (0, 0), (1, 0)
SOURCE_NAME = 'scripts/tier1_crib_gaussian_feedback83.py'
RESULT_NAME = 'results/tier1_crib_gaussian_feedback83_20261012'
INPUT_PATHS = {
    'original_alphabets': 'results/plaintext_alphabets_20261011/ALPHABETS.json',
    'base83_addition': 'results/tier1_base83_alphabet_bodies_20261011/ALPHABETS.json',
    'SOC': 'results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json',
    'KOC': 'results/kalevala_opening_cribs_20261011/COMPACT_PREFIXES.json',
    'CASE': 'results/sentence_case_opening_cribs_20261011/GUESSES.json',
    'GRM': 'results/grimm_opening_cribs_20261011/COMPACT_PREFIXES.json',
    'canonical_messages': 'data/derived/messages.json',
}
CONTEXT_PATHS = ['AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md',
                 'notes/CRIB_ATTACK_PLAN.md', 'notes/DECRYPTION_ASSUMPTIONS.md',
                 'notes/PLAINTEXT_ALPHABETS.md', 'data/research-map.json']
GROUPS = {'G24': ['east1', 'west1', 'east2'],
          'G20': ['east4', 'west4', 'east5']}
ORDER = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5']
EXPECTED_LENGTHS = [99, 103, 118, 102, 137, 124, 119, 120, 114]
EXPECTED_EYE = {'bytes': 834847, 'sha256': 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
GEN = [('G01', 'TERVETULOA MATKAAJA'), ('G02', 'HYVÄÄ PÄIVÄÄ, ETSIJÄ'),
       ('G03', 'NOIDAN SALAINEN VIESTI'), ('G04', 'KOLMISILMÄN SALAISUUS'),
       ('G05', 'WELCOME TO THE WORLD'), ('G06', 'GREETINGS, TRAVELLER'),
       ('G07', 'A MESSAGE FOR YOU'), ('G08', 'THE SONG OF KALEVALA')]


def add(a, b):
    return ((a[0] + b[0]) % Q, (a[1] + b[1]) % Q)


def neg(a):
    return ((-a[0]) % Q, (-a[1]) % Q)


def sub(a, b):
    return add(a, neg(b))


def mul(a, b):
    return ((a[0]*b[0] - a[1]*b[1]) % Q,
            (a[0]*b[1] + a[1]*b[0]) % Q)


def norm(a):
    return (a[0]*a[0] + a[1]*a[1]) % Q


def inv(a):
    n = norm(a)
    if not n:
        raise ZeroDivisionError('zero field element')
    z = pow(n, -1, Q)
    return ((a[0]*z) % Q, (-a[1]*z) % Q)


def div(a, b):
    return mul(a, inv(b))


def gain(z):
    return ONE if z == ZERO else z


def encrypt(p, A, B, U=ZERO):
    out = []
    for i in range(0, len(p)-1, 2):
        Y = add(mul(gain(add(U, A)), tuple(p[i:i+2])), B)
        out.extend(Y)
        U = Y
    if len(p) % 2:
        out.append((norm(gain(add(U, A))) * p[-1] + B[0]) % Q)
    return out


def decrypt(y, A, B, U=ZERO):
    out = []
    for i in range(0, len(y)-1, 2):
        Y = tuple(y[i:i+2])
        out.extend(div(sub(Y, B), gain(add(U, A))))
        U = Y
    if len(y) % 2:
        out.append(((y[-1]-B[0]) * pow(norm(gain(add(U, A))), -1, Q)) % Q)
    return out


def reference_encrypt(p, A, B):
    """Independent component-expanded implementation, with no field helpers."""
    u, v = 0, 0
    out = []
    for j in range(len(p)//2):
        a, b = (u + A[0]) % 83, (v + A[1]) % 83
        if a == 0 and b == 0:
            a = 1
        x, z = p[2*j], p[2*j+1]
        u = (a*x-b*z+B[0]) % 83
        v = (a*z+b*x+B[1]) % 83
        out.extend([u, v])
    if len(p) % 2:
        a, b = (u+A[0]) % 83, (v+A[1]) % 83
        if a == 0 and b == 0:
            a = 1
        out.append(((a*a+b*b)*p[-1]+B[0]) % 83)
    return out


def reference_decrypt(y, A, B):
    u, v = 0, 0
    out = []
    for j in range(len(y)//2):
        a, b = (u+A[0]) % 83, (v+A[1]) % 83
        if a == 0 and b == 0:
            a = 1
        reciprocal = pow((a*a+b*b) % 83, 81, 83)
        c, d = y[2*j], y[2*j+1]
        s, t = (c-B[0]) % 83, (d-B[1]) % 83
        out.extend([((a*s+b*t)*reciprocal) % 83,
                    ((a*t-b*s)*reciprocal) % 83])
        u, v = c, d
    if len(y) % 2:
        a, b = (u+A[0]) % 83, (v+A[1]) % 83
        if a == 0 and b == 0:
            a = 1
        out.append(((y[-1]-B[0])*pow((a*a+b*b) % 83, 81, 83)) % 83)
    return out


def pair_rows(p, y):
    assert len(p) <= len(y)
    rows = []
    U = ZERO
    for j in range(len(p)//2):
        X, Y = tuple(p[2*j:2*j+2]), tuple(y[2*j:2*j+2])
        rows.append({'j': j, 'X': X, 'Y': Y, 'U': U, 'W': sub(Y, mul(U, X))})
        U = Y
    return rows


def crib_failure(p, y, A, B):
    """Check only supplied positions; a partial pair uses its actual companion."""
    U = ZERO
    for j in range(len(p)//2):
        X = tuple(p[2*j:2*j+2])
        Y = tuple(y[2*j:2*j+2])
        predicted = add(mul(gain(add(U, A)), X), B)
        if predicted != Y:
            return {'kind': 'full_pair', 'j': j, 'expected': list(predicted), 'observed': list(Y)}
        U = Y
    if len(p) % 2:
        k = len(p)-1
        if k+1 < len(y):
            # Never guess the uncribbed companion plaintext coordinate.
            X = div(sub(tuple(y[k:k+2]), B), gain(add(U, A)))
            if X[0] != p[k]:
                return {'kind': 'partial_pair', 'plaintext_index': k, 'expected': p[k],
                        'observed_inverse_component': X[0], 'actual_full_cipherpair': y[k:k+2]}
        else:
            x = ((y[k]-B[0])*pow(norm(gain(add(U, A))), -1, Q)) % Q
            if x != p[k]:
                return {'kind': 'final_singleton', 'plaintext_index': k, 'expected': p[k],
                        'observed_inverse_component': x}
    return None


def derive(p, y):
    rows = pair_rows(p, y)
    if not rows:
        return {'generic': {'state': 'RANK0_UNIDENTIFIED', 'rank': 0,
                            'free_A_residues': 2, 'free_B_residues': 2,
                            'partial_constraints_not_completed': bool(p)},
                'exceptional': [], 'hits': []}
    S = sorted(set(neg(r['U']) for r in rows))
    first = rows[0]
    exceptional, hits = [], []
    for A in S:
        B = sub(first['Y'], mul(gain(add(first['U'], A)), first['X']))
        bad = crib_failure(p, y, A, B)
        row = {'A': list(A), 'B': list(B),
               'zero_gain_pair_indices': [r['j'] for r in rows if add(r['U'], A) == ZERO],
               'state': 'CRIB_HIT' if bad is None else 'CONTRADICTION', 'witness': bad}
        exceptional.append(row)
        if bad is None:
            hits.append({'A': list(A), 'B': list(B), 'branch': 'exceptional'})
    pivot = next((r for r in rows[1:] if r['X'] != first['X']), None)
    if pivot is None:
        bad = next((r for r in rows[1:] if r['W'] != first['W']), None)
        if bad:
            generic = {'state': 'AUGMENTED_CONTRADICTION', 'rank': 1,
                       'witness': {'pair_indices': [first['j'], bad['j']], 'same_X': list(first['X']),
                                   'W0': list(first['W']), 'W1': list(bad['W'])}}
        else:
            generic = {'state': 'RANK1_UNIDENTIFIED', 'rank': 1, 'free_A_residues': 2,
                       'B_rule': 'B=W0-A*X0', 'X0': list(first['X']), 'W0': list(first['W']),
                       'A_excluded_exception_set': [list(a) for a in S],
                       'partial_constraints_not_completed': bool(len(p) % 2)}
    else:
        A = div(sub(pivot['W'], first['W']), sub(pivot['X'], first['X']))
        B = sub(first['W'], mul(A, first['X']))
        bad = next((r for r in rows if add(mul(A, r['X']), B) != r['W']), None)
        generic = {'rank': 2, 'pivot_pair_indices': [first['j'], pivot['j']],
                   'A': list(A), 'B': list(B)}
        if bad:
            generic.update(state='AUGMENTED_CONTRADICTION', witness={
                'j': bad['j'], 'expected_W': list(add(mul(A, bad['X']), B)), 'observed_W': list(bad['W'])})
        elif A in S:
            generic.update(state='EXCEPTION_ALIAS_EXCLUDED',
                           exception_index=S.index(A), witness=None,
                           explanation='Generic equations require A outside S; true-g branch was checked once above.')
        else:
            failure = crib_failure(p, y, A, B)
            generic.update(state='CRIB_HIT' if failure is None else 'PARTIAL_CONTRADICTION', witness=failure)
            if failure is None:
                hits.append({'A': list(A), 'B': list(B), 'branch': 'generic'})
    assert len({(tuple(k['A']), tuple(k['B'])) for k in hits}) == len(hits)
    return {'generic': generic, 'exceptional': exceptional, 'hits': hits,
            'full_known_pairs': len(rows), 'partial_known_components': len(p) % 2}


def contextual_body_check(p, c, A, B):
    """Header has15 text slots, so the pair p14/p15 straddles c15/c16."""
    if len(p) < 15:
        return True
    early = encrypt(p[:14], A, B)
    if early != c[1:15]:
        return False
    U = tuple(early[-2:]) if early else ZERO
    cross_and_body = encrypt(p[14:], A, B, U)
    return cross_and_body == c[15:] and cross_and_body[1:] == c[16:]


def pin(path):
    b = path.read_bytes()
    return {'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}


def dump(path, value):
    path.write_text(json.dumps(value, ensure_ascii=True, indent=2) + '\n', encoding='utf-8')


def controls(source):
    tests = []
    def checked(name, condition, details=None):
        assert condition, name
        tests.append({'name': name, 'PASS': True, 'details': details})
    checked('83_prime_3mod4', Q % 4 == 3 and all(Q % d for d in range(2, 10)))
    checked('minus_one_has_no_scalar_square_root', all(x*x % Q != 82 for x in range(Q)))
    for a in range(Q):
        for b in range(Q):
            if (a, b) != ZERO:
                n = (a*a+b*b) % Q
                assert n != 0
                assert mul((a, b), inv((a, b))) == ONE
                r = pow(n, 81, 83)
                assert inv((a, b)) == ((a*r) % 83, (-b*r) % 83)
    checked('6888_nonzero_norm_inverse_checks', True,
            'Exhaustive field arithmetic only, not a key/seed sweep.')
    rng = random.Random(202610120831)
    for _ in range(512):
        a,b,c,d = [rng.randrange(83) for _ in range(4)]
        assert mul((a,b),(c,d)) == ((a*c-b*d) % 83,(a*d+b*c) % 83)
    checked('512_independent_component_products', True)
    checked('hand_complex_product', mul((2,3),(5,7)) == (72,29))
    checked('hand_inverse', inv((2,3)) == (64,70))
    checked('gain_zero_and_nonzero', gain(ZERO)==ONE and gain((0,2))==(0,2))
    planted = []
    P = ''.join(chr(0x1000+j) for j in range(83))
    keys = [((0,0),(7,11)), ((12,34),(56,78)), ((17,29),(31,47)), ((5,9),(13,21))]
    for number,(A,B) in enumerate(keys):
        r = random.Random(202610120840 + number)
        p = [r.randrange(83) for _ in range(49)]
        # Force pair2 to emit -A, creating an interior zero-gain at pair3.
        y_first = reference_encrypt(p[:4], A, B)
        U = tuple(y_first[-2:])
        p[4:6] = div(sub(neg(A), B), gain(add(U,A)))
        y = reference_encrypt(p,A,B)
        result = derive(p[:21], y)
        actual = {'A': list(A), 'B': list(B)}
        match = [h for h in result['hits'] if h['A']==actual['A'] and h['B']==actual['B']]
        checked('fresh_exact_key_%d' % number, len(match)==1, actual)
        text = ''.join(P[x] for x in p)
        recovered = ''.join(P[x] for x in decrypt(y,A,B))
        checked('fresh_exact_fulltext_%d' % number, text==recovered and
                encrypt([P.index(ch) for ch in recovered],A,B)==y and
                reference_decrypt(y,A,B)==p and encrypt(p,A,B)==y)
        checked('fresh_interior_zero_gain_%d' % number, tuple(y[4:6])==neg(A) and
                3 in next(k['zero_gain_pair_indices'] for k in result['exceptional'] if k['A']==list(A)))
        checked('header_split_body_carry_%d' % number, contextual_body_check(p,[9]+y,A,B))
        planted.append({'seed': 202610120840+number, 'A': list(A), 'B': list(B),
                        'plaintext_residues': p, 'ciphertext_residues': y,
                        'crib_length':21, 'exact_key':True, 'exact_fulltext':True,
                        'interior_zero_gain_pair':3})
    A,B = (12,34),(56,78)
    for n in range(4):
        p = [17,23,41][:n]
        y = reference_encrypt(p,A,B)
        checked('length_%d_exact_roundtrip' % n, encrypt(p,A,B)==y and decrypt(y,A,B)==p)
    # Same X gives rank1; no arbitrary parameter completion.
    p = [2,3,2,3,2,3]
    y = reference_encrypt(p,A,B)
    rank1 = derive(p,y)
    checked('rank1_retains_two_free_A_residues', rank1['generic']['state']=='RANK1_UNIDENTIFIED' and
            rank1['generic']['free_A_residues']==2, rank1['generic'])
    bad = y[:]
    bad[4] = (bad[4]+1) % Q
    contradiction = derive(p,bad)
    checked('rank1_augmented_contradiction', contradiction['generic']['state']=='AUGMENTED_CONTRADICTION',
            contradiction['generic'])
    # Generic A0 is an exceptional alias if its X at reset is zero.
    p = [0,0,2,3,4,7,11,17]
    y = reference_encrypt(p,ZERO,(7,11))
    alias = derive(p,y)
    checked('generic_exception_dedup', alias['generic']['state']=='EXCEPTION_ALIAS_EXCLUDED' and
            sum(h['A']==[0,0] and h['B']==[7,11] for h in alias['hits'])==1, alias['generic'])
    p = planted[1]['plaintext_residues']
    y = planted[1]['ciphertext_residues']
    before = derive(p[:21],y)
    corrupt = p[:21]
    corrupt[-1]=(corrupt[-1]+1) % Q
    after = derive(corrupt,y)
    target = lambda x: x['A']==list(A) and x['B']==list(B)
    checked('partial_only_corruption_rejects_complete_key',
            any(target(h) for h in before['hits']) and not any(target(h) for h in after['hits']) and
            next(k for k in after['exceptional'] if target(k))['witness']['kind']=='partial_pair')
    # Change only the unknown companion ciphertext so true inverse can change;
    # it must not be silently inferred from the crib.
    changed = y[:]
    changed[21]=(changed[21]+1) % Q
    checked('partial_component_uses_actual_cipher_companion',
            crib_failure(p[:21],changed,A,B) is not None)
    checked('rank0_empty_and_singleton_are_unidentified',
            derive([],[])['generic']['state']=='RANK0_UNIDENTIFIED' and
            derive([1],encrypt([1],A,B))['generic']['state']=='RANK0_UNIDENTIFIED')
    for n in [15,16,17,18,19,20,21,48,49]:
        p = planted[2]['plaintext_residues'][:n]
        y = encrypt(p,(17,29),(31,47))
        checked('boundary_and_odd_%d' % n, reference_encrypt(p,(17,29),(31,47))==y and
                decrypt(y,(17,29),(31,47))==p and contextual_body_check(p,[12]+y,(17,29),(31,47)))
    checked('per_message_common_reset', encrypt([2,3,4,5],A,B)==encrypt([2,3,4,5],A,B))
    return {'schema':'gaussian_feedback83_controls_v1', 'PASS':True, 'source_pin':pin(source),
            'python':platform.python_version(), 'dependencies':'Python standard library only',
            'fresh_keys_exact':4, 'fresh_fulltexts_exact':4, 'tests':tests, 'planted_controls':planted,
            'canonical_accesses':0, 'blindness_claim':False,
            'control_scope':'Deterministic implementation controls, not fitted recovery calibration/Tier2 validation.'}


def load_inputs(root):
    inputs = {k: json.loads((root/v).read_text(encoding='utf-8')) for k,v in INPUT_PATHS.items()
              if k != 'canonical_messages'}
    alphabets = inputs['original_alphabets']['alphabets']+inputs['base83_addition']['alphabets']
    assert [a['id'] for a in alphabets] == ['P83-%03d' % n for n in range(1,31)]
    for a in alphabets:
        s=a['characters']
        assert len(s)==len(set(s))==83
        assert hashlib.sha256(s.encode('utf-8')).hexdigest()==a['UTF8_sha256']
    cribs=[]
    def add_crib(family,r,group):
        cribs.append({'family':family,'id':r['id'],'group':group,'text':r['text'],
                      'length':len(r['text']), 'capacity':24 if group=='G24' else 20,
                      'origins':r.get('source_instance_ids',[]),
                      'provenance':'GENERATED GUESS' if family in ['GEN','CASE'] else family+' unchanged sourced packet',
                      'prior_exact_group_text_aliases':r.get('prior_exact_group_text_aliases',[])})
    for r in inputs['SOC']['cribs']:
        for group in GROUPS:
            add_crib('SOC',r,group)
    for ident,text in GEN:
        for group in GROUPS:
            add_crib('GEN',{'id':ident,'text':text},group)
    for r in inputs['KOC']['cribs']:
        add_crib('KOC',r,r['group'])
    for r in inputs['CASE']['guesses']:
        for group in GROUPS:
            add_crib('CASE',r,group)
    for r in inputs['GRM']['cribs']:
        add_crib('GRM',r,r['group'])
    assert len(cribs)==598
    assert Counter(c['family'] for c in cribs)=={'SOC':76,'GEN':16,'KOC':288,'CASE':32,'GRM':186}
    assert len(set((c['group'],c['text']) for c in cribs))==598
    return alphabets,cribs


def assumptions():
    return {'schema':'gaussian_feedback83_assumptions_v1', 'tier':'1 deterministic crib derivation',
            'cipher':'Own adaptation: F83[i], i²=-1; Y=g(U+A)*X+B, g(z)=z unless zero then1.',
            'field':'83 prime/3mod4. Nonzero z has norm!=0 and inverse conjugate(z)/norm(z).',
            'key':'A=(A_re,A_im), B=(B_re,B_im), all residues0..82; four residues unknown.',
            'derivation':'Full known pairs: S={-U}; derive B from first full pair for each distinct A in S, check true g. Outside S solve W=Y-U*X=A*X+B. Rank2 gives complete A/B; rank1 consistent retains two free A residues/B constraint; augmented contradiction rejects generic branch. Generic A in S is excluded alias, not second key. Partial next pair validates full inverse under a complete key with the actual companion ciphertext. No free parameter completion.',
            'coordinates':'X=p0+i*p1 with p=index_P(character); Y=canonical label0+i*canonical label1. No coordinate permutation.',
            'framing':'Forward full text; canonical c0 preserved as metadata, c1 pairphase0, Ureset=(0,0) each message; c1..c15 header plaintext. Header15 splits p14/p15 pair at c15/c16. Body carries field state and pending p14. No reset or realignment at c16.',
            'odd_singleton':'y=Norm(g(U+A))*p+Re(B) mod83; exact scalar inverse; no padding/drop/extra key.',
            'catalog':'Globally fixed P83-001..030 /14 memberships; exact full orders copied in generated/ALPHABETS.json. No repairs for unsupported cribs.',
            'cribs':'598 unchanged SOC76/GEN16/KOC288/CASE32/GRM186 group hypotheses. Exact texts/origins in generated/CRIBS.json. GEN guesses as in CRIB_ATTACK_PLAN; no clipping/repair.',
            'groups':GROUPS, 'capacities':{'G24':24,'G20':20},
            'reencryption':'Only complete hits decoded on all9. Convert full plaintext characters through fixed P to ranks and ordinary encrypt; preserve metadata. Header15 compares full ordinary output; contextual body reencrypts the first14 text characters then pending p14+body and extracts c16 onward.',
            'overlap':'Bilinear U*X differs from older M*X+N*U+b. No old negative reuse, universal decoder alias, source novelty or independent group confirmation.',
            'limits':'No developer/historical algorithm/sqrt(-1) quote attribution; no scalar-label isomorph, universal no-repeat, flatness or mod101 guarantee. No scored/null/fitted solver/seed sweep/freeze/Tier2 result review/research-map node. All9 inputs already exposed, no blindness or reserved validation.',
            'success':'Compatible complete keys are CRIB_HIT only. SIGNAL requires actually read coherent uncribbed FI/EN and exact ordinary reencryption. Zero hits grants zero decoding/reading credit.',
            'input_allowlist':list(INPUT_PATHS.values()), 'context_allowlist':CONTEXT_PATHS,
            'owned_paths':[SOURCE_NAME,RESULT_NAME+'/'], 'source_policy':'Bytes unchanged after successful controls and canonical access.'}


def manifest(out):
    names=['CONTROL.json','ASSUMPTIONS.json','INPUTS.json','RESULT.json','KEY_TRIAL_ROWS.md','FRESH_REGEN.md',
           'generated/SOURCE.py','generated/ALPHABETS.json','generated/CRIBS.json','generated/TRIALS.jsonl',
           'generated/DECRYPTIONS.jsonl']
    rows={name:pin(out/name) for name in names if (out/name).exists()}
    dump(out/'MANIFEST.json',{'schema':'raw_sha256_size_manifest_v1','files':rows,
                             'generated_outputs_ignored':True,'no_bulk_commit':True})


def verify(out):
    obj=json.loads((out/'MANIFEST.json').read_text(encoding='utf-8'))
    for name,want in obj['files'].items():
        assert pin(out/name)==want, name
    print(json.dumps({'manifest_verified':True,'files':len(obj['files']),
                      'bytes':sum(p['bytes'] for p in obj['files'].values())}))


def run(root,out,source):
    started=time.perf_counter()
    control=json.loads((out/'CONTROL.json').read_text(encoding='utf-8'))
    assert control['PASS'] and control['fresh_keys_exact']==4 and control['fresh_fulltexts_exact']==4
    assert pin(source)==control['source_pin'], 'source changed after controls'
    assert not (out/'RESULT.json').exists(), 'use a fresh output directory; never overwrite an actual run'
    alphabets,cribs=load_inputs(root)
    dump(out/'ASSUMPTIONS.json',assumptions())
    dump(out/'generated/ALPHABETS.json',alphabets)
    dump(out/'generated/CRIBS.json',cribs)
    inputs={k:{'path':v,**pin(root/v)} for k,v in INPUT_PATHS.items() if k!='canonical_messages'}
    contexts={v:pin(root/v) for v in CONTEXT_PATHS}
    # Successful synthetic controls and stable source have now been checked.
    eye_path=root/INPUT_PATHS['canonical_messages']
    eye_pin=pin(eye_path)
    assert eye_pin==EXPECTED_EYE, 'canonical packet changed'
    inputs['canonical_messages']={'path':INPUT_PATHS['canonical_messages'],**eye_pin}
    packet=json.loads(eye_path.read_text(encoding='utf-8'))
    records=packet['messages']
    assert set(records)==set(ORDER)
    messages={name:records[name]['values'] for name in ORDER}
    assert [len(messages[n]) for n in ORDER]==EXPECTED_LENGTHS
    assert all(type(v) is int and 0<=v<83 for ys in messages.values() for v in ys)
    for group,names in GROUPS.items():
        cap=24 if group=='G24' else 20
        assert all(messages[n][1:cap+1]==messages[names[0]][1:cap+1] for n in names)
        assert len(set(messages[n][cap+1] for n in names))>1
    dump(out/'INPUTS.json',{'inputs':inputs,'context_raw_pins':contexts,'source_raw_pin':pin(source),
                          'all_nine_preexposed':True,'canonical_access_after_controls':True,
                          'old_source_reads_or_reuses':0})
    counts=Counter()
    aggregate=defaultdict(Counter)
    hit_records=[]
    with (out/'generated/TRIALS.jsonl').open('w',encoding='utf-8') as stream:
        for a in alphabets:
            P=a['characters']
            for c in cribs:
                counts['nominal']+=1
                tally=aggregate[(a['id'],c['family'])]
                tally['nominal']+=1
                row={'alphabet_id':a['id'],'alphabet_order_sha256':a['UTF8_sha256'],
                     'crib_id':c['id'],'family':c['family'],'group':c['group'],
                     'crib_length':c['length'],'framing':'c0metadata/c1pairphase0/Ureset0/header15split/bodycarry'}
                unsupported=[{'position':i,'character':ch} for i,ch in enumerate(c['text']) if ch not in P]
                if unsupported or c['length']>c['capacity']:
                    row.update(state='INELIGIBLE',unsupported=unsupported,
                               window_exceeded=c['length']>c['capacity'])
                    counts['ineligible']+=1;tally['ineligible']+=1
                    if unsupported:counts['unsupported']+=1
                    if c['length']>c['capacity']:counts['window_exceeded']+=1
                else:
                    counts['eligible_systems']+=1;tally['eligible']+=1
                    p=[P.index(ch) for ch in c['text']]
                    y=messages[GROUPS[c['group']][0]][1:]
                    result=derive(p,y)
                    row.update(state='TESTED',plaintext_crib_residues=p,**result)
                    generic=result['generic']['state']
                    counts['generic_'+generic]+=1;tally[generic]+=1
                    counts['generic_system_checks']+=1
                    counts['exception_key_checks']+=len(result['exceptional'])
                    counts['exception_contradictions']+=sum(k['state']=='CONTRADICTION' for k in result['exceptional'])
                    counts['exception_hits']+=sum(k['state']=='CRIB_HIT' for k in result['exceptional'])
                    for key in result['hits']:
                        A,B=tuple(key['A']),tuple(key['B'])
                        assert all(crib_failure(p,messages[name][1:],A,B) is None for name in GROUPS[c['group']])
                        hit_records.append({'alphabet_id':a['id'],'crib_id':c['id'],'family':c['family'],
                                            'group':c['group'],'text':c['text'],**key})
                        counts['complete_crib_hits']+=1;tally['complete_crib_hits']+=1
                stream.write(json.dumps(row,ensure_ascii=True,separators=(',',':'))+'\n')
    # No decryptions of rejected keys. Successful candidates alone get all-nine checks.
    with (out/'generated/DECRYPTIONS.jsonl').open('w',encoding='utf-8') as stream:
        for index,h in enumerate(hit_records):
            P=next(a['characters'] for a in alphabets if a['id']==h['alphabet_id'])
            A,B=tuple(h['A']),tuple(h['B'])
            for name,c in messages.items():
                p=decrypt(c[1:],A,B)
                text=''.join(P[v] for v in p)
                from_text=[P.index(ch) for ch in text]
                encoded=[c[0]]+encrypt(from_text,A,B)
                full=encoded==c
                header=encoded[1:16]==c[1:16]
                body=contextual_body_check(from_text,c,A,B)
                assert full and header and body
                counts['decoded_full_outputs']+=1
                counts['ordinary_full_reencryptions']+=int(full)
                counts['ordinary_header15_reencryptions']+=int(header)
                counts['ordinary_contextual_body_reencryptions']+=int(body)
                counts['decoded_full_characters']+=len(text)
                stream.write(json.dumps({'hit_index':index,'message':name,'key':h,
                                         'full':text,'header15':text[:15],'body':text[15:],
                                         'ordinary_full':full,'ordinary_header15':header,
                                         'ordinary_contextual_body':body,'read':False},ensure_ascii=True)+'\n')
    counts['new_tuple_checks']=counts['eligible_systems']
    counts['algebraic_branch_checks']=counts['generic_system_checks']+counts['exception_key_checks']
    gaps=counts['generic_RANK0_UNIDENTIFIED']+counts['generic_RANK1_UNIDENTIFIED']
    state='CRIB_HIT_READING_PENDING' if hit_records else ('UNCLEAR' if gaps else 'NOTHING')
    result={'schema':'gaussian_feedback83_result_v1','date':'2026-10-12','state':state,
            'counts':dict(counts),'fixed_orders':30,'memberships':14,'group_cribs':598,
            'fresh_controls_exact_key_fulltext':'4/4, before canonical access',
            'source_pin':pin(source),'source_unchanged_after_controls':pin(source)==control['source_pin'],
            'source_snapshot':'generated/SOURCE.py','runtime_seconds':time.perf_counter()-started,
            'complete_keys':hit_records,'generic_identification_gaps':gaps,
            'reading':{'full_outputs_read':0,'uncribbed_readable':0,'unread_full_outputs':counts['decoded_full_outputs'],
                       'credit':0,'status':'PENDING_ROOT_READING' if hit_records else 'NO_COMPLETE_HITS_NO_READING_CREDIT'},
            'pins':'INPUTS.json / MANIFEST.json, raw-byte SHA256+size',
            'scope':'Only exact equations/fixed alphabet order/unchanged crib/declared framing tuples; no family exclusion.',
            'all_nine_preexposed':True,'SIGNAL':False,'Tier2':False,
            'dependencies':{'python':platform.python_version(),'libraries':'stdlib only'},
            'regeneration':'FRESH_REGEN.md; use a fresh --out, never overwrite this receipt.'}
    assert counts['nominal']==17940
    assert counts['nominal']==counts['eligible_systems']+counts['ineligible']
    dump(out/'RESULT.json',result)
    lines=['# Gaussian field feedback83: exact tuple counts','',
           'All individual tuples, complete A/B, exception states, rank gaps and first contradiction witnesses are in manifest-pinned ignored `generated/TRIALS.jsonl`. Exact P orders and unchanged literal cribs are in the companion generated JSON. This table aggregates only for compact display; no old-negative reuse.','',
           '| P order | Crib packet | Nominal | Ineligible | New eligible systems | Generic augmented contradictions | Generic rank1 UNKNOWN | Generic exception aliases | Complete hits |',
           '| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for (alphabet,family),t in aggregate.items():
        lines.append('| %s | %s | %d | %d | %d | %d | %d | %d | %d |' %
                     (alphabet,family,t['nominal'],t['ineligible'],t['eligible'],t['AUGMENTED_CONTRADICTION'],
                      t['RANK1_UNIDENTIFIED'],t['EXCEPTION_ALIAS_EXCLUDED'],t['complete_crib_hits']))
    (out/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    regen='''# Fresh offline regeneration

Python standard library only, executed with Python %s. No download/login needed.
Run from a checkout containing the exact named input files in INPUTS.json.
Use a new output directory; run refuses to overwrite an existing RESULT.json.

```text
python scripts/tier1_crib_gaussian_feedback83.py --root . --out results/tier1_crib_gaussian_feedback83_REGEN --stage controls
python scripts/tier1_crib_gaussian_feedback83.py --root . --out results/tier1_crib_gaussian_feedback83_REGEN --stage run
python scripts/tier1_crib_gaussian_feedback83.py --out results/tier1_crib_gaussian_feedback83_REGEN --stage verify
```

The controls stage copies exact executed source to generated/SOURCE.py and pins raw bytes.
Run requires that exact unchanged source hash and the successful controls before reading
canonical inputs. All manifests use raw file bytes, without newline substitutions.
All literal alphabets/cribs, complete derived parameters, exceptional gain states,
rank gaps and contradiction witnesses are emitted. Large bulk stays in ignored generated/.
If a complete hit exists, outputs are CRIB_HIT and reading PENDING until all uncribbed
full/header/body strings are actually inspected. No candidates yields zero reading credit.
No blindness, fitted recovery calibration, null, p-value or family-wide exclusion claim.
''' % platform.python_version()
    (out/'FRESH_REGEN.md').write_text(regen,encoding='utf-8')
    assert pin(source)==control['source_pin']
    manifest(out)
    print(json.dumps({'state':state,'counts':dict(counts),'source_pin':pin(source),'runtime_seconds':result['runtime_seconds']}))


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,default=Path('.'))
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--stage',choices=['controls','run','verify'],required=True)
    args=ap.parse_args()
    source=Path(__file__).resolve()
    if args.stage=='verify':
        verify(args.out)
    elif args.stage=='controls':
        assert not (args.out/'RESULT.json').exists(), 'fresh --out required'
        args.out.mkdir(parents=True,exist_ok=True)
        (args.out/'generated').mkdir(exist_ok=True)
        obj=controls(source)
        (args.out/'generated/SOURCE.py').write_bytes(source.read_bytes())
        dump(args.out/'CONTROL.json',obj)
        print(json.dumps({'PASS':True,'fresh_keys_exact':4,'fresh_fulltexts_exact':4,
                          'tests':len(obj['tests']),'canonical_accesses':0,'source_pin':pin(source)}))
    else:
        run(args.root,args.out,source)


if __name__=='__main__':
    main()
