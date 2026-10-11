"""One supplied LUMIKKI Hutton2-style first-tile feedback trial."""
import argparse
import ast
import json
from hashlib import sha256
from pathlib import Path
from string import ascii_letters, ascii_uppercase, digits

BASE = 'scripts/tier1_hutton_gap.py'
BASE_SHA = 'e25a8f4120c8ef7ba3f6c9a260dd4f7e7b63fcb36e8bb5d8a1ff14d35fb7e63e'
EYE = 'data/derived/messages.json'
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
P = ''.join(sorted(set(' ' + ascii_letters + digits + '\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6' + '.,:;!?\'-"()/=')))
KEY = 'LUMIKKI'
SHIFTS = [1 + P.index(ch) for ch in KEY]
INVALID, UNKNOWN = '\ufffd', '\u25a1'
NAMES = ['initial', 'clone', 'encode_from', 'encode', 'decode', 'classic']


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=True, indent=2) + '\n', encoding='utf-8', newline='\n')


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def pin(path, relative):
    b = path.read_bytes()
    return {'path': relative, 'bytes': len(b), 'sha256': sha256(b).hexdigest()}


def adapted_functions(root):
    b = (root / BASE).read_bytes()
    assert sha256(b).hexdigest() == BASE_SHA
    tree = ast.parse(b.decode('utf-8-sig'))
    funcs = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in NAMES]
    assert [n.name for n in funcs] == NAMES
    changed = []

    class Feedback(ast.NodeTransformer):
        def visit_Subscript(self, node):
            if isinstance(node.value, ast.Name) and node.value.id == 'SHIFTS':
                assert ast.unparse(node) == "SHIFTS[state['phase'] % len(KEY)]"
                changed.append(node.lineno)
                term = ast.parse("1 + P.index(state['A'][0])", mode='eval').body
                return ast.copy_location(ast.BinOp(left=node, op=ast.Add(), right=term), node)
            return self.generic_visit(node)

    module = ast.Module(body=funcs, type_ignores=[])
    Feedback().visit(module)
    assert changed == [40, 75]
    denied = {'open', 'eval', 'exec', '__import__', 'read_bytes', 'read_text', 'write_bytes', 'write_text'}
    assert not any(isinstance(n, ast.Name) and n.id in denied for n in ast.walk(module))
    assert not any(isinstance(n, ast.Attribute) and n.attr in denied for n in ast.walk(module))
    module = ast.fix_missing_locations(module)
    snapshot = (ast.unparse(module) + '\n').encode('utf-8')
    ns = {'P': P, 'KEY': KEY, 'SHIFTS': SHIFTS, 'INVALID': INVALID,
          'UNKNOWN': UNKNOWN, 'ascii_uppercase': ascii_uppercase}
    exec(compile(module, BASE + ':Hutton2-feedback', 'exec'), ns)
    return ns, snapshot, changed


def fixtures(ns):
    assert len(P) == len(set(P)) == 82 and SHIFTS == [36, 45, 37, 33, 35, 35, 33]
    classic, encode, decode = ns['classic'], ns['encode'], ns['decode']
    assert classic('HELLOWORLD', 'OPEN', 'SESAME', version=2) == 'QIJRXCVLTX'
    assert classic('QIJRXCVLTX', 'OPEN', 'SESAME', version=2, decrypt=True) == 'HELLOWORLD'
    assert classic('FORHUMANBEINGSBEINGC', 'MINOX', 'QUARK') == 'WQQOZAYKTCUJACPCSZZJ'
    assert classic('WQQOZAYKTCUJACPCSZZJ', 'MINOX', 'QUARK', decrypt=True) == 'FORHUMANBEINGSBEINGC'
    # Hand-derived witnesses for the82/83 adaptation, not Eye-derived vectors.
    assert encode('0L', 0) == [0, 1, 0]
    assert decode([0, 1, 0])['full'] == '0L'
    assert encode('LL', 0) == [0, 73, 12]
    assert decode([0, 73, 12])['full'] == 'LL'
    wire, state = ns['encode_from']('L', ns['initial'](0))
    assert wire == [73] and state['A'][0] == 'w' and state['phase'] == 1
    assert (SHIFTS[1] + 1 + P.index(state['A'][0])) % 82 == 36
    texts = ['', '0L', 'HEADER SAMPLE  ' + 'NOITA EYES ARE STILL UNSOLVED.',
             'OTSIKKO TEKSTI ' + 'V\u00e4in\u00e4m\u00f6inen n\u00e4kee silm\u00e4t.']
    full = body = translations = 0
    for iv in range(83):
        for text in texts:
            tape = encode(text, iv)
            d = decode(tape)
            assert d['full'] == text and d['ordinary_full_check']
            assert all(x != y for x, y in zip(tape, tape[1:]))
            full += 1
            if len(text) >= 15:
                assert d['ordinary_body_check']
                body += 1
            assert tape == [(c + iv) % 83 for c in encode(text, 0)]
            translations += 1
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
            raise AssertionError('Bad wire accepted')
    return {'status': 'PASS', 'before_Eye_access': True, 'published_classic_checks': 4,
            'supplied_key_full_roundtrips': full, 'carried_body_roundtrips': body,
            'outer_translations': translations, 'ABA': {'plaintext': '0L', 'wire': [0, 1, 0]},
            'first_tile_feedback_vector': {'plaintext': 'LL', 'wire': [0, 73, 12],
                                          'first_tile_after_first_character': 'w', 'second_shift_mod82': 36},
            'halt_controls': 2, 'invalid_input_controls': 4, 'unknown_key_recovery_claim': False}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root', type=Path, default=Path.cwd())
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--stage', choices=['prepare', 'run', 'read', 'finalize'], required=True)
    ap.add_argument('--verdict', choices=['NOTHING', 'SIGNAL'])
    args = ap.parse_args()
    out, root = args.out, args.root
    gen = out / 'generated'
    source = Path(__file__).resolve()
    ns, snapshot, sites = adapted_functions(root)
    if args.stage == 'prepare':
        if out.exists():
            raise ValueError('Fresh output directory required')
        controls = fixtures(ns)
        gen.mkdir(parents=True)
        (gen / 'EXECUTED_SOURCE.py').write_bytes(source.read_bytes())
        (gen / 'ADAPTED_FUNCTIONS.py').write_bytes(snapshot)
        write_json(gen / 'FIXTURES.json', controls)
        write_json(out / 'INPUTS.json', {'date': '2026-10-11', 'tier': 1, 'status': 'Prepared;0 Eye executions',
            'family': 'HUTTON2_COMPLETE82_CANONICAL_GAP83', 'literal_key': KEY, 'independent_keys': 1, 'settings': 1,
            'hypothesis': 'LUMIKKI with current-first-tile feedback decrypts sustained coherent FI/EN.',
            'expected': 'Coherent text and exact ordinary full/body re-encryption under the same rule across all9 messages.',
            'method': 'Hutton1 pinned pure functions, with 1+index_P(A[0]) added to both shift expressions before substitution/swap; one LUMIKKI word derives initial mixed alphabet and periodic shifts.',
            'shift': '(S[t mod7]+1+index_P(A[0])) mod82;pre-swap', 'inventory': P, 'shifts': SHIFTS,
            'framing': 'c0 metadata;header c1..c15;body c16 carried;reset once per message',
            'execution_source': pin(source, 'scripts/tier1_hutton2_gap.py'), 'base_source': pin(root / BASE, BASE),
            'selected_function_names': NAMES, 'adapted_shift_source_lines': sites,
            'adapted_AST_sha256': sha256(snapshot).hexdigest(), 'fixtures': controls, 'expected_Eye_sha256': EYE_SHA,
            'sources': ['https://raw.githubusercontent.com/GirkovArpa/hutton/master/hutton.js'],
            'source_read_date': '2026-10-11;read as text,not executed',
            'allowlist': [BASE, 'scripts/tier1_hutton2_gap.py', EYE, 'this output directory'],
            'limits': ['Invented82/83 adaptation and single-word roles;no Noita authoring claim.',
                       'Common inner state/phase/plaintext gives outer translation;actual plaintext equality unassumed.',
                       'Printability/reencryption expected,not SIGNAL. No mod101/flatness/holdout/fitting/family exclusion.']})
        print('Prepared;fixturesPASS;one new literal pair;0 Eye executions')
        return
    inp = read_json(out / 'INPUTS.json')
    assert source.read_bytes() == (gen / 'EXECUTED_SOURCE.py').read_bytes()
    assert sha256(source.read_bytes()).hexdigest() == inp['execution_source']['sha256']
    assert snapshot == (gen / 'ADAPTED_FUNCTIONS.py').read_bytes()
    if args.stage == 'run':
        if (gen / 'TRANSCRIPTS.json').exists():
            raise ValueError('One execution only')
        assert fixtures(ns) == inp['fixtures']
        eye = root / EYE
        blob = eye.read_bytes()
        assert sha256(blob).hexdigest() == EYE_SHA
        messages = json.loads(blob)['messages']
        records = [{'message': name, 'metadata': m['values'][0], **ns['decode'](m['values'])}
                   for name, m in messages.items()]
        assert len(records) == 9
        write_json(gen / 'TRANSCRIPTS.json', records)
        write_json(gen / 'RUN.json', {'new_literal_pairs': 1, 'new_variant_settings': 1, 'outputs': 9,
            'full_slots': sum(len(x['full']) for x in records), 'body_slots': sum(len(x['body']) for x in records),
            'INVALID_slots': sum(x['full'].count(INVALID) for x in records),
            'STATE_UNKNOWN_slots': sum(x['full'].count(UNKNOWN) for x in records),
            'ordinary_full_checks': sum(x['ordinary_full_check'] for x in records),
            'ordinary_body_checks': sum(x['ordinary_body_check'] for x in records), 'Eye_input': pin(eye, EYE)})
        print('Ran one literal pair/nine outputs;inspection pending')
    elif args.stage == 'read':
        for x in read_json(gen / 'TRANSCRIPTS.json'):
            print(x['message'], 'metadata', x['metadata'])
            for field in ['full', 'header15', 'body']:
                print(field.upper(), json.dumps(x[field], ensure_ascii=False))
    else:
        assert args.verdict is not None
        run = read_json(gen / 'RUN.json')
        write_json(gen / 'INSPECTION.json', {'date': '2026-10-11', 'inspector': 'root',
            'actually_read_full_header15_carried_body_outputs': 9, 'status': args.verdict,
            'all9_previously_exposed': True})
        names = ['EXECUTED_SOURCE.py', 'ADAPTED_FUNCTIONS.py', 'FIXTURES.json', 'TRANSCRIPTS.json', 'RUN.json', 'INSPECTION.json']
        write_json(out / 'RESULT.json', {'date': '2026-10-11', 'tier': 1, 'status': args.verdict, **run,
            'manually_read_full_header_body_outputs': 9, 'literal_key': KEY,
            'coherent_passages': 0 if args.verdict == 'NOTHING' else 'Tier2 candidate',
            'fixtures': inp['fixtures'], 'generated_manifest': {'generated/' + n: pin(gen / n, 'generated/' + n) for n in names},
            'regeneration': ['python -X utf8 scripts/tier1_hutton2_gap.py --root . --out <fresh> --stage prepare',
                'Same arguments --stage run;then --stage read;actually inspect all9 outputs.',
                'Same arguments --stage finalize --verdict <honest inspected verdict>'], 'limits': inp['limits']})
        lines = ['Status: completed Tier1 ' + args.verdict + ';one literal pair/all9 outputs actually read.', '',
                 '| Hypothesis / literal key | Expected | Test / result |', '| --- | --- | --- |',
                 '| Hutton2-style first-tile feedback;LUMIKKI;1 word | Coherent FI/EN and ordinary re-encryption. | ' +
                 args.verdict + ':9 FULL/header15/BODY outputs read;' + str(run['ordinary_full_checks']) +
                 ' full/' + str(run['ordinary_body_checks']) + ' body checks;1,027 full/892 body slots. |']
        (out / 'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
        print('Finalized', args.verdict, run)


if __name__ == '__main__':
    main()
