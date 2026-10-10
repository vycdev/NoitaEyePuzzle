"""A29 bounded geometry/source preflight for literal Eye-row musical staves.

No row-to-pitch map is fitted. A statistical melody screen requires a staff
anchor/row-pitch rule and note/rest selection supplied independently by sources.
The allowed packet provides relative glyph coordinates, not that interpretation.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import struct
import time

ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WORK = Path(__file__).resolve().parents[1]
SCRIPT = 'scripts/tier1_staff.py'
OUTPUT = 'results/tier1_staff_20261010'
MEMBER = 'data/scripts/magic/kantele.lua'
HEADER = 16
ROOT_FILES = (
    'notes/IDEAS.md', 'data/research-map.json',
    'scripts/tier1_music.py', 'scripts/tier1_melody.py', 'scripts/tier1_game_codebooks.py',
    'results/tier1_music_20261010/RESULT.json',
    'results/tier1_melody_20261010/INPUTS.json',
    'results/tier1_melody_20261010/RESULT.json',
    'results/tier1_game_codebooks_20261010/INPUTS.json',
    'results/tier1_game_codebooks_20261010/RESULT.json',
)
PRIMARY_DOCS = (
    {
        'url': 'https://lilypond.org/doc/v2.24/Documentation/music-glossary/clef',
        'publisher': 'LilyPond Music Glossary 2.24.4', 'accessed': '2026-10-10',
        'used_fact': 'A clef establishes which staff lines correspond to which pitches. Five-line staves are usual; other line counts are possible.',
        'scope': 'Notation reference only; it does not select a clef or staff anchor for the Eye Messages.',
    },
    {
        'url': 'https://lilypond.org/doc/v2.25/Documentation/notation/modifying-single-staves.html',
        'publisher': 'LilyPond Notation Reference', 'accessed': '2026-10-10',
        'used_fact': 'Staff line count and positions may be changed, with clef/middle-C positions requiring corresponding interpretation.',
        'scope': 'Row-count mismatch alone is not a general exclusion of musical notation.',
    },
)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def normalized_sha(b):
    return sha(b.decode('utf8').replace('\r\n', '\n').replace('\r', '\n').encode('utf8'))


def text_receipt(path, b):
    return {'path': str(path), 'bytes': len(b), 'sha256': sha(b),
            'normalized_utf8_lf_sha256': normalized_sha(b)}


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n', encoding='utf8')


def wak_index(b):
    if len(b) < 16:
        raise ValueError('WAK header truncated')
    version, count, first, padding = struct.unpack_from('<4I', b)
    if version != 0 or padding != 0 or count > 1000000 or not 16 <= first <= len(b):
        raise ValueError('Unexpected WAK header')
    index, cursor = {}, 16
    for _ in range(count):
        if cursor + 12 > first:
            raise ValueError('WAK index truncated')
        offset, size, n = struct.unpack_from('<3I', b, cursor)
        cursor += 12
        if cursor + n > first or offset < first or offset + size > len(b):
            raise ValueError('WAK entry out of bounds')
        name = b[cursor:cursor + n].decode('utf8')
        cursor += n
        if not name.startswith('data/') or '..' in name.split('/') or name in index:
            raise ValueError('Unexpected WAK entry path')
        index[name] = (offset, size)
    if cursor != first:
        raise ValueError('WAK index offset mismatch')
    return index


def geometry(name, m):
    rows = m['rows']
    expected_coordinates = {(r, c) for r, row in enumerate(rows) for c in range(len(row))}
    glyph_coordinates = {(g['row'], g['col']) for g in m['glyphs']}
    assert glyph_coordinates == expected_coordinates and len(glyph_coordinates) == len(m['glyphs'])
    assert all(g['x2'] == 2 * g['col'] + g['row'] % 2 and g['orientation'] == rows[g['row']][g['col']] for g in m['glyphs'])
    seen, masked = set(), set()
    for j, t in enumerate(m['trigrams']):
        assert t['index'] == j and t['value'] == m['values'][j]
        value = t['value']
        digits = [value // 25, (value // 5) % 5, value % 5]
        assert t['digits'] == digits
        assert [rows[r][c] for r, c in t['coordinates']] == digits
        for r, c in t['coordinates']:
            assert (r, c) in expected_coordinates and (r, c) not in seen
            seen.add((r, c))
            if j < HEADER:
                masked.add((r, c))
    assert seen == expected_coordinates and len(masked) == HEADER * 3
    body = {(r, c): rows[r][c] for r, c in expected_coordinates if (r, c) not in masked}
    columns = defaultdict(list)
    for (r, c), value in body.items():
        columns[2 * c + r % 2].append((r, value))
    row_diagnostics = []
    for r, row in enumerate(rows):
        values = [body[(r, c)] for c in range(len(row)) if (r, c) in body]
        row_diagnostics.append({'row': r, 'glyphs': len(row), 'x2_parity': r % 2,
                                'x2_start': r % 2, 'x2_step': 2,
                                'body_cells': len(values), 'header_masked': len(row) - len(values),
                                'centre_cells': values.count(0), 'directional_cells': sum(v != 0 for v in values)})
    return {
        'message': name, 'physical_glyph_rows': len(rows), 'row_lengths': list(map(len, rows)),
        'glyph_count': len(m['glyphs']), 'trigram_labels': len(m['values']),
        'body_cells': len(body), 'header_masked_cells': len(masked),
        'ragged': len({len(row) for row in rows}) > 1,
        'row_diagnostics': row_diagnostics,
        'body_x2_columns': len(columns),
        'body_glyphs_per_x2_histogram': {str(k): v for k, v in sorted(Counter(len(v) for v in columns.values()).items())},
        'body_noncentre_glyphs_per_x2_histogram': {str(k): v for k, v in sorted(Counter(sum(value != 0 for r, value in v) for v in columns.values()).items())},
        'body_centre_cells': sum(value == 0 for value in body.values()),
        'body_directional_cells': sum(value != 0 for value in body.values()),
        'all_coordinates_and_trigrams_agree': True,
    }


def literal_assignment(source, name):
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(x, ast.Name) and x.id == name for x in node.targets):
            return ast.literal_eval(node.value)
    raise ValueError('Required source definition missing: ' + name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--output', type=Path, default=WORK / OUTPUT)
    args = parser.parse_args()
    start = time.time()
    files = {name: (args.root / name).read_bytes() for name in ROOT_FILES}
    message_path = WORK / 'data/derived/messages.json'
    packet_bytes = message_path.read_bytes()
    packet = json.loads(packet_bytes)
    assert packet['orientation_labels'] == ['center', 'up', 'right', 'down', 'left']
    assert packet['coordinate_convention'] == 'row/col zero-based; x2=2*col+(row%2), relative geometry only'
    diagnostics = [geometry(name, m) for name, m in packet['messages'].items()]
    assert len(diagnostics) == 9
    assert sum(x['glyph_count'] for x in diagnostics) == 3108
    assert sum(x['body_cells'] for x in diagnostics) == 2676
    row_counts = Counter(x['physical_glyph_rows'] for x in diagnostics)
    assert dict(row_counts) == {8: 3, 10: 5, 12: 1}

    previous_music = json.loads(files['results/tier1_music_20261010/RESULT.json'])
    previous_melody = json.loads(files['results/tier1_melody_20261010/RESULT.json'])
    melody_inputs = json.loads(files['results/tier1_melody_20261010/INPUTS.json'])
    source_inputs = json.loads(files['results/tier1_game_codebooks_20261010/INPUTS.json'])
    archive_path = Path(source_inputs['archive']['path'])
    archive = archive_path.read_bytes()
    assert sha(archive) == source_inputs['archive']['sha256'] == previous_music['inputs']['wak_sha256']
    assert len(archive) == source_inputs['archive']['bytes']
    index = wak_index(archive)
    offset, size = index[MEMBER]
    lua = archive[offset:offset + size]
    assert sha(lua) == previous_music['inputs']['asset_sha256']
    text = lua.decode('utf8')
    songs = {}
    song_lines = {}
    for name in ('portal', 'bomb', 'worm'):
        match = re.search(r'\b' + name + r'\s*=\s*\{([^}]+)\}', text)
        assert match
        songs[name] = re.findall(r'"([a-z0-9]+)"', match[1])
        song_lines[name] = text[:match.start()].count('\n') + 1
    assert songs == previous_music['songs']
    notes = sorted({note for song in songs.values() for note in song})
    assert notes == ['a', 'd', 'dis', 'e', 'g']
    pitch_classes = literal_assignment(files['scripts/tier1_melody.py'].decode('utf8'), 'PITCHES')
    assert pitch_classes == {'a': 9, 'd': 2, 'dis': 3, 'e': 4, 'g': 7}
    # These inherited pitches label source note identifiers. They provide no
    # assignment to row numbers and are not used to fit/score the message grid.
    source_lines = [{'line': no, 'text': line.strip()} for no, line in enumerate(text.splitlines(), 1)
                    if any(term in line for term in ('EntityGetTransform', 'kantele_note', 'value_string'))]
    ledger_lines = [line for line in files['notes/IDEAS.md'].decode('utf8').splitlines()
                    if re.search(r'\b(?:A02|A10|A29|A34)\b', line)]
    nodes = json.loads(files['data/research-map.json'])['nodes']
    staff_nodes = [n.get('id', n.get('name', 'unnamed')) for n in nodes
                   if re.search(r'musical.?staff|staff.?pitch|eye.?rows.{0,40}music', json.dumps(n), re.I)]
    result = {
        'screen': 'A29', 'tier': 1, 'date': '2026-10-10', 'status': 'UNCLEAR',
        'hypothesis': 'Literal physical Eye-row positions are musical staff pitches, with centres/rests or directional note heads selecting events.',
        'expected': 'An independently defined row/pitch and event rule gives column-wise sequences containing unusual authored Kantele motifs or interval repetition.',
        'test': 'Inspect exact physical geometry and source-defined assignments before any pitch/motif score. Stop if the sources do not define the required interpretation.',
        'numerical': {
            'messages': 9, 'physical_row_histogram': {str(k): v for k, v in sorted(row_counts.items())},
            'physical_row_counts': [x['physical_glyph_rows'] for x in diagnostics],
            'glyph_cells': 3108, 'header_masked_cells': 432, 'body_cells': 2676,
            'source_note_identifiers': 5, 'source_literal_motifs': 3,
            'source_defined_staff_line_sets': 0, 'source_defined_row_pitch_assignments': 0,
            'source_defined_note_rest_selection_rules': 0,
            'executed_staff_mappings': 0, 'null_replicates': 0, 'p_value': None,
        },
        'geometry': diagnostics,
        'coordinate_convention': packet['coordinate_convention'],
        'orientation_labels': packet['orientation_labels'],
        'source': {'member': MEMBER, 'bytes': len(lua), 'sha256': sha(lua),
                   'normalized_utf8_lf_sha256': normalized_sha(lua),
                   'literal_songs': songs, 'song_line_numbers': song_lines, 'note_identifiers': notes,
                   'inherited_A10_pitch_classes_C_zero': pitch_classes,
                   'note_storage_and_entity_coordinate_lines': source_lines},
        'assignment_preflight': {
            'geometry_status': 'The packet encodes 8,10,12 dense glyph rows, alternating half-column stagger, and ragged tails. Rows are relative glyph indices.',
            'staff_line_status': 'No staff line sets or clef/pitch anchors are declared in the allowed geometry metadata or the named Kantele source.',
            'event_status': 'Multiple glyphs occupy each vertical x2 column. Sources do not specify centre=rest, directional=note, voice selection or time order within a column.',
            'note_source_status': 'Kantele source obtains a note identifier from a kantele_note component and compares it with literal songs. Entity x/y coordinates concern source effects; they do not assign Eye rows to notes.',
            'missing_parameters': ['staff origin and line/space spacing', 'clef or independent pitch anchor',
                                   'pitch alteration/key/accidental interpretation including dis',
                                   'note/rest and voice/event selection', 'time-order/framing across simultaneous column cells'],
            'stopping_rule': 'No source-defined assignment exists, so no fitted row-to-note map, five-line band, note-selection rule or motif null is invented.',
        },
        'distinction_from_prior_screens': {
            'A02': 'Counts actual portal/bomb/worm motifs under120 direction-to-note maps; it does not infer physical row pitches.',
            'A10': 'Scores smoothness/interval repetition under120 direction-to-five-pitch maps; positions are not pitches.',
            'A34': 'The ledger reports direction-sample spectral/correlation tests; it supplies no staff interpretation. No A34 artifacts were accessed.',
            'A29': 'Distinct literal-row hypothesis, stopped before testing because its independently specified interpretation is absent.',
        },
        'scope_and_limits': [
            'The 8/10/12 row counts do not themselves exclude musical notation: ledger lines and nonstandard staves are possible.',
            'Zero declared staff line sets means zero source assignments in the allowed packet; no image/background inspection beyond these relative coordinates was performed.',
            'A freely chosen treble/bass clef, five-line crop, octave, spacing, accidental, centre-rest rule or voice order would introduce hypotheses not supplied by the allowed source.',
            'No fresh Eye decoding, motif counts, interval scores or shuffled nulls were executed. This is a bounded geometry/source preflight, not a statistical negative or music-family exclusion.',
            'All nine messages are previously exposed; there is no held-out or blind claim.',
        ],
        'controls': {'glyph_coordinates_match_rows': True, 'trigrams_partition_every_cell': True,
                     'canonical_digits_match_physical_cells': True, 'header16_masks48_cells_per_message': True,
                     'source_literal_motifs_match_A02': True, 'source_archive_and_member_hashes_match_receipts': True},
        'elapsed_seconds': time.time() - start,
    }
    script_bytes = Path(__file__).read_bytes()
    inputs = {
        'screen': 'A29', 'date': '2026-10-10', 'owned_paths': [SCRIPT, OUTPUT + '/**'],
        'exact_read_allowlist': {'root_text_files': list(ROOT_FILES), 'worktree_files': ['data/derived/messages.json'],
                                 'archive_path': str(archive_path), 'archive_member_payloads': [MEMBER]},
        'root_files': [text_receipt(args.root / name, b) for name, b in files.items()],
        'messages': text_receipt(message_path, packet_bytes),
        'archive': {'path': str(archive_path), 'bytes': len(archive), 'sha256': sha(archive),
                    'index_entries': len(index), 'access_rule': 'Full pinned archive hash/header index; only kantele.lua payload read.'},
        'member': result['source'], 'primary_notation_docs': list(PRIMARY_DOCS),
        'inherited_pitch_name_documentation': melody_inputs['primary_music_docs'],
        'duplicate_check': {'ledger_lines': ledger_lines, 'matching_staff_map_nodes': staff_nodes,
                            'conclusion': 'A29 planned; prior A02/A10/A34 menus concern directions, not literal row pitches. No exact row-staff test was found.'},
        'staff_menu': [], 'null_seed': None, 'null_replicates': 0,
        'script': text_receipt(Path(__file__).resolve(), script_bytes),
        'dependencies': ['Python standard library only'], 'generated_manifest': [],
        'regenerate': f'python {SCRIPT} --root "{args.root}"',
        'safeguards': 'Exact named sources only; no helper/source/game/Lua execution, private fixture, broad search, run_all.py, posting, map edits, peer agents or commits.',
    }
    write_json(args.output / 'INPUTS.json', inputs)
    write_json(args.output / 'RESULT.json', result)
    print(json.dumps({'status': result['status'], 'numerical': result['numerical'],
                      'elapsed_seconds': result['elapsed_seconds']}, ensure_ascii=True))


if __name__ == '__main__':
    main()
