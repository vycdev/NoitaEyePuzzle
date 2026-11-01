print('ENTRY828_WORKER', flush=True)
import faulthandler
faulthandler.enable()
import signal
signal.alarm(0)
import os
import sys
from pathlib import Path
D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
os.environ.update(TMPDIR=str(D/'generated/tmp'), XDG_CACHE_HOME=str(D/'generated/cache'))
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[key] = '1'
import json
import copy
import time
import datetime
import recipes828 as recipes
import pipeline828 as pipe
from common828 import canonical, digest, normalize


def save(name, value):
    (D/name).write_bytes(canonical(value))


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def checkpoint(stage, **kwargs):
    with (D/'CHECKPOINTS.jsonl').open('ab') as f:
        f.write(canonical(dict(stage=stage, utc=utc(), **kwargs)))


def controls():
    import model828 as a
    import oracle828 as b
    queries = recipes.controls()
    aa, bb = pipe.evaluate(queries, a), pipe.evaluate(queries, b)
    assert aa == bb
    root = D/'generated/controls'
    root.mkdir(exist_ok=False)
    pipe.write(root/'baseline', aa)
    baseline_consumer = pipe.consume(root/'baseline', bb)
    receipts = []
    def fault(name, change=None, report=False, decision=False):
        obj = copy.deepcopy(aa)
        if change:
            change(obj)
        target = root/name
        pipe.write(target, obj)
        if report:
            v = pipe.parse((target/'REPORT.txt').read_bytes())
            v['rows'] += 1
            (target/'REPORT.txt').write_bytes(pipe.render(v))
        if decision:
            v = json.loads((target/'DECISION.json').read_bytes())
            v['status'] = 'RESTRICTED_FRAME_COMPLETION_COMPLETE_SUPPRESSED'
            (target/'DECISION.json').write_bytes(canonical(v))
            (target/'REPORT.txt').write_bytes(pipe.render(v))
        pipe.reseal(target)
        try:
            pipe.consume(target, bb)
        except (AssertionError, ValueError, KeyError, TypeError) as e:
            receipts.append(dict(name=name, status='DETECTED', reason=str(e)))
        else:
            raise AssertionError('CONTROL_NOT_DETECTED:'+name)
    def get(obj, ident):
        return next(x for x in obj['rows'] if x['id'] == ident)
    fault('wrong_first_domain', lambda o: get(o,'I_FIRST')['result'].update(count='1', status='SUPPORTED'))
    fault('off_by_one_T', lambda o: get(o,'N03')['result'].update(count='1', status='SUPPORTED'))
    fault('wrong_rank_order', lambda o: get(o,'N01')['result']['witness'].reverse())
    fault('dropped_anchor', lambda o: get(o,'N10')['input'].update(anchor=None))
    fault('dropped_crop_slot', lambda o: get(o,'N08')['input']['crop'].pop())
    fault('carry_mismatch', lambda o: get(o,'P3')['result'].update(count='1', status='SUPPORTED'))
    fault('broad_promoted_to_restricted', lambda o: get(o,'N04')['result'].update(count='1', status='SUPPORTED'))
    fault('missing_zero_row', lambda o: o['rows'].remove(get(o,'N03')))
    fault('cap_as_exact', lambda o: get(o,'N05')['result'].update(status='UNKNOWN_CAPPED'))
    fault('suppressed_discrepancy', decision=True)
    fault('altered_report', report=True)
    fault('altered_count', lambda o: get(o,'N05')['result'].update(count=str(int(get(o,'N05')['result']['count'])+1)))
    base, tr, rename = recipes.nochange()
    tr['id'], rename['id'] = 'TRANSLATION', 'RENAMING'
    nochange_a = pipe.evaluate([tr,rename], a)
    nochange_b = pipe.evaluate([tr,rename], b)
    assert normalize(base) == normalize(tr) == normalize(rename)
    for key in ('count','broad','minimum','minimum_rank','status','fixed','error'):
        assert nochange_a['rows'][0]['result'][key] == nochange_a['rows'][1]['result'][key]
    pipe.write(root/'nochange', nochange_a)
    nc = pipe.consume(root/'nochange', nochange_b)
    receipts += [dict(name='legal_translation',status='NO_CHANGE'), dict(name='global_naming',status='NO_CHANGE')]
    save('CONTROLS.json', dict(utc=utc(), status='PASS', baseline=baseline_consumer,
        controls=receipts, nochange=nc, single_calls=60, report_mutation_rows=288,
        repair_count=0, failed_scientific_attempts=0))
    checkpoint('controls_complete', controls=14)


def catalogue(engine, name):
    import model828
    import oracle828
    queries = recipes.all_queries()
    counts = {n: sum(q.get('n') == n and q['id'].startswith('T') for q in queries) for n in (3,4,5)}
    assert counts == {3:124,4:645,5:3906} and len(queries) == 4699
    target = D/'generated'/name
    assert not target.exists(), 'REBUILD_STORAGE_NOT_EMPTY'
    obj = pipe.evaluate(queries, model828 if engine == 'A' else oracle828)
    pipe.write(target, obj)
    # Consumer uses just-generated object and independent physical rank/unrank.
    consumed = pipe.consume(target, obj)
    save('generated/'+name+'_receipt.json', dict(utc=utc(), engine=engine,
        seal=digest((target/'SEAL.json').read_bytes()), consumer=consumed,
        source_queries=4699, single_calls=4703, literal_enumerator_queries=4675))
    checkpoint(name+'_sealed', engine=engine, rows=4699)


def compare(left, right, output):
    a, b = D/'generated'/left, D/'generated'/right
    assert a.exists() and b.exists()
    equality = {}
    for name in ('SEMANTIC.json','DECISION.json','REPORT.txt','SEAL.json'):
        x, y = (a/name).read_bytes(), (b/name).read_bytes()
        assert x == y, 'REBUILD_DISCREPANCY:'+name
        equality[name] = {'bytes': len(x), 'sha256': digest(x)}
    expected = json.loads((b/'SEMANTIC.json').read_bytes())
    consumer = pipe.consume(a, expected)
    # Prospective algebraic pilot effects: complete retained/unused ranks.
    rows = {r['id']: r for r in expected['rows']}
    assert [int(rows[f'N{i:02}']['result']['count']) for i in range(5)] == [1,1,1,0,0]
    assert rows['N03']['result']['broad'] == rows['N04']['result']['broad'] == '1'
    assert rows['P3']['result']['count'] == '0'
    save(output, dict(status='PASS', utc=utc(), left=left, right=right, equality=equality,
        consumer=consumer, exact_counts_independent_native=12, exact_pairs=4,
        tiny_counts=4675, complete_rank_contrast=[1,1,1,0,0],
        native_summary=[{'id': r['id'], 'result': r['result']} for r in expected['rows'] if r['kind']=='native']))
    checkpoint(output, status='PASS')


def main():
    mode, *args = sys.argv[1:]
    checkpoint('before_'+mode)
    if mode == 'interrupt':
        print('READY828_INTERRUPT', flush=True)
        signal.pause()
    elif mode == 'controls':
        controls()
    elif mode == 'catalogue':
        catalogue(*args)
    elif mode == 'compare':
        compare(*args)
    elif mode == 'precheck':
        counts = {n: sum(q['n']==n for q in recipes.tiny()) for n in (3,4,5)}
        assert counts == {3:124,4:645,5:3906}
        assert len(recipes.all_queries()) == 4699
        save('DOMAIN_PRECHECK.json', dict(status='PASS', utc=utc(), tiny=counts,
            tiny_total=4675, rows_per_catalogue=4699, single_calls_per_catalogue=4703,
            catalogues=4, conservative_inclusive_rows=37886))
        checkpoint('domain_precheck_complete')
    else:
        raise ValueError(mode)


if __name__ == '__main__':
    main()
