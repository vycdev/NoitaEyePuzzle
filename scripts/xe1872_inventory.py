"""Verify the step 1871 archive without reading the Eye glyphs."""
import hashlib
import json
import resource
import subprocess
from pathlib import Path

from xe1872_runtime import OUT, checkpoint, write

ARCHIVE = Path('results/exploreye_1871_20261126/xe1871_stage0.json')


def check_pins(item, checked):
    if isinstance(item, list):
        for child in item:
            check_pins(child, checked)
    elif isinstance(item, dict):
        if 'path' in item and ('sha256' in item or 'git_blob' in item):
            path = item['path']
            mode = 'git_blob' if 'git_blob' in item else 'sha256'
            key = (path, mode, item[mode])
            if key in checked:
                return
            if mode == 'git_blob':
                actual = subprocess.check_output(['git', 'rev-parse', f'HEAD:{path}'], text=True).strip()
            else:
                data = Path(path).read_bytes()
                assert len(data) == item['bytes'], path
                actual = hashlib.sha256(data).hexdigest()
            assert actual == item[mode], (path, mode, actual, item[mode])
            checked.add(key)
        else:
            for child in item.values():
                check_pins(child, checked)


if __name__ == '__main__':
    checkpoint('stage0_pin_start', stage=0)
    checked = set()
    inventory = json.loads(ARCHIVE.read_text())
    check_pins(inventory, checked)
    write('pins', {
        'manifest': str(ARCHIVE), 'status': 'VERIFIED',
        'checks': [dict(path=path, mode=mode, expected=digest) for path, mode, digest in sorted(checked)],
    })
    checkpoint('stage0_pins_verified', stage=0, pin_count=len(checked),
               children_cpu=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
               + resource.getrusage(resource.RUSAGE_CHILDREN).ru_stime)
