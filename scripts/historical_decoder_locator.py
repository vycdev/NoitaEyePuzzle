"""Locate a compiled base-7 decoder fingerprint; no game execution or decoding.

The known modern constructor is reconstructed from its archived disassembly.
This is a compiler-shape locator, not a whole-family cipher exclusion.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct

from game_assets import pe_sections
from compare_historical_payload import read_exact, checked_path, BUILD

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/historical_decoder_locator_v1'
ASM = ROOT / 'results/noita_eye_initializer.asm'
REF_SHA = '9abbb080dc84f09f13cdd7ed8a5a28d4dc685b45b179c7528a958ac675f89c7c'
FRAGMENT_VA = 0x61fd33
FRAGMENT_END = 0x61fd74
EXPECTED = {'noita.exe': 'b3ae7b41d771c0d039458c1341e0f7f2e708a3a67891eda253e3abcbb3ffcbe2',
            'noita_dev.exe': '981d99582b630fd52928d76042abb24c3419eead0e5e8c9b596fa1d3aa3181d9'}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def reference():
    lines = read_exact(ASM).decode('utf-8').splitlines()
    records = [(int(p[0], 16), bytes.fromhex(p[1])) for line in lines if (p := line.split(maxsplit=2))]
    start = records[0][0]
    code = bytearray()
    for address, data in records:
        assert address == start + len(code)
        code += data
    assert sha(code) == REF_SHA
    fragment = bytes(code[FRAGMENT_VA-start:FRAGMENT_END-start])
    calls = [a-FRAGMENT_VA for a, b in records if FRAGMENT_VA <= a < FRAGMENT_END and b[0] == 0xe8]
    assert calls == [6, 25, 60]
    wild = {i for c in calls for i in range(c+1, c+5)}
    pattern = b''.join(b'.' if i in wild else re.escape(bytes([b])) for i, b in enumerate(fragment))
    return start, bytes(code), re.compile(pattern, re.S)


def locate(code, va, pattern):
    calls = []
    # Candidate only: raw byte matching does not prove instruction alignment/dataflow.
    for m in re.finditer(rb'\x6a\x00\x6a\x07.{0,20}?\xe8(.{4})', code, re.S):
        at = m.end()-5
        target = va+at+5+struct.unpack('<i', m[1])[0]
        calls.append((m.start(), at, target))
    pairs = [(a[0], b[0], a[2]) for i, a in enumerate(calls) for b in calls[i+1:]
             if 0 < b[0]-a[0] <= 128 and a[2] == b[2]]
    masks = [m.start() for m in pattern.finditer(code)]
    strong = [p for p in pairs if p[0] in masks and p[1]-p[0] == 15]
    return {'division_argument_call_count': len(calls), 'same_target_pair_count': len(pairs),
            'masked_fragment_count': len(masks), 'combined_candidate_count': len(strong),
            'pairs': pairs, 'combined_candidates': strong}


def controls():
    va, code, pattern = reference()
    expected = FRAGMENT_VA-va
    positive = locate(code, va, pattern)
    assert positive['combined_candidates'] == [(expected, expected+15, 0xdfdc80)]
    relocated = locate(code, va+0x10000, pattern)
    assert relocated['combined_candidates'] == [(expected, expected+15, 0xe0dc80)]
    altered = bytearray(code)
    changes = 0
    for m in re.finditer(rb'\xc7\x45[\xb4\xb8](.{4})', code[:expected], re.S):
        altered[m.start()+3:m.end()] = b'\xa5'*4
        changes += 1
    assert changes >= 150 and locate(altered, va, pattern) == positive
    base10 = code.replace(b'\x6a\x00\x6a\x07', b'\x6a\x00\x6a\x0a')
    assert locate(base10, va, pattern)['combined_candidate_count'] == 0
    different = bytearray(code)
    disp = expected+26
    struct.pack_into('<i', different, disp, struct.unpack_from('<i', different, disp)[0]+1)
    different_result = locate(different, va, pattern)
    assert different_result['masked_fragment_count'] == 1 and different_result['combined_candidate_count'] == 0
    single = code[expected:expected+11]
    assert locate(single, va, pattern)['same_target_pair_count'] == 0
    return {'status': 'CONTROLS_PASS', 'modern_positive': positive,
            'relocation_pass': True, 'changed_initializer_stores': changes,
            'changed_constants_pass': True, 'base10_rejected': True,
            'different_helper_rejected_despite_mask_match': True, 'single_call_rejected': True,
            'limit': 'Known-byte unit controls; no statistical precision estimate, general binary recovery or cipher-key calibration.'}


def historical():
    _, _, pattern = reference()
    results = {}
    for name, expected in EXPECTED.items():
        data = read_exact(BUILD/name)
        assert sha(data) == expected
        image_base, sections = pe_sections(data)
        section = next(s for s in sections if s['name'] == '.text')
        raw, size = section['raw_offset'], section['raw_size']
        result = locate(data[raw:raw+size], image_base+section['rva'], pattern)
        result['status'] = 'CANDIDATE_REQUIRES_CODE_REVIEW' if result['combined_candidate_count'] else 'UNKNOWN_NO_COMBINED_MATCH'
        result['sha256'] = expected
        result['text_raw_offset'] = raw
        result['text_va'] = image_base+section['rva']
        results[name] = result
    return {'status': 'BOUNDED_COMPILED_DECODER_LOCATOR', 'binaries': results,
            'limits': ['No execution, historical constant extraction or WAK inspection.',
                       'Byte matches do not prove instruction alignment or actual use; misses do not prove absence.',
                       'Modern all-nine data/code were previously examined; no fresh ninth-message test.']}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode', choices=['controls', 'historical'])
    args = p.parse_args()
    output = checked_path(OUT/(args.mode.upper()+'.json'))
    if output.exists():
        raise FileExistsError(output)
    result = controls() if args.mode == 'controls' else historical()
    result['source_sha256'] = sha(Path(__file__).read_bytes())
    with output.open('x', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))
