"""Standalone deterministic report writer and integrity checker for own compact rows."""
import collections
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent


def report(rows):
    assert len(rows) == 640
    identities = {(r['id'], r['trial']) for r in rows}
    assert len(identities) == 640
    groups = collections.defaultdict(list)
    status = collections.Counter()
    for r in rows:
        assert r['packing_lower'] <= r['old_lower'] <= r['old_upper']
        assert r['old_lower'] <= r['lower'] <= r['upper'] <= r['old_upper']
        for a in r['attempts']:
            status[a['status']] += 1
        for lang in ('pooled', r['language']):
            for replica in ('pooled', str(r['replica'])):
                groups[f"{r['id']}/{lang}/{replica}"].append(r)
    tables = {}
    for name, group in sorted(groups.items()):
        entry = {'n': len(group), 'exact': sum(r['lower'] == r['upper'] for r in group)}
        for field in ('U', 'lower', 'upper', 'packing_lower'):
            values = sorted(r[field] for r in group)
            def quantile(p):
                pos = (len(values)-1)*p
                i = int(pos)
                return values[i] + (values[min(i+1,len(values)-1)]-values[i])*(pos-i)
            entry[field] = [quantile(p) for p in (0,.25,.5,.75,1)]
        tables[name] = entry
    return {'comparisons': sorted([{k:r[k] for k in ('id','trial','old_lower','old_upper','lower','upper')} for r in rows], key=lambda x:(x['id'],x['trial'])),
            'status': dict(sorted(status.items())), 'tables': tables,
            'old_exact': sum(r['old_lower']==r['old_upper'] for r in rows),
            'new_exact': sum(r['lower']==r['upper'] for r in rows),
            'width_reduced': sum(r['upper']-r['lower'] < r['old_upper']-r['old_lower'] for r in rows)}


def markdown(r):
    lines = ['# Independent reference comparisons', '', '| Arm / language / prototype | n | exact | U min / median / max | lower min / median / max | upper min / median / max |', '|---|---:|---:|---|---|---|']
    for name, x in r['tables'].items():
        fmt=lambda a: ' / '.join(str(a[i]) for i in (0,2,4))
        lines.append(f"| {name} | {x['n']} | {x['exact']} | {fmt(x['U'])} | {fmt(x['lower'])} | {fmt(x['upper'])} |")
    lines += ['', '## Per-identity comparisons', '', '| Arm | Trial | Old lower | Old upper | Lower | Upper |', '|---|---:|---:|---:|---:|---:|']
    for x in r['comparisons']:
        lines.append('| '+ ' | '.join(str(x[k]) for k in ('id','trial','old_lower','old_upper','lower','upper'))+' |')
    lines += ['', 'Solver statuses: '+json.dumps(r['status'],sort_keys=True), '']
    return '\n'.join(lines)


def render(rows):
    r=report(rows)
    return json.dumps(r,indent=2,sort_keys=True)+'\n', markdown(r)


def verify(rows, js, md):
    a,b=render(rows)
    if js != a or md != b: raise ValueError('report mismatch')


if __name__ == '__main__':
    rows=json.loads((ROOT/'ROWS.json').read_text())
    js,md=render(rows)
    (ROOT/'TABLES.json').write_text(js)
    (ROOT/'TABLES.md').write_text(md)
    verify(rows,js,md)
    assert any(x['lower']==x['upper'] for x in rows)
    assert any(x['lower']<x['upper'] for x in rows)
    for invalid in (rows[:-1], [dict(rows[0], lower=rows[0]['upper']+1)]+rows[1:]):
        try: render(invalid)
        except AssertionError: pass
        else: raise AssertionError('missing or inconsistent row accepted')
    # Mutate real report cells and identities independently in both serializations.
    obj=json.loads(js); obj['comparisons'][0]['lower']+=1
    for bad in (json.dumps(obj,indent=2,sort_keys=True)+'\n', js.replace('"trial":', '"changed_trial":',1)):
        try: verify(rows,bad,md)
        except ValueError: pass
        else: raise AssertionError('JSON mutation accepted')
    x=report(rows)['comparisons'][0]
    line='| '+ ' | '.join(str(x[k]) for k in ('id','trial','old_lower','old_upper','lower','upper'))+' |'
    for bad in (md.replace(line,line.replace(str(x['trial']),str(x['trial']+1),1),1), md.replace(line,line[:-2]+'999 |',1)):
        assert bad != md
        try: verify(rows,js,bad)
        except ValueError: pass
        else: raise AssertionError('Markdown mutation accepted')
    print(json.dumps({'old_exact':report(rows)['old_exact'],'new_exact':report(rows)['new_exact'],'width_reduced':report(rows)['width_reduced'],'status':report(rows)['status'],'mutation_controls':4}))
