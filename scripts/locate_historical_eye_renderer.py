"""Locate exact glyph-builder anchors in three pinned executables; never run them."""

import hashlib
import json
from pathlib import Path
import struct
import sys

from game_assets import pe_sections


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/historical_renderer_v1'
# Read from the bounded October glyph-builder disassembly, not from May bytes.
WORDS = {
    'glyph0_low': 0xAEFABCB8,
    'glyph1_low': 0x4681BCF8,
    'glyph2_low': 0xE684BCB8,
    'glyph3_low': 0x46F8BCB8,
    'glyph4_low': 0x4AFBBCB8,
    'xor_low': 0xB6C51DB5,
    'add_low': 0x2062820B,
}


def scan(data):
    base, sections = pe_sections(data)
    code = next(s for s in sections if s['name'] == '.text')
    start = code['raw_offset']
    body = data[start:start + code['raw_size']]
    hits = {}
    for name, value in WORDS.items():
        pattern = struct.pack('<I', value)
        offsets = []
        cursor = 0
        while (found := body.find(pattern, cursor)) >= 0:
            offsets.append(start + found)
            cursor = found + 1
            if len(offsets) > 64:
                raise ValueError('UNKNOWN: more than64 hits for one frozen word')
        hits[name] = offsets
    anchors = []
    for first in sorted({offset for offsets in hits.values() for offset in offsets}):
        nearby = {name: [o for o in offsets if first <= o < first + 1024]
                  for name, offsets in hits.items()}
        if all(nearby.values()):
            anchors.append({'first_file_offset': first,
                            'first_va': hex(base + code['rva'] + first - start),
                            'hits': nearby})
    return {'image_base': hex(base), 'text_section': code,
            'word_hits': hits, 'candidate_windows': anchors,
            'status': 'CANDIDATE_GLYPH_ANCHOR' if anchors else 'UNKNOWN_NO_GLYPH_ANCHOR'}


def main():
    protocol_bytes = (OUT / 'LOCATOR_PROTOCOL.json').read_bytes()
    protocol = json.loads(protocol_bytes)
    for path, expected in protocol['source_sha256'].items():
        actual = hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError('Frozen source mismatch: ' + path)
    results = {}
    for label, target in protocol['inputs'].items():
        data = (ROOT / target['path']).read_bytes()
        actual = hashlib.sha256(data).hexdigest()
        if actual != target['sha256']:
            raise ValueError('Executable hash mismatch: ' + label)
        results[label] = {'sha256': actual, 'bytes': len(data), **scan(data)}
    if not results['october_retail_control']['candidate_windows']:
        raise ValueError('Positive control failed; do not interpret May results')
    result = {
        'status': 'STATIC_LOCATOR_COMPLETE_NOT_A_DECODER',
        'protocol_sha256': hashlib.sha256(protocol_bytes).hexdigest(),
        'source_sha256': protocol['source_sha256'],
        'anchors': {name: hex(value) for name, value in WORDS.items()},
        'executables': results,
        'limits': ['Exact embedded words within a1024-byte window, not semantic equivalence.',
                   'A miss does not establish absent Eye code or changed ciphertext.',
                   'No game execution, archive asset access or message-body analysis.'],
    }
    (OUT / 'LOCATOR_RESULT.json').write_text(json.dumps(result, indent=2) + '\n',
                                           encoding='utf-8', newline='\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
