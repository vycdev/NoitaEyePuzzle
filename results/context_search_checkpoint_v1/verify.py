"""Verify original local/archive bytes and optionally the exact staged blobs."""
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
    parser = argparse.ArgumentParser()
    parser.add_argument('--staged', action='store_true')
    parser.add_argument('--receipt')
    args = parser.parse_args()
    manifest = json.loads((OUT / 'manifest.json').read_bytes())
    archive = OUT / 'original_bytes.tar'
    assert sha(archive.read_bytes()) == manifest['archive_sha256']
    with tarfile.open(archive) as saved:
        assert sorted(saved.getnames()) == sorted(row['path'] for row in manifest['files'])
        for row in manifest['files']:
            assert sha((ROOT / row['path']).read_bytes()) == row['local_sha256'], row['path']
            assert sha(saved.extractfile(row['path']).read()) == row['local_sha256'], row['path']
            if args.staged:
                blob = subprocess.check_output(['git', 'show', ':' + row['path']], cwd=ROOT)
                assert sha(blob) == row['git_lf_sha256'], row['path']
    if args.staged:
        staged = subprocess.check_output(['git', 'show', ':results/context_search_checkpoint_v1/original_bytes.tar'], cwd=ROOT)
        assert sha(staged) == manifest['archive_sha256']
    result = {'status': 'PASS', 'local_originals': manifest['members'], 'archive_members': manifest['members'],
              'staged_blobs': manifest['members'] if args.staged else None}
    if args.receipt:
        path = (OUT / args.receipt).resolve()
        assert path.parent == OUT
        with path.open('x', encoding='utf-8', newline='\n') as handle:
            json.dump(result, handle, indent=2)
            handle.write('\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
