"""One literal Hutton1-style LUMIKKI/complete82/mod83-gap trial; no fitting."""
import argparse
import json
from hashlib import sha256
from pathlib import Path
from string import ascii_letters, ascii_uppercase, digits

P = ''.join(sorted(set(' ' + ascii_letters + digits + '\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6' + '.,:;!?\'-"()/=')))
KEY = 'LUMIKKI'
SHIFTS = [1 + P.index(ch) for ch in KEY]
EYE_PATH = 'data/derived/messages.json'
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
INVALID = '\ufffd'
UNKNOWN = '\u25a1'


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=True, indent=2) + '\n', encoding='utf-8', newline='\n')


def pin(path, relative):
    b = path.read_bytes()
    return {'path': relative, 'bytes': len(b), 'sha256': sha256(b).hexdigest()}


def initial(iv):
    return {'A': list(dict.fromkeys(KEY + P)), 'phase': 0, 'previous': iv}


def clone(state):
    return {'A': list(state['A']), 'phase': state['phase'], 'previous': state['previous']}


def encode_from(text, entry):
    state = clone(entry)
    wire = []
    for ch in text:
        x = state['A'].index(ch)
        y = (x + SHIFTS[state['phase'] % len(KEY)]) % 82
        encrypted = state['A'][y]
        c = (state['previous'] + P.index(encrypted) + 1) % 83
        assert c != state['previous']
        wire.append(c)
        state['A'][x], state['A'][y] = state['A'][y], state['A'][x]
        state['previous'] = c
        state['phase'] += 1
    return wire, state


def encode(text, iv):
    return [iv] + encode_from(text, initial(iv))[0]


def decode(wire):
    if not wire or any(not isinstance(c, int) or not 0 <= c < 83 for c in wire):
        raise ValueError('Requires metadata IV plus labels in0..82')
    state = initial(wire[0])
    text = []
    body_entry = None
    bad = None
    for t, c in enumerate(wire[1:]):
        if t == 15 and bad is None:
            body_entry = clone(state)
        if bad is not None:
            text.append(UNKNOWN)
            continue
        delta = (c - state['previous']) % 83
        if delta == 0:
            bad = t + 1
            text.append(INVALID)
            continue
        encrypted = P[delta - 1]
        y = state['A'].index(encrypted)
        x = (y - SHIFTS[state['phase'] % len(KEY)]) % 82
        text.append(state['A'][x])
        state['A'][x], state['A'][y] = state['A'][y], state['A'][x]
        state['previous'] = c
        state['phase'] += 1
    if len(wire) == 16 and bad is None:
        body_entry = clone(state)
    plain = ''.join(text)
    full_ok = bad is None and encode(plain, wire[0]) == wire
    body_ok = body_entry is not None and bad is None and encode_from(plain[15:], body_entry)[0] == wire[16:]
    return {'full': plain, 'header15': plain[:15], 'body': plain[15:], 'first_invalid_wire_index': bad,
            'body_entry': body_entry, 'ordinary_full_check': full_ok, 'ordinary_body_check': body_ok}


def classic(text, password, keyword, version=1, decrypt=False):
    alphabet = list(dict.fromkeys(keyword + ascii_uppercase))
    out = []
    for t, ch in enumerate(text):
        shift = ascii_uppercase.index(password[t % len(password)]) + 1
        if version == 2:
            shift += ascii_uppercase.index(alphabet[0]) + 1
        x = alphabet.index(ch)
        y = (x + (-shift if decrypt else shift)) % 26
        out.append(alphabet[y])
        alphabet[x], alphabet[y] = alphabet[y], alphabet[x]
    return ''.join(out)


def fixtures():
    assert len(P) == 82 and len(set(P)) == 82
    assert SHIFTS == [36, 45, 37, 33, 35, 35, 33]
    # Published implementation's default-version example; synthetic only.
    assert classic('HELLOWORLD', 'OPEN', 'SESAME', version=2) == 'QIJRXCVLTX'
    assert classic('QIJRXCVLTX', 'OPEN', 'SESAME', version=2, decrypt=True) == 'HELLOWORLD'
    # Public solved Hutton1 challenge's first20 characters; no Eye data.
    a, b = 'FORHUMANBEINGSBEINGC', 'WQQOZAYKTCUJACPCSZZJ'
    assert len(a) == len(b) == 20
    assert classic(a, 'MINOX', 'QUARK') == b
    assert classic(b, 'MINOX', 'QUARK', decrypt=True) == a
    texts = ['', 'bH', 'HEADER SAMPLE  ' + 'NOITA EYES ARE STILL UNSOLVED.', 'OTSIKKO TEKSTI ' + 'V\u00e4in\u00e4m\u00f6inen n\u00e4kee silm\u00e4t.']
    full = body = translations = 0
    for iv in range(83):
        for text in texts:
            wire = encode(text, iv)
            d = decode(wire)
            assert d['full'] == text and d['ordinary_full_check']
            full += 1
            assert all(x != y for x, y in zip(wire, wire[1:]))
            if len(text) >= 15:
                assert d['ordinary_body_check']
                body += 1
            zero = encode(text, 0)
            assert wire == [(c + iv) % 83 for c in zero]
            translations += 1
    assert encode('bH', 0) == [0, 1, 0]
    d = decode([0, 0, 1, 2])
    assert d['full'] == INVALID + UNKNOWN * 2 and not d['ordinary_full_check']
    tape = encode('HEADER SAMPLE  ' + 'BODY', 0)
    tape[16] = tape[15]
    d = decode(tape)
    assert d['first_invalid_wire_index'] == 16 and d['body_entry'] is not None
    assert d['body'] == INVALID + UNKNOWN * 3 and not d['ordinary_body_check']
    for bad in [[], [83], [-1], ['0']]:
        try:
            decode(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('Invalid wire accepted')
    return {'status': 'PASS', 'before_Eye_access': True, 'published_classic_encrypt_decrypt_checks': 4,
            'supplied_key_full_roundtrips': full, 'carried_body_roundtrips': body,
            'common_inner_state_outer_translations': translations, 'ABA_witness': {'text': 'bH', 'wire': [0, 1, 0]},
            'halt_controls': 2, 'invalid_input_controls': 4, 'known_key_controls_not_unknown_key_recovery': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path.cwd())
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--stage', choices=['prepare', 'run', 'read', 'finalize'], required=True)
    parser.add_argument('--verdict', choices=['NOTHING', 'SIGNAL'])
    args = parser.parse_args()
    out = args.out
    generated = out / 'generated'
    source = Path(__file__).resolve()
    if args.stage == 'prepare':
        if out.exists():
            raise ValueError('Prepare requires fresh output directory')
        controls = fixtures()
        generated.mkdir(parents=True)
        (generated / 'EXECUTED_SOURCE.py').write_bytes(source.read_bytes())
        write_json(generated / 'FIXTURES.json', controls)
        write_json(out / 'INPUTS.json', {'date': '2026-10-11', 'tier': 1, 'status': 'Prepared;0 Eye executions',
                   'family': 'HUTTON1_COMPLETE82_CANONICAL_GAP83', 'key': KEY, 'independent_keys': 1, 'variants': 1,
                   'inventory': P, 'shifts': SHIFTS, 'framing': 'c0 metadata;header c1..c15;body c16 with carried state',
                   'execution_source': pin(source, 'scripts/tier1_hutton_gap.py'), 'expected_Eye_sha256': EYE_SHA,
                   'allowlist': ['scripts/tier1_hutton_gap.py', EYE_PATH, 'this output directory'],
                   'method': 'Shift in keyword-mixed mutable82 alphabet, map emitted character to canonical nonzero mod83 gap, swap plaintext/ciphertext positions;one literalLUMIKKI word derives both key roles.',
                   'hypothesis': 'The LUMIKKI Hutton-style adaptation yields sustained coherent Finnish/English.',
                   'falsifier': 'No sustained coherent text across9 exact reencrypting outputs rejects this literal pair only.',
                   'sources': ['https://www.reddit.com/r/codes/comments/8mp1h2/hutton_cipher/',
                               'https://github.com/GirkovArpa/hutton/blob/master/hutton.js',
                               'https://www.reddit.com/r/codes/comments/ffgpef/1000_hutton_cipher_challenge_solved/'],
                   'limits': ['Invented82/83 adaptation;no Noita source/authorship evidence.', 'Printability and exact reencryption expected under complete82;not SIGNAL.',
                              'Conditional isomorph requires common inner entry state/phase/actions;no actual plaintext equality claim.',
                              'No mod101,flatness,holdout,fitted-key or family exclusion claim.'], 'fixtures': controls})
        print('Prepared: controlsPASS,0 Eye reads/executions')
        return
    inputs = json.loads((out / 'INPUTS.json').read_text(encoding='utf-8'))
    assert source.read_bytes() == (generated / 'EXECUTED_SOURCE.py').read_bytes()
    assert sha256(source.read_bytes()).hexdigest() == inputs['execution_source']['sha256']
    if args.stage == 'run':
        if (generated / 'TRANSCRIPTS.json').exists():
            raise ValueError('One run only per output directory')
        assert fixtures() == inputs['fixtures']
        eye = args.root / EYE_PATH
        b = eye.read_bytes()
        assert sha256(b).hexdigest() == EYE_SHA
        messages = json.loads(b)['messages']
        records = []
        for name, message in messages.items():
            records.append({'message': name, 'metadata': message['values'][0], **decode(message['values'])})
        assert len(records) == 9
        write_json(generated / 'TRANSCRIPTS.json', records)
        write_json(generated / 'RUN.json', {'new_literal_pairs': 1, 'new_variants': 1, 'outputs': 9,
                   'full_slots': sum(len(x['full']) for x in records), 'body_slots': sum(len(x['body']) for x in records),
                   'INVALID_slots': sum(x['full'].count(INVALID) for x in records), 'STATE_UNKNOWN_slots': sum(x['full'].count(UNKNOWN) for x in records),
                   'ordinary_full_checks': sum(x['ordinary_full_check'] for x in records),
                   'ordinary_body_checks': sum(x['ordinary_body_check'] for x in records), 'Eye_input': pin(eye, EYE_PATH)})
        print('Ran1literalpair/9outputs; inspectionpending')
    elif args.stage == 'read':
        records = json.loads((generated / 'TRANSCRIPTS.json').read_text(encoding='utf-8'))
        for x in records:
            print(x['message'], 'metadata', x['metadata'])
            for field in ['full', 'header15', 'body']:
                print(field.upper(), json.dumps(x[field], ensure_ascii=False))
    else:
        if args.verdict is None:
            raise ValueError('Finalize only after actually reading all9 outputs; supply honest verdict')
        records = json.loads((generated / 'TRANSCRIPTS.json').read_text(encoding='utf-8'))
        write_json(generated / 'INSPECTION.json', {'date': '2026-10-11', 'manually_read_full_header_body_outputs': 9,
                   'verdict': args.verdict, 'inspector': 'root', 'all9 previously exposed': True})
        run = json.loads((generated / 'RUN.json').read_text(encoding='utf-8'))
        names = ['EXECUTED_SOURCE.py', 'FIXTURES.json', 'TRANSCRIPTS.json', 'RUN.json', 'INSPECTION.json']
        result = {'date': '2026-10-11', 'tier': 1, 'status': args.verdict, **run,
                  'manually_read_full_header_body_outputs': 9, 'key': KEY, 'coherent_passages': 0 if args.verdict == 'NOTHING' else 'candidate;requiresTier2',
                  'fixtures': inputs['fixtures'], 'generated_manifest': {'generated/' + n: pin(generated / n, 'generated/' + n) for n in names},
                  'regeneration': ['python -X utf8 scripts/tier1_hutton_gap.py --root . --out <fresh-output> --stage prepare',
                                   'Same arguments --stage run;then --stage read;actually inspect all9 outputs.',
                                   'Same arguments --stage finalize --verdict <honest-inspected-verdict>'], 'limits': inputs['limits']}
        write_json(out / 'RESULT.json', result)
        (out / 'KEY_TRIAL_ROWS.md').write_text('Status: completed Tier1 ' + args.verdict + ';one literal pair,all9 outputs read.\n\n| Family/rule | Literal key | Independent keys | Outputs read | Ordinary full/body checks | Result |\n| --- | --- | ---: | ---: | --- | --- |\n| Hutton1-style complete82 +canonical nonzero gap83;c0metadata/header15/bodycarry | LUMIKKI | 1 | 9 | ' + str(run['ordinary_full_checks']) + '/' + str(run['ordinary_body_checks']) + ' | ' + args.verdict + ' |\n', encoding='utf-8', newline='\n')
        print('Finalized', args.verdict, run)


if __name__ == '__main__':
    main()
