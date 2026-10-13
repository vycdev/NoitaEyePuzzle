"""Restore required historical screen12 audit inputs without running science."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import zlib

ALLOWED_CONTEXT = ['AGENTS.md', 'notes/ARBITRARY_LETTER_CUTS_PLAN_20261013.md',
                   'notes/IDEAS.md', 'notes/SOLVE_GOAL.md']
ALLOWED_PAYLOADS = ['generated/EPOCH01_CONTROLS.json', 'generated/EPOCH01_INPUTS.json',
                    'IMPLEMENTATION_EPOCHS.json']


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def serialize(value):
    return (json.dumps(value, ensure_ascii=True, sort_keys=True, indent=2)+'\n').encode('utf8')


def read_json(path):
    return json.loads(Path(path).read_bytes().decode('utf8'))


def checked(raw, expected, label):
    assert pin(raw) == expected, 'byte mismatch: '+label
    return raw


def put(root, relative, raw):
    target = root/relative
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        assert target.read_bytes() == raw, 'refusing to overwrite different bytes: '+str(target)
    else:
        with target.open('xb') as stream:
            stream.write(raw)
    return {'path': relative, **pin(raw)}


def restore(repository, output, package):
    manifest = read_json(package/'AUX_MANIFEST.json')
    for item in manifest['files']:
        relative = item['path']
        assert relative in ['restore_epoch01.py', 'EPOCH01_SOURCE_DELTA.json',
                            'EPOCH01_RECEIPT_PAYLOADS.json', 'AUDIT_RESTORE.md',
                            'AUDIT_RESTORATION_CHECK.json']
        checked((package/relative).read_bytes(), {'bytes': item['bytes'], 'sha256': item['sha256']}, relative)
    delta = read_json(package/'EPOCH01_SOURCE_DELTA.json')
    assert delta['base_source_path'] == 'scripts/tier1_arbitrary_letter_cuts.py'
    raw = checked((repository/delta['base_source_path']).read_bytes(), delta['base_source'], 'final committed source')
    lines = raw.decode('utf8').splitlines(keepends=True)
    cursor, result = 0, []
    for edit in delta['edits']:
        start, end = edit['start_line_zero_based'], edit['end_line_exclusive']
        assert cursor <= start <= end <= len(lines)
        result.extend(lines[cursor:start])
        result.extend(edit['replacement_lines'])
        cursor = end
    result.extend(lines[cursor:])
    restored_source = checked(''.join(result).encode('utf8'), delta['restored_source'], 'epoch01 source')
    receipts = read_json(package/'EPOCH01_RECEIPT_PAYLOADS.json')
    assert sorted(receipts['files']) == sorted(ALLOWED_PAYLOADS)
    context_spec = receipts['context']
    assert context_spec['paths'] == ALLOWED_CONTEXT
    commit = context_spec['commit']
    assert len(commit) == 40 and all(ch in '0123456789abcdef' for ch in commit)
    context = {}
    for relative in ALLOWED_CONTEXT:
        blob = subprocess.check_output(['git', 'show', commit+':'+relative], cwd=repository)
        context[relative] = blob.decode('utf8').replace('\r\n', '\n').replace('\r', '\n')
    context_raw = checked(serialize(context), context_spec['decoded_pin'], 'epoch01 allowed Git context')
    buffer = io.BytesIO()
    with gzip.GzipFile(fileobj=buffer, mode='wb', filename='', compresslevel=9, mtime=0) as stream:
        stream.write(context_raw)
    context_gzip = checked(buffer.getvalue(), context_spec['raw_pin'], 'epoch01 context gzip')
    restored = [put(output, 'generated/EPOCH01_SOURCE_SNAPSHOT.py', restored_source)]
    for relative in ALLOWED_PAYLOADS:
        item = receipts['files'][relative]
        raw = checked(item['UTF8_text'].encode('utf8'), item['raw_pin'], relative)
        restored.append(put(output, relative, raw))
    restored.append(put(output, 'generated/EPOCH01_CONTEXT_SNAPSHOT.json.gz', context_gzip))
    return {'status': 'EXACT_AUDIT_RESTORATION_PASS', 'restored_files': restored,
            'context_decoded_pin': pin(context_raw), 'Git_context_commit': commit,
            'allowed_context_paths': ALLOWED_CONTEXT, 'canonical_reads': 0, 'scientific_runs': 0,
            'old_script_executed': False, 'Python': sys.version, 'zlib_runtime': zlib.ZLIB_RUNTIME_VERSION}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--repository', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    result = restore(args.repository.resolve(), args.out.resolve(), Path(__file__).resolve().parent)
    print(json.dumps(result, ensure_ascii=True, sort_keys=True))


if __name__ == '__main__':
    main()
