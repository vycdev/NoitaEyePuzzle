"""A38 bounded Noita rune-codebook source preflight; no glyph fitting.

Prepare exact payload allowlist from the permitted WAK index metadata first,
then inspect only named XML/PNG sources. No game/source code is executed.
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
import zlib

ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WORK = Path(__file__).resolve().parents[1]
SCRIPT = 'scripts/tier1_rune_codebook.py'
OUTPUT = 'results/tier1_rune_codebook_20261010'
WAK_REL = 'results/historical_first_release_v1/generated/payload-2326595580679356504/data/data.wak'
WAK_EXPECTED_SHA = '4afafaa1598444488132e9fe80b76ba6ec999496728fef454404e11b6fed3a4f'
INDEX_EXPECTED_SHA = 'f65fbe0f7a4f11a236a9a2a7a232e1ef476c67431a26aa1d434fc5735af08cd4'
ROOT_FILES = ('notes/IDEAS.md', 'data/research-map.json', 'notes/LORE_CLUES.md')
RUNE_XML = (
    'data/buildings_gfx/runes.xml', 'data/entities/buildings/runes.xml',
    'data/entities/items/pickup/runestones/runestone_disc.xml',
    'data/entities/items/pickup/runestones/runestone_fireball.xml',
    'data/entities/items/pickup/runestones/runestone_laser.xml',
    'data/entities/items/pickup/runestones/runestone_lava.xml',
    'data/entities/items/pickup/runestones/runestone_null.xml',
    'data/entities/items/pickup/runestones/runestone_slow.xml',
    'data/entities/misc/runestone_lava.xml',
    'data/entities/particles/runestone_null.xml',
)
ORB_NAMES = ('07_01', '07_03', '05_02', '09_02', '10_01', '10_02')
ORB_XML = tuple('data/particles/image_emitters/orbrooms/' + name + '.xml' for name in ORB_NAMES)
PNG_FILES = ('data/buildings_gfx/runes.png',) + tuple('data/particles/image_emitters/orbrooms/' + name + '.png' for name in ORB_NAMES)
PAYLOADS = RUNE_XML + ORB_XML + PNG_FILES
REFERENCE = {
    'url': 'https://noita.wiki.gg/wiki/Runes', 'title': 'Runes / Game Lore, community wiki',
    'accessed_UTC_date': '2026-10-10',
    'access': 'Direct page fetch failed; exact-page search returned cached sections Creation Lore and Miscellaneous Glyphs. Root LORE_CLUES already links this source and labels its status.',
    'classification': 'Creation orb glyphs are community-deciphered Finnish; common altar/platform/tablet/book glyphs are a separate design deciphered as English.',
    'status': 'Community interpretation; not a developer statement, authored83-entry Eye table or combination selector.',
    'limits': 'No community glyph images, keys or translated text were used as an experimental codebook; no extra community/source audit.',
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def receipt(path, b, text=True):
    out = {'path': str(path), 'bytes': len(b), 'sha256': sha(b)}
    if text:
        out['normalized_utf8_lf_sha256'] = sha(b.decode('utf8').replace('\r\n', '\n').replace('\r', '\n').encode('utf8'))
    return out


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n', encoding='utf8')


def wak_index(path):
    total = path.stat().st_size
    with path.open('rb') as f:
        header = f.read(16)
        first, count, payload_start, last = struct.unpack('<4I', header)
        assert (first, last, count, payload_start, total) == (0, 0, 12144, 654784, 34614072)
        data = f.read(payload_start - 16)
    assert len(data) == payload_start - 16 and sha(data) == INDEX_EXPECTED_SHA
    entries, position = {}, 0
    for _ in range(count):
        offset, size, n = struct.unpack_from('<3I', data, position)
        position += 12
        name = data[position:position + n].decode('utf8')
        position += n
        assert name not in entries and payload_start <= offset <= offset + size <= total
        entries[name] = {'name': name, 'offset': offset, 'bytes': size}
    assert position == len(data)
    selected = [entry for name, entry in entries.items()
                if name.startswith('data/fonts/') or 'rune' in name.rsplit('/', 1)[-1].lower()]
    return entries, {'entries': count, 'payload_start': payload_start, 'bytes': total,
                     'header16_sha256': sha(header), 'index_without_header_sha256': sha(data),
                     'font_prefix': 'data/fonts/',
                     'font_prefix_entries': sum(name.startswith('data/fonts/') for name in entries),
                     'rune_filename_entries': sum('rune' in name.rsplit('/', 1)[-1].lower() for name in entries),
                     'permitted_name_inventory': selected}


def png_metadata(data):
    assert data[:8] == b'\x89PNG\r\n\x1a\n'
    position, chunks, dimensions, text_chunks = 8, [], None, []
    while position < len(data):
        n = struct.unpack_from('>I', data, position)[0]
        kind = data[position + 4:position + 8]
        body = data[position + 8:position + 8 + n]
        assert len(body) == n
        crc = struct.unpack_from('>I', data, position + 8 + n)[0]
        assert zlib.crc32(kind + body) & 0xffffffff == crc
        chunks.append({'type': kind.decode('ascii'), 'bytes': n})
        if kind == b'IHDR':
            w, h, depth, colour, compression, filtering, interlace = struct.unpack('>IIBBBBB', body)
            dimensions = {'width': w, 'height': h, 'bit_depth': depth, 'colour_type': colour,
                          'compression': compression, 'filter_method': filtering, 'interlace': interlace}
        if kind in (b'tEXt', b'iTXt', b'zTXt'):
            text_chunks.append({'type': kind.decode('ascii'), 'bytes': n, 'sha256': sha(body)})
        position += n + 12
        if kind == b'IEND':
            break
    assert dimensions is not None and position == len(data)
    return {'dimensions': dimensions, 'chunks': chunks, 'text_chunks': text_chunks,
            'literal_letter_table': None,
            'limits': 'No bitmap segmentation, nearest-font fitting, glyph order or letter identity inferred from pixels.'}


def xml_metadata(data):
    root = ET.fromstring(data)
    elements = list(root.iter())
    attributes = [{'element': e.tag, 'attributes': dict(e.attrib)} for e in elements if e.attrib]
    text_nodes = [{'element': e.tag, 'text': e.text.strip()}
                  for e in elements if e.text and e.text.strip()]
    # This is an inspectable metadata receipt, not an automatic semantic proof.
    return {'root': root.tag, 'element_counts': dict(Counter(e.tag for e in elements)),
            'attributes': attributes, 'text_nodes': text_nodes,
            'comments': re.findall(r'<!--(.*?)-->', data.decode('utf8'), flags=re.S),
            'interpretation_kind': 'Inspectable source metadata; table/selector absence is a bounded manual semantic assessment, not a general parser proof.',
            'literal_letter_table': None, 'combination_selector': None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', choices=('prepare', 'inspect'), required=True)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--output', type=Path, default=WORK / OUTPUT)
    args = parser.parse_args()
    archive = args.root / WAK_REL
    entries, index = wak_index(archive)
    allowlist_path = args.output / 'SOURCE_ALLOWLIST.json'
    if args.stage == 'prepare':
        root_files = {name: (args.root / name).read_bytes() for name in ROOT_FILES}
        assert '| A38 |' in root_files['notes/IDEAS.md'].decode('utf8')
        assert len(set(PAYLOADS)) == 23 and all(name in entries for name in PAYLOADS)
        # Exact member names are durably recorded before ANY payload seek/read.
        allowlist = {
            'screen': 'A38', 'created_UTC': datetime.now(timezone.utc).isoformat(),
            'payload_access_at_creation': 'NONE; only16-byte header and654768-byte WAK index read.',
            'archive': {'path': str(archive), 'expected_sha256_from_prior_pinned_screens': WAK_EXPECTED_SHA,
                        'whole_archive_hash_rechecked_this_screen': False,
                        'index_identity_verified': True},
            'index': index, 'exact_payload_allowlist': [entries[name] for name in PAYLOADS],
            'selection': 'All ten rune-basename XML metadata members plus six previously named orb XMLs and seven already permitted rune/orb PNGs. No data/fonts/ members exist in this index.',
            'unopened_matches': [entry for entry in index['permitted_name_inventory'] if entry['name'] not in PAYLOADS],
            'root_files': [receipt(args.root / name, b) for name, b in root_files.items()],
            'duplicate_check': {'ledger_lines': [line for line in root_files['notes/IDEAS.md'].decode('utf8').splitlines() if any('| ' + idea + ' |' in line for idea in ('A09', 'A35', 'A38'))],
                                'map_nodes': [n for n in json.loads(root_files['data/research-map.json'])['nodes']
                                              if n.get('id') in ('historical-scripts', 'runic-row-rank', 'runic-fixed-triple-packing')],
                                'strict3x8_retry': False},
            'existing_lore_reference': REFERENCE,
        }
        write_json(allowlist_path, allowlist)
        print(json.dumps({'stage': 'prepare', 'allowlist_written_before_payload_access': str(allowlist_path),
                          'payload_names': list(PAYLOADS), 'font_members': index['font_prefix_entries'],
                          'rune_filename_members': index['rune_filename_entries']}, ensure_ascii=True))
        return
    allowlist_bytes = allowlist_path.read_bytes()
    allowlist = json.loads(allowlist_bytes)
    assert [entry['name'] for entry in allowlist['exact_payload_allowlist']] == list(PAYLOADS)
    assert allowlist['index'] == index
    inspected = []
    first_payload_UTC = datetime.now(timezone.utc).isoformat()
    with archive.open('rb') as f:
        for name in PAYLOADS:
            entry = entries[name]
            f.seek(entry['offset']); data = f.read(entry['bytes'])
            assert len(data) == entry['bytes']
            record = receipt(name, data, name.endswith('.xml'))
            record['index_location'] = entry
            record['metadata'] = xml_metadata(data) if name.endswith('.xml') else png_metadata(data)
            inspected.append(record)
    result = {
        'screen': 'A38', 'date': '2026-10-10', 'tier': 1, 'status': 'UNCLEAR',
        'hypothesis': 'An independently authored glyph/letter table and combination selector specify a homophonic83-label Eye codebook.',
        'source_allowlist_sha256': sha(allowlist_bytes),
        'first_payload_read_UTC': first_payload_UTC,
        'source_allowlist_written_UTC': allowlist['created_UTC'],
        'coverage': {'archive_index_entries': index['entries'], 'data_fonts_members': index['font_prefix_entries'],
                     'rune_filename_matches': index['rune_filename_entries'],
                     'rune_XML_payloads': len(RUNE_XML), 'known_orb_XML_payloads': len(ORB_XML),
                     'permitted_PNG_payloads': len(PNG_FILES), 'total_payloads': len(inspected),
                     'payload_bytes': sum(r['bytes'] for r in inspected)},
        'inspected_sources': inspected,
        'source_semantics': {
            'glyph_alphabet_distinction': REFERENCE,
            'runes_display': 'Sprite/display XML references rune bitmap; does not assign Latin letters or Eye labels.',
            'runestone_XMLs': 'Entity/component metadata and references for game items/effects. Referenced Lua/sprites not followed.',
            'orb_XMLs': 'Six image-emitter metadata members point to already named Finnish-creation glyph PNGs. Material linkage is prior A09, not retested.',
            'PNGs': 'Seven fixed bitmaps with IHDR/IDAT/IEND only; no textual alphabet metadata. No pixel order used as a codebook.',
        },
        'gate': {'literal_authored_glyph_letter_tables_found': 0, 'authored83_label_maps_found': 0,
                 'combination_selectors_found': 0, 'Eye_transforms': 0, 'null_replicates': 0,
                 'p': None, 'strict3x8_packing_retested': False},
        'limitations': [
            'Bounded source preflight, not an alphabet/cipher exclusion or evidence that game data contain no key.',
            'No font data/fonts/ payloads exist in this archive index. Native resources, external font files and other naming patterns remain outside this explicit scan.',
            'An image alphabet or community decipherment is not an authored83-label combination selector. Extra homophones, state/segmentation and variants were not invented.',
            'The common English/tablet and Finnish creation glyph distinction is sourced to the existing community lore reference, not developer testimony. No Latin order was assigned to observed glyph pixels.',
            'Strict3-by8 triple packing is a prior closed gate and was not enumerated/retested; no Eye packet or corpora were opened for this source preflight.',
            'Archive whole-file hash is inherited from prior pinned screens, not recomputed by reading unallowlisted payloads. This screen verifies exact index identity/size and hashes every allowed payload.',
            'Metadata receipt is inspectable; semantic source absence remains limited to these23 named members. No references were recursively followed, no Lua/game source executed, no new broad community audit.',
        ],
    }
    inputs = {
        'screen': 'A38', 'date': '2026-10-10', 'owned_paths': [SCRIPT, OUTPUT + '/**'],
        'exact_read_allowlist': {'root_files': list(ROOT_FILES),
                                 'archive': str(archive),
                                 'archive_metadata_scope': 'Only header/index; select names under data/fonts/ or basename containing rune.',
                                 'archive_payloads': list(PAYLOADS),
                                 'public_reference': [REFERENCE['url']]},
        'source_allowlist': receipt(allowlist_path, allowlist_bytes),
        'root_files': allowlist['root_files'], 'archive': allowlist['archive'],
        'script': receipt(Path(__file__).resolve(), Path(__file__).read_bytes()),
        'dependencies': ['Python standard library only'], 'generated_manifest': [],
        'regenerate': [f'python {SCRIPT} --stage prepare --root "{args.root}"',
                       f'python {SCRIPT} --stage inspect --root "{args.root}"'],
        'random_seed': None, 'null_replicates': 0,
        'safeguards': 'Source-only preflight: no Eye transforms/private fixture/broad filesystem searches/run_all.py/game or Lua execution/pixel fits/source recursion/posting/helper agents/freeze/review/map edit/commit.',
    }
    write_json(args.output / 'INPUTS.json', inputs)
    write_json(args.output / 'RESULT.json', result)
    print(json.dumps({'status': result['status'], 'coverage': result['coverage'], 'gate': result['gate'],
                      'XML_comments': [{'name': r['path'], 'comments': r['metadata']['comments']} for r in inspected if r['path'].endswith('.xml')],
                      'PNG_dimensions': [{'name': r['path'], **r['metadata']['dimensions']} for r in inspected if r['path'].endswith('.png')]}, ensure_ascii=True))


if __name__ == '__main__':
    main()
