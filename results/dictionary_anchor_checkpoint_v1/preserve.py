"""Preserve original local bytes and verify their Git-normalized counterparts."""
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
FOLDERS = ['results/dictionary_anchor_checkpoint_v1', 'results/anchored_natural_benchmark_v1', 'results/anchored_placement_peer_v1', 'results/anchored_placement_v1', 'results/dictionary_capacity_actual_peer_v1', 'results/dictionary_capacity_actual_peer_v2', 'results/dictionary_capacity_actual_peer_v3', 'results/dictionary_capacity_root_v1', 'results/dictionary_mechanism_design_v1', 'results/lzw_pair_actual_peer_v1', 'results/lzw_pair_actual_peer_v2', 'results/lzw_pair_invariant_design_v1', 'results/lzw_pair_root_v1', 'new results/dictionary_capacity_peer_v1']
FILES = ['data/research-map.json', 'research-map.html', 'README.md']
GENERATED = {'original_bytes.tar', 'ARCHIVE_MANIFEST.json', 'STAGED_VERIFICATION.json'}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def normalized(raw, path):
    binary = path.suffix.lower() in {'.exe', '.gz', '.tar', '.png', '.zip'} or b'\0' in raw
    return raw if binary else raw.replace(b'\r\n', b'\n')


def save(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write('\n')


def create():
    paths = {ROOT / rel for rel in FILES}
    for rel in FOLDERS:
        if not (ROOT / rel).is_dir():
            raise ValueError('Missing checkpoint directory: ' + rel)
        for p in (ROOT / rel).rglob('*'):
            if '__pycache__' in p.parts or p.suffix in {'.pyc', '.pyo'}:
                continue
            if p.parent == OUT and p.name in GENERATED:
                continue
            if p.is_symlink():
                raise ValueError('Unexpected symbolic link: ' + str(p))
            if p.is_file():
                paths.add(p)
    archive = OUT / 'original_bytes.tar'
    rows = []
    with archive.open('xb') as stream, tarfile.open(fileobj=stream, mode='w') as tar:
        for p in sorted(paths):
            if not p.resolve().is_relative_to(ROOT):
                raise ValueError('Outside workspace')
            rel, raw = p.relative_to(ROOT).as_posix(), p.read_bytes()
            info = tarfile.TarInfo(rel)
            info.size = len(raw)
            info.mode = 0o644
            tar.addfile(info, io.BytesIO(raw))
            rows.append({'path': rel, 'bytes': len(raw), 'local_sha256': sha(raw),
                         'git_lf_sha256': sha(normalized(raw, p))})
    with tarfile.open(archive, 'r') as tar:
        for row in rows:
            assert sha(tar.extractfile(row['path']).read()) == row['local_sha256']
    save('ARCHIVE_MANIFEST.json', {'format': 'original-bytes-and-git-lfsafe-v1',
        'files': rows, 'file_count': len(rows), 'archive_bytes': archive.stat().st_size,
        'archive_sha256': sha(archive.read_bytes()), 'local_and_archive_verified': True,
        'scope': 'Explicit checkpoint directories and page sources only. Original local bytes in tar; text Git-LF hashes recorded separately. No private fixture, raw/ninth corpus or unrelated scratch read.'})
    print(json.dumps({'status': 'ARCHIVED', 'file_count': len(rows), 'archive_bytes': archive.stat().st_size}))


def staged_bytes(rel):
    return subprocess.check_output(['git', 'show', ':' + rel], cwd=ROOT, stderr=subprocess.DEVNULL)


def verify_stage():
    manifest = json.loads((OUT / 'ARCHIVE_MANIFEST.json').read_bytes())
    archive = OUT / 'original_bytes.tar'
    assert sha(archive.read_bytes()) == manifest['archive_sha256']
    with tarfile.open(archive, 'r') as tar:
        for row in manifest['files']:
            assert sha((ROOT / row['path']).read_bytes()) == row['local_sha256'], row['path']
            assert sha(tar.extractfile(row['path']).read()) == row['local_sha256'], row['path']
            assert sha(staged_bytes(row['path'])) == row['git_lf_sha256'], row['path']
    assert sha(staged_bytes(archive.relative_to(ROOT).as_posix())) == manifest['archive_sha256']
    mp = OUT / 'ARCHIVE_MANIFEST.json'
    assert staged_bytes(mp.relative_to(ROOT).as_posix()) == normalized(mp.read_bytes(), mp)
    result = {'status': 'PASS', 'local_archive_staged_files_checked': manifest['file_count'],
        'archive_sha256': manifest['archive_sha256'], 'manifest_staged_matches': True,
        'note': 'This verification receipt is created after the immutable original-byte archive and is not a member of it.'}
    save('STAGED_VERIFICATION.json', result)
    print(json.dumps(result))


if __name__ == '__main__':
    {'create': create, 'verify-stage': verify_stage}[sys.argv[1]]()
