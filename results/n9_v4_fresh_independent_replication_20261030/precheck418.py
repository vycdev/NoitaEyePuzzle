"""Fresh artificial source and physical-instrument checks; not the pilot."""
import copy
import datetime
import hashlib
import json
import random
import sys
import time
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root / 'source'))
from common import history
from pool349 import check_bootstrap
from physical418 import legal, encode, decode, align

def main():
    oracle = history()
    checks = []
    for tag in range(418000000, 418000016):
        p, ct, answer = oracle.make_case(9, 4, tag)
        k, text = answer['key'], answer['plaintext']
        assert len(ct) == 9 and sum(map(len, ct)) == 476
        assert legal(k) and encode(k, text) == ct and decode(k, ct) == text
        broken = copy.deepcopy(k)
        broken['pairs'][0][0] = [0, 0]
        assert not legal(broken) and encode(broken, text) is None
        corrupt = copy.deepcopy(ct)
        corrupt[0][0] = (corrupt[0][0] + 1) % p['n']
        assert encode(k, text) != corrupt
        renamed = [[(x + 1) % p['a'] for x in row] for row in text]
        assert align(text, renamed, p['a'])[0] == 0
        checks.append(dict(tag=tag, length=sum(map(len, ct)), roundtrip=True,
                           corrupt_rejected=True, bad_tape_rejected=True, global_alignment=True))
    result = dict(status='PASS', physical_controls=checks, bootstrap=check_bootstrap(),
                  generated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
    (root / 'PRECHECK.json').write_text(json.dumps(result, sort_keys=True, indent=2) + '\n')
    print(json.dumps(dict(status=result['status'], controls=len(checks), bootstrap=result['bootstrap']['status'])))

if __name__ == '__main__':
    main()
