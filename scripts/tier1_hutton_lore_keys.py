"""Seven literal lore keys under the unchanged pinned Hutton gap rule."""
import argparse
import ast
import json
import unicodedata
from hashlib import sha256
from pathlib import Path
from string import ascii_letters, ascii_uppercase, digits

SOURCE = 'scripts/tier1_hutton_gap.py'
SOURCE_SHA = 'e25a8f4120c8ef7ba3f6c9a260dd4f7e7b63fcb36e8bb5d8a1ff14d35fb7e63e'
KEYS = 'results/tier1_keyword_autokey_20261010/generated/KEYS.json'
KEYS_SHA = '40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
OLD = 'results/tier1_hutton_gap_20261011/'
EYE = 'data/derived/messages.json'
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
NAMES = ['initial', 'clone', 'encode_from', 'encode', 'decode', 'classic']
P = ''.join(sorted(set(' ' + ascii_letters + digits + '\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6' + '.,:;!?\'-"()/=')))
INVALID, UNKNOWN = '\ufffd', '\u25a1'
FRAME = 'c0 metadata;header c1..c15;body c16 with carried state'


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=True, indent=2) + '\n', encoding='utf-8', newline='\n')


def pin(path, relative):
    b = path.read_bytes()
    return {'path': relative, 'bytes': len(b), 'sha256': sha256(b).hexdigest()}


def period(values):
    for n in range(1, len(values) + 1):
        if len(values) % n == 0 and values == values[:n] * (len(values) // n):
            return values[:n]
    raise AssertionError('Nonempty shifts required')


def config(key):
    shifts = [1 + P.index(ch) for ch in key]
    value = {'initial_alphabet': ''.join(dict.fromkeys(key + P)),
             'effective_shift_period': period(shifts), 'canonical_gap_inventory': P, 'framing': FRAME}
    blob = json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(',', ':')).encode()
    return value, sha256(blob).hexdigest()


def load_functions(root):
    source = root / SOURCE
    b = source.read_bytes()
    assert sha256(b).hexdigest() == SOURCE_SHA
    tree = ast.parse(b.decode('utf-8-sig'))
    functions = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in NAMES]
    assert [n.name for n in functions] == NAMES
    denied = {'open', 'exec', 'eval', '__import__', 'read_bytes', 'read_text', 'write_bytes', 'write_text'}
    assert not any(isinstance(n, ast.Name) and n.id in denied for f in functions for n in ast.walk(f))
    assert not any(isinstance(n, ast.Attribute) and n.attr in denied for f in functions for n in ast.walk(f))
    module = ast.Module(body=functions, type_ignores=[])
    extracted = (ast.unparse(module) + '\n').encode('utf-8')
    return compile(ast.fix_missing_locations(module), SOURCE, 'exec'), extracted


def namespace(code, key):
    ns = {'P': P, 'KEY': key, 'SHIFTS': [1 + P.index(ch) for ch in key],
          'INVALID': INVALID, 'UNKNOWN': UNKNOWN, 'ascii_uppercase': ascii_uppercase}
    exec(code, ns)
    return ns


def candidates(root):
    path = root / KEYS
    assert sha256(path.read_bytes()).hexdigest() == KEYS_SHA
    first = read_json(path)['keys'][:8]
    assert [x['id'] for x in first] == ['K%04d' % n for n in range(1, 9)]
    rows = []
    seen = {}
    for x in first:
        key = unicodedata.normalize('NFC', x['literal']).upper()
        assert key == x['normalized'] and key and all(ch in P for ch in key)
        cfg, digest = config(key)
        overlap = seen.get(digest)
        if not overlap:
            seen[digest] = x['id']
        rows.append({'key_id': x['id'], 'literal': x['literal'], 'key': key,
                     'origins': x['origins'], 'configuration': cfg, 'tuple_sha256': digest,
                     'prior_exact_overlap': x['id'] == 'K0001', 'alias_of': overlap})
    old_inputs = read_json(root / (OLD + 'INPUTS.json'))
    old_result = read_json(root / (OLD + 'RESULT.json'))
    assert old_inputs['key'] == first[0]['normalized'] == 'LUMIKKI'
    assert old_inputs['inventory'] == P and old_inputs['framing'] == FRAME
    assert old_inputs['shifts'] == [1 + P.index(ch) for ch in first[0]['normalized']]
    assert old_result['status'] == 'NOTHING' and old_result['outputs'] == 9
    assert old_result['manually_read_full_header_body_outputs'] == 9
    assert len({x['tuple_sha256'] for x in rows}) == 8
    return rows


def fixtures(code, rows):
    assert len(P) == len(set(P)) == 82
    classic = namespace(code, 'LUMIKKI')['classic']
    assert classic('HELLOWORLD', 'OPEN', 'SESAME', version=2) == 'QIJRXCVLTX'
    assert classic('QIJRXCVLTX', 'OPEN', 'SESAME', version=2, decrypt=True) == 'HELLOWORLD'
    a, b = 'FORHUMANBEINGSBEINGC', 'WQQOZAYKTCUJACPCSZZJ'
    assert classic(a, 'MINOX', 'QUARK') == b
    assert classic(b, 'MINOX', 'QUARK', decrypt=True) == a
    controls = []
    texts = ['', 'bH', 'HEADER SAMPLE  ' + 'NOITA EYES ARE STILL UNSOLVED.',
             'OTSIKKO TEKSTI ' + 'V\u00e4in\u00e4m\u00f6inen n\u00e4kee silm\u00e4t.']
    for row in rows:
        ns = namespace(code, row['key'])
        encode, decode = ns['encode'], ns['decode']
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
                assert wire == [(c + iv) % 83 for c in encode(text, 0)]
                translations += 1
        aba = decode([0, 1, 0])['full']
        assert len(aba) == 2 and encode(aba, 0) == [0, 1, 0]
        d = decode([0, 0, 1, 2])
        assert d['full'] == INVALID + UNKNOWN * 2 and not d['ordinary_full_check']
        tape = encode('HEADER SAMPLE  BODY', 0)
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
        controls.append({'key_id': row['key_id'], 'full_roundtrips': full, 'body_roundtrips': body,
                         'outer_translations': translations, 'ABA_text': aba, 'halt_checks': 2,
                         'invalid_wire_checks': 4})
    return {'status': 'PASS', 'before_Eye_access': True, 'published_classic_checks': 4,
            'supplied_key_controls': controls, 'unknown_key_recovery_claim': False}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root', type=Path, default=Path.cwd())
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--stage', choices=['prepare', 'run', 'read', 'mark', 'finalize'], required=True)
    ap.add_argument('--key-id')
    ap.add_argument('--verdict', choices=['NOTHING', 'SIGNAL'])
    args = ap.parse_args()
    out, root = args.out, args.root
    gen = out / 'generated'
    source = Path(__file__).resolve()
    code, extracted = load_functions(root)
    rows = candidates(root)
    new_rows = [x for x in rows if not x['prior_exact_overlap'] and not x['alias_of']]
    if args.stage == 'prepare':
        if out.exists():
            raise ValueError('Fresh directory required')
        controls = fixtures(code, rows)
        gen.mkdir(parents=True)
        (gen / 'EXECUTED_SOURCE.py').write_bytes(source.read_bytes())
        (gen / 'PINNED_FUNCTIONS.py').write_bytes(extracted)
        write_json(gen / 'FIXTURES.json', controls)
        write_json(out / 'INPUTS.json', {'date': '2026-10-11', 'tier': 1,
            'status': 'Prepared;0 new Eye executions', 'family': 'HUTTON1_COMPLETE82_CANONICAL_GAP83',
            'new_literal_keys': 7, 'settings': 1, 'independent_keys': 1, 'candidates': rows,
            'hypothesis': 'A remaining named lore starter decrypts sustained coherent FI/EN under the unchanged moving-alphabet rule.',
            'falsifier': 'No sustained coherent passage across the63 outputs rejects these seven literal pairs only.',
            'execution_source': pin(source, 'scripts/tier1_hutton_lore_keys.py'),
            'pinned_rule_source': pin(root / SOURCE, SOURCE), 'selected_function_names': NAMES,
            'selected_AST_sha256': sha256(extracted).hexdigest(), 'key_packet': pin(root / KEYS, KEYS),
            'prior_inputs': pin(root / (OLD + 'INPUTS.json'), OLD + 'INPUTS.json'),
            'prior_result': pin(root / (OLD + 'RESULT.json'), OLD + 'RESULT.json'),
            'expected_Eye_sha256': EYE_SHA, 'framing': FRAME, 'fixtures': controls,
            'allowlist': [SOURCE, KEYS, OLD + 'INPUTS.json', OLD + 'RESULT.json', EYE,
                          'scripts/tier1_hutton_lore_keys.py', 'this output directory'],
            'limits': ['Invented82/83 adaptation; no Noita authorship/source evidence.',
                       'Printability/exact reencryption are expected, not SIGNAL.',
                       'Conditional isomorph needs common inner state/phase/actions.',
                       'No mod101/flatness/holdout/fitting/null/family exclusion claim.']})
        print('Prepared; fixtures PASS; seven new keys, one prior exact overlap,0 Eye executions')
        return
    inp = read_json(out / 'INPUTS.json')
    assert source.read_bytes() == (gen / 'EXECUTED_SOURCE.py').read_bytes()
    assert sha256(source.read_bytes()).hexdigest() == inp['execution_source']['sha256']
    assert extracted == (gen / 'PINNED_FUNCTIONS.py').read_bytes()
    assert rows == inp['candidates']
    if args.stage == 'run':
        if (gen / 'TRANSCRIPTS.json').exists():
            raise ValueError('One execution only')
        assert fixtures(code, rows) == inp['fixtures']
        eye = root / EYE
        blob = eye.read_bytes()
        assert sha256(blob).hexdigest() == EYE_SHA
        messages = json.loads(blob)['messages']
        records = []
        for row in new_rows:
            decode = namespace(code, row['key'])['decode']
            for name, message in messages.items():
                records.append({'key_id': row['key_id'], 'key': row['key'], 'message': name,
                                'metadata': message['values'][0], **decode(message['values'])})
        assert len(records) == 63
        write_json(gen / 'TRANSCRIPTS.json', records)
        write_json(gen / 'RUN.json', {'new_literal_pairs': 7, 'new_settings': 0,
            'total_recipe_settings': 1, 'prior_exact_overlap_skipped': 1, 'outputs': 63,
            'full_slots': sum(len(x['full']) for x in records), 'body_slots': sum(len(x['body']) for x in records),
            'INVALID_slots': sum(x['full'].count(INVALID) for x in records),
            'STATE_UNKNOWN_slots': sum(x['full'].count(UNKNOWN) for x in records),
            'ordinary_full_checks': sum(x['ordinary_full_check'] for x in records),
            'ordinary_body_checks': sum(x['ordinary_body_check'] for x in records), 'Eye_input': pin(eye, EYE)})
        print('Executed seven new literal pairs/63 outputs; inspection pending')
    elif args.stage in ['read', 'mark']:
        assert args.key_id in [x['key_id'] for x in new_rows]
        records = [x for x in read_json(gen / 'TRANSCRIPTS.json') if x['key_id'] == args.key_id]
        assert len(records) == 9
        if args.stage == 'read':
            for x in records:
                print(x['key_id'], x['key'], x['message'], 'metadata', x['metadata'])
                for field in ['full', 'header15', 'body']:
                    print(field.upper(), json.dumps(x[field], ensure_ascii=False))
        else:
            assert args.verdict is not None
            marks = read_json(gen / 'INSPECTION.json') if (gen / 'INSPECTION.json').exists() else []
            assert args.key_id not in [x['key_id'] for x in marks]
            marks.append({'key_id': args.key_id, 'outputs_actually_read': 9,
                          'fields_read': ['full', 'header15', 'body'], 'inspector': 'root',
                          'status': args.verdict, 'coherent_passages': 0 if args.verdict == 'NOTHING' else 'Tier2 candidate'})
            write_json(gen / 'INSPECTION.json', marks)
            print('Recorded inspected verdict', args.key_id, args.verdict)
    else:
        marks = read_json(gen / 'INSPECTION.json')
        assert sorted(x['key_id'] for x in marks) == sorted(x['key_id'] for x in new_rows)
        run = read_json(gen / 'RUN.json')
        status = 'SIGNAL' if any(x['status'] == 'SIGNAL' for x in marks) else 'NOTHING'
        names = ['EXECUTED_SOURCE.py', 'PINNED_FUNCTIONS.py', 'FIXTURES.json', 'TRANSCRIPTS.json', 'RUN.json', 'INSPECTION.json']
        write_json(out / 'RESULT.json', {'date': '2026-10-11', 'tier': 1, 'status': status, **run,
            'manually_read_full_header_body_outputs': 63, 'coherent_passages': 0 if status == 'NOTHING' else 'Tier2 candidate',
            'key_verdicts': marks, 'configuration_dedup': 'Initial mixed alphabet + minimal shift period + canonical gap inventory + fixed framing; eight distinct tuples, K0001 exact prior skipped.',
            'generated_manifest': {'generated/' + n: pin(gen / n, 'generated/' + n) for n in names},
            'regeneration': ['python -X utf8 scripts/tier1_hutton_lore_keys.py --root . --out <fresh> --stage prepare',
                'Same arguments --stage run; then --stage read --key-id K0002 through K0008; actually read all9 outputs per key.',
                'After each key: --stage mark --key-id <id> --verdict <honest verdict>; then --stage finalize.'], 'limits': inp['limits']})
        lines = ['Status: completed Tier1 ' + status + '; seven new literal pairs/63 outputs actually read.', '',
                 '| Family/rule | Literal key | Independent keys | Outputs read | Full/body checks | Result |',
                 '| --- | --- | ---: | ---: | --- | --- |']
        records = read_json(gen / 'TRANSCRIPTS.json')
        for row in new_rows:
            rr = [x for x in records if x['key_id'] == row['key_id']]
            mark = next(x for x in marks if x['key_id'] == row['key_id'])
            lines.append('| Hutton1 complete82/canonicalgap83;c0metadata/header15/carry | ' + row['literal'] +
                         ' (' + row['key_id'] + ') | 1 | 9 | ' + str(sum(x['ordinary_full_check'] for x in rr)) +
                         '/' + str(sum(x['ordinary_body_check'] for x in rr)) + ' | ' + mark['status'] + ' |')
        lines += ['', 'K0001 LUMIKKI: exact previously executed/read tuple, skipped;0 new executions. No aliases among the eight constructions.']
        (out / 'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
        print('Finalized', status, run)


if __name__ == '__main__':
    main()
