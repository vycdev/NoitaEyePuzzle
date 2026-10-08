"""Reuse the frozen historical comparison for the source-selected 1.0 payload."""
import json
from pathlib import Path
import compare_historical_payload as core

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / 'results/historical_first_release_v1'


if __name__ == '__main__':
    protocol = json.loads((EVIDENCE / 'PROTOCOL.json').read_text(encoding='utf-8'))
    for name, digest in protocol['source_sha256'].items():
        assert core.sha((ROOT / name).read_bytes()) == digest, name
    core.GID = protocol['target']['manifest']
    assert core.GID == '2326595580679356504'
    core.BUILD = ROOT / protocol['payload_directory']
    core.MANIFEST = core.BUILD / '.DepotDownloader' / f'{core.DEPOT}_{core.GID}.manifest'
    result = core.analyze()
    result['source_sha256'] = core.sha(Path(__file__).read_bytes())
    result['comparison_source_sha256'] = core.sha((ROOT / 'scripts/compare_historical_payload.py').read_bytes())
    result['expected_manifest'] = core.GID
    with (EVIDENCE / 'COMPARISON.json').open('x', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))
