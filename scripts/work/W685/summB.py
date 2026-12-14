import json
from collections import Counter, defaultdict
res = json.load(open('out/partB.json', encoding='utf-8'))
def scope(r): return r['deck'] + ' ' + r['frame']
def kind(r): return 'cut' if '_cut' in r['tag'] else 'other'
def w675bin(s): return 'relaxed_open' if s in ('open', 'open9b') else ('cap' if s.startswith('cap') else 'closed_by_W675')
tab = defaultdict(Counter)
for r in res:
    key = (scope(r), w675bin(r['w675']), kind(r))
    v = r['C2']
    if v == 'closed':
        v = 'closed_confirmed' if r.get('C2p') == 'closed' else 'closed_C2p_' + str(r.get('C2p'))
    tab[key][v] += 1
out = {'table': [dict(scope=k[0], w675=k[1], table_kind=k[2], **dict(v)) for k, v in sorted(tab.items())]}
c1 = Counter((r['C2'], r['C1']) for r in res)
out['C2_vs_C1'] = {f'{a}/{b}': n for (a, b), n in c1.items()}
surv = [r for r in res if r['C2'] == 'open']
out['survivors'] = [{k: r[k] for k in ('idx', 'group', 'tag', 'deck', 'frame', 'safe', 'readers', 'actions', 'w675', 'replay_ok', 'n_maps', 'n_maps_status', 'injective')} for r in surv]
caps = [r for r in res if r['C2'] == 'cap']
out['caps'] = [{k: r[k] for k in ('idx', 'group', 'tag', 'deck', 'frame', 'safe', 'readers', 'actions', 'dom_mean', 'w675')} for r in caps]
closed_nodes = sorted(r['C2_nodes'] for r in res if r['C2'] == 'closed')
out['closed_nodes'] = dict(n=len(closed_nodes), median=closed_nodes[len(closed_nodes)//2] if closed_nodes else None, max=closed_nodes[-1] if closed_nodes else None)
json.dump(out, open('out/partB_summary.json', 'w'), indent=1)
for t in out['table']: print(t)
print(out['C2_vs_C1']); print('closed nodes', out['closed_nodes'])
print('survivors', len(surv)); [print(s) for s in out['survivors']]
print('caps', len(caps)); [print(c) for c in out['caps']]
