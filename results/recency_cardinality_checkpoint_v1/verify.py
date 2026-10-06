"""Verify this checkpoint's local bytes and original archive, optionally its staged Git blobs."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tarfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--staged', action='store_true')
    parser.add_argument('--receipt', help='fresh receipt filename within this checkpoint')
    args = parser.parse_args()
    manifest = json.loads((OUT / 'manifest.json').read_text(encoding='utf-8'))
    archive = OUT / 'original_bytes.tar'
    assert sha(archive.read_bytes()) == manifest['archive_sha256']
    with tarfile.open(archive) as saved:
        assert sorted(saved.getnames()) == sorted(row['path'] for row in manifest['files'])
        for row in manifest['files']:
            assert sha((ROOT / row['path']).read_bytes()) == row['local_sha256'], row['path']
            assert sha(saved.extractfile(row['path']).read()) == row['local_sha256'], row['path']
            if args.staged:
                raw = subprocess.check_output(['git', 'show', ':' + row['path']], cwd=ROOT)
                assert sha(raw) == row['git_lf_sha256'], row['path']
    if args.staged:
        staged_archive = subprocess.check_output(['git', 'show', ':results/recency_cardinality_checkpoint_v1/original_bytes.tar'], cwd=ROOT)
        assert sha(staged_archive) == manifest['archive_sha256'], 'staged archive'
    result = {'status': 'PASS', 'local_originals': manifest['members'],
              'archive_members': manifest['members'],
              'staged_lf_blobs': manifest['members'] if args.staged else None,
              'staged_archive': 'PASS' if args.staged else 'NOT_REQUESTED'}
    if args.receipt:
        receipt = (OUT / args.receipt).resolve()
        assert receipt.parent == OUT
        with receipt.open('x', encoding='utf-8', newline='\n') as stream:
            json.dump(result, stream, indent=2)
            stream.write('\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
