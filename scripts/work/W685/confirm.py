"""Re-check C2-only closes among W675's relaxed passes with C2' at a 10x larger cap (declared after Part B)."""
import json, time
from multiprocessing import Pool
from partB import parse
from w685lib import domains, check_C2phys

def one(arg):
    idx, row = arg
    dom = domains(row['R'], row['menu'], bool(row['safe']))
    t = time.perf_counter()
    s, f, n = check_C2phys(row['panels'], row['R'], row['menu'], dom, cap_nodes=20000000, cap_sec=900)
    return dict(idx=idx, tag=row['tag'], deck=row['deck'], frame=row['frame'], safe=row['safe'], C2p_big=s, nodes=n, sec=round(time.perf_counter() - t, 1))

if __name__ == '__main__':
    rows = parse('w675/trie0.in')
    res = json.load(open('out/partB.json', encoding='utf-8'))
    todo = [r['idx'] for r in res if r['C2'] == 'closed' and r.get('C2p') != 'closed' and r['w675'] in ('open', 'open9b', 'cap', 'cap9b')]
    print('todo', todo, flush=True)
    with Pool(2) as p:
        out = list(p.imap(one, [(i, rows[i]) for i in todo]))
    for o in out: print(o, flush=True)
    json.dump(out, open('out/confirm.json', 'w'), indent=1)
