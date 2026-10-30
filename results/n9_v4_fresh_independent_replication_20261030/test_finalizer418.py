"""Controls exercise the actual finalizer at the scheduled 8+4 size."""
import copy
import json
from pathlib import Path
from finalizer418 import PLANTS, NULLS, finalize, seal, verify

def rejected(f):
    try:
        f()
    except (ValueError, KeyError):
        return
    raise AssertionError('expected rejection')

def main():
    p = [dict(tag=t, status='COMPLETE', distance=9, length=476, certified=True, classification=None) for t in PLANTS]
    n = [dict(tag=t, status='COMPLETE', accepted=False) for t in NULLS]
    base = finalize(p, n)
    assert base['verdict'] == 'REPLICATES' and base['successes'] == 8
    x = copy.deepcopy(p)
    for r in x[:3]: r.update(distance=10, classification='INFORMATION')
    assert finalize(x, n)['verdict'] == 'DOES_NOT_REPLICATE'
    x = copy.deepcopy(p)
    for r in x[:2]: r.update(distance=10, classification='UNRESOLVED')
    assert finalize(x, n)['verdict'] == 'DOES_NOT_REPLICATE'
    x = copy.deepcopy(n); x[0]['accepted'] = True
    assert finalize(p, x)['verdict'] == 'DOES_NOT_REPLICATE'
    x = copy.deepcopy(n); x[0]['status'] = 'TIMEOUT'
    assert finalize(p, x)['verdict'] == 'INCOMPLETE'
    rejected(lambda: finalize(p[:-1], n))
    rejected(lambda: finalize(p[:-1] + p[:1], n))
    x = copy.deepcopy(p); x[0]['distance'] = '9'
    rejected(lambda: finalize(x, n))
    original = seal(base)
    altered = copy.deepcopy(base); altered['verdict'] = 'INCOMPLETE'
    rejected(lambda: verify(altered, original))
    # A replaced digest cannot authenticate altered content; reconstruction must
    # compare with the separately sealed, original expected science product.
    assert seal(altered) != original
    assert verify(base, original)
    out = {'status': 'PASS', 'tests': ['98% integer boundary 9/476 versus 10/476', 'success and miss thresholds', 'accepted null', 'timeout', 'missing', 'duplicate', 'malformed grade', 'changed product and original seal']}
    Path(__file__).with_name('FINALIZER_CONTROL.json').write_text(json.dumps(out, indent=2, sort_keys=True)+'\n')
    print(json.dumps(out))

if __name__ == '__main__': main()
