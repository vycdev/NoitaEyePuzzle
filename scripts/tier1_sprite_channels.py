"""A35: static PNG metadata and image-preserving hidden-channel preflight.

Only eight named October sprites and their six exact A09 XML links are read.
No source/game execution, rendered-rune decoding or free pixel-plane search.
If every permitted pixel permutation fixes the image samples, byte extraction
cannot differ from a null; do not run a redundant language search in that case.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import re
import struct
import time
import zlib

ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WORK = Path(__file__).resolve().parents[1]
SCRIPT = 'scripts/tier1_sprite_channels.py'
OUTPUT = 'results/tier1_sprite_channels_20261010'
SEED = 2026101035
NULL_REPLICATES = 199
ROOT_FILES = (
    'notes/IDEAS.md', 'data/research-map.json', 'notes/LORE_CLUES.md',
    'scripts/tier1_material_glyph_sources.py',
    'results/tier1_material_glyph_sources_20261010/RESULT.json',
)
PNG_MEMBERS = (
    'data/entities/animals/boss_centipede/body.png',
    'data/buildings_gfx/runes.png',
    'data/particles/image_emitters/orbrooms/07_01.png',
    'data/particles/image_emitters/orbrooms/07_03.png',
    'data/particles/image_emitters/orbrooms/05_02.png',
    'data/particles/image_emitters/orbrooms/09_02.png',
    'data/particles/image_emitters/orbrooms/10_01.png',
    'data/particles/image_emitters/orbrooms/10_02.png',
)
SPEC = 'https://www.w3.org/TR/2025/REC-png-3-20250624/'
PNG_SIGNATURE = b'\x89PNG\r\n\x1a\n'
CONTROL = {
    'transparent': 'Permute RGB tuples among alpha=0 pixels, preserving their RGB histogram and all rendered pixels.',
    'nontransparent': 'Permute RGB tuples only within (R>>2,G>>2,B>>2,exact alpha) classes. Alpha and high six RGB bits stay at every location.',
    'palette_index': 'Permute existing index assignments only within classes with identical full RGBA palette colors.',
    'alpha': 'Alpha stays exact at every location; it does not provide randomized hidden-channel capacity.',
    'source_structure': 'Transparent mask, exact alpha, high RGB and source glyph geometry remain fixed in every control.',
}
POTENTIAL_MENU = {
    'files': list(PNG_MEMBERS), 'planes': [0, 1],
    'channels': ['R', 'G', 'B', 'A', 'palette index if indexed'],
    'order': 'row-major pixels, one channel/plane at a time',
    'byte_alignments': list(range(8)), 'bit_endian': 'MSB first within each byte',
    'fixed_score': 'Longest contiguous ASCII A-Z/a-z run; whitespace and punctuation cannot extend the run.',
    'whole_menu_null': 'Maximum fixed score over all eligible files/channel/plane/alignment choices, versus the same complete menu in each of 199 controls.',
    'capacity_gate': 'Do not run byte extraction if every permitted control class contains only one value. All streams then coincide for every possible null.',
    'excluded': 'No invented bitplanes, arbitrary region crops, fitted file concatenation, glyph transcription or filename-derived message assignment.',
}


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


def paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    return a if pa <= pb and pa <= pc else b if pb <= pc else c


def unfilter(raw, width, height, sample_bits_per_pixel):
    stride = (width * sample_bits_per_pixel + 7) // 8
    bpp = max(1, (sample_bits_per_pixel + 7) // 8)
    if len(raw) != height * (stride + 1):
        raise ValueError('Inflated PNG data length mismatch')
    previous, rows, filters = bytearray(stride), [], Counter()
    for y in range(height):
        begin = y * (stride + 1)
        kind = raw[begin]
        if kind not in range(5):
            raise ValueError('Unsupported PNG filter')
        filters[kind] += 1
        row = bytearray(raw[begin + 1:begin + 1 + stride])
        if kind:
            for j in range(stride):
                left = row[j - bpp] if j >= bpp else 0
                above = previous[j]
                upper_left = previous[j - bpp] if j >= bpp else 0
                predictor = left if kind == 1 else above if kind == 2 else (left + above) // 2 if kind == 3 else paeth(left, above, upper_left)
                row[j] = (row[j] + predictor) & 255
        rows.append(bytes(row))
        previous = row
    return rows, dict(filters)


def packed_indices(row, depth, width):
    mask = (1 << depth) - 1
    return [(row[(i * depth) // 8] >> (8 - depth - (i * depth) % 8)) & mask for i in range(width)]


def decode_png(b):
    if b[:8] != PNG_SIGNATURE:
        raise ValueError('PNG signature missing')
    cursor, chunks, by_type = 8, [], defaultdict(list)
    ended = False
    while cursor < len(b):
        if cursor + 12 > len(b):
            raise ValueError('PNG chunk truncated')
        length = struct.unpack_from('>I', b, cursor)[0]
        if cursor + length + 12 > len(b):
            raise ValueError('PNG chunk body truncated')
        kind = b[cursor + 4:cursor + 8]
        data = b[cursor + 8:cursor + 8 + length]
        crc = struct.unpack_from('>I', b, cursor + 8 + length)[0]
        if zlib.crc32(kind + data) & 0xffffffff != crc:
            raise ValueError('PNG chunk CRC mismatch')
        name = kind.decode('ascii')
        chunks.append({'type': name, 'bytes': length, 'sha256': sha(data)})
        by_type[name].append(data)
        cursor += length + 12
        if name == 'IEND':
            if length:
                raise ValueError('Nonempty PNG IEND')
            ended = True
            break
    if not ended or chunks[0]['type'] != 'IHDR' or len(by_type['IHDR']) != 1:
        raise ValueError('PNG structural chunks missing/repeated')
    width, height, depth, color, compression, filter_method, interlace = struct.unpack('>IIBBBBB', by_type['IHDR'][0])
    if width == 0 or height == 0 or width * height > 20000000 or compression or filter_method or interlace:
        raise ValueError('Unsupported PNG image header')
    # Actual packet is RGBA depth8; indexed palette paths are decoded explicitly
    # for completeness of the capacity check, without extending the source set.
    if (color, depth) == (6, 8):
        bits_per_pixel = 32
    elif color == 3 and depth in (1, 2, 4, 8):
        bits_per_pixel = depth
    else:
        raise ValueError('This bounded decoder supports RGBA8 or indexed 1/2/4/8-bit PNGs only')
    decompressor = zlib.decompressobj()
    compressed = b''.join(by_type['IDAT'])
    raw = decompressor.decompress(compressed) + decompressor.flush()
    if not decompressor.eof or decompressor.unconsumed_tail:
        raise ValueError('PNG zlib stream incomplete')
    rows, filter_counts = unfilter(raw, width, height, bits_per_pixel)
    palette, indices = [], None
    if by_type['PLTE']:
        if len(by_type['PLTE']) != 1 or len(by_type['PLTE'][0]) % 3:
            raise ValueError('Malformed PNG palette')
        p = by_type['PLTE'][0]
        alpha = by_type['tRNS'][0] if by_type['tRNS'] else b''
        palette = [tuple(p[j:j + 3]) + (alpha[j // 3] if j // 3 < len(alpha) else 255,)
                   for j in range(0, len(p), 3)]
    if color == 3:
        if not palette:
            raise ValueError('Indexed PNG missing palette')
        indices = [x for row in rows for x in packed_indices(row, depth, width)]
        if any(i >= len(palette) for i in indices):
            raise ValueError('PNG palette index out of bounds')
        rgba = b''.join(bytes(palette[i]) for i in indices)
    else:
        rgba = b''.join(rows)
    assert len(rgba) == width * height * 4
    ancillary = [x for x in chunks if x['type'][0].islower()]
    metadata = []
    for kind in ('tEXt', 'zTXt', 'iTXt'):
        for data in by_type[kind]:
            # No text chunks exist in the actual packet. Preserve only bounded
            # diagnostic text when present; ordinary Software tags are no lead.
            keyword, _, rest = data.partition(b'\0')
            metadata.append({'type': kind, 'keyword': keyword.decode('latin1'),
                             'payload_bytes': len(rest), 'raw_preview_hex': rest[:64].hex(),
                             'generic_software_tag': keyword.lower() == b'software'})
    info = {
        'width': width, 'height': height, 'pixels': width * height, 'bit_depth': depth,
        'color_type': color, 'interlace': interlace, 'chunks': chunks,
        'ancillary_chunks': ancillary, 'text_metadata': metadata,
        'palette_entries': len(palette), 'filter_counts': filter_counts,
        'decoded_rgba_sha256': sha(rgba), 'all_chunk_crcs_valid': True,
        'trailing_file_bytes': len(b) - cursor,
        'trailing_file_sha256': sha(b[cursor:]) if cursor < len(b) else None,
        'zlib_unused_bytes': len(decompressor.unused_data),
        'zlib_unused_sha256': sha(decompressor.unused_data) if decompressor.unused_data else None,
    }
    return rgba, palette, indices, info


def permutation_capacity(counts):
    # Log2 of the number of distinct orderings of the existing class histogram.
    # Singleton-value classes have exactly zero capacity, without approximation.
    if len(counts) <= 1:
        return 0.0
    return (math.lgamma(sum(counts.values()) + 1) - sum(math.lgamma(n + 1) for n in counts.values())) / math.log(2)


def analyze_capacity(rgba, palette, indices):
    colors = Counter(tuple(rgba[j:j + 4]) for j in range(0, len(rgba), 4))
    transparent = {color[:3]: n for color, n in colors.items() if color[3] == 0}
    visible_groups = defaultdict(Counter)
    for color, n in colors.items():
        if color[3] != 0:
            visible_groups[(color[0] >> 2, color[1] >> 2, color[2] >> 2, color[3])][color[:3]] += n
    palette_groups = defaultdict(list)
    for i, color in enumerate(palette):
        palette_groups[color].append(i)
    duplicate_palette_groups = [g for g in palette_groups.values() if len(g) > 1]
    index_histogram = Counter(indices or [])
    palette_class_histograms = [Counter({i: index_histogram[i] for i in g if index_histogram[i]}) for g in duplicate_palette_groups]
    transparent_capacity = permutation_capacity(transparent)
    visible_capacity = sum(permutation_capacity(c) for c in visible_groups.values())
    palette_capacity = sum(permutation_capacity(c) for c in palette_class_histograms)
    mutable_transparent = sum(transparent.values()) if len(transparent) > 1 else 0
    mutable_visible = sum(sum(c.values()) for c in visible_groups.values() if len(c) > 1)
    mutable_palette = sum(sum(c.values()) for c in palette_class_histograms if len(c) > 1)
    bit_variation = {}
    for channel, name in enumerate(('R', 'G', 'B')):
        for plane in (0, 1):
            t = len({(color[channel] >> plane) & 1 for color in transparent}) > 1
            v = sum(1 for c in visible_groups.values() if len({(color[channel] >> plane) & 1 for color in c}) > 1)
            bit_variation[f'{name}_bit{plane}'] = {'transparent_class_varies': t,
                                                 'varying_nontransparent_classes': v}
    return {
        'unique_rgba_colors': len(colors),
        'rgba_color_histogram': [{'rgba': list(color), 'pixels': n} for color, n in sorted(colors.items())],
        'alpha_histogram': {str(a): sum(n for color, n in colors.items() if color[3] == a) for a in sorted({c[3] for c in colors})},
        'transparent_pixels': sum(transparent.values()), 'transparent_rgb_values': len(transparent),
        'transparent_rgb_histogram': [{'rgb': list(color), 'pixels': n} for color, n in sorted(transparent.items())],
        'nontransparent_high_rgb_alpha_classes': len(visible_groups),
        'variable_nontransparent_classes': sum(len(c) > 1 for c in visible_groups.values()),
        'identical_rgba_palette_duplicate_classes': len(duplicate_palette_groups),
        'used_variable_duplicate_palette_classes': sum(len(c) > 1 for c in palette_class_histograms),
        'mutable_pixels': {'transparent': mutable_transparent, 'nontransparent': mutable_visible, 'palette_index': mutable_palette},
        'permutation_capacity_bits': {'transparent': transparent_capacity, 'nontransparent': visible_capacity, 'palette_index': palette_capacity},
        'lsb0_1_variation_within_controls': bit_variation,
        'control_orbit_singleton': mutable_transparent == mutable_visible == mutable_palette == 0,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--output', type=Path, default=WORK / OUTPUT)
    args = parser.parse_args()
    start = time.time()
    files = {name: (args.root / name).read_bytes() for name in ROOT_FILES}
    prior = json.loads(files['results/tier1_material_glyph_sources_20261010/RESULT.json'])
    archive_path = Path(prior['source_wak']['path'])
    archive = archive_path.read_bytes()
    assert sha(archive) == prior['source_wak']['sha256']
    assert len(archive) == prior['source_wak']['size_bytes']
    index = wak_index(archive)
    xml_names = sorted({x[1] for x in prior['material_message_pairs']})
    assert len(xml_names) == 6
    xml_links = []
    linked_pngs = set()
    for name in xml_names:
        offset, size = index[name]
        data = archive[offset:offset + size]
        text = data.decode('utf8')
        links = re.findall(r'\bimage_animation_file\s*=\s*"([^"]+)"', text)
        assert len(links) == 1 and links[0] in PNG_MEMBERS
        linked_pngs.update(links)
        xml_links.append({'path': name, 'bytes': len(data), 'sha256': sha(data),
                          'normalized_utf8_lf_sha256': normalized_sha(data), 'literal_png_link': links[0]})
    assert linked_pngs == set(PNG_MEMBERS[2:])
    results = []
    for name in PNG_MEMBERS:
        offset, size = index[name]
        b = archive[offset:offset + size]
        rgba, palette, indices, info = decode_png(b)
        capacity = analyze_capacity(rgba, palette, indices)
        results.append({'path': name, 'bytes': len(b), 'sha256': sha(b),
                        'png': info, 'capacity': capacity})
    body_hash = re.search(r'body\.png\s*`([0-9a-f]{64})`', files['notes/LORE_CLUES.md'].decode('utf8'))
    assert body_hash and results[0]['sha256'] == body_hash[1]
    capacity_zero = all(r['capacity']['control_orbit_singleton'] for r in results)
    metadata_zero = all(not r['png']['ancillary_chunks'] and not r['png']['trailing_file_bytes'] and not r['png']['zlib_unused_bytes'] for r in results)
    # All actual images meet this stopping condition. If future input bytes
    # differ, stop and report their new preflight; do not silently tune a menu.
    status = 'UNCLEAR'
    if capacity_zero and metadata_zero:
        reason = 'All specified control orbits are singletons and no metadata/trailing payload exists. Every extraction is identical to its null; no discriminating hidden-channel test is available.'
    else:
        reason = 'Changed-source capacity/metadata requires a separately declared bounded extraction run; this receipt executes the preflight only.'
    total_pixels = sum(r['png']['pixels'] for r in results)
    total_transparent = sum(r['capacity']['transparent_pixels'] for r in results)
    total_classes = sum(r['capacity']['nontransparent_high_rgb_alpha_classes'] for r in results)
    result = {
        'screen': 'A35', 'tier': 1, 'date': '2026-10-10', 'status': status,
        'hypothesis': 'Exact related sprite PNGs hide payload in metadata, invisible RGB, low RGB bits or indistinguishable palette indices.',
        'reason': reason, 'files': results, 'verified_xml_png_links': xml_links,
        'numerical': {
            'png_files': len(results), 'rgba8_noninterlaced_files': sum(r['png']['color_type'] == 6 and r['png']['bit_depth'] == 8 and r['png']['interlace'] == 0 for r in results),
            'pixels': total_pixels, 'transparent_pixels': total_transparent,
            'ancillary_chunks': sum(len(r['png']['ancillary_chunks']) for r in results),
            'text_metadata_chunks': sum(len(r['png']['text_metadata']) for r in results),
            'palette_entries': sum(r['png']['palette_entries'] for r in results),
            'trailing_file_bytes': sum(r['png']['trailing_file_bytes'] for r in results),
            'zlib_unused_bytes': sum(r['png']['zlib_unused_bytes'] for r in results),
            'nontransparent_high_rgb_alpha_classes': total_classes,
            'variable_nontransparent_classes': sum(r['capacity']['variable_nontransparent_classes'] for r in results),
            'mutable_pixels': sum(sum(r['capacity']['mutable_pixels'].values()) for r in results),
            'permutation_capacity_bits': sum(sum(r['capacity']['permutation_capacity_bits'].values()) for r in results),
            'exact_null_p_by_invariance': 1.0 if capacity_zero else None,
            'null_replicates_executed': 0, 'nominal_null_replicates_if_scored': NULL_REPLICATES,
            'eligible_nonconstant_extraction_cases': 0 if capacity_zero else None,
        },
        'control_definition': CONTROL, 'potential_bounded_menu': POTENTIAL_MENU,
        'invariance_argument': 'For alpha=0 each RGB class has one value; for alpha>0 each highRGB/exact-alpha class has one RGB value; no palette exists. Every permitted permutation fixes every decoded sample. Consequently each file/channel/plane/phase score and its full-menu maximum have 199 equal null values, so (1+199)/(1+199)=1 for any fixed score. No random draws or decoded-byte selection are needed.',
        'fixed_source_observations': [
            'body.png has 15 RGBA colors; 385960 transparent pixels are exactly (0,0,0,0).',
            'runes.png has two RGBA colors; 8808 transparent pixels are exactly (0,0,0,0). Its nonzero alpha is 121 and is preserved exactly.',
            'All six orbroom PNGs are fully opaque two-color images. Their six independently named XML links select exactly the requested assets.',
            'Every file contains only IHDR, one or more IDAT, and IEND; no generic Software tag or hidden text chunk is present.',
        ],
        'limits': [
            'Capacity zero applies to the specified pixel/control channels; it does not exclude all steganography or all sprites.',
            'No higher bitplane, compression-byte/filter-choice, fitted crop, concatenated file, other PNG or rendered-glyph reading was tested.',
            'This preflight does not assign a hidden payload or Eye mapping from names, material triggers or visible rune content.',
            'Opaque RGB controls retain high six bits and exact alpha; such controls would permit only within-class low-bit variation, not arbitrary image shuffling.',
            'No language/null search is performed because the permitted classes are constant; p=1 is an exact invariance result, not a Monte Carlo estimate.',
        ],
        'elapsed_seconds': time.time() - start,
    }
    map_nodes = json.loads(files['data/research-map.json'])['nodes']
    matches = [n.get('id', n.get('name', 'unnamed')) for n in map_nodes
               if re.search(r'steganograph|hidden.?pixel|png.?metadata|palette.?duplicate|lsb.?channel', json.dumps(n), re.I)]
    script_bytes = Path(__file__).read_bytes()
    inputs = {
        'screen': 'A35', 'date': '2026-10-10', 'owned_paths': [SCRIPT, OUTPUT + '/**'],
        'exact_input_allowlist': {'root_text_files': list(ROOT_FILES), 'archive_path': str(archive_path),
                                 'archive_member_payloads': xml_names + list(PNG_MEMBERS)},
        'root_files': [text_receipt(args.root / name, b) for name, b in files.items()],
        'archive': {'path': str(archive_path), 'bytes': len(archive), 'sha256': sha(archive),
                    'index_entries': len(index), 'access_rule': 'Full archive hash/header index; payload access restricted to six linked XMLs and eight named PNGs.'},
        'xml_links': xml_links,
        'png_manifest': [{k: r[k] for k in ('path', 'bytes', 'sha256')} for r in results],
        'primary_specification': {'url': SPEC, 'publisher': 'W3C', 'accessed': '2026-10-10',
                                  'used': 'PNG chunk CRC, IHDR/IDAT/IEND, filter types0..4, RGBA and indexed PLTE/tRNS semantics.'},
        'duplicate_check': {'ledger_A09_A35_lines': [line for line in files['notes/IDEAS.md'].decode('utf8').splitlines() if re.search(r'\b(?:A09|A35)\b', line)],
                            'matching_map_nodes': matches,
                            'conclusion': 'A09 inspected material/XML calls, not PNG hidden channels. A35 was planned and no exact hidden-channel test was found in the map.'},
        'decoder_scope': 'PNG noninterlaced RGBA8 and indexed1/2/4/8; all eight actual assets are RGBA8. CRCs, inflated row lengths, palette bounds and zlib EOF are checked.',
        'script': text_receipt(Path(__file__).resolve(), script_bytes),
        'control_definition': CONTROL, 'potential_menu': POTENTIAL_MENU,
        'seed_reserved': SEED, 'null_count_reserved': NULL_REPLICATES,
        'dependencies': ['Python standard library only'], 'generated_manifest': [],
        'regenerate': f'python {SCRIPT} --root "{args.root}"',
        'safeguards': 'No asset edits, source/game execution, Eye/private inputs, unrelated archive member contents, external posting or peer review.',
    }
    write_json(args.output / 'INPUTS.json', inputs)
    write_json(args.output / 'RESULT.json', result)
    print(json.dumps({'status': status, 'numerical': result['numerical'], 'elapsed_seconds': result['elapsed_seconds']}, ensure_ascii=True))


if __name__ == '__main__':
    main()
