import json, sys
from collections import Counter, defaultdict
CELLS = ['F5/27/EN', 'F5/30/FI', 'QC/27/EN', 'QC/30/FI']

def summarize(res, ckey, pkey):
    out = {}
    for ci, name in enumerate(CELLS):
        row = {}
        for plant in ('fixed', 'changing'):
            rs = [r for r in res if r['cell'] == ci and r['plant'] == plant]
            c = Counter(r[ckey] for r in rs)
            cert = sum(1 for r in rs if r[ckey] == 'closed' and r.get(pkey) == 'closed')
            disagree = sum(1 for r in rs if r[ckey] == 'closed' and r.get(pkey) not in ('closed',))
            r1 = Counter(s for r in rs for s in r['R1'])
            replay_ok = sum(1 for r in rs if r[ckey] == 'open' and r.get(ckey + '_replay'))
            eqp = sum(1 for r in rs if r.get(ckey + '_equals_planted_on_visited'))
            nodes = sorted(r[ckey + '_nodes'] for r in rs)
            row[plant] = dict(n=len(rs), open=c['open'], closed=c['closed'], cap=c['cap'], certified=cert,
                              closed_not_confirmed=disagree, R1_panels=dict(r1), open_replayed=replay_ok,
                              open_equals_planted=eqp, median_nodes=nodes[len(nodes) // 2] if nodes else None,
                              max_nodes=nodes[-1] if nodes else None,
                              confirm_status=dict(Counter(r.get(pkey) for r in rs if r[ckey] != 'open')))
        f, ch = row['fixed'], row['changing']
        row['pass'] = (f['closed'] == 0 and f['open'] == f['n'] == f['open_replayed'] and ch['certified'] >= 24)
        out[name] = row
    return out

if __name__ == '__main__':
    a = json.load(open('out/partA.json'))
    sA = summarize(a, 'C', 'Cp')
    out = {'v1_banks_0_31': sA}
    try:
        b = json.load(open('out/partA2.json'))
        out['v2_fresh_banks_32_63'] = summarize(b['fresh'], 'C2', 'C2p')
        if b['dev']:
            out['v2_dev_banks_0_31'] = summarize(b['dev'], 'C2', 'C2p')
    except FileNotFoundError:
        pass
    json.dump(out, open('out/partA_summary.json', 'w'), indent=1)
    for k, v in out.items():
        print(k)
        for cell, row in v.items():
            print(' ', cell, 'PASS' if row['pass'] else 'fail')
            for plant in ('fixed', 'changing'):
                print('   ', plant, {x: row[plant][x] for x in ('open', 'closed', 'cap', 'certified', 'closed_not_confirmed', 'open_replayed', 'open_equals_planted', 'median_nodes', 'max_nodes', 'R1_panels', 'confirm_status')})
