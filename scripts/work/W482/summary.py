"""Cross-receipt checks and totals. No access to other result directories."""
from collections import Counter
from tree import OUT, TMP, save, load, digest
from evaluate import revealed


def records(name):
    data = load(OUT/(name+'.json'))['records']
    assert [r['rune'] for r in data]==runes
    return data


def aggregate(rows):
    return dict(sum((Counter({k:int(v) for k,v in row.items()}) for row in rows),Counter()))


if __name__ == '__main__':
    runes = [p['rune'] for p,_,k in revealed()]
    assert len(set(runes))==24
    local = records('local')
    short = {k:aggregate(x[k] for x in local) for k in ('stages','legal','known')}
    assert short['legal']['pair']==short['stages']['pair_legal']
    assert short['legal']['chart']==short['stages']['legal']
    native = records('bank')
    totals = [aggregate(x['counts'][k] for x in native) for k in range(4)]
    double = [Counter(x['counts'][2])+Counter(x['counts'][3]) for x in native]
    path = records('overlap')
    wrong = records('wrong')
    edits = records('edits')
    future = records('continuation')
    main = load(OUT/'main.json')['totals']
    assert sum(x['distinct'] for x in edits)==main['variants']
    assert sum(x['structural']+x['packed']+len(x['escapes']) for x in wrong)==main['variants']
    for original,rerun,neg,ext in zip(records('cycles'),path,wrong,future):
        assert (original['total'] or neg['positive_total'])==rerun['total']>original['orbit']
        assert not neg['caps'] and all(ext['positive'])
        assert all(y[-1]==0 for _,y in ext['negative'])
    assert totals[1]['global']==sum(not edit and not bank for r in future for _,edit,bank,c in r['local'])
    assert totals[1]['full']==sum(not edit and not c for r in future for _,edit,bank,c in r['local'])
    assert len(load(OUT/'witness.json')['records'])==aggregate(double)['wrong']
    bulk = {name:digest(TMP/name) for name in ('bank','bank.txt','candidates.txt','evaluator.json',
                                              'lists.json','local.json','packets.json')}
    summary = dict(local=short, native=totals, distance_two=aggregate(double),
                   pair_improves=sum(x['pair']>x['global'] for x in double),
                   pooling_improves=sum(x['within']>x['global'] for x in double),
                   native_audit=sum(x['rejections'] for x in native),
                   conditional_wrong=sum(len(x['escapes']) for x in wrong),
                   bulk=bulk)
    save(OUT/'summary.json',summary)
    print(summary)
