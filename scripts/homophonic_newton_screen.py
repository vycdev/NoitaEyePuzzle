"""Local research screen of three separately pinned Newton MS 28 sections.

Fetch/extract your own permitted copy from https://newton.dlib.indiana.edu/text/ALCH00017/normalized.
Protected transcriptions are not bundled. Local example excerpts require separate
redistribution consideration; a public report may project counts/provenance only.
The cipher predicate and normalization functions are the unchanged prior screen.
"""
import argparse
import hashlib
import json
from pathlib import Path
import types

ROOT = Path(__file__).resolve().parents[1]
SCREEN = 'scripts/homophonic_source_screen.py'
SCREEN_SHA = '741d8fd10ddacc81ae6f2608509ceabafc81b8d7fc54c6c45adf1ae63aa55b74'
READER = 'scripts/first_eight_reader.py'
READER_SHA = '26e2fa0604f3888344a88c4b2fe9088459559e9fed321a94efcf927dcd0cc3f6'
MANIFEST = 'data/reference_texts/newton_ms28_manifest.json'
MANIFEST_SHA = 'cb242bc85187e4682f57fc6b75a5f9c83f5718ddcaefab12266411bc4cce4965'  # Source-only guard; bind after the fixed extraction exists.
SECTIONS = (
    ('ENGLISH_TABLET', 'data/reference_texts/newton_ms28_english_tablet.txt'),
    ('LATIN_TABLET', 'data/reference_texts/newton_ms28_latin_tablet.txt'),
    ('LATIN_COMMENTARIUM', 'data/reference_texts/newton_ms28_latin_commentarium.txt'),
)


def identity(path, blob):
    return {'path': str(path), 'sha256': hashlib.sha256(blob).hexdigest(), 'size_bytes': len(blob)}


def publish(path, value):
    blob = (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode('utf-8')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(blob)
    return identity(path, blob)


def load_owned(blob, path, name):
    module = types.ModuleType(name)
    module.__file__ = str(ROOT / path)
    exec(compile(blob, path, 'exec'), module.__dict__)
    return module


def cases_for(screen, section, text, bodies):
    cases = []
    for policy in screen.POLICIES:
        source = screen.normalize(text, policy)
        for name, body in bodies:
            for direction in ('forward', 'reverse'):
                cipher = body if direction == 'forward' else tuple(reversed(body))
                cases.append({'section': section, 'policy': policy, 'body': name,
                              'body_length': len(body), 'direction': direction,
                              'normalized_codepoints': len(source), **screen.scan(cipher, source)})
    return cases


def self_test(screen):
    toy = (('synthetic', (0, 1, 0)),)
    accent = cases_for(screen, 'ACCENT', '\u00e4x\u00e4', toy)
    assert len(accent) == 8 and all(c['full_survivors'] == 1 for c in accent)
    assert [c['examples'][0]['text'] for c in accent] == ['\u00c4X\u00c4'] * 4 + ['AXA'] * 4
    separate = cases_for(screen, 'LEFT', 'AB', toy) + cases_for(screen, 'RIGHT', 'A', toy)
    assert len(separate) == 16 and all(c['full_survivors'] == 0 for c in separate)
    assert all(c['full_survivors'] == 1 for c in cases_for(screen, 'JOINED_CONTROL_ONLY', 'ABA', toy))
    return {'status': 'SELF_TEST_PASS', 'synthetic_integration_controls': 2,
            'actual_input_or_reference_files_used': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--self-test', action='store_true')
    parser.add_argument('--started', type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    screen_blob = (ROOT / SCREEN).read_bytes()
    if identity(SCREEN, screen_blob)['sha256'] != SCREEN_SHA:
        raise ValueError('unchanged reviewed screen source required')
    if args.self_test:
        if args.started is not None or args.output is not None:
            parser.error('--self-test takes no output paths')
        print(json.dumps(self_test(load_owned(screen_blob, SCREEN, 'newton_synthetic_screen')), sort_keys=True))
        return
    if MANIFEST_SHA is None:
        raise ValueError('Newton reference extraction pins not yet bound')
    if args.started is None or args.output is None:
        parser.error('actual mode requires --started and --output')
    started, output = args.started.resolve(), args.output.resolve()
    if started == output or started.exists() or output.exists():
        raise FileExistsError('distinct fresh exclusive marker and result paths required')
    reader_blob = (ROOT / READER).read_bytes()
    manifest_blob = (ROOT / MANIFEST).read_bytes()
    if identity(READER, reader_blob)['sha256'] != READER_SHA or identity(MANIFEST, manifest_blob)['sha256'] != MANIFEST_SHA:
        raise ValueError('fixed reader and reference manifest required')
    manifest = json.loads(manifest_blob.decode('utf-8'))
    sections, texts = manifest['sections'], []
    if len(sections) != 3 or [(s['name'], s['path']) for s in sections] != list(SECTIONS):
        raise ValueError('exact ordered three separate source sections required')
    for section in sections:
        blob = (ROOT / section['path']).read_bytes()
        if identity(section['path'], blob)['sha256'] != section['sha256'] or len(blob) != section['size_bytes']:
            raise ValueError('fixed section bytes required')
        texts.append(blob.decode('utf-8', errors='strict'))
    authorities = {'script': identity(__file__, Path(__file__).read_bytes()),
                   'screen': identity(SCREEN, screen_blob), 'reader': identity(READER, reader_blob),
                   'corpus_manifest': identity(MANIFEST, manifest_blob), 'corpus': manifest}
    marker = publish(started, {'schema': 'homophonic-newton-screen-started-v1',
                              'authorities': authorities, 'raw_and_screening_follow_this_marker': True})
    screen = load_owned(screen_blob, SCREEN, 'fresh_newton_screen')
    reader = load_owned(reader_blob, READER, 'fresh_newton_first8_reader')
    raw_blob = (ROOT / screen.RAW).read_bytes()
    selected = reader.first_eight_edge_input(raw_blob)  # pins the opaque envelope, isolates before decoding
    cases = []
    for section, text in zip(sections, texts):
        cases.extend(cases_for(screen, section['name'], text, selected['body_rows']))
    assert len(cases) == 192
    scope = {k: v for k, v in screen.SCOPE.items() if k != 'source_intro_and_headings_inside_pg_envelope_retained'}
    scope.update({'source_sections_never_concatenated': True, 'pg_envelope_processing_used': False,
                  'example_excerpts_are_local_research_material': True, 'author_selected_source_established': False})
    result = publish(output, {'schema': 'homophonic-newton-screen-result-v1', 'status': 'COMPLETED_SOURCE_SCREEN',
                             'authorities': authorities, 'started': marker, 'input': identity(screen.RAW, raw_blob),
                             'input_receipt': selected['input_receipt'], 'policies': list(screen.POLICIES),
                             'unicode_version': screen.unicodedata.unidata_version, 'python_version': screen.sys.version,
                             'scope': scope, 'case_count': len(cases), 'cases': cases,
                             'exclusion_scope': 'only the exact section/policy/direction/body stationary one-way model',
                             'survivors_are_discovery_leads_not_verified_plaintexts': True})
    print(json.dumps({'status': 'COMPLETED_SOURCE_SCREEN', 'result': result}, sort_keys=True))


if __name__ == '__main__':
    main()
