"""Inspect one allowlisted cached file index without launching Steam tooling."""
from __future__ import annotations

import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import struct
import zlib

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'scripts/mechanism_probe.py'
BASE = ROOT / 'results/historical_first_release_v1/generated/payload-2326595580679356504'
MANIFEST = BASE / '.DepotDownloader/881101_2326595580679356504.manifest'
TARGET = 'data/translations/common_new.csv'
OUTPUT = ROOT / 'results/historical_runtime_translations_20261016/CACHED_MANIFEST_TARGET.json'


def main() -> None:
    # Select only pure parser definitions; importing the full workflow would
    # expose unrelated cache and game-file access in its main entry point.
    source = SOURCE.read_bytes()
    assert hashlib.sha256(source).hexdigest() == 'c28bc94fdea142d8cbe2bbb3c3479a9b57225ead638bfcc86f1d12f323af7efb'
    wanted = {'varint', 'fields', 'single', 'parse_manifest', 'controls'}
    constants = {'PAYLOAD', 'METADATA', 'SIGNATURE', 'END'}
    selected = [ast.ImportFrom(module='__future__', names=[ast.alias(name='annotations')], level=0)]
    for node in ast.parse(source.decode('utf-8-sig')).body:
        if isinstance(node, ast.FunctionDef) and node.name in wanted:
            selected.append(node)
        elif isinstance(node, ast.Assign) and all(isinstance(t, ast.Name) and t.id in constants for t in node.targets):
            selected.append(node)
    ns = dict(hashlib=hashlib, struct=struct, zlib=zlib, datetime=datetime, timezone=timezone)
    exec(compile(ast.fix_missing_locations(ast.Module(body=selected, type_ignores=[])), str(SOURCE), 'exec'), ns)
    controls = ns['controls']()
    data = MANIFEST.read_bytes()
    assert hashlib.sha256(data).hexdigest() == 'de5c1f771ab5622a8d84a4b28b5ecfd95cf87784f4fb5e1c047b05d6683ff84f'
    summary, mappings = ns['parse_manifest'](data)
    assert summary['depot_id'] == 881101 and summary['manifest_gid'] == '2326595580679356504'
    assert summary['clear_crc_matches']
    entries = [r for r in mappings if r['filename'].lower() == TARGET]
    assert len(entries) <= 1
    payload = BASE / TARGET
    local = {'path': payload.relative_to(ROOT).as_posix(), 'exists': payload.is_file()}
    if payload.is_file():
        content = payload.read_bytes()
        local.update(bytes=len(content), sha1=hashlib.sha1(content).hexdigest(), sha256=hashlib.sha256(content).hexdigest())
        local['manifest_match'] = bool(entries) and len(content) == entries[0]['bytes'] and local['sha1'] == entries[0]['sha1']
    result = {
        'status': 'STATIC_CACHED_MANIFEST_TARGET_LOOKUP_ONLY', 'controls': controls,
        'parser': {'path': SOURCE.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(source).hexdigest(), 'selected_functions': sorted(wanted)},
        'manifest_path': MANIFEST.relative_to(ROOT).as_posix(), 'manifest_bytes': len(data),
        'summary': summary, 'target_entries': entries, 'local_target': local,
        'authentication_or_network_used': False,
        'signature_limit': 'Cached manifest signature is not cryptographically verified.',
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
