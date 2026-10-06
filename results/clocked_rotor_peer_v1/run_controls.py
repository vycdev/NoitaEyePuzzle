"""Run and preserve the independent synthetic control suite exclusively."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

import peer_controls

HERE = Path(__file__).resolve().parent
OUT = HERE / 'controls'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def save(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2)
        f.write('\n')


def main():
    assert sys.flags.optimize == 0
    OUT.mkdir(exist_ok=False)
    source = Path(peer_controls.__file__).resolve()
    source_hash = sha(source.read_bytes())
    protocol = {'utc': datetime.now(timezone.utc).isoformat(),
                'source': str(source.relative_to(HERE.parents[1])).replace('\\','/'),
                'source_sha256': source_hash,
                'scope': 'synthetic-only exhaustive small residual-set controls and positive 83 plant'}
    save(OUT/'STARTED.json', protocol)
    save(OUT/'EXECUTION_STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(),
                                       'source_sha256': source_hash})
    result = peer_controls.exhaustive_small()
    plant = peer_controls.positive_83_plant()
    result = {'status': 'PASS', 'small_exhaustive': result,
              'positive_83': plant, 'scope': protocol['scope'],
              'source_sha256': source_hash}
    save(OUT/'result.json', result)
    save(OUT/'COMPLETION.json', {'utc': datetime.now(timezone.utc).isoformat(),
                                'status': 'PASS', 'source_sha256': source_hash,
                                'result_sha256': sha((OUT/'result.json').read_bytes())})
    print(json.dumps(result))


if __name__ == '__main__':
    main()
