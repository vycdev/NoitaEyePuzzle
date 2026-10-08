"""Static gate for the one owner-requested historical build; never launches it.

No authentication stores, directory scans, raw corpus or current game files are
read. Source hashes and exact input paths are pinned in COMPARISON_PROTOCOL.json.
The legacy instruction scanner is a fingerprint, not a semantic decoder.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import zlib

from game_assets import executable_audit, wak_index
from mechanism_probe import parse_manifest, PAYLOAD, METADATA, SIGNATURE, END

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / 'results/historical_payload_access_v1'
BUILD = EVIDENCE / 'generated/payload-9165522404945525395'
REFERENCE = ROOT / 'results/game_assets.json'
REFERENCE_SHA = '1bbb70e8fc97d9eba9c94298c70e030d955377607375e436cb80fbf4d7ba5412'
GID = '9165522404945525395'
DEPOT = 881101
NAMES = ('noita.exe', 'noita_dev.exe', 'data/data.wak')
REQUIRED = ('noita.exe', 'data/data.wak')
MANIFEST = BUILD / '.DepotDownloader' / f'{DEPOT}_{GID}.manifest'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def checked_path(path):
    path = path.absolute()
    if '..' in path.parts or not path.is_relative_to(ROOT):
        raise ValueError('input outside workspace')
    for part in (path, *path.parents):
        try:
            info = part.lstat()
        except FileNotFoundError:
            continue
        if part.is_symlink() or getattr(info, 'st_file_attributes', 0) & 0x400:
            raise ValueError('input traverses a reparse point')
    return path


def read_exact(path):
    # Point-in-time path validation; not a guarantee against concurrent path replacement.
    path = checked_path(path)
    return path.read_bytes()


def verify_bindings(manifest_bytes, cache_checksum, files):
    if hashlib.sha1(manifest_bytes).digest() != cache_checksum:
        raise ValueError('manifest cache SHA1 mismatch')
    meta, mappings = parse_manifest(manifest_bytes)
    if meta['depot_id'] != DEPOT or meta['manifest_gid'] != GID:
        raise ValueError('wrong manifest identity')
    if not meta['clear_crc_matches']:
        raise ValueError('manifest serialized payload CRC does not match; audit format before proceeding')
    rows = []
    for name in NAMES:
        matches = [m for m in mappings if m['filename'].lower() == name]
        if not matches and name not in REQUIRED and name not in files:
            rows.append({'file': name, 'status': 'NOT_LISTED_OPTIONAL_EXECUTABLE'})
            continue
        if len(matches) != 1 or name not in files:
            raise ValueError(f'missing or ambiguous requested mapping/file: {name}')
        m, data = matches[0], files[name]
        if not m['filename_sha1_matches'] or len(data) != m['bytes'] or hashlib.sha1(data).hexdigest() != m['sha1']:
            raise ValueError(f'file/name/size SHA1 mismatch: {name}')
        end = 0
        for chunk in m['chunks']:
            start, size = chunk['offset'], chunk['bytes']
            if start != end or size <= 0 or start + size > len(data):
                raise ValueError(f'incomplete or overlapping chunk coverage: {name}')
            if hashlib.sha1(data[start:start + size]).hexdigest() != chunk['sha1']:
                raise ValueError(f'chunk SHA1 mismatch: {name}')
            end = start + size
        if end != len(data):
            raise ValueError(f'chunk coverage does not reach file end: {name}')
        rows.append({'file': name, 'status': 'MATCHES_CACHED_MANIFEST', 'bytes': len(data),
                     'sha256': sha(data), 'sha1': m['sha1'], 'matching_chunks': len(m['chunks'])})
    return {'manifest': meta, 'files': rows,
            'limit': 'Cached manifest consistency, not a verified Valve signature; signature_verified remains false.'}


def classify_executable(data, reference_hash, pairs):
    if sha(data) == reference_hash:
        return {'status': 'BYTE_IDENTICAL_TO_ARCHIVED_REFERENCE', 'sha256': sha(data)}
    try:
        audit = executable_audit(data, pairs)
    except (ValueError, StopIteration, struct.error, UnicodeError) as exc:
        return {'status': 'UNKNOWN_FORMAT_OR_SIGNATURE', 'detail': str(exc) or type(exc).__name__, 'sha256': sha(data)}
    keep = ('all150_low_words_match', 'all146_nonzero_pairs_match', 'explicit_high_pair_count',
            'low_instruction_count', 'first_low_file_offset', 'last_low_file_offset',
            'initializer_file_offset', 'initializer_va', 'raw_low_word_hits', 'raw_nonzero_high_word_hits')
    captured = {k: audit[k] for k in keep if k in audit}
    matched = audit.get('all150_low_words_match') and audit.get('all146_nonzero_pairs_match')
    return {'status': 'SUPPORTED_INSTRUCTION_FINGERPRINT_MATCH_ONLY' if matched else 'UNKNOWN_NO_COMPLETE_FINGERPRINT',
            'sha256': sha(data), 'captured': captured,
            'limit': 'Positive means recognized low stores and nonzero high pairs only. Zero-high initialization, control flow and full initializer semantics are unverified. A miss is not absence or proof of changed ciphertext.'}


def analyze():
    paths = [REFERENCE, MANIFEST, Path(str(MANIFEST) + '.sha'), *(BUILD / n for n in REQUIRED)]
    missing = [p.relative_to(ROOT).as_posix() for p in paths if not p.is_file()]
    if missing:
        return {'status': 'AWAITING_REQUESTED_PAYLOAD_OR_MANIFEST', 'missing': missing,
                'payload_bytes_read_for_integrity': False, 'payload_content_parsed': False}
    reference_bytes = read_exact(REFERENCE)
    if sha(reference_bytes) != REFERENCE_SHA:
        raise ValueError('archived reference hash changed')
    files = {n: read_exact(BUILD / n) for n in NAMES if (BUILD / n).is_file()}
    try:
        binding = verify_bindings(read_exact(MANIFEST), read_exact(Path(str(MANIFEST) + '.sha')), files)
    except (ValueError, struct.error, UnicodeError) as exc:
        return {'status': 'MANIFEST_BINDING_UNVERIFIED', 'detail': str(exc),
                'payload_bytes_read_for_integrity': True, 'payload_content_parsed': False}
    reference = json.loads(reference_bytes)
    pairs = [row['pairs'] for row in reference['binaries']['noita.exe']['eye_constants']]
    assert len(pairs) == 9 and sum(map(len, pairs)) == 150
    binaries = {n: classify_executable(files[n], reference['binaries'][n]['sha256'], pairs)
                for n in NAMES[:2] if n in files}
    archive = files['data/data.wak']
    wak = {'sha256': sha(archive), 'bytes': len(archive),
           'byte_identical_to_archived_reference': sha(archive) == reference['wak']['sha256']}
    try:
        wak['entry_count'] = len(wak_index(archive))
    except (ValueError, struct.error, UnicodeError) as exc:
        wak['index_status'] = 'UNKNOWN_FORMAT'
        wak['index_detail'] = str(exc)
    return {'status': 'STATIC_COMPARISON_RECORDED_NOT_A_DECODER', 'binding': binding,
            'binaries': binaries, 'wak': wak, 'reference_sha256': REFERENCE_SHA,
            'payload_bytes_read_for_integrity': True, 'payload_content_parsed': True,
            'limits': ['No code or game execution and no plaintext/key recovery.',
                       'All-nine modern packed constants were previously public; this is not a ninth-message holdout.',
                       'A differing WAK hash proves byte difference only; no archive asset contents inspected.',
                       'Unsupported signatures remain unknown; no inference of missing Eye data.']}


def fake_pe(pairs, raw=512, rva=4096, base=0x400000, signature=True):
    code = bytearray(b'\x55\x8b\xec')
    for group in pairs:
        for lo, hi in group:
            code += (b'\xc7\x45\xb4' if signature else b'\x90\x90\x90') + struct.pack('<I', lo)
            code += b'\xc7\x45\xb8' + struct.pack('<I', hi)
            code += b'\x90' * 4
    code += b'\xc3'
    data = bytearray(raw + len(code))
    data[:2] = b'MZ'
    struct.pack_into('<I', data, 0x3c, 0x80)
    data[0x80:0x84] = b'PE\x00\x00'
    struct.pack_into('<HH', data, 0x84, 0x14c, 1)
    struct.pack_into('<H', data, 0x94, 0xe0)
    struct.pack_into('<H', data, 0x98, 0x10b)
    struct.pack_into('<I', data, 0x98 + 28, base)
    off = 0x98 + 0xe0
    data[off:off + 8] = b'.text\x00\x00\x00'
    struct.pack_into('<4I', data, off + 8, len(code), rva, len(code), raw)
    data[raw:] = code
    return bytes(data)


def vi(n):
    out = bytearray()
    while n >= 128:
        out.append((n & 127) | 128)
        n >>= 7
    return bytes(out) + bytes([n])


def field(n, value):
    return vi(n << 3) + vi(value) if isinstance(value, int) else vi((n << 3) | 2) + vi(len(value)) + value


def fake_manifest(files, gid=GID):
    payload = b''
    for name, data in files.items():
        row = field(1, name.encode()) + field(2, len(data)) + field(4, hashlib.sha1(name.lower().encode()).digest()) + field(5, hashlib.sha1(data).digest())
        mid = len(data) // 2
        for start, end in ((0, mid), (mid, len(data))):
            row += field(6, field(1, hashlib.sha1(data[start:end]).digest()) + field(3, start) + field(4, end - start))
        payload += field(1, row)
    crc = zlib.crc32(struct.pack('<I', len(payload)) + payload)
    meta = field(1, DEPOT) + field(2, int(gid)) + field(3, 1589984945) + field(9, crc)
    return b''.join(struct.pack('<II', magic, len(data)) + data for magic, data in ((PAYLOAD, payload), (METADATA, meta), (SIGNATURE, b''))) + struct.pack('<I', END)


def self_check():
    lengths = (14, 15, 17, 15, 20, 18, 17, 17, 17)
    flat = [(0xa1000000 + i, 0 if i < 4 else 0x71000000 + i) for i in range(150)]
    pairs, start = [], 0
    for length in lengths:
        pairs.append(flat[start:start + length])
        start += length
    good = fake_pe(pairs)
    positive = classify_executable(good, '', pairs)
    assert positive['status'] == 'SUPPORTED_INSTRUCTION_FINGERPRINT_MATCH_ONLY'
    assert positive['captured']['explicit_high_pair_count'] == 150
    shifted = classify_executable(fake_pe(pairs, raw=1024, rva=8192, base=0x600000), '', pairs)
    assert shifted['status'] == positive['status']
    assert shifted['captured']['initializer_file_offset'] == 1024 and shifted['captured']['initializer_va'] == 0x602000
    cases = {'supported': positive['status'], 'relocated_supported': shifted['status']}
    for label, offset in [('low_mutation', 512 + 6), ('nonzero_high_mutation', 512 + 3 + 4 * 18 + 10)]:
        mutated = bytearray(good)
        mutated[offset] ^= 1
        result = classify_executable(bytes(mutated), '', pairs)
        assert result['status'].startswith('UNKNOWN')
        cases[label] = result['status']
    alternatives = {'literal_data_without_low_store': fake_pe(pairs, signature=False), 'not_pe': b'not a PE'}
    pe64 = bytearray(good)
    struct.pack_into('<H', pe64, 0x84, 0x8664)
    struct.pack_into('<H', pe64, 0x98, 0x20b)
    alternatives['unsupported_x64'] = bytes(pe64)
    for label, data in alternatives.items():
        result = classify_executable(data, '', pairs)
        assert result['status'].startswith('UNKNOWN')
        cases[label] = result['status']
    assert classify_executable(good, sha(good), pairs)['status'] == 'BYTE_IDENTICAL_TO_ARCHIVED_REFERENCE'
    cases['byte_identity'] = True
    # High words via registers are intentionally unverified even when other words match.
    register_high = bytearray(good)
    for i in range(4):
        at = 512 + 3 + i * 18 + 7
        register_high[at:at + 7] = b'\x89\x4d\xb8' + b'\x90' * 4
    assert classify_executable(bytes(register_high), '', pairs)['status'] == 'SUPPORTED_INSTRUCTION_FINGERPRINT_MATCH_ONLY'
    cases['unknown_zero_high_value_is_not_promoted_to_semantic_identity'] = True
    files = {'noita.exe': good, 'data/data.wak': struct.pack('<4I', 0, 0, 16, 0)}
    manifest = fake_manifest(files)
    binding = verify_bindings(manifest, hashlib.sha1(manifest).digest(), files)
    assert binding['manifest']['signature_verified'] is False
    assert all(r.get('matching_chunks') == 2 for r in binding['files'] if r['file'] in REQUIRED)
    cases['valid_manifest_bindings'] = True
    changed = dict(files, **{'noita.exe': good[:-1] + b'\x00'})
    wrong = fake_manifest(files, gid='1')
    for label, m, checksum, content in [('bad_file_hash', manifest, hashlib.sha1(manifest).digest(), changed),
                                       ('wrong_manifest_id', wrong, hashlib.sha1(wrong).digest(), files),
                                       ('bad_cache_checksum', manifest, b'\x00' * 20, files)]:
        try:
            verify_bindings(m, checksum, content)
        except ValueError:
            cases[label] = 'REJECTED_BEFORE_CONTENT_ANALYSIS'
        else:
            raise AssertionError(label)
    return {'status': 'SYNTHETIC_STATIC_GATE_CONTROLS_PASS', 'cases': cases,
            'input_scope': 'Literal synthetic PE32/PE32+ and manifest fixtures only; no game, corpus, authentication or historical files opened.',
            'limits': 'These are parser/integrity controls, not key-recovery calibration or historical payload evidence.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--self-check', action='store_true')
    mode.add_argument('--analyze', action='store_true')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    output_path = checked_path(args.output)
    if output_path.parent != EVIDENCE or output_path.exists():
        parser.error('--output must be a new file directly in the fixed evidence directory')
    result = self_check() if args.self_check else analyze()
    result['source_sha256'] = sha(Path(__file__).read_bytes())
    with output_path.open('x', encoding='utf-8', newline='\n') as output:
        output.write(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
