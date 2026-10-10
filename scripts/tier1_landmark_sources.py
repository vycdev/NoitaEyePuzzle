"""A37 bounded source preflight for an independently anchored Eye turtle path.

Two exact October source members only. Named game locations/units do not
authorize fitted Eye starts, rotations, scales or path-landmark searches.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import struct
import xml.etree.ElementTree as ET

ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WORK = Path(__file__).resolve().parents[1]
SCRIPT = 'scripts/tier1_landmark_sources.py'
OUTPUT = 'results/tier1_landmark_sources_20261010'
ROOT_FILES = ('notes/IDEAS.md', 'notes/LORE_CLUES.md', 'data/research-map.json',
              'scripts/tier1_game_codebooks.py',
              'results/tier1_game_codebooks_20261010/INPUTS.json',
              'results/tier1_game_codebooks_20261010/RESULT.json',
              'scripts/tier1_orb_coordinates.py',
              'results/tier1_orb_coordinates_20261010/RESULT.json')
OPTIONAL_A39_INPUTS = 'results/tier1_orb_coordinates_20261010/INPUTS.json'
BIOMES = 'data/biome/_biomes_all.xml'
ORB_PLAN = 'data/scripts/biomes/orbrooms/orb_plan.txt'
PAYLOADS = (BIOMES, ORB_PLAN)
INDEX_SHA = 'f65fbe0f7a4f11a236a9a2a7a232e1ef476c67431a26aa1d434fc5735af08cd4'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def receipt(path, b):
    return {'path': str(path), 'bytes': len(b), 'sha256': sha(b),
            'normalized_utf8_lf_sha256': sha(b.decode('utf8').replace('\r\n', '\n').replace('\r', '\n').encode('utf8'))}


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + '\n', encoding='utf8')


def index_locations(archive):
    total = archive.stat().st_size
    with archive.open('rb') as f:
        header = f.read(16)
        a, count, end, z = struct.unpack('<4I', header)
        assert (a, count, end, z, total) == (0, 12144, 654784, 0, 34614072)
        index = f.read(end - 16)
    assert sha(index) == INDEX_SHA
    cursor, selected = 0, {}
    for _ in range(count):
        offset, size, n = struct.unpack_from('<3I', index, cursor)
        cursor += 12
        name = index[cursor:cursor + n].decode('utf8'); cursor += n
        assert offset >= end and offset + size <= total
        if name in PAYLOADS:
            assert name not in selected
            selected[name] = {'name': name, 'offset': offset, 'bytes': size}
    assert cursor == len(index) and set(selected) == set(PAYLOADS)
    return selected, {'archive_bytes': total, 'entry_count': count,
                      'payload_start': end, 'index_without_header_sha256': sha(index),
                      'selection_scope': 'Exact two attested names only, no other filename search/inventory.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', required=True, choices=('prepare', 'inspect'))
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--output', type=Path, default=WORK / OUTPUT)
    args = parser.parse_args()
    allowlist_path = args.output / 'SOURCE_ALLOWLIST.json'
    if args.stage == 'prepare':
        files = {name: (args.root / name).read_bytes() for name in ROOT_FILES}
        prior_inputs = json.loads(files['results/tier1_game_codebooks_20261010/INPUTS.json'])
        prior_result = json.loads(files['results/tier1_game_codebooks_20261010/RESULT.json'])
        a39 = json.loads(files['results/tier1_orb_coordinates_20261010/RESULT.json'])
        assert a39['inputs']['asset'] == ORB_PLAN
        assert '| A37 |' in files['notes/IDEAS.md'].decode('utf8')
        archive = Path(prior_inputs['archive']['path'])
        selected, index = index_locations(archive)
        expected = {BIOMES: prior_inputs['source_assets'][BIOMES]['sha256'],
                    ORB_PLAN: a39['inputs']['asset_sha256']}
        assert expected == {BIOMES: '7e2496a1eee72010839415dc1a0f48070fea5a2941deab4b3e804965870741ee',
                            ORB_PLAN: 'bfc5c909e541600b186baee1347c7c5b22dc9574ba17d71449e067d8a8def5a7'}
        optional = args.root / OPTIONAL_A39_INPUTS
        optional_record = receipt(optional, optional.read_bytes()) if optional.exists() else {'path': str(optional), 'exists': False}
        allowlist = {
            'screen': 'A37', 'created_UTC': datetime.now(timezone.utc).isoformat(),
            'payload_access_at_creation': 'NONE. Archive header/index metadata only.',
            'archive': {'path': str(archive), 'expected_sha256_from_prior_pinned_receipts': prior_inputs['archive']['sha256'],
                        'whole_archive_hash_rechecked_this_screen': False, 'index_identity_verified': True},
            'index': index,
            'exact_payload_allowlist': [selected[name] | {'expected_sha256': expected[name]} for name in PAYLOADS],
            'path_correction': {'task_mentioned': 'data/scripts/orbs/orb_map.txt', 'receipt_attested': ORB_PLAN,
                                'authority': 'A39 RESULT.inputs.asset; parent explicitly confirmed actual source path before payload access.',
                                'invented_fallback_or_path_search': False},
            'root_files': [receipt(args.root / name, data) for name, data in files.items()],
            'A39_INPUTS': optional_record,
            'duplicate_check': {'ledger_lines': [line for line in files['notes/IDEAS.md'].decode('utf8').splitlines() if any('| ' + idea + ' |' in line for idea in ('S03', 'S04', 'S06', 'A37', 'A39'))],
                                'turtle_map_node': [n for n in json.loads(files['data/research-map.json'])['nodes'] if n.get('id') == 'turtle-path'],
                                'S04_scope': {'mapping_candidates': prior_result['S04']['mapping_candidates'], 'status': prior_result['S04']['status']},
                                'S06_scope': {'numeric_coordinate_candidates': prior_result['S06']['numeric_coordinate_candidates'],
                                              'tested_coordinate_records': prior_result['S06']['tested_coordinate_records'],
                                              'status': prior_result['S06']['status']},
                                'A39_scope': {'pair': a39['pair'], 'result': a39['result'], 'limits': a39['limits']},
                                'rerun_previous_menu': False},
        }
        write_json(allowlist_path, allowlist)
        print(json.dumps({'stage': 'prepare', 'allowlist_written_before_payload_access': str(allowlist_path),
                          'payload_names': list(PAYLOADS), 'A39_INPUTS': optional_record}, ensure_ascii=True))
        return
    allowlist_bytes = allowlist_path.read_bytes(); allowlist = json.loads(allowlist_bytes)
    assert [e['name'] for e in allowlist['exact_payload_allowlist']] == list(PAYLOADS)
    archive = Path(allowlist['archive']['path'])
    selected, index = index_locations(archive)
    assert index == allowlist['index']
    first_payload_UTC = datetime.now(timezone.utc).isoformat()
    sources = {}
    with archive.open('rb') as f:
        for record in allowlist['exact_payload_allowlist']:
            assert {k: record[k] for k in ('name', 'offset', 'bytes')} == selected[record['name']]
            f.seek(record['offset']); data = f.read(record['bytes'])
            assert len(data) == record['bytes'] and sha(data) == record['expected_sha256']
            sources[record['name']] = data
    xml = ET.fromstring(sources[BIOMES])
    elements = list(xml.iter())
    biome_records = [dict(e.attrib) for e in elements if e.tag == 'Biome']
    xml_comments = re.findall(r'<!--(.*?)-->', sources[BIOMES].decode('utf8'), flags=re.S)
    geometric_fields = [{ 'element': e.tag, 'attributes': {k: v for k, v in e.attrib.items()
                              if re.search(r'coordinate|position|offset|origin|scale|step|direction|(^|[._])(?:x|y)$', k, re.I)}}
                        for e in elements]
    geometric_fields = [e for e in geometric_fields if e['attributes']]
    orb_text = sources[ORB_PLAN].decode('utf-8-sig')
    numeric_pairs = [list(map(int, pair)) for pair in re.findall(r'^\s*(\d{4,6})\s*,\s*(\d{4,6})\s*$', orb_text, flags=re.M)]
    assert numeric_pairs == [[10479, 16048]]
    named_orb_sections = [{'orb': int(number), 'source_location_label': label}
                          for number, label in re.findall(r'^Orb(?:room)?\s+(\d+)\s+\(([^)]*)\)\s*:?\s*$', orb_text, flags=re.M)]
    assert [section['orb'] for section in named_orb_sections] == [7, 3, 0, 1, 4, 10, 8, 9, 6, 5, 2]
    keyword_lines = [{'line': j + 1, 'text': line} for j, line in enumerate(orb_text.splitlines())
                     if re.search(r'eye|silmä|turtle|anchor|scale|step|direction|coordinate|origin|start|north|south|east|west', line, re.I)]
    result = {
        'screen': 'A37', 'date': '2026-10-10', 'tier': 1, 'status': 'UNCLEAR',
        'hypothesis': 'A source-authored Eye orientation/start/step-scale rule anchors one shared turtle interpretation at named real game landmarks.',
        'source_allowlist_sha256': sha(allowlist_bytes),
        'source_allowlist_written_UTC': allowlist['created_UTC'], 'first_payload_read_in_this_pass_UTC': first_payload_UTC,
        'coverage': {'archive_index_entries': index['entry_count'], 'exact_payloads': 2,
                     'payload_bytes': sum(map(len, sources.values())), 'biome_declarations': len(biome_records),
                     'biome_unique_filenames': len({e['biome_filename'] for e in biome_records}),
                     'biome_XML_comments': len(xml_comments), 'orb_plan_lines': len(orb_text.splitlines()),
                     'orb_plan_named_sections': len(named_orb_sections),
                     'orb_plan_standalone_numeric_pairs': len(numeric_pairs)},
        'source_receipts': [receipt(name, data) for name, data in sources.items()],
        'biome_metadata': {'root': xml.tag, 'root_attributes': dict(xml.attrib),
                           'element_counts': dict(Counter(e.tag for e in elements)),
                           'biome_declarations': biome_records, 'geometric_fields': geometric_fields,
                           'comments': xml_comments,
                           'semantic_scope': 'Biome registrations and game terrain/display settings, not an Eye movement/start/scale rule.'},
        'orb_plan_metadata': {'numeric_pairs': numeric_pairs, 'named_sections_in_source_order': named_orb_sections,
                              'keyword_lines': keyword_lines,
                              'semantic_scope': 'Authored orb-room plan associates quotation/spell/location choices; standalone10479,16048 has no stated units or interpretation. Not verified world coordinates and not an Eye path anchor.',
                              'full_text_retained': False},
        'gate': {'source_authored_Eye_start_rules': 0, 'source_authored_Eye_orientation_rules': 0,
                 'source_authored_Eye_step_scale_rules': 0, 'complete_source_defined_transforms': 0,
                 'Eye_transforms': 0, 'null_replicates': 0, 'p': None},
        'duplicate_check': allowlist['duplicate_check'],
        'receipt_gap': allowlist['A39_INPUTS'],
        'limitations': [
            'Source preflight limited to two exact primary October members and named prior receipts; not a family/landmark/cipher exclusion.',
            'Named biome/world locations and numerical game units do not independently select an Eye message start, glyph orientation interpretation or turtle step scale. No anchor/rotation/scale/landmark fit was manufactured.',
            '10479,16048 is an unexplained authored numeric pair; its fixed direct field-reading test belongs to A39 and was not repeated or reinterpreted as coordinates here.',
            'Prior S03 absolute drawings and historical relative-command closure remain their own results. No paths, landmark hit counts or endpoint/shape nulls were computed.',
            'A39 INPUTS.json is absent; its RESULT embeds the exact source path/hash. This receipt gap authorized no other results access or fallback source search.',
            'Derived messages.json is permitted but unopened for this source preflight; no private fixture, blind/held-out or fresh-message claim.',
            'Whole WAK hash inherited from pinned prior receipt; index identity/size and two exact payload hashes verified without reading unallowlisted payloads. Referenced XML/Lua/quotations not followed.',
            'Semantic absence is a bounded manual assessment of inspectable source metadata/text, not a general automatic detector for every possible cipher instruction.',
        ],
    }
    inputs = {
        'screen': 'A37', 'date': '2026-10-10', 'owned_paths': [SCRIPT, OUTPUT + '/**'],
        'exact_read_allowlist': {'root_files': list(ROOT_FILES), 'optional_named_receipt': OPTIONAL_A39_INPUTS,
                                 'archive': str(archive), 'archive_metadata': 'Header/index exact-name lookup only.',
                                 'archive_payloads': list(PAYLOADS),
                                 'permitted_but_unopened_packet': 'data/derived/messages.json'},
        'root_files': allowlist['root_files'], 'A39_INPUTS': allowlist['A39_INPUTS'],
        'source_allowlist': receipt(allowlist_path, allowlist_bytes),
        'archive': allowlist['archive'], 'source_receipts': result['source_receipts'],
        'script': receipt(Path(__file__).resolve(), Path(__file__).read_bytes()),
        'dependencies': ['Python standard library only'], 'random_seed': None, 'null_replicates': 0,
        'generated_manifest': [],
        'regenerate': [f'python {SCRIPT} --stage prepare --root "{args.root}"',
                       f'python {SCRIPT} --stage inspect --root "{args.root}"'],
        'safeguards': 'No arbitrary anchor/scale fits, Eye transforms, previous screens rerun, game/source execution, external audit/posting, helper agents, freeze/review/map edits/private fixture/broad searches/run_all.py/commit.',
    }
    write_json(args.output / 'INPUTS.json', inputs)
    write_json(args.output / 'RESULT.json', result)
    print(json.dumps({'status': result['status'], 'coverage': result['coverage'], 'gate': result['gate'],
                      'biome_root': result['biome_metadata']['root_attributes'],
                      'biome_geometric_fields': geometric_fields, 'biome_comments': xml_comments,
                      'named_orb_sections': named_orb_sections}, ensure_ascii=True))


if __name__ == '__main__':
    main()
