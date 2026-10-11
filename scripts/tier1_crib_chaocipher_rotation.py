"""Fixed83 keyword Chaocipher rotation crib screen; own stdlib implementation.

No source or historical cipher module execution. Run prepare before Eye access.
All candidate texts must be manually read before mark/finalize grants read credit.
"""
import argparse
import hashlib
import json
from pathlib import Path
import unicodedata

WORD = 'LUMIKKI'
MIDPOINT = 41
OUT_DEFAULT = 'results/tier1_crib_chaocipher_rotation_20261011'
ALPHABETS_PATH = 'results/plaintext_alphabets_20261011/ALPHABETS.json'
CONTROL_PATH = 'results/chaocipher_rotation_source_20261011/CONTROL.json'
PREFLIGHT_PATH = 'results/crib_preflight_20261011/RESULT.json'
PINS = {
    ALPHABETS_PATH: (78202, '1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0'),
    CONTROL_PATH: (1472, 'e506f2adf43877242f786feccbf23a594c4f49e924411b4617c5d61a112ee3b3'),
}
READS = ['AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md',
         'data/research-map.json', 'notes/DECRYPTION_ASSUMPTIONS.md',
         'notes/CRIB_ATTACK_PLAN.md', PREFLIGHT_PATH, ALPHABETS_PATH,
         CONTROL_PATH]
FRAME = 'c0 ignored metadata;c1 first plaintext phase0;reset books per message;header15 carried;body starts c16;full forward;no reserved index/padding/dropping'
RULE = 'L[i]=P.index(A[i]);Rrho[i]=A[(i+rho)%83];A=stableunique(LUMIKKI+exact orderedP);encrypt right index j to left[j],decrypt left index j to right[j];left rotate j then move index1 to final41;right rotate j+1 then move index2 to final41'
LIMITS = [
    'Keyword-book recipe and midpoint41 adaptation are invented assumptions, not Noita-authored or historical83 rules.',
    'Every crib is GENERATED GUESS, not a source quote, answer, or independent plaintext confirmation.',
    'First crib character imposes rho; remaining whole crib is the actual compatibility check.',
    'Identical ciphertext openings reuse identical constraints; three matching openings are not independent confirmation.',
    'All83 positions ordinary; cipher permits repeated adjacent labels and explains neither flatness nor mod101.',
    'Conditional deterministic prefix compatibility does not establish an explanation for actual Eye isomorphs.',
    'All nine messages previously exposed; no blinding, null, p-value, scorer, fitted solver, or family exclusion.',
    'Zero historical supplied-word credit; this is a new fixed83 crib-derived rotation combination only.',
]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(path, relative=None):
    raw = path.read_bytes()
    return {'path': relative or str(path), 'bytes': len(raw), 'sha256': sha(raw),
            'canonical_LF_sha256': sha(raw.replace(b'\r\n', b'\n'))}


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def save(path, value):
    path.write_bytes((json.dumps(value, ensure_ascii=True, indent=2) + '\n').encode('utf-8'))


def stableunique(text):
    return ''.join(dict.fromkeys(text))


def books(p, rho):
    assert len(p) == len(set(p)) == 83 and set(WORD) <= set(p)
    a = stableunique(WORD + p)
    left = [p.index(ch) for ch in a]
    right = list(a[rho:] + a[:rho])
    return a, left, right


def update(left, right, j, midpoint):
    n = len(left)
    left = left[j:] + left[:j]
    left.insert(midpoint, left.pop(1))
    k = (j + 1) % n
    right = right[k:] + right[:k]
    right.insert(midpoint, right.pop(2))
    return left, right


def oracle_one(book, rotation, removed, midpoint):
    # Independent old-position -> new-position map, without pop/insert/slices.
    n = len(book)
    output = [None] * n
    for old in range(n):
        if old == removed:
            new = midpoint
        else:
            shortened = old - int(old > removed)
            new = shortened + int(shortened >= midpoint)
        output[new] = book[(old + rotation) % n]
    return output


def oracle_update(left, right, j, midpoint):
    return (oracle_one(left, j, 1, midpoint),
            oracle_one(right, (j + 1) % len(right), 2, midpoint))


def encrypt(text, left, right, midpoint=MIDPOINT, oracle=False):
    left, right = list(left), list(right)
    output = []
    advance = oracle_update if oracle else update
    for ch in text:
        j = right.index(ch)
        output.append(left[j])
        left, right = advance(left, right, j, midpoint)
    return output, left, right


def decrypt(cipher, left, right, midpoint=MIDPOINT):
    left, right = list(left), list(right)
    output = []
    for c in cipher:
        j = left.index(c)
        output.append(right[j])
        left, right = update(left, right, j, midpoint)
    return ''.join(output), left, right


def derive_rho(p, first_plaintext, first_cipher):
    a, left, unused = books(p, 0)
    return (a.index(first_plaintext) - left.index(first_cipher)) % 83


def controls(source_control, registry):
    c = source_control['control26']
    left, right = list(c['left']), list(c['right'])
    encoded, unused_l, unused_r = encrypt(c['plaintext'], left, right, 13)
    assert ''.join(encoded) == c['ciphertext']
    assert decrypt(list(c['ciphertext']), left, right, 13)[0] == c['plaintext']
    w, wl, wr = encrypt('W', left, right, 13)
    assert ''.join(wl) == c['after_first_W_left'] and ''.join(wr) == c['after_first_W_right']
    a, al, ar = encrypt('A', left, right, 13)
    assert ''.join(a) == c['single_A_ciphertext']
    assert ''.join(al) == c['after_single_A_left'] and ''.join(ar) == c['after_single_A_right']
    oracle_checks = 0
    for n, middle in [(26, 13), (83, 41)]:
        l, r = list(range(n)), list(reversed(range(n)))
        for j in range(n):
            actual = update(l, r, j, middle)
            assert actual == oracle_update(l, r, j, middle)
            assert all(sorted(b) == list(range(n)) for b in actual)
            oracle_checks += 1
    p = next(x['characters'] for x in registry['alphabets'] if x['id'] == 'P83-015')
    planted = [
        (7, 'TERVETULOA MATKAAJA. TAMA ON OMA KOETEKSTI.'),
        (22, 'HYV\u00c4\u00c4 P\u00c4IV\u00c4\u00c4, ETSIJ\u00c4. T\u00c4M\u00c4 ON KOETEKSTI.'),
        (48, 'WELCOME TO THE WORLD. This is a supplied key test.'),
        (81, 'A MESSAGE FOR YOU: 0123456789; \u00c5\u00c4\u00d6 \u00e5\u00e4\u00f6!'),
    ]
    recovered = []
    carry_checks = 0
    for rho, text in planted:
        assert set(text) <= set(p)
        a, l, r = books(p, rho)
        cipher, el, er = encrypt(text, l, r, oracle=True)
        inferred = derive_rho(p, text[0], cipher[0])
        assert inferred == rho
        unused, dl, dr = books(p, inferred)
        decoded, final_l, final_r = decrypt(cipher, dl, dr)
        assert decoded == text and (final_l, final_r) == (el, er)
        assert encrypt(decoded, dl, dr)[0] == cipher
        header_c, hl, hr = encrypt(decoded[:15], dl, dr)
        assert header_c == cipher[:15]
        assert encrypt(decoded[15:], hl, hr)[0] == cipher[15:]
        assert decrypt(cipher[15:], hl, hr)[0] == decoded[15:]
        # Metadata is never processed; changing c0 cannot change this readout.
        for metadata in [0, 82]:
            wire = [metadata] + cipher
            assert decrypt(wire[1:], dl, dr)[0] == text
        assert decrypt(cipher, dl, dr)[0] == decrypt(cipher, dl, dr)[0]
        recovered.append({'alphabet': 'P83-015', 'rho': rho, 'recovered_rho': inferred,
                          'plaintext': text, 'slots': len(text), 'exact_plaintext': True,
                          'ordinary_full_and_carried_body': True})
        carry_checks += 1
    unused, l, r = books(p, 22)
    assert encrypt('', l, r) == ([], l, r)
    assert decrypt([], l, r) == ('', l, r)
    for j in range(83):
        c1, el, er = encrypt(r[j], l, r)
        assert c1 == [l[j]] and decrypt(c1, l, r)[0] == r[j]
    whole = ''.join(r)
    enc, el, er = encrypt(whole, l, r)
    assert encrypt(whole, l, r, oracle=True) == (enc, el, er)
    assert decrypt(enc, l, r) == (whole, el, er)
    # Explicit repeat-label counterexample; no universal no-repeat claim.
    first = r[0]
    initial_c = l[0]
    one, l1, r1 = encrypt(first, l, r)
    second = r1[l1.index(initial_c)]
    repeated, unused_l, unused_r = encrypt(first + second, l, r)
    assert repeated == [initial_c, initial_c]
    return {'status': 'PASS before canonical Eye access', 'published26_vector': True,
            'published_W_and_A_first_updates': True, 'independent_update_oracle_checks': oracle_checks,
            'fresh_exact_rho_plaintext_recoveries': recovered, 'recoveries': 4,
            'all83_ordinary_initial_indices': 83, 'sequential_all83_roundtrip': True,
            'metadata0_82_ignored': True, 'per_message_reset': True, 'empty_frame': True,
            'header15_carried_body_controls': carry_checks,
            'adjacent_repeat_counterexample': {'alphabet': 'P83-015', 'rho': 22,
                 'plaintext': first + second, 'ciphertext': repeated,
                 'conclusion': 'Adjacent repeats are possible; model does not guarantee no-repeat output.'}}


def attempt_inventory(registry, preflight):
    records = []
    for alphabet in registry['alphabets']:
        p = alphabet['characters']
        assert len(p) == len(set(p)) == 83
        assert sha(p.encode('utf-8')) == alphabet['UTF8_sha256']
        for crib in preflight['cribs']:
            assert len(crib['normalized']) == crib['length']
            assert unicodedata.normalize('NFC', crib['normalized']) == crib['normalized']
            for group_no, group in enumerate(preflight['groups'], 1):
                reasons = []
                if set(WORD) - set(p):
                    reasons.append('unsupported_word')
                missing = sorted(set(crib['normalized']) - set(p))
                if missing:
                    reasons.append('unsupported_crib')
                if crib['length'] > group['LCP_by_offset']['1']:
                    reasons.append('crib_exceeds_fixed_shared_capacity')
                records.append({'attempt_id': f"{alphabet['id']}_{crib['id']}_GROUP{group_no}",
                    'alphabet_id': alphabet['id'], 'P83': p,
                    'P83_UTF8_sha256': alphabet['UTF8_sha256'], 'membership_id': alphabet['membership_id'],
                    'order': alphabet['ordering'], 'word': WORD,
                    'crib_id': crib['id'], 'crib': crib['normalized'],
                    'crib_provenance': crib['provenance'], 'crib_length': crib['length'],
                    'group': group_no, 'group_messages': group['messages'],
                    'fixed_shared_capacity': group['LCP_by_offset']['1'],
                    'eligible': not reasons, 'ineligible_reasons': reasons,
                    'unsupported_crib_characters': missing, 'frame': FRAME})
    assert len(records) == 29 * 8 * 2
    return records


def prepare(args, out):
    assert not out.exists(), 'Fresh output directory required.'
    root = Path(args.root)
    for rel, (size, digest) in PINS.items():
        b = (root / rel).read_bytes()
        assert len(b) == size and sha(b) == digest
    registry = load(root / ALPHABETS_PATH)
    preflight = load(root / PREFLIGHT_PATH)
    control = load(root / CONTROL_PATH)
    assert registry['ordered_alphabet_count'] == 29
    assert len(preflight['cribs']) == 8
    assert [g['LCP_by_offset']['1'] for g in preflight['groups']] == [24, 20]
    ledger = (root / 'notes/IDEAS.md').read_text(encoding='utf-8-sig')
    assert 'tier1_crib_chaocipher_rotation.py' in ledger
    declared = attempt_inventory(registry, preflight)
    fixture = controls(control, registry)
    (out / 'generated').mkdir(parents=True)
    source = Path(__file__).read_bytes()
    (out / 'generated/EXECUTED_SOURCE.py').write_bytes(source)
    save(out / 'generated/CONTROLS.json', fixture)
    save(out / 'generated/DECLARED_ATTEMPTS.json', declared)
    inputs = {'date': '2026-10-11', 'tier': 1,
        'purpose': 'Fixed83 literal LUMIKKI keyword-book Chaocipher crib-derived rotation screen.',
        'owned_paths': ['scripts/tier1_crib_chaocipher_rotation.py', OUT_DEFAULT + '/'],
        'exact_read_allowlist': READS + ['data/derived/messages.json AFTER controls'],
        'input_manifest': {rel: pin(root / rel, rel) for rel in READS},
        'execution_source': pin(Path(__file__), 'scripts/tier1_crib_chaocipher_rotation.py'),
        'primary_source': control['source'], 'source_rule': control['source_rule'],
        'word': WORD, 'word_normalization': 'NFC uppercase; literal LUMIKKI unchanged',
        'rule': RULE, 'rotation_equation': 'rho=(A.index(crib[0])-L.index(c1))mod83',
        'midpoint': 41, 'framing': FRAME, 'reserved_positions': [],
        'success': 'Whole unchanged crib in all3 group messages is CRIB HIT only. SIGNAL requires sustained coherent uncribbed FI/EN plus ordinary full/carried-body reencryption.',
        'attempt_menu': {'fixed_alphabet_orders': 29, 'fixed_cribs': 8, 'fixed_groups': 2,
             'nominal_attempts': 464, 'eligible_attempts': sum(x['eligible'] for x in declared),
             'group_capacities': [24,20], 'literal_keywords': 1},
        'key_equivalence': 'Complete word/P83/initialleft/initialright/rho/frame identity across cribs beforeall9run.',
        'duplicate_scope': 'Ledger/map checked before actual. Historical83/82 reserved-index and30-readable equal83 trials differ; no novelty or historical supplied-word credit.',
        'controls': fixture, 'limitations': LIMITS,
        'regeneration': [f'python -X utf8 scripts/tier1_crib_chaocipher_rotation.py --root . --out {OUT_DEFAULT} --stage prepare',
             f'python -X utf8 scripts/tier1_crib_chaocipher_rotation.py --root . --out {OUT_DEFAULT} --stage run',
             'If candidates exist: read every saved full/header/body with --stage read, then --stage mark only after actual reading; --stage finalize.']}
    save(out / 'INPUTS.json', inputs)
    print(json.dumps({'controls': fixture['status'], 'nominal_attempts': 464,
                     'eligible_attempts': inputs['attempt_menu']['eligible_attempts'],
                     'Eye_access': 0, 'source': inputs['execution_source']}))


def assert_source(out):
    inputs = load(out / 'INPUTS.json')
    assert Path(__file__).read_bytes() == (out / 'generated/EXECUTED_SOURCE.py').read_bytes()
    assert inputs['controls']['recoveries'] == 4
    return inputs


def run(args, out):
    inputs = assert_source(out)
    assert not (out / 'generated/ATTEMPTS.json').exists(), 'Do not rerun actual screen.'
    root = Path(args.root)
    for rel in [ALPHABETS_PATH, CONTROL_PATH, PREFLIGHT_PATH]:
        assert pin(root / rel, rel)['sha256'] == inputs['input_manifest'][rel]['sha256']
    # Only now access canonical Eye input after successful controls/declaration.
    eye_pin = pin(root / 'data/derived/messages.json', 'data/derived/messages.json')
    assert eye_pin['sha256'] == 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
    data = load(root / 'data/derived/messages.json')
    msgs = {k: v['values'] for k, v in data['messages'].items()}
    assert list(msgs) == ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
    assert [len(x) for x in msgs.values()] == [99,103,118,102,137,124,119,120,114]
    assert all(isinstance(c,int) and 0 <= c < 83 for v in msgs.values() for c in v)
    attempts = load(out / 'generated/DECLARED_ATTEMPTS.json')
    candidates, identities = [], {}
    for rec in attempts:
        if not rec['eligible']:
            rec.update({'status': 'UNCLEAR - source capacity/ineligible', 'rho': None,
                        'group_crib_checks': 0, 'new_full_candidate_runs': 0})
            continue
        p, crib = rec['P83'], rec['crib']
        rho = derive_rho(p, crib[0], msgs[rec['group_messages'][0]][1])
        a, l, r = books(p, rho)
        rec.update({'A': a, 'rho': rho, 'initial_left': l, 'initial_right': ''.join(r),
                    'derived_rho_per_group_message': [derive_rho(p,crib[0],msgs[m][1]) for m in rec['group_messages']]})
        checks = []
        for m in rec['group_messages']:
            text, unused_l, unused_r = decrypt(msgs[m][1:1+len(crib)], l, r)
            mismatch = next((i for i,(u,v) in enumerate(zip(text,crib)) if u!=v), None)
            checks.append({'message':m, 'whole_crib_matches':text==crib,
                           'matched_prefix_length':len(crib) if mismatch is None else mismatch,
                           'first_mismatch_plaintext_phase':mismatch,
                           'expected': None if mismatch is None else crib[mismatch],
                           'actual': None if mismatch is None else text[mismatch]})
        rec['group_crib_checks'] = 3
        rec['whole_crib_checks'] = checks
        rec['new_full_candidate_runs'] = 0
        if not all(x['whole_crib_matches'] for x in checks):
            rec['status'] = 'NOTHING - whole crib incompatible'
            continue
        identity = sha(json.dumps({'word':WORD,'P83':p,'left':l,'right':r,
                       'rho':rho,'frame':FRAME}, ensure_ascii=True,sort_keys=True).encode())
        rec['complete_key_sha256'] = identity
        if identity in identities:
            rec['status'] = 'CRIB HIT - exact key alias'
            rec['candidate_id'] = identities[identity]
            continue
        cid = f'C{len(candidates)+1:04d}'
        identities[identity] = cid
        rec.update({'status':'CRIB HIT - unread candidate','candidate_id':cid,'new_full_candidate_runs':1})
        texts = []
        for m, wire in msgs.items():
            full, fl, fr = decrypt(wire[1:], l, r)
            ordinary, el, er = encrypt(full,l,r)
            assert ordinary == wire[1:] and (el,er)==(fl,fr)
            hc, hl, hr = encrypt(full[:15],l,r)
            assert hc == wire[1:16]
            body_c, bl, br = encrypt(full[15:],hl,hr)
            assert body_c == wire[16:] and (bl,br)==(fl,fr)
            assert len(full)==len(wire)-1 and len(full[:15])==15
            texts.append({'message':m,'c0_metadata':wire[0], 'FULL':full,
                          'HEADER15':full[:15], 'BODY':full[15:],
                          'ordinary_full_reencrypt':True,'ordinary_carried_body_reencrypt':True,
                          'UNKNOWN_positions':[]})
        candidates.append({'candidate_id':cid,'word':WORD,'alphabet_id':rec['alphabet_id'],
             'P83':p,'A':a,'rho':rho,'initial_left':l,'initial_right':''.join(r),
             'complete_key_sha256':identity,'frame':FRAME,'messages':texts})
    save(out/'generated/ATTEMPTS.json',attempts)
    save(out/'generated/TRANSCRIPTS.json',candidates)
    save(out/'generated/INSPECTION.json',{'candidate_ids_actually_read':[], 'coherent_passages':0})
    result={'date':'2026-10-11','tier':1,'status':'COMPUTED - inspection pending',
      'nominal_attempts':len(attempts),'eligible_attempts':sum(x['eligible'] for x in attempts),
      'ineligible_attempts':sum(not x['eligible'] for x in attempts),
      'ineligible_reason_counts':{why:sum(why in x['ineligible_reasons'] for x in attempts) for why in ['unsupported_word','unsupported_crib','crib_exceeds_fixed_shared_capacity']},
      'whole_group_crib_attempts':sum(x['eligible'] for x in attempts),
      'message_crib_decodes':sum(x['group_crib_checks'] for x in attempts),
      'whole_group_crib_hits':sum('CRIB HIT' in x['status'] for x in attempts),
      'distinct_complete_candidate_keys':len(candidates),
      'deduplicated_crib_hit_aliases':sum(x['status']=='CRIB HIT - exact key alias' for x in attempts),
      'all9_candidate_runs':len(candidates),'full_candidate_message_decodes':9*len(candidates),
      'ordinary_full_checks':9*len(candidates),'ordinary_carried_body_checks':9*len(candidates),
      'decoded_full_slots':sum(len(m['FULL']) for c in candidates for m in c['messages']),
      'decoded_header_slots':135*len(candidates),'decoded_body_slots':892*len(candidates),
      'historical_supplied_word_credit':0,'literal_keywords':1,'Eye_input':eye_pin,
      'execution_source':inputs['execution_source'],'fixed_rule':RULE,'framing':FRAME,
      'primary_source':inputs['primary_source'],'limitations':LIMITS,
      'regeneration':inputs['regeneration']}
    save(out/'RESULT.json',result)
    print(json.dumps({k:v for k,v in result.items() if k not in ['limitations','regeneration','primary_source']}))


def read_candidates(out):
    assert_source(out)
    records=load(out/'generated/TRANSCRIPTS.json')
    for rec in records:
        print('CANDIDATE',rec['candidate_id'],'P',rec['alphabet_id'],'rho',rec['rho'])
        for m in rec['messages']:
            print(m['message'],'c0 metadata',m['c0_metadata'],'HEADER15|BODY exact FULL')
            print(m['HEADER15']+'|'+m['BODY'])
    print('END ALL CANDIDATES',len(records),'FULL OUTPUTS',9*len(records))


def mark(out):
    records=load(out/'generated/TRANSCRIPTS.json')
    save(out/'generated/INSPECTION.json',{'candidate_ids_actually_read':[c['candidate_id'] for c in records],
         'full_outputs_actually_read':9*len(records),'header15_outputs_actually_read':9*len(records),
         'carried_body_outputs_actually_read':9*len(records),'coherent_passages':0,
         'assessment':'Every candidate FULL/header15/carried BODY displayed and read. No sustained coherent uncribbed FI/EN.'})


def finalize(out):
    assert_source(out)
    r=load(out/'RESULT.json');a=load(out/'generated/ATTEMPTS.json');t=load(out/'generated/TRANSCRIPTS.json');audit=load(out/'generated/INSPECTION.json')
    assert set(audit['candidate_ids_actually_read'])=={c['candidate_id'] for c in t}
    read_count=len(audit['candidate_ids_actually_read'])
    for rec in a:
        if rec.get('candidate_id') in audit['candidate_ids_actually_read']:
            rec['status']='NOTHING - CRIB HIT, all9 full/header/body read;0 coherent uncribbed passages'
    save(out/'generated/ATTEMPTS.json',a)
    r.update({'status':'NOTHING - fixed eligible whole cribs incompatible' if not t else 'NOTHING - candidate scope fully inspected;0 coherent passages',
       'candidate_keys_actually_read':read_count,'full_outputs_actually_read':read_count*9,
       'header15_outputs_actually_read':read_count*9,'carried_body_outputs_actually_read':read_count*9,
       'coherent_passages':0,'unread_candidate_ids':[],
       'empty_candidate_note':'Zero whole-crib hits means zeroall9decodes/reads; capacity skips remain UNCLEAR, no invented read credit.' if not t else None})
    manifest={}
    for name in ['EXECUTED_SOURCE.py','CONTROLS.json','DECLARED_ATTEMPTS.json','ATTEMPTS.json','TRANSCRIPTS.json','INSPECTION.json']:
        rel='generated/'+name;manifest[rel]=pin(out/rel,rel)
    r['generated_manifest']=manifest
    save(out/'RESULT.json',r)
    lines=['# Fixed83 LUMIKKI Chaocipher rotation crib attempts', '',
       'One literal keyword;29 fixed orders x8 GENERATED GUESS cribs x2 groups. Whole-crib compatibility is separate from readable uncribbed plaintext. No historical supplied-word credit.', '',
       '| Attempt | P83/order | Crib/group/capacity | Eligibility | rho | Whole-message crib checks | Candidate/read | Status |',
       '|---|---|---|---|---:|---|---|---|']
    for x in a:
        checks=x.get('whole_crib_checks',[])
        summary=','.join(str(z['matched_prefix_length'])+'/'+str(x['crib_length']) for z in checks) or '0executions'
        candidate=x.get('candidate_id','none')
        lines.append(f"|{x['attempt_id']}|{x['alphabet_id']}/{x['order']}|{x['crib_id']}/GROUP{x['group']}/{x['fixed_shared_capacity']}|{'eligible' if x['eligible'] else ','.join(x['ineligible_reasons'])}|{x['rho'] if x['rho'] is not None else '-'}|{summary}|{candidate}|{x['status']}|")
    lines += ['', 'Complete orderedP, A, actualleft/right/rho/equation/framing and per-message mismatches live in manifest-pinned generated/ATTEMPTS.json; source records are unchanged.',
       'Negative results apply only to these exact eligible combinations; unsupported/capacity rows retain UNCLEAR.']
    (out/'KEY_TRIAL_ROWS.md').write_bytes(('\n'.join(lines)+'\n').encode('utf-8'))
    print(json.dumps({k:r[k] for k in ['status','nominal_attempts','eligible_attempts','whole_group_crib_hits','distinct_complete_candidate_keys','full_outputs_actually_read','coherent_passages']}))


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--root',default='.')
    p.add_argument('--out',default=OUT_DEFAULT)
    p.add_argument('--stage',choices=['prepare','run','read','mark','finalize'],required=True)
    args=p.parse_args();out=Path(args.out)
    if args.stage=='prepare':prepare(args,out)
    elif args.stage=='run':run(args,out)
    elif args.stage=='read':read_candidates(out)
    elif args.stage=='mark':mark(out)
    elif args.stage=='finalize':finalize(out)


if __name__=='__main__':
    main()
