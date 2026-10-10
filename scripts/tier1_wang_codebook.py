"""A65 source-capacity/order preflight; no Eye input or game execution.

Enumerate metadata of the pinned October WAK, declare the exact selected member
allowlist before reading selected payload slices, inspect three source texts and
PNG IHDR headers only. No pixel decoding or invented template subdivisions.
"""
from collections import Counter
from pathlib import Path
import argparse
import ast
import csv
import hashlib
import io
import json
import re
import struct
import time

ROOT_INPUTS = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WAK_REL = 'results/historical_first_release_v1/generated/payload-2326595580679356504/data/data.wak'
WAK_SHA = '4afafaa1598444488132e9fe80b76ba6ec999496728fef454404e11b6fed3a4f'
SOURCE_URL = 'https://www.gamedeveloper.com/game-platforms/road-to-the-igf-nolla-games-i-noita-i-'
SELECTED = (
    'data/scripts/wang_scripts.csv', 'data/scripts/wang_scripts_removed.txt',
    'data/wang_tiles/clouds.png', 'data/wang_tiles/coalmine.png',
    'data/wang_tiles/coalmine_alt.png', 'data/wang_tiles/coalmine_petri_experiment.png',
    'data/wang_tiles/crypt.png', 'data/wang_tiles/endgame.png',
    'data/wang_tiles/excavationsite.png', 'data/wang_tiles/fungicave.png',
    'data/wang_tiles/liquidcave.png', 'data/wang_tiles/pyramid.png',
    'data/wang_tiles/rainforest.png', 'data/wang_tiles/rainforest_open.png',
    'data/wang_tiles/sandcave.png', 'data/wang_tiles/snowcastle.png',
    'data/wang_tiles/snowcave.png', 'data/wang_tiles/the_end.png',
    'data/wang_tiles/the_sky.png', 'data/wang_tiles/town_under.png',
    'data/wang_tiles/tutorial.png', 'data/wang_tiles/vault.png',
    'data/wang_tiles/vault_frozen.png', 'data/wang_tiles/wand.png',
    'data/wang_tiles/winter_caves.png', 'data/wang_tiles/extra_layers/coalmine.png',
    'data/wang_tiles/extra_layers/readme.txt',
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def receipt(path):
    data = path.read_bytes()
    return {'path': str(path), 'bytes': len(data), 'sha256': sha(data)}


def guarded_index(source, archive):
    tree = ast.parse(source.read_text(encoding='utf8'))
    functions = [node for node in tree.body
                 if isinstance(node, ast.FunctionDef) and node.name == 'wak_index']
    assert len(functions) == 1
    function = functions[0]
    assert not function.decorator_list
    assert not any(isinstance(node, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal))
                   for node in ast.walk(function))
    allowed_bare = {'len', 'ValueError', 'range'}
    allowed_attrs = {'unpack_from', 'decode', 'startswith', 'split'}
    for node in ast.walk(function):
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                assert node.func.id in allowed_bare
            elif isinstance(node.func, ast.Attribute):
                assert node.func.attr in allowed_attrs
            else:
                raise ValueError('unguarded helper call')
        if isinstance(node, ast.Attribute):
            assert not node.attr.startswith('__')
    scope = {'struct': struct}
    exec(compile(ast.Module(body=[function], type_ignores=[]), str(source), 'exec'), scope)
    return scope['wak_index'](archive)


def png_ihdr(raw):
    assert raw[:8] == b'\x89PNG\r\n\x1a\n'
    assert struct.unpack_from('>I', raw, 8)[0] == 13 and raw[12:16] == b'IHDR'
    width, height, bits, color, compression, filtering, interlace = struct.unpack_from('>IIBBBBB', raw, 16)
    crc = struct.unpack_from('>I', raw, 29)[0]
    # IHDR CRC check does not decompress or inspect any pixel data.
    import zlib
    assert zlib.crc32(raw[12:29]) & 0xffffffff == crc
    return {'width': width, 'height': height, 'bit_depth': bits, 'color_type': color,
            'compression': compression, 'filtering': filtering, 'interlace': interlace,
            'inspection': 'Signature+IHDR fields/CRC only; no pixels, inferred frames or gallery'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root-inputs', type=Path, default=ROOT_INPUTS)
    args = ap.parse_args()
    start = time.monotonic()
    root = args.root_inputs.resolve()
    work = Path(__file__).resolve().parents[1]
    paths = [root/'notes/IDEAS.md', root/'data/research-map.json', root/'notes/LORE_CLUES.md',
             root/'scripts/tier1_game_codebooks.py', root/WAK_REL]
    meta = [receipt(path) for path in paths]
    assert meta[-1]['sha256'] == WAK_SHA
    ledger = paths[0].read_text(encoding='utf8')
    assert 'A65' in ledger and 'LORE_CLUES.md' in ledger
    duplicate_terms = re.compile(r'(?i)\bwang\b|herringbone|barrett')
    duplicate_lines = {}
    for path in paths[:3]:
        lines = path.read_text(encoding='utf8').splitlines()
        duplicate_lines[str(path)] = [{'line': i+1, 'text': line}
                                     for i, line in enumerate(lines) if duplicate_terms.search(line)]
    # Full archive byte hashing is for pin verification; only index metadata is
    # interpreted before selecting/logging member payload reads below.
    archive = paths[-1].read_bytes()
    assert sha(archive) == WAK_SHA
    index = guarded_index(paths[-2], archive)
    selected = tuple(name for name in index
                     if any('wang' in component.lower() or 'herringbone' in component.lower()
                            for component in name.split('/')))
    assert selected == SELECTED, 'Changed source-selected member allowlist: stop before payload inspection'
    print(json.dumps({'phase': 'INDEX_ONLY selected allowlist BEFORE payload slices',
                      'archive_members': len(index), 'selected': list(selected)}), flush=True)
    member_records, source_texts = [], {}
    for source_position, (name, (offset, size)) in enumerate(index.items()):
        if name not in selected:
            continue
        raw = archive[offset:offset+size]
        entry = {'name': name, 'WAK_index_position_zero_based': source_position,
                 'offset': offset, 'bytes': size, 'sha256': sha(raw)}
        if name.endswith('.png'):
            entry['PNG_IHDR'] = png_ihdr(raw)
        else:
            text = raw.decode('utf-8-sig')
            source_texts[name] = text
            entry['text_line_count'] = len(text.splitlines())
            entry['read_policy'] = 'Inert UTF8 source text only; referenced scripts not opened/executed'
        member_records.append(entry)
    csv_name = 'data/scripts/wang_scripts.csv'
    csv_rows = list(csv.reader(io.StringIO(source_texts[csv_name])))
    header = csv_rows[0]
    assert header == ['#COLOR', '#FUNCTION_NAME', '#IN_PATH_MIN', '#IN_PATH_MAX', '#OUTSIDE_PATH_MIN', '#OUTSIDE_PATH_MAX']
    entries = []
    for line, row in enumerate(csv_rows[1:], 2):
        assert len(row) == 6 and re.fullmatch(r'[0-9a-fA-F]{8}', row[0])
        assert re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', row[1])
        entries.append({'line': line, 'color': row[0].lower(), 'function': row[1],
                        'path_min_max_fields': [int(x) for x in row[2:]]})
    removed_name = 'data/scripts/wang_scripts_removed.txt'
    removed = []
    for line, text in enumerate(source_texts[removed_name].splitlines(), 1):
        color, function = text.split()
        assert re.fullmatch(r'[0-9a-fA-F]{8}', color)
        removed.append({'line': line, 'color': color.lower(), 'function': function})
    pngs = [record for record in member_records if 'PNG_IHDR' in record]
    base_images = [record['name'] for record in pngs if '/extra_layers/' not in record['name']]
    extra_images = [record['name'] for record in pngs if '/extra_layers/' in record['name']]
    keyword = re.compile(r'(?i)\b83\b|\beye(?:s)?\b|glyph|herringbone|\bwang\b|template|\bindex\b|\border\b')
    keyword_matches = {name: [{'line': i+1, 'text': text}
                              for i, text in enumerate(source.splitlines()) if keyword.search(text)]
                       for name, source in source_texts.items()}
    # These counts describe explicitly authored files/bindings only. Image
    # dimensions are not converted to tile counts without a source grid rule.
    counts = {'WAK_members': len(index), 'selected_members': len(selected),
              'selected_payload_bytes': sum(record['bytes'] for record in member_records),
              'selected_text_members': len(source_texts), 'selected_PNG_headers': len(pngs),
              'base_Wang_image_files': len(base_images), 'extra_layer_image_files': len(extra_images),
              'active_CSV_bindings': len(entries),
              'distinct_active_colors': len({entry['color'] for entry in entries}),
              'distinct_active_functions': len({entry['function'] for entry in entries}),
              'removed_bindings': len(removed),
              '83_entry_source_selected_codebooks_found': 0,
              'authored_Eye_selector_order_rules_found': 0,
              'image_tile_frame_counts': None, 'Eye_transforms': 0, 'null_trials': 0}
    dimensions = {'width_range': [min(r['PNG_IHDR']['width'] for r in pngs), max(r['PNG_IHDR']['width'] for r in pngs)],
                  'height_range': [min(r['PNG_IHDR']['height'] for r in pngs), max(r['PNG_IHDR']['height'] for r in pngs)],
                  'PNG_color_types': dict(Counter(str(r['PNG_IHDR']['color_type']) for r in pngs))}
    line = ('A65 UNCLEAR source preflight:12,144 archive members;27 selected=3 texts+24 PNG headers;'
            '30 active/3 removed bindings,23 base/1 extra-layer images;0 authored83 books/0 Eye selectors;'
            '0 Eye transforms/0 nulls.')
    result = {'idea': 'A65', 'tier': 1, 'date': '2026-10-10', 'status': 'UNCLEAR',
              'hypothesis': 'An independently source-selected authored October Herringbone Wang template set/order/adjacency supplies an83-entry Eye codebook.',
              'primary_source': {'url': SOURCE_URL, 'title': "Road to the IGF: Nolla Games' Noita",
                                 'byline': 'Joel Couture', 'interviewee': 'Petri Purho', 'date': '2019-03-13',
                                 'verified_web': '2026-10-10',
                                 'short_quote': "Sean Barrett's Herringbone Wang Tile Generator for procedural generation",
                                 'quote_location': 'Pixel simulation tools third-party library list',
                                 'scope': 'Developer interview confirms procedural world generation, not an Eye-puzzle encoding claim. Primary source context only.'},
              'duplicate_check': {'exact_files': duplicate_lines,
                                  'prior_family': 'S04 authored game-list windows/counts differ; this new source preflight asks for a Wang-specific83 selector before Eye input.',
                                  'ledger_preflight': 'A65 RUNNING recorded before archive-member inspection; IDEAS attests LORE_CLUES.md. No prior Wang/herringbone codebook result in the named ledger/map/lore.'},
              'selection': {'rule': 'Complete WAK index metadata; any path component containing wang or herringbone (case-insensitive). Exact resulting27 names asserted and printed before any selected payload interpretation.',
                            'selected_members_in_original_index_order': member_records,
                            'index_order_status': 'WAK packaging order is recorded as metadata; no authored semantic/Eye order inferred.',
                            'source_field_expansion': 'None. The three selected texts declare no other Wang template grid/index fields requiring payload expansion.'},
              'counts': counts, 'PNG_basic_dimensions': dimensions,
              'authored_CSV': {'header': header, 'entries_in_source_line_order': entries,
                               'meaning': 'Color-to-spawn/load-function bindings with path min/max fields; names are not a stated83-symbol Eye alphabet.'},
              'removed_entries': removed,
              'extra_layer_readme': {'member': 'data/wang_tiles/extra_layers/readme.txt',
                                     'observation': 'Coalmine-only loading and hardcoded ramp-pixel behavior; no tile grid rule or Eye instruction.',
                                     'line_count': 7},
              'keyword_matches_in_selected_texts': keyword_matches,
              'null': {'trials': 0, 'p_value': None, 'reason': 'No independently source-selected83-entry book or concrete Eye rule; no cipher test authorized/performed.'},
              'numerical_line': line,
              'limitations': ['UNCLEAR capacity/order preflight, not a family exclusion, SIGNAL, null-tested negative or decipherment.',
                              '23 authored Wang image files do not imply23 individual Wang tiles. PNG dimensions do not establish tile sizes/counts or adjacency labels.',
                              'Only the named source-selected text members and PNG IHDRs are inspected. PNG pixels/embedded tile conventions and unnamed biome sources remain unexamined.',
                              'No arbitrary gluing, inferred crop/frame boundaries, offsets, rank selection, word alphabet or image recognition. No Eye packet read.',
                              'Source provenance concerns procedural generation, not an Eye author attribution. A source-defined template83 selector/order directly linked to encoding would be needed for a concrete next test.'],
              'implementation_checks': 'Pinned archive SHA256; guarded exact wak_index definition validates complete metadata/bounds;27-member exact allowlist before slices; PNG IHDR fields/CRC only; six-column CSV/color/function checks.',
              'elapsed_seconds': time.monotonic()-start}
    destination = work/'results/tier1_wang_codebook_20261010'
    destination.mkdir(parents=True, exist_ok=True)
    (destination/'RESULT.json').write_text(json.dumps(result, indent=2, ensure_ascii=False)+'\n',encoding='utf8')
    index_meta = json.dumps([(name, off, size) for name, (off, size) in index.items()], separators=(',',':')).encode('utf8')
    inputs = {'idea': 'A65', 'exact_input_allowlist': meta,
              'owned_paths': ['scripts/tier1_wang_codebook.py','results/tier1_wang_codebook_20261010/**'],
              'script': receipt(Path(__file__).resolve()),
              'archive_member_payload_allowlist': list(selected),
              'complete_index_metadata_serialization': {'format': 'JSON UTF8 compact original-order[name,offset,size] array, no newline',
                                                       'bytes': len(index_meta), 'sha256': sha(index_meta),
                                                       'retained': 'Hash/size only; exact metadata regenerated from pinned archive'},
              'primary_web_source': result['primary_source'],
              'generated': {}, 'dependencies': 'Python stdlib only; AST-guarded wak_index definition, no root module/game/Lua execution; no download or image decoder.',
              'seed': None, 'regeneration_command_powershell': f"python '{Path(__file__).resolve()}' --root-inputs '{root}'"}
    (destination/'INPUTS.json').write_text(json.dumps(inputs, indent=2)+'\n',encoding='utf8')
    print(line, flush=True)


if __name__ == '__main__':
    main()
