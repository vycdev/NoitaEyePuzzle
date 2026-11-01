print('ENTRY820_WORKER', flush=True)
import faulthandler
import signal
faulthandler.enable()
signal.alarm(0)
import os
import sys
from pathlib import Path
D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
os.environ.update(TMPDIR=str(D/'generated/tmp'), XDG_CACHE_HOME=str(D/'generated/cache'))
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[key] = '1'
import datetime
import json
import resource
import time
from common820 import dump, digest


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def main():
    mode = sys.argv[1]
    if mode == 'interrupt':
        print('READY820_INTERRUPT', flush=True)
        signal.pause()
        raise RuntimeError('interruption not forwarded')
    resource.setrlimit(resource.RLIMIT_CPU, (180, 185))
    from pipeline820 import build, publish, controls, compare
    target = D/'generated'/sys.argv[2]
    start = utc()
    if mode == 'controls':
        result = controls(target)
        dump(D/'PREFLIGHT.json', {'start_utc': start, 'end_utc': utc(), **result})
    elif mode in ('A', 'B'):
        # Both complete semantic objects are built without reading any other output.
        own = build(mode, 'full')
        reference = build('B' if mode == 'A' else 'A', 'full')
        decision, consumer = publish(own, reference, target)
        assert decision['status'] == 'CONSTRUCTIVE_SCREEN_COMPLETE' and consumer['accepted'], (decision['status'], consumer)
        result = {'status': decision['status'], 'object_sha256': digest(own), 'summary': decision['summary']}
        dump(target/'SEALED.json', {'start_utc': start, 'end_utc': utc(), **result})
    elif mode in ('pilot_compare', 'main_compare'):
        other = D/'generated'/sys.argv[3]
        result = compare(target, other)
        if mode == 'pilot_compare':
            obj = json.loads((target/'OBJECT.json').read_text())
            reference = build('B', 'full')
            import copy
            for claim in ('balanced', 'commuting'):
                bad = copy.deepcopy(obj)
                if claim == 'balanced':
                    c = next(c for c in bad['pf'] if c['arms']['JP']['distinct'][1] != c['spec']['n'])
                    c['arms']['JP']['distinct'][1] = c['spec']['n']
                else:
                    z = next(z for z in bad['tc'][0]['pairs'] if z['F']['different'])
                    z['F'] = {'different': 0, 'first': None}
                d, c = publish(bad, reference, D/'generated'/('pilot_false_'+claim))
                assert d['status'] == 'FAILED_CONTROL' and c['accepted']
            result['exact_domain_effect_detected'] = True
            result['false_lemmas_rejected_by_actual_chain'] = ['all JP frames balanced', 'all F actions commute']
        dump(D/('PILOT.json' if mode == 'pilot_compare' else 'REBUILD.json'),
             {'start_utc': start, 'end_utc': utc(), **result})
    else:
        raise ValueError(mode)
    print('DONE820 ' + json.dumps({'mode': mode, 'utc': utc()}), flush=True)


if __name__ == '__main__':
    main()
